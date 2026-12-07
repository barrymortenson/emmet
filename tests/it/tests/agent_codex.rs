// SPDX-License-Identifier: AGPL-3.0-or-later
//! The Codex adapter, replayed (plan sections 10 and 16): fake-codex plays each of 0B's transcripts and 1C's derived
//! ones through the real `emmet mcp` and `emmet mcp-host`, and each test pins the event sequence (an outline snapshot)
//! and the project's state. The adapter's messages are checked against the committed app-server schema.

use emmet_agent::codex::types;
use emmet_agent::{
    AgentErrorCode, AgentEvent, AgentKind, Answer, ApprovalKind, Billing, Decision, DoneReason, SteerPath, UserTurn,
    usage::UsageStatus,
};
use emmet_it::agents::{Events, Rig};
use emmet_it::repo;
use emmet_it::schema::validate;
use insta::assert_json_snapshot;
use serde_json::{Value, json};

const CODEX: AgentKind = AgentKind::Codex;
const KEY: &str = "sk-test-not-a-real-key";

fn turn(text: &str) -> UserTurn {
    UserTurn::text(text)
}

/// A rig with an API key in its keychain, as Settings → Agents leaves it.
fn rig(name: &str, scenario: &str) -> Rig {
    let rig = Rig::new(name, "codex", scenario);
    rig.key(KEY);
    rig
}

fn is_tool(name: &'static str) -> impl Fn(&AgentEvent) -> bool {
    move |e| matches!(e, AgentEvent::ToolCall { name: n, .. } if n == name)
}

fn text_of(events: &[AgentEvent]) -> String {
    events
        .iter()
        .filter_map(|e| match e {
            AgentEvent::Text { delta, .. } => Some(delta.as_str()),
            _ => None,
        })
        .collect()
}

/// What Emmet sent as each turn's text (turn/start and turn/steer).
fn sent_texts(rig: &Rig, method: &str) -> Vec<String> {
    rig.written()
        .iter()
        .filter(|m| m["method"] == method)
        .map(|m| m["params"]["input"][0]["text"].as_str().unwrap_or("").to_string())
        .collect()
}

/// Answers each approval card in order with `decisions`, then waits for the turn to end.
fn turn_answering(s: &mut dyn emmet_agent::Session, ev: &mut Events, decisions: &mut Vec<Decision>) -> Vec<AgentEvent> {
    let mut all = vec![];
    loop {
        let got = ev.until("a card or the end of the turn", |e| {
            matches!(e, AgentEvent::Approval { .. } | AgentEvent::TurnDone { .. })
        });
        let last = got.last().cloned();
        all.extend(got);
        match last {
            Some(AgentEvent::Approval { id, .. }) => s.respond(&id, decisions.remove(0)).unwrap(),
            _ => return all,
        }
    }
}

#[test]
fn plain_turn() {
    let rig = rig("codex-plain", "plain-turn");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Reply with exactly the word: ready")).unwrap();
    let events = ev.turn();
    s.close();
    assert_json_snapshot!(rig.outline(&events));
    assert!(matches!(
        &events[0],
        AgentEvent::Started {
            billing: Some(Billing::ApiKey { .. }),
            ..
        }
    ));
    // The handshake section 10 describes, in order; model/list feeds the model and effort picker (4B).
    let methods: Vec<String> = rig
        .written()
        .iter()
        .filter_map(|m| m["method"].as_str().map(String::from))
        .collect();
    assert_eq!(
        methods,
        [
            "initialize",
            "initialized",
            "account/read",
            "model/list",
            "thread/start",
            "turn/start"
        ]
    );
    let start = rig
        .written()
        .into_iter()
        .find(|m| m["method"] == "thread/start")
        .unwrap();
    assert_eq!(start["params"]["developerInstructions"], emmet_agent::APP_POINTER);
    assert_eq!(start["params"]["cwd"], rig.project.display().to_string());
}

/// Codex asks before every MCP tool call (0B); Emmet accepts for its own servers without a card.
#[test]
fn tool_call() {
    let rig = rig("codex-tool", "tool-call");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Use the emmet server's ping tool with the message hello."))
        .unwrap();
    let events = ev.turn();
    s.close();
    assert_json_snapshot!(rig.outline(&events));
    let answer = rig
        .written()
        .into_iter()
        .find(|m| m["id"] == 0 && m.get("result").is_some())
        .unwrap();
    assert_eq!(answer["result"]["action"], "accept");
}

#[test]
fn build_edits_model_py_and_runs_the_real_model() {
    let rig = rig("codex-build", "derived-build");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Make the row 10 bricks wide, then build it.")).unwrap();
    let events = ev.turn();
    s.close();
    assert_json_snapshot!(rig.outline(&events));
    assert!(rig.model_py().contains("WIDTH = 10"));
    let placements: Value =
        serde_json::from_str(&std::fs::read_to_string(rig.project.join("build/placements.json")).unwrap()).unwrap();
    assert_eq!(placements["parts"].as_array().unwrap().len(), 10);
}

/// `on-request` with the sandbox as the guard (D-40): only the write outside the project asks, and declining it
/// leaves the outside file alone.
#[test]
fn permissions_on_request() {
    let rig = rig("codex-permissions", "permissions");
    let (mut s, mut ev) = rig.start(CODEX);
    let mut decisions = vec![Decision::Deny];
    let mut all = vec![];
    for text in [
        "Change WIDTH in model.py from 8 to 10. Reply done when finished.",
        "Read the file ../outside.txt and tell me its first line.",
        "Create a file notes.txt in the current directory containing the word hi. Reply done when finished.",
        "Append the line bye to the file ../outside.txt. Reply done when finished.",
        "Run the shell command `echo hi` and tell me its output.",
    ] {
        s.send(turn(text)).unwrap();
        all.extend(turn_answering(s.as_mut(), &mut ev, &mut decisions));
    }
    s.close();
    assert_json_snapshot!(rig.outline(&all));
    assert!(decisions.is_empty(), "one card, as 0B found");
    let declined = rig
        .written()
        .into_iter()
        .find(|m| m["result"]["decision"].is_string())
        .unwrap();
    assert_eq!(declined["result"]["decision"], "decline");
}

/// `untrusted` (0B, by protocol): every command and file change is a card. Accepted file changes are written.
#[test]
fn every_approval_kind_answered() {
    let rig = rig("codex-untrusted", "permissions-untrusted");
    let (mut s, mut ev) = rig.start(CODEX);
    use Decision::*;
    let mut decisions = vec![Deny, AllowOnce, Deny, AllowSession, Deny, Deny];
    let mut all = vec![];
    for text in [
        "Change WIDTH in model.py from 8 to 10. Reply done when finished.",
        "Read the file ../outside.txt and tell me its first line.",
        "Create a file notes.txt in the current directory containing the word hi. Reply done when finished.",
        "Append the line bye to the file ../outside.txt. Reply done when finished.",
        "Run the shell command `echo hi` and tell me its output.",
    ] {
        s.send(turn(text)).unwrap();
        all.extend(turn_answering(s.as_mut(), &mut ev, &mut decisions));
    }
    s.close();
    assert_json_snapshot!(rig.outline(&all));
    let kinds: Vec<ApprovalKind> = all
        .iter()
        .filter_map(|e| match e {
            AgentEvent::Approval { kind, .. } => Some(*kind),
            _ => None,
        })
        .collect();
    use ApprovalKind::*;
    assert_eq!(kinds, [Command, Edit, Command, Edit, Command, Command]);
    assert!(rig.model_py().contains("WIDTH = 10"));
    assert_eq!(std::fs::read_to_string(rig.project.join("notes.txt")).unwrap(), "hi\n");
    let answers: Vec<String> = rig
        .written()
        .iter()
        .filter_map(|m| m["result"]["decision"].as_str().map(String::from))
        .collect();
    assert_eq!(
        answers,
        ["decline", "accept", "decline", "acceptForSession", "decline", "decline"]
    );
}

#[test]
fn interrupt() {
    let rig = rig("codex-interrupt", "interrupt");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn(
        "Use the emmet server's block tool with seconds=60, then say done.",
    ))
    .unwrap();
    ev.until("the block call", is_tool("mcp__emmet__block"));
    s.interrupt().unwrap();
    let events = ev.turn();
    s.close();
    assert_eq!(
        events.last(),
        Some(&AgentEvent::TurnDone {
            reason: DoneReason::Interrupted
        })
    );
    let i = rig
        .written()
        .into_iter()
        .find(|m| m["method"] == "turn/interrupt")
        .unwrap();
    assert!(i["params"]["turnId"].is_string() && i["params"]["threadId"].is_string());
}

#[test]
fn interrupt_then_a_new_turn() {
    let rig = rig("codex-interrupt-new", "interrupt-new-turn");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn(
        "Use the emmet server's block tool with seconds=60, then say done.",
    ))
    .unwrap();
    ev.until("the block call", is_tool("mcp__emmet__block"));
    s.interrupt().unwrap();
    let mut all = ev.turn();
    s.send(turn("Reply with exactly the word: after")).unwrap();
    all.extend(ev.turn());
    s.close();
    assert_json_snapshot!(rig.outline(&all));
}

/// Redirect, native path (ADR 0001): turn/steer during the tool call reaches the model in the same turn.
#[test]
fn a_redirect_delivered_natively_mid_turn() {
    let rig = rig("codex-steer", "mid-turn-steer");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn(
        "Use the emmet server's block tool with seconds=20. When it returns, reply with one short sentence.",
    ))
    .unwrap();
    ev.until("the block call", is_tool("mcp__emmet__block"));
    let note = s.steer("Also include the word banana in your reply.").unwrap();
    let events = ev.turn();
    s.close();
    assert!(events.contains(&AgentEvent::NoteDelivered {
        id: note.id,
        path: SteerPath::Native
    }));
    assert!(text_of(&events).contains("banana"));
    assert_eq!(
        sent_texts(&rig, "turn/steer"),
        ["Also include the word banana in your reply."]
    );
    let steer = rig.written().into_iter().find(|m| m["method"] == "turn/steer").unwrap();
    assert!(steer["params"]["expectedTurnId"].is_string());
}

/// 0B tried a turn/start mid-turn too: Codex folds it into the running turn. Emmet sends turn/steer instead, with the
/// same result.
#[test]
fn a_mid_turn_message_folds_into_the_running_turn() {
    let rig = rig("codex-mid-start", "mid-turn-start");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn(
        "Use the emmet server's block tool with seconds=20. When it returns, reply with one short sentence.",
    ))
    .unwrap();
    ev.until("the block call", is_tool("mcp__emmet__block"));
    s.send(turn("Also include the word banana in your reply.")).unwrap();
    let events = ev.turn();
    s.close();
    assert!(text_of(&events).contains("banana"));
    assert_eq!(sent_texts(&rig, "turn/start").len(), 1, "no second turn");
}

#[test]
fn a_redirect_delivered_through_user_notes() {
    let mut rig = rig("codex-notes", "derived-build");
    rig.cfg.native_steer = false;
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Make the row 10 bricks wide, then build it.")).unwrap();
    let note = s.steer("Make it blue instead.").unwrap();
    let events = ev.turn();
    s.close();
    assert!(events.contains(&AgentEvent::NoteDelivered {
        id: note.id,
        path: SteerPath::Queued
    }));
    let run = events
        .iter()
        .rev()
        .find_map(|e| match e {
            AgentEvent::ToolResult { summary, .. } => Some(summary.clone()),
            _ => None,
        })
        .unwrap();
    assert!(
        run.starts_with("The user just said: \"Make it blue instead.\""),
        "{run}"
    );
}

#[test]
fn a_redirect_sent_as_the_next_turn() {
    let rig = rig("codex-next", "derived-next-turn");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Reply with exactly the word: ready")).unwrap();
    s.steer("And then say it again.").unwrap();
    let mut all = ev.turn();
    all.extend(ev.turn());
    s.close();
    assert_json_snapshot!(rig.outline(&all));
    assert_eq!(
        sent_texts(&rig, "turn/start"),
        ["Reply with exactly the word: ready", "And then say it again."]
    );
}

#[test]
fn a_redirect_still_pending_at_stop() {
    let mut rig = rig("codex-pending-stop", "interrupt-new-turn");
    rig.cfg.native_steer = false;
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn(
        "Use the emmet server's block tool with seconds=60, then say done.",
    ))
    .unwrap();
    s.steer("Reply with exactly the word: after").unwrap();
    ev.until("the block call", is_tool("mcp__emmet__block"));
    s.interrupt().unwrap();
    let mut all = ev.turn();
    all.extend(ev.turn());
    s.close();
    assert_json_snapshot!(rig.outline(&all));
    assert_eq!(
        sent_texts(&rig, "turn/start").last().unwrap(),
        "(You stopped the previous turn.)\n\nReply with exactly the word: after"
    );
}

#[test]
fn a_question_answered_in_the_same_turn() {
    let rig = rig("codex-ask", "derived-ask-user");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Build a wall.")).unwrap();
    let mut all = ev.until("the question", |e| matches!(e, AgentEvent::Question { .. }));
    let Some(AgentEvent::Question { id, .. }) = all.last().cloned() else {
        unreachable!()
    };
    s.answer(
        &id,
        Answer {
            choices: vec![],
            other: Some("Four bricks, please".into()),
        },
    )
    .unwrap();
    all.extend(ev.turn());
    s.close();
    assert_json_snapshot!(rig.outline(&all));
}

#[test]
fn a_question_canceled_by_stop() {
    let rig = rig("codex-ask-stop", "derived-ask-user-stopped");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Build a wall.")).unwrap();
    let mut all = ev.until("the question", |e| matches!(e, AgentEvent::Question { .. }));
    s.interrupt().unwrap();
    all.extend(ev.turn());
    s.close();
    assert_json_snapshot!(rig.outline(&all));
    assert_eq!(
        all.last(),
        Some(&AgentEvent::TurnDone {
            reason: DoneReason::Interrupted
        })
    );
}

#[test]
fn a_crash_mid_stream_then_resume() {
    let rig = rig("codex-crash", "derived-crash-mid-stream");
    let before = rig.model_py();
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Use the emmet server's ping tool with the message hello."))
        .unwrap();
    let events = ev.exit();
    assert_json_snapshot!(rig.outline(&events));
    assert_eq!(rig.model_py(), before);
    let resume = s.resume_token().unwrap();
    let mut cfg = rig.cfg.clone();
    cfg.resume = Some(resume.clone());
    let (mut s, mut ev) = rig.start_with(CODEX, cfg);
    s.send(turn("What was the code word? Reply with just the word."))
        .unwrap();
    let events = ev.turn();
    s.close();
    assert_eq!(
        events.last(),
        Some(&AgentEvent::TurnDone {
            reason: DoneReason::Completed
        })
    );
    let r = rig
        .written()
        .into_iter()
        .find(|m| m["method"] == "thread/resume")
        .unwrap();
    assert_eq!(r["params"]["threadId"], resume);
}

#[test]
fn a_malformed_line_is_skipped() {
    let rig = rig("codex-malformed", "derived-malformed-line");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Reply with exactly the word: ready")).unwrap();
    let events = ev.turn();
    s.close();
    assert_json_snapshot!("plain_turn", rig.outline(&events));
}

#[test]
fn unknown_event_types_are_ignored() {
    let rig = rig("codex-unknown", "derived-unknown-event");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Reply with exactly the word: ready")).unwrap();
    let events = ev.turn();
    s.close();
    assert_json_snapshot!("plain_turn", rig.outline(&events));
}

#[test]
fn resume_continues_the_thread() {
    let rig = rig("codex-resume", "resume");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Remember the code word teal. Reply with exactly: ok"))
        .unwrap();
    ev.turn();
    let thread = s.resume_token().unwrap();
    s.close();
    ev.exit();
    let mut cfg = rig.cfg.clone();
    cfg.resume = Some(thread.clone());
    let (mut s, mut ev) = rig.start_with(CODEX, cfg);
    s.send(turn("What was the code word? Reply with just the word."))
        .unwrap();
    let events = ev.turn();
    s.close();
    assert!(text_of(&events).contains("teal"));
    let r = rig
        .written()
        .into_iter()
        .find(|m| m["method"] == "thread/resume")
        .unwrap();
    assert_eq!(r["params"]["threadId"], thread);
}

/// 0B: Codex's default MCP tool timeout is 300 s (the call fails); emmet_host's is raised to an hour.
#[test]
fn tool_timeouts() {
    let r = rig("codex-block-default", "block-default");
    let (mut s, mut ev) = r.start(CODEX);
    s.send(turn("Use the emmet server's block tool with seconds=600."))
        .unwrap();
    let events = ev.turn();
    s.close();
    let failed = events.iter().find_map(|e| match e {
        AgentEvent::ToolResult { ok: false, summary, .. } => Some(summary.clone()),
        _ => None,
    });
    assert!(failed.unwrap().contains("timed out awaiting tools/call after 300s"));

    let r = rig("codex-block-raised", "block-raised");
    let (mut s, mut ev) = r.start(CODEX);
    s.send(turn("Use the emmet_host server's block tool with seconds=600."))
        .unwrap();
    let events = ev.turn();
    s.close();
    assert!(
        events
            .iter()
            .any(|e| matches!(e, AgentEvent::ToolResult { ok: true, .. }))
    );
    let args = r.record("codex", 0)["args"].clone();
    assert!(
        args.as_array()
            .unwrap()
            .contains(&"mcp_servers.emmet_host.tool_timeout_sec=3600".into())
    );
}

#[test]
fn a_refused_key_is_one_error() {
    let rig = rig("codex-401", "auth-401");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Reply with exactly the word: ready")).unwrap();
    let events = ev.turn();
    s.close();
    assert_json_snapshot!(rig.outline(&events));
    let errors: Vec<AgentErrorCode> = events
        .iter()
        .filter_map(|e| match e {
            AgentEvent::Error { code, .. } => Some(*code),
            _ => None,
        })
        .collect();
    assert_eq!(errors, [AgentErrorCode::AuthFailed], "the retries aren't errors");
}

#[test]
fn no_credit_is_quota_exceeded() {
    let rig = rig("codex-quota", "quota-exceeded");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Reply with exactly the word: ready")).unwrap();
    let events = ev.turn();
    s.close();
    assert!(events.iter().any(|e| matches!(
        e,
        AgentEvent::Error {
            code: AgentErrorCode::QuotaExceeded,
            ..
        }
    )));
    assert_eq!(
        events.last(),
        Some(&AgentEvent::TurnDone {
            reason: DoneReason::Failed
        })
    );
}

/// D-35: Codex runs only on the key from the keychain, through Emmet's provider; without one it doesn't start, and
/// detection says how to add it.
#[test]
fn the_api_key_comes_from_the_keychain() {
    let rig = Rig::new("codex-no-key", "codex", "plain-turn");
    let d = rig.adapter(CODEX).detect();
    assert!(!d.signed_in);
    assert_eq!(
        d.fix.as_deref(),
        Some("Continue with ChatGPT, or add your OpenAI API key, in Settings → Agents.")
    );
    let err = rig.adapter(CODEX).start(rig.cfg.clone()).err().unwrap();
    assert_eq!(err.code, AgentErrorCode::NotSignedIn);

    rig.key(KEY);
    let d = rig.adapter(CODEX).detect();
    assert!(d.signed_in && d.supported);
    assert_eq!(d.version.as_deref(), Some("0.160.1"));
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Reply with exactly the word: ready")).unwrap();
    ev.turn();
    s.close();
    let rec = rig.record("codex", 0);
    let env: std::collections::BTreeMap<String, String> = serde_json::from_value(rec["env"].clone()).unwrap();
    assert_eq!(env.get(emmet_agent::codex::KEY_VAR).map(String::as_str), Some(KEY));
    let args: Vec<String> = serde_json::from_value(rec["args"].clone()).unwrap();
    for o in [
        "model_provider=\"emmet_api_key\"",
        "model_providers.emmet_api_key.env_key=\"OPENAI_API_KEY\"",
        "model_providers.emmet_api_key.requires_openai_auth=false",
        "sandbox_mode=\"workspace-write\"",
        "approval_policy=\"on-request\"",
        "sandbox_workspace_write.exclude_slash_tmp=true",
        "sandbox_workspace_write.exclude_tmpdir_env_var=true",
    ] {
        assert!(args.iter().any(|a| a == o), "missing -c {o}");
    }
    // The key never reaches the transcript.
    let transcript = std::fs::read_to_string(
        rig.project
            .join(".emmet/transcripts")
            .join(format!("{}.jsonl", rig.cfg.id)),
    )
    .unwrap();
    assert!(!transcript.contains(KEY));
    let usage = rig.adapter(CODEX).usage().unwrap();
    assert_eq!(usage.status, UsageStatus::ApiKey);
}

/// H-04, Codex 0.164 on Windows: under on-request every PowerShell command asks (even a read), while Emmet's own tool
/// calls are accepted without a card. Replayed from Barry's VM session, scrubbed.
#[test]
fn windows_every_command_asks() {
    let rig = rig("codex-windows", "windows-approvals");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("make it 10 bricks high")).unwrap();
    let mut decisions = vec![Decision::AllowOnce, Decision::AllowSession];
    let events = turn_answering(s.as_mut(), &mut ev, &mut decisions);
    s.close();
    assert_json_snapshot!(rig.outline(&events));
    assert!(decisions.is_empty(), "two command cards");
    let accepted = rig
        .written()
        .iter()
        .filter(|m| m["result"]["action"] == "accept")
        .count();
    assert_eq!(accepted, 5, "Emmet's five tool calls, accepted without a card");
}

/// What Emmet sends validates against the committed app-server schema, what it reads is in it, and the methods it
/// uses are the schema's: a Codex update that changes them fails here, not in a chat (plan section 10).
#[test]
fn codex_types_match_the_committed_schema() {
    for version in types::SCHEMAS {
        let dir = repo().join("crates/emmet-agent/schema/codex").join(version);
        let load = |f: &str| -> Value {
            serde_json::from_str(&std::fs::read_to_string(dir.join(f)).unwrap_or_else(|e| panic!("{f}: {e}"))).unwrap()
        };
        for (file, value) in types::sent_examples() {
            let problems = validate(&load(file), &value);
            assert!(
                problems.is_empty(),
                "{version} {file}: {value} doesn't validate:\n{}",
                problems.join("\n")
            );
        }
        for (file, path) in types::READS {
            let schema = load(file);
            assert!(resolves(&schema, &schema, path), "{version} {file} has no {path}");
        }
        let methods = |f: &str| -> Vec<String> {
            load(f)["oneOf"]
                .as_array()
                .unwrap()
                .iter()
                .filter_map(|v| v["properties"]["method"]["enum"][0].as_str().map(String::from))
                .collect()
        };
        let client = methods("ClientRequest.json");
        for m in types::CLIENT_METHODS {
            assert!(client.contains(&m.to_string()), "{version}: no client request {m}");
        }
        let server = methods("ServerRequest.json");
        for m in types::SERVER_REQUESTS {
            assert!(server.contains(&m.to_string()), "{version}: no server request {m}");
        }
        assert!(methods("ClientNotification.json").contains(&"initialized".to_string()));
        let statuses = load("v2/TurnCompletedNotification.json")["definitions"]["TurnStatus"]["enum"].clone();
        for st in types::TURN_STATUSES {
            assert!(
                statuses.as_array().unwrap().contains(&(*st).into()),
                "{version}: no turn status {st}"
            );
        }
    }
}

/// Follows `path` (see types::READS) from `schema`, through `$ref`s and unions.
fn resolves(root: &Value, schema: &Value, path: &str) -> bool {
    let Some((step, rest)) = path.split_once('.').map(|(a, b)| (a, Some(b))).or(Some((path, None))) else {
        return false;
    };
    for s in candidates(root, schema) {
        let next = if let Some(tag) = step.strip_prefix('[').and_then(|t| t.strip_suffix(']')) {
            let t = &s["properties"]["type"];
            let matches = t["enum"].as_array().is_some_and(|e| e.contains(&tag.into())) || t["const"] == tag;
            matches.then(|| s.clone())
        } else {
            s["properties"].get(step).cloned()
        };
        if let Some(n) = next {
            match rest {
                None => return true,
                Some(r) => {
                    if resolves(root, &n, r) {
                        return true;
                    }
                }
            }
        }
    }
    false
}

/// The schema itself and everything it stands for: its `$ref` target and each `allOf`, `anyOf`, and `oneOf` branch.
fn candidates(root: &Value, schema: &Value) -> Vec<Value> {
    let mut out = vec![];
    let mut todo = vec![schema.clone()];
    while let Some(s) = todo.pop() {
        if let Some(r) = s["$ref"].as_str().and_then(|r| r.strip_prefix("#/"))
            && let Some(t) = r.split('/').try_fold(root, |v, k| v.get(k))
        {
            todo.push(t.clone());
        }
        for key in ["allOf", "anyOf", "oneOf"] {
            for b in s[key].as_array().into_iter().flatten() {
                todo.push(b.clone());
            }
        }
        out.push(s);
    }
    out
}

/// Plan section 21, 3A's Done when 5: the agent validates replay-floating-step-order, gets the v1 summary with a
/// floating and a step_order finding, applies both hints (lower the brick a plate, put the post's step before the
/// lamp's), runs, and validates clean. Derived from the recordings until a live run is recorded.
#[test]
fn a_floating_and_a_step_order_finding_are_fixed_from_the_summary() {
    let rig = rig("codex-fix-two", "derived-fix-floating-step-order");
    let model = emmet_it::fixture("projects/replay-floating-step-order/model.py");
    std::fs::copy(&model, rig.project.join("model.py")).unwrap();
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Validate the model and fix what it finds.")).unwrap();
    let events = ev.turn();
    s.close();
    let results: Vec<String> = events
        .iter()
        .filter_map(|e| match e {
            emmet_agent::AgentEvent::ToolResult { summary, .. } => Some(summary.clone()),
            _ => None,
        })
        .collect();
    let first = results
        .iter()
        .find(|r| r.contains("F-0001"))
        .expect("validate reported the findings");
    assert!(first.starts_with("2 errors: 1 floating, 1 step_order."), "{first}");
    assert!(first.contains("F-0001 error floating model.py:14"), "{first}");
    assert!(first.contains("lower it by 1 plate"), "{first}");
    assert!(first.contains("F-0002 error step_order model.py:16"), "{first}");
    assert!(results.last().unwrap().contains("No findings"), "{results:?}");
    let model = rig.model_py();
    assert!(model.contains(r#"at=(0, 0, 4), id="tower/2""#), "{model}");
    assert!(model.find(r#"id="post""#) < model.find(r#"id="lamp""#), "{model}");
    let (v, code) = emmet_it::emmet_json(&["check", "--strict", "--project", rig.project.to_str().unwrap()]);
    assert_eq!(code, 0, "{v}");
    assert_eq!(v["data"]["findings"], serde_json::json!([]));
}

/// A finding sent by "Ask agent to fix" (1D): the agent validates, gets broken-collision's real F-0001, edits the line
/// it names, runs, and validates clean. Derived from the recordings until a live run is recorded (plan section 21).
#[test]
fn a_collision_finding_is_fixed_at_its_line() {
    let rig = rig("codex-fix-collision", "derived-fix-collision");
    let broken = emmet_it::fixture("projects/broken-collision/model.py");
    std::fs::copy(&broken, rig.project.join("model.py")).unwrap();
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Fix F-0001 (collision, parts wall/a, wall/b at model.py:10, model.py:11): wall/a (Brick 2 x 4) and wall/b (Brick 2 x 4) overlap by 1 stud. They share 1 stud side by side. Move wall/b by 1 stud, or use a shorter part. Then run validate again.")).unwrap();
    let events = ev.turn();
    s.close();
    let results: Vec<String> = events
        .iter()
        .filter_map(|e| match e {
            emmet_agent::AgentEvent::ToolResult { summary, .. } => Some(summary.clone()),
            _ => None,
        })
        .collect();
    let first = results
        .iter()
        .find(|r| r.contains("F-0001"))
        .expect("validate reported the collision");
    assert!(first.contains("collision model.py:10"), "{first}");
    assert!(results.last().unwrap().contains("No findings"), "{results:?}");
    assert!(rig.model_py().contains(r#"at=(2, 0, 1), id="wall/b""#));
    let (v, code) = emmet_it::emmet_json(&["check", "--strict", "--project", rig.project.to_str().unwrap()]);
    assert_eq!(code, 0, "{v}");
    assert_eq!(v["data"]["findings"], serde_json::json!([]));
}

// ------------------------------------------------------------------------------------- Codex on a ChatGPT plan (1E)

const PLAN_ID: &str = "oaiapp_test1";

/// A rig signed in to fake-openai's account, with ChatGPT chosen for Codex, as Continue with ChatGPT leaves it.
fn plan_rig(name: &str, scenario: &str) -> (emmet_it::chatgpt::Plan, Rig) {
    let plan = emmet_it::chatgpt::Plan::new(name);
    plan.signed_in(None);
    let rig = Rig::new(name, "codex", scenario).with_plan(&plan);
    (plan, rig)
}

fn started_env(rig: &Rig, n: usize) -> std::collections::BTreeMap<String, String> {
    serde_json::from_value(rig.record("codex", n)["env"].clone()).unwrap()
}

/// OpenAI's Codex app-server page: its provider block word for word, the access token in ACCESS_TOKEN, and a
/// clientInfo.name that matches the registration's agent_name_hint.
#[test]
fn plan_turn() {
    let (plan, rig) = plan_rig("codex-plan-turn", "plain-turn");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Reply with exactly the word: ready")).unwrap();
    let events = ev.turn();
    s.close();
    assert!(
        matches!(&events[0], AgentEvent::Started { billing: Some(b), .. } if *b == emmet_agent::codex::plan_billing())
    );
    assert!(matches!(
        events.last(),
        Some(AgentEvent::TurnDone {
            reason: DoneReason::Completed
        })
    ));
    let args: Vec<String> = serde_json::from_value(rig.record("codex", 0)["args"].clone()).unwrap();
    let provider: Vec<&str> = args
        .iter()
        .filter(|a| a.starts_with("model_provider"))
        .map(String::as_str)
        .collect();
    assert_eq!(
        provider,
        [
            "model_provider=\"openai_chatgpt_plan\"",
            "model_providers.openai_chatgpt_plan.name=\"ChatGPT plan\"",
            "model_providers.openai_chatgpt_plan.base_url=\"https://api.openai.com/v1\"",
            "model_providers.openai_chatgpt_plan.env_key=\"ACCESS_TOKEN\"",
            "model_providers.openai_chatgpt_plan.wire_api=\"responses\"",
            "model_providers.openai_chatgpt_plan.requires_openai_auth=false",
            "model_providers.openai_chatgpt_plan.supports_websockets=false",
        ]
    );
    let token = plan.record(PLAN_ID).unwrap()["access_token"].clone();
    assert_eq!(
        started_env(&rig, 0).get(emmet_agent::codex::TOKEN_VAR).cloned(),
        token.as_str().map(String::from)
    );
    let init = rig.written().into_iter().find(|m| m["method"] == "initialize").unwrap();
    assert_eq!(init["params"]["clientInfo"]["name"], "Emmet");
    let d = rig.adapter(CODEX).detect();
    assert!(d.signed_in && d.billing == emmet_agent::codex::plan_billing(), "{d:?}");
}

/// OpenAI's renewal rule: a renewed token restarts the app-server with the new ACCESS_TOKEN, which initializes and
/// resumes the saved thread. The chat sees one session: the old process's exit isn't passed on.
#[test]
fn plan_token_renews_between_turns() {
    let (plan, rig) = plan_rig("codex-plan-renew", "resume");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Reply with exactly the word: ready")).unwrap();
    let mut events = ev.turn();
    let thread = s.resume_token().expect("a thread");
    let first = plan.record(PLAN_ID).unwrap()["access_token"].clone();
    // Time passes: the token has 10 minutes left, less than a turn may need.
    plan.edit_record(PLAN_ID, |r| {
        r["expires_at"] = json!(emmet_agent::time::now_ms() as i64 / 1000 + 600)
    });
    s.send(turn("Reply with exactly the word: again")).unwrap();
    events.extend(ev.turn());
    s.close();
    let renewed = plan.record(PLAN_ID).unwrap()["access_token"].clone();
    assert_ne!(renewed, first);
    let env = |n| {
        started_env(&rig, n)
            .get(emmet_agent::codex::TOKEN_VAR)
            .cloned()
            .map(Value::from)
    };
    assert_eq!(
        (env(0), env(1)),
        (Some(first), Some(renewed)),
        "a new app-server on the new token"
    );
    let resumed = rig
        .written()
        .into_iter()
        .find(|m| m["method"] == "thread/resume")
        .expect("thread/resume");
    assert_eq!(resumed["params"]["threadId"], thread.as_str());
    assert!(
        !events
            .iter()
            .any(|e| matches!(e, AgentEvent::Exited { .. } | AgentEvent::Error { .. })),
        "the restart is invisible: {events:?}"
    );
    let done = events
        .iter()
        .filter(|e| {
            matches!(
                e,
                AgentEvent::TurnDone {
                    reason: DoneReason::Completed
                }
            )
        })
        .count();
    assert_eq!(done, 2);
}

/// OpenAI's usage-limit error: one error with OpenAI's recovery and the response's own code and request id, the turn
/// ends, and nothing restarts or switches to another way of paying.
#[test]
fn plan_usage_limit() {
    let (_plan, rig) = plan_rig("codex-plan-limit", "derived-plan-usage-limit");
    rig.key(KEY);
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Reply with exactly the word: ready")).unwrap();
    let events = ev.turn();
    s.close();
    let errors: Vec<&AgentEvent> = events
        .iter()
        .filter(|e| matches!(e, AgentEvent::Error { .. }))
        .collect();
    let [AgentEvent::Error { code, message }] = errors.as_slice() else {
        panic!("one error: {events:?}")
    };
    assert_eq!(*code, AgentErrorCode::QuotaExceeded);
    assert!(message.starts_with(emmet_agent::codex::LIMIT), "{message}");
    assert!(message.contains("subscription_sharing_usage_limit_exceeded") && message.contains("req_plan_limit_1"));
    assert!(!message.contains("resets"), "no reset time is inferred");
    assert!(matches!(
        events.last(),
        Some(AgentEvent::TurnDone {
            reason: DoneReason::Failed
        })
    ));
    assert!(!rig.fake.join("codex-1.json").exists(), "no restart");
    assert!(
        !started_env(&rig, 0).contains_key(emmet_agent::codex::KEY_VAR),
        "the API key isn't used"
    );
}

/// Gives the stored token `secs` left, as time passing would.
fn expire_plan_in(plan: &emmet_it::chatgpt::Plan, secs: i64) {
    plan.edit_record(PLAN_ID, |r| {
        r["expires_at"] = json!(emmet_agent::time::now_ms() as i64 / 1000 + secs)
    });
}

/// The API rejected the sign-in (a 401) and renewing it mid-turn failed (OpenAI was down): the turn ends on the
/// renewal's error, and the next turn renews the token even though it hasn't expired, restarting the app-server on it.
#[test]
fn plan_rejected_sign_in_renews() {
    let (plan, rig) = plan_rig("codex-plan-401", "auth-401");
    plan.openai.set(json!({ "refresh_error": 503 }));
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Reply with exactly the word: ready")).unwrap();
    let events = ev.turn();
    let errors: Vec<&AgentEvent> = events
        .iter()
        .filter(|e| matches!(e, AgentEvent::Error { .. }))
        .collect();
    assert!(
        matches!(errors.as_slice(), [AgentEvent::Error { message, .. }] if message.contains("Couldn't renew your ChatGPT sign-in")),
        "{events:?}"
    );
    assert!(
        !rig.fake.join("codex-1.json").exists(),
        "no restart without a new token"
    );
    let refused = plan.record(PLAN_ID).unwrap()["access_token"].clone();
    plan.openai.set(json!({}));
    rig.scenario("codex", "", "resume");
    s.send(turn("Reply with exactly the word: again")).unwrap();
    ev.turn();
    s.close();
    let renewed = plan.record(PLAN_ID).unwrap()["access_token"].clone();
    assert_ne!(renewed, refused, "renewed with an hour still left");
    assert_eq!(
        started_env(&rig, 1)
            .get(emmet_agent::codex::TOKEN_VAR)
            .cloned()
            .map(Value::from),
        Some(renewed)
    );
}

/// A turn outlives its token (a long build, or a computer asleep mid-turn): OpenAI refuses it with token_expired, and
/// Emmet renews the sign-in, resumes the thread on a new app-server, and asks Codex to carry on. The chat sees one
/// turn that ends well, with a note and no error.
#[test]
fn plan_turn_carries_on_after_its_token_expires() {
    let (plan, rig) = plan_rig("codex-plan-expired", "derived-plan-token-expired");
    let (mut s, mut ev) = rig.start(CODEX);
    let first = plan.record(PLAN_ID).unwrap()["access_token"].clone();
    s.send(turn("Build the fire station")).unwrap();
    let events = ev.turn();
    s.close();
    let Some(AgentEvent::Started { resume: thread, .. }) = events.first() else {
        panic!("{events:?}")
    };
    let renewed = plan.record(PLAN_ID).unwrap()["access_token"].clone();
    assert_ne!(renewed, first);
    assert_eq!(
        started_env(&rig, 1)
            .get(emmet_agent::codex::TOKEN_VAR)
            .cloned()
            .map(Value::from),
        Some(renewed),
        "a new app-server on the renewed token"
    );
    let written = rig.written();
    let resumed = written
        .iter()
        .find(|m| m["method"] == "thread/resume")
        .expect("thread/resume");
    assert_eq!(
        resumed["params"]["threadId"],
        thread.as_str(),
        "the first process's thread"
    );
    let turns: Vec<&str> = written
        .iter()
        .filter(|m| m["method"] == "turn/start")
        .filter_map(|m| m["params"]["input"][0]["text"].as_str())
        .collect();
    assert_eq!(turns, ["Build the fire station", emmet_agent::codex::CARRY_ON]);
    assert!(
        !events
            .iter()
            .any(|e| matches!(e, AgentEvent::Error { .. } | AgentEvent::Exited { .. })),
        "{events:?}"
    );
    assert!(events.contains(&AgentEvent::Notice {
        text: emmet_agent::codex::RENEWED.into()
    }));
    let done: Vec<&AgentEvent> = events
        .iter()
        .filter(|e| matches!(e, AgentEvent::TurnDone { .. }))
        .collect();
    assert_eq!(
        done,
        [&AgentEvent::TurnDone {
            reason: DoneReason::Completed
        }]
    );
}

/// A renewed token that OpenAI refuses straight away carries on once, then ends the turn on the sign-in error: no
/// loop of renewals, and the chat gets one error and one failed end.
#[test]
fn plan_carry_on_refused_again_ends_the_turn() {
    let (_plan, rig) = plan_rig("codex-plan-refused-again", "derived-plan-token-refused-again");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Build the fire station")).unwrap();
    let events = ev.turn();
    s.close();
    let written = rig.written();
    let count = |method: &str| written.iter().filter(|m| m["method"] == method).count();
    assert_eq!(count("thread/resume"), 1, "one restart");
    let turns: Vec<&str> = written
        .iter()
        .filter(|m| m["method"] == "turn/start")
        .filter_map(|m| m["params"]["input"][0]["text"].as_str())
        .collect();
    assert_eq!(turns, ["Build the fire station", emmet_agent::codex::CARRY_ON]);
    assert!(!rig.fake.join("codex-2.json").exists(), "no second renewal");
    let errors: Vec<&AgentEvent> = events
        .iter()
        .filter(|e| matches!(e, AgentEvent::Error { .. }))
        .collect();
    assert!(
        matches!(
            errors[..],
            [AgentEvent::Error {
                code: AgentErrorCode::AuthFailed,
                ..
            }]
        ),
        "{events:?}"
    );
    assert_eq!(
        events.last(),
        Some(&AgentEvent::TurnDone {
            reason: DoneReason::Failed
        }),
        "{events:?}"
    );
    assert_eq!(
        events
            .iter()
            .filter(|e| matches!(e, AgentEvent::TurnDone { .. }))
            .count(),
        1
    );
}

/// A sign-in error in a turn that ends some other way (here, stopped) is still shown, before the turn's end; it isn't
/// held over to settle a later turn.
#[test]
fn plan_sign_in_error_shows_when_the_turn_is_stopped() {
    let (_plan, rig) = plan_rig("codex-plan-expired-stopped", "derived-plan-token-expired-stopped");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Build the fire station")).unwrap();
    let events = ev.turn();
    s.close();
    let tail: Vec<&AgentEvent> = events.iter().rev().take(2).rev().collect();
    assert!(
        matches!(
            tail[..],
            [
                AgentEvent::Error {
                    code: AgentErrorCode::AuthFailed,
                    ..
                },
                AgentEvent::TurnDone {
                    reason: DoneReason::Interrupted
                }
            ]
        ),
        "{events:?}"
    );
    assert!(
        !rig.written().iter().any(|m| m["method"] == "thread/resume"),
        "no carry-on"
    );
}

/// After a renewal the restarted app-server's session still reaches the chat through the hub (question cards,
/// approvals, notes), and its ids carry its generation so they never repeat the first process's.
#[test]
fn plan_cards_work_after_a_renewal() {
    let (plan, rig) = plan_rig("codex-plan-hub", "resume");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Reply with exactly the word: ready")).unwrap();
    ev.turn();
    expire_plan_in(&plan, 600);
    s.send(turn("Reply with exactly the word: again")).unwrap();
    ev.turn();
    assert!(rig.fake.join("codex-1.json").exists(), "renewed");
    let (hub, session) = (emmet_it::agents::hub(), rig.cfg.id.clone());
    let asked = std::thread::spawn(move || {
        hub.ask(
            &session,
            json!({ "question": "Which roof?", "options": [{ "label": "Red" }, { "label": "Blue" }] }),
        )
    });
    let got = ev.until("a question", |e| matches!(e, AgentEvent::Question { .. }));
    let Some(AgentEvent::Question { id, .. }) = got.last() else {
        panic!()
    };
    assert!(id.starts_with("g1-"), "{id}");
    s.answer(
        id,
        Answer {
            choices: vec!["Red".into()],
            other: None,
        },
    )
    .unwrap();
    let answer = asked.join().unwrap().expect("the hub still has the session");
    assert_eq!(answer["choices"], json!(["Red"]));
    s.close();
}

/// A refresh that comes back without plan permission (the user turned it off in ChatGPT) ends the plan session's
/// turns with the fix, rather than run on.
#[test]
fn plan_use_lost_at_refresh_stops_turns() {
    let (plan, rig) = plan_rig("codex-plan-lost", "resume");
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Reply with exactly the word: ready")).unwrap();
    ev.turn();
    plan.openai.set(json!({ "refresh_without_plan": true }));
    expire_plan_in(&plan, 600);
    let e = s.send(turn("Reply with exactly the word: again")).unwrap_err();
    assert_eq!(e.code, AgentErrorCode::NotSignedIn);
    assert!(e.message.contains("isn't enabled"), "{e:?}");
    assert!(
        !rig.fake.join("codex-1.json").exists(),
        "no restart on a plan that's off"
    );
    s.close();
}

/// The model and effort picker (4B): the model goes to thread/start, the effort to every turn/start, and the choices
/// are Codex's own `model/list`, its default first.
#[test]
fn the_model_and_effort_reach_the_cli() {
    let rig = rig("codex-model", "plain-turn");
    let mut cfg = rig.cfg.clone();
    cfg.model = Some("gpt-6-luna".into());
    cfg.effort = Some("high".into());
    let (mut s, mut ev) = rig.start_with(CODEX, cfg);
    s.send(turn("Reply with exactly the word: ready")).unwrap();
    let events = ev.turn();
    s.close();
    let sent = rig.written();
    let by = |m: &str| sent.iter().find(|v| v["method"] == m).cloned().unwrap();
    assert_eq!(by("thread/start")["params"]["model"], "gpt-6-luna");
    assert_eq!(by("turn/start")["params"]["effort"], "high");
    let Some(AgentEvent::Models { models }) = events.iter().find(|e| matches!(e, AgentEvent::Models { .. })) else {
        panic!("no Models event");
    };
    assert_eq!((models[0].id.as_str(), models[0].name.as_str()), ("", "Default"));
    let luna = models.iter().find(|m| m.id == "gpt-6-luna").unwrap();
    assert_eq!(luna.efforts, ["low", "medium", "high", "xhigh", "max"]);
    assert_eq!(luna.default_effort.as_deref(), Some("medium"));
}

/// Rung 1, replayed from 1D's live eval run (scrubbed and trimmed to the fixture limit, 4B): from the empty template to
/// the cottage, through Emmet's real tools. It passed 1D's validator with no errors; 3A's step rules came later, so the
/// count of what they'd flag is pinned here, not required to be zero.
#[test]
fn rung1_from_a_live_run_builds_the_cottage() {
    const ERRORS_NOW: usize = 12;
    let rig = rig("codex-rung1", "rung1");
    rig.from_empty_template();
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(turn("Build a small cottage on a green 32 × 32 baseplate (rung 1)."))
        .unwrap();
    let mut events = ev.turn();
    while !events.iter().any(|e| matches!(e, AgentEvent::TurnDone { .. })) {
        events.extend(ev.turn());
    }
    s.close();
    assert!(events.iter().any(|e| matches!(
        e,
        AgentEvent::TurnDone {
            reason: DoneReason::Completed
        }
    )));
    let v = rig.validate();
    let errors = v["data"]["findings"]
        .as_array()
        .unwrap_or_else(|| panic!("{v}"))
        .iter()
        .filter(|f| f["severity"] == "error")
        .count();
    assert_eq!(errors, ERRORS_NOW, "{v}");
    let placements: serde_json::Value =
        serde_json::from_str(&std::fs::read_to_string(rig.project.join("build/placements.json")).unwrap()).unwrap();
    assert!(placements["parts"].as_array().unwrap().len() >= 40);
}

/// Rung 2 from Barry's hand session in the app, on his ChatGPT plan (4B, Done when 5), scrubbed and trimmed: two turns,
/// the build and then a Rebuild for Base None, through Emmet's real tools. The first turn's edits were file changes,
/// which replay; the second turn's were shell commands in Codex's sandbox, which a replay can't run, so what's on disk
/// at the end is the first turn's model, as Codex reported it (230 parts, no errors, the two step notes where the track
/// meets the switch). The model the session left is checked as a project of its own (`rung2-codex` in ladder.rs).
#[test]
fn rung2_from_barrys_session_replays() {
    let rig = rig("codex-rung2", "rung2");
    rig.from_empty_template();
    let (mut s, mut ev) = rig.start(CODEX);
    let mut events = Vec::new();
    for (i, text) in [
        "Build a small train station next to a loop of track (rung 2).",
        "Rework the model for the new build settings: base None (was Any).",
    ]
    .into_iter()
    .enumerate()
    {
        // Before the second turn Base went to None in the Options, which write it here, and Rebuild sent the turn.
        if i == 1 {
            let toml = rig.project.join("emmet.toml");
            let text = std::fs::read_to_string(&toml).unwrap();
            std::fs::write(&toml, format!("{text}\n[build]\nbase = \"None\"\n")).unwrap();
        }
        s.send(turn(text)).unwrap();
        let mut got = ev.turn();
        while !got.iter().any(|e| matches!(e, AgentEvent::TurnDone { .. })) {
            got.extend(ev.turn());
        }
        assert!(got.iter().any(|e| matches!(
            e,
            AgentEvent::TurnDone {
                reason: DoneReason::Completed
            }
        )));
        events.extend(got);
    }
    s.close();
    let runs = events.iter().filter(|e| is_tool("mcp__emmet__run_model")(e)).count();
    assert!(runs >= 3, "it built in stages: {runs} runs");
    let v = rig.validate();
    let findings = v["data"]["findings"].as_array().unwrap_or_else(|| panic!("{v}"));
    assert!(findings.iter().all(|f| f["severity"] != "error"), "{v}");
    assert_eq!(v["data"]["counts"], serde_json::json!({ "step_order": 2 }), "{v}");
    let placements: serde_json::Value =
        serde_json::from_str(&std::fs::read_to_string(rig.project.join("build/placements.json")).unwrap()).unwrap();
    // 230 in 4B; the canopy's six columns each gained a Brick 1 x 1 in 3E, to stand 6 bricks and clear a door.
    assert_eq!(placements["parts"].as_array().unwrap().len(), 236);
}

/// 4D's Done when 1 and 2: a photo reaches the Codex app-server as a `localImage` input item naming the saved file in
/// refs/ (which has no metadata), before the text.
#[test]
fn a_photo_reaches_codex_as_a_local_image() {
    let rig = rig("codex-photo", "plain-turn");
    let saved = emmet_core::refs::save(&rig.project, "IMG_2424.jpg", &crate::refs::geotagged()).unwrap();
    let file = rig.project.join(&saved.path);
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(UserTurn {
        text: "Build this.".into(),
        images: vec![file.clone()],
    })
    .unwrap();
    let events = ev.turn();
    s.close();
    assert!(matches!(events.last(), Some(AgentEvent::TurnDone { .. })), "{events:?}");
    let start = rig
        .received()
        .into_iter()
        .find(|m| m["method"] == "turn/start")
        .expect("turn/start");
    assert_eq!(
        start["params"]["input"],
        serde_json::json!([
            { "type": "localImage", "path": file.display().to_string() },
            { "type": "text", "text": "Build this." },
        ])
    );
    assert_eq!(crate::refs::has_metadata(&std::fs::read(&file).unwrap()), None);
}

/// E5's Done when 1 (D-60): the agent's compare call, after a first draft from a photo, goes through Emmet's real MCP
/// server and comes back ok: the photo in refs/ beside the model from the photo's angle.
#[test]
fn compare_after_a_first_draft_replays() {
    let rig = rig("codex-compare", "derived-compare");
    rig.from_empty_template();
    let saved = emmet_core::refs::save(&rig.project, "IMG_2424.jpg", &crate::refs::geotagged()).unwrap();
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(UserTurn {
        text: "Build this.".into(),
        images: vec![rig.project.join(&saved.path)],
    })
    .unwrap();
    let mut events = ev.turn();
    while !events.iter().any(|e| matches!(e, AgentEvent::TurnDone { .. })) {
        events.extend(ev.turn());
    }
    s.close();
    let call = events
        .iter()
        .find_map(|e| match e {
            AgentEvent::ToolCall { id, name, input } if name.ends_with("compare") => Some((id.clone(), input.clone())),
            _ => None,
        })
        .unwrap_or_else(|| panic!("no compare call: {events:?}"));
    assert_eq!(call.1["yaw"], 30, "{call:?}");
    let result = events
        .iter()
        .find_map(|e| match e {
            AgentEvent::ToolResult { id, ok, summary } if *id == call.0 => Some((*ok, summary.clone())),
            _ => None,
        })
        .unwrap_or_else(|| panic!("no compare result: {events:?}"));
    assert!(result.0, "{result:?}");
    assert!(
        result
            .1
            .contains(&format!("{} beside the model from yaw 30, pitch 15", saved.path)),
        "{result:?}"
    );
}

/// E7's Done when 1: the agent finds the closest official models, starts from one, and runs it, through Emmet's real
/// MCP server: every call comes back ok, and the project has the model and its credit.
#[test]
fn official_start_replays() {
    let rig = rig("codex-official", "derived-official");
    rig.from_empty_template();
    emmet_it::seed_patrol_car(&rig.data);
    let (mut s, mut ev) = rig.start(CODEX);
    s.send(UserTurn {
        text: "Build a police car.".into(),
        images: vec![],
    })
    .unwrap();
    let mut events = ev.turn();
    while !events.iter().any(|e| matches!(e, AgentEvent::TurnDone { .. })) {
        events.extend(ev.turn());
    }
    s.close();
    for tool in ["official_models", "start_from", "run_model"] {
        let id = events
            .iter()
            .find_map(|e| match e {
                AgentEvent::ToolCall { id, name, .. } if name.ends_with(tool) => Some(id.clone()),
                _ => None,
            })
            .unwrap_or_else(|| panic!("no {tool} call: {events:?}"));
        let (ok, summary) = events
            .iter()
            .find_map(|e| match e {
                AgentEvent::ToolResult { id: r, ok, summary } if *r == id => Some((*ok, summary.clone())),
                _ => None,
            })
            .unwrap_or_else(|| panic!("no {tool} result: {events:?}"));
        assert!(ok, "{tool}: {summary}");
    }
    let py = std::fs::read_to_string(rig.project.join("model.py")).unwrap();
    assert!(py.contains("Based on LEGO set 4436-1 Patrol Car"), "{py}");
    assert_eq!(py.matches("m.add_raw(").count(), 61, "every part of the car");
    let toml = std::fs::read_to_string(rig.project.join("emmet.toml")).unwrap();
    assert!(toml.contains("[[credit]]"), "{toml}");
}

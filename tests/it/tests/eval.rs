// SPDX-License-Identifier: AGPL-3.0-or-later
//! `emmet eval --rung 1 --dry-run` with each fake agent (plan section 16.1, 1D's Done when 3): the fake replays a
//! derived rung 1 transcript through the real `emmet mcp` and `emmet mcp-host`, the eval answers the style question
//! from the rung's script and approves only Emmet's tools and model.py, then scores the run and writes the report.
//! Both agents run in one test, one after the other: each run holds the data dir's bus.

use std::path::PathBuf;

use emmet_it::agents::fake_bin;
use emmet_it::{emmet, emmet_in, envelope, eval_data, shared_data, temp_dir, text};

/// Each run holds the eval data dir's bus, so the tests that run one take turns.
static BUS: std::sync::Mutex<()> = std::sync::Mutex::new(());

#[test]
fn a_dry_run_scores_rung_1_with_each_fake_agent() {
    let _bus = BUS.lock().unwrap_or_else(|e| e.into_inner());
    for cli in ["claude", "codex"] {
        let dir = temp_dir(&format!("eval-{cli}"));
        let fake = dir.join("fake");
        let (out, work) = (dir.join("out"), dir.join("work"));
        std::fs::create_dir_all(&fake).unwrap();
        let transcript = emmet_it::repo().join(format!("tests/replay/{cli}/derived-rung1.jsonl"));
        // The fixture's prompt is rung 1's alone (derive.mjs once took every quoted line after it, the later rungs too).
        let fixture = std::fs::read_to_string(&transcript).unwrap();
        let first = fixture
            .lines()
            .find(|l| l.contains(r#""dir":"in""#) && (l.contains("turn/start") || l.contains(r#""type":"user""#)))
            .unwrap();
        assert!(first.contains("Build a small cottage"), "{cli}: {first}");
        assert!(
            !first.contains("train station") && !first.contains("Build this"),
            "{cli}: the fixture's prompt is rung 1's alone"
        );
        std::fs::write(fake.join(format!("{cli}.scenario")), transcript.display().to_string()).unwrap();
        // Codex reads its key from the keychain; tests use a file instead (EMMET_FAKE_KEYCHAIN, debug builds only).
        std::fs::write(fake.join("keychain"), "sk-test-not-a-key").unwrap();
        let run = emmet()
            .arg("--json")
            .arg("--data-dir")
            .arg(eval_data())
            .args(["eval", "--rung", "1", "--agent", cli, "--dry-run", "--out"])
            .arg(&out)
            .arg("--work")
            .arg(&work)
            .env("EMMET_FAKE_DIR", &fake)
            .env("EMMET_CLAUDE_BIN", fake_bin("claude"))
            .env("EMMET_CODEX_BIN", fake_bin("codex"))
            .env("EMMET_FAKE_KEYCHAIN", fake.join("keychain"))
            // No render mode: a desktop build beside emmet would open a window and wait out its timeout (200 s here).
            .env("EMMET_APP", "/nonexistent/emmet-app")
            .output()
            .unwrap();
        let (v, code) = envelope(&run);
        let stderr = String::from_utf8_lossy(&run.stderr);
        assert_eq!(code, 0, "{cli}: {v}\n{stderr}");
        let data = &v["data"];
        assert_eq!(data["pass"], true, "{cli}: {data:#}");
        let scores: Vec<(String, bool)> = data["scores"]
            .as_array()
            .unwrap()
            .iter()
            .map(|s| (s["name"].as_str().unwrap().to_string(), s["pass"] == true))
            .collect();
        assert_eq!(
            scores.iter().map(|(n, _)| n.as_str()).collect::<Vec<_>>(),
            [
                "Runs and validates with 0 errors",
                "Technique use",
                "Size and features",
                "Parameters",
                "Availability",
                "Budget"
            ]
        );
        // Which techniques the run's model used and what it built by hand (E10).
        let used = data["scores"][1]["detail"].as_str().unwrap();
        assert!(
            used.contains(" calls, placed ") && used.contains(" built by hand: ") && used.contains("window_box"),
            "{cli}: {used}"
        );
        // The question got the script's "style" answer, which names the first option.
        assert_eq!(
            data["run"]["questions"][0],
            serde_json::json!([
                "Which style should the cottage have?",
                "Classic: tan walls and a dark red roof"
            ]),
            "{cli}"
        );
        assert_eq!(data["run"]["ended"], "completed");
        // Claude: two ToolSearch, ask_user, Write, run_model, validate. Codex: ask_user, the file change, run_model,
        // validate.
        let turns = if cli == "claude" { 6 } else { 4 };
        assert_eq!(data["run"]["turns"], turns, "{cli}: {data:#}");
        let model = std::fs::read_to_string(work.join(format!("rung1-{cli}/model.py"))).unwrap();
        assert!(model.contains("def cottage("), "{cli}: the fake wrote the cottage");
        // The report: today's file, this agent's section, its scores and question.
        let report = std::fs::read_dir(&out)
            .unwrap()
            .map(|e| e.unwrap().path())
            .find(|p| p.extension().is_some_and(|x| x == "md"))
            .expect("a report");
        let text = std::fs::read_to_string(&report).unwrap();
        let label = if cli == "claude" { "Claude Code" } else { "Codex" };
        assert!(text.contains(&format!("## {label} — pass")), "{text}");
        assert!(text.contains("| Parameters | yes | pass |"), "{text}");
        assert!(
            text.contains("\"Which style should the cottage have?\" → Classic"),
            "{text}"
        );
        assert!(text.starts_with("# Live eval: Rung 1: Cottage"), "{text}");
    }
}

#[test]
fn a_rung_without_an_eval_yet_is_a_usage_error() {
    let (v, code) = envelope(
        &emmet()
            .arg("--json")
            .arg("--data-dir")
            .arg(eval_data())
            .args(["eval", "--rung", "3", "--agent", "claude", "--dry-run"])
            .output()
            .unwrap(),
    );
    assert_eq!((code, v["error"]["code"].as_str()), (3, Some("PARAM_INVALID")), "{v}");
}

/// A photo rung folder for the tests (EMMET_PHOTO_DIR): one subject whose range fits the cottage the fakes build
/// (905 parts), with the generated photos as its two angles, hashed.
fn photo_dir(dir: &std::path::Path) -> PathBuf {
    let photos = dir.join("photo");
    std::fs::create_dir_all(photos.join("local")).unwrap();
    let fixture =
        |a: &str| std::fs::read(emmet_it::repo().join(format!("tests/fixtures/photos/angle-{a}.jpg"))).unwrap();
    for a in ["a", "b"] {
        std::fs::write(photos.join(format!("local/truck-{a}.jpg")), fixture(a)).unwrap();
    }
    std::fs::write(
        photos.join("subjects.toml"),
        format!(
            "[[subject]]\nid = \"truck\"\ndescription = \"A small pickup truck\"\nparts = [500, 1500]\nimages = [\n  \
             {{ angle = \"a\", file = \"truck-a.jpg\", sha256 = \"{}\" }},\n  {{ angle = \"b\", file = \"truck-b.jpg\", sha256 = \"{}\" }},\n]\n",
            emmet_core::fsx::sha256_hex(&fixture("a")),
            emmet_core::fsx::sha256_hex(&fixture("b"))
        ),
    )
    .unwrap();
    photos
}

/// The repo's own subjects.toml reads whole: the photo rung names its four subjects when it's given one it hasn't.
#[test]
fn the_photo_rungs_subjects_are_the_four_in_its_manifest() {
    let run = emmet()
        .arg("--json")
        .arg("--data-dir")
        .arg(eval_data())
        .args([
            "eval",
            "--rung",
            "photo",
            "--subject",
            "nope",
            "--agent",
            "claude",
            "--dry-run",
        ])
        .output()
        .unwrap();
    let (v, code) = envelope(&run);
    assert_eq!(code, 3, "{v}");
    assert_eq!(
        v["error"]["hint"], "Pick one with --subject: lamp, e-bike, bradbury, truck.",
        "{v}"
    );
}

/// The photo rung's dry run (4D's Done when 3) with each fake agent: angle a goes with "Build this.", the fake builds a
/// first draft and ends its turn asking for another angle, angle b goes as the next turn, and the build is scored and
/// written up with its render and without a photo.
#[test]
fn a_dry_run_scores_the_photo_rung_with_each_fake_agent() {
    let _bus = BUS.lock().unwrap_or_else(|e| e.into_inner());
    for cli in ["claude", "codex"] {
        let dir = temp_dir(&format!("eval-photo-{cli}"));
        let photos = photo_dir(&dir);
        let fake = dir.join("fake");
        let (out, work) = (dir.join("out"), dir.join("work"));
        std::fs::create_dir_all(&fake).unwrap();
        let transcript = emmet_it::repo().join(format!("tests/replay/{cli}/derived-photo.jsonl"));
        std::fs::write(fake.join(format!("{cli}.scenario")), transcript.display().to_string()).unwrap();
        std::fs::write(fake.join("keychain"), "sk-test-not-a-key").unwrap();
        let run = emmet()
            .arg("--json")
            .arg("--data-dir")
            .arg(eval_data())
            .args([
                "eval",
                "--rung",
                "photo",
                "--subject",
                "truck",
                "--agent",
                cli,
                "--dry-run",
                "--rubric",
                "2,2,1",
                "--out",
            ])
            .arg(&out)
            .arg("--work")
            .arg(&work)
            .env("EMMET_FAKE_DIR", &fake)
            .env("EMMET_CLAUDE_BIN", fake_bin("claude"))
            .env("EMMET_CODEX_BIN", fake_bin("codex"))
            .env("EMMET_FAKE_KEYCHAIN", fake.join("keychain"))
            .env("EMMET_PHOTO_DIR", &photos)
            // No render mode: a desktop build beside emmet would open a window for each render.
            .env("EMMET_APP", "/nonexistent/emmet-app")
            .output()
            .unwrap();
        let (v, code) = envelope(&run);
        let stderr = String::from_utf8_lossy(&run.stderr);
        assert_eq!(code, 0, "{cli}: {v}\n{stderr}");
        let data = &v["data"];
        assert_eq!(data["pass"], true, "{cli}: {data:#}");
        let scores: Vec<(&str, bool, &str)> = data["scores"]
            .as_array()
            .unwrap()
            .iter()
            .map(|s| {
                (
                    s["name"].as_str().unwrap(),
                    s["pass"] == true,
                    s["detail"].as_str().unwrap(),
                )
            })
            .collect();
        let names: Vec<&str> = scores.iter().map(|s| s.0).collect();
        assert_eq!(
            names,
            [
                "Runs and validates with 0 errors",
                "Technique use",
                "Part count",
                "Built from the photo",
                "Asked for another angle",
                "First draft within a minute",
                "Barry's rubric"
            ]
        );
        assert!(scores.iter().all(|s| s.1), "{cli}: {scores:?}");
        // The count is a reference beside what a display set has, never a gate (Barry 2026-11-10).
        let count = &v["data"]["scores"].as_array().unwrap()[2];
        assert_eq!(count["required"], false, "{cli}: {count}");
        assert!(scores[2].2.contains("a display set of it has "), "{cli}: {scores:?}");
        assert_eq!(scores[4].2, "asked, and got angle b");
        assert_eq!(
            scores[6].2,
            "proportions 2, recognizability 2, buildability 1: 5 of 6 (≥ 4)"
        );
        // Both photos reached the CLI, cleaned, each with its turn.
        let project = work.join(format!("photo-truck-{cli}"));
        let refs: Vec<PathBuf> = std::fs::read_dir(project.join("refs"))
            .unwrap()
            .map(|e| e.unwrap().path())
            .collect();
        assert_eq!(refs.len(), 2, "{cli}: {refs:?}");
        for r in &refs {
            assert_eq!(crate::refs::has_metadata(&std::fs::read(r).unwrap()), None);
        }
        let stdin = std::fs::read_to_string(fake.join("stdin.jsonl")).unwrap();
        let turns: Vec<serde_json::Value> = stdin
            .lines()
            .map(|l| serde_json::from_str::<serde_json::Value>(l).unwrap())
            .filter(|m| m["type"] == "user" || m["method"] == "turn/start")
            .collect();
        assert_eq!(turns.len(), 2, "{cli}: two turns");
        let texts: Vec<String> = turns.iter().map(|t| t.to_string()).collect();
        assert!(
            texts[0].contains("Build this.") && texts[1].contains("Here's another angle."),
            "{texts:?}"
        );
        let kind = if cli == "claude" {
            r#""type":"image""#
        } else {
            r#""type":"localImage""#
        };
        assert!(
            texts.iter().all(|t| t.contains(kind)),
            "{cli}: each turn carries its photo"
        );
        // The report: the subject's section and its render; no photo, and nothing from the photos' folder.
        let report = std::fs::read_to_string(
            std::fs::read_dir(&out)
                .unwrap()
                .map(|e| e.unwrap().path())
                .find(|p| p.extension().is_some_and(|x| x == "md"))
                .unwrap(),
        )
        .unwrap();
        let label = if cli == "claude" { "Claude Code" } else { "Codex" };
        assert!(report.contains(&format!("## {label}: truck — pass")), "{report}");
        // The render, where this machine can make one (the eval says "no render" and goes on when it can't).
        if let Some(png) = data["render"].as_str() {
            assert!(
                png.contains("-photo-truck-") && report.contains(&format!("({png})")),
                "{report}"
            );
        }
        assert!(!report.contains("local/") && !report.contains(".jpg"), "{report}");
        let files: Vec<String> = std::fs::read_dir(&out)
            .unwrap()
            .map(|e| e.unwrap().file_name().to_string_lossy().into_owned())
            .collect();
        assert!(
            files.iter().all(|f| f.ends_with(".md") || f.ends_with(".png")),
            "{files:?}"
        );
    }
}

/// A rung E folder for the tests (EMMET_EXPERT_DIR): one subject with its own prompt, a subject photo and a style
/// photo (the generated images), hashed.
fn expert_dir(dir: &std::path::Path) -> PathBuf {
    let expert = dir.join("expert");
    std::fs::create_dir_all(expert.join("local")).unwrap();
    let image = std::fs::read(emmet_it::repo().join("tests/fixtures/photos/angle-a.jpg")).unwrap();
    for name in ["truck", "set"] {
        std::fs::write(expert.join(format!("local/{name}.jpg")), &image).unwrap();
    }
    let hash = emmet_core::fsx::sha256_hex(&image);
    std::fs::write(
        expert.join("subjects.toml"),
        format!(
            "[[subject]]\nid = \"truck\"\ndescription = \"A work truck\"\nparts = [500, 1500]\n\
             prompt = \"Build this truck in the style of the set.\"\nimages = [\n  \
             {{ angle = \"truck\", role = \"subject\", file = \"truck.jpg\", sha256 = \"{hash}\" }},\n  \
             {{ angle = \"set\", role = \"style\", file = \"set.jpg\", sha256 = \"{hash}\" }},\n]\n"
        ),
    )
    .unwrap();
    expert
}

/// Rung E's dry run (E1's Done when 3) with each fake agent: the subject's prompt goes with both its photos in one
/// message, no second angle follows, Barry's four scores are taken, and the report has the style measures beside them.
#[test]
fn a_dry_run_scores_rung_e_with_each_fake_agent() {
    let _bus = BUS.lock().unwrap_or_else(|e| e.into_inner());
    for cli in ["claude", "codex"] {
        let dir = temp_dir(&format!("eval-expert-{cli}"));
        let expert = expert_dir(&dir);
        let fake = dir.join("fake");
        let (out, work) = (dir.join("out"), dir.join("work"));
        std::fs::create_dir_all(&fake).unwrap();
        let transcript = emmet_it::repo().join(format!("tests/replay/{cli}/derived-photo.jsonl"));
        std::fs::write(fake.join(format!("{cli}.scenario")), transcript.display().to_string()).unwrap();
        std::fs::write(fake.join("keychain"), "sk-test-not-a-key").unwrap();
        let run = emmet()
            .arg("--json")
            .arg("--data-dir")
            .arg(eval_data())
            .args([
                "eval",
                "--rung",
                "expert",
                "--subject",
                "truck",
                "--agent",
                cli,
                "--dry-run",
                "--rubric",
                "2,2,1,1",
                "--out",
            ])
            .arg(&out)
            .arg("--work")
            .arg(&work)
            .env("EMMET_FAKE_DIR", &fake)
            .env("EMMET_CLAUDE_BIN", fake_bin("claude"))
            .env("EMMET_CODEX_BIN", fake_bin("codex"))
            .env("EMMET_FAKE_KEYCHAIN", fake.join("keychain"))
            .env("EMMET_EXPERT_DIR", &expert)
            .env("EMMET_APP", "/nonexistent/emmet-app")
            .output()
            .unwrap();
        let (v, code) = envelope(&run);
        let stderr = String::from_utf8_lossy(&run.stderr);
        assert_eq!(code, 0, "{cli}: {v}\n{stderr}");
        let data = &v["data"];
        assert_eq!(data["pass"], true, "{cli}: {data:#}");
        let scores: Vec<(&str, &str)> = data["scores"]
            .as_array()
            .unwrap()
            .iter()
            .map(|s| (s["name"].as_str().unwrap(), s["detail"].as_str().unwrap()))
            .collect();
        let names: Vec<&str> = scores.iter().map(|s| s.0).collect();
        assert_eq!(
            names,
            [
                "Runs and validates with 0 errors",
                "Technique use",
                "Part count",
                "Style measures",
                "Started from",
                "Built from the photo",
                "First draft within a minute",
                "Barry's rubric"
            ],
            "{cli}"
        );
        assert!(
            scores[3].1.contains(" exposed studs (") && scores[3].1.contains("shaping "),
            "{scores:?}"
        );
        assert_eq!(scores[4].1, "no official model: built from scratch");
        assert_eq!(
            scores[5].1,
            "the session's first message carried its photos: truck (subject), set (style)"
        );
        assert_eq!(
            scores[7].1,
            "proportions 2, recognizability 2, buildability 1, expert style 1: 6 of 8 (≥ 6)"
        );
        // One turn, with the subject's prompt and both photos.
        let stdin = std::fs::read_to_string(fake.join("stdin.jsonl")).unwrap();
        let turns: Vec<String> = stdin
            .lines()
            .map(|l| serde_json::from_str::<serde_json::Value>(l).unwrap())
            .filter(|m| m["type"] == "user" || m["method"] == "turn/start")
            .map(|t| t.to_string())
            .collect();
        assert_eq!(turns.len(), 1, "{cli}: rung E sends no second angle: {turns:?}");
        assert!(
            turns[0].contains("Build this truck in the style of the set."),
            "{turns:?}"
        );
        let refs = std::fs::read_dir(work.join(format!("expert-truck-{cli}")).join("refs"))
            .unwrap()
            .count();
        assert_eq!(refs, 2, "{cli}: both photos reached the project");
        let report = std::fs::read_dir(&out)
            .unwrap()
            .map(|e| e.unwrap().path())
            .find(|p| p.to_string_lossy().ends_with("-expert.md"))
            .map(|p| std::fs::read_to_string(p).unwrap())
            .expect("the expert report");
        assert!(report.starts_with("# Live eval: Build like an expert"), "{report}");
        assert!(!report.contains("local/") && !report.contains(".jpg"), "{report}");
    }
}

/// Rung E takes four rubric scores, and says so when it gets three.
#[test]
fn rung_e_wants_four_scores() {
    let dir = temp_dir("eval-expert-rubric");
    let expert = expert_dir(&dir);
    let run = emmet()
        .arg("--json")
        .arg("--data-dir")
        .arg(eval_data())
        .args([
            "eval",
            "--rung",
            "expert",
            "--subject",
            "truck",
            "--agent",
            "claude",
            "--dry-run",
            "--rubric",
            "2,2,1",
        ])
        .env("EMMET_EXPERT_DIR", &expert)
        .output()
        .unwrap();
    let (v, code) = envelope(&run);
    assert_eq!((code, v["error"]["code"].as_str()), (3, Some("PARAM_INVALID")), "{v}");
    assert_eq!(v["error"]["message"], "The expert rung's rubric has 4 scores.", "{v}");
}

/// Rung E's `--score` on a hand session: it reads the chat (the prompt and both photos in one message), checks every
/// photo on this Mac against subjects.toml (the style photo too, not only the first), and holds the pass line at 6 of 8.
#[test]
fn scoring_rung_e_checks_every_photo_and_passes_at_six() {
    let dir = temp_dir("eval-expert-score");
    let expert = expert_dir(&dir);
    let project = dir.join("truck");
    let made = emmet()
        .arg("--data-dir")
        .arg(eval_data())
        .arg("new")
        .arg(&project)
        .output()
        .unwrap();
    assert!(made.status.success(), "{}", emmet_it::text(&made));
    let chat = project.join(".emmet/chat");
    std::fs::create_dir_all(&chat).unwrap();
    std::fs::write(
        chat.join("sessions.json"),
        r#"{"sessions":[{"id":"s1","kind":"claude","started":0}]}"#,
    )
    .unwrap();
    let t0 = 1_800_000_000_000.0_f64;
    let records = [
        serde_json::json!({ "at": t0, "user": "Build this truck in the style of the set.", "photos": ["refs/truck-0123456789ab.jpg", "refs/set-0123456789ab.jpg"] }),
        serde_json::json!({ "at": t0 + 5_000.0, "event": { "type": "tool_call", "id": "t1", "name": "mcp__emmet__run_model", "input": {} } }),
        serde_json::json!({ "at": t0 + 20_000.0, "event": { "type": "tool_result", "id": "t1", "ok": true, "summary": "built" } }),
        serde_json::json!({ "at": t0 + 30_000.0, "event": { "type": "turn_done", "reason": "completed" } }),
    ];
    std::fs::write(
        chat.join("s1.jsonl"),
        records.iter().map(|r| format!("{r}\n")).collect::<String>(),
    )
    .unwrap();
    let score = |rubric: &str| {
        envelope(
            &emmet()
                .arg("--json")
                .arg("--data-dir")
                .arg(eval_data())
                .args([
                    "eval",
                    "--rung",
                    "expert",
                    "--subject",
                    "truck",
                    "--agent",
                    "claude",
                    "--rubric",
                    rubric,
                    "--score",
                ])
                .arg(&project)
                .arg("--out")
                .arg(dir.join("out"))
                .env("EMMET_EXPERT_DIR", &expert)
                .env("EMMET_APP", "/nonexistent/emmet-app")
                .env("EMMET_CLAUDE_BIN", "/nonexistent/claude")
                .output()
                .unwrap(),
        )
    };
    let (v, code) = score("2,1,1,1");
    assert_eq!(
        (code, &v["data"]["pass"]),
        (1, &serde_json::json!(false)),
        "5 of 8 fails: {v}"
    );
    let (v, code) = score("2,2,1,1");
    assert_eq!(
        (code, &v["data"]["pass"]),
        (0, &serde_json::json!(true)),
        "6 of 8 passes: {v}"
    );
    let built = v["data"]["scores"]
        .as_array()
        .unwrap()
        .iter()
        .find(|s| s["name"] == "Built from the photo")
        .unwrap();
    assert_eq!(
        built["detail"], "the session's first message carried its photos: truck (subject), set (style)",
        "{v}"
    );
    // The style photo on this Mac isn't the one subjects.toml names: no score.
    std::fs::write(expert.join("local/set.jpg"), b"another photo").unwrap();
    let (v, code) = score("2,2,1,1");
    assert_eq!((code, v["error"]["code"].as_str()), (3, Some("IO_ERROR")), "{v}");
    assert!(v["error"]["message"].as_str().unwrap().contains("set.jpg"), "{v}");
}

/// A rung E subject with no photo (the police car) is sent its prompt alone, and isn't scored on being built from one;
/// a subject without a prompt, or a photo without a role, is refused when the subjects load. The photo rung keeps its
/// three scores.
#[test]
fn rung_e_subjects_without_photos_and_the_checks_on_load() {
    let _bus = BUS.lock().unwrap_or_else(|e| e.into_inner());
    let dir = temp_dir("eval-expert-prompt");
    let expert = dir.join("expert");
    std::fs::create_dir_all(expert.join("local")).unwrap();
    std::fs::write(
        expert.join("subjects.toml"),
        "[[subject]]\nid = \"car\"\ndescription = \"A police car\"\nparts = [500, 1500]\nprompt = \"Build a police car.\"\n",
    )
    .unwrap();
    let fake = dir.join("fake");
    std::fs::create_dir_all(&fake).unwrap();
    let transcript = emmet_it::repo().join("tests/replay/claude/derived-photo.jsonl");
    std::fs::write(fake.join("claude.scenario"), transcript.display().to_string()).unwrap();
    let run = |args: &[&str]| {
        envelope(
            &emmet()
                .arg("--json")
                .arg("--data-dir")
                .arg(eval_data())
                .args(args)
                .arg("--out")
                .arg(dir.join("out"))
                .arg("--work")
                .arg(dir.join("work"))
                .env("EMMET_FAKE_DIR", &fake)
                .env("EMMET_CLAUDE_BIN", fake_bin("claude"))
                .env("EMMET_EXPERT_DIR", &expert)
                .env("EMMET_APP", "/nonexistent/emmet-app")
                .output()
                .unwrap(),
        )
    };
    let (v, code) = run(&[
        "eval",
        "--rung",
        "expert",
        "--subject",
        "car",
        "--agent",
        "claude",
        "--dry-run",
        "--rubric",
        "2,2,1,1",
    ]);
    assert_eq!(code, 0, "{v}");
    let names: Vec<&str> = v["data"]["scores"]
        .as_array()
        .unwrap()
        .iter()
        .map(|s| s["name"].as_str().unwrap())
        .collect();
    assert!(!names.contains(&"Built from the photo"), "{names:?}");
    let stdin = std::fs::read_to_string(fake.join("stdin.jsonl")).unwrap();
    assert!(
        stdin.contains("Build a police car.") && !stdin.contains(r#""type":"image""#),
        "the prompt alone"
    );

    std::fs::write(
        expert.join("subjects.toml"),
        "[[subject]]\nid = \"car\"\ndescription = \"A police car\"\nparts = [500, 1500]\nimages = [\n  { angle = \"a\", file = \"a.jpg\", sha256 = \"00\" },\n]\n",
    )
    .unwrap();
    let (v, code) = run(&[
        "eval",
        "--rung",
        "expert",
        "--subject",
        "car",
        "--agent",
        "claude",
        "--dry-run",
    ]);
    assert_ne!(code, 0, "{v}");
    assert!(
        v["error"]["message"]
            .as_str()
            .unwrap()
            .ends_with("subject car: has no prompt"),
        "{v}"
    );

    let (v, code) = run(&[
        "eval",
        "--rung",
        "photo",
        "--subject",
        "lamp",
        "--agent",
        "claude",
        "--dry-run",
        "--rubric",
        "2,2,1,1",
    ]);
    assert_eq!(
        (code, v["error"]["message"].as_str()),
        (3, Some("The photo rung's rubric has 3 scores.")),
        "{v}"
    );
}

/// `--score` on a hand session (G2's runs, Barry 2026-11-04): it reads the chat the app kept, times the first draft,
/// sees the request for another angle, takes the rubric, and sends nothing to an agent. It refuses to score when the
/// subject's photos on this Mac aren't the ones subjects.toml names.
#[test]
fn scoring_a_hand_session_reads_its_chat_and_checks_the_photos() {
    let dir = temp_dir("eval-photo-score");
    let photos = photo_dir(&dir);
    let fixture =
        |a: &str| std::fs::read(emmet_it::repo().join(format!("tests/fixtures/photos/angle-{a}.jpg"))).unwrap();
    // A built project with the chat the app keeps: the photo at 0 s, the first build done at 20 s, a turn that ends
    // asking for the side, angle b at 60 s.
    let project = dir.join("truck");
    let made = emmet()
        .arg("--data-dir")
        .arg(eval_data())
        .arg("new")
        .arg(&project)
        .output()
        .unwrap();
    assert!(made.status.success(), "{}", emmet_it::text(&made));
    let chat = project.join(".emmet/chat");
    std::fs::create_dir_all(&chat).unwrap();
    std::fs::write(
        chat.join("sessions.json"),
        r#"{"sessions":[{"id":"s1","kind":"claude","started":0}]}"#,
    )
    .unwrap();
    let t0 = 1_800_000_000_000.0_f64;
    let records = [
        serde_json::json!({ "at": t0, "user": "Build this.", "photos": ["refs/truck-a-0123456789ab.jpg"] }),
        serde_json::json!({ "at": t0 + 1_000.0, "event": { "type": "started", "resume": "r", "model": "claude-opus-5-5", "billing": { "kind": "plan", "name": "max" } } }),
        serde_json::json!({ "at": t0 + 5_000.0, "event": { "type": "tool_call", "id": "t1", "name": "mcp__emmet__run_model", "input": {} } }),
        serde_json::json!({ "at": t0 + 20_000.0, "event": { "type": "tool_result", "id": "t1", "ok": true, "summary": "built" } }),
        serde_json::json!({ "at": t0 + 21_000.0, "event": { "type": "text", "message": "m1", "delta": "A first draft is up. Can you send a photo from the side?" } }),
        serde_json::json!({ "at": t0 + 22_000.0, "event": { "type": "turn_done", "reason": "completed" } }),
        serde_json::json!({ "at": t0 + 60_000.0, "user": "Here's another angle.", "photos": ["refs/truck-b-0123456789ab.jpg"] }),
        serde_json::json!({ "at": t0 + 90_000.0, "event": { "type": "turn_done", "reason": "completed" } }),
    ];
    std::fs::write(
        chat.join("s1.jsonl"),
        records.iter().map(|r| format!("{r}\n")).collect::<String>(),
    )
    .unwrap();
    let score = |rubric: &str| {
        emmet()
            .arg("--json")
            .arg("--data-dir")
            .arg(eval_data())
            .args([
                "eval",
                "--rung",
                "photo",
                "--subject",
                "truck",
                "--agent",
                "claude",
                "--rubric",
                rubric,
                "--score",
            ])
            .arg(&project)
            .arg("--out")
            .arg(dir.join("out"))
            .env("EMMET_PHOTO_DIR", &photos)
            // No render mode: a desktop build beside emmet would open a window for each render.
            .env("EMMET_APP", "/nonexistent/emmet-app")
            // Nothing may start an agent: a CLI that would fail the test if it ran.
            .env("EMMET_CLAUDE_BIN", "/nonexistent/claude")
            .output()
            .unwrap()
    };
    let (v, code) = envelope(&score("1,1,1"));
    assert_eq!(code, 1, "a 3 of 6 rubric fails the subject: {v}");
    let scores = &v["data"]["scores"];
    let detail = |name: &str| {
        scores.as_array().unwrap().iter().find(|s| s["name"] == name).unwrap()["detail"]
            .as_str()
            .unwrap()
            .to_string()
    };
    assert_eq!(
        detail("First draft within a minute"),
        "the first build ran 20 s after the first message (≤ 60 s)"
    );
    assert_eq!(detail("Asked for another angle"), "asked, and got angle b");
    assert_eq!(
        detail("Built from the photo"),
        "the session's first message carried the photo"
    );
    assert_eq!(v["data"]["run"]["billing"], "Max plan", "{v}");
    let (v, code) = envelope(&score("2,1,1"));
    assert_eq!((code, &v["data"]["pass"]), (0, &serde_json::json!(true)), "{v}");
    // A session that opened with words and a reply, the photo after: not built from the photo. A line this build can't
    // read is reported, not passed over.
    let opened = [
        serde_json::json!({ "at": t0, "user": "Can you build from photos?" }),
        serde_json::json!({ "at": t0 + 2_000.0, "event": { "type": "text", "message": "m0", "delta": "Yes: send one." } }),
        serde_json::json!({ "at": t0 + 3_000.0, "event": { "type": "turn_done", "reason": "completed" } }),
        serde_json::json!({ "at": t0 + 4_000.0, "event": { "type": "from_a_newer_emmet" } }),
    ];
    std::fs::write(
        chat.join("s1.jsonl"),
        opened
            .iter()
            .chain(&records)
            .map(|r| format!("{r}\n"))
            .collect::<String>(),
    )
    .unwrap();
    let (v, _) = envelope(&score("2,1,1"));
    let scores = &v["data"]["scores"];
    let built = scores
        .as_array()
        .unwrap()
        .iter()
        .find(|s| s["name"] == "Built from the photo")
        .unwrap();
    assert_eq!(built["pass"], false, "{v}");
    assert!(
        v["data"]["run"]["errors"]
            .to_string()
            .contains("1 line of the chat couldn't be read"),
        "{v}"
    );
    std::fs::write(
        chat.join("s1.jsonl"),
        records.iter().map(|r| format!("{r}\n")).collect::<String>(),
    )
    .unwrap();
    // A photo on this Mac that isn't the one the manifest names: nothing is scored.
    std::fs::write(photos.join("local/truck-b.jpg"), fixture("a")).unwrap();
    let (v, code) = envelope(&score("2,2,2"));
    assert_ne!(code, 0);
    assert!(
        v["error"]["message"].as_str().unwrap().contains("its hash differs"),
        "{v}"
    );
}

/// A variety prompt's hand session (E10: Barry's builds in the app on his plans) is scored with `--score`: from the chat
/// the app kept, its turns, its questions (Barry answered them, which the report says), and its time, which counts
/// Barry's answers too, so its budget is shown, not required. It sends nothing to an agent.
#[test]
fn a_variety_hand_session_is_scored_from_its_chat() {
    let dir = temp_dir("eval-variety-score");
    let project = dir.join("v1-claude-1");
    let made = emmet()
        .arg("--data-dir")
        .arg(eval_data())
        .arg("new")
        .arg(&project)
        .output()
        .unwrap();
    assert!(made.status.success(), "{}", emmet_it::text(&made));
    let chat = project.join(".emmet/chat");
    std::fs::create_dir_all(&chat).unwrap();
    std::fs::write(
        chat.join("sessions.json"),
        r#"{"sessions":[{"id":"s1","kind":"claude","started":0}]}"#,
    )
    .unwrap();
    let t0 = 1_800_000_000_000.0_f64;
    let records = [
        serde_json::json!({ "at": t0, "user": "Build a house on a green 32 x 32 baseplate." }),
        serde_json::json!({ "at": t0 + 5_000.0, "event": { "type": "tool_call", "id": "t1", "name": "mcp__emmet_host__ask_user", "input": {} } }),
        serde_json::json!({ "at": t0 + 6_000.0, "event": { "type": "question", "id": "q1", "question": { "question": "What style?", "options": [] } } }),
        serde_json::json!({ "at": t0 + 9_000.0, "event": { "type": "tool_call", "id": "t2", "name": "mcp__emmet__run_model", "input": {} } }),
        serde_json::json!({ "at": t0 + 20_000.0, "event": { "type": "tool_result", "id": "t2", "ok": true, "summary": "built" } }),
        serde_json::json!({ "at": t0 + 25_000.0, "event": { "type": "text", "delta": "The house is built." } }),
        serde_json::json!({ "at": t0 + 30_000.0 * 60.0, "event": { "type": "turn_done", "reason": "completed" } }),
    ];
    std::fs::write(
        chat.join("s1.jsonl"),
        records.iter().map(|r| format!("{r}\n")).collect::<String>(),
    )
    .unwrap();
    let out = dir.join("out");
    let (v, code) = envelope(
        &emmet()
            .arg("--json")
            .arg("--data-dir")
            .arg(eval_data())
            .args(["eval", "--rung", "V1", "--agent", "claude", "--score"])
            .arg(&project)
            .arg("--out")
            .arg(&out)
            .env("EMMET_APP", "/nonexistent/emmet-app")
            .env("EMMET_CLAUDE_BIN", "/nonexistent/claude")
            .output()
            .unwrap(),
    );
    assert_eq!(code, 0, "{v}");
    let run = &v["data"]["run"];
    assert_eq!(
        (&run["hand"], &run["turns"], &run["ended"]),
        (
            &serde_json::json!(true),
            &serde_json::json!(2),
            &serde_json::json!("completed")
        ),
        "{v}"
    );
    assert_eq!(run["questions"][0][0], "What style?", "{v}");
    let scores = v["data"]["scores"].as_array().unwrap();
    let budget = scores.iter().find(|s| s["name"] == "Budget").unwrap();
    assert_eq!(
        (&budget["required"], &budget["pass"]),
        (&serde_json::json!(false), &serde_json::json!(false)),
        "30 minutes is over the 20-minute budget, but a hand session's time isn't held to it: {v}"
    );
    assert!(scores.iter().any(|s| s["name"] == "Technique use"), "{v}");
    let report = std::fs::read_dir(&out)
        .unwrap()
        .map(|e| e.unwrap().path())
        .find(|p| p.to_string_lossy().ends_with("-variety.md"))
        .expect("a variety report");
    let text = std::fs::read_to_string(report).unwrap();
    assert!(text.contains("Barry's hand sessions in the app on his plans"), "{text}");
    assert!(text.contains("Questions, which Barry answered:"), "{text}");
}

/// The variety eval (E10): builds that share more than half of all their choices (the official model each started
/// from, techniques, the word arguments given them, and main colors) count as alike, and a prompt passes only when no two builds are. Two identical builds and a
/// different one fail; the different pair alone passes, and its section replaces the first in the report.
#[test]
fn variety_counts_two_builds_alike_past_half_their_choices() {
    let dir = temp_dir("eval-variety");
    let out = dir.join("out");
    let build = |name: &str, techniques: &[&str]| {
        let root = dir.join(name);
        let made = emmet()
            .arg("--data-dir")
            .arg(shared_data())
            .args(["new", "--template", "empty"])
            .arg(&root)
            .output()
            .unwrap();
        assert!(made.status.success(), "{}", text(&made));
        let calls: String = techniques
            .iter()
            .map(|t| format!("    from emmet_dsl.techniques import {t}\n    {t}.example(m)\n"))
            .collect();
        std::fs::write(
            root.join("model.py"),
            format!(
                "from emmet_dsl import Model, model\n\n\n@model\ndef house():\n    \"\"\"A test build.\"\"\"\n    \
                 m = Model()\n{calls}    return m\n"
            ),
        )
        .unwrap();
        let (v, code) = emmet_in(&root, &["trust"]);
        assert_eq!(code, 0, "{v}");
        root
    };
    let a = build("v1-claude-1", &["gable_roof", "masonry_wall"]);
    let b = build("v1-claude-2", &["gable_roof", "masonry_wall"]);
    let c = build("v1-codex-1", &["hip_roof", "clapboard_siding"]);
    // The two alike builds started from the same official model (Barry 2026-12-10: the start counts as a choice).
    for root in [&a, &b] {
        let toml = root.join("emmet.toml");
        let mut t = std::fs::read_to_string(&toml).unwrap();
        t.push_str(
            "\n[[credit]]\nset = \"4436-1\"\nname = \"Patrol Car\"\nmodel = \"4436-1/4436 - Car.ldr\"\n\
             file = \"4436-1.mpd\"\nauthor = \"A Builder\"\nlicense = \"CC BY 2.0\"\nsource = \"x\"\nsha256 = \"x\"\n",
        );
        std::fs::write(&toml, t).unwrap();
    }
    let compare = |projects: &[&std::path::Path]| {
        let mut cmd = emmet();
        cmd.arg("--json")
            .arg("--data-dir")
            .arg(shared_data())
            .args(["eval", "--rung", "V1", "--out"])
            .arg(&out)
            .env("EMMET_APP", "/nonexistent/emmet-app");
        for p in projects {
            cmd.arg("--compare").arg(p);
        }
        envelope(&cmd.output().unwrap())
    };
    let (v, code) = compare(&[&a, &b, &c]);
    assert_eq!(code, 1, "two builds alike fail the prompt: {v:#}");
    let pairs = v["data"]["pairs"].as_array().unwrap();
    let alike: Vec<(bool, &str, &str)> = pairs
        .iter()
        .map(|p| (p["alike"] == true, p["a"].as_str().unwrap(), p["b"].as_str().unwrap()))
        .collect();
    assert_eq!(
        alike,
        [
            (true, "v1-claude-1", "v1-claude-2"),
            (false, "v1-claude-1", "v1-codex-1"),
            (false, "v1-claude-2", "v1-codex-1")
        ],
        "{v:#}"
    );
    assert_eq!(
        pairs[0]["shared"], pairs[0]["all"],
        "identical builds share every choice"
    );
    let choices = v["data"]["builds"][0]["choices"].as_array().unwrap();
    assert!(
        choices.contains(&serde_json::json!("technique:gable_roof")),
        "{choices:?}"
    );
    assert!(
        choices.contains(&serde_json::json!("start:4436-1/4436 - Car.ldr")),
        "{choices:?}"
    );
    assert!(
        choices.iter().any(|c| c.as_str().unwrap().starts_with("color:")),
        "{choices:?}"
    );

    let (v, code) = compare(&[&a, &c]);
    assert_eq!(code, 0, "{v:#}");
    assert_eq!(v["data"]["pass"], true);
    let report = std::fs::read_dir(&out)
        .unwrap()
        .map(|e| e.unwrap().path())
        .find(|p| p.to_string_lossy().ends_with("-variety.md"))
        .unwrap();
    let text = std::fs::read_to_string(report).unwrap();
    assert_eq!(text.matches("<!-- eval:V1-compare -->").count(), 1, "{text}");
    assert!(text.contains("no two alike") && !text.contains("some alike"), "{text}");
}

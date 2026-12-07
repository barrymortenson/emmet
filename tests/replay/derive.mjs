#!/usr/bin/env node
// SPDX-License-Identifier: AGPL-3.0-or-later
// Builds the derived replay fixtures (tests/replay/{claude,codex}/derived-*.jsonl) from 0B's recordings: the flows
// that use Emmet's real tools (edit, run_model, ask_user) and the failure cases 1C's replay tests need (a crash
// mid-stream, a malformed line, an unknown event, a question canceled by Stop, a redirect sent as the next turn), and
// 1E's ChatGPT plan usage limit and a CLI that echoes its access token.
// Every line is one of 0B's, cloned and changed only where this script says; each file's meta line names its source.
// The fakes call the real MCP servers, so a tool result here is a placeholder the fake replaces.
//
// Usage: node tests/replay/derive.mjs   (rewrites the derived files; the replay tests read them)
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const here = fileURLToPath(new URL(".", import.meta.url));
// What the rung 1 runs write: the cottage template, the hand-written rung 1 reference (1D's emmet eval dry run).
// The cottage template's code without its comment lines: the fixtures need the model, and the comments credit people by
// name (a fixture may not carry one).
const cottage = readFileSync(join(here, "../../crates/emmet-core/templates/cottage/model.py"), "utf8")
  .split("\n")
  .filter((l) => !l.trim().startsWith("#"))
  .join("\n");
// Rung 1's prompt: the quoted lines of its own section only (up to the next heading), not the rungs after it.
const rung1 = readFileSync(join(here, "../../docs/spec/ladder.md"), "utf8")
  .split("## Rung 1")[1]
  .split("\n## ")[0]
  .split("\n")
  .filter((l) => l.startsWith(">"))
  .map((l) => l.slice(1).trim())
  .join(" ");
const style = {
  question: "Which style should the cottage have?",
  header: "Style",
  options: [
    { label: "Classic: tan walls and a dark red roof", description: "Recommended" },
    { label: "Modern: white walls and a black roof" },
  ],
};
// The fix-a-finding flow (1D): what "Ask agent to fix" sends for broken-collision's F-0001, and the fix.
const askFix =
  "Fix F-0001 (collision, parts wall/a, wall/b at model.py:10, model.py:11): wall/a (Brick 2 x 4) and wall/b (Brick 2 x 4) " +
  "overlap by 1 stud. They share 1 stud side by side. Move wall/b by 1 stud, or use a shorter part. Then run validate again.";
const before = '    m.add("3001", "Blue", at=(1, 0, 1), id="wall/b")';
const after = '    m.add("3001", "Blue", at=(2, 0, 1), id="wall/b")';
const fixed = "Fixed F-0001: wall/b now starts at x=2, beside wall/a. validate reports 0 findings.";
// The v1 summary's fix (3A): replay-floating-step-order's tower brick a plate too high, and its lamp's step before the
// post's: lower the brick, then put the post's step first.
const askCheck = "Validate the model and fix what it finds.";
const floatBefore = '        m.add("3001", "Red", at=(0, 0, 5), id="tower/2")';
const floatAfter = '        m.add("3001", "Red", at=(0, 0, 4), id="tower/2")';
const stepsBefore =
  '    with m.step("Lamp"):\n        m.add("3024", "Yellow", at=(5, 5, 4), id="lamp")\n' +
  '    with m.step("Post"):\n        m.add("3005", "Black", at=(5, 5, 1), id="post")';
const stepsAfter =
  '    with m.step("Post"):\n        m.add("3005", "Black", at=(5, 5, 1), id="post")\n' +
  '    with m.step("Lamp"):\n        m.add("3024", "Yellow", at=(5, 5, 4), id="lamp")';
const fixedTwo = "Fixed both: tower/2 sits on tower/1 now, and the post goes in before the lamp. validate reports 0 findings.";
const finished = "The cottage is up: 8 x 6 studs, 6 bricks tall, 93 parts, 0 errors. Sliders: width, depth, wall rows, wall color, roof color, chimney.";
const load = (cli, name) =>
  readFileSync(join(here, cli, `${name}.jsonl`), "utf8")
    .split("\n")
    .filter(Boolean)
    .map((l) => JSON.parse(l));
const clone = (v) => structuredClone(v);
const save = (cli, name, from, what, lines) => {
  const meta = clone(lines[0]);
  meta.msg.meta = { ...meta.msg.meta, scenario: name, derived_from: from, what };
  const out = [meta, ...lines.slice(1)];
  writeFileSync(join(here, cli, `derived-${name}.jsonl`), out.map((l) => JSON.stringify(l)).join("\n") + "\n");
};
const pick = (lines, pred, nth = 0) => {
  const found = lines.filter(pred);
  if (!found[nth]) throw new Error(`no line #${nth} matches ${pred}`);
  return clone(found[nth]);
};
// The photo rung's dry run (4D): a first draft from angle a that ends asking for another angle, as the doctrine says,
// then angle b as the next turn, run, and validate. The photos are placeholders, as transcripts keep them.
const askAngle = "A first draft is up: 93 parts, 0 errors, with the depth a guess. Can you send a photo from the side?";
const fromBoth = "Built it from both photos: 93 parts, 0 errors. Sliders: width, depth, wall rows, wall color, roof color, chimney.";
// Starting from an official model (E7, D-61): find the closest, start from one, run it.
const askPolice = "Build a police car.";
const officialArgs = { words: "patrol car", kind: "vehicle", limit: 3 };
const startArgs = { model: "4436-1/4436 - Car.ldr" };
const startedText = "Started from LEGO 4436-1 Patrol Car's car: 61 parts, 0 errors. Recoloring it next.";
// The review (E5, D-60): after the first full draft, compare the photo with the model from its angle.
const compareArgs = { yaw: 30, pitch: 15, size: 128 };
const reviewed = "Compared it with your photo: the roof is steeper than the photo's, and the door sits further left. Fixing both next.";
const exit = (code, crash = false) => ({ t: 0, dir: "note", msg: { exit: { code, signal: null, ...(crash && { crash }) } } });

// ---------------------------------------------------------------------------------------------------------- Claude
{
  const call = load("claude", "tool-call");
  const plain = load("claude", "plain-turn");
  const interrupt = load("claude", "interrupt");
  const meta = pick(call, (l) => l.msg.meta);
  const init = pick(call, (l) => l.msg.type === "system" && l.msg.subtype === "init");
  const user = (text) => ({ t: 0, dir: "in", msg: { type: "user", message: { role: "user", content: text } } });
  const use = (msg, id, name, input) => {
    const l = pick(call, (l) => l.msg.type === "assistant" && l.msg.message.content[0].type === "tool_use");
    l.msg.message.id = msg;
    l.msg.message.content = [{ type: "tool_use", id, name, input }];
    return l;
  };
  const result = (id, content) => {
    const l = pick(call, (l) => l.dir === "out" && l.msg.type === "user");
    l.msg.message.content = [{ type: "tool_result", tool_use_id: id, content }];
    delete l.msg.tool_use_result;
    delete l.msg.tool_result_meta;
    return l;
  };
  const text = (msg, t) => {
    const l = pick(call, (l) => l.msg.type === "assistant" && l.msg.message.content[0].type === "text");
    l.msg.message.id = msg;
    l.msg.message.content = [{ type: "text", text: t }];
    return l;
  };
  const done = (t) => {
    const l = pick(call, (l) => l.msg.type === "result");
    l.msg.result = t;
    return l;
  };
  const search = (msg, id, tool) => [
    use(msg, id, "ToolSearch", { query: `select:${tool}`, max_results: 5 }),
    result(id, [{ type: "tool_reference", tool_name: tool }]),
  ];
  const placeholder = [{ type: "text", text: "(the fake replaces this with the real tool result)" }];

  save("claude", "build", "tool-call.jsonl, permissions.jsonl", "an Edit to model.py, then the real run_model", [
    meta,
    user("Make the row 10 bricks wide, then build it."),
    init,
    use("msg_0001", "toolu_edit", "Edit", {
      file_path: "<WS>/project/model.py",
      old_string: "WIDTH = 8",
      new_string: "WIDTH = 10",
      replace_all: false,
    }),
    result("toolu_edit", "The file <WS>/project/model.py has been updated successfully."),
    ...search("msg_0002", "toolu_search", "mcp__emmet__run_model"),
    use("msg_0003", "toolu_run", "mcp__emmet__run_model", {}),
    result("toolu_run", placeholder),
    text("msg_0004", "Built it: the row is 10 bricks wide now."),
    done("Built it: the row is 10 bricks wide now."),
    exit(0),
  ]);

  // Rung 1 through emmet eval (1D): a style question, the whole model written at once, run, validate.
  save("claude", "rung1", "tool-call.jsonl", "rung 1's prompt: a question, model.py written, run_model, validate", [
    meta,
    user(rung1),
    init,
    ...search("msg_0001", "toolu_search1", "mcp__emmet_host__ask_user"),
    use("msg_0002", "toolu_ask", "mcp__emmet_host__ask_user", style),
    result("toolu_ask", placeholder),
    use("msg_0003", "toolu_write", "Write", { file_path: "<WS>/project/model.py", content: cottage }),
    result("toolu_write", "File created successfully at: <WS>/project/model.py"),
    ...search("msg_0004", "toolu_search2", "mcp__emmet__run_model"),
    use("msg_0005", "toolu_run", "mcp__emmet__run_model", {}),
    result("toolu_run", placeholder),
    use("msg_0006", "toolu_validate", "mcp__emmet__validate", {}),
    result("toolu_validate", placeholder),
    text("msg_0007", finished),
    done(finished),
    exit(0),
  ]);

  const photoUser = (text, angle) => ({
    t: 0,
    dir: "in",
    msg: {
      type: "user",
      message: {
        role: "user",
        content: [
          { type: "image", source: { type: "base64", media_type: "image/jpeg", data: `<image sha256:angle-${angle} 0 bytes>` } },
          { type: "text", text },
        ],
      },
    },
  });
  // The agent looks at the photo again in refs/ (the doctrine says to), and Claude Code hands it back as an image
  // block, with its bytes in tool_use_result too: the transcript keeps neither (4D).
  const looked = (() => {
    const jpeg = "/9j/2Q=="; // FF D8 FF D9
    const l = result("toolu_look", [{ type: "image", source: { type: "base64", media_type: "image/jpeg", data: jpeg } }]);
    l.msg.tool_use_result = { type: "image", file: { base64: jpeg, type: "image/jpeg", originalSize: 4 } };
    return l;
  })();
  save("claude", "photo", "tool-call.jsonl", "the photo rung: angle a, a look at it in refs/, a first draft, a request for another angle; angle b, run, validate", [
    meta,
    photoUser("Build this.", "a"),
    init,
    use("msg_0000", "toolu_look", "Read", { file_path: "<WS>/project/refs/photo.jpg" }),
    looked,
    use("msg_0001", "toolu_write", "Write", { file_path: "<WS>/project/model.py", content: cottage }),
    result("toolu_write", "File created successfully at: <WS>/project/model.py"),
    ...search("msg_0002", "toolu_search1", "mcp__emmet__run_model"),
    use("msg_0003", "toolu_run1", "mcp__emmet__run_model", {}),
    result("toolu_run1", placeholder),
    text("msg_0004", askAngle),
    done(askAngle),
    photoUser("Here's another angle.", "b"),
    init,
    use("msg_0005", "toolu_run2", "mcp__emmet__run_model", {}),
    result("toolu_run2", placeholder),
    ...search("msg_0006", "toolu_search2", "mcp__emmet__validate"),
    use("msg_0007", "toolu_validate", "mcp__emmet__validate", {}),
    result("toolu_validate", placeholder),
    text("msg_0008", fromBoth),
    done(fromBoth),
    exit(0),
  ]);

  save("claude", "compare", "tool-call.jsonl", "the review: a photo, model.py written, run, compare from the photo's angle", [
    meta,
    photoUser("Build this.", "a"),
    init,
    use("msg_0001", "toolu_write", "Write", { file_path: "<WS>/project/model.py", content: cottage }),
    result("toolu_write", "File created successfully at: <WS>/project/model.py"),
    ...search("msg_0002", "toolu_search1", "mcp__emmet__run_model"),
    use("msg_0003", "toolu_run", "mcp__emmet__run_model", {}),
    result("toolu_run", placeholder),
    ...search("msg_0004", "toolu_search2", "mcp__emmet__compare"),
    use("msg_0005", "toolu_compare", "mcp__emmet__compare", compareArgs),
    result("toolu_compare", placeholder),
    text("msg_0006", reviewed),
    done(reviewed),
    exit(0),
  ]);

  save("claude", "official", "tool-call.jsonl", "official models: find the closest, start from one, run it", [
    meta,
    user(askPolice),
    init,
    ...search("msg_0001", "toolu_search1", "mcp__emmet__official_models"),
    use("msg_0002", "toolu_official", "mcp__emmet__official_models", officialArgs),
    result("toolu_official", placeholder),
    ...search("msg_0003", "toolu_search2", "mcp__emmet__start_from"),
    use("msg_0004", "toolu_start", "mcp__emmet__start_from", startArgs),
    result("toolu_start", placeholder),
    ...search("msg_0005", "toolu_search3", "mcp__emmet__run_model"),
    use("msg_0006", "toolu_run", "mcp__emmet__run_model", {}),
    result("toolu_run", placeholder),
    text("msg_0007", startedText),
    done(startedText),
    exit(0),
  ]);

  save("claude", "fix-collision", "tool-call.jsonl", "a finding sent by Ask agent to fix: validate, an Edit at its line, run, validate", [
    meta,
    user(askFix),
    init,
    ...search("msg_0001", "toolu_search1", "mcp__emmet__validate"),
    use("msg_0002", "toolu_validate1", "mcp__emmet__validate", {}),
    result("toolu_validate1", placeholder),
    use("msg_0003", "toolu_edit", "Edit", {
      file_path: "<WS>/project/model.py",
      old_string: before,
      new_string: after,
      replace_all: false,
    }),
    result("toolu_edit", "The file <WS>/project/model.py has been updated successfully."),
    use("msg_0004", "toolu_run", "mcp__emmet__run_model", {}),
    result("toolu_run", placeholder),
    use("msg_0005", "toolu_validate2", "mcp__emmet__validate", {}),
    result("toolu_validate2", placeholder),
    text("msg_0006", fixed),
    done(fixed),
    exit(0),
  ]);

  save("claude", "fix-floating-step-order", "tool-call.jsonl", "validate's v1 summary, two Edits as its hints say, run, validate", [
    meta,
    user(askCheck),
    init,
    ...search("msg_0001", "toolu_search1", "mcp__emmet__validate"),
    use("msg_0002", "toolu_validate1", "mcp__emmet__validate", {}),
    result("toolu_validate1", placeholder),
    use("msg_0003", "toolu_edit1", "Edit", {
      file_path: "<WS>/project/model.py",
      old_string: floatBefore,
      new_string: floatAfter,
      replace_all: false,
    }),
    result("toolu_edit1", "The file <WS>/project/model.py has been updated successfully."),
    use("msg_0004", "toolu_edit2", "Edit", {
      file_path: "<WS>/project/model.py",
      old_string: stepsBefore,
      new_string: stepsAfter,
      replace_all: false,
    }),
    result("toolu_edit2", "The file <WS>/project/model.py has been updated successfully."),
    use("msg_0005", "toolu_run", "mcp__emmet__run_model", {}),
    result("toolu_run", placeholder),
    use("msg_0006", "toolu_validate2", "mcp__emmet__validate", {}),
    result("toolu_validate2", placeholder),
    text("msg_0007", fixedTwo),
    done(fixedTwo),
    exit(0),
  ]);

  const ask = {
    question: "How tall should the wall be?",
    header: "Height",
    options: [
      { label: "6 bricks", description: "Recommended: the cottage's height" },
      { label: "3 bricks", description: "A garden wall" },
    ],
  };
  const asking = [
    meta,
    user("Build a wall."),
    init,
    ...search("msg_0001", "toolu_search", "mcp__emmet_host__ask_user"),
    use("msg_0002", "toolu_ask", "mcp__emmet_host__ask_user", ask),
    result("toolu_ask", placeholder),
  ];
  save("claude", "ask-user", "tool-call.jsonl", "a real ask_user question, answered in the same turn", [
    ...asking,
    text("msg_0003", "Six bricks tall, then."),
    done("Six bricks tall, then."),
    exit(0),
  ]);
  // Stop while the question is open: the question is answered "stopped", then the interrupt lands (interrupt.jsonl).
  const tail = interrupt.slice(interrupt.findIndex((l) => l.dir === "in" && l.msg.type === "control_request"));
  // The tail's own rejected tool result (its block call) has no place here: the interrupted call was ask_user.
  save("claude", "ask-user-stopped", "tool-call.jsonl, interrupt.jsonl", "Stop while a question card is open", [
    ...asking,
    ...tail.filter((l) => l.dir !== "stub" && !(l.msg.type === "user" && Array.isArray(l.msg.message?.content))),
  ]);

  // A crash mid-turn (the CLI dies during a tool call), then a second process resumes the session.
  const upTo = call.findIndex((l) => l.msg.type === "assistant" && l.msg.message.content[0].name === "mcp__emmet__ping");
  const second = clone(plain);
  save("claude", "crash-mid-stream", "tool-call.jsonl, plain-turn.jsonl", "the CLI exits mid-turn; resume works", [
    ...call.slice(0, upTo + 1).filter((l) => l.dir !== "stub"),
    { t: 0, dir: "err", msg: "Error: the fake agent crashed on purpose (derived-crash-mid-stream)" },
    exit(1, true),
    ...second,
  ]);

  const firstOut = plain.findIndex((l) => l.dir === "out");
  save("claude", "malformed-line", "plain-turn.jsonl", "a line that isn't JSON mid-stream", [
    ...plain.slice(0, firstOut + 1),
    { t: 0, dir: "raw", msg: '{"type":"assistant","message":{' },
    ...plain.slice(firstOut + 1),
  ]);
  save("claude", "unknown-event", "plain-turn.jsonl", "event types Emmet doesn't know", [
    ...plain.slice(0, firstOut + 1),
    { t: 0, dir: "out", msg: { type: "brand_new_event", detail: "from a future Claude Code" } },
    { t: 0, dir: "out", msg: { type: "system", subtype: "brand_new_subtype" } },
    ...plain.slice(firstOut + 1),
  ]);

  // The same turn twice: a redirect sent while the first turn streams goes out as the second.
  const end = plain.findIndex((l) => l.dir === "note" && l.msg.exit);
  const turn = plain.slice(plain.findIndex((l) => l.dir === "in"), end);
  save("claude", "next-turn", "plain-turn.jsonl", "a redirect delivered as the next turn", [
    ...plain.slice(0, end),
    ...clone(turn),
    plain[end],
  ]);
}

// ----------------------------------------------------------------------------------------------------------- Codex
{
  const call = load("codex", "tool-call");
  const plain = load("codex", "plain-turn");
  const untrusted = load("codex", "permissions-untrusted");
  const interrupt = load("codex", "interrupt");
  const resume = load("codex", "resume");
  const is = (l, method, type) => l.msg.method === method && (!type || l.msg.params?.item?.type === type);
  // tool-call.jsonl up to (not including) its MCP tool call, and from its final agent message on.
  const start = call.findIndex((l) => is(l, "item/started", "mcpToolCall"));
  const finalMsg = call.findIndex(
    (l) => is(l, "item/started", "agentMessage") && l.msg.params.item.phase === "final_answer",
  );
  const head = call.slice(0, start);
  const finish = (text) =>
    call
      .slice(finalMsg)
      .filter((l) => l.dir !== "stub" && l.msg.method !== "item/agentMessage/delta")
      .map((l) => {
        const c = clone(l);
        if (is(c, "item/completed", "agentMessage")) c.msg.params.item.text = text;
        if (c.msg.method === "turn/completed") c.msg.params.turn.items = [];
        return c;
      });
  // One MCP tool call as tool-call.jsonl made it: started, the tool-call elicitation and its answer, resolved,
  // completed (a placeholder the fake replaces), with the server, tool, and arguments changed.
  const tool = (server, name, args, n) => {
    const lines = call.slice(start, finalMsg).filter((l) => l.dir !== "stub" && !is(l, "item/started", "reasoning"));
    return lines
      .filter((l) => !is(l, "item/completed", "reasoning"))
      .map((l) => {
        const c = clone(l);
        const item = c.msg.params?.item;
        if (item?.type === "mcpToolCall") {
          Object.assign(item, { id: `exec-tool-${n}`, server, tool: name, arguments: args });
          if (c.msg.method === "item/completed") item.result = { content: [{ type: "text", text: "(placeholder)" }] };
        }
        if (c.msg.method === "mcpServer/elicitation/request") {
          c.msg.id = 100 + n;
          c.msg.params.serverName = server;
        }
        if (c.dir === "in" && !c.msg.method) c.msg.id = 100 + n;
        if (c.msg.method === "serverRequest/resolved") c.msg.params.requestId = 100 + n;
        return c;
      });
  };
  const turnText = (lines, text) =>
    lines.map((l) => {
      const c = clone(l);
      if (c.dir === "in" && c.msg.method === "turn/start") c.msg.params.input = [{ type: "text", text }];
      return c;
    });
  const change = untrusted
    .filter((l) => (is(l, "item/started", "fileChange") || is(l, "item/completed", "fileChange")))
    .slice(0, 2);

  save("codex", "build", "tool-call.jsonl, permissions-untrusted.jsonl", "a fileChange to model.py, then the real run_model", [
    ...turnText(head, "Make the row 10 bricks wide, then build it."),
    ...change,
    ...tool("emmet", "run_model", {}, 1),
    ...finish("Built it: the row is 10 bricks wide now."),
  ]);
  const ask = {
    question: "How tall should the wall be?",
    header: "Height",
    options: [
      { label: "6 bricks", description: "Recommended: the cottage's height" },
      { label: "3 bricks", description: "A garden wall" },
    ],
  };
  // Rung 1 through emmet eval (1D): a style question, model.py written whole (an add), run, validate.
  const write = change.map((l) => {
    const c = clone(l);
    c.msg.params.item.changes = [{ path: "<WS>/project/model.py", kind: { type: "add" }, diff: cottage }];
    return c;
  });
  save("codex", "rung1", "tool-call.jsonl, permissions-untrusted.jsonl", "rung 1's prompt: a question, model.py written, run_model, validate", [
    ...turnText(head, rung1),
    ...tool("emmet_host", "ask_user", style, 1),
    ...write,
    ...tool("emmet", "run_model", {}, 2),
    ...tool("emmet", "validate", {}, 3),
    ...finish(finished),
  ]);
  const photoTurn = (lines, text, angle) =>
    lines.map((l) => {
      const c = clone(l);
      if (c.dir === "in" && c.msg.method === "turn/start")
        c.msg.params.input = [
          { type: "localImage", path: `<WS>/project/refs/angle-${angle}.jpg` },
          { type: "text", text },
        ];
      return c;
    });
  // The second turn: turn/start again, with every request id after the first turn's.
  const photoAt = head.findIndex((l) => l.dir === "in" && l.msg.method === "turn/start");
  const shift = (lines, by) =>
    lines.map((l) => {
      const c = clone(l);
      if (c.dir === "in" && c.msg.id != null) c.msg.id += by;
      if (c.dir === "out" && c.msg.id != null && !c.msg.method) c.msg.id += by;
      return c;
    });
  const firstEnd = finish(askAngle).filter((l) => !(l.dir === "note" && l.msg.exit));
  save("codex", "photo", "tool-call.jsonl, permissions-untrusted.jsonl", "the photo rung: angle a, a first draft, a request for another angle; angle b, run, validate", [
    ...photoTurn(head, "Build this.", "a"),
    ...write,
    ...tool("emmet", "run_model", {}, 1),
    ...firstEnd,
    ...shift(photoTurn(head.slice(photoAt), "Here's another angle.", "b"), 10),
    ...tool("emmet", "run_model", {}, 2),
    ...tool("emmet", "validate", {}, 3),
    ...finish(fromBoth),
  ]);
  save("codex", "official", "tool-call.jsonl, permissions-untrusted.jsonl", "official models: find the closest, start from one, run it", [
    ...turnText(head, askPolice),
    ...tool("emmet", "official_models", officialArgs, 1),
    ...tool("emmet", "start_from", startArgs, 2),
    ...tool("emmet", "run_model", {}, 3),
    ...finish(startedText),
  ]);
  save("codex", "compare", "tool-call.jsonl, permissions-untrusted.jsonl", "the review: a photo, model.py written, run, compare from the photo's angle", [
    ...photoTurn(head, "Build this.", "a"),
    ...write,
    ...tool("emmet", "run_model", {}, 1),
    ...tool("emmet", "compare", compareArgs, 2),
    ...finish(reviewed),
  ]);
  const edit = change.map((l) => {
    const c = clone(l);
    c.msg.params.item.changes = [
      { path: "<WS>/project/model.py", kind: { type: "update", move_path: null }, diff: `@@ -11 +11 @@\n-${before}\n+${after}\n` },
    ];
    return c;
  });
  save("codex", "fix-collision", "tool-call.jsonl, permissions-untrusted.jsonl", "a finding sent by Ask agent to fix: validate, a fileChange at its line, run, validate", [
    ...turnText(head, askFix),
    ...tool("emmet", "validate", {}, 1),
    ...edit,
    ...tool("emmet", "run_model", {}, 2),
    ...tool("emmet", "validate", {}, 3),
    ...finish(fixed),
  ]);
  const lines = (t) => t.split("\n").map((l) => `-${l}`).join("\n");
  const plus = (t) => t.split("\n").map((l) => `+${l}`).join("\n");
  const twoEdits = change.map((l) => {
    const c = clone(l);
    c.msg.params.item.changes = [
      {
        path: "<WS>/project/model.py",
        kind: { type: "update", move_path: null },
        diff: `@@ -14 +14 @@\n-${floatBefore}\n+${floatAfter}\n@@ -15,4 +15,4 @@\n${lines(stepsBefore)}\n${plus(stepsAfter)}\n`,
      },
    ];
    return c;
  });
  save("codex", "fix-floating-step-order", "tool-call.jsonl, permissions-untrusted.jsonl", "validate's v1 summary, a fileChange as its hints say, run, validate", [
    ...turnText(head, askCheck),
    ...tool("emmet", "validate", {}, 1),
    ...twoEdits,
    ...tool("emmet", "run_model", {}, 2),
    ...tool("emmet", "validate", {}, 3),
    ...finish(fixedTwo),
  ]);
  save("codex", "ask-user", "tool-call.jsonl", "a real ask_user question, answered in the same turn", [
    ...turnText(head, "Build a wall."),
    ...tool("emmet_host", "ask_user", ask, 1),
    ...finish("Six bricks tall, then."),
  ]);
  // Stop with the question open: ask_user returns "stopped" (its item completes), then turn/interrupt lands
  // (interrupt.jsonl's interrupt and the interrupted turn's end).
  const asked = tool("emmet_host", "ask_user", ask, 1);
  const from = interrupt.findIndex((l) => l.dir === "in" && l.msg.method === "turn/interrupt");
  // interrupt.jsonl's thread and turn ids, changed to tool-call.jsonl's.
  const ids = (lines) => [
    lines.find((l) => l.msg.method === "turn/started").msg.params.threadId,
    lines.find((l) => l.msg.method === "turn/started").msg.params.turn.id,
  ];
  const [fromThread, fromTurn] = ids(interrupt);
  const [toThread, toTurn] = ids(call);
  const stopTail = interrupt
    .slice(from)
    .filter((l) => l.dir !== "stub" && !(l.msg.method === "item/completed" && l.msg.params.item.type === "mcpToolCall"))
    .map((l) => JSON.parse(JSON.stringify(l).replaceAll(fromThread, toThread).replaceAll(fromTurn, toTurn)));
  save("codex", "ask-user-stopped", "tool-call.jsonl, interrupt.jsonl", "Stop while a question card is open", [
    ...turnText(head, "Build a wall."),
    ...asked,
    ...stopTail,
  ]);

  // A crash during the tool call, then resume.jsonl's second process (thread/resume).
  const resumed = resume.slice(resume.findIndex((l, i) => i > 0 && l.msg.meta));
  save("codex", "crash-mid-stream", "tool-call.jsonl, resume.jsonl", "the app-server exits mid-turn; resume works", [
    ...call.slice(0, start + 1).filter((l) => l.dir !== "stub"),
    { t: 0, dir: "err", msg: "Error: the fake agent crashed on purpose (derived-crash-mid-stream)" },
    exit(1, true),
    ...resumed,
  ]);

  const turnStarted = plain.findIndex((l) => l.msg.method === "turn/started");
  save("codex", "malformed-line", "plain-turn.jsonl", "a line that isn't JSON mid-stream", [
    ...plain.slice(0, turnStarted + 1),
    { t: 0, dir: "raw", msg: '{"method":"item/started","params":{' },
    ...plain.slice(turnStarted + 1),
  ]);
  save("codex", "unknown-event", "plain-turn.jsonl", "a notification and an item type Emmet doesn't know", [
    ...plain.slice(0, turnStarted + 1),
    { t: 0, dir: "out", msg: { method: "brand/newNotification", params: { detail: "from a future Codex" } } },
    { t: 0, dir: "out", msg: { method: "item/started", params: { item: { type: "brandNewItem", id: "x1" } } } },
    ...plain.slice(turnStarted + 1),
  ]);

  // The same turn twice: the second turn/start carries the redirect.
  const end = plain.findIndex((l) => l.dir === "note" && l.msg.exit);
  const turnAt = plain.findIndex((l) => l.dir === "in" && l.msg.method === "turn/start");
  const again = plain.slice(turnAt, end).map((l) => {
    const c = clone(l);
    if (c.dir === "in" && c.msg.id != null) c.msg.id += 10;
    if (c.dir === "out" && c.msg.id != null && !c.msg.method) c.msg.id += 10;
    return c;
  });
  save("codex", "next-turn", "plain-turn.jsonl", "a redirect delivered as the next turn", [
    ...plain.slice(0, end),
    ...again,
    plain[end],
  ]);

  // 1E: the Responses API's ChatGPT plan usage-limit error (OpenAI's errors-and-recovery page: HTTP 429,
  // subscription_sharing_usage_limit_exceeded), where 0B's key hit "Quota exceeded".
  const limit =
    'unexpected status 429 Too Many Requests: {"error":{"code":"subscription_sharing_usage_limit_exceeded",' +
    '"message":"ChatGPT plan usage limit reached.","param":null,"type":"usage_limit"}}, url: ' +
    "https://api.openai.com/v1/responses, request id: req_plan_limit_1";
  const planError = (e) => ({ ...e, message: limit, codexErrorInfo: { responseStreamConnectionFailed: { httpStatusCode: 429 } } });
  save(
    "codex",
    "plan-usage-limit",
    "quota-exceeded.jsonl",
    "the ChatGPT plan's usage-limit error (429, subscription_sharing_usage_limit_exceeded)",
    load("codex", "quota-exceeded").map((l) => {
      const c = clone(l);
      if (c.msg.method === "error") c.msg.params.error = planError(c.msg.params.error);
      if (c.msg.method === "turn/completed") c.msg.params.turn.error = planError(c.msg.params.turn.error);
      return c;
    }),
  );

  // 1E's leak test: the CLI echoes the access token it was given (the fake fills in <ACCESS_TOKEN>) on stderr, in an
  // error, and in the agent's text, the three ways a token could reach the transcript or the chat.
  const delta = pick(plain, (l) => l.msg.method === "item/agentMessage/delta");
  const echoText = clone(delta);
  echoText.msg.params.delta = " (your token is <ACCESS_TOKEN>)";
  const turnId = delta.msg.params.turnId;
  save("codex", "plan-echo-token", "plain-turn.jsonl", "the CLI echoes its ACCESS_TOKEN on stderr, in an error, and in text", [
    ...plain.slice(0, turnStarted + 1),
    { t: 0, dir: "err", msg: "request failed: Authorization: Bearer <ACCESS_TOKEN>" },
    {
      t: 0,
      dir: "out",
      msg: {
        method: "error",
        params: {
          error: { message: "token <ACCESS_TOKEN> was slow", codexErrorInfo: "other", additionalDetails: null },
          willRetry: false,
          threadId: delta.msg.params.threadId,
          turnId,
        },
      },
    },
    ...plain.slice(turnStarted + 1).flatMap((l) => (l === plain.find((x) => x.msg.method === "item/agentMessage/delta") ? [l, echoText] : [l])),
  ]);
  // A turn that outlives its ChatGPT token: OpenAI refuses it mid-turn (401 token_expired, where 0B's key got
  // invalid_api_key), the turn fails, and the restarted app-server resumes the thread and finishes the turn Emmet
  // asks it to carry on with (resume.jsonl's second process).
  const expired =
    "unexpected status 401 Unauthorized: Provided authentication token is expired. Please try signing in again., url: " +
    "https://api.openai.com/v1/responses, request id: req_plan_expired_1, auth error: 401, auth error code: token_expired";
  const expire = (e) => (e ? { ...e, message: e.message.startsWith("Reconnecting") ? e.message : expired, additionalDetails: expired } : e);
  const expiredTurn = load("codex", "auth-401").map((l) => {
    const c = clone(l);
    if (c.msg.method === "error") c.msg.params.error = expire(c.msg.params.error);
    if (c.msg.method === "turn/completed") c.msg.params.turn.error = expire(c.msg.params.turn.error);
    return c;
  });
  save("codex", "plan-token-expired", "auth-401.jsonl + resume.jsonl", "a ChatGPT plan turn whose token expires mid-turn, then the resumed thread", [
    ...expiredTurn,
    ...resumed,
  ]);
  // The user stops a turn whose sign-in was just refused: the turn ends interrupted, and the sign-in error still shows.
  save("codex", "plan-token-expired-stopped", "auth-401.jsonl", "a sign-in refused, then the turn ends interrupted", [
    ...expiredTurn.map((l) => {
      if (l.msg.method !== "turn/completed") return l;
      const c = clone(l);
      c.msg.params.turn.status = "interrupted";
      c.msg.params.turn.error = null;
      return c;
    }),
  ]);
  // The renewed token is refused too: the restarted app-server resumes the same thread, and its carry-on turn fails
  // the same way. Emmet carries on once, then the turn ends on the error rather than renew again.
  const threadId = expiredTurn.find((l) => l.msg.method === "turn/start").msg.params.threadId;
  save("codex", "plan-token-refused-again", "auth-401.jsonl", "a carry-on whose renewed token is refused again", [
    ...expiredTurn,
    ...expiredTurn.map((l) =>
      l.dir === "in" && l.msg.method === "thread/start" ? { ...l, msg: { ...l.msg, method: "thread/resume", params: { threadId } } } : l,
    ),
  ]);

  // The same CLI crashes mid-turn right after printing the token: the crash report quotes its last stderr lines.
  save("codex", "plan-echo-token-crash", "plain-turn.jsonl", "the CLI prints its ACCESS_TOKEN on stderr, then crashes", [
    ...plain.slice(0, turnStarted + 1),
    { t: 0, dir: "err", msg: "fatal: request with Authorization: Bearer <ACCESS_TOKEN> failed" },
    exit(1, true),
  ]);
}
console.log("derive: ok");

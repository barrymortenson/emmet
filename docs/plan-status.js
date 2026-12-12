// SPDX-License-Identifier: AGPL-3.0-or-later
// Execution status for docs/plan.html (plan section 20). Agents edit this on their session branch;
// scripts/plan-check.mjs validates it in CI. Never record progress by editing plan.html.
// Session status: todo | in-progress | review | done | blocked | skipped (Barry only) | backlog (Phase 8).
// done needs pr and at least one evidence line; skipped needs Barry's note; blocked needs an open blocker.
// Human status:   todo | waiting | done | not-needed
// Gate status:    todo | go | no-go | pivot
// A session Barry let start before its "after" sessions were done carries override: "<Barry's note>", which turns
// plan-check's error into a warning.
window.EMMET_STATUS = {
  updated: "2026-12-11",
  sessions: {
    "0A": {
      status: "done", pr: 1, branch: "bmortenson/s0a-foundation", started: "2026-10-24",
      evidence: [
        "just ci on this Mac: ci: ok",
        "CI ci check green #1 (mac on self-hosted emmet-mac, windows, plan)",
        "tests/it/tests/cli.rs, tests/scripts/{plan-check,gates,spdx-dco,ci,runner,justfile}.test.mjs"
      ],
      note: "1A and 1C must use the test HOME and data dir the runner guard sets; CLAUDE.md is a symlink, a text file on Windows without core.symlinks"
    },
    "0B": {
      status: "done", pr: 3, branch: "bmortenson/s0b-research-adrs", started: "2026-10-24",
      evidence: [
        "just ci on this Mac: ci: ok",
        "CI ci check green #3 (run 40154710641: mac on emmet-mac, windows, plan)",
        "docs/adr/0001-0006, tests/replay/{claude,codex}/, tests/fixtures/ldraw-mini/, docs/spec/ladder.md",
        "tests/e2e/specs/hello.e2e.mjs, tests/scripts/{scrub-transcript,ldraw-mini-check}.test.mjs"
      ],
      note: "Windows part loading in the render spike is slow (about 9 s for 5 parts) and unmeasured; 1B's first-load budget must check it (ADR 0005)"
    },
    "1A": {
      status: "done", pr: 9, branch: "bmortenson/s1a-engine-skeleton", started: "2026-10-24",
      evidence: [
        "just ci on this Mac: ci: ok",
        "CI ci check green #9 (run 40164346894: mac on emmet-mac, windows, plan)",
        "tests/it/tests/{run,errors,search,mcp,library,frame,runner}.rs; python/emmet_dsl/tests/test_stdlib_only.py",
        "warm run 96 ms, ldraw-mini reindex 0.092 s, full library reindex 4.05 s, search 0.056 ms a query"
      ],
      note: "LDView and LeoCAD fail Gatekeeper, so Emmet's three.js render stood in for the screenshot (Barry); a fresh library install fails its checksum once LDraw publishes 2026-10 until Emmet pins it (ADR 0007, 6A)"
    },
    "1B": {
      status: "done", pr: 11, branch: "bmortenson/s1b-app-shell-viewer", started: "2026-10-25",
      evidence: [
        "just ci on this Mac: ci: ok",
        "CI ci check green #11 (run 40224311960: mac on emmet-mac, windows, plan); E2E 6/6 spec files on both OSes",
        "tests/e2e/specs/{viewer,leak,render,runs,visual}.e2e.mjs; apps/desktop/src-tauri/tests/{paths,runs,watcher,bindings}.rs; tests/it/tests/{render,bus}.rs",
        "bench (ADR 0008): cottage first load 691 ms, slider → viewer 501 ms, orbit 13.9 ms on macOS"
      ],
      note: "Windows first load 7-8 s on CI's software WebGL misses section 13; check on real hardware (H-04, 1C)"
    },
    "1C": {
      status: "done", pr: 13, branch: "bmortenson/s1c-agent-bridge", started: "2026-10-25",
      evidence: [
        "CI ci check green #13 (run 40259994869: mac, windows with E2E, plan)",
        "tests/it/tests/{agent_claude,agent_codex,agent_sentinel}.rs; tests/e2e/specs/chat.e2e.mjs (15 tests, both fake agents)",
        "docs/spec/sessions/1C/live-mac.mp4, badges-{plan,api-key}.png, windows-*.png (H-04)",
        "chat event → DOM median 1 ms, p95 5 ms on macOS"
      ],
      note: "Barry's design and feature notes from the live check go to docs/design/notes.md in a small PR, for 2A"
    },
    "1D": {
      status: "done", pr: 17, branch: "bmortenson/s1d-close-loop-signed-build", started: "2026-10-25",
      evidence: [
        "CI ci check green #17 (run 40393047071: mac with E2E and bench, windows with E2E, nsis, plan)",
        "tests/it/tests/{check,validator_corpus,eval}.rs; tests/e2e/specs/checks.e2e.mjs on both OSes",
        "docs/evals/2026-10-26-rung1.md: rung 1 passes on Claude Code and Codex, each after one rerun (D-38)",
        "H-05: notarized .dmg, spctl and stapler pass; docs/spec/sessions/1D/fresh-account.png"
      ],
      note: "G1 (H-06) is Barry's decision from the eval report and his own testing"
    },
    "1E": {
      status: "done", pr: 21, branch: "bmortenson/s1e-chatgpt-plan-signin", started: "2026-10-26",
      evidence: [
        "CI ci check green #21 (run 40416376710: mac, windows with E2E, nsis, plan)",
        "tests/it/tests/{chatgpt,agent_codex}.rs (20 and 31 passed); tests/e2e/specs/chatgpt.e2e.mjs (6 tests)",
        "docs/spec/sessions/1E.md: 39 OpenAI requirements, each mapped to a test or screenshot",
        "Barry signed in on his ChatGPT plan and built rung 1 by hand: docs/spec/sessions/1E/plan-rung1.png"
      ],
      note: "6B's diagnostics bundle must join the no-token tests; a token split across two streamed deltas isn't caught by per-event redaction (ADR 0011)"
    },
    "1F": {
      status: "done", pr: 22, branch: "bmortenson/s1f-agent-setup-no-terminal", started: "2026-10-26",
      evidence: [
        "CI ci check green #22 (run 40448695024: mac with the full E2E suite, 63 tests, and the bench; windows paused, D-43)",
        "tests/it/tests/{setup,agent_sentinel}.rs; tests/e2e/specs/setup.e2e.mjs",
        "Barry's macOS fresh-account run on the notarized build: docs/spec/sessions/1F/mac-1..7-*.png",
        "docs/adr/0012-agent-setup.md; docs/terms/quotes.json (terms-check: fetched pages ok)"
      ],
      note: "Barry 2026-10-26 (D-43): merged without the Windows fresh-account run and Windows CI, which come back in the Windows pass; Antigravity is out of the MVP"
    },
    "2A": {
      status: "done", pr: 23, branch: "bmortenson/s2a-ux-research-directions", started: "2026-10-26",
      evidence: [
        "CI ci check green #23 (run 40618957958: mac with the full E2E suite, plan with the contrast gate; windows paused, D-43)",
        "docs/design/{research,storyboards}.md, directions/{a,b,c}/ (36 screens and states each), review.html, brand/",
        "scripts/contrast-check.mjs (contrast-check: ok) and tests/scripts/contrast-check.test.mjs; each #audit 0 failures",
        "H-07: B (Canvas), as revised; docs/decisions.md"
      ],
      note: "The Windows cottage visual baseline is stale until the Windows pass regenerates it (D-43); 2B can raise A's Chat focus layout and C's ⌘K palette again"
    },
    "2B": {
      status: "done", pr: 24, branch: "bmortenson/s2b-design-system-frozen", started: "2026-10-27",
      evidence: [
        "CI ci check green #24 (run 40626685728: mac, plan; windows and nsis paused, D-43)",
        "apps/desktop/src/styles/tokens.css, docs/design/{components,keyboard,content,icons}.md, frozen/ (47 screens), SIGNOFF.md",
        "tests/scripts/design.test.mjs (7 pass); frozen audit 376 renders, 0 failures; contrast-check: ok",
        "H-08: signed as is; docs/decisions.md"
      ],
      note: "The Steps tab is the model's tree and there's no command palette (docs/decisions.md); the Steps tree's every-copy highlight isn't drawn, since emmet render --highlight drew none for window ids (4C)"
    },
    "3A": {
      status: "done", pr: 30, branch: "bmortenson/s3a-validator-connection-model", started: "2026-10-27",
      evidence: [
        "CI ci check green #30 (run 40729470945: mac, plan; windows and nsis paused, D-43); nightly run 40729470833: 33 models, 0 errors",
        "tests/it/tests/{check,validator_corpus,validator_mutations,validator_bench}.rs; replay in agent_{claude,codex}.rs",
        "mutation recall 98.2 % (PR gate), 96.0 % (nightly); bench 16 ms for 510 parts, 65 ms for 2,078",
        "docs/adr/0013-collision-proxies.md, docs/spec/validator.md, D-44 to D-47"
      ],
      note: "Open nightly gaps are #25 to #29; Allow.rule and [build] age as enums and copies consistency are left for 3B; floating recall by the rule itself is 88.3 % nightly"
    },
    "3B": {
      status: "done", pr: 32, branch: "bmortenson/s3b-dsl-steps-bom-data", started: "2026-10-28",
      evidence: [
        "CI ci check green #32 (run 40767714403: mac with the full E2E suite and the bench, plan; windows and nsis paused, D-43)",
        "tests/it/tests/{dsl,bom,techniques,ladder,parts_data}.rs; python/emmet_dsl/tests/test_write_default.py",
        "BrickLink verified all 29 items and Rebrickable imported 29 lines, 154 pieces: docs/spec/sessions/3B/",
        "data/ladder/rung2_reference.py: 188 lines, 9 params, no findings; 20 techniques in data/techniques/"
      ],
      note: "The macOS E2E app hung intermittently on CI in three runs, cause unknown; holds.rs's filler() matches \"Shutter\" in 60594 (validator follow-up); the LPub3D export hasn't been opened in LPub3D"
    },
    "3C": {
      status: "done", pr: 33, branch: "bmortenson/s3c-technique-mining", started: "2026-10-28",
      evidence: [
        "CI ci check green #33; Phase 3 exit check in the PR description",
        "tests/it/tests/techniques.rs (120 passed: one per technique, plus the doctrine and coverage tests); dsl.rs::walls_are_laid_in_bond",
        "98 of 100 candidates accepted (H-22), 118 techniques in all; miner tests/it/src/bin/mine-techniques.rs over 1,318 OMR sets",
        "docs/adr/0003-licenses-and-reuse.md, D-48, D-49"
      ],
      note: "Techniques aren't derived from OMR models (D-48); the click-hinge collision at nonzero angles is a likely validator false positive, unfiled pending Barry's OK; the inputs hash ignores DSL content between dev builds"
    },
    "4A": {
      status: "done", pr: 34, branch: "bmortenson/s4a-shell-first-run", started: "2026-10-28",
      evidence: [
        "CI ci check green #34 (run 40925871399: mac with the full E2E suite, plan; windows and nsis paused, D-43)",
        "tests/e2e/specs/{screens,first-run,trust,import,panel,versions,keyboard}.e2e.mjs; tests/it/tests/versions.rs",
        "52 macOS side-by-sides in docs/spec/sessions/4A/side-by-side/; design change note 001 approved 2026-10-29",
        "first run 15 s to the built Cottage on library.ldraw.org; warm start interactive at 420 ms; style-lint: ok"
      ],
      note: "Barry 2026-10-29 (D-43): merged with the 'both OSes' items met on macOS; the Windows pass checks first run, trust, import, panel, the side-by-sides, and the title-row menus. A version without build placements can't be restored from the app yet (a design question)"
    },
    "3D": {
      status: "done", pr: 43, branch: "bmortenson/s3d-book-techniques-cottage", started: "2026-10-29",
      evidence: [
        "CI ci check green #43; Phase 3 exit check in the PR description",
        "tests/it/tests/{techniques,guides}.rs (381 and 6 passed); check.rs::the_cottage_validates_clean_at_every_corner; mcp.rs::guide_tool",
        "260 of 260 book candidates accepted (H-26), 378 techniques in all; 19 guides in crates/emmet-cli/doctrine/guides/",
        "live check: Claude Code read guide unprompted for a blocky house, a micro city block, and a sports car (docs/spec/sessions/3D/)"
      ],
      note: "The viewer budget holds with little margin on this Mac (738 to 1,076 ms for the 903-part Cottage); sending the scene before its findings is left for 4C. Follow-ups #36 to #42; Phase 3's Delivers line doesn't name 3D"
    },
    "3E": {
      status: "done", pr: 49, branch: "bmortenson/s3e-good-building-technique", started: "2026-10-31",
      evidence: [
        "CI ci check green #49 (run 41255082827: mac with the full E2E suite, 18 of 18 specs, plan; windows and nsis paused, D-43); Phase 3 exit check in the PR description",
        "tests/it/tests/{ladder,check,validator_mutations,validator_corpus,techniques}.rs: the 4B station's findings, broken-figure-clearance, figure faults 11/11, the audit's count, a test each beside a door",
        "nightly run 41252442383 on the branch: 33 models, no errors, no figure_clearance; just bench validator: 15 ms for 510 parts, 66 ms for 2,078",
        "docs/techniques/audit.md: 378 techniques, 39 fixed; docs/evals/2026-10-31-technique.md: figure_clearance 4 in the baseline, 0 at the end on both agents; H-27 done"
      ],
      note: "Door spaces come from techniques, not the parts index (Barry): official models put counters, stairs, and walls within a stud of their doors. 20 live runs, as D-52 asks"
    },
    "4B": {
      status: "done", pr: 48, branch: "bmortenson/s4b-chat-agent-ux", started: "2026-10-30",
      evidence: [
        "CI ci check green #48 (run 41224787223: mac with the full E2E suite, 18 of 18 specs, plan; windows and nsis paused, D-43)",
        "tests/e2e/specs/{dock,chat,bus}.e2e.mjs; macOS side-by-sides of every chat state in docs/spec/sessions/4B/side-by-side/",
        "tests/e2e/specs/bus.e2e.mjs: a terminal agent's highlight, the bar naming it (MCP 2026-07-28 and initialize), Zoom to them, Clear",
        "docs/spec/sessions/4B/terminal-agent-highlight.mp4: Claude Code in Terminal highlights the station's benches in the open app",
        "Barry's rung 2 hand sessions: tests/replay/{claude,codex}/rung2.jsonl replayed by tests/it/tests/agent_{claude,codex}.rs"
      ],
      note: "Barry 2026-10-31 (D-43): merged with the Windows halves of Done when 1 and 2 waiting for the Windows pass"
    },
    "4C": {
      status: "done", pr: 50, branch: "bmortenson/s4c-viewer-polish-performance", started: "2026-10-31",
      evidence: [
        "CI ci check green #50 (run 41780549656: mac, 18 of 18 E2E specs; perf at 2,018 parts: first load 792 ms, slider 647 ms, orbit 13.9 ms, 273 draw calls)",
        "tests/e2e/specs/{perf,visual,interact,animate,leak}.e2e.mjs; before and after bench in docs/spec/sessions/4C/",
        "Windows: the six baselines in tests/e2e/baselines/windows/ pass in manual run 41773913493 (visual.e2e.mjs, 8 passing)"
      ],
      note: "Barry 2026-11-03 (D-43): merged with Windows' budgets waiting for the Windows pass on real hardware (hosted, no GPU: first load 9.0 s, slider 1.9 s; no orbit or animation numbers). Open in the PR: a sub-assembly's leader goes missing in small windows, and keyboard.e2e.mjs's Esc test is flaky"
    },
    "4D": {
      status: "done", pr: 53, branch: "bmortenson/s4d-photo-to-model", started: "2026-11-04",
      evidence: [
        "CI ci check green #53 (run 41958923746: mac in 8m13s, plan, scope; windows and nsis paused, D-43)",
        "tests/it/tests/{agent_claude,agent_codex,refs,eval}.rs: photos reach both agents with no metadata, geotagged fixture, photo rung dry run and hand-session scoring",
        "tests/e2e/specs/photo.e2e.mjs with each fake agent: attach, send, saved refs/, compare view; Barry's hand checks of Claude Code and Codex 2026-11-04"
      ],
      note: "The first draft within a minute isn't met (about 2:35 of agent time on the e-bike); 4G is the fix, before G2"
    },
    "4E": {
      status: "done", pr: 54, branch: "bmortenson/s4e-native-pdf-instructions", started: "2026-11-04",
      evidence: [
        "CI ci check green #54 (run 42346477386 on hosted macos-15: mac 8.3 min, mac-e2e 12 min, 19 of 19 E2E specs)",
        "tests/it/tests/instructions.rs: rung 1 and rung 2 PDFs read back against steps.json; the Cottage (905 parts) in 16.9 s",
        "tests/e2e/specs/instructions.e2e.mjs: 155 macOS page baselines in tests/e2e/baselines/macos/instructions/; ADR 0014",
        "Barry's printout check 2026-11-05 on A4 and Letter: \"it is legible on both\""
      ],
      note: "Barry 2026-11-06: the Windows page baselines wait for the Windows pass (Done when 2b unticked for Windows); Barry's build of a real rung 1 cottage from the PDF is still to do"
    },
    "4G": {
      status: "done", pr: 59, branch: "bmortenson/s4g-technic-display-vehicles", started: "2026-11-07",
      evidence: [
        "CI ci check green #59 (run 42961212294 on hosted macos-15: mac, mac-e2e with screens against its new baselines, plan, scope; windows paused, D-43)",
        "tests/it/tests/technic.rs: holes against LDraw geometry, a 5-12-13 beam seating its pins, the bike's springs, held axles, and a part slid onto a closed axle",
        "Barry's fifth e-bike session: Size Display, 268 parts, 0 findings, rubric 2, 2, 1 (docs/evals/2026-11-11-photo.md)",
        "Barry accepted the bike techniques (batch-19, 2026-11-10); disc_brake folded into the fork and swingarm"
      ],
      note: "What good looks like 2 isn't met: the e-bike scored 2, 2, 1 and the truck isn't scored yet. The instructions spec now dismisses its Saved toast, which had stayed up into the screens spec on the hosted Mac"
    },
    "4H": {
      status: "done", pr: 61, branch: "bmortenson/s4h-sub-assembly-steps", started: "2026-11-11",
      evidence: [
        "CI ci check green #61 (run 43075615691 on hosted macos-15: mac, mac-e2e with every spec, plan, scope; windows paused, D-43); Phase 4 exit check in the PR description",
        "tests/e2e/specs/panel.e2e.mjs: every sub-step of the Cottage's and the picnic's sub-assemblies shows its copy alone, outlined and framed; a main step, Esc, the row, and Back bring the model and the camera back",
        "Design change note 008; light and dark screens viewer-sub-step-{cottage,picnic} in the run's e2e-macos artifact"
      ],
      note: "Note 008 is in the PR for Barry's read (the camera moves on a sub-step's click and goes back after). first run's new-empty baselines, stale since PR #60, were replaced here"
    },
    "4F": { status: "skipped", note: "Barry 2026-10-26 (D-43): Antigravity, Cursor, and Grok are out of the MVP; they come after it (Phase 8)" },
    "5A": { status: "todo" },
    "5B": {
      status: "done", pr: 64, branch: "bmortenson/s5b-windows-perf-security", started: "2026-11-12",
      evidence: [
        "CI ci check green #64 (run 43626903208: mac, mac-e2e, windows, windows-e2e, nsis, plan, scope)",
        "docs/security/review-1.md: every section 15 row as threat, control, test, result; seven findings, no high or medium open",
        "tests/e2e/specs/perf.e2e.mjs, csp.e2e.mjs, trust.e2e.mjs, reduced-motion.e2e.mjs; tests/it/tests/paths.rs and bus.rs; scripts/nsis-check.ps1",
        "H-10: Barry's Windows VM pass, 46 of 46 ticked (docs/security/windows-pass.md)"
      ],
      note: "Done when 2 is met on macOS only: section 13's Windows budgets weren't measured on a machine with a graphics card. Barry merged as is (2026-11-15, through AskUserQuestion: \"Merge as is\"); 6B's Windows x64 tester gives the numbers (docs/decisions.md, 2026-11-14)"
    },
    "E1": {
      status: "done", pr: 74, branch: "bmortenson/se1-expert-bar-baseline", started: "2026-12-05",
      evidence: [
        "CI ci check green on f6df2ff6 (run 47563581574: mac, mac-e2e, windows, plan)",
        "tests/it/tests/style.rs (3), tests/it/tests/eval.rs rung E (4), check/style.rs unit tests (4)",
        "docs/spec/expert-style.md; docs/evals/2026-12-05-expert.md: work truck 4/8, pickup 1/8, police car 1/8, Bradbury 7/8 (H-30)"
      ],
      note: "Vehicles are the gap (expert style 0 on all three, 53 to 66 exposed studs per 100 parts); the Bradbury's entrance is its weak spot. E4's inputs: Barry's notes in the baseline report, and the local tmp/expert-research/ (his set photos, 53 web methods). The style block is not in the agent's validate tool until E5. Swapping the emmet binary under a running app rebuilds the parts index and leaves New blocked until a reload (not fixed)."
    },
    "E2": {
      status: "done", pr: 75, branch: "bmortenson/se2-modern-parts", started: "2026-12-05",
      evidence: [
        "CI ci check green on 5ddcd275 (run 47577314229; mac-e2e's render-after-edit race failed once and passed on rerun)",
        "tests/it/tests/search.rs (results carry counts, inverted only when asked, the boost orders close matches only), guides.rs (three palettes), parts_data.rs (part_use rows); parts_data.rs unit tests (themes, cutoff, older pack)",
        "search::search_puts_the_parts_current_sets_use_first --ignored on the full pack: 1 passed (15068 first; 24201, 32803, 13547 for inverted)"
      ],
      note: "The dev pack in .dev-data is 2026-12-05 with part_use (built without --ldraw-mini: 7 c01 assemblies don't map, a pre-existing gap logged for 6A). data/palettes.json lists what City, Modular Buildings, and Creator sets use by job; E4's techniques should use those parts. search_parts results now carry recent_sets, last_year, and current."
    },
    "E3": {
      status: "done", pr: 76, branch: "bmortenson/se3-attach-mount-hinge", started: "2026-12-05",
      evidence: [
        "CI ci check green on 8860f6bf (run 47589229596)",
        "tests/it/tests/dsl_attach.rs: 7 passed on ldraw-mini (tile on a bracket's side studs, light on a side stud, bar in a clip at 0 and 45, panel mounted on side studs, lid on a click hinge, a whole row of side studs, spin and angle directions, each misuse's message, chains and copies)",
        "388 of 388 technique examples and rung 2's reference build identically on main (dbb360aa) and the branch (placements.json hashed); the Cottage's run__cottage_placements snapshot unchanged"
      ],
      note: "Connectors are named by kind and number in position order (z, y, x). Hinge fingers meet start to start, running opposite ways; angle is right-handed about onto's axis. attach, mount, and hinge refuse mirror blocks for now. E4's techniques should place SNOT, clip, and hinge details with these calls."
    },
    "E4": {
      status: "done", pr: 77, branch: "bmortenson/se4-shaping-library", started: "2026-12-05",
      evidence: [
        "CI ci check green on af651448 (run 47611382962)",
        "40 techniques::<name> tests pass on ldraw-mini; techniques::e4_techniques_build_clean_at_each_choice (18 other settings); the_audit_has_a_row_for_every_technique; the_doctrine_or_a_guide_names_every_technique",
        "Barry accepted all 40 candidates (H-31, 2026-12-05); the doctrine is 268 lines before and after",
        "Old against new in docs/spec/sessions/E4.md: 18 of 20 vehicle techniques better on a style measure (curved_slope_hood ties curved_hood; grille_light_cluster shows more studs than front_grille)"
      ],
      note: "The guides and the doctrine now point at the shaping techniques; E5 adds the expert review to the loop and reruns rung E (H-30). Data gaps found: 6141 has no stud in LDCad's data, 30413 no top studs, 2429/2430 no hinge connectors."
    },
    "E5": {
      status: "done", pr: 78, branch: "bmortenson/se5-expert-review", started: "2026-12-05",
      evidence: [
        "compare through MCP on both agents: agent_claude and agent_codex compare_after_a_first_draft_replays; mcp::compare (refusals, the newest photo); packages/viewer/test/angle.test.mjs",
        "style::a_beginners_truck_gets_the_vehicle_warnings, each_vehicle_warning_goes_with_its_cause, references_and_a_part_with_no_current_alternate_give_none; the technique sweep in docs/spec/sessions/E5.md",
        "Rung E after (docs/evals/2026-12-06-expert-after.md): the bar NOT met (expert style up on none, mean 3.25 to 3.5, the Bradbury Building down 2); Barry chose to merge E5 and change Phase E's approach (decisions, 2026-12-06)"
      ],
      note: "The miss led to research and two hand tests: a hand-built prototype scored as a beginner's build, and adapted official models from LDraw's OMR scored expert style 1 (\"on the right track\"). Barry chose official models (D-48 changed for geometry; Q-20 open before release). Phase E's next sessions are being re-planned around them."
    },
    "E6": {
      status: "done", pr: 80, branch: "bmortenson/se6-official-catalog", started: "2026-12-06",
      evidence: [
        "data/official/catalog.json: 3,396 models listed (1,731 vehicles, 323 buildings, 1,342 other) of 7,825 in 1,861 OMR files; counts in docs/spec/sessions/E6.md",
        "catalog:: tests (8): splits_a_set_into_its_models, measures_match_check, credits_match_the_files, a_second_run_writes_the_same_catalog, floors_that_stand_on_each_other_are_one_model, stacking_joins_through_floors_and_leaves_vehicles_apart, a_part_the_library_lacks_is_counted_once, the_committed_catalog_is_whole",
        "Rerun: the fetch's second run fetched 0 of 1,869; a second catalog build was byte-identical",
        "Barry's picks among the five closest (2026-12-06): work truck 5765-1, police car 4436-1, Bradbury 10297-1 (needs parts the library lacks), pickup none"
      ],
      note: "783 listed models (23%) use parts the library lacks, mostly the newest sets (8 of 12 Speed Champions, 16 of 36 Modular Buildings): E7 has to support a model's own parts for D-62's newest-first to reach them. The pickup has no close model: E8's path that builds from scratch."
    },
    "E7": {
      status: "done", pr: 81, branch: "bmortenson/se7-start-official", started: "2026-12-06",
      evidence: [
        "official_models and start_from through MCP on both agents: agent_claude::official_start_replays, agent_codex::official_start_replays, mcp::official_tools",
        "model.py placements match the original's on 4436-1, 60054-1, and a trimmed 10297-1: official::start_from_matches_the_original; recoloring is one edit: official::recolor_is_one_edit",
        "The credit in emmet.toml, CARD.md, model.py, .ldr, .mpd, LPub3D, the instructions' last page, and the Parts tab: official::the_credit_reaches_card_and_every_export, the_credit_goes_on_the_last_page",
        "leftover_part on the 60054 pickup (the clips that held the set's spanner and mallet) and none on the originals: official::leftover_part_on_the_pickup_adaptation, official::no_leftover_part_on_the_originals",
        "A model's own parts (D-63) start, run, check, render, and export: official::own_parts_run_check_and_export, official::own_parts_render, official::own_parts_are_recorded_and_kept, paths::the_library_protocol_serves_own_parts_after_the_library",
        "PR #81's ci check green on macOS and Windows, E2E included"
      ],
      note: "With own parts counted apart, 98 of 3,396 catalog models still have parts nowhere (were 783); all 12 Speed Champions and 35 of 36 Modular Buildings can be started from. official_models returns one image per model, not one combined image (no PNG decoder without a new dependency)."
    },
    "E8": {
      status: "done", pr: 82, branch: "bmortenson/se8-adapt-official", started: "2026-12-07",
      evidence: [
        "The doctrine's Adapt, don't invent (before the loop) and the vehicles, town, and modern guides lead with official_models and start_from: guides::the_doctrine_and_the_guides_start_from_an_official_model, guides::every_technique_a_guide_names_exists, mcp::rules_and_api_return_the_doctrine_and_the_dsl",
        "No style warning on official vehicles as designed (D-64): official::official_vehicles_as_designed_get_no_style_warning, style::a_beginners_truck_gets_basic_parts, style::basic_parts_goes_with_its_cause, style::tests::basic_parts_passes_a_share_at_the_bar; style-sweep over the OMR: 0 of 311 vehicles from 2010 on warn (was 126), 0 of the 72 current figure-scale ones (was 65)",
        "PR #82's ci check green on macOS and Windows, E2E included"
      ],
      note: "D-64 (Barry 2026-12-07): basic_parts warns over a 46 % plain share; exposed_studs and out_of_class are measures only. Leaving props out of the footprint was built and dropped (no rule left to serve, 1,540 catalog footprints changed). The doctrine is 282 lines (was 272)."
    },
    "E9": {
      status: "done", pr: 83, branch: "bmortenson/se9-rung-e-official", started: "2026-12-07",
      evidence: [
        "Expert style 1 or more on every vehicle (work truck 2, pickup 1, police car 1; all were 0) and no subject below the baseline: docs/evals/2026-12-08-expert-official.md, Barry's scores (H-30, 2026-12-07)",
        "Mean total 7.25 of 8, up 4.0 over the baseline's 3.25 (E5 reached 3.5)",
        "Rung E's score names the official model a run started from: eval::a_dry_run_scores_rung_e_with_each_fake_agent",
        "PR #83's ci check green on macOS and Windows, mac E2E included; eval:: and ladder:: dry runs of every rung among its tests"
      ],
      note: "Every run called official_models then start_from: 60017-1, 60054-1, 4436-1, 10251-1 (sidewalk only kept). Found, not fixed: leftover_part false positives when wheel rims are swapped; the cars' doors don't open; the Bradbury corner should be angled."
    },
    "E10": {
      status: "done", pr: 84, branch: "bmortenson/se10-technique-variety", started: "2026-12-07",
      evidence: [
        "108 of 114 candidates accepted (H-29), data/techniques/ 427 to 535: every_technique_has_a_test, the_audit_has_a_row_for_every_technique, every_job_has_three_approaches",
        "Seed, project techniques, and search: seeded_techniques_follow_the_project_seed, a_project_technique_outside_the_project_is_refused, search_finds_every_technique_by_job_and_by_its_doc, build_with_the_library_stays_within_402_words",
        "Rung E holds E5's bar (work truck 8, pickup 4 to 5, police car 7, Bradbury 6; E5 4, 3, 2, 5) with technique use per run: docs/evals/2026-12-11-expert-e10.md; T1 to T5 0 figure_clearance findings: docs/evals/2026-12-08-technique.md",
        "Variety V1 to V3: no two builds alike, Barry passed all three (H-29): docs/evals/2026-12-10-variety.md",
        "CI ci check green on 6d55a971 (#84), macOS and Windows, both E2E suites included"
      ],
      note: "Was 6C, then E6; moved after E9 by D-61. The pickup stayed at 4 to 5 of 8 through five runs because no current City vehicle is in the OMR; E11 (D-65) learns from current sets. Rung 2 and rung 3 wait for 5A. Hosted Windows needs install-action v2.90.19 or later (no unzip on the image)."
    },
    "E11": {
      status: "in-progress", branch: "bmortenson/se11-current-sets", started: "2026-12-11",
      note: "Added 2026-12-11 by D-65, after E10's pickup stayed at 4 to 5 of 8: learn from current sets (their parts lists, techniques mined from the newest OMR vehicles, and keeping the start model)."
    },
    "6A": { status: "todo" },
    "6B": { status: "todo" },
    "7A": { status: "todo" },
    "7B": { status: "todo" },
    "8D": { status: "backlog" },
    "8E": { status: "backlog" },
    "8F": { status: "backlog" },
    "8G": { status: "backlog" },
    "8H": { status: "backlog" },
    "8I": { status: "backlog" }
  },
  human: {
    "H-01": { status: "done", date: "2026-10-24", note: "repo created public; settings applied and read back in 0A" },
    "H-02": { status: "done", date: "2026-10-24", note: "runner emmet-mac registered by the agent with approval; PR #1 mac job green on it" },
    "H-03": { status: "done", date: "2026-10-24", note: "Claude Code 2.1.310 on Barry's plan; Codex 0.160.1 logged in using ChatGPT" },
    "H-04": { status: "done", date: "2026-10-25", note: "Windows 11 ARM VM (Parallels); Claude Code (native installer, Max plan) and Codex 0.164.0 (npm, API key) both edited the model from Emmet; ADR 0001's Windows section" },
    "H-05": { status: "done", date: "2026-10-26", note: "Developer ID Application certificate and the emmet-notary notarytool profile in the login keychain; just release-dry --sign: notarization Accepted, spctl accepted (Notarized Developer ID), stapler validate worked; the .dmg opened, set up, and built the cottage in a fresh Standard macOS account" },
    "H-06": { status: "done", date: "2026-10-26", note: "Rung 1 passed on both agents, each after one rerun (docs/evals/2026-10-26-rung1.md); Barry called G1 a go. terms-check and name-check weren't run for this call" },
    "H-07": { status: "done", date: "2026-10-27", note: "B (Canvas), as revised with Barry in 2A; asked through AskUserQuestion; docs/decisions.md" },
    "H-08": { status: "done", date: "2026-10-27", note: "Barry signed docs/design/SIGNOFF.md as is (47 screens, 49 components, the keyboard map, the content guide, the icons); asked through AskUserQuestion" },
    "H-09": { status: "todo" },
    "H-10": { status: "done", date: "2026-11-14", note: "Barry's pass on the Windows 11 ARM VM with the installer from CI run 43490461801: all 46 lines of the interactive guide ticked, no notes (docs/security/windows-pass.md)" },
    "H-11": { status: "done", date: "2026-10-24", note: "6743-1 Street Speeder, from the 0B shortlist (docs/spec/ladder.md)" },
    "H-12": { status: "todo" },
    "H-13": { status: "todo" },
    "H-14": { status: "not-needed", note: "releases publish from the main public repo (D-21)" },
    "H-15": { status: "todo", note: "emmetbuilder.com registered at Cloudflare 2026-10-24; API token still to do" },
    "H-16": { status: "done", note: "AGPL-3.0-or-later; Apache-2.0 for the DSL (2026-10-24)" },
    "H-17": { status: "done", note: "best-judgment search 2026-10-24; keep Emmet (D-30)" },
    "H-18": { status: "not-needed", note: "public from day one (D-12)" },
    "H-19": { status: "todo" },
    "H-20": { status: "done", date: "2026-10-24", note: "Commercial Terms accepted through the Console account; legal page read 2026-10-24. No description to Anthropic (Barry 2026-10-25, D-37)" },
    "H-21": { status: "done", date: "2026-10-24", note: "keychain items emmet-eval-anthropic and emmet-eval-openai exist, with spend caps set" },
    "H-22": { status: "done", date: "2026-10-28", note: "98 of 100 candidates accepted on five review pages (docs/techniques/candidates/batch-1 to 5); rejected: wheel_axle, wheel_arch; docs/decisions.md" },
    "H-23": { status: "done", date: "2026-11-04", note: "four real objects (a leg lamp, an e-bike, the Bradbury Building, a small pickup), two angles each; web photos kept in the gitignored data/ladder/photo/local/, hashed in data/ladder/photo/subjects.toml; docs/decisions.md" },
    "H-26": { status: "done", date: "2026-10-30", note: "all 13 batches accepted (260 of 260); the Cottage and design change note 002 approved" },
    "H-27": { status: "done", date: "2026-10-31", note: "the building rules approved as written; the technique prompts' before and after renders judged better and approved (docs/evals/2026-10-31-technique.md); both through AskUserQuestion" },
    "H-24": { status: "not-needed", note: "no note to Rebrickable; Q-14 settled by reading the Terms (Barry 2026-10-24)" },
    "H-25": { status: "not-needed", note: "Antigravity is out of the MVP (Barry 2026-10-26, D-43)" },
    "H-28": { status: "done", date: "2026-12-07", note: "Barry has no list of videos, forums, or blogs: he learned by building from LEGO's official instructions. LEGO's online building instructions come first among E10's sources; the agent finds the forums, blogs, and videos itself (docs/decisions.md)." },
    "H-29": { status: "done", date: "2026-12-10", note: "Batches 20 to 26 reviewed: 108 of 114 accepted. The variety page judged 2026-12-10 (docs/evals/2026-12-10-variety.md): V1, V2, and V3 pass, no two builds of a prompt alike." },
    "H-30": { status: "done", date: "2026-12-07", note: "E1 baseline scored by Barry 2026-12-05 (docs/evals/2026-12-05-expert.md): work truck 4 of 8, pickup 1, police car 1, Bradbury 7. E5's after runs scored 2026-12-06 (docs/evals/2026-12-06-expert-after.md): 4, 3, 2, 5; rung E's bar not cleared. E9's runs from official models scored 2026-12-07 (docs/evals/2026-12-08-expert-official.md): 8, 7, 7, 7; the bar cleared." },
    "H-31": { status: "done", date: "2026-12-05", note: "Barry accepted all 40 candidates (expert-1 vehicles, expert-2 buildings and street)." },
    "H-33": { status: "done", date: "2026-12-06", note: "Barry approved D-61, D-62, and E6 to E10 on the approval page, and let the agent merge the plan PR once CI is green. Lands with this PR." },
    "H-32": { status: "done", date: "2026-12-05", note: "Barry approved D-57 to D-60 and answered Q-17 (local photos), Q-18 (hand sessions on his plan), and Q-19 (truck, pickup, Bradbury, police car); he let the agent merge the plan PR once CI is green. Lands with this PR." }
  },
  blockers: [],
  gates: {
    "G1": { status: "go", note: "Barry 2026-10-26: \"mark g1 as a go.\"" },
    "G2": { status: "todo", note: "" }
  }
};

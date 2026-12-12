# Changelog

Notable changes to Emmet. Versions follow semver; the minor version bumps per phase, and 1.0.0 is the public launch.

## Unreleased

### Added

- The repo foundation (session 0A): the AGPL-3.0-or-later license (Apache-2.0 for `python/emmet_dsl`), NOTICE,
  TRADEMARKS.md, CONTRIBUTING.md (DCO), SECURITY.md, and the code of conduct.
- The skeleton: four Rust crates, the Tauri 2 desktop app (one window showing the name and version), the viewer package,
  the Python DSL package, and an integration test for each.
- `emmet --version [--json]`.
- The `justfile` (every command in plan section 18), git hooks, and CI on the self-hosted Mac and hosted Windows, with
  SPDX, DCO, gitleaks, cargo-deny, and plan-tracker checks.
- Claude Code commands for plan section 19: `/create-pr` opens the session's PR, sets the session to review, and runs
  the PR review toolkit on it; `/merge` evaluates the session against the plan, sets it to done on the PR branch,
  waits for the required checks, and merges.
- Research spikes and ADRs 0001–0006 (session 0B): how Claude Code and Codex really behave (recorded, scrubbed
  transcripts in `tests/replay/`, the Codex app-server schema in `crates/emmet-agent/schema/codex/0.160.1/`), E2E with
  WebdriverIO and the embedded WebDriver server (`just e2e`), licenses and reuse, LDraw ↔ Rebrickable ↔ BrickLink
  mapping, headless rendering in a hidden window, and two executables on Windows.
- `tests/fixtures/ldraw-mini/` (141 LDraw parts in 177 part files, with aliases, and their attribution, checked in CI) and
  `tests/fixtures/rebrickable-mini/`, with `scripts/make-ldraw-mini` and `scripts/make-rebrickable-mini`.
- `scripts/scrub-transcript`, `scripts/terms-check` (with the provider quotes in `docs/terms/`), and the model ladder
  spec (`docs/spec/ladder.md`), with rung 3 rebuilding 6743-1 Street Speeder.

- The engine walking skeleton (session 1A): an LDraw parser and writer with body boxes (studs left out); the
  library manager (`emmet library status|install|verify`: the pinned 2026-09 `complete.zip`, sha256-checked,
  resumable, with a zip-slip guard); the parts index in SQLite FTS5 with dimension parsing, synonyms
  (`data/synonyms.toml`), and ranking (`emmet search`, `emmet part`, `emmet colors`); emmet_dsl v0 (`@model`,
  `Model.add`, `Model.step`, parameters from the signature, the Z-up stud and plate frame with footprint placement,
  ids with file:line, color names, error codes); the Python bootstrap through uv; `emmet new` (cottage and empty
  templates), `emmet run`, `emmet params`, `emmet trust`, `emmet doctor`; and `emmet mcp` with `search_parts`,
  `part_info`, `run_model`, `get_params`, `set_params`, and `list_colors`, whose schemas are in `docs/spec/mcp/`.
  New dependencies: ureq and toml (ADR 0007).

- The app shell and live viewer (session 1B): `packages/viewer` builds its own three.js scene from placements, each
  unique part loaded once through LDrawLoader and instanced per (part, color) with instanced edges, diff updates by
  Emmet id, highlight, views, frame, offscreen PNG renders, and stats (ADR 0008 confirms D-23). The Tauri host opens,
  creates, and reopens projects, watches sources (150 ms debounce), runs the model through the emmet sidecar (latest
  wins, stale runs canceled, older generations dropped), serves the library over `emmet-lib://` in one request per
  model, and types every command and event through tauri-specta. A plain UI: project tree, viewer, params drawer,
  run panel with the traceback, status line. `emmet render` and MCP `render` and `highlight` go through the open app
  over emmet-bus v0 (`docs/spec/bus.md`), or the app's hidden render mode. `just dev [project]`, `just bench`, and
  E2E specs with visual baselines and a leak test. New dependencies, all named in plan section 06 but
  `@types/three` (approved): three, tauri-specta, notify, interprocess, tauri-plugin-dialog, pixelmatch.

- The agent bridge (session 1C): from the app's chat pane, talk to your own Claude Code or Codex. `emmet-agent` runs
  either CLI (Claude's stream-JSON, Codex's app-server, with its types checked against the committed schema) through one
  shared engine: streaming text, tool-call and file-change cards, approval cards (Allow once, Allow for this session,
  Deny), question cards (`emmet_host ask_user`), redirects while the agent works (delivered natively at its next step,
  through `user_notes` on the next Emmet tool result, or as the next turn), Stop, resume, and crash recovery in one
  click. The agent picker and chat header say who pays ("Claude · Max plan", "Codex · API key"); Claude runs with your
  login shell's environment unchanged, and Codex on the OpenAI API key in your keychain (Settings → Agents). The status
  bar shows Claude's plan usage, fetched only when you ask. Chats and transcripts stay in the project's `.emmet/`.
- `emmet rules` and `emmet api` (the doctrine and the DSL vocabulary, also MCP tools for agents), the hidden
  `emmet mcp-host`, and `emmet mcp --session` for redirect notes. New projects' AGENTS.md points agents at the rules.
- The replay harness: `tests/fake-agents` (fake-claude, fake-codex) replays 0B's transcripts and derived failure cases
  through the real MCP servers; replay, sentinel, and E2E chat tests for both agents. New dependencies (approved,
  ADR 0009): keyring-core with the macOS and Windows stores, and widestring on Windows.

- Closing the loop (session 1D): validate v0 checks collisions (shrunk body boxes as oriented boxes), floating parts
  (stud connections; the stud primitive table starts here), and unknown, obsolete, and alias parts, and writes
  findings with ids, source lines, and hints to `build/validation.json` (`emmet check [--strict] [--rule]`, MCP
  `validate`). bom v0 lists part × color × quantity (`emmet bom [--format json|csv]`, MCP `bom`). MCP `highlight` and
  `emmet render --highlight` take a finding id. `[[check.allow]]` in emmet.toml allows a finding (ADR 0010).
- The app's Checks drawer lists the findings; a click highlights the parts and shows the `model.py` lines that placed
  them, and "Ask agent to fix" sends one to the chat. A Parts drawer lists the BOM. Agent runs build up in the viewer
  part by part (`viewer.update(…, { animate: "build" })`, D-34); sliders stay instant. A Set up button installs the
  library and Python on first run.
- The doctrine's loop is run → validate → render → fix, with a draft in the first minute.
- `just eval --rung 1 --agent claude|codex` (`emmet eval`): one live run through the real CLI on the eval API key,
  scored per section 16.1 and written to `docs/evals/` (D-37, D-38). `--dry-run` runs it with the fake agents in CI.
- `just release-dry [--sign]`: a universal macOS `.dmg` with the emmet and uv sidecars, signed with Developer ID,
  notarized, and stapled with `--sign`; CI's `nsis` job builds the unsigned Windows installer.
- Validator fixtures: `broken-*` projects, an unknown-part `.mpd`, and the five smallest stud-built OMR models
  (`tests/fixtures/omr/`, CC BY 2.0, credited in its ATTRIBUTION.md).

- Codex on your ChatGPT plan (session 1E): Settings → Agents offers Continue with ChatGPT, OpenAI's Sign in with
  ChatGPT for open-source apps, in the system browser. An account picker shows the active account, with sign-out and
  enabling plan use after a decline; Codex runs on the chosen account or on an API key. The chat shows "Using ChatGPT
  plan · Manage usage" by the composer and OpenAI's card for a usage limit, and the status bar shows "Codex · Using
  ChatGPT plan". The token renews between turns (the app-server restarts and resumes the thread). New dependency
  (approved, ADR 0011): ring. OpenAI's ChatGPT logo ships unchanged inside the button (TRADEMARKS.md).
- `fake-openai` (tests/fake-agents) stands in for OpenAI's sign-in endpoints in the tests.
- Agent setup without a terminal (session 1F, ADR 0012): the start screen and the chat picker install Claude Code or
  Codex with one click, running Anthropic's native installer or OpenAI's standalone installer word for word, with the
  elapsed time, Cancel, and one Try again for every failure, said in plain words. Claude Code's Anthropic signature is
  checked after an install. "Sign in to Claude" runs Claude Code's own `claude auth login`, which opens the browser;
  if the browser shows a code to paste, the card offers Open Terminal instead. "Sign in to Codex" opens Settings →
  Agents (1E's sign-in). Each card says which plans work, with the provider's page, and the provider notice comes
  before the first install or sign-in, until the user accepts it.
- `fake-install` (tests/fake-agents) stands in for the installers, and fake-claude answers `auth login`.
- A better starter cottage (`emmet new`, "Start with the Cottage example"): a real door, glass in the windows, a
  stone base, a path and flowers, and a room inside with a bed, a table, and a stove, 163 parts at its new 10 x 8
  default; knobs for the roof (off shows the room), weathering, and Shuffle.
- Design research and three clickable directions (session 2A, `docs/design/`): a teardown of nurb and six brick-CAD
  tools, storyboards of the nine key flows, three static HTML prototypes of every screen and state in light and dark
  (real renders, run and check output, and transcript text), `review.html` comparing them, and a brand starter.
  `scripts/contrast-check.mjs` checks the mockups' colors for WCAG AA, and each prototype's `#audit` checks every
  text element it renders.
- The design system and the frozen screens (session 2B): `apps/desktop/src/styles/tokens.css` (15 colors a theme,
  type, space, radius, elevation, motion with reduced motion, and the macOS and Windows adjustments; the site imports
  it as is), 41 components and 8 regions, on Radix primitives where one exists (`docs/design/components.md`, every state in
  `docs/design/frozen/components.html`), 47 frozen screens and states at 1440 × 900 and 1280 × 800, light and dark,
  macOS and Windows, each listing the components and tokens it uses (`docs/design/frozen/`), the final keyboard map
  and menus, the content and tone guide, the icon set (lucide-react plus Emmet's brick glyphs), and the final app
  icon, which `scripts/app-icon.mjs` turns into every platform size. `docs/design/SIGNOFF.md` freezes it (H-08).
- validate v1 (session 3A, `docs/spec/validator.md`, ADR 0013): a connection model of studs, anti-studs, holes, pins,
  axles, bars, clips, hinges, and plugs from a primitive table, the LDCad Shadow Library (CC BY-SA 4.0, credited in
  NOTICE), and overrides with test models (`data/connections/`), including exact train track and 9V switch ends;
  collisions by collision proxies cached in the parts index; and new rules: disconnected_submodel, step_order,
  step_size (from emmet.toml's `[build] age`), weak_connection, and off_grid, each finding with a concrete hint. The
  MCP `validate` summary lists findings like a compiler. placements.json may carry `allow`, `ground`, and submodel
  `copies`.
- The validator corpus: ten committed OMR models, a nightly job over 33 larger ones
  (`.github/workflows/nightly.yml`, `tests/fixtures/omr/nightly.json`), a seeded mutation generator that reports
  recall per rule, and `just bench validator`.
- emmet_dsl v1 (session 3B, `docs/spec/dsl.md`): `m.wall`, `m.row`, `m.grid`, `m.stack`, `m.fill`, `m.repeat`,
  `m.mirror`, submodels built once and placed many times (`m.submodel`, `m.place`: one `0 FILE` each, ids prefixed by
  the copy, every copy counted), `m.use` with the technique library, `m.allow`, `m.ground`, `import_ldraw`, `Rot` and
  `m.add_raw` for any angle, and the part helpers `Brick`, `Plate`, `Tile`, and `Slope`. With the parts data pack,
  Color params take only colors parts were made in. `emmet params --write-default` rewrites one default in model.py
  and nothing else.
- Steps v1: `build/steps.json` with each step's parts box and sub-assemblies ("× 4"), a layer-a-step fallback for
  parts outside any step, `emmet steps`, and the MCP `steps` tool. The cottage's door and windows are sub-assemblies,
  and every template has a baseplate switch.
- The technique library v0 (`data/techniques/`): 20 techniques, from roofs and walls to track, each with its doc, a
  render, and a test that it validates clean; `emmet technique` and the MCP `technique` tool.
  `data/ladder/rung2_reference.py`: a station beside a loop of track with a siding.
- The parts data pack (plan section 12): `scripts/build-parts-data` turns Rebrickable's catalog into a checked SQLite
  pack with a manifest; the app installs the pack it bundles (sha256-checked, swapped in atomically, the previous one
  kept for rollback); signed packs are checked against a key (a test key until 6A, and none in a release). Availability
  (available, never made in the color, never made, or unknown) feeds the validator's `color_unavailable` and
  `part_unavailable` warnings, `part_info`'s produced colors and alternates, and search's color counts.
- BOM v1: Rebrickable ids and names, availability, the color naming you choose (LDraw, Rebrickable, or BrickLink), and
  exports to CSV, Rebrickable's parts list CSV, and a BrickLink wanted list; `emmet export` writes a flat .ldr, an
  .mpd, and an LPub3D-ready .mpd. The Parts list shows availability and Rebrickable's credit, and Settings has a Data
  section.
- The window to the frozen design (session 4A): the viewer with its title row (the project chip and its menu, the view
  switch), the chat docked along its bottom, and the options panel behind a resizable separator: the model's state,
  Export, and the Options (build settings and knobs with Keep and Reset), Checks (findings in plain words, It's fine,
  Check it again), Parts (each part's picture), and Steps (the model's tree: a step shows the build up to it, a
  sub-assembly highlights every copy) tabs. macOS gets its native menus and Windows a menu bar in the title row; every
  shortcut in the keyboard map that works without an agent works (the chat's own come with 4B). Banners for a read-only project (Trust this project), offline, an old library,
  and an imported file. Settings and About (with the licenses and attributions) are dialogs.
- First run: welcome, the parts library download with its progress (a stopped download picks up where it stopped),
  Python, your agent, and the Cottage or a new model from a prompt. New makes a project in Documents/Emmet with no
  dialog; Open… takes a project's emmet.toml or an LDraw .ldr or .mpd, which becomes an imported project.
- Versions: `emmet version save|list|restore|open`, and in the app Save version (⌘S), the versions list, a version
  opened to compare, Restore (which saves the current state first), and Open as new project.
- `emmet new --import <file>`, Install command line tool (`/usr/local/bin/emmet` on macOS, the user PATH on Windows),
  Copy diagnostics, and `scripts/style-lint.mjs` (no raw colors or pixel sizes outside the tokens).
- Technique mining (session 3C): `tests/it/src/bin/mine-techniques.rs` finds the sub-assemblies official OMR models
  share on the validator's connection graph and ranks ideas by how widely sets use them; techniques aren't derived from
  the models (D-48, ADR 0003). Candidates are reviewed in batches of 20 on `docs/techniques/candidates/<batch>.html`
  (`scripts/technique-candidates`), each a sketch in the DSL with its render. 98 accepted techniques join the library
  (118 in all): houses and town buildings (stone corners, siding, half-timbering, sills, hoods, shutters, dormers,
  chimneys, lift-off roofs and floors), vehicles and trains (headlights, grilles, cabs, hinged hoods and tailgates, a
  hitch, a carriage), landscape and nature, castles and ships, and sci-fi and mechanisms. Each technique has a `PROVENANCE` note, which `emmet technique` and MCP `technique` return.
- Building styles from all of Barry's instruction books (session 3D, D-51): ten readers took methods (never pages)
  from 92 booklets of about 55 sets, and 260 techniques joined the library in thirteen reviewed batches (378 in all):
  house walls and facades, windows, doors, and porches, roofs and chimneys, rooms and furniture, gardens, blocky
  worlds, video-game worlds and retro hardware, vehicles at figure scale (with car wheels at last) and at large scale,
  micro and micropolis, sculptures and brick-built letters, sci-fi rooms and ships, and midi ships and architecture.
- Build guides: one for each scale (micro, micropolis, midi, figure, large, car 1:8), each style (town, medieval,
  blocky, video game, dinosaur park, space, pirate, modern, fantasy, sculpture), and each subject (vehicles, interiors,
  landscaping), in plain rules with the techniques to reach for. `emmet guide` and the MCP `guide` tool give the ones
  for the project's build settings, or one by name, and the doctrine reads them before the first draft.
- Options → Style offers Video game and Sculpture (design change note 002).
- LDraw files saved with a byte order mark (from Windows editors, and in some OMR files) read like any other, in the
  engine and in `import_ldraw`.
- The doctrine says how official sets are built (no joint on a joint, tie the layers, smooth faces on side studs) and
  names every technique under what it's for.
- The chat to the frozen design (session 4B): docked under the model, with the agent picker (switching starts a fresh
  conversation and keeps the old one), Start fresh, the plan badge and its usage popover, the agent's status with the
  time and Stop, Undo turn, History (smooth at 1,000 messages), and the model and effort beside Send. What the agent
  did is said in plain words: tool cards from one table of product copy, file cards that say what changed, three or
  more finished steps folded into one line, replies as markdown with no HTML, and thinking folded. Question and
  approval cards, pending redirects, the crash card with Restart, the sign-in card, and both plan limits ("Continue
  with Codex" on Claude's).
- The agent sees what you see: each message carries the parts you picked and the view, and "Ask agent to fix" shows its
  plain words while the agent gets the finding's file, line, and hint.
- Conversations per project in `.emmet/chat/`, resumed after an app restart; a version saved before each turn that
  changes the model, and Undo turn (⌥⌘Z) to go back to it.
- MCP `camera`, `selection`, and `save_version`; emmet-bus `camera` and `selection`, for the app's sessions and
  terminal agents alike.
- One tip at a time, the first time it's useful: the first knob, the first finding, and the first export.
- `scripts/scrub-transcript --trim`, which fits a live run under the 200 KB fixture limit; rung 1 replayed from 1D's
  live runs (`tests/replay/{claude,codex}/rung1.jsonl`).
- Good building technique by default (session 3E, D-52): the building rules an experienced builder applies without
  being told (`docs/spec/building-rules.md`, approved by Barry), and the `figure_clearance` rule (D-53), a warning listed
  first among the warnings, for a part standing where a figure needs to walk or sit. Spaces come from `m.keep_clear`
  (new in the DSL): the techniques that place doors, seats, porches, and colonnades declare theirs, and the agent
  declares the ones it builds by hand. The golden `broken-figure-clearance` and the faults for its recall come with it.
- The technique audit (`docs/techniques/audit.md`): every technique checked against the rules, 39 fixed. Canopies,
  porches, colonnades, and doorways clear a 1 x 4 x 6 door at their defaults and take the height a builder would
  change; seats keep a figure's room; techniques return what the next part fits against (`.door_top`, `.columns`,
  `.posts`, `.underside`), as attributes of the z they always returned.
- Five technique prompts (`docs/spec/ladder.md`, T1 to T5) that `emmet eval` runs, scored on their figure_clearance
  findings.
- The viewer, polished (session 4C): every LDraw finish (solid, transparent, chrome, pearl, metal, matte metal, rubber, glow) in a
  studio light rig with reflections, neutral tone mapping, and a ground shadow at Best; low-detail studs when a stud is
  only a few pixels across; quality presets picked by the GPU until Settings says otherwise. Hovering names a part and its color, a
  click picks it (shift, ⌘, or Ctrl adds or takes away), shift-drag's box picks what's in it, the cut-away hides everything above a layer
  (View menu, `⌥↓` `⌥↑`), Screenshot copies the view and its toast saves it, the viewer's keys orbit and zoom, and a
  finding's pin opens it in Checks. A step outlines its new parts and draws its parts box and any sub-assembly's box
  with numbered sub-steps. The build animation drops, fades, lifts away, and glides, with Replay build, Skip, and
  Settings' Animated, Fast, and Off. A 2,018-part stress model (`tests/fixtures/projects/scene-stress`), six visual
  baselines, and `tests/e2e/specs/{interact,animate,perf}.e2e.mjs`, which holds section 13's 2,000-part budgets.
- Photo to model (session 4D): drop, paste, or pick a photo (JPEG, PNG, or HEIC on macOS) in the chat, and the agent
  builds a brick version of it. Each photo is scaled to a 2,048 px long edge and re-encoded as JPEG within every
  provider's limits, saved in the project's `refs/`, and sent as image content to Claude Code and as `localImage`
  items to Codex. The first photo says once where it goes and under whose terms. A sent photo opens the compare view,
  beside the model, without moving the camera. The doctrine says how to build from a photo and when to ask for
  another angle. `emmet eval --rung photo --subject <id>` runs the photo rung's dry run with the fake agents
  (`--dry-run`) or scores Barry's hand session (`--score <project> --rubric P,R,B`), sending nothing to an agent.
- Technic by holes (session 4G): part_info, `emmet part`, and the DSL name every Technic pin hole, axle hole, pin,
  and axle of a part, with where it is and which way it runs; `Handle.hole`, `m.add(..., hole=)`, `m.beam` (a beam
  laid from one hole to another on a whole-stud triangle), and `m.insert` (a pin or an axle seated in a named hole).
  The validator takes an axle through a wheel's hub as no collision and a wheel on its axle as no weak connection, a
  pin or axle must be in its hole to hold, and a pin that misses its hole gets a hint that names the hole. Ten
  display-bike techniques, sized to a photo: motorbike_frame fits whole-stud beams to the photo's head, crank, seat,
  and rear axle with a level top tube; swingarm_shock hangs the rear wheel on one shock that is its spring;
  suspension_fork steers on a triple tree and carries the front axle on sliders that run on the fork tubes, a shock
  each side as the spring; every axle has a bush, a crank arm, or a cross block on it, so nothing slides out;
  kickstand stands the bike from the left swingarm arm, with no base; chain_drive and handlebars, with the brake discs
  and the chain's sprocket on the fork and the swingarm, put on with their axles; and
  bike_seat_rack (the seat and rack on a spine pinned to the top tubes, with the rear fender and tail lights),
  battery_case (the battery in the frame's triangle), and front_fender. The large guide's Display bikes has the agent
  measure the photo first. ldraw-mini moves to LDraw 2026-10, the release Emmet pins, and adds an axle 16 and a cross
  block 2 x 2. The build settings are Size (how big the model is: Micro, Micropolis, Midi, Figure scale, Display, or
  1:8; Scale and Pieces made one), Detail, Age, Style, and Base: no setting names a part count, and the agent builds
  to the size and the detail and says what the count came to. An older emmet.toml's `scale` reads as the Size. In
  the app, New model from a prompt opens a dialog that asks the model's name and its build settings (size, age,
  detail, style, base) first, so the agent builds to them from its first turn; Options shows them as a line of
  words with Change. Base picks the starter model (None: no parts; a size: that green baseplate), and the viewer
  draws a faint stud grid on the table under every model (not in pictures); a model that opens empty is framed when
  its first parts come. The validator's step_order warns of a part threaded onto an axle or pin after earlier parts
  are on it both sides, so it can't slide on, and the bike techniques put such parts on with their axles. In the viewer, shift-drag pans and ⌥-drag draws the selection box, and the camera comes fully to rest after a drag
  (OrbitControls' damping no longer creeps it on by a hair a frame).
- Building instructions as a PDF (session 4E): Export → Instructions → PDF in the app, and `emmet export --format pdf
  [--paper a4|letter]`, with no LPub3D needed. A cover; the steps, two to a page, each with its number over its parts
  box and its new parts outlined in red; a camera that stays put through a run of steps and follows the work; each
  sub-assembly in a framed box with numbered sub-steps, "2x" when the step puts on two, and a line to where it goes;
  arrows for parts that go on sideways, zoom boxes for parts out of sight, and the turn icon when the model turns; the
  parts list with part ids and color names; page numbers. A4 or Letter by the locale. Emmet writes the PDF itself
  (ADR 0014): the Cottage's 106 pages take 16 s.
- A sub-assembly's own steps in the viewer (session 4H): in the Steps tab, a sub-step under Built apart shows its
  sub-assembly on its own, built up to that sub-step with its new parts outlined, in a frame like the instructions'
  boxes, with the camera on it. `[` and `]` (and the arrows on its bar) move through its steps; a main step, `Esc`,
  the sub-assembly's row, or Back on its bar brings the model back with the camera where it was.
- The style measures (session E1, D-57): `emmet check --json`, `build/validation.json`, and the `validate` tool carry a
  `style` block (exposed studs, the shaping, basic, newer, and dated shares, and the footprint), read against the
  expert bar in `docs/spec/expert-style.md`. `m.studded(*ids)` marks parts whose studs show on purpose.
- Rung E, build like an expert (`emmet eval --rung expert`, a dev tool): four subjects with their own prompts and photos,
  scored by Barry on four scores (expert style added) with the style measures beside them.
- The parts current sets use (session E2, D-58): the parts data pack counts how many sets since 2015 use each part,
  overall and in the City, Creator, Friends, and Modular Buildings families. Part search ranks by it after name and size,
  and each result says `recent_sets`, `last_year`, and for a part no set has used after 2010 the `current` one. The
  vehicles, town, and modern guides list "Parts designers use" by job (`data/palettes.json`, from `emmet parts-data
  palette`).
- Placement by connection in the DSL (session E3, D-59): `Handle.connector(name)` and `Handle.connectors(kind=, facing=)`
  give a placed part's studs, anti-studs, bars, bar holders, clips, and hinge fingers; `m.attach` puts a part on them
  (a tile on a bracket's side studs, a bar in a clip at an angle), `m.mount` a submodel built in its own frame, and
  `m.hinge` a submodel on fingers or a clip at an angle. The validator checks the joints like any others.
- The expert review in the build loop (session E5, D-60): a `compare` MCP tool sets the user's photo beside the model
  rendered from its angle (a named view, or a yaw and pitch), as one image; four style warnings join the checks
  (`exposed_studs`, `basic_parts`, and `out_of_class` for a System-built vehicle, `dated_part` with the parts pack),
  each naming the technique to use; the doctrine's loop reviews the build against the photo and the warnings twice a
  turn. The Cottage and thirteen techniques now use the current part where an older one had been replaced.
- The official model catalog (session E6, D-61): `data/official/catalog.json` lists the vehicles, buildings, and other
  builds in LDraw's Official Model Repository, each set's file split into its models (figures and small props are
  counted, not listed). For each it gives its kind, set, theme, and year, words for search, its size and style
  measures, how many of its parts the library lacks, and its author and license. It holds facts only;
  `scripts/omr-catalog-fetch` and the `catalog-official` dev tool build it.

- A run records which techniques the model's own code used and the parts each placed (`build/manifest.json`'s
  `techniques`), and every `emmet eval` score shows it as "Technique use", with the parts built by hand
  (session E10). The baseline before any new technique: `docs/evals/2026-12-07-technique-use.md`.
- Every technique says its job, family, scale, and style, and `technique` (and `emmet technique`) searches them:
  no arguments list every job with its approaches, and words, a job, a family, a scale, or a style give the matches
  grouped by job (session E10).
- A project can keep its own techniques in `techniques/`: `m.use` runs one before a library technique of the same
  name, refuses one that leads outside the project, and `technique` marks it the project's. `techniques/` is a source
  (the inputs hash, the watcher, and versions) (session E10).
- New projects record a random `seed` in `emmet.toml`, and the techniques with a random texture take their seed from
  it when the model doesn't pass one, so a project rebuilds the same and two projects differ; a project without a
  seed builds as before (session E10).
- In a project with a seed, `technique` lists each job's approaches in an order the seed sets, the project's own
  first, and the doctrine and guides say to take the first that suits the look, so two builds of one prompt start
  from different approaches; with no project, or a word search, the order is as before (session E10).
- In a project with a seed, `official_models` lists one model a set (its best match, then its biggest file), leaves
  out pieces under 30 parts (figures, steps), and puts the five newest close sets first in the seed's order, the
  older and farther ones after them, and names the first of them its `pick`; the doctrine and guides say to start
  from the pick unless it misses something the user asked for, so two builds of one prompt start from different
  models (session E10).
- `official_models` and `technique` take `closest` (`--closest` on the command line), and the doctrine passes it when
  the user gives a photo or describes the look: the closest models with no seed order and no pick, and each job's
  approaches in the plain order, best match first, otherwise by name (session E10).
- For a photo of a current car or pickup, the vehicles guide names `current_car_doors` and `rounded_cab_roof` for the
  cab again (session E10).
- `rounded_cab_roof` takes `shape="flat"`, a current pickup's flat roof rounded only at its front edge, and the
  doctrine says to fit a technique to a photo through its options, not to build your own version of its part
  (session E10).
- The guides name a job, not a technique, where a job has several approaches, and send the agent to `technique` for
  it (session E10).
- In a project with a seed, `guide` also gives the project's look, a feel and a main and an accent color its seed
  picks, and the doctrine says to build in it when the user leaves the style or the colors to the agent (session
  E10).
- The variety prompts V1 to V3 (a house, a car, a castle; `docs/spec/ladder.md`): `emmet eval --rung V1` runs one
  build at a time into its own folder, and `emmet eval --rung V1 --compare <project> …` sets a prompt's builds side by
  side and scores their choices (the official model started from, techniques, the word arguments given them, main
  colors); two builds that share more than half count as alike (session E10). `--score <project>` scores a technique or variety prompt's hand session in the
  app from the chat it kept, as the photo and expert rungs do.
- 108 new techniques, accepted by Barry from batches 20 to 26 (H-29), each written from the method a builder or an
  official set's instructions describe (`docs/techniques/sources.json`); every one of the 25 jobs now has at least six
  approaches (`docs/techniques/jobs.md`) (session E10).
- The parts pack keeps the parts list of each vehicle set since 2015 (1,384 sets), and the MCP tool `set_parts`
  (`emmet sets parts`) gives the parts current sets of a subject use, grouped by job, each with its set count and top
  colors; the doctrine has the agent ask it before swapping a vehicle's cab, hood, roof, doors, or windscreen
  (session E11).
- `check` and `validate` report how much of the official model a project started from is still in place, and the
  doctrine says to change it, not rebuild it (session E11).
- A `vehicle_facing` warning: on a vehicle, a hood slope that falls toward the cab or a lamp at the front or back
  that faces up, which renders hide; the vehicles guide says how sets build both (session E11).
- Ten techniques mined from current sets, each part where the set puts it, with the model's CC BY credit:
  `city_crew_cab` and `city_truck_front` (60216), `rounded_truck_nose`, `two_door_truck_cab`, and `tow_truck_bed`
  (10264), `speed_champions_chassis`, `speed_champions_nose`, and `speed_champions_cab` (75893), `angled_light_nose`
  (42639), and `vintage_fenders` (40448); the vehicles guide names them for a current truck, pickup, or car (session
  E11).

### Security

- The chat never starts an agent in a project that isn't trusted: the agent CLIs read a project's own instructions,
  settings, and hooks as they start, so a shared project could have run its own commands on the first message (5B).
- Security review 1 (`docs/security/review-1.md`, 5B): every section 15 threat with its control and tests, the
  capabilities audit, and the dependency audit. The trust secret is written private; gitleaks runs over the whole
  history on every PR, prose-only ones too; a test fails on any capability without a command; rmcp is 3.9.0.
- A photo keeps none of its metadata: Emmet keeps only what a decoder needs (so every EXIF with its GPS, XMP, ICC,
  IPTC, comment, unknown segment, and anything after the image is dropped) before it saves or sends one, and
  refuses one in `refs/` that still has any, naming it, before the message is saved (4D).
- A photo is saved in the project only when it's sent, so one removed from the composer never reaches `refs/`,
  where the agent looks; transcripts keep no image bytes either way, and `chat_photo` reads nothing over 3.75 MB
  and no link (4D review).
- emmet-bus authenticates both ways: the token never crosses the socket, each request and reply proves it bound to a
  fresh nonce and the message, and a seen nonce is refused. The Windows pipe is user-only (ADR 0009).
- ChatGPT tokens live only in the OS keychain, and a session's API key or access token is replaced with `<redacted>`
  in its transcript and chat wherever the CLI echoed it; leak tests grep every output for every token (ADR 0011).

### Fixed

- Windows (5B): a write waits for a file a sync client, a scanner, or the indexer holds, instead of failing the
  build; the app and the `emmet` command find each other whatever case the data folder is named in; a project on a
  network share reads as `\\server\share`; the viewer follows a change of screen scale and draws again after the
  graphics context is lost; the title row's menus no longer slide under the view switch in a narrow window, and have
  Open recent, Exit, and Full screen (F11); agent CLIs installed by pnpm, Volta, or a machine-wide npm are found,
  and an npm shim runs with the node beside it; an old or missing WebView2 gets a message that says what to install.
- A double click on the title row maximizes the window, as other apps' do: the capability now allows Tauri's
  drag-region command for it (4D).
- A turn cut off by Emmet closing or restarting ends with a note that says so, instead of the dock going quiet (4D).
- `tests/replay/derive.mjs` gave the derived rung 1 fixtures every quoted prompt after rung 1's, the later rungs' too;
  it reads rung 1's section alone (4D).

- The chat's history and the agent's transcripts never write through a link a project carries (4B).
- The steps showed a sub-assembly's parts by their own sub-step, so a step hid parts of a copy it had put on, and
  showed parts of copies placed later (4C).

- headlights' lenses floated 0.2 studs in front of their bricks, bracket_side_panel hung its panel on the brackets'
  backs, and grass_edge's example cliff stood on nothing; the checks that let them through are stricter now (3D).

- Versions never read or write through a link, and an untrusted project's versions can't be restored or copied out as
  a trusted project. An export's file name can't leave Downloads, whatever the project calls itself (4A).
- The cottage template at an odd width (7, 9, …): the ceiling left one stud unplated, and the roof above it floated.
- Sign in with ChatGPT on Windows: the credential record (three tokens) is longer than the 2,560 bytes a Windows
  credential holds, so the sign-in failed after OpenAI's page. Long secrets are now split across credentials on
  Windows (1F, found in its Windows hand check).

- `saucer_petal_panels` could leave a tile floating where its round-corner plate has no stud, and
  `engine_bay_greebles` could put 10 parts in a step, at seeds other than their examples' (session E10).

### Changed

- The agent starts from an official model and adapts it (session E8, D-61): the doctrine's new "Adapt, don't invent"
  calls `official_models` before the first draft, then `start_from`, and adapts in order (recolor, remove and clear
  `leftover_part`, add or swap sections, resize along the original's sections); it builds from scratch only when
  nothing is close, still keeping the nearest model's sections. The vehicles, town, and modern guides lead with it.
- The style warnings pass every current figure-scale official vehicle as designed (D-64): `basic_parts` warns when
  plain bricks and plates are over 46 % of a vehicle, the most any of them has, instead of when the shaping share is
  under half; `exposed_studs` and `out_of_class` are no longer warnings (official sets span both), and their measures
  stay in the style block.
- `emmet eval --rung expert --score` names the official model a run started from and its credit, or says it was built
  from scratch (session E9).

- Copy diagnostics adds what draws the window (the graphics card or software renderer, the quality picked) and how
  fast it has been: start-up, the last build's run and draw times, and the last motion's frame time (5B).
- The perf spec checks section 13's budgets at about 100, about 500, and 2,000 parts, on any machine with a
  graphics card, either OS (5B). CI's `nsis` job installs, reinstalls, and uninstalls the installer it builds.
- A step's number is over its parts box, on screen and in the PDF (Barry, 2026-11-05; design change note 006).

- The agent builds a finished model by default: the doctrine's "Finished, not basic" has it build at High detail and a
  good set's size when Detail and Pieces are Any, and "Keep it lean" now means few tool calls, never few parts. The
  first draft still comes within a minute, for any subject. The photo rung's part ranges are a display set's (4D).
- A command the agent runs is said in words from what it does ("Looked through the project", "Tried the model"),
  never "Ran a command"; a quiet stretch after a step says "Thinking", then bench words ("Sorting parts", "Choosing
  colors") every 15 seconds (4D).
- The viewer draws one bucket per part and finish, each instance carrying its color: 229 draw calls for the
  2,018-part town block, from 647, and 272 for the Cottage, from 523 (4C).

- The Cottage template is rebuilt as the MVP's example (3D, Barry's yes): a stone-and-plaster cottage with a bay
  window, a porch, a dormer, an outside chimney, two furnished rooms, a roof that lifts off as one piece, and a garden,
  903 parts. Its eight knobs are season, roof style (tiles, slate, shingles, thatch), wall finish (plaster, brick,
  timber, siding), garden (tidy, wild), lights, roof (lifted off to show the rooms), weathering, and seed; width and
  depth are 14–20 and 10–12. A detailed model may name up to eight knobs (two to five otherwise).
- Technique examples are checked standing on their lowest level, as on a baseplate, so a floating part can't pass as a
  separate toy on the table.
- The Cottage keeps a figure's way clear (3E): its porch stands to the front door's top and tucks under the eaves, the
  clock that hung over the doorway is gone, the narrowest house has no hearth, the kitchen table goes in only in the
  widest house, and its lamps, snowman, and lawn bed stand clear of the doors and the bench. 905 parts at its defaults.
- The doctrine's loop fixes figure_clearance after the errors and looks in the render for a door a figure can walk
  through, a seat it can sit on, and every roof edge meeting what's under it; the figure-scale guide has the clearances.
- Search ranks corner shapes ("Corner Round") below plain ones unless the query says "corner".

- `m.wall` lays each course in bond over the joints of the course below that a `m.wall` laid, so no joint sits on a
  joint and the course over a door or a window bridges its edges. The cottage template is rebuilt to it: long bricks
  in bond, interlocking corners, a roof and ceiling whose seams step across, and gable ends in the wall color (147
  parts instead of 165).
- The cottage template splits its walls, ceiling, and roof into steps of 8 parts or fewer.
- The E2E app stays out of the way on the Mac running it (D-50): it doesn't take focus or show in the Dock, and it
  keeps drawing while other windows cover it, so CI's Mac E2E runs while Barry works.
- The Mac app comes first (D-43): CI's Windows jobs are paused (a manual run's "windows" box runs them), and
  Antigravity, Cursor, and Grok wait until after the MVP.
- The Windows pause is over (D-43, session 5B): CI's Windows jobs run on PRs again, scoped by path, and the manual
  run's "windows" box is gone.
- CI runs only what a change can break (`scripts/ci-scope.sh`): prose skips the OS jobs, the UI skips Windows, a push
  after a green run tests only its own commits, and main doesn't rerun merged PRs. Everything runs weekly, by hand, or
  with the `full-ci` label. `just test` builds only when a suite needs it, and the 0B spike crates left the workspace.
- Agent permissions are sandbox first (D-40), section 10 quotes OpenAI's current wording, and the LDCad shadow
  library's connector data will ship as its own CC BY-SA 4.0 file (Q-01).
- The plan adds setup without a terminal (D-41, session 1F: one-click install of Claude Code or Codex and sign-in
  with no terminal) and Google's agent (D-42: Antigravity in terminal mode in 1F, and in the chat pane in 4F).
  The terms gate (D-37) now builds on Barry's best reading of each provider's published text, with a use-at-your-own-risk
  notice for users, instead of waiting for written confirmation.
- `docs/design/notes.md` holds the design and feature notes from the 1C live check, required reading for 2A. 4A gets
  a default Emmet folder for new projects, 3B a baseplate on/off parameter in every template, 4B nurb-style agent
  switching with Start fresh, and choosing a step hides the later ones (section 13, 4C).
- Body boxes keep underside tubes (a 1 x 1 round plate measured 3 LDU tall) and leave out hand-drawn corner studs
  (door and window frames measured a stud taller than they stack); the parts index rebuilds itself (schema 2).
- The LDraw library pin moves to 2026-10: LDraw replaced `complete.zip` and serves no older one, so fresh installs
  failed the 2026-09 sha256. From 6A, Emmet mirrors each pinned release as a GitHub Release asset (plan section 12).
- The app fills its window: the panes take the height left by the title bar, any notices, and the status bar.
- The plan's rail shows one session under Up next, the first in plan order.
- Checking for the Codex API key no longer reads it, so a rebuilt dev app doesn't ask for the login keychain password
  at launch; the key is read only when a Codex session starts.
- The chat is a sidebar on the left of the window, resizable like the options panel, with the whole conversation
  always shown; the viewer is in the middle. History, Hide history, and View → Show Chat History are gone (design
  change note 007).
- `official_models` ranks by words times how near each model's size is to the size asked, and finds 10264's tow
  truck for "tow truck" and "pickup"; a model its file places at an angle is measured and started square, on the stud
  grid (316 catalog footprints change; 10264's truck from 13.6 to 7 studs wide) (session E11).
- `current_car_doors` and `rounded_cab_roof` are gone: Barry judged them beside current sets, and the mined cabs
  replace them (session E11).

# Emmet screencast style

## Look and tone

- Cards use Emmet's dark theme: warm dark surfaces, the orange accent, and the Emmet Builder wordmark (dark variant).
- Record the app in its dark theme.
- Callout colors: orange (primary) for pointers, green for a check that passes, amber for problems the agent left.
- Chapter cards say "Step N of M" and the section title. The role line is the actor ("You" or "Claude Code").
- A video that names LEGO puts the trademark line from `TRADEMARKS.md` in the summary card's footer.

## Voice

- ElevenLabs account `budgeteer`, the maintainer's personal account. The voice is the maintainer's own clone (American).
- "Emmet" is spelled "Emmit" for the voice: "Em-it" came out as two words ("M. It"). The transcriber writes it
  "Emmett", which is the same sound. "LDraw" is spoken "L Draw".
- Avoid ending a line on "base": "and no base" was heard as "and no bass". "baseplate" is clear.
- Narration names the agent ("Claude") and the UI exactly as it reads ("New model", "Figure scale", "Checks").

## Environment

- Emmet is a desktop app, so the Chrome recorder can't record it. Instead:
  - Build the debug app with WebDriver: `just e2e-build`.
  - Run `target/debug/emmet-desktop` from the repo root. Its WebDriver server listens on port 4445
    (`TAURI_WEBDRIVER_PORT` changes it).
  - Drive it with webdriverio's `attach` (a desktop actor with the kit's `beat`/`cue` interface).
  - Record the window with ffmpeg's avfoundation screen capture, cropped to the window and scaled to 1920x1080.
- Screen Recording: the agent's own terminal app (Orca Agents) doesn't have the permission, and granting it means a
  relaunch that ends the session. Terminal.app has it, so a small daemon runs in Terminal (started with
  `osascript ... do script`) and takes `start <file> <crop> <device>` / `stop` commands through a named pipe. The first
  `do script` asks to let Orca Agents control Terminal (Automation).
- The WebDriver build runs as an accessory app: there's no Dock icon and no menu bar, and it can't be brought to the
  front (AXRaise doesn't hold once another app is active). Record on the MacBook's built-in screen (avfoundation
  device 6, origin -1728,0), kept clear while recording, rather than the main screen in use.
- Window size 1440x810 (set through WebDriver's window rect), on a 2x display.
- The debug build uses the repo's `.dev-data`, which holds the full LDraw library. Claude Code runs on the maintainer's own
  sign-in, and the chat shows that plan's usage.
- Emmet's CSP (`style-src 'self'`) blocks the overlay's inline `<style>`. Adopt the same CSS as a constructed
  stylesheet (`document.adoptedStyleSheets`), which the CSP doesn't cover.
- Photos go into the chat by a script drop on `#dock .composer` (as `tests/e2e/specs/photo.e2e.mjs` does), because
  WebDriver can't drive the file picker. On camera, a thumbnail rides the drawn cursor in from the left edge. Strip
  phone photos' metadata first (`ffmpeg -map_metadata -1`): the app reads geotags.

## Test data

- Start from the start screen ("What do you want to build?"), which shows when the last project is missing, and click
  "New model from a prompt" (`#start-prompt`). It opens the same New model dialog as ⌘N, with no other project behind
  it.
- That start screen can show a notice (`#app-problem`, `#first-run-problem`) with a full personal path. Hide it before
  recording.
- Explore in a throwaway project, then quit the app, delete that folder, and relaunch, so the take starts clean.
- Don't open the project menu on camera.
- Dismiss the one-time tips off camera: the photo notice (`#photo-notice-ok`) and the Parts tab's export tip
  ("Got it").

## App quirks

- Radix triggers (the project menu, Export) open on pointerdown, which WebDriver's click doesn't send. Dispatch a
  synthetic pointerdown, or focus and press Enter. Radix tabs (`#tab-checks`, ...) do open on a WebDriver click.
- Synthetic pointer drags move the viewer's camera (as `tests/e2e/specs/interact.e2e.mjs` does) but not a Radix
  slider. Change a knob by focusing its thumb and pressing the arrow keys.
- `#chat-stop` exists only while the agent works: wait for it to appear and then disappear to know a turn ended.
- A real agent build takes many minutes (the work truck took 14). Record it once, then speed it up to fit its lines,
  with a "Sped up N×" caption giving the real factor, and play the finish at 1×.
- If the build ends with problems, send one follow-up off camera and caption it on the next scene ("After one
  follow-up: ..."), so the jump from problems to none isn't hidden.
- The embedded WebDriver rejects webdriverio's partial-text selectors on attribute selectors (`[role=tab]*=Checks`).
  Use ids.

## Videos made

| Date | Topic | Length | Work dir | Feedback |
|------|-------|--------|----------|----------|
| 2026-12-04 | Emmet demo: a work truck from photos and a prompt, built by Claude Code (59× build) | 2:21 | `tmp/screencast/emmet-demo` | |

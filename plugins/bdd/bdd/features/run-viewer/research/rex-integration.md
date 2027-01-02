# Rex side pane and Rexidian reading pane

**Research question.** How can a developer keep working in Rex, watch one feature and open the exact Markdown leaf they select without disturbing the runner or losing their place?

## What the interfaces support

The [Rex targeting guide](https://www.superlogical.com/rex/docs/automate/cli) distinguishes a session, a window (tab) and a block (pane). Full IDs disambiguate matching labels. Focus can move between a keypress and a launch. A background process shared by several panes also cannot reliably infer its caller from the environment or `rex whoami`.

The [Rex CLI reference](https://www.superlogical.com/rex/docs/reference/cli) and installed Rex 1.0.1 client (`rex split --help`, `rex version --json`, API revision 31) support a new terminal beside a specified block, a percentage split, focus control, a working directory and a direct command. The bundled Rex skill documents the new block ID at `.block_ids[0]` in the JSON response. Creating a block alone does not confirm the child loaded the right feature.

Installed Rexidian 0.4.0 (`rexidian --version`, `rexidian --help`) accepts a Markdown file directly. A directory or omitted argument opens a picker. It reloads changed files and offers scrolling, outline, search and quit. Its help lists no command for retargeting an existing reader or freezing a historical version. The installed help is the source for these details. No matching public Rexidian manual surfaced in the search.

The installed Rexidian **⌥⌘M** binding invokes `rexidian_open`. Its Lua action calls `rex.session.new_split` with the invoking block as anchor, horizontal direction, the new block after the anchor, ratio 0.5 and focus enabled. This establishes the intended right-hand placement and keyboard behavior. The viewer should reproduce those settings directly. Simulating the keystroke would open Rexidian's file picker.

## Automatic launch and reuse

Capture the calling session, window, block and launch directory at invocation. The [coordinator](../../../../skills/run/coordination.md) should request a viewer only after a successful checkpoint start or explicit resume, outside the checkpoint transaction. An existing active coordinator, failed start or rejected resume must leave the layout and focus alone. Routine work, including retries and phase changes, never triggers another split.

Use the canonical feature location and exact run ID to open directly in follow mode with the current phase expanded. Preserve the original launch directory for Backspace. Do not send owner or takeover handles to the viewer. The [checkpoint protocol](../../../../skills/run/protocol.md) distinguishes a successful resume from a status response for a run that is already active.

Before splitting, identify a live viewer in the same Rex window by its **current** feature location and run ID. Focus a match and restore follow mode. A changed selection invalidates the original match. A title, a slug or the process’s original arguments alone cannot establish current selection. Preserve unrelated viewers. A successful explicit resume after closure opens a fresh viewer. Leave it open at the last recorded outcome until the user closes it.

The coordinator attempts automatic launch without making execution depend on its success. If the target is ambiguous or lost, Rex is unavailable, or the viewer fails, report the limitation once and continue without guessing, retrying the run or waiting for viewer exit. A lost split acknowledgement requires checking the layout before any further launch.

## Manual launch and Markdown reading

1. Capture the launch directory and any explicit search root before splitting. Keep the picker on the same host. Resolve the owning app root, feature and optional run per selection. A caller can launch above several projects. Obtain full session and anchor block IDs from an unambiguous caller or explicit selection. Confirm that the anchor belongs to the target session and window. If it moved or the caller is ambiguous, ask for a target before splitting.
2. For standalone browsing, the proposed right split leaves focus on the developer's work and takes 30% of the width. The automatic split instead takes half and receives focus. Render against actual available cells after a resize. Keep the returned viewer ID independent from the work block ID.
3. On explicit Enter for a Markdown leaf, validate the exact readable regular file under the selected feature, including its parents. Reject unsafe links, traversal and missing files. Use a verified absolute file argument so spaces, similar names and current directories cannot change the selection. Reconfirm the original work block, then place the focused reader below it. This preserves the full height of the narrow tracker. Keep the tracker selection, folds, scroll and follow mode intact.
4. Let the reader and viewer exit independently. Do not close the tab or session, send keys to the work pane or issue runner commands. A missing reader or stale anchor gets a local explanation, leaving navigation usable. On a timeout, inspect the target layout before any retry to avoid duplicate splits.

These are **illustrative argument templates**. Names in capitals represent resolved values passed as distinct arguments. The templates show automatic startup, standalone browsing and a Markdown open, respectively. The first uses a proposed internal viewer entry point with an absolute feature path and the original launch directory. It runs inside the new split and must not create a second pane. For the picker, preserve the original working directory and pass the resolved discovery scope independently of the currently selected app. Switching features stays in the same viewer pane. VIEWER is a proposed executable. No commands below were run.

```text
rex split -s SESSION -b WORK --split=right --ratio 50 --focus=true
    --shell=none -c LAUNCH_DIR --json -- VIEWER FEATURE --run RUN_ID --follow
rex split -s SESSION -b WORK --split=right --ratio 30 --focus=false
    --shell=none -c LAUNCH_DIR --json -- VIEWER FEATURE
rex split -s SESSION -b WORK --split=below --ratio 50 --focus=true
    --shell=none -c APP_ROOT --json -- REXIDIAN MARKDOWN_FILE
```

Each pair of lines represents one invocation. Use resolved executable paths with direct execution, omit `--wait` for long-lived tools and keep private checkpoint contents out of arguments, labels and environment variables.

## Tradeoffs and remaining questions

- **Fresh reader per explicit open** works with the documented file interface. It can crowd the work area. A single reusable reader would save space but needs a verified way to load a specific file without typing into an arbitrary pane. A split below the tracker sacrifices valuable vertical space and limits Markdown width. A separate tab hides the live tracker. Prefer fresh readers for the initial design and let the developer close them with `q`.
- **Current file versus historical report.** Show a changed or unverified file as such before opening it. Never substitute a similarly named file or imply a live-reloading reader is a snapshot. If the original file is missing, keep the recorded leaf visible and explain its unavailability.
- **Other openers.** The installed Rex guide describes `rex open` as a handoff to a client computer's default app. That cannot guarantee a Rexidian pane. Avoid silent fallback, file transfer or configuration changes.
- **What remains unobserved.** This research used documentation, local binding inspection and CLI help. The viewer still needs a way to report its current selection and receive a follow request on reuse. No live split, focus change or render was attempted. Confirm layout and focus on a real supported installation, distinguish two same-named reports by content, and check that quitting either viewer leaves the runner alone. Remote display behavior and safe reader reuse remain open. A path checked at selection time can change before a separate reader opens or reloads it. The path interface alone cannot guarantee immutable contents.

# Choosing a terminal UI for the run viewer

**Recommendation for review** — Use Python and Textual in an optional viewer process. It supplies the tree, styling, input handling and headless interaction tools this design needs. The existing BDD checkpoint helper already uses Python. Keeping the viewer separate lets people run BDD without installing a UI toolkit.

## Questions that distinguish the options

- Can the pane show status, a useful label and the current selection together in 40 columns?
- Can it update one branch while the developer reads another, keep Vim commands local to the tree and delegate Markdown to Rexidian?
- What must ship alongside the plugin, and what new maintenance work would that create?

## Toolkit comparison

| Stack | Hierarchy and visual control | Input, refresh and resize | Distribution and tradeoff |
| --- | --- | --- | --- |
| **Textual** | Its [Tree](https://textual.textualize.io/widgets/tree/) supports child data, leaves, open branches, adjustable indentation, custom label rendering and individual label updates. [Styles](https://textual.textualize.io/guide/styles/) separate status and cursor treatments. | [Focus and bindings](https://textual.textualize.io/guide/input/) can separate tree navigation from search input. [Workers](https://textual.textualize.io/guide/workers/) can take file reads off the UI thread. [Pilot](https://textual.textualize.io/guide/testing/) supports key presses and terminal sizing. | Ship a separate Python entry point and its dependencies in an [isolated environment](https://docs.python.org/3/library/venv.html). The [package metadata](https://pypi.org/project/textual/) specifies Python ≥3.9 and <4. Pin a compatible release at packaging time. |
| **Bubble Tea + Bubbles v2** | The [interactive tree](https://pkg.go.dev/charm.land/bubbles/v2/tree) has node toggles, key maps, styles, viewport offsets and size controls. [Lip Gloss](https://github.com/charmbracelet/lipgloss) can style the surrounding summary. | [Bubble Tea](https://pkg.go.dev/charm.land/bubbletea/v2) routes keys, scheduled work and window sizes through an update function. This makes follow and browse transitions explicit. | A [Go executable](https://go.dev/doc/tutorial/compile-install) could ship per supported target. Adds builds, distribution and a language boundary for the Python helper. Best alternative if a prebuilt executable is essential. |
| **Ratatui + Crossterm** | The separate [tui-tree-widget](https://docs.rs/tui-tree-widget/latest/tui_tree_widget/struct.TreeState.html) tracks selected and open nodes. [Ratatui](https://ratatui.rs/concepts/rendering/under-the-hood/) lets the app draw every cell of a frame and writes differences to the terminal. | [Crossterm](https://docs.rs/crossterm/latest/crossterm/event/enum.Event.html) supplies key and resize events. The application coordinates these with refresh scheduling and redraws. | [Cargo builds](https://doc.rust-lang.org/cargo/commands/cargo-build.html) for chosen targets. Attractive for bespoke rendering, with more responsibility for the event loop and compatibility across crates. |
| **Urwid** | [TreeWalker and nodes](https://urwid.org/reference/list_walkers.html) expose focus, traversal and cached widgets. A good fit for lazily populated branches. | [MainLoop](https://urwid.org/reference/main_loop.html) offers timed callbacks, palette registration and input hooks. The developer assembles key handling and responsive row formatting. | Shares Python packaging with the runner. Prefer this if a custom walker is central. For this design, Textual offers a more direct path to a styled tree and size-specific interaction checks. |

## Design implications

**Spend columns on the work.** Textual defaults to four columns per indentation level. Four levels consume 16 of 40 columns before the status or label appears. Start with two columns per level, a short status token and a distinct cursor. For deeper paths, summarize ancestors and reveal the full selected label in a detail line. Recompute the label budget on resize. Keep the state legible in monochrome.

**Keep identity outside the widget.** A correction can insert a row before the selected report. Store the selected item, open nodes and first visible item by stable run and item identity. Preserve those anchors on refresh. For example, when a sibling finishes, change its label and parent summary without moving the cursor. If the selected item disappears, move to its closest surviving ancestor and explain why. Never open the item that merely inherited its screen position.

**Protect the workflow boundary.** Feed the UI a read-only, sanitized snapshot. Render checkpoint text literally. Apply new data only to the matching selected run, skip unchanged snapshots and discard late responses after a run switch. Keep polling and document opening independent of the coordinator. Key sequences such as `gg` and `za` need explicit prefix handling. A search field must accept those letters as text.

## What remains uncertain

This comparison uses published APIs. Startup cost, idle CPU, redraw behavior during bursts, key interception by Rex and character widths in the actual terminal remain unmeasured. Confirm whether the plugin can distribute a separately provisioned Python environment before committing to Textual. If the deployment target requires a prebuilt executable, revisit Bubble Tea first. Neither option should install dependencies when a developer opens a feature.

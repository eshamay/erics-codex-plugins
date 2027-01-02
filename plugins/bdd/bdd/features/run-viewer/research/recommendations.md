# Design recommendation for review

**Start with A, the phase tree, in an optional Python Textual process.** A developer can see that a check failed, that its sibling is still running, and which report to open without leaving the roadmap. The pane should be useful before the first keystroke. This is a design proposal based on interface documentation and source inspection. No interactive prototype or user study has been run.

![Three layouts with the same selected report, one defect and one running task](../mockups/comparison.svg)

[Open the comparison](../mockups/comparison.svg) or inspect the six monochrome states per design below. These are qualitative judgments for the proposed side pane.

| Criterion | [A · Phase tree](../mockups/design-a.md) | [B · Wave timeline](../mockups/design-b.md) | [C · Vertical stepper](../mockups/design-c.md) |
| --- | --- | --- | --- |
| Readability | One list, aligned state labels | Easy to read in order, current facts mixed with earlier ones | Roadmap always visible, focus moves between areas |
| Density | Folds release space for reports | Repeats tasks as they change | Route takes space from details |
| Discoverability | Triangles mark actions in place | Event expansion is natural for history | Must learn where details appear |
| Keyboard effort | Move directly between open branches | Search or scroll to reconnect related events | Switching branches replaces the detail area |
| Visual polish | Quiet hierarchy, persistent issue summary | More movement as events arrive | Strong alignment on tall panes |
| Implementation cost | Built-in tree plus stable identity | Event grouping and history gaps | Two coupled viewports and focus restoration |

## One feature picker for all layouts

Keep the [feature picker](../mockups/feature-picker.md) outside the per-run tree. A single searchable list makes features in separate repositories equally accessible. Capture the launch directory before Rex changes the child's working directory. List every qualifying feature in that subtree. Use the location as identity so a duplicate slug is an explicit choice. Resolve an explicit directory as its own scope and an exact feature path as direct entry. A unique slug can bypass the list once discovery completes.

A comprehensive scan costs more than looking for the nearest project. Render partial rows as they arrive, keep scanning until the subtree is covered, ignore directory links and surface incomplete coverage. For manual discovery, defer opening checkpoints until the developer selects a feature. Automatic launch skips discovery and both pickers using the coordinator’s exact feature path and run ID. Backspace from any feature view returns to the list without creating another pane or resuming a run. Key all responses by selection as well as run ID. This interaction is a requested addition to the three designs.

## What to borrow and what to leave out

The [interface research](ui-ux-inspiration.md) favors a compact always-visible status summary. The [information architecture study](information-architecture.md) makes a strong case for chronology on retries. Keep the phase order stable and number repeated waves in recorded order within each phase. If Verify 3 finds a defect and Implement 4 follows, both wave numbers stay visible. Use a short reference only for recorded dependencies. Defer a second timeline view until readers find that sequence hard to reconstruct.

- Start with two header lines for feature, run, mode, current phase and attention. Reserve one footer line for available commands. Let an identity line wrap when essential. Never shorten two IDs into an indistinguishable choice.
- Keep the cursor, execution state and expansion controls visually separate. Use a blue selection bar. Use green `+` for a successful result, cyan `*` for running, red `x` for failed, amber `!` for an issue, `#` for blocked or denied and `|` for paused. Use neutral `·` planned, `~` queued, `-` skipped and `?` unknown. Pair each with a word. Preserve contrast when selected, offer ASCII equivalents and avoid animation.
- On a successful start or explicit resume, expand the active phase and follow it. Manual launches begin in browse mode. Movement, folding or searching suspends follow while updates continue. A refresh never takes keyboard focus.
- Preserve the difference between “this check finished” and “the result was good.” A completed verification with a defect still deserves a red label. After a correction, keep the earlier failure under its wave. Do not claim resolution without evidence.

## Implementation direction, pending review

The [library comparison](tui-libraries.md) favors Textual for its existing tree, input and headless interaction support. Its Python environment should be optional and separate so opening the runner never installs a UI dependency. Choose Bubble Tea with Bubbles v2 instead if distributing prebuilt executables becomes decisive.

The [execution study](execution-model.md) explains why a summary alone loses historical outcomes. Use an allowlisted view of one authoritative checkpoint at a time. Reuse the store’s file guards and terminal decision logic. Separate current queue facts, prior events and the expected route. No new workflow state, migration or telemetry is needed for the supported facts. Consider a small shared read-only projection function because the existing public status omits full wave history. Keep that API decision separate from changes to what the runner records.

Start with a one-second background refresh while watching a run, one outstanding read at a time. Render only changes, reject late responses after switching runs and preserve UI state by identity. Show the last successful observation time as a viewer observation, never a worker heartbeat. Slow down on unchanged terminal history. Keep a manual refresh available. Timings are suggestions pending measurement.

The [Rex integration study](rex-integration.md) documents the agreed automatic placement. Match Rexidian’s ⌥⌘M action with a 50/50 right split and keyboard focus. Reuse and focus a viewer showing the exact execution in the same window. Preserve unrelated panes. Closing the viewer does not affect the run, and later phase changes do not reopen it. Keep the viewer available after the run ends. If launch fails, report the problem and continue execution.

For manual launches, retain the proposed narrower right split without taking keyboard focus. Opening a Markdown leaf uses a separate focused Rexidian split below the original work pane. A new reader per explicit open has a known interface. Reusing a reader would reduce clutter but lacks a confirmed targeting mechanism. Never assume that a live-reloading file is the immutable output of an earlier run.

## Decisions for the developer

1. Choose the tree, timeline or stepper. The tree best serves ongoing work and report browsing. The timeline wins if root-cause reconstruction dominates.
2. Confirm that an isolated Python UI dependency is acceptable. A single executable would change the toolkit recommendation.
3. Review the manual viewer size and placement of new Markdown readers. Automatic placement and keyboard focus are settled.

Remaining uncertainties include actual font widths, focus shortcuts intercepted by Rex, refresh cost on large histories and the compatibility of older checkpoints. The next review should focus on these differences, not a generic vote on appearance.

# A roadmap that can change during a run

**Research question.** How can a narrow Rex pane show what comes next, what happened before a retry and which work can proceed in parallel, without promising a fixed sequence?

**Recommendation.** Use a phase tree with a persistent summary of current activity. Show each assignment once, group repeated attempts underneath the phase, and describe known dependencies by reference. Keep the same navigation for planned, active and historical views. Treat this as a proposal for review.

## What the reference interfaces reveal

- [GitHub Actions’ visualization graph](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-the-visualization-graph) puts status beside job names, draws dependencies between jobs and lets readers open a job’s log. A job’s location tells only part of the story. At 40 columns, a short line like `waits for A, B` preserves a known relationship without routing lines across labels.
- [Airflow’s interface](https://airflow.apache.org/docs/apache-airflow/stable/ui.html) gives the graph, run history, task grid and events different views. Its grid uses columns for runs and rows for tasks. For one feature in a side pane, a run picker followed by one run’s outline makes better use of width. Comparison across runs can wait.
- [Stately’s XState inspector](https://stately.ai/docs/xstate/v5/inspection) distinguishes events, snapshots and individual transitions. An observer of snapshots alone can miss intermediate states. Read the BDD checkpoint for the current state and use recorded history for prior steps. Neither a refresh interval nor a list of files proves that every transition has been observed.
- [GitHub’s run log guidance](https://docs.github.com/en/actions/how-tos/monitor-workflows/use-workflow-run-logs) illustrates a partial retry where the new archive covers only jobs that ran again. Keep earlier reports attached to their recorded attempts so that a retry of one assignment cannot erase a sibling’s evidence.

## Four ways to arrange the information

| Layout | Best question | Cost in a 40-column pane |
| --- | --- | --- |
| Phase tree with a current activity summary | What is open here, and where is its report? | Returning to an earlier phase breaks strict time order. Label attempts clearly. |
| Chronological timeline | What changed after the failure? | Busy parallel work pushes planned steps and older context out of sight. |
| Vertical stepper with a detail area for one phase | Where are we in a simple run? | Corrections can look like backward progress. Comparing two phases takes extra navigation. |
| Dependency graph | Why is this waiting on several tasks? | Crossings and long labels consume the room needed for status. Unknown edges invite guesses. |

The tree is the strongest default for browsing and a quick glance. Within each phase, preserve recorded order and give retries their own entries. A separate timeline would become worthwhile if developers frequently need to reconstruct the exact order across phases and the runner records that order.

## How the outline should behave

1. **Scope the view.** Show the feature and selected run ID throughout. With no run, show an explicitly labeled expected route and feature documents. For manual entry without a run ID, offer an explicit choice when multiple runs exist. Automatic entry uses the coordinator’s exact feature and run with no picker. Never merge attempts or open a different run because its files changed more recently.
2. **Separate expectations from records.** A future phase is planned until scheduled. Queued means a concrete assignment exists. Show conditional work only when known or clearly marked as conditional. A skipped step needs affirmative evidence. Leave missing history unknown. Keep any definition documents created before the checkpoint distinct from executed tasks.
3. **Group work by phase, then occurrence, assignment and artifact.** Suppress the extra occurrence row for a single pass. Keep parallel siblings in stable order. Show known prerequisites in the dependent row’s details. A queued sibling alone cannot establish a dependency or a capacity limit.
4. **Summarize independent facts.** A folded branch can report both `2 running` and `1 issue`. Count distinct assignments and open issues separately. Do not sum nested totals or include previous failures in the current issue count by default. Where resolution is unknown, label the finding as recorded and leave the open count unspecified. Progress counts describe known work in that group only.
5. **Make provenance visible.** Place a Markdown report under the assignment that recorded it. Put the specification, design notes and research with feature documents when no run association is established. Distinguish a missing or changed report from a failed task. Never equate an available file with a successful outcome.
6. **Keep browsing stable.** Anchor a selection to the run and recorded item identity, including its occurrence where necessary. Preserve its screen position when rows appear above it. If an item disappears, move to the nearest surviving ancestor and explain the change. An incomplete refresh leaves the last reliable view visibly stale until a complete snapshot arrives.

## Worked example

A verification pass has two assignments. A reports a defect while B is still running. The folded phase shows activity and the finding together. A correction begins, then the runner repeats only A. Keep the first A report under the first pass, the B result beside it and the new A under the next pass. If the runner does not say whether B still applies to the corrected build, leave that applicability unknown. A positive result for the second A alone cannot establish readiness for delivery.

## Unresolved questions

Which older checkpoints identify repeated assignments and their reports unambiguously? Can a finding be linked to its resolution or a task to its prerequisite? Where that evidence is absent, retain the recorded ordering and show only supported relationships. A richer dependency view would need additional runner evidence. The next design decision is whether the phase grouping makes correction history easy enough to discover without a second view.

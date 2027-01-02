# Follow a BDD run in a Rex side pane

**Draft for design review.** As a developer working in Rex, I want to open a feature beside my work, see what is planned, running or in trouble, and read the exact report behind a result without controlling execution.

**Requested behavior.** A read-only, live, keyboard-driven viewer for one planned, active or historical feature execution at a time. Discover features recursively from the launch directory, enter by slug or path, and return to that list to switch features. The roadmap and expandable steps must stay legible in a compact pane. Markdown leaves open in Rexidian. Automatic launch, placement and focus are settled below. The layout inside the viewer remains open for design review.

**Release standard.** Verification must be proportionate to the feature’s goals, implementation and risks. Exhaustive proof is never a release requirement.

## Design to review

[Research index](research/README.md) · [Recommendation and tradeoffs](research/recommendations.md) · [Color comparison](mockups/comparison.svg)

![The same report selected in a phase tree, timeline and stepper](mockups/comparison.svg)

The proposed default is [A · Phase tree](mockups/design-a.md). It lets the developer open a past review while monitoring two verification tasks. [B · Wave timeline](mockups/design-b.md) is easier to read after an interruption. [C · Vertical stepper](mockups/design-c.md) keeps the route in view at the cost of showing one detail group at a time. Each proposal includes active, expanded and failure examples at 40 and 60 columns.

## Proposed first release

### Find and switch features

Capture the launch working directory **before** opening a Rex split or changing directories. Keep the search root distinct from the app root that owns each selected feature. [Picker mockups](mockups/feature-picker.md) show both widths and the return path.

| Invocation | Expected result |
| --- | --- |
| `bdd-view` | Open the full feature list under the launch directory, even with just one match. |
| `bdd-view setup` | Find the exact slug anywhere below that root. Open one unique match. For duplicates, show all matching locations for explicit choice. |
| `bdd-view ../plugins` or `bdd-view ./workflow` | Scope the list to that directory's entire subtree. Resolve relative arguments against the original working directory. Absolute paths are also accepted. |
| `bdd-view workflow/bdd/features/setup` | Open that specific feature. Also accept its exact `spec.md`. Never substitute a same-named neighbor. |
| `bdd-view setup --run amber` | Resolve the feature first, then select amber only within that feature. A run ID cannot disambiguate features. |

- Include every accessible `bdd/features/<slug>` directory rooted in the selected subtree, at any nesting depth, including features with no runs. Starting at a `bdd/` or `bdd/features/` directory still includes its features. Do not stop at a repository boundary, the first plugin, or the first match. Do not scan parent or sibling trees outside the root. No global catalog or Git requirement.
- Identify features by full location. Show the slug and distinguishing owner path relative to the root, ordered by location. Offer keyboard movement, search across paths and slugs, and Enter to choose. Inspect runs only for the selected feature. Mark missing agreements unavailable rather than inventing a plan.
- Do not follow directory links or enter denied trees. Show a partial-list notice for inaccessible branches and stop affected reads. During an incomplete scan do not assume a slug is unique. Show empty results, unknown slugs and invalid paths explicitly. Never expand the boundary to find a result.
- **Backspace** from a feature, live run, historical run or run chooser returns to the full list in the same pane, highlights the previous feature if present and keeps the search root. It edits text during search. Detach the old observation, discard late replies and clear run-specific selection before opening another feature. Recompute the owning app root and report paths. Never stop either run.
- Proposed handling of ambiguity. A bare name with a slug match selects by slug. Otherwise an existing directory with that name scopes the list. Use `./name` to force a directory. A direct feature path inside the launch tree returns to the launch tree. Outside it, use that feature's owning app as the return scope. Only an explicit directory argument can otherwise change the root.

### Automatic launch from `$bdd:run`

**Agreed behavior.** On a successful new run or successful explicit resume, the coordinator opens the viewer in Rex and gives it keyboard focus. Match the Rexidian **⌥⌘M** shortcut by splitting the invoking work pane into equal left and right halves, with the viewer on the right. Apply this once at startup or resume. Subsequent refreshes never reclaim keyboard focus.

1. Capture the invoking pane, session, window and original working directory before changing directories. After [the coordinator](../../../skills/run/coordination.md) successfully creates or resumes the checkpoint, pass the exact canonical feature location and returned run ID to the viewer. For a brief, wait for the saved agreement and successful start. A conflict, rejected start, unsuccessful resume or report of another active coordinator opens nothing.
2. Bypass the feature and run pickers, even if another project shares the slug or earlier runs exist. Expand the current phase, enable follow mode and show the selected feature and run. For parallel tasks follow their common branch. If the phase is waiting, show that state without implying a worker is running.
3. If a viewer in this Rex window already displays this exact feature and run, focus it and restore the active phase and follow mode without splitting again. Keep viewers of other features or runs intact. A viewer that has switched away no longer matches.
4. **Backspace** returns to the complete feature list rooted at the original launch directory. Switching features detaches the observer. Closing the viewer leaves execution alone. No phase change, correction, poll or ordinary continuation reopens it. A later successful explicit resume opens it again if needed. Leave an open viewer available after completion, failure or interruption.
5. A missing viewer, unavailable Rex, ambiguous or vanished anchor, or failed launch must not delay or change the run. Report the limitation once without exposing private data. Never guess a pane or start a second execution. The viewer remains read-only.

### Manual pane and run selection

Proposed command shape, shown for review only:

```text
bdd-view bdd/features/seat-preview
bdd-view bdd/features/seat-preview --run amber
bdd-view bdd/features/seat-preview --session SESSION --block WORK
```

Combine the optional run and targeting arguments as needed. Preserve the discovery scope through the split. Resolve the owning app root for each selected feature. Use the [Rex targeting proposal](research/rex-integration.md) to split to the right of the intended work pane, initially about 30% wide, leaving focus on work. Require explicit session and block when the caller is ambiguous. Explain a missing tool, invalid feature or lost target without splitting somewhere else. These manual defaults apply only to a standalone `bdd-view` invocation.

- With a spec and no execution, show the expected roadmap and available feature documents. If the first checkpoint appears, offer to follow it. Do not create one.
- With one run and no ID, select it. With several, offer a chooser. An explicit ID selects only that run. A failed lookup never falls back to another run. Keep feature and run identity visible and allow a deliberate switch through the chooser.
- A broken checkpoint is unavailable, not an empty plan. A historical result describes its recorded candidate. Never imply it certifies today's checkout. Preserve the [one unfinished run rule](../../../skills/run/protocol.md#feature-conflicts) without performing admission, recovery or resume.

### What the developer sees

Read one coherent revision from the selected run’s authoritative `state.json` using the [checkpoint protocol](../../../skills/run/protocol.md) and [file safeguards](../../../skills/run/files.md). The [execution study](research/execution-model.md) identifies where a filtered snapshot can supply more than status. Never join a queue and an event stream from different commits.

| Recorded or expected fact | Visible result |
| --- | --- |
| No scheduled work yet | Label Review → Implement → Verify → Deliver as expected. Show available definition documents separately. |
| Scheduled phase, wave and queue | Phase → occurrence → assignment → report. Fold redundant single levels. Keep parallel siblings distinct and show known dependencies by reference. |
| Queued or claimed assignment | `~ queued` or cyan `* running`. A claim shows recorded activity. No heartbeat, elapsed estimate or implied percent complete. |
| Done with clear, built, pass, applied or ready | Green `+ done` with the actual result. A task result alone cannot establish a whole-run outcome. |
| Done with defect or gap | Red `x defect` or amber `! evidence gap`. Keep the issue visible on a folded parent alongside any active count. |
| Blocked, denied, paused, unknown or interrupted | Distinct text and symbols. Show an interruption only when recorded. Preserve independent activity and unresolved restrictions. |
| Corrective wave, replacement or retry | Retain earlier attempts and their reports in recorded order. Distinguish superseded results from current evidence. Do not count an old defect as a new one. |
| Conditional work | Include recorded early attempts, maintenance and optional publication steps where supported. Mark a skip only with positive evidence. Missing details remain unknown. |
| Terminal decision | Require the runner’s positive completion evidence. Distinguish “Locally ready” from “Delivered”. Never trust a pause label or a ready flag alone. |

Use the [progress disclosure rules](../../../skills/run/protocol.md#display-coordinator-output). Display safe identifiers, short state labels and report references. Omit owner and takeover handles, raw checkpoints, command payloads, transcripts and private data, including in errors. Render labels literally. Keep unassigned Markdown in a separate feature documents branch. Never infer provenance from a filename.

### Reading and navigating

Use the [interface findings](research/ui-ux-inspiration.md) and [information architecture](research/information-architecture.md). Keep identity, current work, attention and mode visible as the outline scrolls. Preserve status words and a distinct cursor without color. At 40 columns shorten labels before states, and reveal the selected name on demand. At 60 use extra space for context. Preserve identity across resize.

| Proposed keys | Behavior |
| --- | --- |
| `j/k`, arrows, `gg/G` | Move among visible rows or to the first or last row |
| `h/l`, left/right | Close or move to parent, open or enter first child |
| `za`, `zM`, `zR` | Toggle one branch, fold all or expand all |
| `Enter` | Toggle a branch or open a Markdown leaf. No action on a plain status row. |
| `/`, `n/N`, `Esc` | Find a label across folds, move between matches, return to the prior view. Accept letters as text during entry. |
| `f` | Toggle follow. For parallel activity follow the common active branch. Manual movement, folding or search resumes browsing. |
| `Backspace` | Return to the full feature list from any run or its chooser |
| `r`, `?`, `q` | Choose a run, show help, quit the viewer from the outline |

Manual launches start in browse mode at current work. Coordinator launches start in follow mode. Refresh automatically even when follow is off. Keep selection, folds and scroll anchored to item identity. If an item disappears, move to a surviving ancestor with an explanation. Never open a replacement row by accident. Ignore late responses for another selection. For a transient incomplete snapshot, mark the last good view stale, disable uncertain opens and recover on the next valid update. Stop affected reads on denial. Never substitute a projection or a different run.

On explicit open, check the exact feature Markdown path and current identity. Distinguish matching, changed and unverified contents before opening. For changed or unverified recorded reports require a deliberate choice to view the current file. Open a new focused Rexidian reader below the work pane. Rexidian may reload later edits. Keep the viewer intact if the file is missing, restricted or unsafe, or the reader unavailable. Never substitute another file.

**Read-only boundary.** Opening, refreshing, navigating and closing must never issue a runner action, claim ownership, write feature files, alter permissions or delay the coordinator by holding its lock. Only the coordinator’s automatic viewer launch, a manual viewer launch or an explicit reader open may create a pane. Quitting the viewer leaves the work pane, readers and execution alone.

## Acceptance examples

The following synthetic examples are proposed manual scenarios. They describe the recommended interaction pending review.

```gherkin
Feature: Observe one feature without controlling its workflow

  Scenario: Start beside the invoking pane
    Given I invoke $bdd:run from a known work pane in Rex
    When the coordinator successfully creates the first checkpoint
    Then the viewer opens on the right in a 50/50 split of that pane
    And the viewer receives keyboard focus with the current phase expanded and follow on

  Scenario: Attach directly despite duplicate slugs and history
    Given learning/setup has a run named amber
    And workflow/setup has a previous run named blue
    When the coordinator starts amber for workflow/setup
    Then the viewer shows workflow/setup and amber without either picker
    And it shows no assignment or report from learning/setup or blue

  Scenario: Resume an execution with a matching viewer
    Given a viewer in this window shows the paused execution and another shows a different run
    When I successfully resume the paused execution explicitly
    Then the same matching pane receives focus and follows the current phase
    And the other viewer is unchanged and no new pane appears

  Scenario: Close the viewer and resume later
    Given I close the automatic viewer while the run continues
    When the run advances through verification and a correction
    Then no viewer reopens and execution continues
    When I later explicitly resume that run successfully after a pause
    Then exactly one focused viewer opens for the resumed execution

  Scenario: Do not open a viewer when the coordinator cannot start or resume
    Given another coordinator is active for this feature
    When a new start is rejected or an explicit resume only reports the active coordinator
    Then no viewer opens or takes focus and no existing viewer changes

  Scenario: Continue without an automatic viewer
    Given the run started successfully but Rex cannot identify the invoking pane
    When the coordinator would normally open the viewer
    Then it reports the limitation once and proceeds with the same run
    And no unrelated pane receives focus or a split

  Scenario: Keep the last recorded state available
    Given I have left the automatic viewer open
    When the run completes, fails or records an interruption
    Then the viewer remains open on that execution with its recorded outcome
    And I can inspect earlier attempts without resuming the run

  Scenario: Return to the original discovery scope
    Given I launched $bdd:run in plugins for workflow/setup
    And the automatic viewer is following that execution
    When I press Backspace and select learning/setup
    Then I see the full plugins list before the switch and stay in the same pane
    And later changes to workflow/setup do not switch the viewer back

  Scenario: Find every plugin below the launch directory
    Given plugins contains bdd, learning, diagrams, plan-and-handoff and workflow
    And each contains a bdd/features directory with at least one feature
    When I launch bdd-view without arguments in plugins
    Then a single list includes every feature from all five plugins, including unstarted work
    And I can find and select a feature by its relative location

  Scenario: Limit discovery to a nested launch
    Given those five plugins and only setup and verify under workflow
    When I launch without arguments inside workflow
    Then I see only setup and verify
    And launching from plugins with ./workflow gives the same choices

  Scenario: Direct entry and duplicate slugs
    Given setup exists under learning and workflow and only bdd has run-viewer
    When I request setup from plugins
    Then I must choose between learning and workflow before a run can open
    And the path workflow/bdd/features/setup opens only the workflow feature
    And the slug run-viewer opens the unique bdd feature directly

  Scenario: Switch from a live or historical run
    Given I am viewing workflow/setup from the plugins list
    When I return to features and choose learning/setup
    Then the full list first opens with workflow/setup highlighted
    And I can inspect learning/setup without a new viewer pane
    And no late result or document from workflow/setup appears in learning/setup
    And neither execution is affected

  Scenario: Distinguish incomplete discovery from no matches
    Given one readable plugin and one inaccessible subtree
    When discovery finishes for the accessible locations
    Then the readable features remain selectable with a partial-list warning
    And the viewer never probes the denied subtree again or infers a unique match
    And a separate empty directory shows an empty list without searching its parent

  Scenario: Preview a feature before execution
    Given seat-preview has a spec and research but no checkpoint
    When I open its viewer beside my work
    Then I see the expected route and both kinds of documents
    And there are no queued tasks, fabricated results or new run files

  Scenario: Pick history while a different run is active
    Given amber is locally ready and blue is verifying the same feature
    When I open the feature without an ID and choose amber
    Then I see amber and its recorded outcome
    And a change in blue cannot move the view or alter amber's result

  Scenario: Reject an absent run
    Given only amber exists
    When I explicitly request blue
    Then the viewer reports blue unavailable without displaying amber as blue

  Scenario: Keep activity and a defect visible together
    Given two verification assignments are running in wave 3
    When 3.1 completes with a defect while 3.2 continues
    Then folded Verify shows one running assignment and one issue
    And expanding Verify reveals the failed result and its own report once

  Scenario: Retain failures after a correction
    Given Verify 3 recorded a defect before Implement 4 and Verify 5
    When Verify 5 passes for the corrected candidate
    Then the earlier failure and report remain under wave 3
    And the wave 5 pass is distinct and does not imply delivery

  Scenario: Inspect a restriction and an interruption
    Given a blocked assignment and an independent running sibling
    When the sibling is subsequently recorded interrupted with unknown outcome
    Then the restriction remains visible and the sibling becomes uncertain
    And a later recorded requeue keeps the interrupted attempt in history

  Scenario: Reject a misleading terminal label
    Given a review was paused with the reason locally-ready
    When I inspect that run beside a completed local delivery and a confirmed PR run in the chooser
    Then only the completed local delivery shows Locally ready
    And only the confirmed PR run shows Delivered

  Scenario: Browse without losing a report
    Given I have expanded Review and selected its report while Verify runs
    When another branch updates and I resize from 60 columns to 40
    Then my selection, open branches and reading position survive
    And the current phase and issue count remain legible without color

  Scenario: Follow and return to keyboard exploration
    Given I follow two active verification siblings
    When I search for an earlier report inside a folded branch
    Then follow pauses and the match is revealed while updates continue
    And Escape restores the prior outline and f can follow current work again

  Scenario: Open the intended Markdown leaf
    Given two waves link different valid reports with similar names
    When I press Enter on the first report
    Then a Rexidian pane displays the first report in the intended session
    And closing the reader leaves the same report selected in the viewer

  Scenario: Protect the distinction between history and today's file
    Given a recorded report now has different contents
    When I select its leaf
    Then I see that the file changed before choosing to read the current file
    And a missing or unsafe target opens no reader or substitute

  Scenario: Handle an incomplete refresh
    Given a valid snapshot and disposable projections showing later work
    When the next authoritative snapshot is incomplete
    Then the old view is visibly stale and shows no projected success
    And a complete subsequent snapshot of that run restores normal display

  Scenario: Respect pane identity and the workflow
    Given two possible work panes and no reliable caller identity
    When I launch bdd-view manually and then explicitly select a session and work pane
    Then no split occurs before selection and the viewer opens beside that pane
    And browsing, refreshing and quitting never attempt a workflow change
    And the existing coordinator can continue independently
```

## Evidence plan

Verification must be proportionate to the feature’s goals, implementation and risks. Exhaustive proof is never a release requirement.

A misleading success could lead a developer to act on the wrong build. A moving cursor could open an unrelated report. A viewer that writes or competes for ownership could disrupt active work for the entire team. Reuse [RunTests](../../../tests/test_run.py) and [StoreTests](../../../tests/test_store.py) for runner semantics. They do not exercise a terminal or the reader. Preserve mandatory project checks. The checks below are proposed, unrun and not bound to a viewer.

| Journey and distinguishing data | Independent observation | False pass and focused retest |
| --- | --- | --- |
| Automatic launch and identity | Compare the invoking pane’s window, split geometry and focused block before and after startup. Inspect the first visible feature, run, expanded phase and follow indicator. | A right split alone can hide a wrong target. Use duplicate slugs and run IDs across projects, prior history and another focused pane. Confirm no picker appears. |
| Resume, reuse and failure | Observe launch and focus requests and resulting pane IDs through a successful explicit resume, a rejected start and an unsuccessful resume. Compare with a second viewer showing another run. | An unchanged final count can conceal a replacement. Repeat with an existing match, a closed viewer and a viewer switched to another feature. Check original pane identities. |
| Runner independence | Compare coordinator progress and run identity after closing the viewer, during a correction and with Rex missing, an ambiguous anchor or a failed launch. Inspect the one-time notice on failure. | A valid checkpoint alone cannot show that work continued. Observe the next eligible task and verify no repeat launch or unexpected focus change. |
| Terminal state and return scope | Check that a completed, failed or interrupted run remains inspectable. Press Backspace from automatic follow, switch features and observe a late update. | A list scoped to the child process can omit siblings. Start above two plugins and change the child working directory. |
| Discovery and scope | Compare all relative locations against the six-feature [picker fixture](mockups/feature-picker.md) from plugins, workflow and an explicit path. Include a nested plugin, a partial scan and an empty root separately. | A shallow scan or global index can match one happy path. Change the split’s working directory and confirm the launch scope still wins. |
| Direct entry and switching | Open a unique slug, both setup locations, an exact path and an absent target. Return from both active and historical runs. Inspect displayed paths, pane identity and reader targets. | Equal slugs or run IDs can hide cross-feature leakage. Delay the previous response and select a different report with the same filename in the other plugin. |
| Plan, chooser and absent ID | Use a spec-only fixture, then amber and blue with distinct results. Inspect the rendered IDs and reports. | A newest-run shortcut seems fine with one run. Reverse modification order and request a missing ID. |
| Parallel defect, correction and interruption | Compare visible folded counts and expanded rows with a hand-authored sequence spanning waves 3–5. | A final green label hides lost history. Inspect before the sibling finishes and again after replacement with an unknown outcome. |
| Pause versus local and published completion | Reuse `test_misleading_pause` and the runner’s publication fixtures. Inspect all three chooser labels. | Ready alone can appear convincing. Withhold the PR receipt and retain the ready flag. |
| Focus, folds, search and resizing | At 60×16 and 40×16 drive the keys with a report selected. Capture the visible identity, row, mode and state words before and after updates. | A stable row number can conceal a different file. Insert a sibling above it, disable color, search, escape and follow again. |
| Pane and document identity | Observe the target window, reader arguments and visible distinct report marker. Include a research leaf. | An open pane could show the wrong file. Repeat with a changed digest, missing file, unsafe link, unavailable reader and ambiguous anchor. Check that no unintended launch was attempted. |
| Refresh and privacy | Use `test_interrupted_replace` as precedent. Present conflicting projections, a broken read, then a valid revision and a late reply for another run. Inspect the screen and errors for synthetic private markers. | A plausible cached result can look live. Change the recovered result, then separately simulate access denial and confirm affected reads stop. |
| Read-only throughout | Extend `test_recorded_status` with a controlled observer of viewer-originated file opens, write attempts, locks and runner calls from launch through quit. Confirm the independent runner can advance. | Equal final bytes miss reversed writes. Check observer coverage with a known synthetic attempt outside the viewer and repeat on a read-only feature. |

## Limits and decisions before implementation

- The recommended [optional Textual viewer](research/tui-libraries.md), command name, manual split size, reader placement and key bindings are proposals. Automatic launch uses the agreed equal split, keyboard focus and follow mode. The developer chooses the layout and distribution approach after review. Bubble Tea is the alternative if a prebuilt executable is essential.
- The picker is shared by all three layouts. The Backspace binding, bare-name precedence and outside-tree return scope are proposed defaults. Scanning very large trees may require incremental listing. Do not persist an index in the project.
- A shared, filtered read-only snapshot reader is proposed because ordinary status lacks complete wave history. Older checkpoints may yield partial views. Do not migrate them. Expose missing facts as unknown.
- Start with an automatic one-second refresh target for active work. Actual refresh cost, rendering under Rex themes and reader focus require observation. A reader opening a path cannot guarantee an immutable historical copy.
- Defer cross-run comparisons, replay controls, a general dependency graph, reader reuse and new telemetry. The viewer cannot edit files, control the workflow or publish results.

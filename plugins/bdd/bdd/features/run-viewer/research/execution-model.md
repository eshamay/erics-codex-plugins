# What can the viewer know about a run?

A phase is a recurring kind of work. A wave is one scheduled occurrence of that phase. Show both. A single checkmark beside Verify would hide a defect, its correction and the later retest.

## Which record is authoritative?

The [checkpoint store](../../../../skills/run/scripts/store.py) writes `queue.json`, then `events.jsonl`, then atomically replaces `state.json`. Only that last rename commits the update. An interruption can leave both projections ahead. [StoreTests.test_interrupted_replace](../../../../tests/test_store.py) illustrates this distinction.

The [coordinator protocol](../../../../skills/run/protocol.md) supports exact-run `status`. In this [source version](../../../../plugin.json), [recorded_status](../../../../skills/run/scripts/run.py) exposes phase, queue, active ownership as a boolean, holds, guards, readiness, receipts, selections, candidate comparison and report references in completion order. It omits the complete event sequence and strips outcomes from historical report records. Status uses a feature lock. Calling it on every repaint could contend with the coordinator.

**Recommendation** — Prefer a narrow read-only function beside the store that reads one validated snapshot of the requested run without taking the writer lock. Reuse guarded file access and the runner’s completion rules. Return only displayable facts. A replacement racing a read can yield the old revision or require a fresh observation. Never splice two revisions. Respect a denial immediately.

## What belongs in the tree?

These observations follow [start, schedule, split, claim, record, advance, resume and finished](../../../../skills/run/scripts/run.py).

| Observation | Faithful presentation | Tempting mistake |
| --- | --- | --- |
| Spec exists, no run | Expected Review → Implement → Verify → Deliver. Show the spec as available. | Manufacturing queued tasks |
| Early selections for investigation, definition or challenge | Show recorded attempts separately when present | Treating selection as completion |
| Scheduled wave and partitioned task IDs | One occurrence per wave, siblings for parallel parts | Counting the unsplit placeholder as another worker |
| Current queue | Render queued, running, done, blocked, denied and unknown separately. A claim records assignment. | Inferring a crash from silence |
| Completion followed by another schedule | Retain the prior task and report under their wave. Merge a current completion with its event once. | Losing history at queue replacement |
| Done with defect or gap | Show a completed check with a failed result or missing evidence. A defect can lead to implementation again, a gap to another verification. | Equating done with passed or predicting a retry |
| Interruption, resolution, supersession | Keep interrupted attempts and replacement tasks separate | Carrying a prior build’s pass into the current result |
| Guard, dispatch hold or pause with independent activity | Show restrictions alongside remaining activity | Treating the whole run as idle |
| Positive terminal evidence | Distinguish local readiness from an opened PR using the runner’s completion checks | Trusting a pause string or ready flag alone |
| Maintenance or publication | Show recorded maintenance and return to review. Show commit, audit, push and PR when applicable. | Implying that a publication target authorizes writes |

**Worked example.** During wave 3, task 3.1 finishes with a defect while 3.2 still runs. Show “1 running · 1 issue” until the remaining work ends. Only a new schedule establishes wave 4. The correction budget is charged at first claim, once per correction wave. If wave 5 passes, retain the failed wave 3 evidence without counting it as a new failure in wave 5.

## How should history and documents work?

- Resolve the feature and run exactly. With multiple runs require a choice. The [one unfinished run agreement](../../../../skills/run/protocol.md#feature-conflicts) concerns admission. It gives no reason to switch away from a past run.
- Group scheduled events by recorded wave order. Associate claims, completions and resolutions with the task in that occurrence. Keep attempt order even if an ID recurs. Treat IDs as opaque. Leave uncertain relationships unassigned.
- Use completion report paths and digests for run evidence. Present unassociated feature Markdown, such as research, separately. A filename or modification time cannot establish which run produced it. Never probe held inputs.
- Apply the [progress disclosure rules](../../../../skills/run/protocol.md#display-coordinator-output). Omit raw checkpoints, commands, owner and takeover values, private URLs and arbitrary reason text. Allowlist display labels and render paths as inert text.

## Alternatives, compatibility and limits

**Status alone** gives a useful summary but loses intermediate outcomes. **Projection files** can disagree. **One filtered snapshot** supports both a summary and recorded history at the cost of a maintained reader. Prefer that reader. No new persistent data is needed for this scope.

The installed 0.4.0 helper and the 0.6.1 checkout both schedule waves and replace the queue. Their status surfaces differ. Older records can lack guard, selection or report-summary fields. Read common facts where safe and mark unsupported details unavailable. Never migrate a run. Readiness is historical unless a candidate comparison was independently supplied.

There is no guaranteed task dependency graph, complete future queue, heartbeat, elapsed time, percent complete or universal skipped state. Do not infer these from paths or silence. Consider explicit dependency IDs, readable task labels or structured issue summaries only if later usage requires them. Link a report when the finding exists only in prose.

**Unresolved** — Determine the smallest shared reader interface across supported versions and measure refresh cost on large histories. Existing [RunTests](../../../../tests/test_run.py) cases `test_recorded_status`, `test_misleading_pause` and `test_resume_interrupted_split_discards_prior_build_pass` provide useful source examples. They do not demonstrate a working viewer.

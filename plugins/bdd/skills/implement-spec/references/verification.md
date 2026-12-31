# Verification guide

## Track each promise

For each agreed outcome, use the project's format or adapt this table. Reuse scenario names where available. A `.feature` file provides manual cases until a runner binds and executes the steps.

| Scenario and Then | Trigger and fixture | Independent observer | Baseline | Change and retest | Status and limits |
| --- | --- | --- | --- | --- | --- |
| Selected branch shows only P7 | Find Tide at Pine with two branches seeded | Capture the reader's entire terminal output | O2 | Pass the branch to lookup, observe P7 | Passing for CLI, kiosk untested |

Record exact commands, executed cases, results, remaining risks and cleanup. Distinguish passing, failing, blocked and untested. Label simulated, integration, directly observed and user-confirmed evidence separately. State which layers each shortcut bypassed.

## Worked example with a wrong branch

These illustrative commands assume a disposable Python 3 catalog project. Run from its root in a fresh local terminal. Its bundled read-only catalog has one copy of *Tide* at default Oak (O2) and one at Pine (P7). The reader expects one shelf code followed by a newline. Only an explicit branch should override Oak.

1. Reproduce with `python3 catalog.py find Tide --branch Pine`. The process exits successfully but prints `O2`. Check `python3 catalog.py find Tide` still prints `O2`.
2. In the existing unittest suite add `test_pine`. Launch the public command in a fresh process with a five-second timeout. Assert successful exit and exact stdout `"P7\n"`. Run `python3 -m unittest -v test_catalog.Lookup.test_pine`. Red means the named test ran and got `"O2\n"` instead of `"P7\n"`. The lookup helper already returns P7 when given Pine. Inspect how the command passes the selected branch.
3. Forward the parsed branch to lookup, retaining the default when omitted. Repeat `python3 -m unittest -v test_catalog.Lookup.test_pine`. Green means one pass. Run `python3 -m unittest discover -v` and confirm both `test_pine` and existing `test_default` ran and passed. Repeat both original commands in fresh processes and observe P7 then O2.
4. In a separate disposable copy restore the faulty branch selection. Confirm the same test detects O2 while the default still passes. Discard only owned copies after review.

## When evidence disagrees or stops short

- **No meaningful red.** Check test discovery, permissions, imports, selectors and fixture identity. Compare actual executable paths, versions, cached copies and reload points on each machine. Distinguish a missing launcher target from a correct program waiting for its folder. Wait for a specific ready state with a deadline. Report timeouts separately.
- **Already green.** Confirm the intended build and inputs. Try a safe negative control in isolation. If the check misses the planted error, strengthen the observation. Keep passing checks and move outward to the first untested boundary. Report already satisfied, incomplete evidence or symptom unreproduced. Keep useful coverage without forcing a production change.
- **Unexpected regression.** Locate the first divergence before editing code or tests. Take genuine policy conflicts back to the decision owner with the two affected examples. Keep the original results visible.
- **Device unavailable.** Give a minimal retest with exact build, machine, app, local or remote shell, session, starting folder and target IDs. Ask only for the missing observation. A direct command leaves physical input and display behavior pending.

Use fresh, isolated sessions and explicit targets for all live checks. Make changes only within scope. For example, on desk device D2 in Reader build 14, start a fresh local terminal in `~/trial` with synthetic record R5 selected. Wait up to ten seconds for “R5 ready”. Confirm focus before each key. Press physical F6 to see “Start 61”, then Page Down to see “End 83”, then Escape to restore the original prompt and focus. Stop at the first mismatch and record expected and actual state. Check the session after quitting. Even on failure, retain only bounded redacted diagnostics and clean up only resources created for the trial.

## When actions can change state

Keep the coding agent's authority separate from the product's permissions. Trace each proposal from approval or refusal through attempted dispatch, service response, committed effect and user-facing claim. Use isolated targets and synthetic data. Check approval scope, target and freshness before dispatch. Seed protected neighboring records. Independently capture the full relevant before and after state, request history including rejected or undone writes, and receipts. Collect evidence even after an assertion fails. A preview that writes then reverses still attempted a write.

A lost reply may follow a commit. Reconcile by request ID and reliable receipts before repeating a mutation. Leave unresolved outcomes unknown. Bound retries and use them only when both contract and authority permit. Check fakes against the provider contract when feasible.

## When model judgment varies

First feed fixed proposals through deterministic checks for permissions, dispatch, resulting state and truthful claims. Use ordinary assertions for deterministic promises. Only evaluate variable judgment in authorized isolated trials.

Define accepted alternatives, abstentions, hard failures and an evidence-based rubric in advance. Calibrate against independent human decisions. Hold out whole case families. Keep expected answers out of model inputs. Reset state between trials, control versions and budgets, and retain failures. Report counts with denominators, invalid trials and uncertainty. Report every forbidden action separately. One success cannot establish reliability.

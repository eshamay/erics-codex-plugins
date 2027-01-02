# Evidence for one build

## Set expectations before inspecting results

Keep verification proportionate to the feature’s goals, implementation and risks. Exhaustive proof is never a release requirement. Preserve mandatory project checks, essential criteria, safety and authorization. The examples below are choices. Before proposing, adding, running or repeating a discretionary check, review existing coverage and reuse current evidence. Name the unresolved risk, who it affects and how either result would change implementation or release. If neither would, stop.

Use the authoritative examples, including linked executable scenarios. For each essential outcome note the starting state, action, expected observation and how a plausible mistake would differ. Account for applicable Scenario Outline rows and independent assertions. One observation can cover several promises. Record the test path and case name or manual step and observer, scope, relevant configuration and versions. Use synthetic identifiers and omit machine paths, personal data, secrets and raw logs.

Compare that list with actual discovery, execution and results. A green suite may have omitted a row. Unbound Gherkin remains a manual example. Record counts and names of omissions, skips and unexpected executions. Distinguish a missing check from a failed assertion. A separate direct observation can establish a behavior while its automation remains unrun. Keep both facts visible.

| Outcome | Observation on the requested candidate | Result and next action |
| --- | --- | --- |
| Sam sees one seat | Fresh preview displays one seat | Pass for this display |
| Preview sends no reservation request | The service saw reserve and release | Fail even though availability recovered |
| Lee keeps Tuesday | The two-member row was skipped | Unrun, replay with both members |
| Sam sees “full” on the desk display | API returned full, device inaccessible | Blocked, check the actual display |

Keep the first divergence and any contradictory observations. Record the exact command, role, session, actual value and relevant side effects. Prefer relative links to earlier failures. Explain what changed and why the new observation distinguishes it. Mark older evidence stale when applicable inputs change.

## When a false pass matters

Suppose active mode must print the entire workspace report while local mode prints the client copy. To catch a folder mix-up, seed different same-named files and compare each mode’s full output with its intended file. Swap arguments if fixed paths could fool the check. Use varied line endings if normalization could violate the agreement.

If a first-line check could miss truncation, feed the observer a truncated response in isolation. Confirm it rejects the error and accepts the complete output. Withhold credit from an unreliable check. Never plant a defect in the candidate. An unrun control alone does not invalidate other reliable evidence.

An exclusion check for a gallery might see only photo A when filmstrip item D is ineligible. In an authorized, isolated fixture, change only D’s eligibility and observe the same gallery output. Keep D, its filmstrip and the rest of the input fixed. If the upstream selector omits the filmstrip, both runs show only A. The exclusion check cannot establish that the downstream filter handles D.

In a separate matched pair with the filmstrip reachable in both runs, eligible D appears alongside A and ineligible D disappears. Credit the exclusion under those conditions and retain the limitation of the original fixture. Reuse a matching independent observation of both outcomes if it already exists. If D still fails to appear when eligible, record other reliable evidence or an open gap with the smallest authorized check that could resolve it. Preserve the candidate and its checks.

## Stop at the observed boundary

- Compare executable path, version and loaded content with the requested build. Check launchers, imports and cached copies. An absent executable blocks launch. For an unset folder, wait for the specified readiness signal with a deadline. Neither proves a rendering failure.
- Separate direct, simulated, proxy and user-reported observations. A CLI success leaves physical input, rendering and focus unobserved. Test these only when relevant. For example, on the requested desk build, open a fresh local session in the target folder with a two-page synthetic report. Confirm readiness and focus. Press physical F6 for the first marker, Page Down for the final marker, then Escape for restored focus. Stop at the first mismatch. Record the device, build, session, starting state, expected and actual markers. Check cleanup even on failure and remove only trial-owned resources.

## Actions and uncertain replies

Keep authority to run a check separate from the user's permission inside the app. Use isolated synthetic data. Compare approval or refusal, target, revision and freshness with actual dispatches, responses, durable effects and user-facing claims. Include protected neighbors and rejected or undone writes where relevant.

For a dispatch ban, require reliable sender observation throughout the action, including rejected requests. Service logs can miss requests lost in transit. Reuse a current clean trace from a working recorder. An optional second viewer can remain untried. A disconnected sole observer leaves the ban unverified even if the final count is correct. Seek the smallest authorized sender check or flag that gap. If recorder coverage is uncertain, a known rejection can expose a success-only filter.

A committed booking may lose its reply. Reconcile the request ID, target, receipt and resulting state before considering another attempt. Without reliable evidence leave the outcome unknown. Retry only within contract, authority and a fixed limit. A rejection followed by “booked” fails even if no seat changed.

## Match request assertions to the contract

A gallery needs one full-size download each for missing photos A and B, in either order. Compare the counts of outbound attempts by (photo identity, rendition) with the expected counts: one `(A, full)` and one `(B, full)`. B then A passes. A second attempt for A or a thumbnail for A changes the counts and fails. When A is already complete, expect only one `(B, full)` and fail any request for A.

Check required prerequisites separately. If each download needs listing metadata, confirm that the metadata was available before each attempt. Verify the final photos independently, including the existing complete copy when applicable. If the contract requires A before B, compare the ordered sequence too. B then A fails that check.

## Variable model behavior

Fixed proposals can isolate permissions, dispatch, state and claims. A single run supports only that occasion. Use separately authorized model trials only when variability matters to the decision. Agree on accepted alternatives, abstentions, forbidden actions, versions, budget and stopping conditions up front. Keep expected answers out of model inputs and reset state between attempts. For broader claims, choose calibration against independent human judgments or held-out case families as the risks warrant. Report denominators, failures, invalid trials, uncertainty and every forbidden action separately.

## Evaluate the candidate

1. Before inspecting developer results, derive expectations from the agreement. Map each critical assertion, applicable outline row and preserved neighbor to an independent observation, including relevant attempts and final state.
   For each essential journey boundary, identify the observation that crosses it from the agreed starting action. Reuse independent evidence only for the candidate, input, conditions and outcome it actually supports. A fixture supports the behavior downstream of the step it replaces. An offline starting action can be verified offline.
   After setting those expectations independently, assess any surprising passes reported by the implementer. Before sign-off, record a disposition and its basis for each anomaly that could affect an agreed outcome. Reuse an equivalent existing independent control when it resolves the doubt on the matching candidate and conditions. If absence is the only observation for an exclusion, establish that the item can reach the same output when eligible. Withhold credit from an inconclusive check and record other reliable evidence or the open gap. Hold the affected scope if an essential outcome remains unsupported.
2. Identify the loaded artifact and match it to the requested candidate including relevant local edits. Treat mismatches and superseded results as stale. Before proposing, running or repeating any check, review coverage and reuse current independent evidence. For discretionary checks, name the plausible failure, who it affects and how either result changes implementation or release. Skip checks that change neither.
3. For material gaps or requested fresh checks, use the smallest credible observation of the real trigger and surface with distinguishing data in authorized isolation. After changes, focus retests on affected outcomes and credible regressions. Use a disposable control only to resolve a material doubt about the observation. Keep the candidate and its checks untouched.
4. Compare expected and executed cases and skips. Record pass, fail, blocked or unrun per outcome with reasons. Never credit a skipped check or substitute a proxy for a missing direct observation. Report **pass** once current evidence supports the essentials and no material blocker remains. Record optional limits without reopening work. Flag material defects, unsupported essentials and specific safety or authority issues with the affected scope and smallest useful resolution.

Lead the report and reply with one concise outcome per essential boundary and the overall verdict. Retain passing component results and name any extra action the user took to obtain them. An unsupported essential boundary with a useful authorized observation is a **gap**. Use **blocked** when none remains. A directly observed refusal is a failure for that attempt. Report a passing refusal-handling check separately and apply the stop rule on denial. Withhold overall pass while an essential result remains unsupported.

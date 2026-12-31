# Evidence for one build

## Set expectations before inspecting results

Use the authoritative examples, including linked executable scenarios. For each outcome note the starting state, action, expected observation and how a plausible mistake would differ. Expand each Scenario Outline row and each independent assertion. Record the exact test path and case name or the manual step and observer. Include scope, relevant configuration and versions. Record synthetic identifiers instead of machine paths, personal data, secrets or raw logs.

Compare that list with actual discovery, execution and results. A green suite may have omitted a row. Unbound Gherkin remains a manual example. Record counts and names of omissions, skips and unexpected executions. Distinguish a missing check from a failed assertion. A separate direct observation can establish a behavior while its automation remains unrun. Keep both facts visible.

| Outcome | Observation on the requested candidate | Result and next action |
| --- | --- | --- |
| Sam sees one seat | Fresh preview displays one seat | Pass for this display |
| Preview sends no reservation request | The service saw reserve and release | Fail even though availability recovered |
| Lee keeps Tuesday | The two-member row was skipped | Unrun, replay with both members |
| Sam sees “full” on the desk display | API returned full, device inaccessible | Blocked, check the actual display |

Keep the first divergence and any contradictory observations. Record the exact command, role, session, actual value and relevant side effects. Prefer relative links to earlier failures. Explain what changed and why the new observation distinguishes it. Mark older evidence stale when applicable inputs change.

## Try to fool the observer

Suppose active mode must print the entire workspace report while local mode prints the client copy. Seed different same-named files with fresh multiline text, a blank line, Unicode and opposite final newline conventions. From a fresh process run both public commands and swap the two folder arguments. Compare every output byte with the selected input captured beforehand. Check both files and the surrounding tree after each run, including failures.

In isolation feed the observer a truncated response or run against a disposable known-wrong build. A first-line check could accept both. Confirm the observer rejects the wrong result and accepts the complete control while the neighbor still passes. If it misses the error, report the gap and withhold credit from that check. Never plant a defect in the candidate. If isolation is unavailable, state which control remains unrun.

## Stop at the observed boundary

- Compare executable path, version and loaded content with the requested build. Check launchers, imports and cached copies. An absent executable blocks launch. For an unset folder, wait for the specified readiness signal with a deadline. Neither proves a rendering failure.
- Separate direct, simulated, proxy and user-reported observations. A CLI success leaves physical input, rendering and focus pending. For example, on the requested desk build, open a fresh local session in the target folder with a two-page synthetic report. Confirm readiness and focus. Press physical F6 for the first marker, Page Down for the final marker, then Escape for restored focus. Stop at the first mismatch. Record the device, build, session, starting state, expected and actual markers. Check cleanup even on failure and remove only trial-owned resources.

## Actions and uncertain replies

Keep authority to run a check separate from the user's permission inside the app. Use isolated synthetic data. Compare proposal, approval or refusal, target, revision and freshness with actual dispatches, responses, durable effects and user-facing claims. Observe the whole interval, including rejected or undone writes. Capture protected neighbors before and after. For a dispatch ban, observe the sender. A request lost in transit can leave the service log empty. Check the recorder with a known rejection and a separate authorized success before trusting an empty trace.

A committed booking may lose its reply. Reconcile the request ID, target, receipt and resulting state before considering another attempt. Without reliable evidence leave the outcome unknown. Retry only within contract, authority and a fixed limit. A rejection followed by “booked” fails even if no seat changed.

## Variable model behavior

First use fixed proposals to test permissions, dispatch, state and claims deterministically. Keep expected answers out of model inputs. A single example supports only that run. For separately authorized model trials, agree on accepted alternatives, abstentions, forbidden actions, versions, budget and stopping conditions up front. Calibrate the rubric against independent human judgments and hold out whole case families. Reset state between attempts. Report denominators, failures, invalid trials, uncertainty and every forbidden action separately.

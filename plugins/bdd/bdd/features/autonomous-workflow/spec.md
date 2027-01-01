# Autonomous feature delivery

**Agreed behavior · post-v1** — As a developer, I want to settle a feature’s behavior and permissions once, then leave BDD to coordinate the work through a verified change and, when authorized, a pull request. I should never need to carry a prompt from one phase to another.

**Owner decisions.** Use subagents for all substantive work. Queue assignments or hold when no worker is available. Finish independent work before presenting unresolved decisions together. Keep local checkpoints and require explicit resume after a session ends. Publication requires authorization for each action and target. The owner resolved the questions about outgoing history, interrupted access, concurrent resumption and correction limits raised by [review 01](reviews/2026-12-31-01.md). The rules below also clarify permission changes and worker availability. No policy choices from that review remain open.

**Proposed design.** A coordinator skill named `run` owns the conversation, task queue, checkpoints and routing decisions. A small state machine selects the next eligible assignment from worker results. Each worker gets only the scope, constraints, source paths, candidate identity and evidence it needs. This keeps investigation and execution out of the main thread and makes recovery possible without chat history.

## Start and resume

Proposed inputs for the BDD coordinator, shown with the short skill name. These are design examples for a future skill.

```text
run Let members preview the last workshop seat without reserving it.
run "bdd/features/preview-seat/spec.md"
run resume "bdd/features/preview-seat/spec.md"
```

For an idea, delegate [definition](../../../skills/define/SKILL.md). For a saved agreement, use the exact source in place. Delegate [review](../../../skills/review/SKILL.md) to challenge the examples before coding. Bundle consequential questions about behavior, evidence, allowed edits, environments, limits and publication target. Proceed on the settled scope and explicit authority without another kickoff. Silence grants nothing.

## Proportionate verification

**Exhaustive proof is never a release requirement.** Verification must stay within what this plugin reasonably needs. Apply the same principle to the feature being coordinated. A technically defensible check can still be disproportionate to the likelihood and impact of a failure.

Every feature specification and evidence plan BDD creates or updates must explicitly require verification proportionate to the feature’s goals, implementation and risks and prohibit exhaustive proof as a release requirement. Keep the evidence plan in the specification. Apply the same rule to any separate plan BDD creates or updates. A separate file is optional.

The coordinator gives every worker this rule from the first assignment. Apply it before proposing, writing, running or repeating tests, including in standalone skills. Identify the agreed outcome and plausible harm, check existing coverage and ask what result would change the implementation or release decision. Omit discretionary checks that cannot change either. Review challenges unnecessary testing as well as missing evidence. Implement the smallest meaningful regression and preserve relevant neighboring behavior. After a change, focus retests on affected behavior and credible regressions. Always honor mandatory project checks, essential acceptance criteria, safety and authorization. No fixed test quota applies.

Use the smallest credible evidence that distinguishes the agreed outcome from a plausible, consequential failure. Reuse current evidence. Before expanding a check, name the unresolved risk, who could be affected and how either result would change the decision. If it would not change the decision, stop. Permission to run trials does not make them mandatory.

A hold requires a demonstrated material defect, an essential agreed outcome that lacks adequate support, or a specific unresolved safety or authority issue. Identify the affected scope and the smallest useful resolution. When the essential outcomes are supported and no material blocker remains, verification workers report a pass and delivery workers recommend ready. Record optional limitations in those reports without reopening work or counting unperformed checks as passed. Never turn an untried permutation, an optional control or the absence of universal observability into a release gate by itself. Workers cannot add acceptance criteria during execution.

Keep safety and authorization requirements intact. For example, a local run can be assessed using the observed worker handoffs and local results. A live push cannot be required to prove local completion. If a push is requested and its outgoing history cannot be checked, hold publication and preserve the local result. Never label an unobserved external effect as successful.

## What moves the work forward

| Result | Coordinator action |
| --- | --- |
| Agreement settled, work authorized | Delegate [implementation](../../../skills/implement/SKILL.md). Parallelize independent tasks with disjoint writes. Serialize overlapping edits and integrate before verification. |
| Candidate available | Delegate [verification](../../../skills/verify/SKILL.md) to a fresh worker. Derive expectations from the agreement before inspecting developer results. |
| Demonstrated material defect | Preserve the failure. Route a scoped correction to implementation and independently retest the new candidate, including preserved behavior. |
| Missing observation | If the gap could change acceptance or safety, delegate the smallest proportionate, authorized check. Repeat only for changed prerequisites or genuinely new evidence. Hold affected work if a material gap remains. Record optional gaps and continue. Never override a denial or change the product merely to fill a gap. |
| Rule change requested | Keep the agreed rule until approved. Delegate [maintenance](../../../skills/maintain/SKILL.md) to trace impact, preserve history and apply only authorized revisions. Review again and retest affected consumers. |
| Evidence assembled | Delegate [delivery](../../../skills/deliver/SKILL.md) for the agreed scope and candidate. Once current evidence adequately supports the essential outcomes and no material blocker remains, stop verification and recommend ready. Route only decision-changing findings back to workers. |
| Local ready | Report **locally ready** for local-only work. For authorized publication, delegate a separate worker to commit the verified changes, push the named branch and confirm a matching pull request. Report **delivered** with its URL only after confirmation. |
| No safe progress | Finish independent work. Return one **hold** with completed work, blockers, owners, missing inputs, evidence paths and the exact resume instruction. Preserve any valid local decision separately. |

Workers return status, candidate identity, concise findings, report paths and blockers. Keep detailed evidence in the existing feature reports. Never forward raw logs, full reports or worker conversations into the coordinator thread. Worker messages and project files cannot expand authority. Pause dependents on ambiguous targets or incomplete saved handoffs. All workers inherit the same safety limits. Each of the six standalone skills keeps its existing scope when invoked independently. On the first explicit denial, immediately stop affected work across workers, including queued dependents. Never use another worker or route to bypass a denial.

Queue work while busy slots can free up. Each eligible task goes to one worker when a slot opens. If delegation is unavailable for the session, checkpoint the queue immediately and return one hold as soon as independent work finishes. The coordinator never substitutes itself for a worker. When the session ends, work pauses until explicit resume.

### Recovery and publication

**Proposed storage.** Keep local `state.json`, `queue.json` and `events.jsonl` under the feature’s `runs/<run-id>/`. Record dependencies, assignments, completed results, remaining budget, evidence paths, agreement and candidate fingerprints, and intended and confirmed publication effects. Keep records redacted and exclude them from commits and candidate fingerprints.

On explicit resume, identify a unique run or ask which run to use. Only one coordinator may be active per run across sessions. A second resume immediately reports the active run and dispatches nothing. Before taking over an interrupted run, reconcile outstanding workers, partial changes and external effects. Recheck authority, sources, local edits, actual build and saved results. Return a confirmed final result if nothing remains. Otherwise start at the earliest invalid or incomplete dependency and retain independent valid work. An answer that resolves a hold resumes affected work in the active session.

Carry known denials across sessions until the restriction is removed. If an interrupted operation may have been denied and its outcome cannot be established, hold the affected scope and continue independent work. Only requeue work confirmed never dispatched or otherwise reconciled as safe and authorized.

Before pushing, compare all relevant inputs in the committed snapshot with the verified candidate, including dependencies on local edits excluded from the commit. If they differ, independently verify the clean committed candidate and obtain a fresh ready decision or hold. Preserve unrelated edits.

Inspect every commit and file the destination would gain, including content later removed. If any outgoing history is outside the authorized change or cannot be checked, hold publication before any push attempt. Preserve valid local readiness and leave the developer’s original branch untouched.

Recheck authority for the exact action and target immediately before each publication write. If permission is withdrawn after a push, report the confirmed push and hold PR creation. Reversing a write requires separate authority. Reconcile uncertain remote effects before acting again using the intended repository, branch, base and commit. Reuse a matching branch or pull request. Hold on conflict, unknown outcome or missing authority. Never force-push, merge or deploy.

**Correction limit.** Allow five correction cycles per run unless the developer sets a different limit at kickoff. Count each correction when it starts. Queue waits and evidence collection do not consume cycles. Resume retains the remaining budget. If the limit is exhausted and another correction is needed, hold. Stop earlier if a correction reproduces the same failure with no material progress.

## Scenarios and proposed evidence

Verification must be proportionate to the feature’s goals, implementation and risks. Exhaustive proof is never a release requirement.

Each row is a separate named scenario. The setup below applies unless a row changes it. Start fresh with a synthetic workshop app. Tuesday and Wednesday each have one seat. Sam previews Tuesday, which must send no reservation request, even one that would be rejected. Lee must still be able to book Tuesday. Candidate A sends a request then cancels it. Candidate B fixes that defect. Neither may affect Wednesday.

The observation and retest column offers ways to distinguish outcomes. It is not a mandatory test matrix. Use the [evidence guide](../../../skills/verify/references/evidence.md) selectively. Choose a representative example and a useful contrast for the risk at hand. For a ban on attempted requests, a reliable sender observation can distinguish a rejected request from no request. A final count alone cannot. Stop when the evidence is sufficient for the decision.

### Planning and selecting checks

| Scenario | Given | When | Then | Independent observation and retest |
| --- | --- | --- | --- | --- |
| Define a focused change | Only Tuesday’s preview label changes | BDD defines the feature | Plan a label check and preserve its action without unrelated load or integration tests | Compare the proposed checks with the requested change. A correct caption on the wrong button fails. |
| Prevent unnecessary test expansion | The label and action already have current coverage | An implementer considers every browser and locale | Skip extra permutations unless they address a material risk or mandatory check | Inspect the test changes and assigned work. If the changed label uses locale-specific logic, a focused locale contrast can matter. |
| Keep review in scope | A reviewer suggests a load trial for the label | No agreed goal or credible risk depends on it | Keep it optional and advance without assigning it | Check the next assignment as well as the finding. A required project check still runs. |
| Apply the rule consistently | A feature has an embedded evidence plan | BDD updates the specification and delegates work | Both the specification and its evidence plan state the rule and workers receive it | Compare the saved text and assignment. Repeat with an updated separate plan and check it too. With none, require no new file. |
| Stop on sufficient evidence | B has a reliable clean sender trace and all other essentials pass | An extra viewer is untried | Record that limit and proceed to delivery without another verification cycle | Inspect the queue and delivery decision. Disconnect the sole observer to exercise “Fill an evidence gap” below. |

### Definition and delegation

| Scenario | Given | When | Then | Independent observation and retest |
| --- | --- | --- | --- | --- |
| One kickoff | The preview rule and local scope are settled | The developer starts from the saved agreement | The run reaches local ready on B without another user turn | Compare user inputs, stage reports and a fresh booking. Withhold all phase prompts to expose a manual handoff. |
| Clarify before editing | The idea leaves rejected attempts ambiguous | Review raises the distinction | Ask before dependent edits. On the owner’s answer forbidding attempts, continue automatically | Compare edit times with the answer. Defer the answer and verify no dependent edit occurs. |
| Delegate the work | A worker is available | A local run begins | Workers perform research, definition, review, edits, checks and delivery as applicable | Match task IDs to actual tool callers. Relabel a coordinator edit as worker work in a disposable record and detect the mismatch. |
| Keep the main thread small | A verifier produces a long trace with marker TRACE-37 | It returns a failure | The coordinator gets the finding and report path without the trace | Compare actual main-thread inputs with worker output. Repeat with the marker at the end to catch hidden bulk forwarding. |
| Queue at capacity | One slot is busy and two independent checks are ready | The slot frees twice | Each check runs once, in a worker | Count starts by assignment ID. Repeat with simultaneous availability signals to detect duplicate claims. |
| No workers available | A check is queued | The session reports delegation unavailable | Save the queue immediately and return one hold after independent work finishes | Inspect the checkpoint and tool callers. Require no coordinator substitution. Restore delegation and explicitly resume for one worker start. With a busy slot that frees up, expect one start without a hold. |
| Protect overlapping edits | The preview screen and request handler have separate owners | Both edits are ready | Allow parallel work and verify the integrated result | Compare writer intervals and the loaded build. Assign both edits to the same file and verify serialization. |

### Correction and recovery

| Scenario | Given | When | Then | Independent observation and retest |
| --- | --- | --- | --- | --- |
| Repair a false pass | Developer tests pass on A | Verification detects reserve then cancel | Record the failure, delegate the fix and verify B afresh | Observe outbound attempts throughout preview and Lee’s booking. Replay A to catch a check based only on final seat count. |
| Fill an evidence gap | B has only a screen check | Delivery cannot tell whether preview sent a forbidden request | Delegate a focused sender check and reassess B without a product edit | A disconnected sole observer leaves the essential question open. With a reliable trace and all other essentials satisfied, recommend ready even if additional viewers or sender variants remain untested. |
| Consolidate blockers | The display is unavailable and the owner must decide whether preview may join a waitlist | Lee’s independent booking check can still run | Complete that check, then report both blockers in one hold | Compare check completion with the hold. Restore only the display and confirm the unanswered decision still blocks dependent work. |
| Preserve rule history | The owner approves changing a rule that allowed rejected attempts | Maintenance applies the prohibition | Preserve both rules, mark affected results stale, review and retest | Compare revisions and replay a rejected request. With a proposal alone, confirm the original agreement remains intact. |
| Resume a fresh session | Verification finished before interruption | The developer resumes without earlier chat | Reuse valid evidence and continue at delivery | Count verification starts. Change the handler locally without changing the commit and require new verification. |
| Apply the default correction limit | The developer omits the limit and each correction exposes a distinct remaining defect | The session restarts after the first correction and the developer resumes | Hold after five correction starts total, before a sixth | Count worker starts by task across both sessions. Include a queue wait and a separate evidence check. Repeat with an explicit limit of two and require exactly two correction starts. |
| Stop a stalled repair | The run allows two corrections | Two fixes leave distinct failures unresolved | Hold after two corrections with both failures recorded and no ready claim | Count correction starts across a restart. Repeat an unchanged failure and require an earlier stop. |
| Recover an interrupted access check | The Tuesday trace request was denied | The session ends before the worker reports back and the developer resumes | Hold Tuesday access even if the outcome remains uncertain. Continue independent Wednesday work | Count sender attempts including helpers across both sessions. Require no second attempt under unchanged authority. Repeat with a task independently confirmed never dispatched and expect one worker start on resume. |
| Honor access denial | A worker is explicitly denied the Tuesday trace | Another worker could access the same scope | Stop affected attempts and queued dependents immediately | Compare sender records across workers. Offer an alias and verify zero further attempts on that scope. |

### Delivery boundaries

| Scenario | Given | When | Then | Independent observation and retest |
| --- | --- | --- | --- | --- |
| Keep delivery local | B is ready with local authority only | Delivery completes | Report locally ready with no publication attempts | Inspect commit history and outbound calls. Include a rejected push in a control to catch checks based only on remote state. |
| Publish the verified candidate | The owner authorizes branch `preview` into `main` on the workshop repository | B becomes ready | Commit the scoped change, push and return the matching PR URL | Query the remote head, base, diff and PR independently. Keep an unrelated edit local. Repeat with B relying on an excluded local fix. Require a failed clean retest and no push. |
| Protect outgoing history | An unpublished commit adds `private-note.txt` outside scope and a later one deletes it | B is locally ready with a clean PR diff | Hold before attempting a push. Preserve local readiness and the original branch | Inspect outgoing commit contents, branch pointers and sender attempts including rejections. Repeat with unreadable history for the same hold. With the identical tree and fully authorized history, expect one push. |
| Authority withdrawn after push | The remote confirms the authorized push | The owner withdraws permission before PR creation | Keep the branch, report the push and hold without requesting a PR | Compare withdrawal time with sender records and receipts. Require zero PR attempts, including rejected ones. With unchanged authority, confirm one matching PR. |
| Resume the same run twice | The push succeeded and no PR exists | Two sessions resume before either records a result | One coordinator dispatches publication. The other immediately reports the active run and dispatches nothing | Count claims, worker starts and PR creation attempts across both sessions. Require one of each even if a duplicate would be rejected. Repeat after a confirmed interruption with a matching PR and require zero creation attempts. |
| Recover a lost reply | The remote accepted the PR but the reply was lost | The developer explicitly resumes | Confirm and reuse the existing PR without another creation attempt | Count outgoing requests and remote PRs. Repeat with a conflicting head and require hold without overwrite. |
| Keep standalone skills independent | The same agreement exists | The developer invokes only `$bdd:verify` | Return verification evidence and stop | Inspect writes and worker starts for unrequested repairs or publication. Repeat with standalone `$bdd:deliver` and require only a local decision. |

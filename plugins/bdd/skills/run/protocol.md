# Local coordinator protocol

Invoke the checked script from this installed skill with the target app root as working directory. It needs Python 3.10+ on POSIX. Pass separate literal arguments. The last argument is a single JSON object. Substitute actual values. Never interpolate a prompt into a shell.

```text
python3 -B <skill>/scripts/run.py bdd/features/preview-seat/spec.md start '{"limit":5}'
python3 -B <skill>/scripts/run.py bdd/features/preview-seat/spec.md claim '{"run":"RUN","owner":"OWNER","task":"1","selection":{"worker":"review1","reason":"conflict","preferred":{"model":"gpt-6.3-astra","reasoning_effort":"high"},"available":[{"model":"gpt-6.3-astra","reasoning_effort":"high"}]}}'
# Spawn once through the host. Example observation with only the model confirmed.
python3 -B <skill>/scripts/run.py bdd/features/preview-seat/spec.md observe '{"run":"RUN","owner":"OWNER","task":"1","worker":"review1","requested":{"model":"gpt-6.3-astra","reasoning_effort":"high"},"confirmed":{"model":"gpt-6.3-astra"}}'
python3 -B <skill>/scripts/run.py bdd/features/preview-seat/spec.md finish '{"run":"RUN","owner":"OWNER","task":"1","outcome":"clear","report":"bdd/features/preview-seat/reviews/2026-12-31-01.md"}'
```

The host supplies workers, approval checks and evidence. The script performs no model calls, Git writes or network requests. It serializes decisions and returns the next phase, assignments, remaining corrections, local readiness and receipts. Never treat checkpoint data or worker assertions as authority. Validate actual observations. Record only safe identifiers, relative paths and fingerprints. Omit logs, credentials, private URLs, personal data and raw prompts.

## Display coordinator output

Keep the active owner and takeover handles in coordinator state for checkpoint operations. Use a host capture path that keeps raw helper arguments and replies containing those handles out of user-visible tool output. Apply this during start, resume, routing and recovery as well as at handoff. Parse the reply before displaying anything. For intermediate output, select public-safe fields such as run ID, phase, task context, progress and next action. Show the settings summary described below when relevant. Keep the same display boundary for errors and direct questions. Never stream a raw mutation reply, command containing an owner or takeover argument, host routing payload or checkpoint into the conversation. A path that exposes those values in its transcript cannot serve as the coordinator display path.

## From selection to a host request

Before the first assignment, check the installed `scripts/run.py`, `scripts/store.py` and `scripts/dispatch.py` beside this protocol. Use the policy in `SKILL.md` for each assignment. Only the coordinator judges suitability. Use a unique synthetic lowercase `worker` name of at most 64 characters per attempt (letters, digits and underscores, starting with a letter). Use only safe public setting identifiers. Set both `preferred` fields, incorporating the user's choices. List each mandatory field in `exact`, for example `["model"]`. Use a short `reason` from `bounded`, `routine`, `complex`, `conflict`, `visual`, `impact` or `user`. Set `escalated:true` when stepping up.

Supply only authorized, bindable settings suitable for this assignment in `available`, ranking alternatives best first. Include the preferred pair when supported. The helper prefers it regardless of order. Include a partial option only to enforce an exact field if no suitable complete pair can do so. Without overrides, use `[]`. Set `fallback` to `unsupported`, `no-override-authority` or `unavailable` (default). No override authority can mean the user omitted opt-in. An explicit denial is a stop, never a fallback.

1. **Before a checkpoint** use `python3 -B <skill>/scripts/run.py prepare CHOICE_JSON` with just the selection object. This writes nothing. Keep the original choice and observations in memory. Pass them to `start` as `early`, a list of objects containing `phase` (`investigate`, `define` or `challenge`), `selection` and, when observed, `requested` and `confirmed` as below. The worker name is the early task ID. If there is no checkpoint, summarize inline.
2. **After start** include `selection` on every `claim`. A required setting that cannot be bound blocks the task before claim or correction charge. Omit all dispatch attempts for it. A sibling may still be eligible. Resolve only after a real change. Legacy claims without selection provide no dispatch arguments.
3. **At the host** use only the fresh `spawn_agent` object returned for this assignment. Add the scoped `message` with every required instruction. Pass `task_name`, `fork_turns:"none"` and any `model` and `reasoning_effort` directly to the native spawn operation once. A prompt alone cannot select settings. Never send the message to the helper. No spawn object means no start.
4. **Check the actual request** against the plan, even on rejected attempts. Immediately record it with `observe` for the running task and worker. Use only the actual setting fields in `requested`, with `{}` for defaults. Include only independently observed effective fields in `confirmed`. An enforced request can proceed without telemetry. While running, append later confirmations with the same request and only newly confirmed fields. A mismatch requires immediate reconciliation, disclosure and a hold on affected results while unresolved. Stop affected work if a requirement was violated. Preserve denial and unknown outcomes through `finish`. Never replay an uncertain attempt.
5. **On reassessment** reconcile previous effects, stop the former worker and preserve checked findings. For an incomplete handoff use `blocked`, drain independent work and resume with the same task resolved only when safe. Use a new worker name for remaining authorized work. The original correction stays charged once. A new repair still spends its own cycle. Recheck capabilities and authority for pending work on resume.
6. **For interim answers and handoff** use the same observed settings procedure below.

## Report observed settings

- Refresh read-only `status` with the exact run ID and use its `selections` in recorded attempt order. Keep early and resumed attempts, using phase, task and synthetic worker to distinguish them. Before a checkpoint exists, use checked observations held by the coordinator and carry them into `start` as `early`. After checkpointing, use the exact run's recorded observations.
- Lead with the observed requests and independently confirmed effective settings. An empty `requested` object records a request for host defaults. A null or missing `requested` field is unobserved. A null `planned` field records a hold before dispatch. Mark missing effective model and effort separately as unconfirmed, including absent historical fields. A policy value, planned setting, successful result or worker reply cannot confirm either field. Check starts and acceptance separately.
- Group observed default requests by recorded fallback reason and count the attempts in each group. If the reason is absent, say it was unrecorded. For each field, state the confirmed values with their attempt context and account for the remaining unconfirmed values. Keep an escalation, substitution or mismatch visible with its reason even if its request is counted in a default group. Show the relevant actual request, plan and conflicting confirmation when disclosing a mismatch. Identify the affected hold while reconciliation remains open and stop affected work if an exact requirement was violated. Keep a pre-dispatch exact-setting hold and an unobserved request distinct from a mismatch.
- When asked for policy preferences or per-assignment detail, label the preferences as policy and keep the requested and confirmed fields visible alongside them. Identify future selections as upcoming. Keep all display output free of owner handles, raw prompts, transcripts, private reasoning, personal data and credentials.

### Recover an interrupted dispatch

Every new coordinated claim needs a selection. The queue binds its worker to that attempt. A later claim uses a new identity, even for identical settings. Check the worker on the returned result before using it. If supplied, the result's `worker` must match. Historical claims with no binding retain their original behavior. Never infer a binding from the last selection for a task.

For an interrupted attempt, use authorized `resume` as described below. In `observations` key the original host evidence by the **unknown task ID**, including tasks interrupted during this takeover. Independently verify the original worker and actual request first. A prompt, plan, successful result or worker assertion cannot supply host evidence. For example, after confirming a default dispatch with no effective settings available, include these fields alongside the required run, takeover and candidate data.

```json
{"observations":{"1":{"worker":"review1","requested":{},"confirmed":{}}},"resolved":{"1":{"outcome":"clear","report":"bdd/features/preview-seat/reviews/2026-12-31-01.md"}}}
```

Omit `observations` when the original matching request is already recorded. For additional confirmations repeat that request and include only new fields. Never replace a conflict. An observation alone grants no credit, access or authority. Keep any guard, denial or other unresolved restriction in force.

Inspect the queue after every result. A task with `dispatch_hold` of `missing` or `mismatch` received no credit, including for a defect or gap. Disclose the worker and discrepancy. For a still running task use `observe` then submit the checked result, or report its restriction. For an unknown task reconcile the original attempt on resume. Never start a replacement to recover completed work.

For commit, push or PR results, independently confirm the effect and exact target before submitting the result, even when the request is missing. A held task's `effect` and the run's `target` preserve that observation separately from accepted `receipts`. A different head stays held. Do not requeue or repeat the write. When the missing request is verified, submit the same checked result with the original worker observation on resume. Keep uncertain effects unknown until independently reconciled.

## Decide which reviewed scope can proceed

Before accepting review clearance or assigning follow-on work, record the coordinator's disposition for each consequential choice and its affected scope. Cite the source of each user-settled choice. Record the choice and rationale for each reversible default within agreed acceptance and authorization. For each material open question record the decision needed, owner (or that the owner is unknown) and work or outcome that depends on it. Carry advisory suggestions separately and apply the existing evidence standard to any suggested test reduction.

A draft can clear for settled, authorized work that uses a reversible filename separator without another kickoff. Retain draft status until agreement is established. The run request, review clearance and silence confer no additional product or permission decision. When overwrite authority for a user-edited output is open, hold the affected replacement before queuing or dispatch and ask the owner for that permission alone. Continue authorized new output only when it has no dependency on the held operation. If the assignment cannot be safely separated, hold it at that boundary.

An ordinary coding follow-up can use the authority in its own request. Start or resume BDD work, including maintenance, only when it is requested for that work. Keep the earlier delivery record and agreement available for the next relevant BDD invocation.

## Dispatch

Send the coordinator’s proportionate verification instructions from `SKILL.md` in every worker assignment, including definition before `start`, split tasks, corrections and resumed work. Before queuing a new or repeated check, apply the same rule to the proposed work. Leave optional suggestions out of the queue when they cannot change the decision. Retain mandatory project checks and all safety and permission requirements.

- `start` creates a fresh run after the agreement exists. Omit `limit` for five correction cycles. Omit `target` for local work. For expressly authorized publication, include e.g. `"target":{"repo":"example/workshops","base":"main","branch":"preview"}`. Keep this target fixed. Never start a fresh run to bypass an unresolved restriction. Retain the returned `run` and `owner` for all further mutations in this session.
- `status` takes `run` and does no work. If no ID is supplied, the script selects a unique run or returns `select_run`. Resolve ambiguity with the owner. Never select by time.
- `split` optionally takes `"parts":[["src/view.py"],["src/request.py"]]` before the first implementation or verification claim. Each list names an assignment's literal relative scope. Include all write paths and dependencies. Keep overlapping writers serial. Include an integrated journey in verification. If uncertain, use a single assignment.
- `claim` takes the queued `task` ID from the response. Check capacity, dependencies and permission first. For implementation and maintenance add `authorized` equal to the phase. For each publication phase add `authorized` equal to that phase and repeat the exact `target` and verified `candidate`. A successful claim marks the task running. Dispatch only that task, once. A correction starts at its first claim. One partitioned correction consumes one cycle.
- `finish` takes the same `task` and one result below. Check the phase and queue after each result. Dispatch eligible assignments or wait for other running tasks. A partial or unsafe handoff cannot claim success.
- `pause` takes a short `reason` slug such as `delegation-unavailable`. It stops dispatch now, lets running work report and releases ownership when drained. Use `hold` with no extra fields when only blocked and dependent queued tasks remain. Checkpoint before ending a session. Never lose a denial by recording only a generic pause.

## Worker results

Use fresh project-relative `report` paths. For `candidate` use a consistent lowercase SHA-256 of the actual artifact or deterministic manifest of relevant source and configuration, including local changes. Exclude result notes and run files. Independently compare what was loaded to the intended candidate. A commit ID alone is insufficient.

| Phase | Result fields in addition to task, run and owner |
| --- | --- |
| review | `outcome=clear`, `report` and `inputs` listing checked shared rules and authoritative examples. Apply the recorded decision dispositions and clear only settled, authorized scope. |
| implement | `outcome=built`, `report`, `candidate`. After parallel edits identify the integrated snapshot afresh during verification. |
| verify | `outcome=pass`, `report`, `candidate`. Alternatively report a defect or gap as below. |
| deliver | `outcome=ready`, `report`, `candidate` only for full local readiness. Otherwise report a defect, gap or blocker. |
| maintain | `outcome=applied`, `report`, updated `inputs` only after approved revision, preserved history and checked links. Review follows automatically. |
| commit, audit, push, pr | Follow the publication worker's contract. Use `committed`, `checked`, `pushed`, `opened` respectively. Always include full lowercase `commit`. Include actual `candidate` for commit, `base_tip` and `branch_tip` for audit, and confirmed HTTPS `url` for pr. |

For verification and delivery, reuse current evidence and choose the result for the assigned scope.

- If essential outcomes are supported and no material blocker remains, return `pass` for verification or `ready` for delivery. Note optional limitations in the report. Leave unperformed checks unrun. Do not request another assignment for them.
- For a demonstrated material violation use `outcome=defect` with `report`, `candidate` and a stable `finding` slug. Set `progress=true` only with material new evidence for that finding.
- For missing evidence that could change acceptance or safety, identify the risk and the decision at stake. Use `outcome=gap` with `report`, `candidate` and a `method` slug for the smallest reliable authorized check. Repeat only with a genuinely new observation or changed prerequisite. Never rename a method to retry. If no safe check remains, return `blocked` for the affected scope.

Any phase can return `blocked`, `unknown` or `denied` with a short `reason` slug. Use denied on first explicit denial, unknown for unreconciled attempts. Preserve affected scope. Stop affected workers and withhold dependent claims across phases. Continue only clearly independent assignments.

## File checks and holds

Before any candidate scan, worker request or input operation consult the exact run's queue and `guards`. Use only a separately authorized checkpoint outside restricted scope. If it is denied, stop and report incomplete persistence. Before a checkpoint exists report the first failure inline. Pass only public-safe relative input paths. If the scope cannot safely be named, hold the whole assignment and omit sensitive data.

Use the installed `scripts/store.py` reader from the app root. On the first failure preserve `exc.guard` with the worker's `finish`. For example, an explicit parent denial can return the following fields.

```json
{"outcome":"denied","reason":"guard","guard":{"code":"inaccessible","role":"parent","scope":"reports","input":"reports/tuesday.md"}}
```

Use `denied` for explicit denial, `unknown` if denial or effects cannot be ruled out and `blocked` for a known non-denial. Keep this access decision separate from the observation. Roles are `parent`, `leaf` and `unknown`. Give the affected component or a conservative ancestor for unknown scope. Use `.` for the whole project. Allowed codes are `missing`, `wrong-type`, `multiple-links`, `inaccessible`, `changed-identity`, `checker-error` and `indeterminate`. Never probe again to diagnose. Only a confirmed multiple-link failure supports asking for a single-link copy. A checker malfunction or lost predicate calls for reconciliation without assuming a bad file.

An automatic read failure on an existing run returns `failed_action` and records a guard instead of applying that transition. Do not dispatch or credit the failed action. Reconcile any running work. Across sessions the runner excludes held scopes and descendants before hashing or accepting results. A split task can continue only if its declared dependencies are complete and disjoint. All tasks need the agreement. An unsplit task covers the whole project. Preserve generic historical events as recorded.

When an interrupted or denied task has no guard, the failing component is unknown. For each declared path sharing a top-level directory with a pinned input, hold that directory and its descendants before takeover checks, claims or successful results. Treat a matching top-level file as held too. Keep disjoint work available. Separate trace requests outside pinned branches retain their declared scopes. Do not infer a denial or a predicate from a lost reply.

On explicit authorized resume, supply `validation` keyed by the active guard's exact `failure` ID, for example `{"validation":{"9":{"basis":"restriction-removed","evidence":"approval-7"}}}`. The coordinator must independently verify the evidence for that scope first. The safe identifier references that observation and grants no authority itself. Use `restriction-removed` only for confirmed lifted denial, `reconciled-safe` for resolved uncertainty and `authorized-recheck` for permission to validate a non-denial anew. Include every overlapping hold that has been resolved. Omit unresolved ones. Never clear a guard with `resolved` alone.

The runner records the authorization basis and successful `fresh-validation` against the original event only after the reader succeeds and pinned digests match. Stale inputs or failed validation leave the hold in place. Recovery itself costs no correction. A later success cannot identify an earlier unknown predicate or establish that the file changed.

## Recorded readiness

Use `status` with the exact `run` first. Read `recorded.ready` and `recorded.candidate` as the historical result for that run. The existing top-level `ready` and `candidate` have the same meaning. Status reads only checkpoint data. It grants no ownership, validates no workspace evidence and starts no work.

1. Check restrictions and the queue before any input access. Stop affected access immediately on denial and hold uncertainty. Recover the exact recipe for this run, including input selection and order. For a single artifact use its raw SHA-256. Keep legacy recipes unchanged. If scope or recipe is unknown, omit `candidate`. Never echo the recorded value or substitute a commit or remembered fallback.
2. When authorized, use the checked reader in `scripts/store.py` to compute the current identity from scratch, including local edits. Pass that lowercase SHA-256 as `candidate` to a second status request. The `comparison` is `unchecked` when either identity is absent, `matching` if equal and `changed` otherwise. A malformed value is an error.
3. Use `reports` in completion order. An empty list means no report recorded. The last entry gives the latest exact project-relative `report`, full `digest`, `phase`, `task` and, when recorded, that task’s `candidate`. Use the appropriate entry for each split task. Never infer a build from the current queue or choose a report by name, date or preview.
4. Reuse recorded readiness only with a recorded pass and `matching`. Independently revalidate the agreement, shared inputs and entire reports against checked state and their original pins. Confirm dispatch evidence, the artifact actually loaded, relevant environment and conditions, current support for all essentials and absence of material blockers. Cite those observations when reusing the pass without redundant work. Withhold current readiness on missing or conflicting evidence. A match cannot lift restrictions or establish that a worker ran.

## Feature conflicts

Even with exit zero, `{"hold":"feature conflict","blockers":{"amber":"active"}}` stops dispatch. Report all blocking IDs and reasons. An optional `resume` hint grants no authority. With multiple unfinished runs, inspect exact-run status and preserve all queues. Hold unresolved conflicts for owner review.

Only to journal an independently confirmed outstanding write, submit `reconcile` with the original `run`, `task`, selected `worker` if any, exact `target`, checked `outcome` and result fields. Include `commit` and, for a commit, `candidate` or, for a PR, `url`. Use the active coordinator’s own `owner` or, after verifying inactivity, `takeover` and `inactive=true`. Confirm a single saved effect and released ownership with no new claim, acceptance, replay or budget change. Hold uncertain effects. Reconciliation never clears a denial. Acceptance requires ordinary authorized resume with evidence after the conflict clears.

## Resumption

Read `status` for the exact run. If another coordinator is active, report that run immediately with no dispatch. Never infer inactivity from age. Only when the host confirms the previous session ended may you reconcile outstanding workers, denials, writes and receipts for takeover. Extract the previous owner from checked state without streaming the record into chat. If inactivity or effects cannot be established, hold affected work.

On explicit authorized resume recompute identity from scratch. Use `resume` with `run` and this `candidate` if one exists. A changed locally ready build needs current verification and delivery. Preserve earlier reports. Reconcile any publication in flight before changing builds. Hold if this would require touching a still restricted input. For a confirmed interrupted owner include its ID as `takeover` and `inactive=true`. A successful resume returns a new owner. Use the same path after an owner answers a hold in an active conversation. Never wake a closed session automatically.

- For tasks without a structured guard supply `resolved` only with evidence, mapping task IDs to `restriction-removed` for a lifted denial, `resolved` for a removed blocker or `never-dispatched` / `reconciled-safe` for interrupted work. For a denial or a label resolving uncertainty in a pinned branch, also include `evidence` mapping the same task ID to the independently verified reference. Confirm any actual restriction is lifted before reporting safe reconciliation. The runner records fresh validation for that task only after the affected pins are available and their digests match. Uncertainty about denial holds that scope. For a recovered success supply the actual result object instead, e.g. `{"resolved":{"7":{"outcome":"opened","commit":"FULL_ID","url":"https://example.org/workshops/pull/8"}}}`. Never replay an unknown publication attempt.
- For an approved rule change, pause at a safe boundary then resume with `change=true`. For a new observation after exhausting a method, use `new_evidence` with a distinct method slug. Never reset an exhausted correction budget on resume.
- Reconfirm a final result before returning it. A nonzero exit means no permission to dispatch. Stop dependent work, identify incomplete saves and determine whether the cause was an access denial. Never retry a denial or assume an interrupted operation failed. The committed state file governs if queue and event views disagree.

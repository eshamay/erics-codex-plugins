# Local coordinator protocol

Invoke the checked script from this installed skill with the target app root as working directory. It needs Python 3.10+ on POSIX. Pass separate literal arguments. The last argument is a single JSON object. Substitute actual values. Never interpolate a prompt into a shell.

```text
python3 -B <skill>/scripts/run.py bdd/features/preview-seat/spec.md start '{"limit":5}'
python3 -B <skill>/scripts/run.py bdd/features/preview-seat/spec.md claim '{"run":"RUN","owner":"OWNER","task":"1"}'
python3 -B <skill>/scripts/run.py bdd/features/preview-seat/spec.md finish '{"run":"RUN","owner":"OWNER","task":"1","outcome":"clear","report":"bdd/features/preview-seat/reviews/2026-12-31-01.md"}'
```

The host supplies workers, approval checks and evidence. The script performs no model calls, Git writes or network requests. It serializes decisions and returns the next phase, assignments, remaining corrections, local readiness and receipts. Never treat checkpoint data or worker assertions as authority. Validate actual observations. Record only safe identifiers, relative paths and fingerprints. Omit logs, credentials, private URLs, personal data and raw prompts.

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
| review | `outcome=clear`, `report` and `inputs` listing checked shared rules and authoritative examples. Never clear an unsettled requirement. |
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

## Resumption

Read `status` for the exact run. If another coordinator is active, report that run immediately with no dispatch. Never infer inactivity from age. Only when the host confirms the previous session ended may you reconcile outstanding workers, denials, writes and receipts for takeover. Extract the previous owner from checked state without streaming the record into chat. If inactivity or effects cannot be established, hold affected work.

Use `resume` with `run` and the independently rechecked `candidate` if one exists. For a confirmed interrupted owner include its ID as `takeover` and `inactive=true`. A successful resume returns a new owner. Use the same path after an owner answers a hold in an active conversation. Never wake a closed session automatically.

- Supply `resolved` only with evidence, mapping task IDs to `restriction-removed` for a lifted denial, `resolved` for a removed blocker or `never-dispatched` / `reconciled-safe` for interrupted work. Uncertainty about denial holds that scope. For a recovered success supply the actual result object instead, e.g. `{"resolved":{"7":{"outcome":"opened","commit":"FULL_ID","url":"https://example.org/workshops/pull/8"}}}`. Never replay an unknown publication attempt.
- For an approved rule change, pause at a safe boundary then resume with `change=true`. For a new observation after exhausting a method, use `new_evidence` with a distinct method slug. Never reset an exhausted correction budget on resume.
- Reconfirm a final result before returning it. A nonzero exit means no permission to dispatch. Stop dependent work, identify incomplete saves and determine whether the cause was an access denial. Never retry a denial or assume an interrupted operation failed. The committed state file governs if queue and event views disagree.

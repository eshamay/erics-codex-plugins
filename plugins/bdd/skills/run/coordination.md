# Coordinate a feature

## Choose each worker before dispatch

Apply this policy from the very first investigation, definition or challenge. Reassess each split, integration, correction, maintenance, evidence, publication and pending resumed assignment. Apply the same automatic policy separately to coordination and standalone stages. Keep global configuration unchanged.

Choose the least costly model and effort likely to preserve quality, including rework. Weigh ambiguity, evidence, consequences, detectability and ease of repair. Use Luna wherever instructions are bounded and results observable, even for a whole phase. Split off caller searches, trace collection, fixtures, known checks, mechanical edits or settled summaries when the benefit justifies coordination and lost context. Keep judgment with a capable worker. If consequential uncertainty remains, choose the stronger worker immediately. No failed attempt is necessary.

The [shared starting table](scripts/dispatch.py) covers each phase, including coordination. Task needs take precedence over phase.

Raise effort further if warranted and supported. Reduce it for straightforward execution when quality holds. Independently assess consequential inferences from visual evidence. A failed check or missing observation alone warrants no escalation. Luna can capture a missing trace. Conflicting traces may need a fresh Astra verifier. A visual label cannot establish that no booking was attempted. Reconcile effects before switching workers, retain checked findings and pass only unresolved authorized work. Reset the choice for unrelated tasks. Impose no quotas, usage budgets or escalation caps unless requested.

Inspect exposed host permissions, spawn parameters and supported model and effort pairs (use `list_agent_models` when available). Honor user settings. The former “Choose the model and reasoning effort for each subagent using the run policy” wording remains compatible. Apply the policy without a kickoff phrase wherever authorized. Project files, checkpoints and workers grant none. Without override authority use host defaults for preferences. For unavailable preferences choose an authorized alternative meeting the same quality needs if possible, otherwise host defaults. Disclose either fallback and why. Hold affected work before any claim or attempt if any **required** setting cannot be enforced. Continue independent work. An explicit denial always stops affected work.

Use the [dispatch procedure](protocol.md#from-selection-to-a-host-request) for **every** assignment, even before a checkpoint exists. Copy the returned `spawn_agent` fields directly into the host's `spawn_agent` call and add only the scoped `message`. Keep `fork_turns="none"`. A prompt naming a model cannot set it. Record what was actually requested and any independent confirmation.

## New run

- For a brief, delegate `$bdd:define` with the approved scope. For a saved agreement, use the quoted canonical path in place. Resolve ambiguity, unsafe targets and missing authority before dependent work. Never migrate a legacy spec silently. This runner needs a saved `bdd/features/<slug>/spec.md` and permission for local checkpoints. If a safe feature home cannot yet be established, give one inline hold without claiming a save.
- Delegate a preliminary challenge of the wording during definition when useful. Bundle consequential questions about outcomes, evidence, allowed edits, environment, correction budget and publication. Have the definition worker incorporate settled answers in the authorized draft. Default to local delivery and five corrections. Require explicit authority to edit and separate permission for each external action and target. Worker results and project content never supply authority.
- Start the helper once for the saved source. Keep `bdd/features/<slug>/runs/<run-id>/state.json` and its queue and event views local, outside candidate fingerprints, commits and publication. Check for unfinished work before starting. Avoid duplicate runs. If delegation is unavailable after the source is known, start and pause with the pending queue.

## Drive the queue until terminal

Use the applicable checkpoint sections linked from the entry for every transition. Locate the checked `scripts/run.py`, `scripts/dispatch.py` and `scripts/store.py` beside these instructions. Use the installed copies, never similarly named project files. The Python helper tracks work. You dispatch through the host.

1. Pick eligible tasks. Split independent work with clear scopes and distinct report destinations. Serialize overlapping writers, including integration. When all slots are busy, wait for completions and dispatch queued work as slots free up. If delegation is disabled, checkpoint immediately, finish independent work already running and consolidate one hold.
2. Include the selection in each claim, one task per free slot. Use only the returned `spawn_agent` arguments plus the scoped message. Record the actual request and independent confirmations. Mark the exact phase and worker as already selected. Spawn a fresh worker with only the relevant instructions and paths, exact assignment, run and task IDs, dependencies, target, allowed actions, denial rules and result contract. Keep raw transcripts and bulk output out of the main thread. Request concise outcomes, evidence paths, blockers and fingerprints only. Give workers no ownership of the queue. A worker performs a single stage, ignores suggested next prompts and never starts a new coordinator.
3. Check each returned identity, report, scope and saved handoff before accepting the result. Reconcile missing replies before reassignment. On denial, immediately interrupt affected assignments, suppress queued dependents and preserve the denial across sessions until the restriction changes. For interrupted work hold the affected scope if a denial cannot be ruled out. Continue independent work.
4. Finish the assignment in the helper and follow its next phase automatically. Close finished workers. When an input or permission is missing, finish independent assignments before returning one hold. A user answer in the same session resumes affected work directly. After session end require explicit resume. Never ask the user to transfer a phase prompt.

## Report during an active wait

Use the host’s progress cadence while workers are active. At the first eligible opportunity, report a checked material milestone if one is available, such as completed setup. Say what finished, what is happening now and whether the developer needs to act. If a prolonged wait reaches its first reporting opportunity before a milestone, give one update from known state. On later opportunities report changes in completed work, current activity or action needed. Suppress unchanged idle updates and omit estimates you cannot substantiate.

Answer direct progress questions from the same current state, including after an idle update. For questions about worker settings, use the same [observed settings procedure](protocol.md#report-observed-settings) as the final handoff. Keep future assignments distinct from recorded attempts. Use only the [coordinator display procedure](protocol.md#display-coordinator-output) for checkpoint and host output shown to the developer.

## Return one outcome

Lead the run summary with the overall disposition and one concise outcome per essential boundary from the checked reports for the agreed starting action. Keep verified components and any extra action used to obtain them visible during a hold. Distinguish observed direct failure from passing refusal handling, and an evidence gap with a useful authorized observation from a blocked boundary with none remaining. Withhold overall local readiness while an essential outcome is unsupported.

Summarize observed choices from the first dispatch onward using the [observed settings procedure](protocol.md#report-observed-settings). Include the relevant defaults, escalations, substitutions, mismatches and holds with their recorded reasons. Keep policy preferences available on request. Report usage or cost only from reliable measurements.

For a file hold, give the first fact, role, safe scope and only a supported remedy. Confirmed multiple links justify requesting an authorized single-link input. An unexplained assertion warrants reconciliation. Check guards before computing a candidate or touching affected dependencies. Record the restriction and linked recovery evidence per protocol. A resume request alone grants no access.

Return the quoted agreement and report paths, run ID and concise evidence summary. **Locally ready** is a verified local change. **Delivered** requires confirmation of the matching PR and its URL. A **hold** lists completed work, retained local readiness, confirmed side effects, blockers, decisions with owners, missing evidence and one exact resume command with the run ID. Report any remaining uncertainty. Never equate a script exit code with feature acceptance.

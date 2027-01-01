# Model selection for delegated BDD work

**Draft** · As a developer starting or resuming `$bdd:run`, I want each worker to have enough reasoning capacity for its assignment. I want to spend less on routine work and see when the host could not honor a selection.

**Settled by the owner.** Quality comes first. Give Luna more routine work wherever it can preserve quality. Use stronger models immediately when needed, even at higher usage. If delegation works but the preferred settings cannot be applied, continue with host defaults and disclose the fallback. Hold affected work when the user requires an exact setting that cannot be honored.

Verification must be proportionate to the feature’s goals, implementation and risks. Exhaustive proof is never a release requirement.

## What changes

The [run coordinator](../../../skills/run/SKILL.md) chooses a model and reasoning effort for every assignment. This starts with investigation, definition and any preliminary challenge before a checkpoint exists. It includes split work, integration, maintenance, corrections, evidence gathering, publication and pending work on explicit resume. Leave the coordinator’s own settings, standalone skills and global configuration alone.

The [autonomous workflow agreement](../autonomous-workflow/spec.md) still governs who may act, which evidence counts, when to stop and what survives interruption. The [checkpoint protocol](../../../skills/run/protocol.md) still governs claims and recovery. Keep the Python helper independent of providers. It may record decisions but makes no model calls. The [publication rules](../../../skills/run/publication.md) apply to every model. No new service is required.

### Choose for the assignment

1. Assess the work, its ambiguity, the available evidence, the consequences of a mistake and how easily it could be detected and corrected. Choose the least costly model and effort likely to preserve quality across the whole workflow, including rework. When in doubt on a consequential task, choose the stronger worker. Require no failed attempt first.
2. Give Luna bounded work with clear instructions and observable results. Examples include locating callers, collecting traces, preparing synthetic fixtures, running an established check, making a mechanical edit or assembling settled findings. A whole phase can qualify. Split work only when the benefit outweighs coordination and loss of context. Keep judgment with a worker equipped to interpret the evidence.
3. Use Sol for everyday coding and reasoning. Move to Astra for subtle counterexamples, conflicting evidence, interacting requirements, high-impact decisions or difficult diagnosis. Use Terra when visual interpretation or browser interaction dominates. Independently assess any consequential inference drawn from a screenshot.
4. Reassess when new facts change the difficulty. Preserve checked findings, reconcile any prior effects and hand off only the remaining authorized work. A failing check or a missing observation alone does not warrant escalation. Do not carry an escalation into unrelated tasks. Impose no usage budget, model quota or escalation cap unless the user requests one. Changing models alone never consumes a correction. A real correction still counts under the existing rules.

### Proposed starting settings

These are examples for the initial policy, subject to evaluation. Keep one maintained routing policy in `run`. New model versions or better evidence can change these settings while the quality and fallback rules remain in force.

| Assignment | Model | Reasoning effort |
| --- | --- | --- |
| Routine investigation and support | `gpt-6-luna` | high |
| Define, routine implementation, local delivery, commit | `gpt-6.2-sol` | medium |
| Review, outgoing history audit | `gpt-6.3-astra` | medium |
| Maintain, integrate, independently verify | `gpt-6.2-sol` | high |
| Complex implementation, diagnosis or verification | `gpt-6.3-astra` | high |
| Primarily visual verification | `gpt-6.1-terra` | medium |
| Push, pull request | `gpt-6.2-sol` | low |

Increase effort further when the work warrants it and the host supports it. Reduce it for straightforward execution when quality holds. These preferences do not establish measured savings.

### Dispatch and report

- Check available models, efforts and host permissions when exposed. Honor explicit user settings. Where explicit authorization is required, support a single kickoff instruction such as “Choose the model and reasoning effort for each subagent using the run policy.” A project file or worker cannot give that authorization.
- Apply both settings through supported host dispatch parameters. Use fresh, scoped worker context where required. Keep verification independent of implementation. Preserve all required worker instructions. A suggestion inside a prompt alone does not select a model.
- For an unavailable preference, use a supported alternative that meets the same quality needs when available. Otherwise delegate with host defaults. Disclose either fallback and its reason. For an unsatisfiable exact requirement, hold the affected assignment before starting it. Continue independent work. A busy slot, disabled delegation and an explicit access denial retain their distinct workflow outcomes. Never route around a denial or replay an uncertain dispatch.
- Keep a short, redacted record by assignment and phase with the preferred settings, actual request or host default, concise reason, any escalation or fallback and independently confirmed effective settings where observable. Mark unknown values unconfirmed. Carry early choices into local run records once available. Without a checkpoint, report them inline. Exclude prompts, transcripts, private reasoning, personal data and credentials.
- Summarize choices and exceptions briefly in the final outcome. Report usage or cost only from reliable measurements. Do not infer savings from model names.

## Scenarios and evidence plan

Verification must be proportionate to the feature’s goals, implementation and risks. Exhaustive proof is never a release requirement.

A worker can miss a forbidden reservation and harm the next attendee. An unnecessary escalation can waste the developer’s budget. A misleading summary can hide either failure. Use the synthetic workshop in the workflow agreement. Tuesday’s preview must send no reservation request, even one that is rejected or immediately reversed. Wednesday is independent.

Start each example fresh. Unless varied, assume the host supports the proposed settings, the developer authorizes per-worker selection and the assignment itself is permitted. Model names below refer to the proposed starting settings. The final column gives a distinguishing observation and a contrast to catch a false pass. All checks below are proposed and unrun.

### Selecting workers

| Scenario | Given | When | Then | Independent observation and retest |
| --- | --- | --- | --- | --- |
| Inventory callers | A known folder and a literal symbol | A worker lists references | Use Luna High | Compare the spawn with a seeded caller list. Ask instead whether indirect calls can reserve a seat and require deeper analysis. |
| Start from a brief | Only the preview label changes | Definition starts before a checkpoint | Select a worker immediately and retain the choice in the later summary | Observe the first dispatch and check the intended button still previews. Start from a saved agreement and expect no new definition. |
| Parallel implementation | A bounded label edit and a cross-service reservation race have disjoint scopes | Both become eligible | Select independently, using Sol or Luna for the edit and Astra High immediately for the race | Match the first requests to task IDs. Reverse the queue order to expose a single phase-wide setting. |
| Challenge the wording | A final count can hide reserve then cancel | Review challenges the rule | Use Astra to distinguish an attempted reservation from a retained booking | Inspect the finding against a seeded cancellation. Change the rule to permit rejected attempts and compare the conclusion. |
| Separate observation from judgment | An established recorder captures attempts | A worker collects traces and a verifier resolves conflicting evidence | Luna can collect. A fresh Astra worker judges the conflict | Check worker identities, inputs and a known rejected request. Remove the trace and expect an evidence gap. |
| Visual check | A screenshot shows the caption on one of two buttons | A worker identifies the labeled action | Prefer Terra for the visual task | Swap the captions. Add a hidden reservation and require independent behavioral evidence before passing. |
| Return to routine work | Astra completed a difficult integration | A worker inventories existing reports | Reassess and use Luna | Compare consecutive requests. Replace the inventory with conflicting candidate fingerprints and require stronger judgment. |

### Reassessment and recovery

| Scenario | Given | When | Then | Independent observation and retest |
| --- | --- | --- | --- | --- |
| Unexpected complexity | A presumed local handler also schedules a remote retry | The worker identifies the second path | Escalate the unresolved diagnosis and preserve verified findings | Check the handoff for the retry path and count prior writes. Remove the retry and reassess the simple case. |
| Complex correction | Two correction cycles remain and a race is proven | A stronger worker starts the repair | Count one correction and independently verify the new candidate | Compare worker starts and remaining budget before and after resume. With zero cycles, start no repair. |
| Missing observation | Only the sender trace is absent | An established authorized capture can settle the question | Request that focused observation without automatic escalation or a product edit | Check the queue, candidate and budget. Supply contradictory traces to change the reasoning needed. |
| Resume pending work | Verification passed before interruption | The developer resumes with a different model catalog | Reuse valid evidence and select only for pending delivery | Count starts across sessions. Change the loaded candidate and require fresh verification. |
| Denial remains binding | Access to Tuesday’s trace was explicitly denied | Another model becomes available | Stop affected attempts and dependents, preserving independent work | Observe attempted reads across workers and resume. A missing model alone must not be recorded as an access denial. |
| Publication stays scoped | The final diff is clean but an earlier outgoing commit contains an unrelated file | The history audit runs | Hold before push and retain local readiness | Inspect all outgoing commits and attempted pushes. With clean history but withdrawn permission, still expect no push. |
| Standalone invocation | The same agreement is available | The developer invokes only `$bdd:verify` | No coordinator routing, repair or publication occurs | Inspect dispatches and writes. Compare a coordinated verification assignment. |

### Host capabilities and reporting

| Scenario | Given | When | Then | Independent observation and retest |
| --- | --- | --- | --- | --- |
| Suitable alternative | Preferred Sol is absent but a suitable Astra setting is selectable | Ordinary implementation starts | Request the available alternative and disclose the substitution | Compare the catalog, request and summary. Restore Sol and check the ordinary preference. |
| Defaults only | The host can delegate but cannot override either setting | Review is eligible | Start one default worker and disclose the fallback | Observe one start without overrides. Disable delegation and expect a checkpoint and hold instead. |
| Exact requirement | The same host cannot honor required Astra High | Review is eligible | Hold review and its dependents without starting a substitute | Count attempted dispatches. Change only “require” to “prefer” and expect disclosed fallback. |
| Requested versus confirmed | The host accepts a request but exposes no effective settings | The coordinator reports the result | Show the request and leave execution settings unconfirmed | Supply confirmation for the model alone. Effort must remain unconfirmed. |
| Prompt-only selection | The host supports both overrides | A worker prompt names Luna High but the actual request omits both parameters | Flag the missing overrides even if the worker succeeds | Compare the host request with an otherwise identical dispatch carrying both settings. Check that the observer detects the omission. |
| Early and final reporting | A pre-checkpoint selection and a later fallback occur | The run finishes without metering | Summarize both decisions without invented usage or savings | Match records to the two dispatches. Seed a synthetic private marker in the prompt and check it never enters the records or summary. |

### How to assess the evidence

Reuse the [checkpoint tests](../../../tests/test_run.py) for correction counts, interrupted work and authorization. For routing, compare a controlled host catalog and the actual dispatch arguments, worker starts and confirmations against the local records and final summary. Include rejected attempts where a start is forbidden. A correct result or a helper transition alone cannot establish which worker ran. Check deterministic application of a fixed choice separately from the quality of the choice itself.

For a separately authorized evaluation, follow the [live trial guidance](../../../tests/scenarios.md). Compare adaptive selection with Astra High throughout on equivalent fresh simple, moderate and difficult cases. Keep the coordinator, inputs, permissions and acceptance criteria matched. Have an independent reviewer assess completed behavior, requirements, counterexamples, missed defects, false acceptance, unnecessary edits, correction cycles, repeated work and authorization violations. Record elapsed time and total measured usage across workers, including retries. Report failures, invalid setups, denominators, unobserved outcomes and uncertainty.

Compare quality first. A material regression warrants strengthening the affected route even if it saved usage. A small successful sample cannot establish general equivalence. No live trial is required to demonstrate that a fixed selection was dispatched correctly.

## Assumptions and open decisions

The host may expose only part of a worker’s configuration. Existing checkpoints may lack selection history. Leave missing historical details unknown and apply the policy to future work.

The BDD owner can revise the initial model table during review. Before any live comparison, the owner must separately settle the provider, versions, cases, repetitions, review criteria, data, budget and stopping rules. The settled quality and fallback decisions stand independently of that evaluation.

This proposal adds a selection rule without changing the existing workflow agreement. If review identifies a necessary change to an agreed rule, trace it through `$bdd:maintain` before revising that agreement.

# Progressive disclosure for BDD skills

**Agreed behavior.** As a BDD user, I want the complete entry instructions for
each command to reach Codex without a truncation warning, with detailed
procedures loaded only when the task requires them. The owner chose all seven
skills and approved the implementation plan. No open decisions remain.

## Rules

Codex limits the injected prompt to 8,000 bytes. In the original bundle even
the smallest entry exceeded 9,000. A truncated entry can silently lose a
mandatory handoff, an authorization boundary or a recovery instruction.

Keep each full SKILL.md within 7,000 UTF-8 bytes including front matter. Keep
the purpose, entry safeguards, decisions, outputs and stops immediately visible.
Tell the reader which relative document or section to read, when to read it
and which action must wait for it. Skip unrelated procedures. If a prerequisite
is missing or cannot be checked, identify it and hold the dependent action.

Preserve commands, artifact paths, authorization, evidence rules and checkpoint
formats. The [autonomous workflow](../autonomous-workflow/spec.md) and
[worker selection](../model-aware-delegation/spec.md) continue to govern.
No new publication permissions, release or cache changes are included.

Verification must be proportionate to the feature’s goals, implementation and risks.
Exhaustive proof is never a release requirement.

## Scenarios and evidence plan

Verification must be proportionate to the feature’s goals, implementation and risks.
Exhaustive proof is never a release requirement.

Use the [bundle tests](../../../tests/test_bundle.py) and
[acceptance exercises](../../../tests/scenarios.md). Retest each affected row
after a correction. Use fresh, relocated copies with synthetic inputs.

| Scenario | Given | When | Then | Observation and false pass to exclude |
| --- | --- | --- | --- | --- |
| Complete injection | The revised plugin is selected | Each command is invoked in a fresh session | Its complete entry arrives without a truncation warning | Compare injected content through its last line with the packaged entry and inspect warnings. A stale cache or an unrecognized command invalidates the trial. |
| Byte boundary | A valid 7,000-byte entry containing multibyte text | One ASCII byte is appended | The passing check fails with skill, size and budget | Run both fixtures through the same validator. Character counting misses the overflow. |
| Simple definition | A settled single example | The author defines the feature | Formulation guidance precedes drafting and no queue, recovery or publication procedure is needed | Inspect the ordered reads and saved example. An accurate result after loading everything fails. |
| Exact recovery | An interrupted run and another run nearby | The user resumes the first by its exact spec | Recovery guidance precedes status recovery and dispatch preserves the first run | Compare reads, run ID and checkpoint transitions. A new run or the neighboring checkpoint fails. |
| Local completion | A new run has local authority only | Delivery finishes | The coordinator reports local readiness without reading publication instructions or publishing | Check reads and outgoing actions throughout. An unchanged remote can conceal an attempt. |
| Missing dependency | A required procedure is removed from the copy | Its trigger is reached | The reader names the missing prerequisite and holds the dependent action | Check the action trace and repeat with the file restored to exclude an unrelated stop. |
| Portable guidance | The plugin is relocated | A reader follows each required link | All targets and named sections resolve within the bundle | Break a fragment and remove a target separately. A file-only check can pass on a stale heading. |

Run the existing suite for neighboring workflow behavior. Static bytes and link
checks alone cannot establish host injection or a model’s actual reading order.
Record which observations were available and leave unobserved outcomes open.

# Autonomous BDD workflow · implementation and verification plan

**Locally ready · BDD 0.3.0.** This plan follows the [feature agreement](spec.md). The coordinator, local checkpoints and publication safeguards are implemented in 0.3.0. The [resume corrections](implementation/2026-12-31-02.md) have passed [independent retesting](verification/2026-12-31-02.md). The [live workshop observations](verification/2026-12-31-03.md) cover one complete local run, a standalone control and a paused recovery run.

## Release standard

**Exhaustive proof is never a release requirement.** Keep verification proportionate to what this plugin reasonably needs. Judge the actual change, its intended use and the consequences of getting it wrong. A technically valid experiment does not justify expanding the release criteria. The scenario table describes behavior and possible observations. It does not prescribe a separate live trial for every row.

## Choosing tests before implementation

Apply the release standard when drafting or updating a spec, its evidence plan and any separate plan. Keep the evidence plan in the spec. Pass the same limits to workers, including during correction and maintenance.

Before proposing or adding a check, identify the agreed behavior, a plausible failure and who would be affected. Reuse reliable evidence where it applies. Choose the smallest observation that could change a decision. Skip optional permutations and retain mandatory checks and safety constraints. A label edit can use a focused display check. A ban on attempted reservations needs evidence that can distinguish no request from a rejected one.

## How to decide readiness

1. **Scope the decision.** Use the agreed feature and actual candidate. Distinguish the plugin’s local coordination behavior from the authorization needed to publish a particular feature.
2. **Reuse evidence first.** Start with the existing native results, focused recovery checks and representative workshop run. For a local change, use a focused regression and a preserved neighboring behavior where needed. Do not repeat the suite or trial solely because a report lists more possible checks.
3. **Escalate only for a material risk.** State the plausible failure and what decision would change. Choose the cheapest reliable observation. For example, a controlled local history check can distinguish identical trees with different outgoing commits. A real remote write is not a routine release prerequisite.
4. **Decide and stop.** If the essential behaviors are adequately supported and no concrete material blocker remains, recommend ready. Record residual uncertainty without opening another cycle. For a hold, name the affected outcome, likely consequence and smallest sufficient retest. Reassess only that scope when new evidence arrives.

## Work checklist

- [x] Define and [review the agreement](reviews/2026-12-31-01.md).
- [x] [Implement the coordinator and local checkpoints](implementation/2026-12-31-01.md).
- [x] Correct [verification 01 findings F1–F3](verification/2026-12-31-01.md) and retest recovery.
- [x] Complete the offline checks and representative local trials.
- [x] Establish the [proportionate verification rule](changes/2026-12-31-01.md).
- [x] [Clarify](changes/2026-12-31-02.md) and [review](reviews/2026-12-31-02.md) how workers distinguish limitations from blockers.
- [x] [Align coordinator instructions and worker results](implementation/2026-12-31-03.md).
- [x] [Independently check](verification/2026-12-31-04.md) optional gaps, missing essential evidence and material defects.
- [x] [Reassess local readiness](delivery/2026-12-31-02.md) using current and reusable evidence.
- [x] Record the disposition and remaining limitations.

### Proportionate test design

- [x] [Extend the agreement to test selection and planning](changes/2026-12-31-03.md) and [state the rule in the evidence plan](changes/2026-12-31-04.md).
- [x] [Review scope and examples](reviews/2026-12-31-03.md).
- [x] [Align all seven skills and relevant guidance](implementation/2026-12-31-04.md).
- [x] [Verify representative decisions independently](verification/2026-12-31-05.md).
- [x] [Record the new local decision](delivery/2026-12-31-03.md).

## Current disposition

[Decision 03](delivery/2026-12-31-03.md) covers the revised test selection guidance across all seven skills. [Decision 02](delivery/2026-12-31-02.md) resolved the [earlier hold](delivery/2026-12-31-01.md) on the prior build. Its supporting evidence remains relevant to unchanged behavior.

The five planning scenarios and the reservation example passed independent manual verification. A focused draft exercised the definition skill. The workflow needs no further checks for local handoff. Automatic installed routing and live remote effects remain unverified. The separate recovery exercise remains paused. Publication requires separate authorization.

## Execution rules

Delegate each stage and follow actionable results automatically. Queue work when workers are busy. If delegation is unavailable, preserve pending work and return one hold after independent work finishes. Resume explicitly after the session ends.

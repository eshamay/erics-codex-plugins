# From a brief to a testable agreement

## Choose a contrast

“Help me find books near me at the library kiosk” could mean distance, current location or a chosen branch. Ask about a copy available only at South when the visitor selects North. A zero count, directions to South and a transfer offer lead to different rules.

Suppose the reader chooses selected-branch filtering and wants to keep All branches. An offline branch could look empty, so ask whether outages are in scope if the answer matters. In this synthetic example the reader defers outages. Record the decision and its limits without the dialogue.

When a feature reuses an existing output, distinguish a known complete managed copy, a corrupt managed copy, a valid user edit and an unmanaged destination. “Reuse and skip existing” does not authorize replacing an existing file. A shorter file alone does not show corruption or ownership. Unless a settled rule supports replacement, preserve ambiguous data and surface a conflict; keep independent work moving. Show how an explicitly authorized repair applies only to its stated target and scope. Do not prescribe a storage format or ask about outputs that do not exist yet.

## Example agreement

### Find a copy at my branch — draft

As a visitor, I want to choose a branch so I can find a book on its shelves. Anyone can search the kiosk. Reservations are outside this feature.

**Agreed scope.** With both branches online and the catalog current, show only matching copies at the selected branch. Keep All branches available. Each result identifies a title, branch and shelf. The catalog owner still needs to decide how to represent an offline branch. No offline outcome is agreed.

**Release standard.** Verification must be proportionate to the feature’s goals, implementation and risks. Exhaustive proof is never a release requirement.

```gherkin
Feature: Find books by branch
  Scenario: Find the local copy
    Given the catalog contains only Tides at North N17 and Tides at South S94
    When a visitor searches the kiosk for Tides with North selected
    Then the kiosk shows exactly one result, Tides at North N17

  Scenario: No local copy
    Given the catalog contains only Dunes at North N17 and Tides at South S94
    When a visitor searches the kiosk for Tides with North selected
    Then the kiosk shows zero results

  Scenario: Search all branches
    Given the catalog contains only Tides at North N17 and Tides at South S94
    When a visitor searches the kiosk for Tides with All branches selected
    Then the kiosk shows Tides at North N17 and Tides at South S94 once each and no other results
```

#### Evidence plan

Verification must be proportionate to the feature’s goals, implementation and risks. Exhaustive proof is never a release requirement. A wrong branch could send a visitor to the wrong shelf. Reuse current results that distinguish the selected branch and preserve All branches. Use the manual checks below for remaining gaps.

For each needed check, start independently on the candidate. Record kiosk and catalog versions. Load a fresh isolated catalog using the listed rows and check the rows in the catalog editor. Start an empty visitor session, select the stated option, enter the title and submit. Confirm the selected option remains visible. When the search completes, compare the displayed rows against the seed data.

| Scenario | Inspect on screen | A weaker check could miss |
| --- | --- | --- |
| Find the local copy | One row with all three North values | The same title at South |
| No local copy | Completed search with zero rows | A blank screen during loading |
| Search all branches | Both distinct triples, each once | Two copies of the North row |

If the kiosk might always default to North and existing checks would miss it, select South in the first setup. Only South S94 should appear. The North assertion must fail. Record the first difference or inability to observe completion. Compare the public catalog response if needed to locate the mismatch. A correct response leaves kiosk selection and rendering unchecked. Close the session and discard only its test catalog even on failure.

## Adapt the evidence plan

Keep the plan in the specification. Carry the release standard above into both sections and any optional separate plan you create or update. Preserve mandatory project checks, essential acceptance criteria, safety and authorization limits.

Use independent scenarios with minimal setup. Keep proposals, commands and diagnostics outside the promises. Give exact native test paths and case names where available. Link any authoritative `.feature` directly. Track discovery, bindings and execution separately. Treat unbound examples as manual and unrun checks as proposed. Keep new dedicated scenarios and bindings under the feature’s `checks/` when later authorized. If the runner cannot discover them there, propose an ordinary native test or manual steps.

**Effects.** Distinguish product permissions from the coding agent’s authority. Check current approval for the exact target and scope. One reliable synthetic trace can distinguish a proposal, attempt, response, durable change and user-facing claim. Cover the relevant effects and protected neighbors, including rejected or reversed attempts even after a failure. For a dispatch ban, observe the sender throughout the action. Use a known attempt if recorder coverage is uncertain. After a lost reply, look for a durable receipt tied to the request. Leave the outcome unknown without reliable evidence. Specify retries only when authorized and safe under the service contract.

**Model decisions.** Define acceptable alternatives, abstention and prohibited actions in advance. Separate deterministic enforcement of a fixed proposal from variable judgments. Propose trials only if separately authorized and variability could change the decision. Start each trial fresh. One trial supports only that occasion. For broader reliability claims, choose held-out cases or independent human judgment as the risk warrants. Report failures, prohibited actions, invalid attempts, denominators and uncertainty.

## Plan observations

Trace the agreed starting action to the visible result. For each indispensable external step, name the step, what independent evidence would cross it and what claim would remain unsupported without it. Surface feasibility assumptions early. Ask for a representative input and authority only when needed to resolve a material decision and no adequate evidence is available. Require the acceptance owner to agree to any narrower journey.

Before proposing checks, identify the agreed outcome, who could be harmed and how. Reuse current coverage. Choose the smallest useful observation. Skip discretionary checks if neither result would change implementation or release. For a label change, check the caption on the intended button and preserve its action. Skip unrelated load and integration tests. Preserve mandatory project checks, essential acceptance criteria, safety and authorization limits.

# From a brief to a testable agreement

## Choose a contrast

“Help me find books near me at the library kiosk” could mean distance, current location or a chosen branch. Ask about a copy available only at South when the visitor selects North. A zero count, directions to South and a transfer offer lead to different rules.

Suppose the reader chooses selected-branch filtering and wants to keep All branches. An offline branch could look empty, so ask whether outages are in scope if the answer matters. In this synthetic example the reader defers outages. Record the decision and its limits without the dialogue.

## Example agreement

### Find a copy at my branch — draft

As a visitor, I want to choose a branch so I can find a book on its shelves. Anyone can search the kiosk. Reservations are outside this feature.

**Agreed scope.** With both branches online and the catalog current, show only matching copies at the selected branch. Keep All branches available. Each result identifies a title, branch and shelf. The catalog owner still needs to decide how to represent an offline branch. No offline outcome is agreed.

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

#### Proposed manual checks

Run each scenario independently on the current kiosk and again on the candidate. Record kiosk and catalog versions. Load a fresh isolated catalog using the listed rows and check the rows in the catalog editor. Start an empty visitor session, select the stated option, enter the title and submit. Confirm the selected option remains visible. When the search completes, compare the displayed rows against the seed data.

| Scenario | Inspect on screen | A weaker check could miss |
| --- | --- | --- |
| Find the local copy | One row with all three North values | The same title at South |
| No local copy | Completed search with zero rows | A blank screen during loading |
| Search all branches | Both distinct triples, each once | Two copies of the North row |

As a control, select South in the first setup. Only South S94 should appear. The North assertion must fail. Record the first difference or inability to observe completion. Compare the public catalog response if needed to locate the mismatch. A correct response leaves kiosk selection and rendering unchecked. Close the session and discard only its test catalog even on failure.

## Adapt the evidence plan

Use independent scenarios with minimal setup. Keep proposals, commands and diagnostics outside the promises. Give exact native test paths and case names where available. Link any authoritative `.feature` directly. Track discovery, bindings and execution separately. Treat unbound examples as manual and unrun checks as proposed. Keep new dedicated scenarios and bindings under the feature’s `checks/` when later authorized. If the runner cannot discover them there, propose an ordinary native test or manual steps.

**Effects.** Distinguish product permissions from the coding agent’s authority. Plan separate observations for proposal, current approval for this target and scope, attempts, response, durable change and user-facing claim. Use synthetic traces. Compare protected neighbors before and after, and include rejected or reversed attempts even after a failure. Check the observer on a known attempt. After a lost reply, look for a durable receipt tied to the request. Leave the outcome unknown without reliable evidence. Specify retries only when authorized and safe under the service contract.

**Model decisions.** Define acceptable alternatives, abstention and prohibited actions in advance. Separate deterministic enforcement of a fixed proposal from variable judgments. A single success establishes no reliability rate. For separately authorized trials, plan fresh state, held-out cases, independent human judgment and reporting of failures, invalid attempts, denominators and uncertainty.

# Writing a testable agreement

## Annotated template

Use the parts that help a reader judge the feature. Plain Markdown and readable Gherkin carry the agreement across sessions. Keep the project's terms and runner. No specific headings, identifiers or new tools are required.

### [Feature title] — [draft, agreed scope or blocked decision]

**Situation.** Describe the actor, place, starting state and trigger. Give the actual symptom and source if known. In one sentence explain what would prove success and what weaker signal could mislead.

**Story.** As a [role], I want [observable change] so I can [achieve a goal]. Define actors, authority and ambiguous words. State the scope, exclusions and behavior to preserve.

**Example map.** Start with one concrete case. Each additional row should expose a plausible mistake.

| Rule | Fact changed | Example | Expected observation | What could falsely pass | Decision needed / owner |
| --- | --- | --- | --- | --- | --- |
| [promise] | [one difference] | [specific data and action] | [what the actor sees] | [weaker check] | [who decides what] |

**Scenarios.** Give the primary example first. Repeat prerequisites so any scenario can run alone. Move only genuinely shared facts into a Background. Use Rule to group examples of the same promise and Scenario Outline for meaningful data variations.

```gherkin
Feature: [user capability]
  Scenario: [one outcome in context]
    Given [minimal distinguishing state and authority]
    When [actor triggers the event]
    Then [observer sees a specific value on a named surface]
    And [protected state, count or absence of attempts when material]
```

Keep decisions out of Given. Show intermediate Then checkpoints before the next action when order matters. Assert meaningful content, target and counts without prescribing internal calls or an exact conversation.

**Decisions.** Separate assumptions bounding these scenarios from unanswered questions. Name affected examples and owners. On revision put the current rules first. Record which rule changed, which example now differs and which close example should still pass unchanged.

**Evidence plan.** For each critical Then fill in a row. Choose the cheapest level that can actually distinguish the alternatives. Derive expected values from the fixture or an independent source.

| Rule / Then | Stimulus | Distinguishing setup | Level and independent observer | Pass condition | Blind spot |
| --- | --- | --- | --- | --- | --- |
| [promise] | [event] | [distractor or prior state] | [where to check] | [measurable outcome] | [what this misses] |

**Baseline and retest.** Give locations, prerequisites and versions, fresh state, actions, ordered observations, first divergence to capture and cleanup even on failure. Repeat against the candidate. Include a negative control that would catch a credible false success. Bypass one layer at a time and say what a pass still leaves untested. Keep diagnostics and setup outside the promises. Mark unrun commands as proposed and explain any execution assumptions.

## Worked example from a feature prompt

```text
$bdd:feature-spec Add a way to find books near me at the library kiosk.
```

**Illustrative interview.** The following exchange is invented.

> **Agent** — You're at North. The only copy of *Tides* is at South. Should the kiosk show South as the nearest option or say there are no copies at North?
>
> **Reader** — I want to pick a branch. If I pick North, show only books I can find there. Keep the all-branches option too.
>
> **Agent** — If North has no connection, would zero results still be accurate?
>
> **Reader** — Leave outages for the catalog owner. Assume the branches are online for now.

The first answer makes the selected branch decisive. The second limits the scope of the zero-results scenario. The saved file below stands alone.

### Find a copy at my branch — draft

A visitor at North searches the public kiosk for *Tides*. South has a copy too. Seeing only the North shelf code would direct the visitor to the right aisle, while a result titled *Tides* could send them across town.

As a visitor I want to limit results to my branch so I can find a copy here. Anyone can search. A result is one copy with its branch and shelf code. Keep the existing **All branches** search. Reservations are out of scope.

| Rule | Fact changed | Example | Expected on kiosk | Misleading check |
| --- | --- | --- | --- | --- |
| Match branch | Baseline | Tides at North and South, select North | Only North N17 | Title present |
| Exclude other branches | North copy has a different title | Same search | Zero results | Search completed |
| Preserve all branches | Select All branches | Original two copies | Both codes, once each | Count alone |

```gherkin
Feature: Find books by branch
  Scenario: Find the local copy
    Given the public catalog contains only Tides at North N17 and Tides at South S94
    When a visitor searches the kiosk for Tides with North selected
    Then the kiosk shows exactly one result, Tides at North N17

  Scenario: No local copy
    Given the public catalog contains only Dunes at North N17 and Tides at South S94
    When a visitor searches the kiosk for Tides with North selected
    Then the kiosk shows zero results

  Scenario: Search all branches
    Given the public catalog contains only Tides at North N17 and Tides at South S94
    When a visitor searches the kiosk for Tides with All branches selected
    Then the kiosk shows exactly two results, Tides at North N17 and Tides at South S94
```

Assume both branches are online and the catalog is current. The catalog owner still needs to decide how to indicate an offline branch. That decision affects only future offline examples.

#### Proposed checks for this synthetic kiosk

| Then | Stimulus and fixture | Observer and level | Pass | What remains |
| --- | --- | --- | --- | --- |
| Local copy | Query Tides, North, both copies | Read public search response in a service test | Exactly Tides North N17 | Kiosk selection and display |
| No local copy | Same query, change North title to Dunes | Read public search response in a service test | Empty list | Stale rows on screen |
| Both copies | Query Tides, All branches, both copies | Read public search response in a service test | Both expected title, branch and shelf triples, once each | Kiosk selection and display |
| All three visible outcomes | Submit each scenario through the kiosk | Visitor reads the settled results screen | Each exact Then above | Offline behavior |

1. In an isolated test catalog use fixture format v1 with title, branch and shelf columns. Record the kiosk and service build IDs on the test station. Run first with the current pair, then the candidate pair. Record fixture and versions with each result.
2. For each scenario load its two rows via the test catalog editor. Check the saved rows there. Start a fresh visitor session on the station, confirm the test catalog and an empty search box, select the stated branch option, enter Tides and press Search.
3. Confirm the selected option, wait up to five seconds for the kiosk's result count to appear, then compare every visible row and the count with the scenario. Capture the first differing checkpoint and actual screen. Record a timeout separately.
4. As a separate control, repeat the first setup with South selected. Expect only South S94. The North result check must fail even though the title matches.
5. If the screen differs, submit the same query directly to the test service. A correct response leaves the kiosk request and rendering unchecked. If the response differs, read the two records directly from the catalog. Correct records establish the seed data alone and leave search and display open.
6. After each run and any diagnostics, close the session and discard only its test catalog, including on failure.

## Additional evidence when relevant

**Effects and authority.** Distinguish the product's rights from the coding agent's permissions. Specify separate observations for proposal, fresh approval for this target and scope, dispatch attempts, service response, durable change and user-facing claim. Seed protected records. Compare full independent before and after snapshots and request history, including rejected attempts and changes later reversed. Collect these even after an early failure. For a lost reply check reliable receipts before considering another mutation. Leave an unknown outcome explicit. Permit bounded retries only with safe contract semantics and authority. Check fakes against the provider contract where feasible.

**Model judgment.** Test deterministic enforcement with fixed proposals first. For variable decisions, define acceptable alternatives, abstention, hard failures and an evidence rubric in advance. Calibrate against independent human judgments. Keep answers outside the inputs and hold out entire case families. Plan authorized, isolated trials with fresh state, comparable versions and equal budgets. Retain failures and report counts, denominators, invalid trials and uncertainty. Report prohibited actions separately regardless of average score. A single demonstration cannot establish reliability.

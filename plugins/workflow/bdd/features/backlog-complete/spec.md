# Complete a backlog item

Agreed under the approved Workflow plan. As a developer, I want to complete one item so I can find the original under Completed later.

## Rules and scope

Use [item lookup](../backlog-read/spec.md) and the [metadata contract](../backlog-write/spec.md). Move the page beneath the configured Completed child and set state to completed. Preserve its URL, title, creation time, ID, children and body. Update the modification time once on change. Report the verified link. Completion records the developer’s decision. Executing the work described in the note is outside scope.

Assumptions and open decisions — An explicit request can reclassify a filed item. If a legacy creation time is unavailable, record it as unknown. Resolve ambiguities with the developer. No outstanding release decision.

## Examples

~~~gherkin
Scenario: File an identified item
  Given Backlog contains 03a4bb91 in state in-progress and a similar sibling
  When I invoke $workflow:backlog-complete 03a4bb91
  Then that same page is under Completed in state completed with a current updated time
  And I receive its link and the sibling is intact

Scenario: Legacy active item
  Given a direct backlog note with no header
  When I complete it by URL
  Then the original gains metadata and appears under Completed with its body intact

Scenario: Repeat the request
  Given the page is already completed under Completed
  When I repeat the request
  Then I receive the same link without any write

Scenario: Ambiguous title
  Given two items named CSV export
  When I request backlog-complete by that title
  Then I must choose an item before either changes

Scenario: Move succeeds and metadata update fails
  Given the page moves but the header cannot be saved
  When the result is checked
  Then I learn the actual location and outstanding state change
  And a later authorized retry finishes only the missing step
~~~

**Release standard.** Verification must be proportionate to the feature’s goals, implementation and risks. Exhaustive proof is never a release requirement.

## Evidence plan

Verification must be proportionate to the feature’s goals, implementation and risks. Exhaustive proof is never a release requirement.

Exercise the named skill on disposable Notion pages. The backlog owner must agree to a narrower journey. A simulated response alone cannot establish the persisted result.

- Snapshot page and sibling IDs, bodies, children and timestamps. Follow the original link and independently list both parents after the command. A copy or a state-only edit can look successful. Compare all fields and repeat with a legacy active note.
- Compare mutation calls and timestamps on replay and on ambiguous input. A correct reply can hide unnecessary edits. Retest by selecting one URL.
- Interrupt the header update after the move. Inspect location and stale state independently. A successful move alone cannot prove completion. Restore writes, retry and check exactly one original with the intended header.

# Capture a backlog item

Agreed under the approved Workflow plan. As a developer, I want to say “backlog this” and get a durable link so I can resume the idea in a fresh session.

## Rules and scope

Use the configured private backlog page. Create one ordinary direct child per requested idea in order. A capture request authorizes writing the brief only. Keep existing notes, children and access intact.

Use a verb-led title and a leading YAML block with a unique eight-character lowercase hexadecimal id, UTC created and updated timestamps and state new. Preserve identity and creation time across transitions. Other valid states are in-progress, completed and archived.

Explain who needs what and why in the developer’s language. Include concrete behavior and a next step. Scale detail to the input. Preserve decisions, dependencies, evidence and open questions when present. Label assumptions and omit secrets, raw conversation and unrelated context.

Assumptions and open decisions — The owner supplies the parent privately. Default to a single coherent note. Clarify uncertain overlap or missing source material with the developer. No outstanding release decision.

## Examples

~~~gherkin
Scenario: One sentence becomes a usable note
  Given a backlog with a reminder bullet and no export idea
  When I invoke $workflow:backlog-write Let reviewers export a selection as CSV
  Then the returned URL opens one new direct child with fresh metadata
  And the brief identifies reviewers, the CSV outcome and a first step

Scenario: Preserve the plan
  Given repeated notes on CSV with a decided size limit, an open encoding question and a test secret
  When I ask to backlog the plan
  Then one brief preserves the limit and uncertainty and omits the secret and repetition

Scenario: Lost creation response
  Given the CSV page was saved but its reply was lost
  When I retry the same capture
  Then I get the original link and there is one CSV page

Scenario: Similar title with uncertain overlap
  Given the CSV proposal already exists
  When I ask to capture an ambiguous variation of it
  Then I am asked to distinguish the ideas before any write

Scenario: Missing destination
  Given the configured parent cannot be verified
  When I capture the CSV idea
  Then I get a draft and the blocker with no page created elsewhere
~~~

**Release standard.** Verification must be proportionate to the feature’s goals, implementation and risks. Exhaustive proof is never a release requirement.

## Evidence plan

Verification must be proportionate to the feature’s goals, implementation and risks. Exhaustive proof is never a release requirement.

Exercise the named skill on disposable Notion pages. The backlog owner must agree to a narrower journey. A simulated response alone cannot establish the persisted result.

- Compare the parent’s child IDs and reminder before and after capture. Open the returned URL separately and inspect title, metadata and text. A plausible draft can hide a wrong parent or missing content. Repeat with messy notes and check the sentinel secret is absent.
- Interrupt the reply after creation. Compare the original ID and count after retry, then vary only the intent. A matching title can mask a second page or an unwanted merge. Check the original body and mutation trace.
- Substitute an unavailable parent and inspect the draft and absence of create calls. Restore access and repeat to distinguish a safe stop from a broken writer.

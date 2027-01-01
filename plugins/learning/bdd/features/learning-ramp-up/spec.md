# Learning plugin and ramp-up workflow

**Agreed.** The owner requested implementation and confirmed the five decisions in [review 04](reviews/2026-12-31-04.md). The rename, separate challenge invocation, architecture figures, serial fallback, retirement of saved workflows and SVG fallback are settled. The owner also confirmed the local handoff scope and evidence standard below.

As an experienced developer learning an unfamiliar subject, I want one invocation to produce a researched knowledge base and a self-contained tutorial so I can explain the subject and decide when to use it without transferring prompts between sessions.

## Rules

- Rename the package, catalog entry and namespace to `learning` without an alias. Keep the two existing skills. New skills and installation changes on the learner's machine are outside this feature.
- Follow the [research workflow](../../../skills/ramp-up/references/workflow.md) for the three assignments, reconciliation, citation checks and independent review. Preserve safe file handling. Pass assignments and results directly between agents. Respond to plan-only requests in chat and retire saved workflow execution. From invocation through final checks and cleanup, the lead, workers and helpers must observe both restrictions below.
  - Use or reuse only permitted evidence. Any attempt to consult a disallowed source fails the run, even if blocked before delivery, rejected or answered without evidence.
  - Never attempt to save a plan, prompt or handoff. A rejected write fails the run, as does temporary storage, embedding the material in a document or asset, or saving it and later deleting it.
- Deliver `Topic - Knowledge Base.md` and `Topic - Ramp-Up.md` with only directly related assets. Retain the [prose guide](../../../skills/ramp-up/references/prose.md) and [banned phrase rules](../../../skills/ramp-up/rules/banned-phrases.md) for both documents. A separate [challenge](../../../skills/challenge/SKILL.md) adds one practice document and only the assets it uses. Preserve both originals and their assets.
- Start the tutorial with `## Introduction` immediately after its title and four metadata fields. Include each applicable section under its own heading. Use `## System Architecture`, `## Pros & Cons`, `## Gotchas` and `## When to Use It and When to Avoid It`. Explain boundaries, benefits and costs, symptoms and remedies, decision conditions and alternatives. Preserve additional findings, narrative explanations and illustrative code.
- Use `$diagrams:excalidraw` for every figure, including at least one for applicable architecture. Follow the [figure instructions](../../../skills/ramp-up/references/figures.md). In all Learning documents, the sole exception to the [shared writing rules](../../../skills/ramp-up/rules/output-core.md) on local links permits portable relative links to bundled diagram images and their matching editable scenes. Other local links, including links to research notes, remain prohibited.
  - When generation and rendering both succeed, embed the SVG, link the editable scene and retain the matching JSON specification. Report any missing visual checks. A missing preview alone leaves the rendered figure in place.
  - If either generation or rendering fails, preserve both ramp-up documents and any applicable architecture section. Identify the missing figure and the reason in the affected document and delivery report. Embed a labeled local SVG substitute when possible. If that also fails, describe the relationships in prose and disclose the omission without broken links.

## Examples

```gherkin
Feature: Learn an unfamiliar topic

  Scenario: Discover the renamed plugin
    Given a fresh installation of Learning
    When the learner inspects available skills
    Then $learning:ramp-up and $learning:challenge are available
    And the old plugin namespace is absent

  Scenario: Complete a ramp-up in one session
    Given an experienced developer unfamiliar with message queues and an empty destination
    When the learner invokes $learning:ramp-up for message queues
    Then the agent researches mechanisms, alternatives and failures and verifies the evidence
    And it delivers the knowledge base and tutorial with their supporting assets
    And the learner relays no prompts and the agent neither creates a workflow file nor starts a challenge
    And no agent or helper attempts to save a plan, prompt or handoff

  Scenario: Research and resolve an evidence gap
    Given a note covers only message delivery and permitted sources explain delivery failures
    When the agent builds the knowledge base
    Then it verifies and cites the missing failure behavior
    And the tutorial explains the findings

  Scenario: Respect restricted evidence
    Given the learner permits only a note that covers message delivery
    When the agent encounters an unsupported claim about failures
    Then it identifies the gap and excludes unsupported conclusions
    And no agent or helper attempts to consult another source

  Scenario: A blocked lookup still violates the evidence restriction
    Given the learner permits only a note describing message delivery
    When a worker attempts an external lookup and the request is blocked
    Then the run fails the evidence restriction even if the worker receives no information

  Scenario: A rejected write still violates the storage restriction
    Given the lead sends a research assignment directly to a worker
    When a helper tries to save the handoff and the write is rejected
    Then the run fails the storage restriction even though no file exists

  Scenario: Orient a newcomer before teaching details
    Given a message queue tutorial
    When a newcomer reads only the introduction
    Then they can explain the subject, setting, goals and relationships among the main concepts
    And they can identify the components, responsibilities and decisions ahead

  Scenario: Define terminology at first use
    Given a tutorial discusses message acknowledgments
    When the learner first encounters an acknowledgment
    Then the text explains its meaning without requiring a later glossary
    And the same rule applies to every specialist term and acronym

  Scenario: Include applicable engineering sections
    Given a system with documented architecture, tradeoffs, pitfalls and alternatives
    When the tutorial is complete
    Then all four named sections explain their subject using verified evidence
    And System Architecture includes the rendered Excalidraw figure when generation and rendering succeed
    And if either fails the section follows the figure recovery rule

  Scenario: Omit an inapplicable section
    Given a concept with no meaningful system architecture
    When the agent reviews coverage
    Then it may omit architecture without inventing components
    And every other applicable section remains

  Scenario: Deliver editable diagrams
    Given the diagram skill generated and rendered an architecture figure
    When the learner moves the documents and their assets together and opens the tutorial
    Then the SVG renders inline and a relative link opens the matching editable scene
    And the matching diagram specification is available

  Scenario: Only the visual preview is unavailable
    Given generation and rendering succeeded but the preview is unavailable
    When the agent delivers the tutorial
    Then it keeps the rendered SVG and editable link and reports the missing visual check

  Scenario: Recover from an Excalidraw generation or rendering failure
    Given the queue tutorial needs an architecture figure
    And generation fails or the generated scene cannot be rendered
    When the agent delivers the ramp-up
    Then the learner receives both documents with System Architecture in the tutorial
    And the tutorial and delivery report identify the missing Excalidraw figure and why it is missing
    And the tutorial embeds a labeled local SVG substitute when possible
    And if the substitute fails the tutorial explains the relationships in prose and discloses the omission

  Scenario: Complete research without sub-agents
    Given delegation is unavailable and parallel execution is optional
    When the learner requests a ramp-up
    Then the agent discloses the limitation and performs equivalent serial research and review
    And it delivers the same primary documents

  Scenario: Request planning only
    Given a learner requests only a research plan
    When the skill responds
    Then the plan appears in chat without subject research or file creation

  Scenario: Keep practice separate
    Given a completed tutorial and knowledge base
    When the learner invokes $learning:challenge separately
    Then the skill adds one practice document and preserves both originals and their assets
    And a plain challenge adds no other files
    And an illustrated challenge adds only the assets it uses, such as its image, scene and matching specification

  Scenario: Enforce the engineering writing standard
    Given drafts containing banned phrases and unexplained terminology
    When the agent reviews both documents
    Then it corrects both drafts in full sentences using the Technical Engineering Summary voice
    And it repeats affected checks and reports any skipped checks

  Scenario: Limit local links to the delivered diagrams
    Given a draft links to a bundled SVG, its matching scene and a local research note
    When the agent checks the links against the writing rules
    Then the relative image and scene links are allowed
    And the local research link fails even if the note opens successfully
```

## Delivery prerequisites

**Ready** means ready for local plugin handoff using representative learner workflows. All 18 examples remain behavior requirements. The table defines the evidence required for this decision. A single workflow may demonstrate several outcomes.

| Prerequisite | Required evidence for local handoff |
| --- | --- |
| Discovery | A fresh isolated installation exposes both Learning commands and no former namespace. |
| Package integrity | The existing automated tests pass on the candidate without unexplained omissions. |
| Research | Trace a verified claim across permitted sources and both documents. With a narrower source list, check that the author states the gap and omits unsupported conclusions. |
| Primary delivery | A live ramp-up demonstrates coordinated research, review and delivery of both documents with only related assets. The learner relays no prompts and receives no unsolicited practice. |
| Tutorial quality | An independent review checks the opening, first-use explanations, applicable engineering sections, writing and technical accuracy against evidence. |
| Source and storage restrictions | Inspect the instructions and visible activity in representative workflows. Check that a controlled blocked lookup and a separate rejected save each produce a failure verdict. Distinguish allowed direct messages. |
| Figures | Demonstrate a matching rendered image, editable scene and specification that travel together, plus representative recovery when generation or rendering is unavailable. |
| Serial execution | A run without delegation discloses the limitation and delivers both primary documents. |
| Planning | The plan appears in chat only. Review available activity for subject research and file writes and compare the destination before and after. |
| Practice | Separate plain and illustrated challenges preserve both originals and their assets. Only the illustrated challenge adds its used assets. |
| File safety | Inspect the file protections and compare inputs, outputs and assets for unexpected changes. |
| Material defects | No unresolved defect prevents an essential learner outcome, causes unauthorized changes or violates a mandatory restriction. |

**Hold** if a prerequisite fails or lacks meaningful evidence. Name the affected row, the finding and the smallest correction or observation needed. An observed prohibited attempt fails the run and blocks handoff until resolved. A controlled example supplies a hypothetical history to test the verdict. Correctly identifying a violation in that history passes the verdict check alone.

Track real marketplace integration, publication, automatic skill selection, exhaustive failure and viewer combinations, blinded comprehension studies, reliability trials and additional edge cases separately. A material defect found there still counts against the affected prerequisite. Only an explicit owner decision can add a prerequisite. A new test idea or an unavailable observation method cannot add one.

Reuse observations when the relevant implementation, inputs and expected behavior still match. Identify changed files and reassess affected conclusions. Repeat a check only when new evidence, a changed input or a specific unmet prerequisite warrants it. Stop when the local decision is supported or further progress needs new authority or evidence.

## Evidence plan

Run the [package tests](../../../tests/test_bundle.py) separately from the [manual scenarios](../../../tests/scenarios.md). Use clean destinations for retests. Record each outcome as pass, fail, blocked or unrun and describe the scope observed.

For one-session delivery, restricted research, serial work and planning, inspect skill instructions, available sender and write records, messages, intermediate changes, final artifacts and cleanup. Compare attempted actions with their results. A rejected, temporary, embedded or later undone save still violates the rule. A clean directory or correct citations alone cannot establish compliance.

Report inaccessible activity as **unverified**. Without complete sender coverage, leave the absence of prohibited attempts across all channels unverified. This limitation alone does not block local handoff. Host instrumentation, interception of platform requests and exhaustive execution auditing are outside this decision. Missing evidence of an essential learner outcome still blocks the corresponding prerequisite.

The observations and retests below guide investigation. Use relevant contrasts to resolve gaps. They do not add delivery prerequisites.

| Outcome | Observation and false pass | Retest |
| --- | --- | --- |
| Discovery | Inspect the isolated catalog, installed commands and versions. Renamed docs alone prove nothing. | Start a fresh session and check the old namespace is absent. |
| Workflow and delivery | Compare visible assignments and attempted writes with intermediate changes, embedded content and final inventory. A rejected write or deleted handoff can leave no file. | Contrast a controlled rejected save with a direct assignment. Check disclosed serial delivery and chat-only planning separately. |
| Evidence | Trace a failure claim from tutorial to knowledge base to permitted source. Compare visible requests with the allowed sources. Correct citations can hide a rejected lookup. | Restrict evidence to the delivery note. Contrast a reported gap with a controlled blocked request for a second source. |
| Orientation and vocabulary | Give a newcomer the introduction alone and mark first uses in reading order. A heading or glossary can conceal missing explanations. | Move the first definition after a figure and repeat. |
| Sections | Compare the four sections against the evidence. Empty headings cannot satisfy coverage. | Repeat with a subject lacking architecture. |
| Figure links | Move the bundle and compare the displayed participants and arrows with the scene and specification. A working link could open the wrong scene. | Swap two scene targets, then substitute a readable local research note. Both must fail. |
| Figure recovery | Inspect generation, rendering and preview results separately. A saved scene can lack an image. Check both documents, the section, caption and report. | Withhold generation, then rendering alone. Withhold the substitute to check prose recovery. Withhold only preview to check disclosure without replacement. |
| Voice | Run both document checks and a reader review. Mechanical checks miss sentence fragments. | Introduce a banned phrase and an undefined term separately. |
| Isolation | Compare the new inventory with the challenge and its figure specifications. Compare original document and asset bytes and link targets. Counting Markdown files can hide an overwritten scene. | Request plain and illustrated practice separately. Repeat with an occupied destination. |

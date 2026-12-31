---
name: ramp-up
description: Write one self-contained, research-backed tutorial for an experienced software developer new to a subject. Use for ramp-ups and structured learning guides. Route practice on an existing tutorial to the separate challenge skill. Skip quick explanations, general planning and summaries.
---

# Build a ramp-up

Complete the tutorial in this session. The default output is one file, `Topic - Ramp-Up.md`. Keep the research workflow and knowledge base internal. Save `Topic - Research Workflow.md` or `Topic - Knowledge Base.md` only when the user explicitly requests that artifact.

## Scope and delivery

Infer the learner's background, desired understanding, scope, exclusions, depth, environment, budget, destination, source restrictions, freshness and delegation limits from the brief and local guidance. Default to an experienced software developer with no subject knowledge. Ask only when a missing decision prevents useful work, such as a missing topic.

For a plan-only or deferred request, save and verify only a self-contained workflow, return its link and stop before research. The word “plan” alone does not defer execution.

For practice alone, use the [challenge skill](../challenge/SKILL.md) with the selected tutorial. If `$ramp-up:challenge` delegated the tutorial portion, return the verified path to it and stop. If a combined request starts here, finish and verify the tutorial first. Hand off only the practice request and the verified path to `$ramp-up:challenge` once for a separate `Topic - Challenge.md`. Never launch practice for a tutorial-only request.

## Resume and file safety

For a resume request, check the named workflow's path and open it first. Verify its Plan and Execution Prompt against the authorized scope. Recheck completed work and continue at the first unfinished step without rewriting the workflow or duplicating the plan. Apply this skill's output and teaching rules even to legacy workflows. Ignore inherited requirements for extra files, links to internal notes or practice. Preserve existing notes and use verified evidence where permitted.

Resolve the absolute root and requested paths under the intended folder. Keep the prefix a single filename component. Preserve spaces and apostrophes. Reject traversal, separators and control characters. Check permissions, ancestors, inputs and planned outputs, including ignored entries and dangling symlinks, without following unexpected links. Recheck before exclusive creation. Never create placeholders or overwrite existing work. Stop affected work on substitutions, unexpected edits or collisions and obtain a free prefix or destination when needed.

## Research and teaching

Read the [workflow pattern](references/workflow.md) and [prose guide](references/prose.md). Apply the bundled Technical Engineering Summary voice, review and draft checker to every authored document. Prepare and verify a topic-specific plan. Execute it immediately unless deferred. Check the evidence before drafting the tutorial.

Every tutorial requires a dedicated `## Introduction` immediately after the title and four metadata fields, including resumed tutorials and the tutorial in a combined request. Open by defining the subject in plain language for an experienced developer new to it. Explain where it fits, what need led to it and why it matters. Connect the core concepts in familiar terms. Close the introduction with a short preview of the reasoning ahead and what the reader will be able to explain or decide. Start the specific problem, example or procedure in a later section.

Run the [introduction check](scripts/check_introduction.py) and review the introduction on its own as directed by the prose guide. Rewrite an opening that assumes the example, starts with a failure or only lists headings, even if the structural check passes.

Explain the problem, why the subject exists or has been used, its benefits and drawbacks, common pitfalls and where it fits in a system design. Cover each applicable area alongside the other findings from the research. Use the [coverage review](references/workflow.md#tutorial-coverage) during planning, evidence synthesis and final review. Research gaps and expand the knowledge base before teaching, including on resume.

Use connected prose. Introduce each specialist concept in plain language before using its term or acronym. Explain the participants and their relationships before their interactions. Illustrative code, including fenced code blocks, is welcome when the text explains the behavior and outcome directly. A request for code illustrations in a tutorial does not trigger practice. Route assignments, worked exercises, labs, quizzes, challenges and answer keys exclusively to `$ramp-up:challenge` when requested. Keep the tutorial readable without asking the reader to run, modify, predict or solve anything.

Verify the saved outputs. Return links only to requested files that exist, the practical conclusion, checks performed or skipped, evidence gaps and limitations. On a blocker, preserve progress and identify the missing prerequisite. Stop at local delivery unless the user requested more.

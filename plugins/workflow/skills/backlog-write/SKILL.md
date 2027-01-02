---
name: backlog-write
description: Save an idea, rough notes or a session plan as a private Notion backlog item. Use for explicit capture requests such as “backlog this” or “save this plan for later”.
---

Read the [shared backlog rules](../../references/backlog.md) before using Notion. Resolve the configured pages and follow the rules for identity, metadata and verification.

# Capture an idea

1. Use the prompted idea, supplied notes or the relevant discussion from this session. For example, `$workflow:backlog-write Let reviewers export selected rows as CSV` needs only a short brief. For “backlog the plan we agreed on”, preserve the decisions, order and dependencies. If the referenced context is missing, ask for a summary. Capture only. Leave execution for a separate request.
2. Default to one coherent item. Split explicitly requested separate items in order. Write in the user's language, remove repetition and exclude credentials, private machine paths, raw transcripts and unrelated details. Use an action-oriented title. Start with who has the problem and what would improve. Include a concrete example and the smallest useful next step. For developed plans use headings such as Why this matters, Proposed behavior, Constraints, Acceptance checks and Open questions as appropriate. Keep meaningful links, evidence, alternatives tried, failure cases and unresolved decisions. Label suggested defaults. Preserve supplied priorities and deadlines without inventing them.
3. Compare titles and intent in the inventory. On a confirmed retry return the verified existing link. Ask before merging, editing or duplicating an overlapping proposal. Distinct ideas may share vocabulary. Before creating, refresh the listing and check the chosen ID again.
4. Fetch `notion://docs/notion-flavored-markdown-spec`. Use `notion-create-pages` with explicit `parent: {page_id: backlogId}`, the title in `properties.title` and the leading YAML header plus brief in `content`. Set state to `new`. Leave the parent text, siblings and sharing intact.
5. Fetch the new page and refresh the inventory. Confirm one direct child with that ID, the expected title, header and essential content. Return its link, ID and material assumptions. If the response was lost, reconcile by ID, title and intent before any retry. If uncertain, stop and report what was observed. If blocked, provide the sanitized draft and identify any items already saved.

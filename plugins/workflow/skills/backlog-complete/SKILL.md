---
name: backlog-complete
description: Move a selected Notion backlog item under Completed and set its state to completed. Use when explicitly asked to complete a backlog item by ID, URL or title.
---

Read the [shared backlog rules](../../references/backlog.md) before using Notion. Resolve the configured pages and follow the rules for identity, metadata and verification.

# File an item under Completed

Take one short ID, Notion URL or title, for example `$workflow:backlog-complete 03a4bb91`. Ask for a selector if missing. Marking work complete records the developer’s decision. Leave tasks described in the note alone.

Follow **File one item** in the shared rules with the configured `completed` page as the destination and `completed` as the state. An explicit request may reclassify a previously filed item. Verify the original page, metadata and location before reporting success. If only one part succeeded, identify the remaining step.

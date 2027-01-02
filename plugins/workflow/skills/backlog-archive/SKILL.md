---
name: backlog-archive
description: Move a selected Notion backlog item under Archived and set its state to archived. Use when explicitly asked to archive a backlog item by ID, URL or title.
---

Read the [shared backlog rules](../../references/backlog.md) before using Notion. Resolve the configured pages and follow the rules for identity, metadata and verification.

# File an item under Archived

Take one short ID, Notion URL or title, for example `$workflow:backlog-archive 03a4bb91`. Ask for a selector if missing. Keep the original page readable through backlog-read. Archiving here means filing it under Archived.

Follow **File one item** in the shared rules with the configured `archived` page as the destination and `archived` as the state. An explicit request may reclassify a previously filed item. Verify the original page, metadata and location before reporting success. If only one part succeeded, identify the remaining step.

# Workflow

Capture an idea in Notion and return to it from another development session.

## Setup

Install with `codex plugin add workflow@erics-codex-plugins` and start a fresh session with Notion connected. Choose a private backlog page containing two ordinary child pages named Completed and Archived.

Create `~/.config/workflow/backlog.json` outside the checkout. Replace each placeholder with the corresponding page ID from its Notion URL. Keep the file private to your account.

```json
{
  "backlog": "<backlog page ID>",
  "completed": "<Completed page ID>",
  "archived": "<Archived page ID>"
}
```

## Use

| Request | Result |
| --- | --- |
| `$workflow:backlog-write Let reviewers export selected rows as CSV` | Save a brief and return its link and short ID. |
| `$workflow:backlog-read 03a4bb91` | Read an active or filed note. |
| `$workflow:backlog-complete 03a4bb91` | Move the original under Completed and update its state. |
| `$workflow:backlog-archive 03a4bb91` | File the original under Archived, where it remains readable. |

Use a title or Notion link in place of an ID. Older notes acquire [metadata](references/backlog.md) the first time you file them. For a saved session plan, try “backlog the plan we agreed on, including unresolved questions.”

The acceptance scenarios cover [capture](bdd/features/backlog-write/spec.md), [lookup](bdd/features/backlog-read/spec.md), [completion](bdd/features/backlog-complete/spec.md) and [archiving](bdd/features/backlog-archive/spec.md).

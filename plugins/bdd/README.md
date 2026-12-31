# BDD for Codex

Start with one example of what a person should be able to do. Save it in the app and give a teammate the path. Each skill can work alone, even without Git, a test runner or a prior conversation.

| I want to… | Ask Codex | Result in `bdd/features/<slug>/` |
| --- | --- | --- |
| Turn an idea or bug into an agreement | `$bdd:define` | `spec.md` with examples, decisions and checks |
| Find loopholes in the wording | `$bdd:review` | Counterexamples in `reviews/` |
| Change behavior or add tests for an agreed example | `$bdd:implement` | Authorized app and test changes, developer checks in `implementation/` |
| Check a build without fixing it | `$bdd:verify` | Independent observations in `verification/` |
| Decide whether a teammate can accept the result | `$bdd:deliver` | Local ready or hold recommendation in `delivery/` |
| Trace the impact of a changed rule | `$bdd:maintain` | Revisions and retests in `changes/`, rule edits only with permission |

Use the qualified commands above. There’s no bare `$bdd` command. If “check this” could mean reviewing wording or exercising a build, specify which. Add “Report inline, no writes” to leave the project untouched, including generated reports and caches.

## Start in your app

```text
$bdd:define Let members hold the last seat while they look at Tuesday's workshop.
```

Can Lee still book while Sam is looking? Suppose the organizer says yes. Sam can preview the seat. Only confirmation may request a reservation. If Lee gets there first, show Sam that Tuesday is full. Never switch Sam to Wednesday.

The first definition needs only **`bdd/features/preview-seat/spec.md`**. It explains the member’s goal, distinguishes agreed scope from open policy and describes how to observe each outcome. The [feature guide](skills/define/references/feature.md) shows how to turn answers into examples.

Give another session the actual path returned by Codex. These are separate requests.

```text
$bdd:review "bdd/features/preview-seat/spec.md" Could a forbidden reservation slip through?
$bdd:implement "bdd/features/preview-seat/spec.md" Implement the agreed preview locally.
$bdd:verify "bdd/features/preview-seat/spec.md" Check the current build with two members.
$bdd:deliver "bdd/features/preview-seat/spec.md" Assess this build for handoff.
$bdd:maintain "bdd/features/preview-seat/spec.md" Offer a waitlist when full. Show the impact before editing.
```

You can also ask “Define this, then implement the saved agreement locally.” Only requested stages run, in order, with the exact saved file passed on once. An unsaved handoff, uncertain target, missing permission or open policy pauses dependent work. For tests only, say so when requesting implementation. For a new app, first agree on a small journey someone can try. Verification needs a working entry point.

## Where the project keeps its history

Use the actual app root, even when working in `src/`. Choose a stable kebab-case slug independent of the title. Resolve multiple roots, case variants or matching features before saving. Never pick the newest file. A larger project might grow this tree over time.

```text
my-app/
  docs/                       General documentation
  src/                        Product code
  tests/                      Ordinary project tests
  bdd/
    README.md                 Optional navigation
    shared/
      glossary.md
      rules/capacity.md       One owner and authoritative rule when reused
    features/preview-seat/
      spec.md
      reviews/2026-12-31-01.md
      checks/                 Dedicated scenarios and bindings
      fixtures/               Synthetic BDD data
      implementation/2026-12-31-01.md
      verification/2026-12-31-01.md
      verification/2026-12-31-02.md
      delivery/2026-12-31-01.md
      changes/2027-01-08-01.md
```

- Create only what the request needs. Use relative links such as `../../shared/rules/capacity.md` from the spec. If a `.feature` file owns the examples, link it once. Reuse existing bindings. Confirm the runner discovers each new case under `checks/` and runs each bound step. Otherwise use a native behavior test or document a manual check. A Markdown example alone supplies no execution evidence.
- Save each result under a fresh date and sequence. Reopen it and return the quoted project-relative path. Link earlier failures and explain what changed. Match the spec, shared rules, authoritative examples, checks, inputs and running artifact to revisions or fingerprints, including local edits. Exclude result notes from build fingerprints. Recheck dependencies when resuming. A commit alone misses uncommitted changes.
- Keep all new BDD files under the app’s `bdd/`, including dedicated reports and attachments. Disable or redirect runner output that would escape. Check real parents, permissions, traversal, collisions and links including dangling and hard links. Reject unsafe destinations, including a requested fallback in `docs/`. Offer an in-tree path or answer inline.
- Assume a public clone. Save synthetic inputs and redacted observations. Omit secrets, personal details, transcripts, machine paths, raw logs and private screenshots. Ignore rules cannot protect tracked data. Check that a teammate can retrieve each linked file. Describe gaps when evidence cannot safely be shared.

## Install or refresh

From the collection root, register the checkout once. Skip registration if the marketplace already points there.

```sh
python3 scripts/validate-plugins.py
codex plugin marketplace add "$PWD"
codex plugin marketplace list
codex plugin list --marketplace erics-codex-plugins --available --json
codex plugin add bdd@erics-codex-plugins
```

For an upgrade, run `codex plugin remove bdd@erics-codex-plugins` before the add command. Check the installed version with `codex plugin list --marketplace erics-codex-plugins --json` and start a fresh session in your app. See the [acceptance exercises](tests/scenarios.md) for offline checks and separate routing trials.

## Migrating from 0.1.0

Version 0.2.0 changes the commands without aliases. Replace `$bdd:feature-spec` with `$bdd:define`. Replace `$bdd:implement-spec` with `$bdd:implement` for changes or `$bdd:verify` for checks.

Keep existing Markdown, including `docs/features/`, in place. Supply the quoted path, unique slug, feature folder, attachment or pasted text. There are no required IDs or headings. Agree on a safe feature folder for new notes. If the input exists only in chat, ask to save it through define for a durable handoff. Only an explicit migration moves the original into `bdd/`, repairs authorized links and designates one canonical file. Preserve the original on conflict.

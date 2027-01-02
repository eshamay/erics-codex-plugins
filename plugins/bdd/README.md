# BDD for Codex

Start with one example of what a person should be able to do. Use `$bdd:run` to coordinate a feature from definition through delivery, or choose any of the six standalone skills for a single task. The standalone skills can work without Git, a test runner or a prior conversation.

| I want to… | Ask Codex | Result in `bdd/features/<slug>/` |
| --- | --- | --- |
| Coordinate a feature with subagents | `$bdd:run` | Phase reports and a local checkpoint in `runs/<run-id>/` |
| Turn an idea or bug into an agreement | `$bdd:define` | `spec.md` with examples, decisions and checks |
| Find loopholes in the wording | `$bdd:review` | Counterexamples in `reviews/` |
| Change behavior or add tests for an agreed example | `$bdd:implement` | Authorized app and test changes, developer checks in `implementation/` |
| Check a build without fixing it | `$bdd:verify` | Independent observations in `verification/` |
| Decide whether a teammate can accept the result | `$bdd:deliver` | Local ready or hold recommendation in `delivery/` |
| Trace the impact of a changed rule | `$bdd:maintain` | Revisions and retests in `changes/`, rule edits only with permission |

Use the qualified commands above. There’s no bare `$bdd` command. If “check this” could mean reviewing wording or exercising a build, specify which. For a go or hold decision from existing evidence, use `$bdd:deliver` directly. Use `$bdd:verify` to check what a run proves and `$bdd:review` to challenge the wording. For a standalone request, add “Report inline, no writes” to leave the project untouched, including generated reports and caches.

Across all skills, verification stays proportionate to the feature’s goals, implementation and risks. Exhaustive proof is never a release requirement. Every assignment carries this rule. BDD states it in each specification, its embedded evidence plan and any separate plan it creates or updates. No extra file is needed.

For a change to Tuesday’s preview label, reuse current checks that tie the caption to the right action. If the wording depends on locale, a second locale may reveal a defect. Skip unrelated load trials. Mandatory project checks still apply.

## Run a feature

Use Codex with subagents enabled and Python 3.10+ on a POSIX system. Start in the app root. Choose one of these requests.

```text
$bdd:run Let members preview the last workshop seat without reserving it. Keep delivery local.
$bdd:run "bdd/features/preview-seat/spec.md" Implement and verify the agreed behavior locally.
```

Settle the examples, edit permissions, verification environment and delivery target up front. The coordinator delegates review, implementation and independent checks without asking you to transfer prompts. Workers return short summaries and paths to the evidence. Set a correction limit at kickoff or use the default of five. A repeated failure without progress stops the loop early.

A proven material defect goes back for correction. If missing evidence could change acceptance or safety, the coordinator delegates the smallest authorized check or holds the affected work. Once the essential outcomes are supported and no blocker remains, it recommends local readiness and records optional limitations.

- **Locally ready** means the agreed outcomes passed on the same candidate. The standalone `$bdd:deliver` always stops at a local decision.
- **Delivered** means a publication worker confirmed a matching pull request and returned its URL. To opt in, authorize the commit, push and PR for a specific repository, branch and base. The worker rechecks permission before each write and checks outgoing history before pushing. No force-push, merge or deployment.
- **Hold** lists unresolved decisions and blockers together after independent work finishes. When all workers are busy, tasks wait in the queue. If delegation is unavailable, the coordinator saves pending work and holds. It never takes over a worker’s task. An access denial stops affected work immediately.

### Model and reasoning effort

All seven skills automatically choose the [recommended settings](skills/run/scripts/dispatch.py) for the work, including natural requests, the first investigation and pending work on resume. The [run policy](skills/run/SKILL.md) favors Luna for bounded tasks and stronger reasoning immediately for consequential uncertainty. Coordination and each worker get separate choices.

- Add “keep my current model and reasoning effort” to bind both fields for one invocation. On a run this covers all assignments through resume, even after a change of caller.
- Say “keep my effort for review only” to pin one field for one stage. Other choices follow the policy. An unrelated invocation starts fresh.
- Name a preferred setting or say “require” for an exact one. If a requirement or requested inheritance cannot be enforced, affected work waits.

The host controls delegation and selection separately. A fixed coordinator still selects eligible workers. A standalone stage can use one authorized worker or disclose an inline limitation. Each handoff distinguishes the actual request, substitutions or host defaults and independently confirmed settings. Missing telemetry stays unconfirmed. The starting preferences carry no measured savings claim.

### Resume a run

Keep `bdd/features/<slug>/runs/<run-id>/` local and out of commits. The checkpoint tracks pending tasks, evidence and remaining corrections. Work pauses when the session ends. Resume explicitly in the same checkout.

```text
$bdd:run resume "bdd/features/preview-seat/spec.md"
```

If several runs share the agreement, append the run ID from the checkpoint to your request, for example `run ID preview-01`. A second resume reports the active run without starting another worker. After an interruption, the coordinator reconciles outstanding actions and rechecks the candidate before reusing evidence. A restart cannot clear a denial or reset the correction limit.

## Watch a run in Rex

The optional Textual viewer shows one recorded execution or an expected roadmap. The coordinator works without it. Install the UI once from this plugin directory in a separate environment, outside the projects you inspect.

```sh
export BDD_VIEW_HOME="$PWD/skills/run/scripts"
python3 -m venv "$HOME/.venvs/bdd-view"
export BDD_VIEW_PYTHON="$HOME/.venvs/bdd-view/bin/python3"
"$BDD_VIEW_PYTHON" -m pip install -r "$BDD_VIEW_HOME/requirements-viewer.txt"
export PATH="$HOME/.venvs/bdd-view/bin:$BDD_VIEW_HOME:$PATH"
```

Keep the script directory and environment available. Set the same absolute `BDD_VIEW_PYTHON` in the environment that starts Codex in Rex. Automatic launch uses the runner's adjacent `bdd-view` script and falls back to the runner's Python if the variable is unset. Rex needs its `rex` command available, and opening Markdown needs `rexidian`. No launch installs packages. To include headless viewer journeys in the project checks, run `python3 -B -m unittest discover -s tests` here with the viewer environment first on `PATH`.

From a work pane in your project, try any of these.

```sh
"$BDD_VIEW_PYTHON" -B "$BDD_VIEW_HOME/bdd-view"
bdd-view setup
bdd-view ./workflow
bdd-view workflow/bdd/features/setup/spec.md --run amber
bdd-view --session SESSION --block WORK
```

A manual launch opens a narrow pane on the right and keeps focus on work. Supply full session and work block IDs when the caller is ambiguous. The picker searches below the launch directory. A bare slug opens one unique match. Choose among duplicates before selecting a run, or use a feature path. Prefix a directory with `./` to force a narrower search. A successful new run or explicit resume uses a focused half-width pane and follows current work. An existing viewer of the same execution in that window can be reused.

Use **j/k** to move, **h/l** to fold or expand, **Enter** to toggle or read a document below work, and **i** to see a full label. Search across folds with **/**, step with **n/N** and restore with **Esc**. Movement pauses follow. **f** toggles it. The tree still refreshes about once a second. **r** chooses another run, **Backspace** returns to all features, **?** shows the remaining keys and **q** closes only the viewer.

Run outcomes describe the recorded candidate. A stale tree keeps the last good observation and disables document opens. Changed or unverified reports require **y** to open the current file. Rexidian may reload subsequent edits. Browsing never starts, resumes or stops an execution.

## Use individual skills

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

## What would catch the wrong booking?

Here are two examples for the agreement. Start each with fresh data.

```gherkin
Feature: Preview a workshop seat
  Scenario: Preview leaves the last seat available
    Given Tuesday has one seat left
    When Sam previews Tuesday
    Then Sam sees one available seat
    And preview sends no reservation request for any seat
    And Lee can book that seat

  Scenario: Lee books before Sam confirms
    Given Sam previewed Tuesday's last seat and Lee has since booked it
    And Wednesday has space
    When Sam confirms Tuesday
    Then Sam sees that Tuesday is full
    And Lee keeps the only Tuesday booking
    And Sam has no booking on either day
```

**Review.** A preview that reserves and immediately releases the last seat can fool a count check. Record this counterexample in `reviews/`. Here the organizer forbids even a rejected request. A rule that forbids only successful holds would allow that rejection, but an accepted reservation followed by release breaks either rule. Observe outbound requests throughout preview, including those that never reach the service. Check the recorder with a known rejection and a separate successful confirmation. An empty trace from a disconnected observer proves nothing.

**Implementation.** Reproduce the request through preview and add a regression that fails on that attempt. After a focused fix, rerun the check, confirm ordinary booking still works and repeat the journey. Save commands, versions and gaps in `implementation/`.

**Verification and handoff.** A teammate starts from the spec and identifies the build actually running. Suppose the first independent report in `verification/` contains these results.

| Promise | Observation | Status |
| --- | --- | --- |
| Show one seat | Sam sees one | Pass |
| Send no reservation request | The service recorded reserve and release | Fail |
| Preserve Lee’s booking | The two-member case was skipped | Unrun |
| Explain that Tuesday is full | Only the service response was available | Blocked on the display |

Record **hold** in `delivery/`. After a correction, save a new report linked to the failure. Check the request trace, Lee’s sole booking, Sam’s screen and both days on the same candidate. Recommend **ready** only with every essential outcome supported and blockers resolved. The [evidence guide](skills/verify/references/evidence.md) explains how to compare observations. Delivery stops at a local decision.

**If the app uses an assistant**, separate what Sam authorized from the assistant’s attempted actions, the service’s durable changes and the reply Sam saw. After a lost reply, check for a receipt tied to that request. Without one, the outcome may be unknown. Retrying could book twice. One synthetic run only establishes what happened on that occasion.

**A week later**, the organizer wants a waitlist. The impact request above stays inline. Does Sam have to opt in? Suppose the organizer says yes and authorizes the revision. Preserve the old rule (“Show full”) and new rule (“Show full and offer the waitlist, join only after opt-in”) in `changes/`. Trace both the booking page and the member calendar to the shared capacity rule. Flag older results as stale for affected outcomes. Retest the offer and refusal on both surfaces. Declining leaves Sam off the list and Lee booked. Preview still sends no reservation request.

## Where the project keeps its history

Use the actual app root, even when working in `src/`. During skill loading, limit discovery to the current directory path, its immediate names and basic metadata without following links. Skip Git for discovery. A failed search can look empty, so check each command’s status and errors.

Before opening a supplied file or linked source, check every parent and link hop. Stop if a path leaves the authorized root. For untrusted inputs, use an isolated project with access restricted to authorized data. A skill cannot control commands planned before it loads.

If access is explicitly denied, stop the affected work immediately. A narrower request or a different tool cannot override a location denial. Report what remains blocked, identify any partial or unverified saves and ask once for an accessible, authorized source or destination. Resume only when the restriction no longer applies.

Choose a stable kebab-case slug independent of the title. Resolve multiple roots, case variants or matching features before saving. Never pick the newest file. A larger project might grow this tree over time.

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
- Build local Markdown links from the folder containing the saved file. For example, a review in `bdd/features/preview-seat/reviews/` reaches the agreement at `../spec.md` and a project-root record at `../../../../records.md`. Reopen the note and check every link you added or changed against the intended file, even if the target appears more than once. If a link is unsafe, missing or points elsewhere, report the incomplete handoff and stop dependent work.
- Save each result under a fresh date and sequence. Reopen it and return the quoted project-relative path. Link earlier failures and explain what changed. Match the spec, shared rules, authoritative examples, checks, inputs and running artifact to revisions or fingerprints, including local edits. Exclude result notes from build fingerprints. Recheck dependencies when resuming. A commit alone misses uncommitted changes.
- Keep all new BDD files under the app’s `bdd/`, including dedicated reports and attachments. Disable or redirect runner output that would escape. Check real parents, permissions, traversal, collisions and links including dangling and hard links. Reject unsafe destinations, including a requested fallback in `docs/`. Offer an in-tree path or answer inline.
- Assume a public clone. Save synthetic inputs and redacted observations. Omit secrets, personal details, transcripts, machine paths, raw logs and private screenshots. Ignore rules cannot protect tracked data. Check that a teammate can retrieve each linked file. Describe gaps when evidence cannot safely be shared.

## Keep skill entries small

Codex 0.180.0 injects at most 8,000 bytes per skill. This plugin reserves 1,000
bytes of headroom. Keep each complete `SKILL.md` at **7,000 UTF-8 bytes or less**,
including front matter. Run `python3 -B -m unittest discover -s tests` from
the plugin directory before shipping a change.

Keep entry safeguards, essential decisions, outputs and stop conditions in the
entry. Put detailed procedures beside the skill and link to the relevant section
at the decision that needs it. For example, before resuming a run, read
[Resumption](skills/run/protocol.md#resumption) to identify the exact checkpoint.
Use [project file checks](skills/run/files.md) for shared read and save rules.
Keep links relative so they work after installation. If a required section is
missing, identify it and hold the dependent action.

The [loading exercises](tests/scenarios.md#check-skill-loading) distinguish
prompt truncation from reading the wrong procedures during a task.

## Install or refresh

From the collection root, register the checkout once. Skip registration if the marketplace already points there.

```sh
python3 scripts/validate-plugins.py
codex plugin marketplace add "$PWD"
codex plugin marketplace list
codex plugin list --marketplace erics-codex-plugins --available --json
codex plugin add bdd@erics-codex-plugins
```

For an upgrade, run `codex plugin remove bdd@erics-codex-plugins` before the add command. Check for version `0.7.0` with `codex plugin list --marketplace erics-codex-plugins --json` and start a fresh session in your app. See the [acceptance exercises](tests/scenarios.md) for offline checks and separate routing trials.

## Migrating from 0.1.0

Version 0.2.0 changes the commands without aliases. Replace `$bdd:feature-spec` with `$bdd:define`. Replace `$bdd:implement-spec` with `$bdd:implement` for changes or `$bdd:verify` for checks.

Keep existing Markdown, including `docs/features/`, in place. Supply the quoted path, unique slug, feature folder, attachment or pasted text. There are no required IDs or headings. Agree on a safe feature folder for new notes. If the input exists only in chat, ask to save it through define for a durable handoff. For example, `$bdd:verify "docs/features/preview.md" Check the current build` leaves that file intact. Only an explicit migration may move it into `bdd/features/preview-seat/spec.md`. Check for conflicts first, repair authorized relative links and identify the single canonical file. Keep both originals on conflict. Never write a replacement BDD document outside `bdd/`.

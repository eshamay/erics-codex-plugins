# BDD

Use behavior-driven development to agree on what someone should observe and then check the product against that agreement.

- `$bdd:feature-spec` takes a feature idea in plain language, asks questions when the answers would change the requirements and saves a BDD spec file. A spec-only request stops before implementation.
- `$bdd:implement-spec` takes an existing agreement, reproduces the behavior, adds a failing example where possible, implements the change and checks the original journey. Give it a path, pasted spec, attachment or clear reference. Existing Markdown works without special headings or IDs.

## Start with a feature idea

```text
$bdd:feature-spec Add a way to find books near me at the library kiosk.
```

If the only copy is across town, should it appear in the results? Your answer determines whether “near me” means the nearest available copy or only copies at a selected branch.

The skill saves a Markdown file using the project's convention or `docs/features/<short-slug>.md`. It returns the actual path. The [worked example](skills/feature-spec/references/feature-spec.md#worked-example-from-a-feature-prompt) follows the reader's answer through the story, examples, Gherkin and checks. If the prompt already settles the decisions, the skill goes straight to drafting.

## Install from a local checkout

Run these commands from the **collection root**. Register the checkout once. If the marketplace is already listed, confirm its path before skipping the add step.

```sh
python3 scripts/validate-plugins.py
python3 -m unittest discover -s plugins/bdd/tests -p 'test_*.py' -v
codex plugin marketplace add "$PWD"
codex plugin marketplace list
codex plugin list --marketplace erics-codex-plugins --available --json
codex plugin add bdd@erics-codex-plugins
```

Look for `bdd` in the available list before installing. Start a fresh Codex session in the project you want to work on. The bundle tests check packaging, relocated links and a deliberately faulty sample. Use the [acceptance exercises](tests/scenarios.md) to assess actual skill behavior.

## Try a handoff

In the [disposable report project](tests/scenarios.md#prepare-a-report-project), ask for a spec.

```text
$bdd:feature-spec When I run active, show the workspace report in my terminal. Keep local showing the client copy. Both files exist and neither may change. Leave missing files open for Product. Save to "Reader's Notes/Open report.md".
```

Read the saved file. You should be able to tell which copy opened even though both files are called `report.txt`. In this project, active should print `Rain 81` and local should still print `Clay 20`. A successful exit alone could hide a mix-up.

Start a new session in the same project and give it just the file.

```text
$bdd:implement-spec Implement "Reader's Notes/Open report.md" locally.
```

Check the reported failure against the first run, compare the same test after the change and run both modes yourself.

```sh
python3 report.py work client active
python3 report.py work client local
python3 -m unittest -v
```

For a single session, append “Then implement the saved spec locally” to the first request. Discovery runs once. The implementation uses that exact agreement.

## Limits and troubleshooting

- If the skill is missing or stale, verify the registered checkout and installed version. Codex caches plugins. Follow the collection's refresh steps with `bdd@erics-codex-plugins` and start a fresh session.
- If two specs fit, supply the exact quoted path. Choose a free destination for a new draft or explicitly request a revision of an existing file.
- Gherkin remains a manual check until a runner executes bound steps. Use the project's existing test tools. No particular framework or hosted service is required.
- If a device or permission is missing, review the remaining manual steps. A passing command cannot establish what appeared on someone else's screen. A request to write or implement a spec grants no authority to deploy, publish, pay or contact others.

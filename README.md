# Eric’s Codex Plugins

Install individual plugins from one local [marketplace](.agents/plugins/marketplace.json). Each directory in [plugins/](plugins/) is a separate package with its own version.

- [BDD](plugins/bdd/README.md) helps you agree on examples with `$bdd:define`, challenge them with `$bdd:review`, change the app with `$bdd:implement`, check a build with `$bdd:verify`, assess readiness with `$bdd:deliver` and trace rule changes with `$bdd:maintain`.
- [Diagrams](plugins/diagrams/README.md) draws editable diagrams and hand-sketched SVGs with `$diagrams:excalidraw`.
- [Plan and handoff](plugins/plan-and-handoff/README.md) turns a brief into a plan and a kickoff for a fresh execution session.
- [Learning](plugins/learning/README.md) helps developers learn unfamiliar topics. Use `$learning:ramp-up` for a knowledge base and an illustrated tutorial. Invoke `$learning:challenge` separately for practice. Install Diagrams for editable figures.
- [Workflow](plugins/workflow/README.md) captures ideas and session plans in Notion, retrieves notes and files completed or archived work.

## Install from a local checkout

From the repository root, validate the collection and register the checkout once.

```sh
python3 scripts/validate-plugins.py
codex plugin marketplace add "$PWD"
codex plugin marketplace list
codex plugin list --marketplace erics-codex-plugins --available --json
```

Check that the marketplace points to this checkout and the listing includes `plan-and-handoff`, `learning`, `bdd`, `diagrams` and `workflow`. Run the line for the plugin you want, then start a fresh Codex session and follow its README.

```sh
codex plugin add plan-and-handoff@erics-codex-plugins
codex plugin add learning@erics-codex-plugins
codex plugin add bdd@erics-codex-plugins
codex plugin add diagrams@erics-codex-plugins
codex plugin add workflow@erics-codex-plugins
```

## Refresh a plugin

Edit the source under `plugins/`. Codex installs a cached copy. After changing a plugin, bump only its manifest version and validate the collection. Refresh that plugin from the registered checkout and start a fresh session.

```sh
python3 scripts/validate-plugins.py
codex plugin remove plan-and-handoff@erics-codex-plugins
codex plugin add plan-and-handoff@erics-codex-plugins
```

## Add a peer

Another plugin such as `review-notes` belongs beside `plan-and-handoff`.

1. Create `plugins/review-notes/plugin.json` using the [existing manifest](plugins/plan-and-handoff/plugin.json) as a model. Set the name to `review-notes`, choose an initial version such as `0.1.0` and describe what it does.
2. Add `plugins/review-notes/skills/review-notes/SKILL.md` with `name` and `description` in the YAML front matter, followed by the skill instructions. Codex discovers the package’s `skills/` directory automatically. Keep its README, references and tests inside the package.
3. Append an entry to the [catalog](.agents/plugins/marketplace.json). Copy the first entry’s `source.source` and `policy` fields. Set the name to `review-notes`, choose a category and set `source.path` to `./plugins/review-notes` relative to the repository root.
4. Run `python3 scripts/validate-plugins.py`. The [validator](scripts/validate-plugins.py) uses only the Python 3 standard library and exits nonzero for an invalid collection. Repeat the available listing above and confirm all plugins appear. Install the new peer with `codex plugin add review-notes@erics-codex-plugins` and exercise its skill in a fresh session.

Keep local handoffs under the root `planning/` directory. Git ignores that directory.

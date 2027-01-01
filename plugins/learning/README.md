# Learning

**Author:** Codex<br>
**Created:** 2026-12-29<br>
**As of:** 2026-12-31<br>
**Audience:** Software developers and plugin maintainers

Learning helps an experienced developer understand a subject from first principles. A ramp-up explains how a system works and when to use it. A separate challenge lets the learner practice the ideas in an existing tutorial.

## Install or migrate

Install `learning@erics-codex-plugins` from the local marketplace. Install `diagrams@erics-codex-plugins` for editable Excalidraw figures. Start a fresh Codex session. If you installed the former Ramp-up plugin, remove that cached installation with `codex plugin remove ramp-up@erics-codex-plugins` and use the Learning commands below. The old namespace has no alias.

## Learn a topic

```text
$learning:ramp-up Explain Amazon Simple Queue Service to me. I build web applications but have never operated a message queue. Cover its purpose, delivery guarantees, alternatives, failure modes and operational tradeoffs. Save here with prefix Amazon SQS.
```

The skill researches the subject, checks the evidence and delivers two documents.

- `Amazon SQS - Knowledge Base.md` records the findings, sources, limitations and open questions.
- `Amazon SQS - Ramp-Up.md` teaches the subject independently of the research notes.

The introduction explains the problem at a high level, the goals, the central concepts and how the components work together. The tutorial defines terms at first use. It gives architecture, pros and cons, gotchas and use decisions their own sections where they apply. Code examples explain the outcome directly.

The architecture section includes an embedded figure. The skill uses `$diagrams:excalidraw` to generate each diagram, embeds the SVG and links its editable scene. Keep the accompanying figure assets with the documents. If generation fails, the skill identifies the missing figure and embeds a labeled local SVG substitute where possible. Both documents still arrive.

The lead passes questions and findings directly between agents. If delegation is unavailable, the lead discloses that limitation and uses serial research and review unless the request requires parallel work. A plan-only request stays in chat. To continue earlier work, provide the topic and any evidence the skill may reuse. Learning no longer saves or executes workflow files.

## Practice separately

```text
$learning:challenge Use "Amazon SQS - Ramp-Up.md" to create a design challenge about a worker that stops after saving an order. Keep it local and use no cloud resources.
```

The skill saves `Amazon SQS - Challenge.md` beside the selected tutorial. It preserves the tutorial and knowledge base. When several tutorials match, the skill asks which one to use. A combined request to ramp-up produces the learning documents only. Invoke challenge separately after reading the tutorial.

## Package maintenance

Both skills use the Technical Engineering Summary voice and the bundled writing checks. Review first-use definitions, complete sentences, evidence and introduction quality separately from the automated results. The tutorial checker permits the required use-decision heading while preserving the other engineering checks.

The package includes the rules and checker from voice-rules 1.0.0. Update those resources upstream and regenerate the copies. From the repository root, set `VOICE_RULES_ROOT` to the upstream voice-rules directory containing `scripts/vendor-into.sh`. The refresh needs Bash and jq only during development.

```sh
skill=plugins/learning/skills/ramp-up
for rule in banned-phrases output-core engineering-voice
do
  bash "$VOICE_RULES_ROOT/scripts/vendor-into.sh" "$rule" "$skill/rules/$rule.md"
done
bash "$VOICE_RULES_ROOT/scripts/vendor-into.sh" --script "$skill/scripts/check_draft.py"
python3 -B -m unittest discover -s plugins/learning/tests
python3 scripts/validate-plugins.py
```

Check provenance stamps, record the upstream version here and bump the plugin version when refreshing. Run the [acceptance scenarios](tests/scenarios.md) separately. A skill loaded by path cannot establish marketplace discovery.

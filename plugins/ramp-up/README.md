# Ramp-up

Ask for a research-backed guide when you want to learn how to perform a task independently. The skill saves its plan and execution prompt, reopens the file and runs it in the same session. The final tutorial uses the bundled engineering writing guidance to explain why the steps work and how to recognize mistakes.

## Try it

Follow the [local installation instructions](../../README.md#install-from-a-local-checkout) for `ramp-up@erics-codex-plugins`. In a fresh Codex session, open an empty notes directory and try this request.

```text
$ramp-up:ramp-up I'm new to cloud identification. Teach me to distinguish three common cloud types from observations and explain when I am uncertain. Use public weather agency guides, include a short outdoor exercise and save here with prefix Clouds. Use the engineering voice rules for the tutorial.
```

The skill creates three Markdown files in order.

1. `Clouds - Research Workflow.md` records the plan, source constraints and instructions that the skill executes immediately. You do not need to paste a kickoff or approve the saved plan.
2. `Clouds - Knowledge Base.md` records the evidence and its limits. The skill checks the saved claims and citations before drafting the lesson.
3. `Clouds - Ramp-Up.md` introduces the subject and the observation you will make. It walks through an ordinary example before asking you to interpret a new one, with practice and feedback along the way.

The result links to the files and describes the checks and gaps. An explicit request such as "save the plan only" defers execution. If required evidence is inaccessible or a file already exists, the skill preserves existing work and reports the obstacle. To resume, identify the saved workflow and any work you want to continue. A request for a quick explanation does not require this workflow.

## Writing and verification

The [workflow pattern](skills/ramp-up/references/workflow.md) includes a self-contained writing brief. The [prose guide](skills/ramp-up/references/prose.md) explains how to use the bundled engineering rules and Python 3 checker. The checker catches wording and format issues. A separate review checks whether a learner can follow the reasoning, use the examples and recover from a mistake. The skill reports checks it cannot run and any format exceptions the destination requires.

The rules apply to the final tutorial within the user's instructions. If your environment requires an explicit opt-in, include "Use the engineering voice rules for the tutorial" in your request. No separate voice plugin is needed. The checker uses only the Python standard library.

## Maintain the bundled rules

The package includes the engineering rules and checker from voice-rules 1.0.0. Update them at the source and regenerate the copies. From the repository root, set `VOICE_RULES_ROOT` to the upstream voice-rules directory containing `scripts/vendor-into.sh`. The refresh needs Bash and jq only during development.

```sh
skill=plugins/ramp-up/skills/ramp-up
for rule in banned-phrases output-core engineering-voice
do
  bash "$VOICE_RULES_ROOT/scripts/vendor-into.sh" "$rule" "$skill/rules/$rule.md"
done
bash "$VOICE_RULES_ROOT/scripts/vendor-into.sh" --script "$skill/scripts/check_draft.py"
python3 -B -m unittest discover -s plugins/ramp-up/tests
python3 scripts/validate-plugins.py
```

Check the provenance stamps, update the version here and bump the ramp-up manifest when refreshing. Exercise the [acceptance scenarios](tests/scenarios.md) before release. Loading [the skill by path](skills/ramp-up/SKILL.md) tests its behavior separately from marketplace discovery.

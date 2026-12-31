# Ramp-up

**Author:** Codex<br>
**Created:** 2026-12-29<br>
**As of:** 2026-12-30<br>
**Audience:** Software developers and plugin maintainers

An experienced developer who encounters a new system needs to understand the problem it solves before its terminology makes sense. The tutorial introduces that problem, names the participants and follows their interactions. The separate challenge gives a reader who has finished the tutorial a way to apply that understanding.

## Tutorial

Install `ramp-up@erics-codex-plugins` from the local marketplace and start a fresh Codex session. Both skills come with that installation.

```text
$ramp-up:ramp-up Explain Amazon Simple Queue Service to me. I build web applications but have never operated a message queue. Cover its purpose, delivery guarantees, alternatives, failure modes and operational tradeoffs. Save here with prefix Amazon SQS.
```

The result is one file, `Amazon SQS - Ramp-Up.md`. Its first section, `## Introduction`, defines the topic, places it in an engineer’s work and explains why it matters. It connects the core concepts and previews what the reader will learn to decide before any detailed example. The tutorial explains why teams use the technology, the problem it addresses, its benefits and drawbacks, common pitfalls and where it fits in a system design. The author adapts that coverage to the topic, investigates gaps in the knowledge base and includes other relevant findings from the research.

Illustrative code blocks belong in the tutorial when they help explain behavior. An insert into an awards table can show why a second delivery leaves the player's score unchanged. Asking the reader to change the insert and predict the score is an assignment for `$ramp-up:challenge`.

The workflow and knowledge base stay internal unless requested. A plan-only request saves the workflow for later execution. A resume request names the saved workflow. The skill preserves existing notes and applies the tutorial rules even when the saved plan calls for exercises.

## Follow-up challenge

```text
$ramp-up:challenge Use "Amazon SQS - Ramp-Up.md" to create a design challenge about a worker that stops after saving an order. Keep it local and use no cloud resources.
```

The challenge skill reads the selected tutorial and writes `Amazon SQS - Challenge.md` beside it. The original tutorial stays intact. When several tutorials match, the skill asks which one to use. The follow-up can include a worked exercise, a lab or a design decision. Its explanation connects the expected outcome, failure symptoms and recovery to the concepts in the tutorial.

An explicit request for both documents completes and verifies the tutorial first. Practice stays in the challenge file. A request for the tutorial alone creates no follow-up.

## Writing and checks

Both skills use the Technical Engineering Summary voice. The shared prose guide explains first use of terms, narrative review, source footnotes and the bundled Python checker. The tutorial also has a structural check for a dedicated introduction. A reviewer reads that section alone to verify that it orients a newcomer. Companion notes and challenges keep their own openings. Where a personal instruction requires explicit consent, include “Use the Technical Engineering Summary voice” in the request.

## Package maintenance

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

Check the provenance stamps, record the upstream version here and bump the plugin version when refreshing. Run the acceptance scenarios in `tests/scenarios.md`. Loading a skill by path checks its behavior independently of marketplace discovery.

# Ramp-up

Use this plugin to prepare a research-backed learning guide for a fresh session. The planner saves a brief that another session can execute without the planning conversation. Ask directly for an explanation if you want to learn the topic now.

## Try it

Follow the [local installation instructions](../../README.md#install-from-a-local-checkout) for `ramp-up@erics-codex-plugins`. Start a fresh Codex session in an empty notes directory. With the installed plugin, try the qualified shortcut below. The example assumes the directory is `/work/Field Notes`. Use your actual folder.

```text
$ramp-up:ramp-up Prepare a research handoff for a new session. I'm new to cloud identification. Teach me to distinguish three common cloud types from observations and explain when I am uncertain. Use public weather agency guides, include a short outdoor exercise and save here with prefix Clouds.
```

The planner may ask about decisions that materially affect the guide. Expect only `Clouds - Research Workflow.md`, with a plan and an execution prompt. Check the paths, learner goal and source limits. Paste the returned kickoff into another session with access to that file. For this example it could read as follows.

```text
Read "/work/Field Notes/Clouds - Research Workflow.md" and run its “Execution Prompt” using the Plan in that file. Use parallel research subagents and check the KB before drafting lessons.
```

The executor writes `Clouds - Knowledge Base.md`, checks its evidence and then writes `Clouds - Ramp-Up.md` with practice, feedback and a new observation task. Keep the handoff in place. The executor needs access to the approved sources and destination. It should disclose unavailable delegation, stop on essential evidence gaps and preserve existing files.

Discovery depends on the host. You can also test the [skill](skills/ramp-up/SKILL.md) by exact path before installation. That tests execution only. See the [workflow pattern](skills/ramp-up/references/workflow.md) for the handoff format. Neither session needs a repository or another plugin to use a saved handoff.

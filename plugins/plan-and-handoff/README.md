# Plan and handoff

Use this skill when you want a fresh Codex session to carry out coding, writing, research or a mix of tasks. It clarifies the brief and saves the instructions for that session. Planning stops before task edits or Git changes.

## Try it

[Install the plugin](https://github.com/eshamay/erics-codex-plugins#install-from-a-local-checkout) and open a fresh Codex session in your project. The plugin adds its name before the skill name, so the standalone shortcut `$plan-and-handoff` becomes `$plan-and-handoff:plan-and-handoff`. Send the full shortcut alone for a question about your goal, or include a brief.

In a project containing `guide.md` and `support.md`, try this request.

```text
$plan-and-handoff:plan-and-handoff Plan a 150-word onboarding article for new editors in article.md. Explain permissions, download steps and the visible-row restriction. Use only guide.md and support.md. Check every claim against them, use plain language and leave it unpublished.
```

## Use the handoff

Once material decisions are settled, the planner returns links to two files and a short kickoff you can paste into a fresh session. Unless you or the project specify another location, the files live together under `planning/<topic>/`.

- `plan.md` records the goal, decisions, scope, milestones and acceptance checks.
- `execute.md` links to that plan and tells the next session how to verify the starting state, do the work and check the results.

Keep the files at those paths so the kickoff still works. For the example above, the article belongs to the execution session. The executor checks local `main`, works on a separate branch in a linked worktree and commits milestones there. Publication restrictions still apply. Where publication is allowed, merging into local `main` and then pushing it to GitHub require one explicit approval covering both actions after review.

See the [skill](skills/plan-and-handoff/SKILL.md), [handoff formats](skills/plan-and-handoff/references/outputs.md) and [test scenarios](tests/scenarios.md).

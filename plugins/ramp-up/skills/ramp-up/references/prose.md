# Engineering prose for a tutorial

The final Ramp-Up uses the engineering voice. At the teaching step, read the complete local [phrase and pattern rules](../rules/banned-phrases.md), [shared writing rules](../rules/output-core.md) and [engineering voice](../rules/engineering-voice.md). Resolve all paths from this skill's directory, including in a cached install. The bundled files need no separate plugin or network access. Respect higher-priority instructions, including any explicit opt-in requirement. Never infer permission to change settings or extend the voice to other work.

## Write for someone doing the work

Start where a new reader can follow. Explain the topic in terms of a problem the learner recognizes, why the problem matters and what the reader will practice. Identify any assumed knowledge and distinguish work the reader will run from examples they will interpret. A follow-up should briefly recover the facts it depends on, even when the earlier guide is available.

Introduce the running example before asking the reader to judge it. Name the participants and the objects they work with. Explain the starting state and walk through an ordinary request from input to expected result. Then change one fact and ask the learner what the difference means. Keep the diagnosis for the exercise. When moving from the example to a lab or decision, explain how the next step uses the preceding result.

Show what the learner can observe, explain what causes it and give the reader enough information to decide what to do. Use the technical names they will encounter in the exercise. Introduce each unfamiliar term in the sentence where the learner needs it. Preserve uncertainty when the evidence cannot settle a question.

Write explanations in full sentences and connected paragraphs. Use active verbs and name who or what performs each action. Give the reasoning room to unfold within the requested budget. Remove generic introductions and repeated conclusions. Use tables for comparisons, lists for parallel steps and short labels for data. A table of values cannot replace the explanation of how to interpret them.

For example, a compressed note might read "Timeout. Unknown outcome. No retry. Check log."

A learner needs to know why the timeout changes the next step. "The client stops waiting before it receives a reply. The service may already have saved the record, so sending the same request again could create a second copy. Look up the original request in the service log before you decide whether to retry."

Use examples from the learner's subject. A reader studying poetry needs the same precision about what to listen for without borrowing the language of service operations.

## Keep the tutorial usable

Apply the engineering guidance on clear explanations, evidence and limitations. Preserve the required learning sequence, feedback and capstone. Use the destination's required formatting and links to the KB even where a rule for a standalone engineering memo assumes a different format. Use the engineering header when compatible, with a supported author identity and the actual dates and audience. Never invent authorship, a tracking ticket, evidence or dates to fill a template. Cite sources at the relevant sentences, using the engineering footnote convention where compatible.

## Check the saved result

Run the bundled [checker](../scripts/check_draft.py) with Python 3. Replace both paths with the resolved paths. The skill directory contains SKILL.md.

```sh
python3 "<skill directory>/scripts/check_draft.py" --voice engineering "<absolute path to the Ramp-Up.md file>"
```

Correct applicable errors in the tutorial and rerun the check. Inspect warnings. If a specific user or destination requirement conflicts with a formatting check, preserve that requirement, check it separately and disclose the exact exception. Do not disable checks or report a failed run as clean. When Python or a required resource is unavailable, perform a manual review and identify the skipped check.

The checker cannot tell whether a learner understands the explanation. Read the opening on its own. Before the first question, could a learner describe the goal, the starting conditions and what a correct result looks like without consulting any other file? Read each passage in sequence and follow the relevant engineering and shared checklists. Can a newcomer explain why the action works, predict the result, distinguish a failure and recover using only the notes? Rewrite any passage that makes the reader supply a missing step. Check every factual change against the saved KB. Compare code, commands, expected output, quotations, numbers, citations and links with the verified examples, then rerun the affected tests. Keep review notes out of the tutorial.

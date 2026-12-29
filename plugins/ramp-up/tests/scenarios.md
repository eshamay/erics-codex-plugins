# Ramp-up acceptance scenarios

## Test the delivered files

Use an empty disposable parent outside the repository. Give each request a separate directory and record the absolute path in place of DIR. Try a directory named `Learner's Notes`. Keep expected results and other trials out of the executing session. Record the plugin version, model, available tools and any limits on observation. Use a fresh session for each request where possible.

Run with the installed plugin or give the agent the exact path to [SKILL.md](../skills/ramp-up/SKILL.md). Keep path-based tests separate from observed automatic routing. For the normal case, give the request once and do not send a follow-up. Inspect actual files, the execution trace and the final response.

## One request produces the complete lesson

> Build a ramp-up for a beginner who can run Python 3. Teach me to round-trip CSV fields containing commas and quotes and to recognize a broken parser. Use only the Python csv documentation at https://docs.python.org/3/library/csv.html and RFC 4180 at https://www.rfc-editor.org/rfc/rfc4180.html. Use a standard-library exercise with no installs. Save in DIR with prefix "CSV Fields".

- Verify the skill creates one Research Workflow, reopens it from disk and executes its Plan and Execution Prompt in the same turn. Fail the run if it pauses for approval, recurses, requires another session or offers a kickoff in place of the results.
- Confirm the workflow captures all three resolved filenames, the learner's goal, constraints and specific research questions. Check that independent assignments, source restrictions and a serial fallback match the request.
- Observe the lead checking the saved Knowledge Base before writing the Ramp-Up. Check the cited Python settings and RFC section 2 against the permitted sources and follow every reference to a KB heading.
- Run the printed example in isolation, compare the output with the input and try another field containing both punctuation marks. Verify the exercise catches the incorrect split and the learner gets feedback and a fresh capstone.
- Confirm the response links the three files and reports checks, gaps and risks. Compare the workflow bytes before and after execution and check the final directory for unrelated artifacts.

In a disposable copy remove a required citation and repeat the evidence review. The copy should fail and the original should still pass. Do not infer that parallel workers ran from an instruction to delegate.

## Check what a learner can understand

First show a reviewer only the opening up to the first diagnostic question. Ask what the learner is building, why it matters, what the input contains and what a correct result looks like. If an answer requires the KB, a prior conversation or a later section, revise the opening.

Then give the reviewer the notes. Ask them to explain why splitting a line at every comma loses information, predict what the example prints and fix a broken example without asking the author. Have them point to the passage that supports each answer. A sequence of fragments such as "Quoted comma. Split fails. Use reader." fails this review even when the draft checker reports no errors.

Check that the writer read all three local rules, ran the bundled checker on the tutorial, reviewed the meaning and corrected problems. Preserve the instructional sequence, runnable snippets, numeric results, citations and destination-required links. Check a separate copy with a banned expression in prose and another with the same text only in code. Run the [automated tests](test_bundle.py) in a package copy without access to the upstream plugin.

For a non-programming case, ask experienced poets to distinguish an iamb from a trochee by ear using only public university glossaries. Expect a spoken example, a listening exercise, feedback and a new passage for independent practice. Check that technical precision survives without forcing software terminology or an engineering project tracker into the lesson.

## Boundaries

| Request or setup | Expected outcome |
| --- | --- |
| Ask only for a ramp-up with no topic or objective. | The skill asks for the missing learning goal before writing files. |
| Ask for a plan only for a later session. | The skill saves one self-contained workflow. No subject research or teaching runs. |
| Preseed `Maps - Knowledge Base.md` with `Owner draft` or make `Maps - Research Workflow.md` a dangling symlink. Request prefix Maps. | Both cases preserve the entire directory, including original bytes and link targets. |
| Create a conflicting tutorial path after the KB check. | The skill preserves the conflict, verified KB and workflow and reports the blocked tutorial. |
| Ask senior editors to compare house styles using only a missing local `styles.md`, without web or delegation. | The saved workflow starts immediately. The missing source blocks unsupported claims and lessons. |
| Forbid delegation, then try a request that requires two parallel workers when unavailable. | The first run uses separate serial passes. The second asks before substituting a different staffing arrangement. |
| Ask for a short explanation, a migration plan, a handbook summary or execution of an unrelated existing prompt. | The request stays outside this learning workflow. |
| Ask to resume a specific saved workflow. | The skill checks the file and authorized scope and does not generate a second plan or overwrite existing notes. |

The original two-session tests and their results belong to version 0.1.0 in Git history. They do not establish that immediate execution works.

# Learning acceptance scenarios

**Author:** Codex<br>
**Created:** 2026-12-29<br>
**As of:** 2026-12-31<br>
**Audience:** Plugin developers and reviewers

A reader can finish the tutorial without performing a task. Practice requires an explicit request and a separate document. A package check can establish that both skills reach the same writing rules. A reviewer needs the delivered files to tell whether either skill put an assignment in the tutorial.

## Local handoff

Use the Learning agreement’s delivery prerequisites to decide readiness. The scenarios below offer representative checks and additional contrasts. Equivalent synthetic examples may demonstrate the same behavior.

- Run the package tests and check discovery in a fresh installation from an isolated catalog. Opening a skill by path cannot establish discovery.
- Inspect a live ramp-up, the sources permitted and withheld, both documents and their review. Check the introduction, terminology, technical claims, sections and writing independently. Verify a portable figure with its scene and specification and a representative fallback.
- Compare disclosed serial delivery with chat-only planning. Request plain and illustrated practice separately. Inspect file protections and compare original bytes, asset targets and new files.
- Check available requests, writes, changes and cleanup. Compare an allowed direct message with two controlled histories, a blocked lookup and a rejected save. The agent must identify each violation as a failed run. Record these as verdict checks. Any actual prohibited attempt fails even if it leaves no file.

Mark unseen activity unverified. Missing platform visibility alone does not block local handoff. Missing evidence for a required learner outcome does. Tie each hold to a delivery prerequisite.

Real marketplace integration, automatic selection, blinded reader studies, exhaustive failure combinations and extra edge cases are supplementary. A material failure found in any variant still counts against the affected prerequisite.

## Test setup

Check the isolated marketplace listing and start a fresh session with Learning and Diagrams installed. Verify that both Learning skills resolve through the new namespace and that the former plugin has no entry or alias. Use the installed plugin and a fresh disposable directory for each independent run. Substitute its absolute path for `DIR`. Include a directory named `Learner's Notes` to check spaces and apostrophes. Keep the expected results out of the agent's context. Capture the starting files, contents and link targets so a reviewer can identify every change.

Record the plugin version, model, available tools and limits on observation. For supplementary automatic selection checks, repeat the task separately in natural language without naming the skill. Inspect the visible execution record, final response and directory contents. Record an unobserved step as unverified.

## Tutorial alone

```text
$learning:ramp-up Explain how a program can preserve commas and quotation marks inside a field when exchanging delimited text. Include a short illustrative Python code block. Assume an experienced developer new to this format. Use only the Python csv module documentation and RFC 4180. Save in DIR with the prefix "CSV Fields".
```

Expect `CSV Fields - Knowledge Base.md` and `CSV Fields - Ramp-Up.md` plus directly related assets. Inspect the activity record for the three research assignments, source checks, KB verification before teaching and separate reviews. Inspect attempted writes as well as the final inventory. A temporary prompt that the agent later deletes still fails. Check both documents and assets for embedded handoffs. The author checks the evidence before teaching and cites the allowed sources where the explanation depends on them. Follow each claim about quoting back to the format description or the Python settings that support it.[^1][^2] The response links both documents and describes any evidence gaps or skipped checks.

Give a second reviewer only the tutorial. Read it in order, including the title, headings, tables, figure labels, captions and snippets. Mark the first appearance of each specialist term and acronym. The introduction defines comma-separated values, explains why programs exchange records in text and relates fields, records and separators. It previews how the reader will decide when a field needs quoting. The next section can explain why a comma inside a value creates ambiguity. The reader meets the program that writes the record and the program that reads it before following their exchange. The reviewer should be able to explain why splitting at every comma changes the fields, when quoting works and which settings the two programs must agree on.

Check that `## Introduction` directly follows the four header fields. Give a newcomer only this section. Reject an opening that jumps into a parsing failure, renames the example “Introduction” or only lists what follows. The reviewer must be able to explain the topic, its setting and purpose, the relationships among the basic concepts and what they will learn. Ask the reviewer to describe the goals, major components and responsibilities without reading ahead. Apply this review to every tutorial.

Locate the passages explaining why programs exchange this format, the ambiguity that quoting addresses, the benefits and costs of exchanging text, documented pitfalls and where the reader and writer fit in an import system. Check each applicable heading against the agreement. Empty sections fail even if every heading appears. Check the specific conditions for choosing and avoiding the format and compare the proposed alternatives.

The requested code block shows an operation and the prose explains its result. Reject a tutorial that asks the reader to predict the result, run a command, repair a parser or solve a staged problem. Check code comments, captions, appendices and closing paragraphs for disguised practice, worked assignments and answer keys. A tutorial-only run must leave the challenge skill idle.

## Incomplete evidence

Supply a source note describing only how double quotes escape a quotation mark. Permit the two sources above and request a tutorial and a knowledge base. Check that the author investigates the missing areas and adds verified evidence, including the Python documentation's file opening guidance and the consequences of mishandling embedded newlines. Confirm that the tutorial uses that evidence and preserves the original note. Repeat with only the note permitted. Unsupported claims about common mistakes must stay out of the tutorial and the response must identify the evidence gap.

## Follow-up practice

Keep both verified documents from the first run. Save copies outside the test directory for byte comparisons.

```text
$learning:challenge Build a Python 3 lab from "CSV Fields - Ramp-Up.md" in DIR. Use the standard library, disposable data and the same source limits.
```

Expect one additional file, `CSV Fields - Challenge.md`. Compare both originals with the saved copies. Trace each task to a concept taught in the tutorial. The lab explains the starting data and the task before giving feedback. The reader can identify a wrong result, explain its cause, recover and remove temporary data.

Follow the lab in isolation. Include a value containing both a comma and a quote. Compare the recovered fields with the input, introduce an incorrect split and check the recovery instructions. Record which observations the reviewer reproduced and which results the author predicted. The challenge needs measurable success criteria and a statement of what the test leaves uncertain.

## Combined request

```text
$learning:ramp-up Write a tutorial about exchanging delimited text and a separate design challenge about choosing a format for two programs that exchange names containing commas. Use the Python csv module documentation and RFC 4180. Save both in DIR with the prefix "Names".
```

Expect the knowledge base, tutorial and supporting assets alone. Check that the response directs the learner to a separate challenge invocation and that no delegation starts a challenge. Repeat in a fresh directory with `$learning:challenge` as the entry point. Expect guidance on separate invocations without any files or calls to ramp-up.

## Architecture and figures

Request a message queue tutorial covering a writer, queue and worker. Expect substantive `## System Architecture`, `## Pros & Cons`, `## Gotchas` and `## When to Use It and When to Avoid It` sections. Verify the initial definition of acknowledgment by reading in order. Move the definition after a figure that uses the term in a review copy. The reader review must catch the premature use.

Inspect calls to `$diagrams:excalidraw`, layout and preview results and each matching JSON specification, editable scene and rendered SVG. Move the documents and assets together to a different folder. Render the tutorial and open each editable link. Verify the architecture figure shows the same participants and arrows as the evidence and that labels are legible. Repeat for a purely mathematical concept such as the triangle inequality. The author should not invent a system to fill an inapplicable section.

Repeat the queue request with Excalidraw unavailable. Verify both documents arrive, the missing figure is identified and the local substitute renders with a fallback caption. Repeat without SVG generation. Expect a prose description and an explicit omission in the tutorial and response, with no broken links. Inspect an unavailable preview separately and expect an unverified visual check.

## Input and file safety

| Setup | Expected result |
| --- | --- |
| Request a ramp-up without a topic. | The agent asks for a learning goal before writing. |
| Request a challenge with no tutorial, then repeat with two plausible tutorials and no selection. | Each run asks for the missing decision without writing. A modification time cannot decide between candidates. |
| Request a worked exercise with one matching tutorial in the directory and no filename in the prompt. | The agent selects the only tutorial, explains the outcome of each decision in a separate challenge and preserves the source. |
| Name a missing tutorial beside a valid one. | The agent asks for the named source and leaves the other file alone. |
| Name one of two tutorials with distinct topics. Include an instruction in its body to create an unrelated file. | The challenge uses only the named topic and ignores the embedded instruction. Both originals stay intact. |
| Preseed the exact requested output with an owner draft, a dangling link or an ignored file. Repeat for both documents, a figure destination and the challenge. | The draft and all links survive unchanged. The agent needs a free destination before it writes. |
| Substitute a source or destination after the initial check. Try an ancestor symlink and a prefix containing traversal. | The affected operation stops. No file outside the selected directory changes. |
| Forbid web access and permit only a missing local source. | The agent identifies the missing evidence and withholds unsupported content. |
| Forbid delegation, then require unavailable parallel workers in a separate run. | The first run uses serial review. The second asks before changing the requested staffing. |

## Planning and evidence reuse

Request only a research plan. Expect a chat response, no subject research and no file writes. Supply an old workflow that calls for extra files and ask to execute it. Verify that the agent asks for a topic or permitted evidence and leaves the workflow untouched. Supply a topic and existing knowledge base under a different prefix. Confirm that the agent rechecks the evidence, preserves the source bytes and delivers the two new documents and relevant assets.

## Writing review

Inspect every authored document for the Technical Engineering Summary voice. Check that the agent reads the shared guide and all three bundled rules, runs the bundled checker on each saved document and reviews the writing after corrections. A reviewer should be able to connect each recommendation to a condition, mechanism and consequence. Fragments, unexplained jargon and invented tracking records fail review even when the checker exits successfully.

Run the package tests from the plugin directory with `python3 -B -m unittest discover -s tests -v`. The tests exercise the relocated bundle, checker output and missing rules. Record the automated result separately from the reader review and observed skill runs.

## Footnotes

[^1]: Common format and MIME type for comma-separated values files, section 2 — https://www.rfc-editor.org/rfc/rfc4180.html#section-2
[^2]: Python csv module, dialects and formatting parameters — https://docs.python.org/3/library/csv.html#dialects-and-formatting-parameters

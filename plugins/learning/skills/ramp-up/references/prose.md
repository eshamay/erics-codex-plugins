# Narrative engineering prose

Both skills always use the Technical Engineering Summary voice for every authored document. Apply it to knowledge base findings, introductions, explanations, captions, tasks, feedback and solutions. Before drafting, read the complete [phrase rules](../rules/banned-phrases.md), [shared writing rules](../rules/output-core.md) and [engineering voice](../rules/engineering-voice.md). Resolve paths relative to this guide in the installed package. The bundled rules and checker work without a second plugin.

## Tutorial introduction

Every ramp-up starts with `## Introduction` as its first section immediately after the four header fields. This orientation precedes the engineering voice’s problem statement. It applies to the tutorial only.

Begin with what the subject means in plain language. Give the background an experienced engineer needs to recognize where it arises and why anyone uses it. Explain the goals, how the major concepts relate, which components participate and what each one does where applicable. Leave specialist detail for the body. End with a short, topic-specific preview that connects the path through the tutorial to the judgment or understanding the reader will gain. This preview belongs in the introduction even when other writing guidance discourages describing a document’s structure.

Use connected prose. Move the opening incident, detailed example, test result, code or procedure to a later section. A glossary or list of headings cannot supply this orientation.

## Narrative and terminology

Before a passage relies on a term, explain the concept in ordinary language and give it its technical name. Spell out each acronym and identify relevant aliases. Introduce participants and responsibilities before describing interactions. Review each document independently from its title onward. Check titles, headings, tables, captions, figure labels, alternative text and snippets for unexplained first appearances. Define the title topic in the opening sentence and explain specialist labels before displaying them. A glossary cannot repair an earlier unexplained dependency.

Write connected paragraphs in complete sentences. Name the actor, action and consequence. Trace cause and effect across sections so the reader can follow without a conversation, research notes or linked sources. Use short headings, tables for comparisons and lists for parallel items. Explain the significance of the comparison in prose.

## Document boundaries

In a tutorial, explain behavior directly. Inline code and fenced code blocks can illustrate an operation, configuration or data format. Introduce what the reader is seeing and explain the outcome and why it follows. For example, a database insert can show how a unique award identifier prevents a second credit. Explain what happens on a duplicate without asking the reader to change the identifier or predict the score. Check code comments and surrounding prose as well as headings. A task followed immediately by its answer still belongs in a challenge.

A separate challenge may ask the reader to act. Explain what the task demonstrates, how the starting conditions affect the outcome and why the feedback follows. Use the same narrative voice throughout the solution. Keep the learner's task and the answer distinguishable.

## Evidence and format

Use the four engineering header fields under the title. Give accurate authorship and dates, and name the audience. The tutorial introduction and [required sections](workflow.md#tutorial-coverage) govern tutorial structure. Use the exact heading `## When to Use It and When to Avoid It` as the sole exception to the six-word heading limit. Learning makes one exception to the shared checklist's hosted-link requirement. All three document types may use portable relative links to [bundled diagram images and their matching editable scenes](figures.md). Reject every other local file link, including links to readable research notes. Keep the JSON specification with the figure without linking it. Follow the engineering progression from problem through mechanics and constraints to consequences. Preserve subject background that explains a design choice. Omit drafting history. Include Tracking only when a real work item applies. Put numbered source footnotes last, with a marker after the claim and a short descriptor followed by the accessible source URL. When a permitted source has no shareable URL, cite its title, edition and section or line number by description alone. Never invent a tracker, source or measurement. Respect explicit destination requirements.

## Review each document

Resolve `RAMP_UP` as the parent of this guide's `references` directory in the installed package. The [Learning checker](../scripts/check_tutorial.py) runs the [bundled draft checker](../scripts/check_draft.py) in engineering mode and checks Markdown links. Run the command for the saved document's role, regardless of filename. Only a tutorial gets the heading exception and also needs the [introduction check](../scripts/check_introduction.py).

```sh
python3 -I "$RAMP_UP/scripts/check_tutorial.py" --kind knowledge-base "$KNOWLEDGE_BASE"
python3 -I "$RAMP_UP/scripts/check_tutorial.py" --kind challenge "$CHALLENGE"
python3 -I "$RAMP_UP/scripts/check_tutorial.py" --kind tutorial "$TUTORIAL"
python3 -I "$RAMP_UP/scripts/check_introduction.py" "$TUTORIAL"
```

Review every link independently, including references and image targets. The checker inspects written paths. Verify the files, contents and captions using the figure instructions. Reject unrelated local targets even if the checker missed them.

The introduction checker verifies placement and an opening paragraph. Read only the introduction before reviewing the body. A newcomer must be able to explain what the topic is, where it arises, why it matters, what goals it serves, how its central ideas and components connect and what the rest will teach them to decide or explain. If any answer needs a later section, revise the introduction and repeat the review. Check that the promised progression matches the body.

Correct errors, inspect warnings and run the check again after revisions. Explain any unresolved finding or destination conflict in the delivery report. If the rules, checker or Python are unavailable, report the missing check and review the text manually against the available guidance. Never report an unrun check as successful.

Walk through the shared and engineering checklists. Read the whole document in order as a developer new to the topic. Check that every dependency is explained before use, every central claim has support and the prose carries the reasoning. Review the document boundary separately. The checker cannot detect a disguised exercise or a missing definition. Recheck changed claims, links and outputs after editing. Keep review notes in the conversation. Check both tiers of the banned phrase list and the writing patterns, including prose in diagram captions and labels that the checker cannot inspect.

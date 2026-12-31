# Narrative engineering prose

Both skills use the Technical Engineering Summary voice for every authored document. Apply it to introductions, explanations, captions, tasks, feedback and solutions. Before drafting, read the complete [phrase rules](../rules/banned-phrases.md), [shared writing rules](../rules/output-core.md) and [engineering voice](../rules/engineering-voice.md). Resolve paths relative to this guide in the installed package. The bundled rules and checker work without a second plugin.

## Tutorial introduction

Every ramp-up starts with `## Introduction` as its first section immediately after the four header fields. This orientation precedes the engineering voice’s problem statement. It applies to the tutorial only.

Begin with what the subject means in plain language. Give the background an experienced engineer needs to recognize where it arises and why anyone uses it. Explain how the few concepts needed to follow the argument relate to one another. Leave specialist detail for the body. End with a short, topic-specific preview that connects the path through the tutorial to the judgment or understanding the reader will gain. This preview belongs in the introduction even when other writing guidance discourages describing a document’s structure.

Use connected prose. Move the opening incident, detailed example, test result, code or procedure to a later section. A glossary or list of headings cannot supply this orientation.

## Narrative and terminology

Before a passage relies on a term, explain the concept in ordinary language and give it its technical name. Spell out each acronym and identify relevant aliases. Introduce participants and responsibilities before describing interactions. Check titles, headings, tables, captions and snippets for unexplained first appearances. A glossary cannot repair an earlier unexplained dependency.

Write connected paragraphs in complete sentences. Name the actor, action and consequence. Trace cause and effect across sections so the reader can follow without a conversation, research notes or linked sources. Use short headings, tables for comparisons and lists for parallel items. Explain the significance of the comparison in prose.

## Document boundaries

In a tutorial, explain behavior directly. Inline code and fenced code blocks can illustrate an operation, configuration or data format. Introduce what the reader is seeing and explain the outcome and why it follows. For example, a database insert can show how a unique award identifier prevents a second credit. Explain what happens on a duplicate without asking the reader to change the identifier or predict the score. Check code comments and surrounding prose as well as headings. A task followed immediately by its answer still belongs in a challenge.

A separate challenge may ask the reader to act. Explain what the task demonstrates, how the starting conditions affect the outcome and why the feedback follows. Use the same narrative voice throughout the solution. Keep the learner's task and the answer distinguishable.

## Evidence and format

Use the four engineering header fields under the title. Give accurate authorship and dates, and name the audience. Follow the engineering progression from problem through mechanics and constraints to consequences. Preserve subject background that explains a design choice. Omit drafting history. Include Tracking only when a real work item applies. Put numbered source footnotes last, with a marker after the claim and a short descriptor followed by the accessible source URL. When a permitted source has no shareable URL, cite its title, edition and section or line number by description alone. Never invent a tracker, source or measurement. Respect explicit destination requirements.

## Review each document

The [draft checker](../scripts/check_draft.py) lives under the parent of this guide's `references` directory. From either skill, resolve that same directory as `RAMP_UP`. Run this check for each saved document, substituting its actual path for `DOCUMENT`.

```sh
python3 "$RAMP_UP/scripts/check_draft.py" --voice engineering "$DOCUMENT"
```

For every tutorial, also run the [introduction checker](../scripts/check_introduction.py) on its actual path, even when the filename is custom.

```sh
python3 "$RAMP_UP/scripts/check_introduction.py" "$DOCUMENT"
```

The checker verifies placement and an opening paragraph. Read only the introduction before reviewing the body. A newcomer must be able to explain what the topic is, where it arises, why it matters, how its central ideas connect and what the rest will teach them to decide or explain. If any answer needs a later section, revise the introduction and repeat the review. Check that the promised progression matches the body.

Correct errors, inspect warnings and run the check again after revisions. Explain any unresolved finding or destination conflict in the delivery report. If the rules, checker or Python are unavailable, report the missing check and review the text manually against the available guidance. Never report an unrun check as successful.

Walk through the shared and engineering checklists. Read the whole document in order as a developer new to the topic. Check that every dependency is explained before use, every central claim has support and the prose carries the reasoning. Review the document boundary separately. The checker cannot detect a disguised exercise or a missing definition. Recheck changed claims, links and outputs after editing. Keep review notes outside the learner's document.

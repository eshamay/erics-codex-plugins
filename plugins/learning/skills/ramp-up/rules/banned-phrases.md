---
name: banned-phrases
source_lineage: vendored from voice-rules v1.0.0 rules/banned-phrases.md (last_revised 2026-12-16) via scripts/vendor-into.sh; edit upstream, not here
---

# Banned Phrases and AI-Tell Patterns — Rule

**Last revised: 2026-12-16** (v1.0.0: adds Tier 2 and Patterns; the plugin now loads on demand through the `voice-rules:apply-voice` skill, with no session hook).

Three layers, from strictest to loosest:

- **Tier 1** — words banned in all authored content.
- **Tier 2** — words banned in output documents (engineering, exec and personal voices). Slack text may use them.
- **Patterns** — structural and wording habits that mark text as machine-written. Rewrite on sight.

`scripts/check_draft.py` parses the Tier bullets in this file, so this file is the only list. Keep every Tier bullet in the form `- **term / term2** — rationale. Substitutes: ...`.

## Scope

Applies to any authored content delivered to a human reader:

- Documents (Markdown, Google Docs, wiki pages, README files)
- Outputs (exec summaries, engineering writeups, briefs, review comments, meeting notes)
- Pull request titles and bodies, commit messages
- Slack messages and canvases
- Email drafts
- Issue-tracker work-item bodies (descriptions, comments)
- Any generated content the user is likely to reuse verbatim

Does **not** apply to:

- Code identifiers (function, variable, file and class names). If the codebase already contains a banned phrase in a symbol name, use the symbol as is.
- Verbatim quotes from source material, when the quote is marked as a quote and the phrase is not authored voice.
- Existing text in files being edited. Remove only what falls inside the edit scope; do not sweep the file uninstructed.
- Code fences and inline code.

## Behavior contract

Before returning authored content, scan the draft against Tier 1 (always), Tier 2 (output documents) and the Patterns. Rewrite each hit into a concrete substitute. Never introduce a banned phrase into a new draft.

Matching rules (the check script follows the same ones):

- Case-insensitive.
- Whole-word. List every inflection that should match; `gate` does not match `gates`.
- Hyphen-flexible: `load-bearing`, `load bearing` and `loadbearing` all match.
- Code fences, inline code and link targets are skipped.

When a rewrite would change technical meaning, restructure the sentence instead of swapping in a synonym.

## Tier 1

Always banned, in every voice and every surface. Alphabetical.

- **anchored** — jargon overuse of "anchor" and evidence-pinning terms. Substitutes: "tied to X", "supported by X", "based on X".
- **bounded / bounds** — vague scope-limiting jargon with no concrete referent. Substitutes: "limited to X", "capped at Y", or state the actual limit.
- **canonical** — authority-signaling adjective. Substitutes: a concrete referent, such as "the source-of-truth doc is X" or "the reference implementation".
- **carveout / carveouts** — jargon for "exception". Substitutes: "exception", "excluded case", "does not apply to".
- **gate / gates** — as a verb ("this gates the release"), a vague jargon verb. Substitutes: name the mechanism, such as "blocks", "requires approval from X before Y", "must pass Z first".
- **genuinely** — intensifier with no concrete evidence behind it. Substitutes: drop it, or state the evidence that makes the claim true.
- **load-bearing** — overused structural metaphor. Substitutes: "essential", "blocking", "decisive", "required".
- **material** — vague-magnitude adjective. Substitutes: quantify it ("a $2M impact", "a 3-week slip") or name the affected thing.
- **materially** — hedge adverb with no anchor. Substitutes: quantify the change ("by about 30%", "enough to miss the deadline") or drop it.
- **shape / shapes** — as a vague noun ("the shape of the work"), stands in for a concrete description of scope or structure. Substitutes: "the size of the gap", "the structure of the release", "what the work involves".
- **unanchored** — jargon opposite of "anchored". Substitutes: "not tied to X", "lacks supporting evidence".

## Tier 2

Banned in output documents. Same bullet form as Tier 1. Groups are for reading; the script ignores them.

### Hedge and reader-respect words

- **perhaps / presumably / arguably** — hedge adverbs. Substitutes: state the claim, or move the uncertainty to an Open questions entry.
- **typically / generally** — hedge adverbs with no stated scope. Substitutes: give the rate or the condition ("in 9 of 10 runs", "when the cache is cold").
- **essentially / basically** — filler qualifiers. Substitutes: drop them.
- **obviously / clearly / of course / needless to say / as everyone knows** — tell the reader what to think instead of showing it. Substitutes: drop them and let the evidence stand.
- **could potentially / might arguably / it could be argued** — stacked qualifiers. Substitutes: one qualifier, or none when the source supports the claim.
- **to be fair** — staged concession. Substitutes: state the counterpoint as a fact.

### Filler

- **in order to** — padding. Substitutes: "to".
- **it is important to note / it's important to note / it should be noted** — announces instead of stating. Substitutes: state the point.
- **as previously mentioned / as noted above** — points at the document itself. Substitutes: link or restate the fact.
- **really / actually / simply** — intensifiers and false-ease words. Substitutes: drop them.
- **at the end of the day / when all is said and done** — empty wrap-up. Substitutes: the concrete conclusion.
- **in the realm of / in the world of** — padding before the subject. Substitutes: name the subject.

### Marketing and sales language

- **leverage / leverages / leveraged / leveraging** — marketing verb. Substitutes: "use", "build on".
- **robust / seamless / seamlessly** — vague praise. Substitutes: the measured property ("retries 3 times", "no downtime during cutover").
- **synergy / synergies** — marketing noun. Substitutes: name the shared work or saving.
- **innovative / groundbreaking / cutting-edge / state-of-the-art / best-in-class / world-class / game-changing** — unsupported superlatives. Substitutes: say what the thing does that others do not.
- **holistic / end-to-end solution** — scope inflation. Substitutes: list the parts covered.
- **nestled / breathtaking / stunning / renowned / must-visit / vibrant** — advertisement vocabulary. Substitutes: state what the thing is.

### Stock AI words and phrases

- **delve / delves / delving** — stock AI verb. Substitutes: "look at", "examine", or just start.
- **tapestry / interplay / intricate / intricacies** — stock abstraction words. Substitutes: name the parts and how they relate.
- **pivotal / crucial / enduring / testament** — inflated significance. Substitutes: state the fact; drop the significance.
- **showcase / showcases / showcasing** — sales verb. Substitutes: "shows", "demonstrates", or state the content.
- **underscore / underscores / underscoring** — inflation verb. Substitutes: drop it and keep the fact.
- **meticulous / meticulously** — stock praise adverb. Substitutes: drop it.
- **deep dive** — stock noun. Substitutes: "analysis", "review", or name the artifact.
- **ever-evolving / evolving landscape** — empty scene-setting. Substitutes: name what changed.
- **plays a key role / stands as / serves as** — avoids "is". Substitutes: "is", "has", or the real verb.
- **let's dive in / dive into / here's what you need to know** — staged run-up. Substitutes: begin with the first fact.
- **at its core / the real question / the heart of the matter** — saying that sounds deep. Substitutes: the specific claim.
- **i hope this helps / great question / feel free to** — chatbot residue. Substitutes: delete the wrapper; keep the content.

### History narration

- **previously / formerly** — narrates how the current state was reached. Substitutes: state the current fact; history belongs in the changelog or git log.
- **no longer / used to be** — before/after state-transition framing. Substitutes: state the current fact.
- **newly identified / newly verified / newly surfaced** — investigation-history parenthetical. Substitutes: drop it.

### Date-rot words

- **currently / recently / nowadays / these days / right now** — relative time that rots. Substitutes: an absolute date, or drop it and use the present tense.
- **at the time of writing / as of today / as of this writing** — relative time that rots. Substitutes: the `As of` header date.
- **to date / going forward / in the near future / upcoming / soon** — vague time reference. Substitutes: a date or a named milestone.

### Academic register

- **herein / hereby / thereof** — legal and academic register. Substitutes: plain wording.
- **the present analysis / this paper** — self-reference in academic voice. Substitutes: "this doc", or name the subject directly.

## Patterns

Habits that mark text as machine-written. Adapted from the humanizer skill (MIT license). The patterns themselves come from Wikipedia's "Signs of AI writing", maintained by WikiProject AI Cleanup. Each pattern is a default choice a person can make on purpose, so look for several tells together before rewriting a passage. Leave quotations, titles and proper names alone.

Every sentence you keep must add something the reader does not already have. Groups run strongest first.

### A. Staging instead of stating

1. **Not X but Y.** Includes "not just X, but Y", "it's not X, it's Y", the split form ("This does not mean X. It means Y.") and a clipped tail ("..., no guessing"). The negative half names something nobody claimed and only adds weight. *Resolution:* allowed only to correct a named wrong cause, once per document. Banned as a rhetorical device.
2. **One-line closers and dramatic fragments.** A one-sentence paragraph that restates the one before; "That is the real win."; a row of fragments ("No prior. No nostalgia."); a sentence that names what the example just showed. *Resolution:* one authored closing claim per section, and it must name a concrete thing. Cut the rest.
3. **Sayings that sound deep.** "The real question is", "at its core", "X is the language of Y", aphorisms. *Resolution:* no aphorisms. Replace with the specific claim.
4. **Staged run-up before the point.** "Let's dive in", "here's the thing", "Honestly?", "the hard part is X". State X directly and name the thing.
5. **Arguing with no one.** "This isn't about X", "I'm not saying", "a tempting approach would be", "you might think". Remove the defense or the rejected option nobody proposed. Keep an objection the text attributes and answers.

### B. Rhythm by rule

6. **Forced triads.** Three items, examples or sentences because three sounds complete. Keep three only when the meaning has three parts.
7. **Repeated sentence openings.** Several sentences in a row with the same subject. Merge them, change the subject, or lead with the action.
8. **Dashes as the universal connector.** *Resolution:* use an em-dash only for inline elaboration, at most one per sentence, and never as a general-purpose connector. Prefer a period, comma, colon or parentheses. Dashes inside code, commands, paths and URLs are fine.
9. **Stacked qualifiers.** "could potentially possibly", "might arguably". Keep one qualifier when the source supports it. Weak alone.
10. **Hyphenated pairs after the noun.** "The report is high-quality" becomes "high quality". Keep the hyphen before a noun. Weak alone.
11. **Passive voice and missing subjects.** Name who acts when it makes the sentence clearer. Weak alone.

### C. Inflation and borrowed authority

12. **Overused AI words.** The Tier 2 stock-word list; these are tells wherever they appear.
13. **Inflated significance.** "marks a pivotal moment", "setting the stage for", "the future looks bright", stock "Challenges and Outlook" sections. Keep the fact, drop the significance, and end on the last concrete fact.
14. **Vague connection.** "associated with", "in connection with", "linked to". Name the relationship, or keep the vague wording only when the relationship is unknown.
15. **Shallow -ing phrases.** "highlighting", "ensuring", "reflecting", "fostering" bolted onto a simple fact. Keep the fact; keep the phrase only when the source supports it.
16. **Sales language.** Advertisement tone for places, products or teams. State what the thing is.
17. **Borrowed authority.** "experts argue", "industry reports", a list of prestige outlets. Name the real source and what it said, or cut the claim.
18. **Avoiding is, are and has.** "serves as", "boasts", "features", "offers". Use "is", "are", "has".

### D. Formatting by rule

19. **Bold as decoration.** Bold words with no reason, or a bold label and colon on every list item. Remove the bold; turn labels into prose when they carry no information. Bold terms inside a voice's own prescribed structure (table headers, defined terms) stay.
20. **Decorative headings.** Title case on every heading, emojis or arrows as decoration, a horizontal rule between every section, or an H1 that repeats the title. Headings name what the section holds.
21. **Curly quotation marks** where straight quotes are used. Weak alone.

### E. Leftovers from the chat and the draft

22. **Chatbot residue.** "I hope this helps", "Great question!", "Want me to...?", "Let me know". Delete the wrapper; keep the content.
23. **Knowledge-limit disclaimers and guesses.** "as of my last update", "not publicly available", "likely grew up". State what the source does not show, or cut the sentence.
24. **A heading repeated in the first sentence.** Remove the restating sentence.
25. **Writing about the document instead of its subject.** What the text replaced, how it was assembled ("compiled from", "anything unconfirmed is flagged"), or a layout the reader can see ("the table below compares"). Keep source credits and caveats that change what the reader does.

### F. Writing for the wrong reader

26. **Re-explaining what the reader knows.** In a reply, rebuilding background the other person already has buries the decision. Lead with the decision and keep one fact they lack plus any link they need.

## Extending the list

This file lives in the plugin source. Installed and vendored copies are overwritten on update, so edit `rules/banned-phrases.md` in the marketplace, bump the version in `plugin.json` and the catalog entry, and re-vendor into consumers.

- "Add `<phrase>` to banned phrases" or "ban `<phrase>`": append a Tier bullet in the required form. Ask for the rationale if the user gives none; the rationale keeps the rule durable. Put the phrase in Tier 1 only when the user wants it banned everywhere including Slack; otherwise Tier 2.
- "Unban `<phrase>`": remove the bullet and copy it, with the date, to a `## Retired` section at the bottom.
- Keep Tier 1 alphabetical. Tier 2 groups are alphabetical by first term.

## Cross-references

- `output-core` — structure, links, numbers and header rules shared by every output document.
- `engineering-voice`, `exec-voice`, `personal-voice`, `slack-voice` — the four voices. Each defers to this file for phrase-level enforcement.
- `scripts/check_draft.py` — mechanical enforcement of Tier 1, Tier 2 and part of the structure rules.

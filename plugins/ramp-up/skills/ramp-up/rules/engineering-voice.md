---
name: engineering-voice
source_lineage: vendored from voice-rules v1.0.0 rules/engineering-voice.md (last_revised 2026-12-16) via scripts/vendor-into.sh; edit upstream, not here
---

# Engineering Voice — Style Rule

**Last revised: 2026-12-16** (v1.0.0: shared items moved to `output-core`; anti-patterns merged into prose patterns; numbering has no gaps).

When asked to write, draft, revise or review a multi-team technical writeup for **peer engineering audiences** (cross-team meta-problems, architectural readouts, design memos, problem statements, proposals), follow the voice below. Also follow `output-core` (header, structure, links, current state, standalone, numbers, formatting, precedence) and `banned-phrases`. This file holds only what is specific to the engineering voice.

The anchors below illustrate the patterns, each in its own everyday domain. Carry the structure and prose habits, not the vocabulary. Match the anchors (especially 3, 13 and 14) and Prose 13.

## Audience scope

**Apply this rule** when the audience is peer engineering across teams: service owners, platform teams, architects, staff reviewers, on-call owners. The reader is technical, named and accountable.

**Do not apply this rule** for:
- VP+ leadership audiences. Use `exec-voice`.
- PR and commit messages, reply-tier Slack, code comments and docstrings. These are unaffected.
- Runbooks. Adapt the structural patterns (Sequence-of-events, NOT-created callouts) and skip the prose-heavy framings.

When a writeup serves both peer-engineering and VP+ readers, `output-core` §Precedence applies: the exec voice wins top-level structure and this voice governs body prose.

## The voice in one sentence

**Declarative, present-tense, attribution-free, identifier-concrete, gap-naming, evidence-pinned-by-footnote.** The doc is decision-oriented, not progress-oriented. Operational pain gets named as a structural property of the setup and is never pinned on the people running the process. Architectural claims carry their evidence via a footnote at the sentence close, never via a person-name lead-in or a transcribed-speech blockquote.

## Prose anchors

Each anchor is an example in the voice. Anchor 13 is the header block this voice prescribes. These are the ground-truth examples to match. Patterns below cite them by number.

### Anchor 1 — opening Problem statement

> Every September the school timetable has to reach students who are already holding last year's printout — the room displays, the bus schedule, and the cafeteria rota all copy from it. The new term cannot start until all three agree:

Anchors: declarative present-tense framing; one em-dash for inline elaboration; concrete-noun list ("the room displays, the bus schedule, and the cafeteria rota"); foreshadowing of sub-cases; a closing claim that names a concrete thing.

### Anchor 2 — three-bullet enumeration

> Oven 1 must reach 230 degrees before the first tray of loaves goes in.
> The proofing cabinet must be emptied of yesterday's dough before the new batch is loaded.
> The delivery van must be loaded with the standing orders before the bell at the front counter is switched on.

Anchors: parallel bullets, each one sentence, each present-tense indicative, each naming the equipment in plain English. Three bullets, no introducer prose between bullet and prior sentence.

### Anchor 3 — paraphrase-with-footnote (essential claim)

> Nothing reorders an episode after release. The publishing tools change order only for unreleased episodes, and listeners' apps keep whatever copy they already downloaded.[^1]

Anchors: paraphrased declarative claim; no speaker; footnote marker at sentence close. The footnote body (terse descriptor plus flat URL) carries the evidence. The traveling line, "Nothing reorders an episode after release.", is authored, not transcribed; it is the writeup's own claim, sourced rather than narrated.

The form with a verbatim blockquote and a `<Name> in the <thread>:` lead-in is banned (Structural 3).

### Anchor 4 — values-vs-execution distinction

> A shared spreadsheet moves numbers between brewers (e.g., the gravity figure from the fermenter sheet to the bottling sheet); it does not move the sampling. Someone with a sanitized thief still has to be at the fermenter, because the club's hygiene policy allows no remote draw.

Anchors: contrast structure (what the tool moves, then what it leaves); inline parenthetical example with `e.g.,`; a semicolon between the two halves; a because-clause that names the policy behind the leftover work.

### Anchor 5 — labeled-step sub-bullet pattern

> Step 1 — Sign up the hiker (one row, one tag).
> Trigger: a new member hands in the paper form at the Saturday meet.
> Created:
>   One row in the membership sheet.
>   One numbered tag on a shelf in the gear shed.
> NOT created: a trip booking; the calendar shows nothing for this member yet.
> Output that must be captured: the shelf number written on the tag.

Anchors: numbered step header with parenthetical scope summary; labeled sub-fields (`Trigger:`, `Created:`, `NOT created:`, `Output that must be captured:`); negative space surfaced as an ALL-CAPS NOT label; concrete identifiers throughout.

### Anchor 6 — multi-property unavoidability accounting

> The group-booking check cannot be skipped, for two reasons.
>
> Records sit at one desk. Timed-entry tickets are printed at the front desk, and the gallery doors keep only scan counts. A group booking can therefore be confirmed only there.
>
> Attendants act at their own door. Gallery staff can admit or turn away a visitor, but changing a booking lies outside the role, and policy bars an attendant from using another desk's stamp.

Anchors: a count-and-claim opener; one headline phrase per property, followed by 2–3 declarative sentences; parallel construction across the properties (each closes with its consequence). Use as many properties as are independent: two, three or four.

### Anchor 7 — combined-consequence closer

> The combined consequence: results originate at side tables, the ladder file sits with the secretary, and the two-signature rule rules out a stand-in. Every result therefore reaches the ladder by the secretary's hand.

Anchors: "The combined consequence:" as section-closer phrase; one clause per property, restated briefly; a closing sentence that names the one role every result must pass through, which makes the human-in-the-loop explicit and structural.

### Anchor 8 — optimization-vs-blocker explicit gap

> Pushing the gauge reading into a shared sheet saves retyping it into the daily report.[^N] It leaves the climb to the roof untouched: the gauge still fills, and someone still has to empty it.

Anchors: voiceless paraphrase of the recommendation (no `<Author>'s recommendation —` lead-in); footnote pins the source; "It leaves ... untouched" as the gap-callout sentence; a colon-led closer that defines what was won and what was not.

### Anchor 9 — properties-of-the-system close

> Watering the vegetable bed takes two people at dusk because the valve sits behind the shed; any crew on the rota would face the same job.

Anchors: the cost is traced to where something is placed, and the closing clause says it would fall on anyone. The people involved are left out of the cause. This kind of closer reframes the entire doc.

### Anchor 10 — section-header parenthetical contract

> Shared-sheet shortcut (removes retyping, NOT the sampling)

Anchors: a section header that names its own caveat in the parenthetical. The reader knows before reading the section what they will and will not get. Under the six-word heading limit in `output-core` §Structure this header compresses to a form such as "Shared sheet (NOT a fix)".

### Anchor 11 — cost callout (compressed paragraph)

> Only the small press is free before spring, and a second banner size needs the shop lead's approval for extra paper.[^N] On that press the job runs about 5 machine-hours, all of it on nights.

Anchors: voiceless constraint claim (no `<Name> flagged that` lead-in); footnote pins the source; the constraint comes first and the concrete effort or time figure last (`output-core` §Numbers and dates); the approval requirement surfaced inline.

### Anchor 12 — retracted-hypothesis as voiceless prose (working pages only)

> Power-cut resets do not explain the skipped watering: the log records the same skipped cycle on days with no outage, which points at the valve.[^2]

Anchors: name the discarded hypothesis; show why it was discarded; footnote pins the source. The reasoning trail is preserved without crediting or blaming an individual.

> [!IMPORTANT]
> This pattern belongs in working pages only (investigation notes, findings, reasoning trails in the source wiki). An output deliverable never names a discarded technical approach, a prior estimate or a ruled-out hypothesis. See `output-core` §Current state only.

### Anchor 13 — Doc header block

> **Author:** <Author Name><br>
> **Created:** 2030-01-15<br>
> **As of:** 2030-03-01<br>
> **Audience:** Backend Engineers, Support Leads, QA Owners

Anchors: the engineering tightening of `output-core` §Header. The block carries exactly four fields (Author, Created, As of, Audience) in that order, with no `Status`, `Companion doc` or other extra field. Other top-level metadata (`**Status:**`, `**Tracking:**`) goes into the Tracking section, not the header.

### Anchor 14 — Footnote bodies (descriptor + flat URL, no person-names)

> [^1]: Studio Kiln Schedule Overview — https://docs.example.com/design/kiln-schedule
> [^2]: Weekly planning meeting recording.
> [^3]: Chat thread, #studio-ops — https://chat.example.com/threads/studio-ops/1001
> [^4]: Proposal: Shared Glaze Inventory — https://docs.example.com/design/glaze-inventory

Anchors: numbered footnote per section; the descriptor names the artifact (doc title, meeting, or channel plus date) and never a person; flat URL trailing an em-dash; bracketed-link Markdown disallowed in footnote bodies; URL omitted only when the source is an internal recording with no shareable link (the descriptor then stands alone, ending with a period). Dates appear when needed to locate the source (which thread, which meeting), not as attribution.

## Structural patterns

Some are invariants. Some are appropriate-when. Each pattern names which.

1. **Invariant — four-field header block.** Immediately after the `# <Title>` line, the doc carries exactly the four fields of Anchor 13, in order. This tightens `output-core` §Header, which governs the field semantics, the `<br>` endings and the banned revision fields. The Audience line names reader roles directly, not a vague descriptor like `internal`. *(Anchor 13.)*

2. **Invariant — fixed section ordering.** Problem → Pattern (or Mechanics) → Why it's blocked → Tracking → Footnotes. Optional middle sections (Cost callout, Related work, Sequence-of-events, Open questions) appear when the content warrants. Section names are bare nouns or noun phrases (`output-core` §Structure): `# Overview & Status`, `# Kiln Scheduling`, `# Glaze Inventory`. When the writeup spans multiple Google Doc tabs, the tab supplies the ordering signal and the in-doc heading repeats the bare topic name.

3. **Invariant — paraphrase + footnote for essential claims.** Critical claims are paraphrased into the prose stream as voiceless declarative sentences and footnoted at the sentence close. No `> blockquote` of transcribed speech and no `<Person> said:` lead-ins (for example, `> <Name> in the <thread>:` followed by a verbatim quote block). Substance gets paraphrased and evidence gets footnoted. The footnote pins the evidence; the prose carries the substance. *(Anchor 3.)*

4. **Invariant — Tracking + Footnotes as last two sections, in that order.** Tracking is the tracker ticket or work item that owns the problem. Footnotes is the numbered list at the end of each section (or the end of the doc for short writeups), with bodies in the Prose 13 format. *(Anchor 14.)*

5. **Appropriate-when — meta-tab + instance-tabs structure.** When a problem has N concrete instances sharing a meta-pattern, use Tab 1 = "Overview & Status" (unifying problem, classification, tracking and next steps) and Tabs 2..N+1 = one tab per instance. The meta-tab declares the shared pattern; instance tabs re-cite by reference, not re-statement. *(Anchors 1, 2.)*

6. **Appropriate-when — numbered Sequence-of-events.** When a multi-step process is non-obvious, lay it out as `Step N — <one-line headline>.` followed by labeled sub-bullets: `Trigger:`, `Created:`, `NOT created:`, `Output that must be captured:`. Surface negative space as explicitly as positive space. The labeled fields keep Anchor 5's form and are exempt from the two-sentence bullet limit. *(Anchor 5.)*

7. **Appropriate-when — Resource topology table.** When there is a topological asymmetry to surface. Standard three columns: Resource | Owner | Location. Close with a single sentence calling out the essential asymmetry.

8. **Appropriate-when — "Why this requires N separate <thing>" enumerator.** When a multi-step process is unavoidable, enumerate the independent properties that combine to make it so. One numbered point per property. Close with a "The combined consequence:" prose paragraph. *(Anchors 6, 7.)*

9. **Appropriate-when — Optimization-vs-blocker explicit separation.** When an optimization exists but does not unblock the essential problem, give the optimization its own section and state the gap in the section header, for example "Shared sheet (NOT a fix)". Use the parenthetical as a contract. *(Anchors 8, 10.)*

10. **Appropriate-when — "Best achievable flow today" section.** When the team has agreed on a workable-but-imperfect approach. Names the runs, steps and actors. Closes with explicit accounting of what was won and what was not ("The sign-in sheet and the paper count disappear, but the nightly walk-through remains."). *(Anchor 8.)*

11. **Appropriate-when — "Open questions / things to verify next" closer.** Bullet list of unresolved items, each phrased as a question. Sits before Tracking and Footnotes. Uncertainty goes here and never into body prose as an embedded caveat.

## Prose-level patterns

1. **Em-dashes for inline elaboration only.** Use one when the elaboration is non-optional context that a parenthetical would bury, at most one per sentence, and never as a general-purpose connector between clauses. Use a period, colon or semicolon otherwise. *(Anchor 1.)*

2. **Concrete identifiers always.** Service names, job IDs, version codes. Never "the main sheet" without naming it on first use. Code, PR and commit identifiers are hyperlinks under `output-core` §Links. *(Anchor 5.)*

3. **Declarative, decision-oriented register.** Present-tense indicative for facts and active voice for actions. The writeup is decision-oriented, not progress-oriented: no "we did X, Y and Z this quarter" status scaffolding. No first-person "I think"; author point of view is implicit. No hedging adverbs ("perhaps", "typically", "generally") without a concrete reason, and no embedded CYA caveats (put real uncertainty in Open questions). No "obviously", "clearly" or "as everyone knows", which disrespect the reader. No marketing prose ("leveraging", "synergy", "innovative", "best-in-class", "robust", "seamless"). *(Anchors 1, 2.)*

4. **Negation as a first-class clause.** "NOT created: any trip booking." Surface what is absent as a labeled bullet. ALL-CAPS NOT is reserved for cases where the reader's likely default assumption is wrong. *(Anchors 5, 10.)*

5. **Causal accounting in plain English.** "Because <constraints>, <conclusion>: <arrow notation>." Use arrows for sequences. "Because … the sequence is unavoidable" frames the conclusion.

6. **Properties-of-the-system language.** When the cost comes from how the work is arranged, say so: put the cause on the arrangement (the layout, the schedule, the rules) and leave the people who do the work out of it. This removes personnel blame and points at the decisive cause. *(Anchor 9.)*

7. **Recommendation-then-gap-named.** "<recommendation paraphrased without attribution> removes <X>. It does not remove <Y>." The footnote on the first sentence carries the source. *(Anchor 8; no `<Author>'s recommendation —` lead-in.)*

8. **Two-clause contrast.** "X is untouched, and Y is lighter." Used when one thing changed and one did not; surface both in one sentence. *(Anchor 8.)*

9. **Authored closing claim that travels.** Each section closes with one authored claim that names a concrete thing, such as "Nothing reorders an episode after release." These are the lines reused in slides, Slack and meeting openings. Identify them and foreground them. A traveling line is the writeup's own claim, sourced via footnote and not transcribed speech. No aphorisms and no sayings that only sound deep. *(Anchor 3.)*

10. **Retracted hypotheses appear in working pages only.** On investigation and reasoning pages, name the discarded position and the reason it was discarded as voiceless prose and cite the source via footnote. The page becomes a reasoning trail, not a conclusion list, without crediting or blaming an individual. An output deliverable never narrates a discarded hypothesis. *(Anchor 12; `output-core` §Current state only.)*

11. **Inline cost and constraint callouts as paragraphs, not tables.** A concrete effort or time figure, deferred alternatives and cross-team review requirements get one prose paragraph. *(Anchor 11.)*

12. **Causal-clause closer for new-actor introduction.** Name the one role everything must pass through: "<Named role> handles every one." Make humans-in-the-loop architectural, not incidental. *(Anchor 7.)*

13. **Footnote convention.** Footnotes are this voice's citation form.
    - Numbered sequentially per section (`[^1]`, `[^2]`, …), restarting at each top-level `# Section`.
    - The marker sits at the end of the sentence (after the period) where the substance leans on the source. If a paragraph leans on one source throughout, one marker at the paragraph close suffices.
    - Body format: `[^N]: <short descriptor without person-name> — <URL>`. Examples:
      - `[^N]: Weekly planning meeting recording.` (no URL: internal recording with no shareable link.)
      - `[^N]: Chat thread, #studio-ops — https://chat.example.com/threads/studio-ops/1001`
      - `[^N]: Studio Kiln Schedule Overview — https://docs.example.com/design/kiln-schedule`
    - Dates are kept only when needed to locate the source (which thread, which meeting), and removed from inline prose entirely.
    - A footnote body carries a flat URL after an em-dash, with no bracketed-link Markdown.
    - Owner columns in action tables, the Tracking entry and the doc's own author line are not footnoted. They are identifiers, not claim-carriers.
    - Footnote bodies obey `output-core` §Links: no wiki-internal pages and no links the audience cannot open.

## Worked snippet — before / after

### Before (generic engineering writing)

> The club is looking at ways to keep the lane timetable consistent across its three pools. There are some issues with how changes currently get posted, and we're considering a few options. One problem is that the noticeboards don't really support updates being pushed out automatically. We think we can probably handle this by leveraging a shared calendar, though there might be edge cases around last-minute changes. We're also potentially looking at text alerts, but those have some privacy concerns we need to work through. The plan is to write up the options and circulate for feedback.

### After (voice-compliant, with footnotes)

> The lane timetable changes in the club office but cannot reach the noticeboards at the three pools on the day of a change — only each pool's own staff can open a board.[^1]
>
> Two facts combine to force a manual step:
>
> Board access. Each noticeboard is locked, and the key sits with the pool's staff. Office volunteers can edit the master timetable but cannot open a board.
>
> Alert consent. The privacy policy prohibits text alerts to members who have not opted in, and most have not. The office cannot substitute alerts for the posted board.[^2]
>
> A shared calendar delivers the new times to every member who subscribes; it does not deliver the posting, which still needs a staff member and a key at each board. Subscribers see the change sooner, and the walk to the boards is as long as before.
>
> The board update is classified as manual. The walk comes from where the keys are held, and it would fall on any volunteer.
>
> [^1]: Chat thread, #pool-office — https://chat.example.com/threads/pool-office/2002
> [^2]: Committee meeting recording.

What changed: hedges removed; the two facts introduced as an enumerator with headline phrases; the tool's reach and its limit surfaced explicitly; a two-clause contrast defines what the calendar wins and what it leaves; the closer puts the cause on the arrangement; no speaker lead-ins or blockquoted speech; evidence pinned by footnote at the sentence close. The subject (swim-club lane timetables) shows the voice is portable, not tied to one domain.

## Validation checklist

Walk every item aloud before delivering an engineering summary draft, then walk the `output-core` checklist. Each item maps to the anchors and patterns above. Do not report item counts.

- [ ] **Doc opens with `# <Title>` followed by exactly four header lines: Author, Created, As of, Audience, with `<br>` ending every line except the last.** *(Anchor 13; Structural 1; `output-core` §Header.)*
- [ ] **Sections follow the fixed ordering, with Tracking and Footnotes last, in that order.** *(Structural 2, 4.)*
- [ ] **Problem statement is declarative, present-tense, and closes with a claim that names a concrete thing.** *(Anchor 1; Prose 3, 9.)*
- [ ] **Sub-cases (if any) appear as parallel one-sentence bullets.** *(Anchor 2; Structural 5.)*
- [ ] **Every essential claim is voiceless prose with a footnote marker at the sentence close. No blockquoted speech and no "<Name> said:" lead-ins.** *(Anchor 3; Structural 3.)*
- [ ] **Footnote bodies are `[^N]: <descriptor without person-name> — <URL>`, with dates only where needed to locate the source.** *(Anchor 14; Prose 13.)*
- [ ] **No hedge adverbs, marketing prose, first person, "obviously" or status-report scaffolding in body prose. Uncertainty sits in Open questions.** *(Prose 3; Structural 11.)*
- [ ] **Multi-step processes use the labeled `Trigger / Created / NOT created / Output to capture` form when warranted.** *(Anchor 5; Structural 6.)*
- [ ] **Topological asymmetries get a Resource topology table that closes with a one-sentence asymmetry callout.** *(Structural 7.)*
- [ ] **"Why this requires N steps" enumerators close with "The combined consequence:" prose.** *(Anchors 6, 7; Structural 8.)*
- [ ] **Optimization sections name the gap in the parenthetical header ("NOT a fix") and pair the recommendation with a gap-callout sentence and a two-clause contrast.** *(Anchors 8, 10; Structural 9; Prose 7, 8.)*
- [ ] **Operational pain is named as a structural property, not blamed on the people running the process.** *(Anchor 9; Prose 6.)*
- [ ] **The output names no discarded hypothesis, prior estimate or ruled-out approach.** *(Anchor 12; Prose 10.)*
- [ ] **Each section's closing claim is authored, voiceless, names a concrete thing, and is not an aphorism. At least one travels into slides, Slack or meeting openings.** *(Prose 9.)*
- [ ] **Each em-dash is inline elaboration, with at most one per sentence.** *(Prose 1.)*
- [ ] **Cost and constraint callouts are one prose paragraph each.** *(Anchor 11; Prose 11.)*

## Cross-references

Sibling rules in the voice-rules plugin:

- `output-core` — the shared contract: header, structure, links, current state, standalone, numbers and dates, formatting, precedence. This voice tightens the header (four fields) and adds nothing that loosens the core.
- `banned-phrases` — phrase-level companion. Scan every draft against it before delivery.
- `exec-voice` — the VP+ leadership rule. Audience-disjoint from this rule. When both could apply, `output-core` §Precedence decides.
- `personal-voice` — the author's own prose habits for solo-authored docs. When this rule also applies, this rule wins on structure.

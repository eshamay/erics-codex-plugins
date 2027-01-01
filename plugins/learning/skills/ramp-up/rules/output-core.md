---
name: output-core
source_lineage: vendored from voice-rules v1.0.0 rules/output-core.md (last_revised 2026-12-16) via scripts/vendor-into.sh; edit upstream, not here
---

# Output Core — Shared Contract

**Last revised: 2026-12-16** (v1.0.0: extracted from the three voice rules and the header rule so each voice states only what is its own).

Every document delivered to a reader follows this contract, whichever voice is in use. A voice rule may tighten any item here and may not loosen it. The core says nothing about first person or citation form: each voice owns those.

The core applies to outputs, design memos, briefs, READMEs, PR bodies and canvases. It does not apply to reply-tier chat, commit messages, code comments or runbook steps.

Phrase-level bans, and the AI-tell patterns (em-dash use, not-X-but-Y contrasts, dramatic closers), live in `banned-phrases` (§Patterns). Scan every draft against that file as well.

## Header

Every output opens with a metadata header directly under the `# <Title>` line.

- **Required fields, in this order:** `Author`, `Created`, `As of`.
- **Audience is required for outputs.** It names reader roles directly (`Backend Engineers, Support Leads, QA Owners`), never a vague label such as `internal`. It comes after `As of`.
- **Extra fields** (`Status`, `Companion doc`, `Draws on`, `Owner`) come after `Audience`. Keep each to one line.
- **Author** is a single name.
- **Created** is the date the document was first authored. It is static and never changes.
- **As of** is the date of the last substantive edit (new figures, changed findings, added or removed scope). Typo and formatting fixes do not move it. Update it in place and never narrate the edit.
- **No `Last revised`, `Updated`, `Last updated` or `Date` field.** Revision history lives in the shared-doc revision panel or git.
- **Line breaks.** Markdown collapses consecutive lines into one paragraph, so append `<br>` to every field line except the last. `<br>` renders in GitHub and GitHub Enterprise Markdown, Jekyll and MkDocs. Two trailing spaces get stripped by editors and formatters, and blank `>` lines add paragraph spacing, so use `<br>`.
- **Wrapper.** A header may sit in a `> [!NOTE]` alert, with `>` on every line. Plain stacked lines are equally valid. A voice rule may require one form.
- **A voice may tighten this.** The engineering voice allows exactly four fields: Author, Created, As of, Audience.

```markdown
**Author:** <Author Name><br>
**Created:** 2030-01-15<br>
**As of:** 2030-03-01<br>
**Audience:** Backend Engineers, Support Leads, QA Owners
```

## Structure

- **H2 headings are six words or fewer**, parenthetical caveat included. When a caveat would push a heading past six words, compress the topic words and keep the caveat.
- **Bare section names.** No `Section N —`, `Tab N:` or `Part N.` prefix. The table of contents carries the order, and the heading carries the topic.
- **Bullets are one or two complete sentences**, with subject, verb and period. No fragment bullets. A point that needs a third sentence is prose.
- **Bullets only for parallel items.** Running prose stays prose, and non-parallel points do not get chopped into bullets.
- **Bold marks a decisive claim**, not emphasis and not a label prefix on every bullet.

## Links

- **Durable hosted targets only:** a doc portal, hosted git, a shared Google Doc, a Slack permalink the audience can open. Never a local path, a personal drive, an ephemeral chat link, or a page the named audience cannot open. A source the audience cannot open is cited by descriptor alone, with no link.
- **No local paths anywhere.** No home-directory, absolute, temp or Windows drive paths, and no bare relative paths the reader cannot resolve. A bare filename with no containing link is the same problem.
- **Code, PR and commit references are hyperlinks that land on the cited state.**
  - Code line or range: `` [`example.py:10-12`](https://git.example.com/<org>/<repo>/blob/<sha-or-branch>/path/to/example.py#L10-L12) ``. Pin to a commit SHA when the claim depends on exact line numbers in a file that is changing. A branch is acceptable when the claim is conceptual.
  - PR: `[PR #123](https://git.example.com/<org>/<repo>/pull/123)`. When a specific diff line is claimed, link to the file view at that line.
  - Commit: `` [`abc1234`](https://git.example.com/<org>/<repo>/commit/abc1234) ``.
  - Build, artifact or dashboard: a durable URL, never a local artifact path.
- **Standard Markdown links only.** Use `[anchor text](https://...)`. No `[[wikilinks]]` or any double-bracket form outside frontmatter. A bare URL with no anchor text is correct only where a voice's citation form calls for it (for example a footnote body).
- **No wiki-internal links in any form.** An output never links to another page of the knowledge base it was drawn from (findings, concepts, sources, decisions, entities, other outputs). That covers `[[wikilinks]]`, relative paths and hosted-git URLs pointing at a sibling page, in body prose, Tracking, References and footnotes. State the substance in prose. External sources (Slack, meeting recordings, Google Docs, RFCs) are unaffected.
- **The document stands if every link is removed.** Links are supplements.
- **Slack text** follows `slack-voice` for link syntax.

## Current state only

An output states what is true now and nothing about how it got that way.

- **No history, decision-timeline or investigation narration.** Banned with or without a date: "resolved/closed/superseded on DATE", "previously X", "is now Y", "no longer Z", "used to be W", "the call confirmed", "first-pass framing said X; corrected to Y", "newly identified", "earlier draft", phase, round and iteration markers, agent fan-out names, and "remaining" when it implies a prior larger scope. The ban covers the narration of change itself.
- **Dates stay in two cases:** code-citation SHAs, and external-source dates needed to locate a source (which thread, which meeting). Dates of internal decisions, acceptances and investigation milestones go.
- **No discarded hypotheses or prior estimates** in an output. State the chosen approach and the current figure. (Working pages may record a ruled-out hypothesis as voiceless prose; outputs may not.)
- **In-place revisions change the text without narrating the change.** Move As of forward and stop there.
- **No "kept for lineage" sections.** No superseded-tracking table and no resolved or downgraded history section. If lineage matters, ask whether a separate standalone document should hold it.
- **No rationale or confidence sections that cite internal reasoning.** State the figure and what it covers and excludes. Where a requester asks for confidence, write plain prose stating the level and what it depends on, with no internal-doc names and no gap or risk IDs.
- **No process advertising.** "Checker-audit caveat", "accuracy guard" and "verified in round 2" are process artifacts. A claim in the document has already passed verification. A claim still under verification does not belong yet.

## Standalone

The reader may have no access to the source wiki, the author's checkout or the investigation.

- **No internal labels from working notes.** `F1`, `X-NEW-1`, `K4`, `Scenario A`, `Issue A`, `Skip-1` and internal document names ("the planning notes", "the scratch doc") mean nothing to the reader. Replace each with the substance it stands for. External identifiers stay: tracker work-item IDs such as `PROJ-1234`, CVE numbers, RFC numbers.
- **Tables key off a substantive headline**, not an internal token, in the leftmost column.
- **Define internal program and platform names for readers outside the owning org.** Gloss on first use or replace with the plain-language function. The Audience line decides which names count as internal: a name the audience uses daily needs no gloss.
- **First-use aliases.** When a thing has several names, list them on first reference so the reader recognizes them elsewhere.
- **No person as the source of a claim.** No "Per <Name>", "<Name> said", "<Name>'s recommendation", "Confirmed by <Name>". State the claim and cite the artifact. Names appear only in the Author field, an Owner column of an action table, and a Tracking entry.
- **No transcript timestamps** such as `(00:05:00)`.
- **Concrete first use.** "The system", "the platform" and "the pipeline" each get a named instance on first use.

## Numbers and dates

- **Effort and time first.** The default quantity is developer-quarters, person-months, releases or calendar dates. Currency figures (`$2M`, `$10K/month`, run-cost dollar lines) appear only when the requester or the host project opts in. This applies to prose, tables and footnotes. Verbatim source quotes on working pages are exempt.
- **Ranges, not point estimates**, when the figure is an estimate. State what the range covers and excludes.
- **One unit per quantity.** Do not mix person-months and developer-quarters for the same figure, and convert before stating.
- **Absolute dates.** Time-relative words ("recently", "currently", "ongoing", "as of now", "in progress", "soon") rot. Each becomes an absolute date or gets cut. Scan for them before delivery.

## Formatting

- **Callout taxonomy (GitHub alerts).** Wrap the short lead sentence of a section, not the whole section.

  | Alert | Use for |
  |---|---|
  | `> [!IMPORTANT]` | Bottom line, the single most important takeaway |
  | `> [!WARNING]` | Risks, blockers, why it is stuck, contradictions |
  | `> [!TIP]` | Recommendation, what would unblock this |
  | `> [!NOTE]` | Context, caveats, non-blocking asides |

- **At most one `[!IMPORTANT]` per document.** No back-to-back callouts. Prefix every line of a callout with `>`.
- **Mermaid only when it clarifies** flow, state, relationships or a decision better than three paragraphs. Never decorative.
- **No hard-wrapped prose.** One paragraph is one line in the source. Editors and renderers handle wrapping.
- **No emojis** unless the requester asks.
- **No nested `###` headers** where a voice rule says flat (executive).

## Precedence

When two voice rules could apply:

1. **Executive structure wins at the top level.** Recommendation or ask first, per the executive voice.
2. **Engineering voice governs body prose** underneath an executive structure.
3. **Personal voice governs sentence habits** underneath either. It never overrides a structural rule.

When no voice applies, the core and `banned-phrases` still do. These rules stack and each voice tightens the core. The core never gives way to a voice.

Where a rule in this file conflicts with an AI-tell pattern, the resolutions below hold for every voice:

- **Em-dashes.** Use them only for inline elaboration, at most one per sentence, and never as a general-purpose connector. Voices that prescribe them (engineering Prose 1) follow this limit.
- **Not-X-but-Y.** Allowed only to correct a named wrong cause, once per document. Banned as a rhetorical device. (The full pattern is in `banned-phrases` §Patterns.)
- **Closing lines.** One authored closing claim per section, and it must name a concrete thing. No aphorisms and no sayings that only sound deep.

## Checklist

Walk every item aloud before delivery. Do not report item counts.

- [ ] Header sits under the title with Author, Created, As of in order, then Audience, then any extra fields. `<br>` ends every field line except the last. No `Last revised`, `Updated` or `Date` field. Created is unchanged from first authorship. *(Header.)*
- [ ] Every H2 is six words or fewer and has no `Section N —`, `Tab N:` or `Part N.` prefix. *(Structure.)*
- [ ] Every bullet is one or two complete sentences, and bullets are used only for parallel items. *(Structure.)*
- [ ] Every link goes to a durable hosted source the named audience can open. Zero local paths. *(Links.)*
- [ ] Every code, PR and commit reference is a hyperlink that lands on the cited line or change. *(Links.)*
- [ ] No `[[wikilinks]]` and no link to any page of the source wiki, anywhere, including Tracking, References and footnotes. *(Links.)*
- [ ] The document stands alone if every link is removed. *(Links; Standalone.)*
- [ ] No history, decision-timeline or investigation narration, with or without a date. No discarded hypothesis or prior estimate. *(Current state only.)*
- [ ] No lineage section, no rationale or confidence section citing internal reasoning, no process-advertising caveat. *(Current state only.)*
- [ ] No internal labels, no undefined internal program names for outside readers, no person named as the source of a claim, no transcript timestamps. *(Standalone.)*
- [ ] Quantities are effort or time, ranges for estimates, one unit per quantity, no currency without opt-in. *(Numbers and dates.)*
- [ ] No time-relative word survives the date-rot scan. *(Numbers and dates.)*
- [ ] At most one `[!IMPORTANT]`, no stacked callouts, Mermaid only where it clarifies, no hard-wrapped prose, no emojis. *(Formatting.)*
- [ ] Em-dashes follow the limit, not-X-but-Y appears at most once and only to correct a named wrong cause, and each closing line names a concrete thing. *(Precedence.)*
- [ ] The draft was scanned against `banned-phrases`. *(Intro.)*

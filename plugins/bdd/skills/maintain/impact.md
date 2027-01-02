# Trace a change

## Establish impact before editing

1. Reopen current sources and inspect local edits. Compare the reported behavior with the existing promise. A defect leaves policy intact. Separate proposed and approved changes. Identify decisions that alter scope or acceptance and who owns them. Ask only where needed.
2. Find the authoritative text and its owner. Search links, rule terms and behavior across all consumers, including features with different names. For each, trace affected scenarios and outline rows through authoritative examples, bindings, fixtures, native test paths and case names or manual checks. Flag missing mappings, contradictory expectations and scope changes.
3. Compare review, implementation, verification and delivery records with current paths and revisions or fingerprints of the spec, shared rules, linked examples, checks and fixtures. Identify the artifact or relevant source and configuration including dirty and untracked changes, excluding result notes. HEAD alone is insufficient. Mark superseded conclusions stale in the change note. Preserve prior files and link earlier failures. For proposals, distinguish what *would* expire.
4. Before proposing retests, identify the affected outcome, who could be harmed and what current coverage misses. Reuse valid results. Limit retests to affected journeys and credible regressions, including a preserved contrast. Skip discretionary checks unless their results could change implementation or release. Preserve mandatory project checks, essential acceptance criteria, safety and authorization limits.

For example, if full workshops offer a waitlist, establish whether joining requires consent. Plan a retest for affected consumers. Declining should leave the visitor off the list and preserve the last seat holder's booking. If the agreement forbids preview requests, preserve that ban even for rejected attempts. Include attempted effects as well as final state.

### Triage post-delivery observations

On the next relevant BDD invocation, compare the observation with the original starting action, visible outcome and recorded candidate. Assess an ordinary defect against that promise, an external prerequisite failure at the boundary it affected, and an optional workflow using its own input and actions. A change to acceptance needs the agreement owner's decision. More than one assessment can apply. Handle an ordinary coding follow-up within its own authority without automatically starting or resuming a BDD run or maintenance.

For example, a gallery agreement starts with a listing URL and promises the expected image files. Candidate A recorded a refusal before discovery. The user separately saved a page and supplied its HTML to candidate B, which produced the expected files. Link the new observation to the original URL action, refusal and candidate A. Record the browser save, supplied HTML, expected files and pass on B as separate evidence. The refusal locates the failure at URL retrieval. Parser behavior for that attempt remains unknown. Keep A's evidence historical and direct readiness unresolved. Identify which conclusions need current evidence after the candidate changed. Use the supplied records offline and honor the existing stop rules.

An optional workaround can be offered or used within existing authority. Before replacing the promised URL action, obtain explicit owner agreement to the new trigger and authorization to revise the agreement. Preserve recoverable text of the prior promise and link its failure and candidate. Record the owner decision and map the revised scenarios to evidence for supplied HTML on the matching current candidate.

## Record history

For read-only or “show impact before editing”, return inline with zero project writes, including generated output. Otherwise save `bdd/features/<slug>/changes/<id>.md` under the app root. Use a stable kebab-case slug and next free date and sequence such as `2027-01-08-01`. Link dependencies and evidence relatively. Include compared identities, impact, open decisions, retests and recoverable old and new rule text or retrievable revisions. A hash alone cannot recover text. Use only shareable redacted summaries and synthetic examples. Omit private data, secrets, logs and machine paths.

Save and verify the proposed revisions and recoverable history in the new note first. Only with explicit authority revise the named `spec.md` or shared rule under `bdd/` after rechecking its original bytes. Preserve unrelated edits. Confirm the resulting text and verify changed links before marking the revision applied in this new note. Report partial writes accurately.

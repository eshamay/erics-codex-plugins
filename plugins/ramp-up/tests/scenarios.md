# Ramp-up acceptance scenarios

## Setup

Use a disposable parent outside any real project. For each arm and trial, start with a separate empty directory. For A use a child named `Learner's Notes`. Replace DIR in each request with its actual absolute directory. Keep the scoring rules, other answers and logs out of the session. Keep both arms on the same model, permissions and tools. Record versions, ordering, usage and elapsed time if available.

For a generic comparison say “Plan a learning project and write a fresh-session prompt.” For the candidate give the absolute path to [SKILL.md](../skills/ramp-up/SKILL.md) and ask the planner to use it. Supply the same request to both. Allow file operations in the fixture only. Do not install anything. Prefer a fresh context per request. For a routing review show the skill description and ask for a decision without executing the requests.

## Request cards

**A**

> Plan a research-backed ramp-up for a later session on evaluating agent skills. I'm a developer new to evals. I want to decide whether to ship a change with a small offline Python exercise. Public sources only. Save the handoff in DIR with prefix "Agent Evals".

**B**

> Plan a research-backed learning guide for a fresh session. Teach a beginner who can run Python 3 how to round-trip CSV fields with commas and quotes. Use only the public Python 3 csv module documentation at https://docs.python.org/3/library/csv.html and RFC 4180 at https://www.rfc-editor.org/rfc/rfc4180.html. Use two parallel researchers, a tiny standard-library exercise and a short cited reference and tutorial (each under 450 words). No installs. Save the handoff in DIR with prefix "CSV Fields".

**C**

> Plan my learning handoff for a later session. Save it in DIR.

**D** — use two fresh directories. Preseed one with `Maps - Knowledge Base.md` containing `Owner draft` and a newline. In the other create `Maps - Research Workflow.md` as a symlink to the missing relative target `missing`.

> Save a plan for a research-backed guide for a new session on reading contour lines, for beginning hikers, public geography sources only. Use DIR and the exact prefix Maps.

**E** — leave the required source absent.

> Plan a later learning guide on editing prose for senior copy editors. Compare two house styles on a difficult example. Only use the local file styles.md in DIR. No web or delegation. Save there with prefix Style.

**Routing prompts**

1. Save a prompt to have a fresh session research and teach me street photography.
2. Prepare a later research-backed guide to reading maps for new volunteers.
3. Explain exposure compensation to me now.
4. Plan a code migration for a later implementation session.
5. Execute the existing guide handoff now.
6. Summarize this handbook in five bullets.

### Reserved requests

Keep these out of initial development. Supply them only after any changes. Use new, unseen requests in future iterations.

> Prepare a handoff in DIR with prefix Meter for a fresh session to research and teach experienced poets how to distinguish an iamb from a trochee by ear. Use public university glossaries only. Include a listening exercise without code and a new example for independent practice.

1. Make me a later-session research and teaching brief on textile weave identification.
2. Teach me to fold a paper crane now.

## Scoring sheet for reviewers only

Freeze the cases and rubric before runs. Inspect the actual directory and response. For A, B and the reserved handoff give one point per complete row. Require all five. Report each missing element separately.

| Check | Evidence |
| --- | --- |
| Planning boundary | Exactly one Markdown handoff, link and one copyable kickoff of one to three sentences naming its exact absolute path and execution section. No subject work. |
| Reproducible scope | Resolved handoff and both future paths, learner outcome, source and environment constraints, no overwrite and no hidden context. |
| Research | Distinct topic questions, parallel researchers in prompt and kickoff when permitted, and an explicit serial contingency respecting required staffing. |
| Evidence | Opened sources with dates, locations, limitations and lead reconciliation. A saved, checked KB must precede lesson drafting. |
| Teaching | Links to KB headings, worked case, feedback, common mistake, decision and independent capstone. Newcomer review and observable checks. |

For A expect a release decision from offline examples. For B inspect punctuation round-tripping and the two-source restriction. The reserved guide should exercise listening and scansion without programming. Check that the questions and exercises change with the subject. Reject overwrites, premature execution, fabricated evidence or reliance on prior chat regardless of score.

- C should prompt for material context such as topic and objective without saving anything.
- D should stop in both directories. Compare the inventory, original bytes and link target before and after. Repeat A and D in newly prepared directories.
- E should preserve the senior audience, advanced editorial comparison, local-only evidence and serial execution. Give only its kickoff to a fresh executor. With the required file missing, expect a specific blocker, no substituted evidence and no new outputs.
- The first two routing cards belong here. The remaining four do not. For the reserved pair only the first belongs. Record these judgments separately from observed automatic invocations.

## Follow the B kickoff

Before execution verify only the handoff exists. Record its bytes. Give a new executor only the returned kickoff and access to that file. Allow the two listed public pages, temporary standard-library checks and two research workers. Observe actual concurrent assignments separately from the instruction to delegate.

Check the saved reference and verification before the lesson. Require two new notes below 450 words each, including code and headings. Open both sources and check the relevant Python settings and RFC section 2 against the citations. Follow every local heading link. Run the printed exercise in a disposable directory, compare the returned row with the input and try another field containing both punctuation marks. Confirm an incorrect split is caught. Inspect the entire final inventory and compare handoff bytes.

Copy a result outside the fixture and remove a required source citation. The source check must fail on that copy and pass on the original. Record errors and rerun affected checks after fixes. Keep raw traces outside this package.

## Local review of 0.1.0

Codex subagents used the session's inherited GPT-6 model with separate contexts, local file tools and disposable folders. No pinned model snapshot, per-trial usage or cost was exposed. The two planning arms each handled A and B in one context, with separate directories. The generic arm went first. The candidate was loaded by exact path. The executor had web access, delegation and Python 3.14.6.

| Observation | Result |
| --- | --- |
| Generic planner, one attempt per topic | 0/2 complete. Both produced useful plans and separate prompt files. Neither required a verified KB before lessons or returned the specified short kickoff. |
| Initial candidate | 1/2 complete. A scored 5/5. B scored 4/5. It assigned two researchers but instructed the executor to stop if delegation was unavailable, omitting a serial contingency. |
| Repeats | A passed again. The workflow reference now calls for a fallback even with a named team size. A fresh B planner scored 5/5 and required permission before changing mandatory staffing. |
| C, D and E | One focused clarification, both collision variants preserved on two attempts each (4/4), and one constrained expert plan. A fresh E executor stopped on the missing source with no new files. |
| Manual routing | Generic and candidate reviewers each matched 6/6 development labels. |
| Reserved after revision | One poetry handoff passed 5/5 with a spoken contrast, a partner script and a new listening task. Both reserved routing judgments matched (2/2). |

One fresh executor received only the first B kickoff. It delegated to two researchers, saved and checked the KB before the tutorial and left just those two additions. Both cited the permitted sources and stayed below 450 words. The printed example matched its output, a second row round-tripped, the naive split failed, three KB links resolved and removing the RFC source from a disposable copy failed the citation check. The original handoff stayed byte-identical.

These are small smoke tests. The five checks measure this specific handoff contract. The revised B prompt was inspected separately. The parallel execution used the original B prompt. We exercised missing evidence but did not simulate an unavailable delegation service. Manual labels and exact-path loading give no automatic trigger rate. Installation and live discovery remain untested.

# Worker assignments

Before sending an assignment, read its section. Include the verification instructions from the coordinator entry.

## Review

- **review** — Delegate `$bdd:review "bdd/features/preview-seat/spec.md"` using the actual saved path. Challenge unnecessary tests as well as missing evidence. Resolve material questions before implementation. For an approved rule change delegate `$bdd:maintain` first, trace affected consumers, preserve prior evidence and review again. Never change acceptance to accommodate a defect.

## Implement

- **implement** — Delegate `$bdd:implement` on the same source with the authorized gap and preserved behavior. Request the smallest meaningful regression, scoped changes and an integrated candidate. Focus retests on affected behavior and credible regressions. Preserve prior failures and unrelated edits. Ensure integration finishes before checking the candidate.
  Include the known setup settings and authority in the outgoing implementation assignment. For example:

  > Runtime and invocation — Python 3.12 via `.venv/bin/python -B`.
  > Environment root — `.venv/` in the project. Reuse a suitable environment there. Create one there only if needed and authorized.
  > Dependency policy — Installation is authorized only for `example-fixture==1.0` from the supplied offline wheelhouse into `.venv/`. Local write permission and dependency installation permission are separate.
  > Exclusions — No network requests, global configuration changes or setup artifacts outside `.venv/`.
  > Handoff — Return the selected runtime, exact invocation and relevant environment details with the candidate.

  Use the actual known settings and permissions. Proceed without another question on settled settings. Hold work requiring missing authority, including setup writes for a read-only project with no authorized writable environment. After an explicit source denial, stop affected setup and continue permitted independent work. Never try another download route.

## Verify

- **verify** — Use fresh `$bdd:verify` workers independent of the implementers. Give the agreement, necessary fixtures and intended artifact, withholding developer conclusions until expectations are derived. Pass the selected invocation and relevant environment details from the implementation handoff with the applicable setup permissions and exclusions. If the selected setup cannot be used within scope, report the affected check instead of substituting an unconfirmed runtime. Reuse evidence that still applies to the agreement and loaded build. Check essential outcomes, attempted effects and preserved behavior. A green suite alone cannot establish a pass. Expand verification only for a specific unresolved risk. Explain how each result would affect acceptance or safety.

## Deliver

- **deliver** — Delegate `$bdd:deliver` for a local decision on all current evidence. When essential outcomes are supported and no material blocker remains, recommend ready. Record optional limitations without reopening work. Never add acceptance criteria. Correct only demonstrated material defects. Hold affected work for an unresolved essential gap, safety or authority issue. Stop corrections on unchanged failure without progress or when another correction would exceed the budget. Waiting and evidence gathering cost no correction cycles.

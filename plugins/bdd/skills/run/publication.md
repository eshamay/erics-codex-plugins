# Publication worker

Perform **one** assignment after a current local ready decision. Standalone delivery ends at its local decision. For local-only work, make no publication attempts, including commits.

Use the coordinator’s scoped assignment and current owner authorization. Confirm the exact repository identity, destination, base, branch, candidate and allowed action. Apply the run’s source, write and denial rules to all tools and helpers. Check actual Git and provider configuration, including push URLs, hooks and implicit extra writes. Hold if effects or access extend outside scope.

Before acting, reconcile any previous attempt using durable local and provider records. Match the repository, source branch, target base and exact commit. Reuse confirmed results. A timeout or missing reply cannot establish that nothing happened. Never repeat an uncertain write. Check current permission for the exact action and target **immediately before each write**, even after a successful earlier assignment. A checkpoint grants no authority.

## Assignments

1. **commit** — Preserve the developer’s branch, index, unrelated edits and history. In an authorized isolated checkout or temporary index, commit only the reviewed changes on the intended ancestry. Exclude every feature’s local `runs/` records. Inspect the actual resulting commit and compare all relevant inputs to the verified candidate, including any reliance on omitted local files. Return `committed` with the full commit ID and actual candidate fingerprint. If inputs differ, require fresh independent verification of that clean commit and a new local ready decision before publication.
2. **audit** — Confirm the live destination base tip and source branch state through authorized reads. Use the destination’s actual base commit as the exclusion boundary. Never substitute a guessed tracking ref or local fork point. For each commit reachable from the candidate outside that base, inspect metadata and every changed path, mode and content against the authorized change. Include all parents, intermediate versions, deletions and binary content. Reject unrelated history even if the final diff is clean. Never rewrite history to pass. Run the local check below with independently reviewed IDs and allowed paths. Return `checked` only on complete review and a successful check. Include the full destination base commit as `base_tip` and the full remote branch commit or `absent` as `branch_tip`.
3. **push** — Require current ready and checked results for this exact commit. Compare the live destination and both tips against the saved audit before dispatch. Reuse a matching head. Hold on any other unexpected state or stale audit. Push only the audited commit to the one authorized branch with a normal explicit refspec. Exclude extra refs, tags and submodule pushes. Confirm the actual remote head independently before returning `pushed`.
4. **pr** — Verify the pushed head and intended base again. Reuse an exact matching open pull request. If none exists and creation is still authorized, create one scoped pull request. Confirm the open request, repository, head branch and commit, base, diff and URL through the provider before returning `opened` with its URL.

Every success includes `commit` as a full lowercase object ID. On failure return `blocked`, `unknown` or `denied` with a short reason slug. Immediately report any explicit denial and stop the affected scope across workers. Never retry through another route. Hold uncertain access until reconciled. Preserve valid local readiness and confirmed effects. If PR authority lapses after push, report the push and make zero creation attempts. Never force-push, merge, deploy or reverse an effect.

## Local history check

From the confirmed authorized repository root, invoke the bundled script by its checked path. Pass literal arguments, repeating `--approved` for each reviewed outgoing commit, including the candidate. Supply exact repository-relative filenames after `--`.

```text
python3 -B <skill>/scripts/history.py BASE_OID CANDIDATE_OID --approved CANDIDATE_OID -- seat.txt
```

The script reads local Git objects only. It checks the outgoing commit set, paths and object readability. The worker remains responsible for inspecting contents, verifying the live destination and establishing authority. Never generate approvals by blindly copying the commit list. Any nonzero exit, incomplete history, unreadable content or unknown target holds publication before push.

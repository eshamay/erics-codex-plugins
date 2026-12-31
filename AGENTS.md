# BDD v1 scope freeze

This rule applies only to work on the BDD plugin, including implementation, review, validation and testing. The goal is to publish the six existing interactive skills through main and make them available for everyday use.

- Finish only the approved access-denial correction and release steps. Do not create new features, requirements, test cases, suites, acceptance criteria, validation phases or infrastructure.
- Fix only confirmed critical defects that prevent installation, make a core skill unusable, cause unauthorized actions or data loss, or produce materially incorrect verification or delivery decisions.
- Defer noncritical defects, missing coverage, improvements and research to the owner's local BDD design backlog (`BACKLOG.md` outside this collection). A gap or newly discovered edge case alone cannot block release. Recording an item creates no work commitment.
- Reviewers may flag findings. Only the owner can change the scope or release criteria.
- The v1 gate consists of the existing offline checks, one focused critical-defect review, D01 and 05Q, with no confirmed critical defect left open. The previous validation matrices are retired for v1.
- Once those checks pass, request release approval. Do not add another validation milestone. Live trials, integration, publication and changes to a real installation require separate owner authorization. After release, stop until the owner requests further development.

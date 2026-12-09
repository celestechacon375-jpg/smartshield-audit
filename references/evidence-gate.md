# Evidence gate v0.2

For an authorized pre-release review, use the existing report template with:

- `review.revision`: actual target commit or independently computed snapshot ID, 40 or 64 lowercase hex characters.
- `review.max_rounds`: integer 2–20, default 5, subject to the owner's budget.
- `review.rounds`: sequential records with `number` (1-based), `revision`, `reviewer`, `method`, `evidence`, `new_findings` (nonnegative integer), and `tests_pass` (boolean). Use real review methods and real separate reviewer identities. Never invent identities.
- Each coverage entry additionally requires `revision` matching the release under review.
- Closed findings (`verified_fixed`, `false_positive`) additionally require `reviewer`, a distinct `verifier`, and `verification_revision` matching the release.

Run the gate with the trusted snapshot ID from outside the report. A Git commit ID alone does not describe uncommitted changes: use a verified clean snapshot or record an independently calculated snapshot ID. Never claim a dirty tree matches HEAD. If the target changes after verification, invalidate affected evidence. No automatic commits without authorization.

## Focused incremental review

For guidance and small fixes, review only the relevant scope and label the result partial. For repeated full reviews, compare the verified baseline and current changes, including dependencies, configuration, tests and affected trust boundaries. Reuse previous evidence only where the reviewer establishes it is still applicable and records why, then explicitly re-attest it to the current revision. Unknown impact or changed shared controls require broader review. No automated cache or diff analyzer is implemented. Never copy old revision labels to bypass missing review.

## Independent evidence

Use an available separate reviewer or a qualified human; reviewers work read-only during review. If independent review is not available, record that gap and do not invent distinct names. Correct only on an authorized reviewable working copy. For runtime validation, use explicit authorization, synthetic data, OS-enforced isolation, no network or host secrets, read-only source and toolchain, dedicated scratch and bounded resources. Without these controls, do not execute target-controlled code.

`review_gate.py` validates structural metadata and applies the original gate policy. It does not compute the snapshot, launch agents, verify evidence truth, enforce sandboxing, or perform a security scan. Exit 0 is not deployment authorization; owner review is required. Reports remain private, with redacted evidence only.

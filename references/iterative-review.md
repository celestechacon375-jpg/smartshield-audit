# Iterative adversarial defensive review

Think like a skeptical senior application-security reviewer: assume client input, identity claims and workflow state can be wrong. Question assumptions rather than trusting labels or a single scanner. Only assess the authorized project. Runtime checks require explicit approval and an isolated test target using synthetic data. Never attack live or third-party systems, evade monitoring, expose credentials or extract real user data.

## Review rounds

| Round | Objective | Evidence |
| --- | --- | --- |
| 1 | Inventory entry points, assets, data flows, trust boundaries and applicable controls. Establish test baseline. | Scope, control map, baseline results |
| 2 | Review code/configuration/dependencies with a fresh perspective. Check authorization invariants, state transitions, resource ownership and error handling. | Redacted findings, scanner scope and test results |
| 3 | Apply minimal fixes and verify independently. Revisit affected trust boundaries, test ordinary behavior and rejected actions with synthetic fixtures. | Patch paths, regression results, remaining risk |
| 4+ | Reassess high-impact controls and changes since the prior round. Use a distinct review method where useful; request independent review if available. | New findings or documented no-new-findings result |

For each round, select relevant controls and files instead of loading the entire project. Maintain a private ledger with round number, commit/diff identity, checked controls, findings, fixes and evidence. Deduplicate findings and reuse valid results for unchanged scope; invalidate evidence for affected areas after edits. A scanner failure, missing tool or untested applicable control is a gap. Never mark a vulnerability fixed without verification.

## Stop criteria

- Default budget: up to five review rounds, including verification. Respect a smaller user-approved budget and tool/time/token limits. Do not loop indefinitely or silently expand scope.
- Convergence requires two consecutive substantive review/verification rounds with no new confirmed findings, no unresolved high/critical findings or unresolved suspicions, required coverage evidenced, relevant regression checks passing and policy gate exit 0. Report and seek owner review of residual risks.
- If a new finding appears, reset the no-new-findings count; prioritize confirmed risks and repeat verification within budget. Repeating an identical scan against unchanged inputs alone is not a substantive round.
- If budget runs out, progress stalls, approval is missing, evidence is unavailable or a required check fails, stop and report INCOMPLETE or BLOCK as appropriate. Never declare production readiness solely because time ran out.
- The v0.2 review gate checks round metadata, distinct reviewer identifiers, current revision and base policy. It does not execute scans, prove independence or verify evidence truth. Treat these as human-review requirements. See `evidence-gate.md`.

## Report format

Round | methods/controls | new confirmed findings | fixes verified | remaining gaps | evidence references

Finish with stop reason, policy gate exit, unresolved risks, recommended next actions and explicit statement that deployment requires human approval.

# v0.3 planning tests

Executed 16 deterministic JavaScript checks in the development tool environment against the same pure functions published in `scripts/audit-plan.mjs`. Node's test runner, CLI wrapper, actual Claude Agent launches and TokenProxy/OpenCode calls were not executed in this environment. Prior Python gate tests are unchanged, not rerun here.

| Check | Result |
|---|---|
| full coverage | PASS |
| parallel cap | PASS |
| reserve verifier | PASS |
| small budget merges lanes | PASS |
| focused scope remains partial | PASS |
| reject unknown areas | PASS |
| reject duplicate areas | PASS |
| reject invalid budget | PASS |
| all results collected not release pass | PASS |
| missing result incomplete | PASS |
| partial worker incomplete | PASS |
| coverage gap incomplete | PASS |
| duplicates deduplicated at highest severity | PASS |
| duplicate result rejected | PASS |
| unknown finding severity rejected | PASS |
| partial cannot pass collection | PASS |

Reproduce equivalent checks: `node --test tests/test_orchestrator.mjs` (Node 22+). No token usage or vulnerability detection benchmark is claimed.

# Security review checklist
Use applicable checks only. ASVS 5.0 is a reference, not a certification claim.

- `auth`: password hashing via vetted libraries, session expiry/revocation, MFA when warranted, secure cookies, recovery and rate limits. Validate tokens server-side.
- `authorization`: deny by default; verify ownership, role and tenant isolation for every resource and action; tests with authorized and unauthorized identities.
- `input`: validate types, sizes and schemas on trusted side; parameterized SQL, safe rendering, CSRF where applicable, SSRF restrictions, safe file handling and command execution; verify business invariants.
- `secrets`: scan tracked code and history as appropriate, avoid logging values, verify environment configuration; owner rotates leaked secrets, removing a line is insufficient.
- `dependencies`: use lockfiles, scan known advisories, prioritize reachable issues, test compatible upgrades; no blind major upgrades or force fixes.
- `configuration`: check production debug, TLS, CORS, security headers, least privilege, container/IaC permissions, logging redaction and backups. Test target configuration without exposing services.
- `privacy`: minimize personal data, encrypt in transit and at rest as warranted, retention/deletion and permission checks; never use production data for tests.
- `business_logic`: validate server-side prices, amounts and ownership, atomic balances, idempotency, signed payment callbacks and anti-abuse limits when applicable.
- `regression`: test denied access, invalid input, failure paths and normal behavior; run build and existing relevant tests; verify fixes against baseline.

Additional platform considerations: mobile secure storage and permissions; desktop IPC and filesystem boundaries; AI prompt injection and tool permissions; cloud IAM and network isolation. Report gaps and tests not run. A confirmed issue is not fixed until verification succeeds. Severity should reflect impact, exposure and likelihood, not merely scanner labels.

Reference: https://owasp.org/projects/asvs/ ; https://owasp.org/www-project-mobile-application-security/ ; https://cheatsheetseries.owasp.org/

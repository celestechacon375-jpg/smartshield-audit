# Optional scanners
Check installed versions/help first. Use trusted pinned binaries and rules. Do not automatically install tools, execute project scripts, upload code or enable network. Local scanners can still fetch rules/advisories; ask before allowing that. Restrict scans to authorized paths. Keep reports outside the repo with restrictive permissions and redact before sharing with an agent. Never commit raw reports.

| Tool | Scope | Invocation example (check current CLI) |
|---|---|---|
| Gitleaks | Secrets in working tree | `gitleaks dir . --redact=100 --report-format json --report-path /private/audit/gitleaks.json` |
| Gitleaks | Git history | `gitleaks git . --redact=100 --report-format json --report-path /private/audit/history.json` |
| Trivy | Dependencies / config | `trivy fs --scanners vuln,misconfig --format json --output /private/audit/trivy.json .` |
| Semgrep CE | Static code patterns | `semgrep scan --config /path/to/trusted-local-rules --metrics=off --json --output /private/audit/semgrep.json .` |
| OWASP ZAP | Runtime web checks | Optional passive baseline against explicitly approved isolated test instance only. Confirm scope and effects; no live scanning. |

Create a private report directory first (replace `/private/audit` with an actual writable restricted directory). Some scanners return nonzero for findings; distinguish scanner failure from findings. Record version, scope, exit status and redacted evidence. Missing tools or outdated databases are coverage gaps, not a pass. Agent summarizes findings into the gate schema; no automatic importing or executing scanner output in v0.1.

Docs: https://github.com/gitleaks/gitleaks ; https://trivy.dev/ ; https://semgrep.dev/docs/ ; https://www.zaproxy.org/docs/

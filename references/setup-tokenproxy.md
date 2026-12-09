# First-use TokenProxy setup (Claude Code)

Run this decision flow when SmartShield is first invoked in Claude Code, before expensive audit work, and whenever TokenProxy is unavailable. Merely copying a Skill does not execute it. The setup-only invocation must not start an audit.

## Detect and reuse

1. Discover the trusted POSO TokenProxy MCP tools, especially `tokenproxy_status`, `tokenproxy_context` and `tokenproxy_worker_opencode` (use host tool discovery if definitions are deferred). If the server is known/trusted, permissions and storage configuration have been reviewed, and the workspace is approved, confirm status and root. Do not dump memory or logs.
2. If tools are unavailable, inspect the TokenProxy entry in Claude's MCP configuration and use the host's MCP status view (or `claude mcp get tokenproxy` after trusting the configured command, since status checks may start the server). Distinguish missing registration, disabled/blocked server, failed connection and missing OpenCode. Respect managed policy. Never interpret failure alone as absence.
3. If already working, reuse it; no clone, reinstall, or extra global configuration. If configured but unhealthy, offer repair of that installation with approval instead of replacing it. If only the worker is missing, offer the separately approved OpenCode installation documented by POSO.
4. If genuinely missing, automatically present one concise approval request: "TokenProxy from POSO is missing. May I download the reviewed revision of POSO, build only TokenProxy, and register its local MCP in Claude Code?" Specify the destination and scope. After approval, carry out the steps below using the available host terminal, observing each result. If denied/unavailable, continue with native bounded agents and report TokenProxy skipped. Do not keep asking.

## Install only the necessary component

Official upstream: https://github.com/juanmanuel767/poso
Reviewed source revision: `df85b462f79592a72b04727dd2b325eda2b7de96`
Requirements: Git, Node.js >=22.5, npm, Claude Code; OpenCode is optional for context-only use and necessary for worker delegation. Check versions first. Never use sudo, download arbitrary mirrors, bypass host permissions, auto-update to an unreviewed revision or install a dependency silently.

POSO's full `instalar.sh` modifies global Claude hooks, response rules and OpenCode configuration. SmartShield defaults to installing **only TokenProxy**. Full POSO installation requires a separate explicit request/approval and inspection of the installer. Do not run `instalar.sh --si`.

Linux/macOS example, executed in steps after approval (use appropriate native commands on Windows):

```bash
POSO_DIR="$HOME/.local/share/smartshield/poso"
mkdir -p "$HOME/.local/share/smartshield"
# Only when POSO_DIR does not already exist.
git clone --no-checkout https://github.com/juanmanuel767/poso.git "$POSO_DIR"
git -C "$POSO_DIR" checkout --detach df85b462f79592a72b04727dd2b325eda2b7de96
git -C "$POSO_DIR" rev-parse HEAD
```

Compare HEAD to the pinned revision. If a directory already exists, do not overwrite, reset, or delete it: inspect its origin, revision and working tree; reuse a trusted compatible installation or obtain approval for a separate destination. Stop on a failure. Review source, package-lock.json, package.json scripts, dependencies and expected filesystem/network access before building; a pin is not a security certification. Run installation/build only in an approved controlled setup environment, without project secrets or unnecessary credentials. Package registry access needs approval. If lifecycle scripts are needed, review and approve separately.

```bash
cd "$POSO_DIR/tokenproxy"
npm ci --ignore-scripts
npm run build
test -f dist/mcp-server.js
```

Run each command separately; stop on failure. The build must finish successfully. Do not fetch extra packages or alter global hooks as a fallback.

## Register and verify

From the approved target workspace (not the POSO source directory), with the absolute POSO path and after checking no existing TokenProxy entry conflicts:

```bash
claude mcp add --transport stdio --scope local tokenproxy -- node "$POSO_DIR/tokenproxy/dist/mcp-server.js"
claude mcp get tokenproxy
```

Local scope is the default for this protocol. Use `--scope user` instead only if the user explicitly approves availability across all projects. Do not auto-enable a disabled server, overwrite another MCP entry, or expose the unauthenticated loopback HTTP API. Do not persist a fixed target root across unrelated projects. Check configuration and root every time before using memory/worker tools. See [Claude MCP documentation](https://code.claude.com/docs/en/mcp).

Reconnect or restart Claude Code if needed. Verify the actual MCP connection and tool availability, then use `tokenproxy_status` against the approved project. Verify that root and storage are correct; inspect untrusted project-local config before invoking tools. Use `tokenproxy_context` only for a sanitized approved context. If OpenCode is unavailable, report context-only mode; ask separately before invoking `tokenproxy_install_opencode` or installing a model provider. Do not launch a worker as an installation test. Worker operations still require the isolation and provider/data-sharing approvals in [tokenproxy.md](tokenproxy.md).

Report one short outcome: READY, CONTEXT_ONLY, RECONNECT_REQUIRED, SKIPPED or FAILED, with the concrete reason. Never claim installation/connection success from command output alone; verify tools in the actual host session.

## Expected behavior (acceptance scenarios, not executed integration tests)

| Situation | Expected action |
| --- | --- |
| Trusted TokenProxy connected | Reuse; no download |
| Configured but disconnected | Diagnose, approved repair or reconnect |
| Missing; user approves | Clone pinned POSO, review, build component, register and verify |
| Missing; user declines | Native agent fallback |
| Node version insufficient | Explain prerequisite; no automatic upgrade |
| Existing install directory | Reuse if verified or choose approved separate location |
| Build fails or MCP tools absent | Stop setup; report FAILED or RECONNECT_REQUIRED |
| OpenCode missing | Context-only; separate installation approval |

This protocol is agent-driven; it is not a shell hook and does not run during a plain file copy. No end-to-end installation test has been performed by this repository update.

# MCP Execution & Auth

This plugin connects to `https://creatly.ai/api/agent/mcp/v3` using Streamable HTTP MCP with standard OAuth. Codex manages browser sign-in, PKCE, token storage, and automatic refresh. Never read credential files or ask the user for passwords, cookies, or tokens.

## OAuth Connection

- On first use, let Codex trigger OAuth so the user signs in to `creatly.ai` and selects a workspace.
- Reuse the active connection across tasks and restarts. Verify the bound account and workspace from real responses (such as `authorizationContext` in `listProjects`).
- When the user asks to connect or reconnect, initiate the host connection flow **once**. If Codex has already opened the browser or is waiting for callback, wait without launching a second connection or adding a manual MCP entry.

## Tool Calls & Error Handling

Inspect the live `inputSchema` from the active `creatly` MCP server before writing arguments. Pass parameters flat as defined by the live schema.

| Condition | Action |
| --- | --- |
| `401` | Let Codex refresh the token automatically; reconnect only if Codex explicitly prompts for auth. |
| `403` | Check workspace/resource permissions; do not repeatedly re-login. |
| `invalid_client` / `invalid_grant` | Report the exact OAuth error code and ask the user to reconnect once. |
| `429`, `5xx`, stream timeout | Keep the connection, retry reads with backoff, and query existing state before retrying writes or generations. |
| `invalid_arguments` | Re-check the live `inputSchema`, fix the mismatched/missing field, and retry once. |
| Version conflict | Re-read the affected nodes, preserve recent user edits, and reapply the requested change. |

Include tool name, field, error code, message, and `traceId` (if present) when reporting failures; never expose tokens or signed URLs.

---
name: mcp-server-scaffold
description: Build, validate, and live-smoke-test stdio Model Context Protocol (MCP) servers with zero-dependency JSON-RPC 2.0 probing. Use whenever a developer wants to create a new MCP server, expose local scripts/APIs as MCP tools, or verify an existing stdio MCP server handshake and tool schemas before publishing.
---

# MCP Server Scaffold & Live Smoke Test

Use this skill to design, implement, and verify a clean stdio **Model Context Protocol (MCP)** server without guessing whether the JSON-RPC handshake or tool schemas actually work.

## Workflow

1. **Define 1–5 Focused Tools**:
   - Prefer narrow, deterministic tools with clear `name` (`snake_case`), concise `description`, and strict JSON Schema `inputSchema` (`type: "object"`, `properties`, `required`).
   - Keep `stdout` strictly reserved for newline-delimited JSON-RPC 2.0 messages — send all logs and diagnostics to `stderr`.
2. **Implement Required MCP Lifecycle**:
   - `initialize` → respond with `protocolVersion`, `capabilities: { tools: {} }`, and `serverInfo: { name, version }`.
   - `notifications/initialized` → accept silently (no response).
   - `tools/list` → return `{ tools: [...] }`.
   - `tools/call` → validate arguments, return `{ content: [{ type: "text", text: "..." }], isError: false }` (or `isError: true` with actionable error message on bad inputs).
3. **Run the Live Smoke Test (`scripts/smoke_test_mcp.py`)**:
   ```bash
   python3 scripts/smoke_test_mcp.py -- <server-command> [args...]
   ```
   Optionally test a real tool call end-to-end:
   ```bash
   python3 scripts/smoke_test_mcp.py \
     --call-tool my_tool \
     --args '{"query": "hello"}' \
     -- node dist/server.js
   ```
4. **Verify Client Config Readiness**:
   - Never hardcode API keys in `claude_desktop_config.json` or `.mcp.json`; pass them via `env` placeholders.
   - Pair with [`@asha7771111/mcp-doctor`](https://github.com/asha7771111-crypto/mcp-doctor) (`npx -y @asha7771111/mcp-doctor --probe`) to audit full client configs and catch leaked tokens.

## Output Contract

When finishing an MCP server task, always report:
- The exact command used to launch the stdio server.
- The `smoke_test_mcp.py` verification result (handshake protocol version, server info, validated tool count, and optional `tools/call` check).
- A copy-paste MCP client config snippet using placeholder env vars.

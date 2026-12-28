#!/usr/bin/env python3
"""Zero-dependency stdio MCP Server live smoke tester (JSON-RPC 2.0)."""
from __future__ import annotations

import argparse
import json
import select
import subprocess
import sys
import time
from typing import Any


def _send(proc: subprocess.Popen[str], payload: dict[str, Any]) -> None:
    assert proc.stdin is not None
    proc.stdin.write(json.dumps(payload, separators=(",", ":")) + "\n")
    proc.stdin.flush()


def _read_response(proc: subprocess.Popen[str], expected_id: int, timeout: float) -> dict[str, Any]:
    assert proc.stdout is not None
    deadline = time.monotonic() + timeout
    fd = proc.stdout.fileno()
    buf = ""
    while time.monotonic() < deadline:
        remaining = max(0.05, deadline - time.monotonic())
        ready, _, _ = select.select([fd], [], [], remaining)
        if not ready:
            continue
        line = proc.stdout.readline()
        if not line:
            break
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            buf += line + "\n"
            continue
        if isinstance(msg, dict) and msg.get("id") == expected_id:
            return msg
    stderr_out = ""
    if proc.stderr is not None:
        try:
            if proc.poll() is not None:
                stderr_out = proc.stderr.read().strip()
        except OSError:
            pass
    detail = f" (stderr: {stderr_out[:240]})" if stderr_out else ""
    extra = f" (non-JSON stdout: {buf[:160]})" if buf else ""
    raise TimeoutError(f"Timed out waiting for JSON-RPC response id={expected_id}{detail}{extra}")


def validate_tools(tools: list[Any]) -> list[str]:
    issues: list[str] = []
    seen: set[str] = set()
    for idx, tool in enumerate(tools):
        if not isinstance(tool, dict):
            issues.append(f"Tool #{idx} is not an object")
            continue
        name = tool.get("name")
        if not isinstance(name, str) or not name.strip():
            issues.append(f"Tool #{idx} missing non-empty 'name'")
        elif name in seen:
            issues.append(f"Duplicate tool name: '{name}'")
        else:
            seen.add(name)
        desc = tool.get("description")
        if not isinstance(desc, str) or len(desc.strip()) < 8:
            issues.append(f"Tool '{name or idx}' has missing or overly short 'description'")
        schema = tool.get("inputSchema")
        if not isinstance(schema, dict) or schema.get("type") != "object":
            issues.append(f"Tool '{name or idx}' inputSchema must be a JSON Schema object with type='object'")
    return issues


def smoke_test_server(
    command: list[str],
    timeout: float = 10.0,
    call_tool: str | None = None,
    call_args: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if not command:
        raise ValueError("Server command must not be empty")

    proc = subprocess.Popen(
        command,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )
    try:
        # 1. initialize
        _send(proc, {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "agent-skills-smoke-test", "version": "1.0.0"},
            },
        })
        init_resp = _read_response(proc, 1, timeout)
        if "error" in init_resp:
            return {"ok": False, "stage": "initialize", "error": init_resp["error"]}

        init_result = init_resp.get("result", {})
        server_info = init_result.get("serverInfo", {})
        protocol_version = init_result.get("protocolVersion", "unknown")

        # 2. notifications/initialized
        _send(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})

        # 3. tools/list
        _send(proc, {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        list_resp = _read_response(proc, 2, timeout)
        if "error" in list_resp:
            return {
                "ok": False,
                "stage": "tools/list",
                "serverInfo": server_info,
                "protocolVersion": protocol_version,
                "error": list_resp["error"],
            }

        tools = list_resp.get("result", {}).get("tools", [])
        schema_issues = validate_tools(tools)

        tool_call_result: dict[str, Any] | None = None
        if call_tool:
            _send(proc, {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": call_tool, "arguments": call_args or {}},
            })
            call_resp = _read_response(proc, 3, timeout)
            if "error" in call_resp:
                return {
                    "ok": False,
                    "stage": "tools/call",
                    "serverInfo": server_info,
                    "protocolVersion": protocol_version,
                    "toolCount": len(tools),
                    "schemaIssues": schema_issues,
                    "error": call_resp["error"],
                }
            tool_call_result = call_resp.get("result", {})

        ok = len(schema_issues) == 0 and (
            tool_call_result is None or not bool(tool_call_result.get("isError"))
        )
        return {
            "ok": ok,
            "serverInfo": server_info,
            "protocolVersion": protocol_version,
            "toolCount": len(tools),
            "tools": [t.get("name") for t in tools if isinstance(t, dict)],
            "schemaIssues": schema_issues,
            "toolCallResult": tool_call_result,
        }
    finally:
        for stream in (proc.stdin, proc.stdout, proc.stderr):
            if stream is not None:
                try:
                    stream.close()
                except OSError:
                    pass
        try:
            proc.terminate()
            proc.wait(timeout=2)
        except Exception:
            proc.kill()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Live-probe a stdio MCP server (initialize + tools/list + optional tools/call)."
    )
    parser.add_argument("--timeout", type=float, default=10.0, help="Per-request timeout in seconds (default: 10)")
    parser.add_argument("--call-tool", default=None, help="Optional tool name to invoke via tools/call")
    parser.add_argument("--args", default="{}", help="JSON object of arguments for --call-tool")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="Server command after '--'")
    args = parser.parse_args(argv)

    cmd = list(args.command)
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        parser.error("Provide the stdio MCP server command after '--', e.g. -- node dist/server.js")

    try:
        parsed_args = json.loads(args.args)
        if not isinstance(parsed_args, dict):
            raise ValueError("--args must decode to a JSON object")
    except Exception as exc:
        print(f"Error parsing --args: {exc}", file=sys.stderr)
        return 2

    try:
        report = smoke_test_server(
            cmd,
            timeout=args.timeout,
            call_tool=args.call_tool,
            call_args=parsed_args,
        )
    except Exception as exc:
        report = {"ok": False, "stage": "runtime", "error": str(exc)}

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        status = "PASS" if report.get("ok") else "FAIL"
        info = report.get("serverInfo", {})
        name = info.get("name", "unknown")
        ver = info.get("version", "?")
        print(f"[{status}] MCP stdio smoke test — {name} v{ver} (protocol {report.get('protocolVersion', '?')})")
        if "tools" in report:
            print(f"  Tools ({report['toolCount']}): {', '.join(report['tools']) or '(none)'}")
        for issue in report.get("schemaIssues", []):
            print(f"  [SCHEMA] {issue}")
        if report.get("error"):
            print(f"  [ERROR] stage={report.get('stage')}: {report['error']}")
    return 0 if report.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())

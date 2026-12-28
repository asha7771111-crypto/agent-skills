#!/usr/bin/env python3
"""Zero-dependency GitHub PR review comment triager and reply table generator."""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

PRIORITY_ORDER = {"blocker": 0, "change-request": 1, "question": 2, "nit": 3}

BLOCKER_RX = re.compile(
    r"\b(bug|broken|crash|security|vulnerability|leak|race condition|must fix|blocker|fail(?:ing|s)?)\b",
    re.IGNORECASE,
)
NIT_RX = re.compile(
    r"\b(nit|nitpick|minor|typo|style|formatting|optional|non-blocking|tiny)\b",
    re.IGNORECASE,
)
CHANGE_RX = re.compile(
    r"\b(please|should|could you|change|rename|remove|replace|add|update|avoid|use .+ instead|suggest)\b",
    re.IGNORECASE,
)


def classify_comment(body: str) -> str:
    text = body.strip()
    if BLOCKER_RX.search(text):
        return "blocker"
    if NIT_RX.search(text):
        return "nit"
    if CHANGE_RX.search(text):
        return "change-request"
    if "?" in text or "？" in text:
        return "question"
    return "change-request"


def _is_bot(author: str, user_type: str = "") -> bool:
    low = author.lower()
    return user_type.lower() == "bot" or low.endswith("[bot]") or low in {"dependabot", "renovate", "codecov", "coderabbitai"}


def normalize_comments(raw: Any, ignore_bots: bool = True) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if isinstance(raw, list):
        source = raw
    elif isinstance(raw, dict):
        source = []
        for key in ("comments", "reviews"):
            if isinstance(raw.get(key), list):
                source.extend(raw[key])
    else:
        raise ValueError("Input JSON must be a list of comments or a gh pr view object")

    for entry in source:
        if not isinstance(entry, dict):
            continue
        body = (entry.get("body") or "").strip()
        if not body:
            continue
        user = entry.get("user") or entry.get("author") or {}
        author = user.get("login", "unknown") if isinstance(user, dict) else str(user)
        user_type = user.get("type", "") if isinstance(user, dict) else ""
        if ignore_bots and _is_bot(author, user_type):
            continue

        path = entry.get("path") or "(general)"
        line = entry.get("line") or entry.get("original_line") or entry.get("position")
        severity = classify_comment(body)
        summary = " ".join(body.splitlines()).strip()
        if len(summary) > 110:
            summary = summary[:107] + "..."
        items.append({
            "id": entry.get("id", ""),
            "author": author,
            "path": path,
            "line": line,
            "severity": severity,
            "summary": summary,
            "url": entry.get("html_url") or entry.get("url") or "",
        })

    items.sort(key=lambda x: (PRIORITY_ORDER.get(x["severity"], 9), x["path"], x["line"] or 0))
    return items


def render_markdown(items: list[dict[str, Any]]) -> str:
    if not items:
        return "No actionable review comments found."

    counts: dict[str, int] = defaultdict(int)
    for it in items:
        counts[it["severity"]] += 1

    lines = [
        f"# PR Review Triage ({len(items)} items)",
        "",
        f"- Blockers: **{counts['blocker']}** | Change requests: **{counts['change-request']}** | Questions: **{counts['question']}** | Nits: **{counts['nit']}**",
        "",
        "## Action Checklist",
        "",
    ]
    for idx, it in enumerate(items, 1):
        loc = f"`{it['path']}:{it['line']}`" if it["line"] else f"`{it['path']}`"
        lines.append(f"- [ ] **#{idx} [{it['severity']}]** {loc} (@{it['author']}): {it['summary']}")

    lines.extend([
        "",
        "## Reply Template",
        "",
        "| # | Location | Feedback | Status / Commit |",
        "| --- | --- | --- | --- |",
    ])
    for idx, it in enumerate(items, 1):
        loc = f"`{it['path']}:{it['line']}`" if it["line"] else f"`{it['path']}`"
        safe_summary = it["summary"].replace("|", "\\|")
        lines.append(f"| {idx} | {loc} | {safe_summary} | Fixed in `<commit-sha>` |")

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Triage GitHub PR review comments into a prioritized checklist.")
    parser.add_argument("input", help="Path to PR comments JSON file (or '-' for stdin)")
    parser.add_argument("--include-bots", action="store_true", help="Include bot comments instead of filtering them out")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON instead of Markdown")
    args = parser.parse_args(argv)

    raw_text = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
    data = json.loads(raw_text)
    items = normalize_comments(data, ignore_bots=not args.include_bots)

    if args.json:
        print(json.dumps({"total": len(items), "items": items}, indent=2, ensure_ascii=False))
    else:
        print(render_markdown(items))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

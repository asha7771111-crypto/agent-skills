#!/usr/bin/env python3
"""Zero-dependency Conventional Commits changelog & GitHub Release notes builder."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

CONV_RX = re.compile(r"^(?P<type>[a-zA-Z]+)(?:\((?P<scope>[^)]+)\))?(?P<breaking>!)?:\s*(?P<desc>.+)$")

SECTION_MAP = {
    "feat": "Added",
    "fix": "Fixed",
    "docs": "Documentation",
    "refactor": "Changed & Refactored",
    "perf": "Changed & Refactored",
    "test": "Maintenance & Tests",
    "chore": "Maintenance & Tests",
    "ci": "Maintenance & Tests",
    "build": "Maintenance & Tests",
}

SECTION_ORDER = [
    "Breaking Changes",
    "Added",
    "Fixed",
    "Changed & Refactored",
    "Documentation",
    "Maintenance & Tests",
    "Other",
]


def parse_commit_lines(lines: list[str]) -> dict[str, list[dict[str, str]]]:
    """Parse lines formatted as '<short_sha>|<subject>' into categorized sections."""
    buckets: dict[str, list[dict[str, str]]] = defaultdict(list)
    for raw in lines:
        raw = raw.strip()
        if not raw or "|" not in raw:
            continue
        sha, subject = raw.split("|", 1)
        sha = sha.strip()
        subject = subject.strip()
        if not subject:
            continue
        m = CONV_RX.match(subject)
        if m:
            ctype = m.group("type").lower()
            scope = m.group("scope") or ""
            desc = m.group("desc").strip()
            breaking = bool(m.group("breaking"))
            entry = {"sha": sha, "scope": scope, "description": desc, "type": ctype}
            if breaking:
                buckets["Breaking Changes"].append(entry)
            section = SECTION_MAP.get(ctype, "Other")
            buckets[section].append(entry)
        else:
            buckets["Other"].append({"sha": sha, "scope": "", "description": subject, "type": "other"})
    return dict(buckets)


def render_release_markdown(
    version: str,
    buckets: dict[str, list[dict[str, str]]],
    release_date: str | None = None,
) -> str:
    date_str = release_date or dt.date.today().isoformat()
    clean_ver = version.lstrip("v") if version.startswith("v") else version
    lines = [f"## [{clean_ver}] - {date_str}", ""]

    any_written = False
    for section in SECTION_ORDER:
        entries = buckets.get(section)
        if not entries:
            continue
        any_written = True
        lines.append(f"### {section}")
        for item in entries:
            prefix = f"**{item['scope']}**: " if item["scope"] else ""
            lines.append(f"- {prefix}{item['description']} (`{item['sha']}`)")
        lines.append("")

    if not any_written:
        lines.append("- Maintenance update (no commits matched).")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def _git(repo: Path, args: list[str]) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"git {' '.join(args)} failed")
    return proc.stdout


def collect_commits(repo: Path, since: str | None = None, limit: int = 30) -> list[str]:
    rev_range: list[str] = []
    if since:
        rev_range = [f"{since}..HEAD"]
    else:
        try:
            latest_tag = _git(repo, ["describe", "--tags", "--abbrev=0"]).strip()
            if latest_tag:
                rev_range = [f"{latest_tag}..HEAD"]
        except RuntimeError:
            rev_range = [f"-n{limit}"]
    out = _git(repo, ["log", *rev_range, "--pretty=format:%h|%s"])
    return [line for line in out.splitlines() if line.strip()]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate Keep-a-Changelog Markdown from git commits.")
    parser.add_argument("--repo", default=".", help="Path to git repository (default: .)")
    parser.add_argument("--version", default="Unreleased", help="Target version label (e.g. v1.2.0)")
    parser.add_argument("--since", default=None, help="Base tag/ref (default: auto-detect latest tag)")
    parser.add_argument("--limit", type=int, default=30, help="Fallback commit count if repo has no tags")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    repo = Path(args.repo).resolve()
    try:
        commit_lines = collect_commits(repo, since=args.since, limit=args.limit)
    except Exception as exc:
        print(f"Error reading git history: {exc}", file=sys.stderr)
        return 2

    buckets = parse_commit_lines(commit_lines)
    if args.json:
        print(json.dumps({"version": args.version, "commitCount": len(commit_lines), "sections": buckets}, indent=2, ensure_ascii=False))
    else:
        print(render_release_markdown(args.version, buckets))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

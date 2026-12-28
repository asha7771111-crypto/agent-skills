#!/usr/bin/env python3
"""Offline open-source repository launch-readiness auditor (zero external dependencies)."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SECRET_PATTERNS = [
    ("OpenAI API key", re.compile(r"\bsk-(?:proj-|live-|test-)?[A-Za-z0-9_-]{20,}\b")),
    ("Anthropic API key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b")),
    ("GitHub Token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
]

SKIP_DIRS = {".git", "node_modules", "dist", "build", ".venv", "venv", "__pycache__", ".next"}


def _find_any(root: Path, candidates: list[str]) -> str | None:
    for name in candidates:
        if (root / name).exists():
            return name
    return None


def _has_tests(root: Path) -> bool:
    for d in ("tests", "test", "__tests__", "src/test", "spec"):
        if (root / d).is_dir():
            return True
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.is_file() and (".test." in p.name or ".spec." in p.name or p.name.startswith("test_")):
            return True
    return False


TEST_PATH_HINTS = ("test", "tests", "__tests__", "spec", "fixture", "fixtures", "demo")


def _is_test_or_demo_file(rel_path: Path) -> bool:
    parts = [part.lower() for part in rel_path.parts]
    name = rel_path.name.lower()
    if any(part in TEST_PATH_HINTS for part in parts[:-1]):
        return True
    return any(token in name for token in (".test.", ".spec.", "test_", "demo.", "fixture"))


def _scan_secrets(root: Path, max_files: int = 200, ignore_tests: bool = False) -> list[dict[str, str]]:
    hits: list[dict[str, str]] = []
    scanned = 0
    for p in root.rglob("*"):
        if scanned >= max_files:
            break
        if any(part in SKIP_DIRS for part in p.parts) or not p.is_file():
            continue
        rel = p.relative_to(root)
        if ignore_tests and _is_test_or_demo_file(rel):
            continue
        if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf", ".zip", ".wasm", ".lock"}:
            continue
        if p.stat().st_size > 200_000:
            continue
        scanned += 1
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for label, rx in SECRET_PATTERNS:
            if rx.search(text):
                hits.append({"file": str(rel), "type": label})
    return hits


def audit_repo(repo_path: Path, ignore_tests: bool = False) -> dict[str, Any]:
    """Audit *repo_path* and return a structured launch-readiness report with a 0-100 score."""
    root = repo_path.resolve()
    checks: list[dict[str, Any]] = []

    def add(check_id: str, title: str, passed: bool, weight: int, advice: str) -> None:
        checks.append({
            "id": check_id,
            "title": title,
            "passed": passed,
            "weight": weight,
            "advice": "" if passed else advice,
        })

    readme_name = _find_any(root, ["README.md", "readme.md", "README.rst"])
    readme_text = (root / readme_name).read_text(encoding="utf-8", errors="ignore") if readme_name else ""

    add("DOC-01", "README present", bool(readme_name), 15, "Add a clear README.md explaining what the project solves.")
    add(
        "DOC-02",
        "README has code/install snippet",
        "```" in readme_text,
        15,
        "Add a copy-paste Quick Start / installation code block in README.md.",
    )
    add(
        "DOC-03",
        "README has visual demo or screenshot",
        bool(re.search(r"(!\[.*?\]\(|<img\s)", readme_text, re.IGNORECASE)),
        15,
        "Add a terminal SVG, screenshot, or GIF in the first screenful of README.md to boost Star conversion.",
    )
    add(
        "GOV-01",
        "LICENSE file present",
        bool(_find_any(root, ["LICENSE", "LICENSE.md", "LICENSE.txt"])),
        15,
        "Add an open-source LICENSE (e.g. MIT or Apache-2.0).",
    )
    add(
        "GOV-02",
        ".gitignore present",
        (root / ".gitignore").exists(),
        5,
        "Add a .gitignore to prevent committing build artifacts or local env files.",
    )
    add(
        "GOV-03",
        "CHANGELOG or CONTRIBUTING present",
        bool(_find_any(root, ["CHANGELOG.md", "CONTRIBUTING.md"])),
        5,
        "Add CHANGELOG.md or CONTRIBUTING.md to signal active maintenance.",
    )
    add(
        "ENG-01",
        "Automated tests present",
        _has_tests(root),
        15,
        "Add at least a minimal offline test suite so contributors can verify changes safely.",
    )

    secret_hits = _scan_secrets(root, ignore_tests=ignore_tests)
    add(
        "SEC-01",
        "No hardcoded API keys/tokens detected",
        len(secret_hits) == 0,
        15,
        f"Remove potential hardcoded credentials in: {', '.join(h['file'] for h in secret_hits[:3])}",
    )

    score = sum(c["weight"] for c in checks if c["passed"])
    grade = "A" if score >= 90 else "B" if score >= 80 else "C" if score >= 65 else "D" if score >= 50 else "F"
    return {
        "repo": str(root),
        "score": score,
        "grade": grade,
        "passed": sum(1 for c in checks if c["passed"]),
        "total": len(checks),
        "checks": checks,
        "secret_hits": secret_hits,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit a repository for open-source launch readiness.")
    parser.add_argument("path", nargs="?", default=".", help="Path to the repository (default: .)")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument("--ignore-tests", action="store_true", help="Skip test/demo/fixture files during secret scanning")
    args = parser.parse_args(argv)

    target = Path(args.path)
    if not target.is_dir():
        print(f"Error: directory not found: {target}", file=sys.stderr)
        return 2

    report = audit_repo(target, ignore_tests=args.ignore_tests)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    print(f"Launch Readiness: {report['score']}/100 (Grade {report['grade']}) — {report['passed']}/{report['total']} checks passed")
    print(f"Repository: {report['repo']}\n")
    for c in report["checks"]:
        mark = "PASS" if c["passed"] else "FAIL"
        print(f"  [{mark}] {c['id']} {c['title']} ({c['weight']} pts)")
        if c["advice"]:
            print(f"         -> {c['advice']}")
    return 0 if report["score"] >= 65 else 1


if __name__ == "__main__":
    raise SystemExit(main())

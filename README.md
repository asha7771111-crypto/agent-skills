# 🧩 agent-skills

**Practical, script-backed Agent Skills (`SKILL.md` + zero-dependency Python CLIs) for Claude Code, OpenAI Codex CLI, Cursor, Antigravity, and Gemini CLI.**

[English](./README.md) · [简体中文](./README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/python%20deps-0-success.svg)](#included-skills)

![agent-skills terminal demo](./assets/demo.svg)

---

## Why These Skills?

Too many Agent Skills are wall-of-text prompts that hallucinate checks instead of running real tools. Every skill in this repo pairs a concise **`SKILL.md` workflow** with a **tested, zero-dependency Python CLI script** your agent can execute offline.

## Included Skills

| Skill | Executable Script | What It Solves |
| --- | --- | --- |
| **[`repo-launch-kit`](./skills/repo-launch-kit/SKILL.md)** | [`audit_repo.py`](./skills/repo-launch-kit/scripts/audit_repo.py) | Scores any local repo (`0–100`) for OSS launch readiness (README, quick start, visual demo, LICENSE, tests, leaked secrets with `--ignore-tests`) and drafts platform-native launch posts (Show HN, Reddit, V2EX, Juejin, X). |
| **[`mcp-server-scaffold`](./skills/mcp-server-scaffold/SKILL.md)** | [`smoke_test_mcp.py`](./skills/mcp-server-scaffold/scripts/smoke_test_mcp.py) | Scaffolds clean stdio MCP servers and live-probes any stdio MCP server via JSON-RPC 2.0 (`initialize`, `tools/list`, schema checks, and optional `tools/call`). |
| **[`pr-review-responder`](./skills/pr-review-responder/SKILL.md)** | [`triage_reviews.py`](./skills/pr-review-responder/scripts/triage_reviews.py) | Triages GitHub PR review comments (`gh api` / `gh pr view`) by priority (`blocker`, `change-request`, `question`, `nit`), filters bot noise, and generates a per-item resolution checklist & reply table. |
| **[`readme-svg-banner`](./skills/readme-svg-banner/SKILL.md)** | [`generate_banner.py`](./skills/readme-svg-banner/scripts/generate_banner.py) | Generates crisp, lightweight, dark-mode terminal SVG hero banners (`assets/demo.svg`) for any GitHub README without GIFs or design tools. |
| **[`changelog-release-notes`](./skills/changelog-release-notes/SKILL.md)** | [`build_release_notes.py`](./skills/changelog-release-notes/scripts/build_release_notes.py) | Parses Conventional Commits from `git log` between tags into clean Keep-a-Changelog Markdown and GitHub Release Notes automatically. |
| **[`visual-prompt-pipeline`](./skills/visual-prompt-pipeline/SKILL.md)** | [`validate_prompt_pack.py`](./skills/visual-prompt-pipeline/scripts/validate_prompt_pack.py) | Builds consistent multi-stage commercial AI visual prompt packs (e-commerce 4-stage pipeline, cinematic ad frames, Character IP → 3D vinyl toy) and validates lens/lighting/ratio/no-text guardrails. |
| **[`explainer-video-storyboard`](./skills/explainer-video-storyboard/SKILL.md)** | [`pacing_check.py`](./skills/explainer-video-storyboard/scripts/pacing_check.py) | Turns Chinese/English explainer scripts into Remotion-ready frame-timed `storyboard.json` (`30fps`/`60fps`) with speaking-duration estimates and visual-beat / text-density pacing checks. |
| **[`remotion-chart-scene`](./skills/remotion-chart-scene/SKILL.md)** | [`generate_chart_scene.py`](./skills/remotion-chart-scene/scripts/generate_chart_scene.py) | Generates animated, 16:9 broadcast-ready Remotion `.tsx` business & economics bar-chart scenes from structured JSON/CLI data with zero external chart dependencies. |

---

## Quick Install

### Using `npx skills` (Claude Code, Codex CLI, Cursor, etc.)

```bash
npx skills add asha7771111-crypto/agent-skills
```

### Manual Copy

Clone and copy any folder from `skills/<skill-name>` into your agent's skills directory (e.g. `~/.claude/skills/`, `~/.codex/skills/`, or `~/.gemini/config/skills/`):

```bash
git clone https://github.com/asha7771111-crypto/agent-skills.git
cp -r agent-skills/skills/repo-launch-kit ~/.claude/skills/
```

---

## Running Tests

All helper scripts use Python 3.9+ standard library only (zero `pip install` needed):

```bash
python3 -m unittest discover -s tests -v
```

## License

[MIT](./LICENSE)

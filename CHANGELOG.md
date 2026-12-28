# Changelog

All notable changes to `agent-skills` are documented here.

## [1.3.0] - 2026-12-28

### Added
- **`remotion-chart-scene` skill** + `scripts/generate_chart_scene.py`: zero-dependency 16:9 animated Remotion `.tsx` business & economics bar-chart scene generator (`spring()` + `interpolate()`).
- Expanded offline unit test suite to 9 tests (all passing with zero warnings).

## [1.2.0] - 2026-12-28

### Added
- **`readme-svg-banner` skill** + `scripts/generate_banner.py`: zero-dependency dark-mode terminal SVG hero banner generator for GitHub READMEs (dogfooded to create `assets/demo.svg`).
- **`changelog-release-notes` skill** + `scripts/build_release_notes.py`: Conventional Commits git history parser that outputs Keep-a-Changelog Markdown and GitHub Release Notes.
- Expanded offline unit test suite to 8 tests (all passing with zero warnings).

## [1.1.0] - 2026-12-28

### Added
- **`mcp-server-scaffold` skill** + `scripts/smoke_test_mcp.py`: live JSON-RPC 2.0 stdio MCP server smoke tester (`initialize`, `notifications/initialized`, `tools/list` schema validation, and optional `tools/call`).
- **`pr-review-responder` skill** + `scripts/triage_reviews.py`: GitHub PR review comment triager that filters bot noise, classifies severity (`blocker`, `change-request`, `question`, `nit`), and generates a prioritized checklist + reply table.
- **`--ignore-tests` flag** on `repo-launch-kit/scripts/audit_repo.py` so synthetic tokens in test/demo fixtures do not cause false-positive secret scan failures.

## [1.0.0] - 2026-12-28

### Added
- Initial release with 3 zero-dependency, script-backed Agent Skills:
  - `repo-launch-kit` (`scripts/audit_repo.py`)
  - `visual-prompt-pipeline` (`scripts/validate_prompt_pack.py`)
  - `explainer-video-storyboard` (`scripts/pacing_check.py`)

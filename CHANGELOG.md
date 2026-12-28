# Changelog

All notable changes to `agent-skills` are documented here.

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

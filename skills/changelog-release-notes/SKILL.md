---
name: changelog-release-notes
description: Parse git commit history (Conventional Commits) into clean Keep-a-Changelog Markdown and GitHub Release notes automatically. Use whenever a maintainer is preparing a version tag, updating CHANGELOG.md, or drafting GitHub Release notes without manual copy-pasting.
---

# Changelog & GitHub Release Notes Generator

Use this skill to turn real `git log` history into structured, accurate **Keep a Changelog** entries and **GitHub Release Notes** — zero external dependencies, zero invented features.

## Workflow

1. **Inspect Commits Since Last Tag** with `scripts/build_release_notes.py`:
   ```bash
   python3 scripts/build_release_notes.py --repo . --version v1.2.0 --since v1.1.0
   ```
   (Omit `--since` to auto-detect the latest git tag, or pass `--limit 20` if the repo has no tags yet.)
2. **Review Grouped Sections**:
   - `Breaking Changes` (`!` or `BREAKING CHANGE`)
   - `Added` (`feat`)
   - `Fixed` (`fix`)
   - `Documentation` (`docs`)
   - `Changed & Refactored` (`refactor`, `perf`)
   - `Maintenance & Tests` (`test`, `chore`, `ci`, `build`)
3. **Update `CHANGELOG.md` & Publish**:
   - Prepend the generated Markdown section to `CHANGELOG.md`.
   - Pass the same notes to `gh release create <version> --notes-file ...`.

## Output Contract

- Every bullet item must trace back to an actual commit SHA in the repository.
- Highlight breaking changes at the very top of the release notes.

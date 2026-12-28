---
name: pr-review-responder
description: Triage GitHub Pull Request review comments into a prioritized fix checklist and generate a clean per-item resolution reply. Use whenever an open-source contributor or maintainer receives PR review feedback and wants to resolve every comment systematically without missing a single item.
---

# PR Review Responder

Use this skill whenever a Pull Request receives review comments and you want to resolve every single item cleanly, verify with tests, and reply in a maintainer-friendly format.

## Workflow

1. **Fetch PR Comments**:
   Use `gh` CLI to export review comments to JSON:
   ```bash
   gh api repos/<owner>/<repo>/pulls/<pr-number>/comments > pr_comments.json
   ```
   (Or pass a JSON array exported from `gh pr view <num> --json reviews,comments`.)
2. **Triage with `scripts/triage_reviews.py`**:
   ```bash
   python3 scripts/triage_reviews.py pr_comments.json --ignore-bots
   ```
   The script classifies each review comment into `blocker`, `change-request`, `question`, or `nit`, groups items by file path, and outputs an actionable checklist plus a ready-to-fill PR reply table.
3. **Fix in Priority Order**:
   - Address `blocker` and `change-request` items first.
   - Keep commits atomic and scoped to the review feedback (avoid unrelated refactors).
   - Run the repository's full test & lint suite after applying all fixes.
4. **Reply Transparently**:
   - Paste the generated resolution table back on the PR, citing the exact commit SHA for each resolved item.
   - If you intentionally defer a `nit`, explain why politely in one sentence.

## Output Contract

- Never mark a review item as resolved until the code change is committed and tests pass.
- Include the exact commit hash and test summary in the final PR comment.

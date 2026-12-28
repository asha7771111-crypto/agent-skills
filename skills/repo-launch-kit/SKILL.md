---
name: repo-launch-kit
description: Audit any GitHub repository for open-source launch readiness (README, LICENSE, tests, demo visuals, leaked secrets) using an offline Python script, fix blockers, and generate community-specific launch posts (Show HN, Reddit, V2EX, Juejin, X) without AI hype.
---

# Repo Launch Kit

Use this skill whenever the user wants to prepare a local repository for a public GitHub launch, improve Star conversion, or draft authentic community announcement posts.

## Workflow

1. **Run the offline launch audit script first** (never guess what files exist):
   ```bash
   python3 scripts/audit_repo.py /path/to/repo
   ```
   Add `--json` for machine-readable output.

2. **Fix high-impact launch blockers** before writing promo copy:
   - Missing `LICENSE` or `.gitignore`
   - `README.md` missing a Quick Start command, install snippet, or visual demo (`assets/*.svg` / `.png` / `.gif`)
   - No automated tests or CI configuration
   - Any potential hardcoded secret flagged by the scanner

3. **Draft platform-native launch posts** tailored to each audience (never copy-paste the same hype-filled text everywhere):
   - **Hacker News (`Show HN`)**: Plain-spoken, technical, lead with the concrete problem and design tradeoffs; zero emojis or marketing buzzwords.
   - **Reddit (`r/programming`, `r/mcp`, `r/LocalLLaMA`, etc.)**: Problem → minimal working example → honest limitations → ask for specific feedback.
   - **V2EX (`/go/create`) & 掘金**: Real pain point story, architecture highlight, 1-line try command, and terminal screenshot.
   - **X / Twitter**: 1 crisp hook + 3 scannable bullet points + repo link + demo image.

## Quality Guardrails

- Never invent benchmark numbers, user counts, or fake testimonials.
- Every command in the README and launch posts must be verified against the actual repo.
- Avoid generic AI-slop openers ("In today's fast-paced world...", "Revolutionary game-changer...").

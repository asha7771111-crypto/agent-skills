---
name: readme-svg-banner
description: Generate crisp, lightweight, dark-mode terminal SVG hero banners (assets/demo.svg) for GitHub READMEs with zero external dependencies. Use whenever a developer wants a clean visual demo or terminal preview in the first screenful of a README without recording heavy GIFs or using design tools.
---

# README Terminal SVG Banner Generator

Use this skill to give any open-source repository an instant, crisp, Retina-sharp **dark-mode terminal SVG banner** (`assets/demo.svg`) that loads fast on GitHub and improves first-impression Star conversion.

## Workflow

1. **Choose 4–8 High-Signal Lines**:
   - Line 1: The copy-paste install or run command (prefix with `$ `).
   - Lines 2–6: Real, concise CLI output showing `[PASS]` / `[WARN]` / key metrics or grades.
   - Keep each line under ~76 characters so the SVG stays readable on desktop and mobile.
2. **Generate the SVG with `scripts/generate_banner.py`**:
   ```bash
   python3 scripts/generate_banner.py \
     --title "my-tool — terminal demo" \
     --subtitle "Zero-dependency CLI quick preview" \
     --line '$ npx my-tool --check' \
     --line '[PASS] All checks passed (100/100 Grade A)' \
     --output assets/demo.svg
   ```
   Or pass a JSON spec file via `--spec demo_spec.json` containing `{"title": "...", "subtitle": "...", "lines": [...]}`.
3. **Embed in README**:
   Place the banner near the top of `README.md`:
   ```markdown
   ![Demo](./assets/demo.svg)
   ```

## Output Contract

- Always verify the generated file is valid XML/SVG (`<svg ...>...</svg>`) with properly escaped characters.
- Never fabricate fake benchmarks or tool outputs — use real output captured from running the project.

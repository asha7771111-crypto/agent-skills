---
name: remotion-chart-scene
description: Generate animated, 16:9 broadcast-ready Remotion React (.tsx) business & economics chart scenes (animated bar charts and KPI comparison cards) from structured JSON/CLI data with zero external chart dependencies. Use whenever a creator or developer wants to turn business metrics, unit economics, or comparison numbers into a clean Remotion video scene.
---

# Remotion Business Chart Scene Generator

Use this skill to turn structured business, finance, or explainer numbers into a ready-to-render **16:9 Remotion `.tsx` component** using native `spring()` and `interpolate()` animations — no heavy charting libraries, no cluttered slides.

## Workflow

1. **Prepare Clean Data (3–6 Bars Recommended)**:
   - Keep labels short (under 14 characters) so viewers can read them in 2 seconds.
   - Include a clear unit (`¥`, `$`, `%`, `万`, `M`) and a one-line takeaway subtitle.
2. **Generate the Remotion `.tsx` Scene (`scripts/generate_chart_scene.py`)**:
   ```bash
   python3 scripts/generate_chart_scene.py \
     --component CoffeeCostChart \
     --title "一杯 9.9 元咖啡的成本拆解" \
     --subtitle "单杯单位经济模型（估算）" \
     --unit "¥" \
     --item "咖啡豆与奶:3.2" \
     --item "杯材与耗材:0.9" \
     --item "门店人工:1.8" \
     --item "租金折旧:1.5" \
     --item "毛利空间:2.5" \
     --output src/scenes/CoffeeCostChart.tsx
   ```
   Or pass a JSON file via `--data chart.json` with `{"title": "...", "subtitle": "...", "unit": "¥", "items": [{"label": "...", "value": 3.2, "highlight": false}]}`.
3. **Register in Remotion `Root.tsx`**:
   Import the generated component and mount it inside `<Composition width={1920} height={1080} fps={30} durationInFrames={180} ... />`.

## Output Contract

- Generated `.tsx` must be self-contained (`remotion` + `react` imports only), strictly typed with TypeScript, and free of hardcoded absolute paths.
- Highlight the single most important bar (`highlight: true`) instead of using rainbow colors.

---
name: explainer-video-storyboard
description: Turn a Chinese or English explainer script (business, economics, tech, or science) into a Remotion-ready frame-timed storyboard JSON with automated speaking-duration calculation, visual-beat pacing checks, and on-screen text density guardrails.
---

# Explainer Video Storyboard (Remotion & Motion-Graphics)

Use this skill whenever the user wants to convert a spoken explainer script (e.g., horizontal 16:9 business/economics/tech explainers built in Remotion, Canvas, or stop-motion) into a timed shot list without pacing dead zones or overcrowded slides.

## Workflow

1. **Structure the script into scenes** (Markdown separated by `## Scene Title` headings, or a JSON array of `{title, narration, on_screen_text}`).
   - Keep **1 core visual idea per scene** (ideally 4–10 seconds).
   - Keep on-screen text scannable (<= 24 Chinese characters or <= 12 English words per beat so viewers don't fight subtitles).

2. **Run the offline pacing & Remotion frame calculator**:
   ```bash
   python3 scripts/pacing_check.py script.md --fps 30 --out storyboard.json
   ```
   The script automatically:
   - Detects Chinese vs. English narration and estimates spoken duration (`4.2 chars/sec` for ZH, `2.6 words/sec` for EN)
   - Converts each scene into exact `startFrame` / `durationInFrames` at `--fps` (default 30)
   - Flags scenes that run too long without a visual beat change (`> 12s`) or pack too much on-screen text

3. **Fix any flagged pacing warnings** by splitting long monologues into two visual beats (e.g., Chart Reveal → Key Number Callout), then pass `storyboard.json` directly into your Remotion `<Sequence>` composition.

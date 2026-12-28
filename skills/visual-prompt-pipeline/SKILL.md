---
name: visual-prompt-pipeline
description: Generate consistent multi-stage commercial AI visual prompt packs for e-commerce product photography, cinematic ad key visuals, and Character IP -> 3D vinyl toy adaptation, with automated prompt QA validation.
---

# Visual Prompt Pipeline

Use this skill whenever the user needs repeatable commercial AI visual assets (e-commerce hero shots, brand campaign banners, or Character IP merchandise mockups) instead of one-off random prompts.

## Core Rule: Lock Identity First, Expand the Scene Second

Never ask an image model to invent product/character geometry AND a complex campaign layout in one shot.

1. **Create an Anchor Block first** (`[PRODUCT ANCHOR]` or `[CHARACTER ANCHOR]`):
   - Silhouette & proportions
   - Physical materials (e.g., brushed anodized aluminum, matte soft-touch PVC, cut crystal glass)
   - Exact color palette
   - Logo/text policy (`no embedded AI text`)

2. **Generate staged prompts** using the 6-slot matrix:
   `Subject -> Action/Mood -> Environment -> Camera/Lens -> Lighting/Color -> Framing & Guardrails`
   - **E-Commerce 4-Stage Pipeline**: Clean Studio Render (`1:1`) → Lifestyle Scene (`4:5`) → Luxury Campaign KV (`16:9`) → Split-Screen Comparison Banner (`16:9`)
   - **Character IP 3-Stage Pipeline**: 2D Editorial Illustration (`3:4`) → Narrative Lifestyle Scene (`4:5`) → 3D Physical Vinyl/Art Toy Studio Photo (`4:5`)

3. **Validate the prompt pack before handing it to the user**:
   ```bash
   python3 scripts/validate_prompt_pack.py path/to/prompts.json
   ```
   The validator checks for:
   - Non-empty anchor definition
   - Concrete camera/lens and lighting vocabulary (flags vague AI buzzwords like `4k masterpiece`, `ultra realistic`, `beautiful lighting`)
   - Explicit aspect ratio and negative-space / no-text guardrails
   - Prompt length discipline (<= 130 words per stage so image models follow every instruction)

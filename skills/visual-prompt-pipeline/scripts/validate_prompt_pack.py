#!/usr/bin/env python3
"""Validate commercial AI visual prompt packs for consistency, camera/lighting specificity, and guardrails."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

VAGUE_BUZZWORDS = [
    "4k masterpiece",
    "8k masterpiece",
    "best quality",
    "beautiful lighting",
    "stunning",
    "hyperrealistic",
    "award winning",
]

CAMERA_CUES = re.compile(r"\b(\d{2,3}mm|f/\d(?:\.\d)?|macro|anamorphic|low-angle|overhead|medium-format|depth of field|bokeh)\b", re.I)
LIGHTING_CUES = re.compile(r"\b(key light|rim light|softbox|chiaroscuro|diffused|window light|volumetric|backlight|shadow|neon)\b", re.I)
RATIO_CUES = re.compile(r"\b(1:1|4:5|3:4|16:9|9:16|2\.39:1)\b")
NO_TEXT_CUES = re.compile(r"\b(no text|no watermark|without text|zero.*text)\b", re.I)


def validate_pack(pack: dict[str, Any]) -> dict[str, Any]:
    """Validate a prompt pack JSON object with keys `anchor` and `stages`."""
    errors: list[str] = []
    warnings: list[str] = []

    anchor = str(pack.get("anchor", "")).strip()
    if len(anchor) < 20:
        errors.append("Missing or too-short `anchor` block (describe silhouette, materials, and palette in >= 20 chars).")

    stages = pack.get("stages", [])
    if not isinstance(stages, list) or len(stages) == 0:
        errors.append("`stages` must be a non-empty list of stage prompt objects.")
        return {"ok": False, "errors": errors, "warnings": warnings, "stages_checked": 0}

    for idx, stage in enumerate(stages, start=1):
        name = str(stage.get("name", f"stage-{idx}"))
        prompt = str(stage.get("prompt", "")).strip()
        if not prompt:
            errors.append(f"[{name}] Empty prompt.")
            continue

        words = prompt.split()
        if len(words) > 130:
            warnings.append(f"[{name}] Prompt is {len(words)} words (>130); trim so image models obey every constraint.")

        lower = prompt.lower()
        for buzz in VAGUE_BUZZWORDS:
            if buzz in lower:
                warnings.append(f"[{name}] Avoid vague filler '{buzz}'; use concrete lens/lighting/material terms.")

        if not CAMERA_CUES.search(prompt):
            warnings.append(f"[{name}] Missing concrete camera/lens cue (e.g. 85mm, f/4, macro, anamorphic).")
        if not LIGHTING_CUES.search(prompt):
            warnings.append(f"[{name}] Missing physical lighting cue (e.g. diffused key light, rim light, softbox).")
        if not RATIO_CUES.search(prompt):
            errors.append(f"[{name}] Missing explicit aspect ratio (1:1, 4:5, 3:4, 16:9, 2.39:1, or 9:16).")
        if not NO_TEXT_CUES.search(prompt):
            warnings.append(f"[{name}] Missing no-text/no-watermark guardrail.")

    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "stages_checked": len(stages),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a visual prompt pack JSON file.")
    parser.add_argument("file", help="Path to prompt pack JSON file")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    path = Path(args.file)
    if not path.is_file():
        print(f"Error: file not found: {path}", file=sys.stderr)
        return 2

    pack = json.loads(path.read_text(encoding="utf-8"))
    result = validate_pack(pack)

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        print(f"[{status}] Checked {result['stages_checked']} stage(s): {len(result['errors'])} error(s), {len(result['warnings'])} warning(s)")
        for e in result["errors"]:
            print(f"  ERROR: {e}")
        for w in result["warnings"]:
            print(f"  WARN : {w}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

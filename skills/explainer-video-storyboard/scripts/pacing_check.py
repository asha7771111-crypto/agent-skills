#!/usr/bin/env python3
"""Convert a Markdown narration script into a Remotion-ready storyboard JSON with pacing checks."""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def estimate_duration_sec(text: str, zh_cps: float = 4.2, en_wps: float = 2.6) -> float:
    """Estimate natural spoken duration in seconds for Chinese, English, or mixed text."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return 0.0
    cjk_chars = len(CJK_RE.findall(cleaned))
    non_cjk = CJK_RE.sub(" ", cleaned)
    en_words = len(re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?", non_cjk))
    seconds = (cjk_chars / zh_cps) + (en_words / en_wps)
    return round(max(1.5, seconds), 2)


def parse_markdown_scenes(markdown: str) -> list[dict[str, str]]:
    """Split a Markdown script into scenes by `## ` headings. Optional `> On-screen: ...` lines set overlay text."""
    scenes: list[dict[str, str]] = []
    current_title = "Intro"
    narration_lines: list[str] = []
    overlay_lines: list[str] = []

    def flush() -> None:
        narration = " ".join(narration_lines).strip()
        if narration or overlay_lines:
            scenes.append({
                "title": current_title,
                "narration": narration,
                "on_screen_text": " / ".join(overlay_lines).strip(),
            })

    for raw in markdown.splitlines():
        line = raw.strip()
        if line.startswith("## "):
            flush()
            current_title = line[3:].strip()
            narration_lines = []
            overlay_lines = []
        elif line.startswith("# "):
            continue
        elif line.lower().startswith("> on-screen:"):
            overlay_lines.append(line.split(":", 1)[1].strip())
        elif line.startswith("> 画面字:") or line.startswith("> 画面字："):
            overlay_lines.append(re.split(r"[:：]", line, maxsplit=1)[1].strip())
        elif line:
            narration_lines.append(line)

    flush()
    return scenes


def build_storyboard(scenes: list[dict[str, str]], fps: int = 30, max_scene_sec: float = 12.0) -> dict[str, Any]:
    """Compute Remotion frame timings and pacing warnings for each scene."""
    cursor = 0
    out_scenes: list[dict[str, Any]] = []
    warnings: list[str] = []

    for idx, sc in enumerate(scenes, start=1):
        dur_sec = estimate_duration_sec(sc.get("narration", ""))
        dur_frames = max(fps, int(math.ceil(dur_sec * fps)))
        overlay = sc.get("on_screen_text", "")
        overlay_cjk = len(CJK_RE.findall(overlay))
        overlay_words = len(re.findall(r"[A-Za-z0-9]+", CJK_RE.sub(" ", overlay)))

        scene_warnings: list[str] = []
        if dur_sec > max_scene_sec:
            msg = f"Scene {idx} ({sc['title']}) is {dur_sec:.1f}s (>{max_scene_sec:.0f}s): split into 2 visual beats."
            scene_warnings.append(msg)
            warnings.append(msg)
        if overlay_cjk > 24 or overlay_words > 12:
            msg = f"Scene {idx} ({sc['title']}) has dense on-screen text ({overlay_cjk} CJK / {overlay_words} EN words): trim to <=24 ZH chars or <=12 EN words."
            scene_warnings.append(msg)
            warnings.append(msg)

        out_scenes.append({
            "index": idx,
            "title": sc["title"],
            "narration": sc.get("narration", ""),
            "on_screen_text": overlay,
            "durationSec": dur_sec,
            "startFrame": cursor,
            "durationInFrames": dur_frames,
            "warnings": scene_warnings,
        })
        cursor += dur_frames

    return {
        "fps": fps,
        "totalFrames": cursor,
        "totalDurationSec": round(cursor / fps, 2) if fps > 0 else 0.0,
        "sceneCount": len(out_scenes),
        "warnings": warnings,
        "scenes": out_scenes,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build a Remotion-ready storyboard JSON and check pacing.")
    parser.add_argument("input", help="Path to Markdown script (.md)")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second (default: 30)")
    parser.add_argument("--max-scene-sec", type=float, default=12.0, help="Warn if a scene exceeds this duration")
    parser.add_argument("--out", type=Path, default=None, help="Optional output JSON path")
    args = parser.parse_args(argv)

    src = Path(args.input)
    if not src.is_file():
        print(f"Error: file not found: {src}", file=sys.stderr)
        return 2

    scenes = parse_markdown_scenes(src.read_text(encoding="utf-8"))
    board = build_storyboard(scenes, fps=args.fps, max_scene_sec=args.max_scene_sec)
    payload = json.dumps(board, indent=2, ensure_ascii=False)

    if args.out:
        args.out.write_text(payload + "\n", encoding="utf-8")
        print(f"Wrote {board['sceneCount']} scene(s) ({board['totalDurationSec']}s / {board['totalFrames']} frames @ {board['fps']}fps) to {args.out}")
        for w in board["warnings"]:
            print(f"  WARN: {w}")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

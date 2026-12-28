#!/usr/bin/env python3
"""Zero-dependency dark-mode terminal SVG banner generator for GitHub READMEs."""
from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path
from typing import Any


def _line_color(line: str) -> str:
    stripped = line.lstrip()
    if stripped.startswith("$ "):
        return "#7dd3fc"  # sky-300 command prompt
    if "[PASS]" in stripped or stripped.startswith("✓") or "Grade A" in stripped or "OK" == stripped:
        return "#4ade80"  # green-400
    if "[WARN]" in stripped or "WARN" in stripped:
        return "#facc15"  # yellow-400
    if "[FAIL]" in stripped or "[ERROR]" in stripped:
        return "#f87171"  # red-400
    if stripped.startswith("#"):
        return "#94a3b8"  # slate-400 comment
    return "#e2e8f0"      # slate-200 default


def render_svg(
    title: str,
    lines: list[str],
    subtitle: str = "",
    width: int = 860,
) -> str:
    if not lines:
        raise ValueError("At least one terminal line is required")

    line_height = 24
    header_height = 44
    subtitle_block = 30 if subtitle else 0
    pad_top = 22
    pad_bottom = 24
    height = header_height + subtitle_block + pad_top + len(lines) * line_height + pad_bottom

    safe_title = html.escape(title)
    safe_subtitle = html.escape(subtitle)

    svg_lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{safe_title}">',
        "  <defs>",
        '    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">',
        '      <stop offset="0%" stop-color="#0f172a"/>',
        '      <stop offset="100%" stop-color="#111827"/>',
        "    </linearGradient>",
        "  </defs>",
        f'  <rect width="{width}" height="{height}" rx="12" fill="url(#bg)" stroke="#334155" stroke-width="1"/>',
        f'  <path d="M 1 12 Q 1 1 12 1 L {width - 12} 1 Q {width - 1} 1 {width - 1} 12 L {width - 1} {header_height} L 1 {header_height} Z" fill="#1e293b"/>',
        '  <circle cx="22" cy="22" r="6" fill="#ef4444"/>',
        '  <circle cx="42" cy="22" r="6" fill="#f59e0b"/>',
        '  <circle cx="62" cy="22" r="6" fill="#22c55e"/>',
        f'  <text x="{width // 2}" y="27" text-anchor="middle" fill="#cbd5e1" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="13" font-weight="600">{safe_title}</text>',
    ]

    y = header_height + pad_top
    if subtitle:
        svg_lines.append(
            f'  <text x="26" y="{y}" fill="#94a3b8" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif" font-size="13">{safe_subtitle}</text>'
        )
        y += subtitle_block

    for raw_line in lines:
        color = _line_color(raw_line)
        clipped = raw_line if len(raw_line) <= 92 else raw_line[:89] + "..."
        safe_text = html.escape(clipped)
        svg_lines.append(
            f'  <text x="26" y="{y}" xml:space="preserve" fill="{color}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="13.5">{safe_text}</text>'
        )
        y += line_height

    svg_lines.append("</svg>")
    return "\n".join(svg_lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a dark-mode terminal SVG banner for a README.")
    parser.add_argument("--title", default="terminal — demo", help="Window title bar text")
    parser.add_argument("--subtitle", default="", help="Optional muted subtitle above terminal lines")
    parser.add_argument("--line", action="append", default=[], help="Terminal output line (repeatable)")
    parser.add_argument("--spec", default=None, help="Optional JSON file with {title, subtitle, lines, width}")
    parser.add_argument("--width", type=int, default=860, help="SVG width in pixels (default: 860)")
    parser.add_argument("--output", "-o", default="-", help="Output SVG file path (default: stdout)")
    args = parser.parse_args(argv)

    title = args.title
    subtitle = args.subtitle
    lines = list(args.line)
    width = args.width

    if args.spec:
        spec_data: dict[str, Any] = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        title = str(spec_data.get("title", title))
        subtitle = str(spec_data.get("subtitle", subtitle))
        width = int(spec_data.get("width", width))
        if isinstance(spec_data.get("lines"), list):
            lines = [str(item) for item in spec_data["lines"]]

    if not lines:
        print("Error: provide at least one --line or a --spec JSON file with 'lines'.", file=sys.stderr)
        return 2

    svg = render_svg(title=title, lines=lines, subtitle=subtitle, width=width)
    if args.output == "-":
        sys.stdout.write(svg)
    else:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(svg, encoding="utf-8")
        print(f"Wrote SVG banner ({len(svg)} bytes) to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

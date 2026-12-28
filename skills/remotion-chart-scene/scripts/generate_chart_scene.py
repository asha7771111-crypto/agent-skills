#!/usr/bin/env python3
"""Zero-dependency Remotion 16:9 animated business bar-chart (.tsx) scene generator."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


def _sanitize_component_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]", "", name)
    if not cleaned or not cleaned[0].isalpha():
        cleaned = "BusinessChartScene"
    return cleaned[0].upper() + cleaned[1:]


def parse_item_arg(raw: str) -> dict[str, Any]:
    if ":" not in raw:
        raise ValueError(f"Item must be formatted as 'Label:Value' (got: {raw!r})")
    label, val_str = raw.rsplit(":", 1)
    label = label.strip()
    highlight = False
    if val_str.strip().endswith("*"):
        highlight = True
        val_str = val_str.strip()[:-1]
    value = float(val_str.strip())
    if not label:
        raise ValueError(f"Item label must not be empty (got: {raw!r})")
    return {"label": label, "value": value, "highlight": highlight}


def generate_tsx(
    component_name: str,
    title: str,
    items: list[dict[str, Any]],
    subtitle: str = "",
    unit: str = "",
    accent: str = "#38bdf8",
    highlight_color: str = "#f59e0b",
) -> str:
    if not items:
        raise ValueError("At least one data item is required")

    comp = _sanitize_component_name(component_name)
    max_val = max(float(it["value"]) for it in items)
    if max_val <= 0:
        max_val = 1.0

    normalized = [
        {
            "label": str(it["label"]),
            "value": float(it["value"]),
            "highlight": bool(it.get("highlight", False)),
        }
        for it in items
    ]
    data_json = json.dumps(normalized, ensure_ascii=False, indent=2)
    title_json = json.dumps(title, ensure_ascii=False)
    subtitle_json = json.dumps(subtitle, ensure_ascii=False)
    unit_json = json.dumps(unit, ensure_ascii=False)

    return f'''import React from "react";
import {{ AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig }} from "remotion";

export interface ChartItem {{
  label: string;
  value: number;
  highlight?: boolean;
}}

const DATA: ChartItem[] = {data_json};
const MAX_VALUE = {max_val};
const TITLE = {title_json};
const SUBTITLE = {subtitle_json};
const UNIT = {unit_json};

export const {comp}: React.FC = () => {{
  const frame = useCurrentFrame();
  const {{ fps }} = useVideoConfig();

  const headerOpacity = interpolate(frame, [0, 14], [0, 1], {{
    extrapolateRight: "clamp",
  }});
  const headerY = interpolate(frame, [0, 14], [18, 0], {{
    extrapolateRight: "clamp",
  }});

  return (
    <AbsoluteFill
      style={{{{
        background: "linear-gradient(135deg, #0b1120 0%, #111827 60%, #0f172a 100%)",
        color: "#f8fafc",
        fontFamily: "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Segoe UI', sans-serif",
        padding: "88px 120px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
      }}}}
    >
      <div style={{{{ opacity: headerOpacity, transform: `translateY(${{headerY}}px)` }}}}>
        <div style={{{{ fontSize: 56, fontWeight: 700, letterSpacing: "-0.02em", lineHeight: 1.15 }}}}>
          {{TITLE}}
        </div>
        {{SUBTITLE ? (
          <div style={{{{ marginTop: 14, fontSize: 28, color: "#94a3b8", fontWeight: 400 }}}}>
            {{SUBTITLE}}
          </div>
        ) : null}}
      </div>

      <div style={{{{ display: "flex", flexDirection: "column", gap: 30, marginTop: 40, flex: 1, justifyContent: "center" }}}}>
        {{DATA.map((item, index) => {{
          const delay = 10 + index * 7;
          const progress = spring({{
            frame: Math.max(0, frame - delay),
            fps,
            config: {{ damping: 16, stiffness: 120 }},
          }});
          const widthPct = Math.max(2, (item.value / MAX_VALUE) * 100 * progress);
          const barColor = item.highlight ? "{highlight_color}" : "{accent}";
          const displayVal = (item.value * progress).toFixed(item.value % 1 === 0 ? 0 : 1);

          return (
            <div key={{item.label}} style={{{{ display: "grid", gridTemplateColumns: "280px 1fr 160px", alignItems: "center", gap: 28 }}}}>
              <div style={{{{ fontSize: 30, fontWeight: item.highlight ? 700 : 500, color: item.highlight ? "#fef3c7" : "#e2e8f0", textAlign: "right" }}}}>
                {{item.label}}
              </div>
              <div style={{{{ height: 46, background: "rgba(148, 163, 184, 0.14)", borderRadius: 12, overflow: "hidden" }}}}>
                <div
                  style={{{{
                    height: "100%",
                    width: `${{widthPct}}%`,
                    background: barColor,
                    borderRadius: 12,
                  }}}}
                />
              </div>
              <div style={{{{ fontSize: 32, fontWeight: 700, fontVariantNumeric: "tabular-nums", color: barColor }}}}>
                {{UNIT}}{{displayVal}}
              </div>
            </div>
          );
        }})}}
      </div>
    </AbsoluteFill>
  );
}};
'''


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a 16:9 animated Remotion business chart (.tsx) component.")
    parser.add_argument("--component", default="BusinessChartScene", help="React component name")
    parser.add_argument("--title", default="Key Metrics Breakdown", help="Chart title")
    parser.add_argument("--subtitle", default="", help="Optional chart subtitle")
    parser.add_argument("--unit", default="", help="Optional value prefix/unit (e.g. ¥, $)")
    parser.add_argument("--item", action="append", default=[], help="Data item as 'Label:Value' (append '*' to highlight)")
    parser.add_argument("--data", default=None, help="Optional JSON file with {title, subtitle, unit, items}")
    parser.add_argument("--output", "-o", default="-", help="Output .tsx file path (default: stdout)")
    args = parser.parse_args(argv)

    title = args.title
    subtitle = args.subtitle
    unit = args.unit
    items = [parse_item_arg(raw) for raw in args.item]

    if args.data:
        payload = json.loads(Path(args.data).read_text(encoding="utf-8"))
        title = str(payload.get("title", title))
        subtitle = str(payload.get("subtitle", subtitle))
        unit = str(payload.get("unit", unit))
        if isinstance(payload.get("items"), list):
            items = payload["items"]

    if not items:
        print("Error: provide at least one --item 'Label:Value' or a --data JSON file.", file=sys.stderr)
        return 2

    tsx = generate_tsx(
        component_name=args.component,
        title=title,
        items=items,
        subtitle=subtitle,
        unit=unit,
    )
    if args.output == "-":
        sys.stdout.write(tsx)
    else:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(tsx, encoding="utf-8")
        print(f"Wrote Remotion scene ({len(tsx)} bytes) to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

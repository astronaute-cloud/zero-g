#!/usr/bin/env python3
"""Turn a benchmark result into a README card: assets/benchmark.svg.

  python bench/make_card.py                      # newest file in bench/results/
  python bench/make_card.py bench/results/X.json

The card shows measured numbers only, straight from the result file.
"""

from __future__ import annotations

import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "benchmark.svg"

LABELS = {
    "baseline": "No instruction",
    "concise": "“Be concise.”",
    "zero-g": "zero-g",
    "zero-g-max": "zero-g max",
}

# Dark card, same look as assets/demo.svg. Text uses text inks; only the bars
# carry color: zero-g in the accent, the comparison setups in gray.
BG, BAR_BG, INK, INK2, INK3, GRID = "#0d1117", "#161b22", "#e6edf3", "#c9d1d9", "#8b949e", "#30363d"
ACCENT, ACCENT_SOFT, NEUTRAL = "#58a6ff", "#79c0ff", "#6e7681"
GOOD = "#7ee787"


def pct(a: float, b: float) -> float:
    return (a / b - 1) * 100 if b else 0.0


def build(data: dict) -> str:
    meta = data["meta"]
    rows = {r["arm"]: r for r in data["summary"]}
    base = rows["baseline"]["text_tokens_median"]
    zg = rows.get("zero-g")
    zg_max = rows.get("zero-g-max")

    def facts(r: dict) -> float:
        return 100 * r["facts_kept"] / r["facts_total"] if r["facts_total"] else 0

    W, H = 760, 430
    x0, bar_w_max, bar_h, gap, y0 = 190, 340, 30, 18, 196
    peak = max(r["text_tokens_median"] for r in rows.values())

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
        f'aria-labelledby="t d">',
        f'<title id="t">zero-g benchmark</title>',
        f'<desc id="d">Median answer length in tokens for {meta["prompts"]} developer questions, '
        f'{meta["runs"]} runs each. '
        + "; ".join(
            f'{LABELS[a]}: {rows[a]["text_tokens_median"]:g} tokens, facts kept {facts(rows[a]):.0f}%'
            for a in LABELS if a in rows
        )
        + ".</desc>",
        "<style>text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif}"
        ".m{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}</style>",
        f'<rect width="{W}" height="{H}" rx="12" fill="{BG}"/>',
        f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="none" stroke="{GRID}"/>',
        f'<text x="32" y="44" fill="{INK3}" font-size="14" font-weight="600" letter-spacing="1">BENCHMARK</text>',
    ]

    # Hero: the densest zero-g level vs no instruction, with its fact check.
    hero, hero_name = (zg_max, "/zero-g max") if zg_max else (zg, "zero-g")
    if hero:
        d = pct(hero["text_tokens_median"], base)
        out += [
            f'<text x="32" y="104" fill="{INK}" font-size="56" font-weight="700">{d:+.0f}%</text>',
            f'<text x="32" y="134" fill="{INK2}" font-size="16">answer tokens with {hero_name}</text>',
            f'<text x="400" y="104" fill="{GOOD if facts(hero) >= facts(rows["baseline"]) else INK}" '
            f'font-size="56" font-weight="700">{facts(hero):.0f}%</text>',
            f'<text x="400" y="134" fill="{INK2}" font-size="16">of required facts still in the answer</text>',
        ]

    out.append(f'<text x="32" y="{y0 - 20}" fill="{INK3}" font-size="13">'
               f'Median answer length, tokens</text>')
    out.append(f'<text x="{W - 32}" y="{y0 - 20}" fill="{INK3}" font-size="13" text-anchor="end">Facts kept</text>')

    for i, arm in enumerate([a for a in LABELS if a in rows]):
        r = rows[arm]
        y = y0 + i * (bar_h + gap)
        w = max(4, bar_w_max * r["text_tokens_median"] / peak)
        color = ACCENT if arm == "zero-g" else ACCENT_SOFT if arm == "zero-g-max" else NEUTRAL
        weight = "700" if arm.startswith("zero-g") else "400"
        delta = "" if arm == "baseline" else f'  {pct(r["text_tokens_median"], base):+.0f}%'
        out += [
            f'<text x="{x0 - 16}" y="{y + bar_h/2 + 5}" fill="{INK}" font-size="15" font-weight="{weight}" '
            f'text-anchor="end">{escape(LABELS[arm])}</text>',
            f'<rect x="{x0}" y="{y}" width="{bar_w_max}" height="{bar_h}" rx="4" fill="{BAR_BG}"/>',
            f'<rect x="{x0}" y="{y}" width="{w:.1f}" height="{bar_h}" rx="4" fill="{color}"/>',
            f'<text x="{x0 + w + 8:.1f}" y="{y + bar_h/2 + 5}" fill="{INK2}" font-size="14" class="m">'
            f'{r["text_tokens_median"]:.0f}{delta}</text>',
            f'<text x="{W - 32}" y="{y + bar_h/2 + 5}" fill="{INK2}" font-size="14" class="m" text-anchor="end">'
            f'{facts(r):.0f}%</text>',
        ]

    via = "Claude Code" if meta.get("backend") == "claude-code" else "Claude API"
    foot = (f'{meta["prompts"]} dev questions × {meta["runs"]} runs · {via} · {meta["model"]} · {meta["date"]}'
            f' · method and raw answers in bench/')
    out += [f'<text x="32" y="{H - 22}" fill="{INK3}" font-size="12">{escape(foot)}</text>', "</svg>"]
    return "\n".join(out) + "\n"


def main() -> int:
    if len(sys.argv) > 1:
        src = Path(sys.argv[1])
    else:
        files = sorted(f for f in (ROOT / "bench" / "results").glob("*.json") if "auto-model" not in f.name)
        if not files:
            print("No result in bench/results/. Run bench/run.py first.", file=sys.stderr)
            return 2
        src = files[-1]
    data = json.loads(src.read_text(encoding="utf-8"))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(build(data), encoding="utf-8")
    print(f"Card written: {OUT.relative_to(ROOT)} (from {src.name})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

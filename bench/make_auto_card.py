#!/usr/bin/env python3
"""Turn an auto-model result into a README card: assets/auto-model.svg.

  python bench/make_auto_card.py [bench/results/<date>-auto-model.json]

The card shows measured numbers only, the bad one included.
"""
import json
import statistics as st
import sys
from pathlib import Path

from make_card import ACCENT, BAR_BG, BG, GRID, INK, INK2, INK3, NEUTRAL, ROOT

TITLES = {"questions": ("Questions only", "10 messages, no code change"),
          "mixed": ("Questions and code", "10 messages, 3 of them code changes")}


def build(data):
    meta, runs = data["meta"], data["runs"]
    W, H, x0, full = 760, 372, 170, 400

    def rows(scenario, arm):
        return [r for r in runs if r["scenario"] == scenario and r["arm"] == arm]

    cost = {(s, a): st.median(r["cost"] for r in rows(s, a)) for s in TITLES for a in ("opus", "auto")}
    change = {s: round((cost[s, "auto"] / cost[s, "opus"] - 1) * 100) for s in TITLES}
    signed = {s: f"{c:+d}%".replace("-", "−") for s, c in change.items()}
    checks = [t["passed"] for r in runs for t in r["turns"]]
    peak = max(cost.values())
    said = "; ".join(f"{TITLES[s][0]}: Opus only ${cost[s, 'opus']:.3f}, auto-model ${cost[s, 'auto']:.3f} ({signed[s]})" for s in TITLES)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">',
        '<title id="t">auto-model benchmark</title>', f'<desc id="d">Median cost of one conversation. {said}.</desc>',
        "<style>text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif}"
        ".m{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}</style>",
        f'<rect width="{W}" height="{H}" rx="12" fill="{BG}"/>',
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="none" stroke="{GRID}"/>',
        f'<text x="32" y="44" fill="{INK3}" font-size="14" font-weight="600" letter-spacing="1">AUTO-MODEL · COST OF ONE CONVERSATION</text>',
    ]
    for n, (s, (title, sub)) in enumerate(TITLES.items()):
        y = 86 + n * 128
        out += [f'<text x="32" y="{y}" fill="{INK}" font-size="18" font-weight="700">{title}</text>',
                f'<text x="32" y="{y + 20}" fill="{INK3}" font-size="13">{sub}</text>',
                f'<text x="{W - 32}" y="{y + 12}" fill="{INK}" font-size="36" font-weight="700" text-anchor="end">{signed[s]}</text>']
        for k, (arm, label, color) in enumerate((("opus", "Opus only", NEUTRAL), ("auto", "auto-model", ACCENT))):
            top, w = y + 34 + k * 30, full * cost[s, arm] / peak
            out += [f'<text x="{x0 - 16}" y="{top + 16}" fill="{INK}" font-size="14" text-anchor="end">{label}</text>',
                    f'<rect x="{x0}" y="{top}" width="{full}" height="22" rx="4" fill="{BAR_BG}"/>',
                    f'<rect x="{x0}" y="{top}" width="{w:.1f}" height="22" rx="4" fill="{color}"/>',
                    f'<text x="{x0 + full + 12}" y="{top + 16}" fill="{INK2}" font-size="14" class="m">${cost[s, arm]:.3f}</text>']
    out += [f'<text x="32" y="{H - 22}" fill="{INK3}" font-size="12">Median of {meta["runs"]} conversations each · '
            f'{sum(checks)}/{len(checks)} answers passed their check · API list prices · {meta["date"]} · method in bench/</text>', "</svg>"]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else sorted((ROOT / "bench/results").glob("*-auto-model.json"))[-1]
    (ROOT / "assets/auto-model.svg").write_text(build(json.loads(src.read_text(encoding="utf-8"))), encoding="utf-8")
    print(f"Card written: assets/auto-model.svg (from {src.name})")

#!/usr/bin/env python3
"""zero-g token benchmark.

Asks the same developer questions under four setups and measures how many
tokens each answer costs, and whether the answer still contains the facts
it must contain.

Setups (arms):
  baseline   no system prompt
  concise    system prompt "Be concise."
  zero-g     the zero-g SKILL.md, standard level
  zero-g-max the zero-g SKILL.md, max level

Usage:
  pip install anthropic
  python bench/run.py --dry-run          # plan and cost estimate, no API call
  python bench/run.py                    # full run (needs credentials)
  python bench/run.py --runs 1 --only docker-cache,git-undo-pushed

Credentials come from the environment (ANTHROPIC_API_KEY, or an
`ant auth login` profile). This script never asks for or stores a key.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import statistics
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "bench"
SKILL = ROOT / "skills" / "zero-g" / "SKILL.md"

DEFAULT_MODEL = "claude-opus-5-5"
ARMS = ["baseline", "concise", "zero-g", "zero-g-max"]

# USD per million tokens (input, output). Used only for the estimate.
PRICES = {
    "claude-fable-5-2": (8.0, 40.0),
    "claude-opus-5-5": (4.0, 20.0),
    "claude-sonnet-5-5": (2.0, 10.0),
    "claude-haiku-5-5": (0.10, 0.50),
}


def load_skill() -> str:
    text = SKILL.read_text(encoding="utf-8")
    # Drop YAML frontmatter: the model gets the instructions, not the metadata.
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            text = text[end + 4 :]
    return text.strip()


def system_for(arm: str, skill: str) -> str | None:
    if arm == "baseline":
        return None
    if arm == "concise":
        return "Be concise."
    level = "max" if arm == "zero-g-max" else "standard"
    return (
        f"{skill}\n\n---\n"
        f"zero-g is ON at level {level} for this whole session. "
        "Follow the skill above from the first reply. Do not announce it."
    )


def check_facts(text: str, patterns: list[str]) -> tuple[int, list[str]]:
    missing = [p for p in patterns if not re.search(p, text, re.IGNORECASE)]
    return len(patterns) - len(missing), missing


def word_count(text: str) -> int:
    return len(re.findall(r"\S+", text))


def run_one(client, model: str, effort: str, system: str | None, prompt: str) -> dict:
    kwargs = {
        "model": model,
        "max_tokens": 16000,
        "messages": [{"role": "user", "content": prompt}],
        "output_config": {"effort": effort},
    }
    if system:
        kwargs["system"] = system
    response = client.messages.create(**kwargs)

    if response.stop_reason == "refusal":
        return {"refused": True, "stop_reason": "refusal"}

    text = "".join(b.text for b in response.content if b.type == "text")

    # Tokens of the visible answer alone (output_tokens also bills thinking).
    counted = client.messages.count_tokens(
        model=model, messages=[{"role": "user", "content": text or "."}]
    ).input_tokens
    overhead = client.messages.count_tokens(
        model=model, messages=[{"role": "user", "content": "."}]
    ).input_tokens

    return {
        "refused": False,
        "stop_reason": response.stop_reason,
        "output_tokens": response.usage.output_tokens,
        "text_tokens": max(counted - overhead + 1, 0),
        "words": word_count(text),
        "text": text,
    }


def summarize(results: list[dict], prompts: list[dict]) -> list[dict]:
    fact_total = {p["id"]: len(p["must_include"]) for p in prompts}
    rows = []
    for arm in ARMS:
        ok = [r for r in results if r["arm"] == arm and not r["refused"]]
        if not ok:
            continue
        rows.append(
            {
                "arm": arm,
                "n": len(ok),
                "refused": sum(1 for r in results if r["arm"] == arm and r["refused"]),
                "text_tokens_median": statistics.median(r["text_tokens"] for r in ok),
                "text_tokens_mean": round(statistics.mean(r["text_tokens"] for r in ok)),
                "output_tokens_median": statistics.median(r["output_tokens"] for r in ok),
                "words_median": statistics.median(r["words"] for r in ok),
                "facts_kept": sum(r["facts_hit"] for r in ok),
                "facts_total": sum(fact_total[r["prompt_id"]] for r in ok),
            }
        )
    return rows


def to_markdown(rows: list[dict], meta: dict) -> str:
    base = next((r for r in rows if r["arm"] == "baseline"), None)
    lines = [
        f"Model `{meta['model']}` · effort `{meta['effort']}` · "
        f"{meta['prompts']} prompts × {meta['runs']} runs · {meta['date']}",
        "",
        "| Setup | Answer tokens (median) | vs baseline | Billed output tokens (median) | Words (median) | Facts kept |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        if base and base["text_tokens_median"]:
            delta = (r["text_tokens_median"] / base["text_tokens_median"] - 1) * 100
            vs = "—" if r["arm"] == "baseline" else f"{delta:+.0f}%"
        else:
            vs = "n/a"
        pct = 100 * r["facts_kept"] / r["facts_total"] if r["facts_total"] else 0
        lines.append(
            f"| {r['arm']} | {r['text_tokens_median']:g} | {vs} | "
            f"{r['output_tokens_median']:g} | {r['words_median']:g} | "
            f"{r['facts_kept']}/{r['facts_total']} ({pct:.0f}%) |"
        )
    refused = sum(r["refused"] for r in rows)
    if refused:
        lines += ["", f"{refused} refused answers excluded."]
    return "\n".join(lines) + "\n"


def estimate(prompts: list[dict], runs: int, model: str, skill: str) -> str:
    # Rough: 4 chars per token, ~600 output tokens per answer incl. thinking.
    skill_tokens = len(skill) // 4
    prompt_tokens = sum(len(p["prompt"]) // 4 + 20 for p in prompts)
    calls_per_arm = len(prompts) * runs
    input_tokens = prompt_tokens * runs * len(ARMS) + skill_tokens * calls_per_arm * 2
    output_tokens = 600 * calls_per_arm * len(ARMS)
    price_in, price_out = PRICES.get(model, PRICES[DEFAULT_MODEL])
    cost = input_tokens / 1e6 * price_in + output_tokens / 1e6 * price_out
    return (
        f"{calls_per_arm * len(ARMS)} requests · ~{input_tokens:,} input tokens · "
        f"~{output_tokens:,} output tokens · ~${cost:.2f} on {model} "
        "(rough estimate; token counting calls are free)"
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--effort", default="medium", choices=["low", "medium", "high", "xhigh", "max"])
    ap.add_argument("--runs", type=int, default=3, help="runs per prompt per setup (default 3)")
    ap.add_argument("--only", default="", help="comma-separated prompt ids")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--dry-run", action="store_true", help="print the plan and estimate, call nothing")
    args = ap.parse_args()

    prompts = json.loads((BENCH / "prompts.json").read_text(encoding="utf-8"))
    if args.only:
        wanted = {s.strip() for s in args.only.split(",")}
        prompts = [p for p in prompts if p["id"] in wanted]
        if not prompts:
            print(f"No prompt matches --only {args.only}", file=sys.stderr)
            return 2

    skill = load_skill()
    print(f"Plan: {len(prompts)} prompts × {len(ARMS)} setups × {args.runs} runs")
    print("Estimate:", estimate(prompts, args.runs, args.model, skill))
    if args.dry_run:
        for p in prompts:
            for pat in p["must_include"]:
                re.compile(pat)
        print("Dry run: prompts and fact patterns are valid. Nothing was sent.")
        return 0

    try:
        import anthropic
    except ImportError:
        print("Install the SDK first: pip install anthropic", file=sys.stderr)
        return 2

    client = anthropic.Anthropic()
    jobs = [(arm, p, i) for p in prompts for arm in ARMS for i in range(args.runs)]
    results: list[dict] = []

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(run_one, client, args.model, args.effort, system_for(arm, skill), p["prompt"]): (arm, p, i)
            for arm, p, i in jobs
        }
        for done, fut in enumerate(as_completed(futures), 1):
            arm, p, i = futures[fut]
            try:
                r = fut.result()
            except anthropic.APIStatusError as e:
                print(f"[{done}/{len(jobs)}] {arm} · {p['id']} · API error {e.status_code}: {e.message}", file=sys.stderr)
                continue
            except anthropic.APIConnectionError as e:
                print(f"[{done}/{len(jobs)}] {arm} · {p['id']} · connection error: {e}", file=sys.stderr)
                continue
            r.update(arm=arm, prompt_id=p["id"], run=i)
            if r["refused"]:
                r["facts_hit"], r["facts_missing"] = 0, p["must_include"]
            else:
                r["facts_hit"], r["facts_missing"] = check_facts(r["text"], p["must_include"])
            results.append(r)
            tokens = "refused" if r["refused"] else f"{r['text_tokens']} tokens"
            print(f"[{done}/{len(jobs)}] {arm} · {p['id']} · {tokens}")

    if not results:
        print("No results. Check credentials and model access.", file=sys.stderr)
        return 1

    date = dt.date.today().isoformat()
    meta = {"model": args.model, "effort": args.effort, "runs": args.runs, "prompts": len(prompts), "date": date}
    rows = summarize(results, prompts)
    table = to_markdown(rows, meta)

    out = BENCH / "results"
    out.mkdir(exist_ok=True)
    stem = f"{date}-{args.model}"
    (out / f"{stem}.json").write_text(
        json.dumps({"meta": meta, "summary": rows, "results": results}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (out / f"{stem}.md").write_text(table, encoding="utf-8")

    print()
    print(table)
    print(f"Saved: bench/results/{stem}.json and .md")
    return 0


if __name__ == "__main__":
    sys.exit(main())

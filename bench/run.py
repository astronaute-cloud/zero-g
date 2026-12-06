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

Usage, with a Claude subscription (Claude Code installed and logged in):
  python bench/run.py --backend claude-code --dry-run
  python bench/run.py --backend claude-code

Usage, with the API (billed per token):
  pip install anthropic
  python bench/run.py --dry-run          # plan and cost estimate, no API call
  python bench/run.py                    # full run (needs credentials)
  python bench/run.py --runs 1 --only docker-cache,git-undo-pushed

API credentials come from the environment (ANTHROPIC_API_KEY, or an
`ant auth login` profile). This script never asks for or stores a key.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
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


CC_OPTIONAL_FLAGS = ["--tools", "--strict-mcp-config", "--max-turns"]


def claude_code_flags(claude: str) -> set[str]:
    """Which optional flags this Claude Code version supports."""
    try:
        out = subprocess.run([claude, "--help"], capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.TimeoutExpired):
        return set()
    return {f for f in CC_OPTIONAL_FLAGS if f in out}


def run_one_cc(claude: str, flags: set[str], model: str | None, system: str | None, prompt: str, workdir: str) -> dict:
    """One answer through Claude Code (`claude -p`), billed to the user's subscription.

    The zero-g text is appended to Claude Code's own system prompt, which is how
    people actually use it. Tools are turned off so every setup answers from
    knowledge only, in one turn.
    """
    cmd = [claude, "-p", prompt, "--output-format", "json"]
    if model:
        cmd += ["--model", model]
    if system:
        cmd += ["--append-system-prompt", system]
    if "--tools" in flags:
        cmd += ["--tools", ""]
    if "--strict-mcp-config" in flags:
        cmd += ["--strict-mcp-config"]
    if "--max-turns" in flags:
        cmd += ["--max-turns", "1"]

    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600, cwd=workdir)
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(f"claude exited {proc.returncode}: {(proc.stderr or proc.stdout).strip()[:300]}")
    if data.get("is_error"):
        raise RuntimeError(f"claude error: {str(data.get('result') or data.get('subtype'))[:300]}")

    text = data.get("result") or ""
    usage = data.get("usage") or {}
    return {
        "refused": False,
        "stop_reason": data.get("subtype"),
        "output_tokens": usage.get("output_tokens", 0),
        # No free token counter without the API: ~4 characters per token.
        "text_tokens": round(len(text) / 4),
        "words": word_count(text),
        "text": text,
        "model_used": ",".join(sorted((data.get("modelUsage") or {}).keys())) or None,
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
        f"Model `{meta['model']}` · effort `{meta['effort']}` · via {meta.get('backend', 'api')} · "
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
    if meta.get("backend") == "claude-code":
        lines += [
            "",
            "Run through Claude Code (`claude -p`, tools off): every setup keeps Claude "
            "Code's own system prompt, and zero-g or \"Be concise.\" is appended to it. "
            "Answer tokens are estimated at 4 characters per token.",
        ]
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


def finish(results: list[dict], prompts: list[dict], meta: dict) -> int:
    if not results:
        print("No results. Check access and the errors above.", file=sys.stderr)
        return 1
    used = sorted({r["model_used"] for r in results if r.get("model_used")})
    if used:
        meta["model"] = ", ".join(used)
    rows = summarize(results, prompts)
    table = to_markdown(rows, meta)
    out = BENCH / "results"
    out.mkdir(exist_ok=True)
    model_tag = re.sub(r"[^A-Za-z0-9._-]", "_", meta["model"])
    stem = f"{meta['date']}-{meta['backend']}-{model_tag}"
    (out / f"{stem}.json").write_text(
        json.dumps({"meta": meta, "summary": rows, "results": results}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (out / f"{stem}.md").write_text(table, encoding="utf-8")
    print()
    print(table)
    print(f"Saved: bench/results/{stem}.json and .md")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--backend", default="api", choices=["api", "claude-code"],
                    help="api: Anthropic API, billed per token. claude-code: `claude -p`, uses your subscription")
    ap.add_argument("--model", default=None, help=f"default: {DEFAULT_MODEL} (api) or Claude Code's default")
    ap.add_argument("--effort", default="medium", choices=["low", "medium", "high", "xhigh", "max"],
                    help="api backend only")
    ap.add_argument("--runs", type=int, default=3, help="runs per prompt per setup (default 3)")
    ap.add_argument("--only", default="", help="comma-separated prompt ids")
    ap.add_argument("--workers", type=int, default=None, help="parallel requests (default 4 api, 2 claude-code)")
    ap.add_argument("--dry-run", action="store_true", help="print the plan, call nothing")
    args = ap.parse_args()

    cc = args.backend == "claude-code"
    workers = args.workers or (2 if cc else 4)
    model = args.model or (None if cc else DEFAULT_MODEL)

    prompts = json.loads((BENCH / "prompts.json").read_text(encoding="utf-8"))
    if args.only:
        wanted = {s.strip() for s in args.only.split(",")}
        prompts = [p for p in prompts if p["id"] in wanted]
        if not prompts:
            print(f"No prompt matches --only {args.only}", file=sys.stderr)
            return 2

    skill = load_skill()
    print(f"Plan: {len(prompts)} prompts × {len(ARMS)} setups × {args.runs} runs via {args.backend}")
    if cc:
        print(f"Cost: no API charge; {len(prompts) * len(ARMS) * args.runs} requests count against your subscription limits.")
    else:
        print("Estimate:", estimate(prompts, args.runs, model, skill))

    claude = None
    if cc:
        claude = shutil.which("claude") or str(Path.home() / ".local" / "bin" / "claude")
        if not Path(claude).exists():
            print("Claude Code not found. Install it: curl -fsSL https://claude.ai/install.sh | bash", file=sys.stderr)
            return 2

    if args.dry_run:
        for p in prompts:
            for pat in p["must_include"]:
                re.compile(pat)
        print("Dry run: prompts and fact patterns are valid. Nothing was sent.")
        return 0

    jobs = [(arm, p, i) for p in prompts for arm in ARMS for i in range(args.runs)]
    results: list[dict] = []
    meta = {
        "backend": args.backend,
        "model": model or "claude-code-default",
        "effort": "default" if cc else args.effort,
        "runs": args.runs,
        "prompts": len(prompts),
        "date": dt.date.today().isoformat(),
    }

    if cc:
        flags = claude_code_flags(claude)
        print(f"Claude Code flags in use: {', '.join(sorted(flags)) or 'none'}")
        workdir = tempfile.mkdtemp(prefix="zero-g-bench-")  # empty dir: no project CLAUDE.md
        submit = lambda arm, p: (run_one_cc, claude, flags, model, system_for(arm, skill), p["prompt"], workdir)
        api_errors: tuple = ()
    else:
        try:
            import anthropic
        except ImportError:
            print("Install the SDK first: pip install anthropic", file=sys.stderr)
            return 2
        client = anthropic.Anthropic()
        submit = lambda arm, p: (run_one, client, model, args.effort, system_for(arm, skill), p["prompt"])
        api_errors = (anthropic.APIStatusError, anthropic.APIConnectionError)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(*submit(arm, p)): (arm, p, i) for arm, p, i in jobs}
        for done, fut in enumerate(as_completed(futures), 1):
            arm, p, i = futures[fut]
            try:
                r = fut.result()
            except (RuntimeError, subprocess.TimeoutExpired, *api_errors) as e:
                print(f"[{done}/{len(jobs)}] {arm} · {p['id']} · error: {e}", file=sys.stderr)
                continue
            r.update(arm=arm, prompt_id=p["id"], run=i)
            if r["refused"]:
                r["facts_hit"], r["facts_missing"] = 0, p["must_include"]
            else:
                r["facts_hit"], r["facts_missing"] = check_facts(r["text"], p["must_include"])
            results.append(r)
            tokens = "refused" if r["refused"] else f"{r['text_tokens']} tokens"
            print(f"[{done}/{len(jobs)}] {arm} · {p['id']} · {tokens}")

    return finish(results, prompts, meta)


if __name__ == "__main__":
    sys.exit(main())
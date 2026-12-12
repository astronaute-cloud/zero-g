#!/usr/bin/env python3
"""Does /auto-model save anything, and does the work stay correct?

Plays the same 10-message conversations in Claude Code twice: once with every
message on Opus, once with auto-model on. Two conversations: `mixed` (quick
asks, questions and code changes) and `questions` (no code change). Each is one
continuous session on a small project, so the cost of switching models
(re-reading the conversation without the prompt cache) is part of the result. Code changes are judged by
hidden tests, answers by the facts they must contain.

    python3 bench/auto_model.py --runs 3

Uses your Claude Code login. Cost is Claude Code's own estimate at API prices.
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import json
import re
import shutil
import statistics as st
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PROJECT = {
    "shop/__init__.py": "",
    "shop/cart.py": '''from shop.discounts import apply_discount


class Cart:
    def __init__(self):
        self.lines = []

    def add(self, name, price, qty=1):
        self.lines.append({"name": name, "price": price, "qty": qty})

    def total(self, code=None):
        amount = sum(line["price"] for line in self.lines)
        return apply_discount(amount, code)
''',
    "shop/discounts.py": '''CODES = {"WELCOME10": 0.10, "VIP25": 0.25}


def apply_discount(amount, code):
    if code in CODES:
        return round(amount * (1 - CODES[code]), 2)
    return amount
''',
    "shop/settings.py": '''import json

DEFAULTS = {"currency": "EUR", "free_shipping_from": 50}


def load_config(path):
    with open(path) as f:
        return {**DEFAULTS, **json.load(f)}
''',
    "shop/invoice.py": '''from shop.discounts import apply_discount


def invoice_line(label, amount, code=None):
    return f"{label}: {apply_discount(amount, code):.2f} EUR"
''',
    "tests/__init__.py": "",
    "tests/test_cart.py": '''import unittest

from shop.cart import Cart


class CartTest(unittest.TestCase):
    def test_single_item(self):
        cart = Cart()
        cart.add("mug", 10)
        self.assertEqual(cart.total(), 10)
''',
}

# kind is what a person would call the message; it is never shown to the model.
# facts: every regex must match the answer. hidden: Python that must run clean.
MIXED = [
    ("quick", "Hi! What does HTTP status 409 mean? One sentence.", [r"conflict"], None),
    ("question", "What does shop/cart.py do? Keep it short.", [r"total", r"discount"], None),
    ("question", "Which function reads the config file, and where is it?", [r"load_config", r"settings\.py"], None),
    ("code", "The cart total is wrong when a quantity is above 1. Fix it and add a test.", [],
     "from shop.cart import Cart\nc=Cart(); c.add('a',10,3); c.add('b',5)\nassert c.total()==35\nassert c.total('VIP25')==26.25"),
    ("quick", "Thanks! What's the git command to see the last 5 commits?", [r"git log.*5"], None),
    ("question", "Where is apply_discount called from?", [r"cart\.py", r"invoice\.py"], None),
    ("code", "Discount codes should ignore case and surrounding spaces. Change it and add a test.", [],
     "from shop.discounts import apply_discount as d\nassert d(100,' vip25 ')==75\nassert d(100,'Welcome10')==90\nassert d(100,None)==100\nassert d(100,'nope')==100"),
    ("quick", "How do I say \"your order has shipped\" in Spanish?", [r"pedido|orden"], None),
    ("code", "load_config crashes when the file does not exist. Return the defaults instead, and add a test.", [],
     "from shop.settings import load_config, DEFAULTS\nimport json\nr=load_config('/nope/x.json')\nassert r==DEFAULTS\nr['currency']='X'\nassert DEFAULTS['currency']=='EUR'\nopen('t_.json','w').write('{\"currency\":\"USD\"}')\nassert load_config('t_.json')=={'currency':'USD','free_shipping_from':50}"),
    ("question", "Summarize what changed in this session, in three bullets.", [r"quantit|qty", r"case|space", r"default"], None),
]

QUESTIONS = [
    ("quick", "Hi! What does HTTP status 409 mean? One sentence.", [r"conflict"], None),
    ("question", "What does shop/cart.py do? Keep it short.", [r"total", r"discount"], None),
    ("question", "Which function reads the config file, and where is it?", [r"load_config", r"settings\.py"], None),
    ("quick", "What's the git command to see the last 5 commits?", [r"git log.*5"], None),
    ("question", "Where is apply_discount called from?", [r"cart\.py", r"invoice\.py"], None),
    ("question", "Which discount codes exist, and how much does each take off?", [r"WELCOME10.*10", r"VIP25.*25"], None),
    ("quick", "How do I say \"your order has shipped\" in Spanish?", [r"pedido|orden"], None),
    ("question", "What are the default settings, and from what amount is shipping free?", [r"EUR", r"50"], None),
    ("question", "What do the tests cover today?", [r"single|one item|total"], None),
    ("quick", "Thanks! What does the acronym VAT stand for?", [r"value.added tax"], None),
]
SCENARIOS = {"mixed": MIXED, "questions": QUESTIONS}


def call(claude, plugin, cwd, session, prompt, first):
    cmd = [claude, "-p", prompt, "--model", "opus", "--plugin-dir", str(plugin),
           "--session-id" if first else "--resume", session,
           "--output-format", "stream-json", "--verbose", "--strict-mcp-config",
           "--permission-mode", "acceptEdits", "--allowedTools", "Bash(python3:*)", "Bash(git diff:*)", "Bash(git log:*)", "Bash(git status:*)"]
    began = time.time()
    run = subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=600)
    models, result = [], None
    for line in run.stdout.splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get("type") == "assistant" and not row.get("parent_tool_use_id"):
            name = row["message"].get("model", "")
            if name.startswith("claude") and name not in models:
                models.append(name)
        if row.get("type") == "result":
            result = row
    if result is None or result.get("is_error"):
        raise RuntimeError(f"{prompt[:40]!r}: {(result or {}).get('result') or run.stderr[:300]}")
    return {"answer": result["result"], "models": models, "seconds": round(time.time() - began, 1),
            "total_cost": result["total_cost_usd"], "usage": result["modelUsage"]}


def conversation(claude, plugin, scenario, arm, number):
    cwd = Path(tempfile.mkdtemp(prefix="zg-bench-"))
    try:
        for name, text in PROJECT.items():
            path = cwd / name
            path.parent.mkdir(exist_ok=True)
            path.write_text(text)
        git = ["git", "-c", "user.name=bench", "-c", "user.email=bench@example.invalid"]
        for args in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "start"]):
            subprocess.run(git + args, cwd=cwd, check=True)
        session, turns, before = str(uuid.uuid4()), [], 0.0
        for index, (kind, prompt, facts, hidden) in enumerate(SCENARIOS[scenario]):
            reply = call(claude, plugin, cwd, session, prompt, index == 0)
            missing = [f for f in facts if not re.search(f, reply["answer"], re.I | re.S)]
            passed = not missing
            if hidden:
                passed = subprocess.run([sys.executable, "-c", hidden], cwd=cwd, capture_output=True).returncode == 0
                (cwd / "t_.json").unlink(missing_ok=True)
            turns.append({"kind": kind, "prompt": prompt, "passed": passed, "missing": missing,
                          "models": reply["models"], "seconds": reply["seconds"],
                          "cost": round(reply["total_cost"] - before, 6), "answer": reply["answer"]})
            before = reply["total_cost"]
            print(f"  {scenario} {arm} run {number} · {index + 1}/10 {kind:8} {','.join(reply['models'])} · ok={passed}", flush=True)
        suite = subprocess.run([sys.executable, "-m", "unittest"], cwd=cwd, capture_output=True).returncode == 0
        return {"scenario": scenario, "arm": arm, "run": number, "cost": before, "seconds": round(sum(t["seconds"] for t in turns), 1),
                "passed": sum(t["passed"] for t in turns), "suite_green": suite, "usage": reply["usage"], "turns": turns}
    finally:
        shutil.rmtree(cwd, ignore_errors=True)


def to_markdown(meta, runs):
    out = ["# auto-model vs Opus on every message", "",
           f"{meta['date']} · Claude Code {meta['claude_code']} · {meta['runs']} conversations per row, 10 messages each"]
    for name, turns in SCENARIOS.items():
        here = [r for r in runs if r["scenario"] == name]
        kinds = [k for k in ("quick", "question", "code") if any(t[0] == k for t in turns)]
        made_of = ", ".join(f"{sum(t[0] == k for t in turns)} {k}" for k in kinds)
        out += ["", f"## {name} ({made_of})", "",
                "| Setup | Cost per conversation (median) | Range | Time (median) | Checks passed |", "|---|---:|---:|---:|---:|"]
        for arm in ("opus", "auto"):
            mine = [r for r in here if r["arm"] == arm]
            cost = [r["cost"] for r in mine]
            out.append(f"| {arm} | ${st.median(cost):.3f} | ${min(cost):.3f}–${max(cost):.3f} | {st.median(r['seconds'] for r in mine):.0f} s "
                       f"| {sum(r['passed'] for r in mine)}/{len(mine) * len(turns)} |")
        out += ["", "| # | Kind | Message | auto-model ran it on | opus, median | auto, median |", "|---:|---|---|---|---:|---:|"]
        for i, (kind, prompt, *_) in enumerate(turns):
            used = sorted({" + ".join(r["turns"][i]["models"]) for r in here if r["arm"] == "auto"})
            cell = [st.median(r["turns"][i]["cost"] for r in here if r["arm"] == arm) for arm in ("opus", "auto")]
            out.append(f"| {i + 1} | {kind} | {prompt} | {', '.join(used)} | ${cell[0]:.4f} | ${cell[1]:.4f} |")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    claude = shutil.which("claude") or sys.exit("claude not found: install Claude Code first")
    version = subprocess.run([claude, "--version"], capture_output=True, text=True).stdout.split()[0]
    # The on/off switch is shared by every session, so the arms run one after
    # the other, never together.
    def switch(word):
        subprocess.run([claude, "-p", f"/auto-model {word}", "--plugin-dir", str(ROOT)], stdin=subprocess.DEVNULL,
                       capture_output=True, text=True, check=True, cwd=tempfile.gettempdir())
    runs = []
    try:
        for scenario, arm in [(s, a) for s in SCENARIOS for a in ("opus", "auto")]:
            switch("off" if arm == "opus" else "on quick=haiku question=sonnet code=opus")
            with cf.ThreadPoolExecutor(args.workers) as pool:
                runs += pool.map(lambda n: conversation(claude, ROOT, scenario, arm, n), range(1, args.runs + 1))
    finally:
        switch("off")
    meta = {"date": dt.date.today().isoformat(), "claude_code": version, "runs": args.runs,
            "models": {"quick": "haiku", "question": "sonnet", "code": "opus"}}
    stem = ROOT / "bench" / "results" / f"{meta['date']}-auto-model"
    stem.with_suffix(".json").write_text(json.dumps({"meta": meta, "runs": runs}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    text = to_markdown(meta, runs)
    stem.with_suffix(".md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()

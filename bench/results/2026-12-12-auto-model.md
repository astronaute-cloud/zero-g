# auto-model vs Opus on every message

2026-12-12 · Claude Code 2.1.345 · 5 conversations per row, 10 messages each

## mixed (3 quick, 4 question, 3 code)

| Setup | Cost per conversation (median) | Range | Time (median) | Checks passed |
|---|---:|---:|---:|---:|
| opus | $0.320 | $0.306–$0.342 | 42 s | 50/50 |
| auto | $0.349 | $0.336–$0.365 | 50 s | 50/50 |

| # | Kind | Message | auto-model ran it on | opus, median | auto, median |
|---:|---|---|---|---:|---:|
| 1 | quick | Hi! What does HTTP status 409 mean? One sentence. | claude-haiku-5-5 | $0.1124 | $0.0029 |
| 2 | question | What does shop/cart.py do? Keep it short. | claude-sonnet-5-5 | $0.0160 | $0.0610 |
| 3 | question | Which function reads the config file, and where is it? | claude-sonnet-5-5 | $0.0171 | $0.0079 |
| 4 | code | The cart total is wrong when a quantity is above 1. Fix it and add a test. | claude-opus-5-5 | $0.0527 | $0.1593 |
| 5 | quick | Thanks! What's the git command to see the last 5 commits? | claude-haiku-5-5, claude-sonnet-5-5 | $0.0069 | $0.0028 |
| 6 | question | Where is apply_discount called from? | claude-sonnet-5-5 | $0.0077 | $0.0139 |
| 7 | code | Discount codes should ignore case and surrounding spaces. Change it and add a test. | claude-opus-5-5 | $0.0335 | $0.0370 |
| 8 | quick | How do I say "your order has shipped" in Spanish? | claude-haiku-5-5 | $0.0075 | $0.0006 |
| 9 | code | load_config crashes when the file does not exist. Return the defaults instead, and add a test. | claude-opus-5-5 | $0.0458 | $0.0444 |
| 10 | question | Summarize what changed in this session, in three bullets. | claude-sonnet-5-5 | $0.0109 | $0.0142 |

## questions (4 quick, 6 question)

| Setup | Cost per conversation (median) | Range | Time (median) | Checks passed |
|---|---:|---:|---:|---:|
| opus | $0.233 | $0.229–$0.240 | 26 s | 50/50 |
| auto | $0.112 | $0.108–$0.113 | 36 s | 50/50 |

| # | Kind | Message | auto-model ran it on | opus, median | auto, median |
|---:|---|---|---|---:|---:|
| 1 | quick | Hi! What does HTTP status 409 mean? One sentence. | claude-haiku-5-5 | $0.1124 | $0.0029 |
| 2 | question | What does shop/cart.py do? Keep it short. | claude-sonnet-5-5 | $0.0160 | $0.0612 |
| 3 | question | Which function reads the config file, and where is it? | claude-sonnet-5-5 | $0.0171 | $0.0080 |
| 4 | quick | What's the git command to see the last 5 commits? | claude-haiku-5-5 | $0.0059 | $0.0025 |
| 5 | question | Where is apply_discount called from? | claude-sonnet-5-5 | $0.0161 | $0.0080 |
| 6 | question | Which discount codes exist, and how much does each take off? | claude-sonnet-5-5 | $0.0151 | $0.0077 |
| 7 | quick | How do I say "your order has shipped" in Spanish? | claude-haiku-5-5 | $0.0065 | $0.0004 |
| 8 | question | What are the default settings, and from what amount is shipping free? | claude-sonnet-5-5 | $0.0186 | $0.0084 |
| 9 | question | What do the tests cover today? | claude-sonnet-5-5 | $0.0188 | $0.0126 |
| 10 | quick | Thanks! What does the acronym VAT stand for? | claude-haiku-5-5 | $0.0067 | $0.0004 |

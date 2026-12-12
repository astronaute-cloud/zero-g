# Benchmark

Measures how many tokens zero-g saves, and checks that the shorter answers
still say what they must.

## Run it

**With a Claude subscription** (Claude Code installed and logged in, no API
charge; the requests count against your plan's limits):

```bash
python bench/run.py --backend claude-code --dry-run
python bench/run.py --backend claude-code
```

Every setup keeps Claude Code's own system prompt; zero-g or "Be concise." is
appended to it, which is how people use it. Tools are off so each answer is
one turn. Answer tokens are estimated at 4 characters per token.

**With the API** (billed per token):

```bash
pip install anthropic
python bench/run.py --dry-run   # plan + cost estimate, sends nothing
python bench/run.py             # full run
```

Credentials come from your environment (`ANTHROPIC_API_KEY` or an
`ant auth login` profile). The script never asks for a key.

Options: `--model claude-sonnet-5-5`, `--effort low`, `--runs 5`,
`--only docker-cache,postgres-slow`. A full run on the default model
(12 prompts × 4 setups × 3 runs = 144 requests) costs about $2–3; the dry run
prints the estimate for your settings.

## What it compares

| Setup | System prompt |
|---|---|
| `baseline` | none |
| `concise` | "Be concise." |
| `zero-g` | the zero-g skill, standard level |
| `zero-g-max` | the zero-g skill, max level |

`concise` is there on purpose: zero-g should beat a one-line "be brief"
instruction, not only a bare model.

## What it measures

- **Answer tokens**: tokens of the visible answer, counted with the API's
  token counter. This is the number to compare.
- **Billed output tokens**: what the API bills, thinking included. Thinking
  varies run to run, so it is noisier.
- **Words**: the visible answer's word count.
- **Facts kept**: each prompt in [`prompts.json`](prompts.json) lists facts
  a correct answer must contain (`git revert`, `CREATE INDEX`, key rotation…),
  as case-insensitive regexes. Shorter only counts if this stays high.

Results go to `bench/results/<date>-<model>.json` (every answer, in full) and
a `.md` table.

## Caveats

- 12 questions are a sample, not every kind of task. Missions, debriefs and
  long agent sessions are not measured here.
- Results depend on the model, the effort level and the prompts. Run it on
  yours before quoting a number.
- Fact checks are regexes: they catch a missing command, not a wrong
  explanation. Read a few answers in the JSON file.
- The zero-g system prompt adds input tokens to each request. The script
  reports output only; input cost drops with prompt caching in real use.
- Refusals are excluded from the table and counted below it. No model
  fallback is used, so every answer comes from the model you chose.

## auto-model

```bash
python3 bench/auto_model.py --runs 5
python3 bench/make_auto_card.py
```

Needs Claude Code, logged in, on macOS, Linux or WSL. It plays two 10-message
conversations, `mixed` (questions and code changes) and `questions`, each with
every message on Opus and then with `/auto-model on`. It leaves auto-model off
when it ends.

- **Cost** is Claude Code's own estimate at API list prices, cache reads and
  writes and the sorting requests included. A subscription is not billed this way.
- **Checks**: code changes must pass tests the model never sees; answers must
  contain the facts they need, checked with regexes.
- **Limits**: short conversations, one tiny Python project, five runs. The
  prompts are clear-cut; real ones are harder to sort.

## Add a question

Append to `prompts.json`:

```json
{ "id": "my-case", "prompt": "…", "must_include": ["regex1", "regex2"] }
```

<div align="center">

<img src="assets/banner.svg" alt="zero-g: zero gravity for your coding agent" width="100%">

<p>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-58a6ff?style=flat-square"></a>
  <img alt="version 1.2.1" src="https://img.shields.io/badge/version-1.2.1-58a6ff?style=flat-square">
  <a href="#-quick-start"><img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-d97757?style=flat-square"></a>
  <a href="integrations/"><img alt="Cursor, Codex, Gemini, Copilot, Windsurf" src="https://img.shields.io/badge/also-Cursor%20%C2%B7%20Codex%20%C2%B7%20Gemini%20%C2%B7%20Copilot-30363d?style=flat-square"></a>
</p>

**English** · [Français](README.fr.md)

### Shorter answers. The right model for each step. Features shipped with a go/no-go.

zero-g is a free plugin for Claude Code, and a skill for other coding agents.<br>
Type `/zero-g`, then work as usual.

[**Quick start**](#-quick-start) · [**Before / after**](#-before--after) · [**Right model**](#-the-right-model-for-each-step) · [**Missions**](#-missions) · [**Commands**](#-all-commands) · [**Benchmark**](#-benchmark)

</div>

<br>

<p align="center">
  <img src="assets/demo.svg" alt="Start claude, type /zero-g, then /zero-g review: findings ranked, two blockers fixed, nothing committed" width="740">
</p>

## ✦ Quick start

**1. Install it once.** In your terminal:

```bash
claude plugin marketplace add astronaute-cloud/zero-g
claude plugin install zero-g@zero-g
```

**2. Open Claude Code in your project:**

```bash
cd my-project
claude
```

**3. Type `/zero-g`**, then ask for what you need:

```text
> /zero-g
  Zero-g on, standard level. What are we working on?
```

It stays on until you type `/zero-g off`. Using another agent?
[Codex, Gemini, Cursor, Copilot…](#-other-agents)

## ✦ What do you want to do?

| You want to… | Type |
|---|---|
| Get short, clear answers | `/zero-g` |
| Check your changes before a commit | `/zero-g review` |
| Fix a bug, with a test that proves it | `/zero-g fix <your bug>` |
| Build a feature from an idea or a document | `/zero-g mission <idea or file>` |
| Let the model change with each message | `/auto-model on` |
| Give each task of a mission to a fitting model | `/zero-g crew auto` |
| Stop for today, pick up tomorrow | `/zero-g debrief`, then `/zero-g resume` |

Every one of these, with a real answer: **[examples](examples/examples.md)**.

## ✦ Before / after

**You ask:** *"My Docker build reinstalls all pip packages every time I change
one line of code. Why?"*

#### ✅ With `/zero-g`: 119 words

> Copy `requirements.txt` and install before copying the rest of the code. In
> your `Dockerfile`, `COPY . .` (line 3) runs before `pip install` (line 4). Any
> changed file invalidates the `COPY` layer, and Docker then rebuilds every
> layer after it.
>
> ```diff
>  WORKDIR /app
> -COPY . .
> +COPY requirements.txt .
>  RUN pip install -r requirements.txt
> +COPY . .
>  CMD ["python", "-m", "api.server"]
> ```
>
> Now pip reruns only when `requirements.txt` or the base image changes.
>
> Check: build once, edit a line in `api/orders.py`, then build again. The
> `pip install` step should show `CACHED`.
>
> Also noticed: `CMD` runs `api.server`, but there is no `api/server.py` tracked
> in the repo, so the container will likely fail at startup. Want it next, or
> park it?

#### ❌ Without zero-g: 199 words

<details>
<summary>Show the long answer</summary>
<br>

> Your `Dockerfile` copies all your code before it installs packages:
>
> ```dockerfile
> COPY . .                              # line 3
> RUN pip install -r requirements.txt   # line 4
> ```
>
> Docker caches each step as a layer, and when one layer changes, it rebuilds
> every layer after it. Changing any file invalidates `COPY . .`, so
> `pip install` reruns even though `requirements.txt` is the same.
>
> To fix it, copy `requirements.txt` and install first, then copy the rest:
>
> ```dockerfile
> FROM python:3.12-slim
> WORKDIR /app
> COPY requirements.txt .
> RUN pip install -r requirements.txt
> COPY . .
> CMD ["python", "-m", "api.server"]
> ```
>
> The first build after this change will still install everything. After that,
> pip only reruns when `requirements.txt` or the base image changes, or if the
> build cache is cleared.
>
> I noticed two other things:
> - **Missing `.dockerignore`:** `COPY . .` also copies `.git`, `__pycache__`
>   and any local virtualenv into the image. Add a `.dockerignore` listing
>   those, so commits and stray files don't invalidate that layer or bloat the
>   image.
> - **Missing `api.server`:** `CMD` runs `api.server`, but there's no
>   `api/server.py` in the tracked files. Unless it's untracked or generated
>   elsewhere, the container will fail on startup.
>
> Want me to reorder the `Dockerfile` and add the `.dockerignore`?

</details>

Same fix, and the first line is the action. `/zero-g max` answers in 56 words.
These are real answers from Claude Opus 5.5. Shorter ones can drop a side
remark: here, the missing `.dockerignore`.

## ✦ The right model for each step

A quick question does not need your strongest model. A payment change does.
zero-g has two switches. Both are off until you turn them on, and they work
together.

| | `/auto-model on` | `/zero-g crew auto` |
|---|---|---|
| **What changes** | The model of your own session | Who does a task: a subagent on its own model |
| **When** | At each message you send | At each step of a mission, or a big task |
| **Good for** | Everyday use | Long missions, big searches |

### By need: `/auto-model on`

```text
> /auto-model on
  auto-model on · quick haiku · question sonnet · code opus
```

| You ask | It runs on |
|---|---|
| "What's the capital of Canada?" | **Haiku** |
| "Explain what `calc.py` does" | **Sonnet** |
| "Fix the bug in `add` and write a test" | **Opus** |
| "go", "yes", "defaults" | The same as the message before |

- If a question turns into editing, the rest of the answer moves to Opus.
- Choose your own: `/auto-model question=opus quick=sonnet`.
- Past 100,000 tokens of conversation it steps aside, and your own model answers.
- It stays on in every session until `/auto-model off`.

### By step: `/zero-g crew auto`

| Step | Who | Model |
|---|---|---|
| Intake, spec, plan | Your session | Yours, or Opus with `/auto-model on` |
| Search the code, read logs, run long tests | 🛰️ scout | **Haiku** |
| Build a small task (about 20 lines) | Your session | Yours, or Opus with `/auto-model on` |
| Build a bigger task | 🔧 builder | **Sonnet** |
| Build a risky task: payments, login, personal data, migrations | 🔧 builder | **Opus** |
| Review and security | 🔭 inspector | **Opus** |

- Risk decides, not size. `/zero-g crew eco` spends less, `max` uses stronger models.
- After two failures, the instruction is to move one model up.
- In a mission, the plan shows who does what before you say go.

Both are for Claude Code (tested on 2.1.345). **They do not always save
money:** [see the numbers](#does-auto-model-save-money).

## ✦ Missions

Give it an idea or a requirements document. It works in 8 steps and waits for
your word at 3 of them.

| Step | What happens | You say |
|---|---|---|
| 1. Intake | Reads everything, asks up to 5 questions with suggested answers | `defaults` |
| 2. Spec | Writes what "done" means, as checks | 🟢 `go` |
| 3. Plan | Cuts the work into small tasks, with times | 🟢 `go` |
| 4. Build | One task at a time, with tests | |
| 5. Review | Compares the code with the spec, fixes blockers | |
| 6. Security | Secrets, dependencies, login and input checks | |
| 7. Verify | Full tests, lint, types, build | |
| 8. Launch | Checklist, pull request, changelog, rollback plan | 🚀 `launch` |

A real one, shortened:

```text
> /zero-g mission add discount codes to total(): WELCOME10 takes 10% off, VIP25 takes 25% off …
  Mission 1/8 · INTAKE · Discount codes
  Open questions (reply "defaults" to accept my picks) …

> defaults
  Mission 2/8 · SPEC · Discount codes
  GO / NO-GO · spec
    [ ] total([10, 20], "WELCOME10") returns 27.0
    [ ] total([10, 20], "BOGUS") returns 30, with no exception …

> go
  Mission 3/8 · PLAN · Discount codes
  GO / NO-GO · plan
  1 task + review, security, verify, launch · ~15 min · covers checks 7/7 …

> go, build it
  Mission 4/8 · BUILD · Discount codes …
  Mission 5/8 · REVIEW · 0 blockers · 2 should-fix …
  Mission 6/8 · SECURITY · 0 fixed · 0 open …
```

Specs, plans and reports stay in `specs/` in your project.

> [!IMPORTANT]
> Nothing is pushed, merged or deployed without your clear yes.

## ✦ Never lose the thread

```text
> /zero-g park add rate limiting to the login route
  Parked (#1). Back to: fix #3 …

> /zero-g debrief
  Logged to specs/LOG.md · Next: in `total` (`api/orders.py`), raise `ValueError` when `qty < 1` …

(the next day, in a new session)

> /zero-g resume
  Last session (2026-12-12): both review blockers fixed. …
  Parked: 1 idea · `/zero-g parked` to see it
```

## ✦ All commands

| Command | What it does |
|---|---|
| `/zero-g` · `lite` · `max` | On · structure only · shortest answers |
| `/zero-g review` | Review and security check of your changes |
| `/zero-g fix <bug>` | Find the cause, fix it, prove it with a test |
| `/zero-g mission <idea or file>` | From idea to production |
| `/zero-g crew auto` · `eco` · `max` · `off` | A fitting model for each task |
| `/auto-model on` · `off` | A fitting model for each message |
| `/zero-g park <idea>` · `parked` | Set an idea aside · see them |
| `/zero-g done #2` · `drop #2` | Close an idea · drop it |
| `/zero-g debrief` · `resume` | Note where you stopped · pick up there |
| `/zero-g always` · `always max` · `always off` | On by itself in every session |
| `/zero-g status` · `help` | Where you are · all commands |
| `/zero-g off` | Off |

## ✦ Benchmark

<p align="center">
  <img src="assets/benchmark.svg" alt="zero-g benchmark: -51% answer tokens with /zero-g max, 100% of required facts kept" width="760">
</p>

12 developer questions, 3 runs each, on Claude Opus 5.5.

- **`/zero-g max`**: answers 51% shorter, every required fact kept.
- **`/zero-g`**: 31% shorter. A plain "Be concise." does about the same (30%).
  What zero-g adds is the order: the action first, then the steps.

### Does auto-model save money?

<p align="center">
  <img src="assets/auto-model.svg" alt="auto-model benchmark: cost per conversation -52% with questions only, +9% when questions and code are mixed" width="760">
</p>

Yes if you mostly ask questions, no if you mix in code.

| 10-message conversation | All on Opus | auto-model | Cost | Time |
|---|---:|---:|---:|---:|
| Questions only | $0.233 | $0.112 | **−52%** | 26 s → 36 s |
| Questions and code | $0.320 | $0.349 | **+9%** | 42 s → 50 s |

All 200 answers passed their check. The cost goes up with code because each
model reads the conversation again when it joins. These were short
conversations on a tiny project. The savings of `crew` are not measured.

Method and raw answers: [bench/](bench/).

## ✦ Other agents

**Codex, Gemini CLI, OpenCode**, and any agent that reads skills:

```bash
npx skills add astronaute-cloud/zero-g
```

**Cursor, Copilot, Windsurf:** one file to copy, see [integrations/](integrations/README.md).

**By hand:** copy `skills/zero-g/` to `~/.claude/skills/`, and `agents/` to
`~/.claude/agents/` for the crew.

`/auto-model` and `/zero-g always` need the Claude Code plugin.

## ✦ FAQ

<details>
<summary><b>How do I update it?</b></summary>
<br>

```bash
claude plugin marketplace update zero-g
claude plugin update zero-g@zero-g
```

Then restart Claude Code.

</details>

<details>
<summary><b>Will answers be too short?</b></summary>
<br>

Ask "explain" and you get the full length for that answer. Code, paths, numbers
and error text are never cut. Security warnings and questions to you stay in
full sentences.

</details>

<details>
<summary><b>Does every task become a mission?</b></summary>
<br>

No. Questions and small edits go straight to work. It offers a mission only for
a feature that touches 3 files or more, or when the need is unclear.

</details>

<details>
<summary><b>Can I turn it on for one project only?</b></summary>
<br>

Yes. Put `standard`, `lite`, `max` or `off` in a `.claude/zero-g` file in that
project. It wins over your own setting.

</details>

<br>

<div align="center">

If zero-g helps you, a ⭐ helps others find it.

MIT © [astronaute-cloud](https://github.com/astronaute-cloud)

</div>

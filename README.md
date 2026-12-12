<div align="center">

<img src="assets/banner.svg" alt="zero-g: zero gravity for your coding agent" width="100%">

<p>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-58a6ff?style=flat-square"></a>
  <img alt="version 1.2.0" src="https://img.shields.io/badge/version-1.2.0-58a6ff?style=flat-square">
  <a href="#-install"><img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-d97757?style=flat-square"></a>
  <a href="integrations/"><img alt="Cursor, Codex, Gemini, Copilot, Windsurf" src="https://img.shields.io/badge/also-Cursor%20%C2%B7%20Codex%20%C2%B7%20Gemini%20%C2%B7%20Copilot-30363d?style=flat-square"></a>
</p>

**English** · [Français](README.fr.md)

### Half the tokens. Every fact kept. Features shipped with a go/no-go.

zero-g is a skill for coding agents that strips the dead weight from every answer,<br>
keeps your focus across sessions, and takes a requirements doc all the way to production.

[**Install**](#-install) · [**Commands**](#-commands) · [**Missions**](#-missions-from-brief-to-production) · [**Benchmark**](#-benchmark)

</div>

<br>

<p align="center">
  <img src="assets/demo.svg" alt="/zero-g review in a terminal: four findings ranked, three fixed, nothing pushed" width="740">
</p>

## ✦ Why

Agents talk too much. Intros, restated questions, recaps, "let me know if…".
You pay for every token, and you lose your place in the wall of text.

| | Without zero-g | With zero-g |
|---|---|---|
| 🎯 **Payload first** | Intro, restated question, recap | The fix on line 1, exact strings untouched |
| ⚡ **Momentum** | Wall of text, you lose your place | Numbered moves, `[2/4]` markers, real time estimates |
| 🛰️ **Missions** | Agent guesses, skips review | Brief → spec → plan → build → review → security → verify → launch |
| 🔍 **Review & fix** | "Looks good to me" | Ranked findings with `file:line`, bugs fixed with a regression test |
| 🌙 **Orbit** | Side ideas derail you, tomorrow you forget | Park ideas in one line, resume any session in 10 seconds |

## ✦ Before / after

**You ask:** *"My Docker build reinstalls all pip packages every time I change
one line of code. Why?"*

#### ❌ Before: 229 words

> Thanks for sharing that! Docker build caching can definitely be confusing,
> so let's walk through what might be going on here.
>
> When Docker builds an image, it processes your Dockerfile instruction by
> instruction, and each instruction creates a layer. Docker caches these
> layers so that it can reuse them on later builds. However, there's an
> important rule: if any layer changes, every layer that comes after it has
> to be rebuilt as well.
>
> Looking at your Dockerfile, you have `COPY . .` before
> `RUN pip install -r requirements.txt`. This means that whenever you change
> any file in your project, even a single line of code, the `COPY . .` layer
> changes. And because the install step comes after it, Docker has to run
> `pip install` again from scratch.
>
> The good news is that this is easy to fix! The common approach is to copy
> only your requirements file first, install the dependencies, and then copy
> the rest of your code. That way, the dependency layer only gets rebuilt when
> `requirements.txt` actually changes.
>
> Here's what that could look like:
>
> ```dockerfile
> COPY requirements.txt .
> RUN pip install -r requirements.txt
> COPY . .
> ```
>
> After making this change, you should notice that your builds are much
> faster when you only modify your application code.
>
> I hope this helps! Let me know if you have any other questions about Docker
> or if anything is unclear.

#### ✅ After `/zero-g`: 49 words

> Move `COPY . .` below the install step in your `Dockerfile`. Right now any
> source edit invalidates the `pip install` layer.
>
> 1. `COPY requirements.txt .`
> 2. `RUN pip install -r requirements.txt`
> 3. `COPY . .`
>
> ~2 min. Next: run `docker build .` twice and check the second says `CACHED`.

Same fix, same facts. Almost five times shorter, and the first line is the action.

More side-by-side examples in [examples/](examples/before-after.md).

## ✦ Benchmark

<p align="center">
  <img src="assets/benchmark.svg" alt="zero-g benchmark: -51% answer tokens with /zero-g max, 100% of required facts kept" width="760">
</p>

12 developer questions, 3 runs each, on Claude Opus 5.5 through Claude Code.
Each answer is checked for the facts it must contain (`git revert`,
`CREATE INDEX`, key rotation…), so shorter never means wrong.

- **`/zero-g max`** halves answer length and keeps every required fact.
- **Standard level** is about as short as a plain "Be concise." (−31% vs −30%).
  What it adds is the shape: next move first, numbered steps, nothing dropped.

### Does auto-model save money?

<p align="center">
  <img src="assets/auto-model.svg" alt="auto-model benchmark: cost per conversation -52% with questions only, +9% when questions and code are mixed" width="760">
</p>

Yes when you mostly ask, no when you mix in code. Same conversations, with
every message on Opus or with [`/auto-model on`](#-auto-model-ask-it-picks-the-model):

| 10-message conversation | Opus only | auto-model | Cost | Time | Checks passed |
|---|---:|---:|---:|---:|---:|
| Questions only | $0.233 | $0.112 | **−52%** | 26 s → 36 s | 50/50 both |
| Questions and code | $0.320 | $0.349 | **+9%** | 42 s → 50 s | 50/50 both |

Each model keeps its own cache, so the first time one joins the conversation it
reads everything again. With code in the mix, Sonnet and Opus both pay that
entry price. These are short conversations on a tiny project: the entry price
weighs more here than in a long one.

Raw answers and the method are in [bench/](bench/). Run it on your own model
and tasks.

## ✦ Install

**Claude Code**

```bash
claude plugin marketplace add astronaute-cloud/zero-g
claude plugin install zero-g@zero-g
```

**Any agent with skills** (Codex, Gemini CLI, OpenCode…)

```bash
npx skills add astronaute-cloud/zero-g
```

<details>
<summary><b>Cursor, Copilot, Windsurf, or an agent without skills</b></summary>
<br>

A one-file rule for each agent, pointing to the skill. Setup in
[integrations/](integrations/README.md).

</details>

<details>
<summary><b>Manual</b></summary>
<br>

Copy `skills/zero-g/` into your agent's skills folder (Claude Code:
`~/.claude/skills/`).

</details>

Then type `/zero-g`. That's it.

## ✦ Commands

| Command | What it does |
|---|---|
| `/zero-g` | On, standard level |
| `/zero-g lite` · `max` | Structure only · densest output |
| `/zero-g mission <idea or file>` | Requirements to production, 3 gates |
| `/zero-g review` | Review + security check of your current changes, ranked |
| `/zero-g fix <bug>` | Reproduce, find the cause, fix, prove it with a test |
| `/auto-model on` | Your session changes model by itself, prompt by prompt |
| `/zero-g crew auto` | Each task on the right model (`auto`, `eco`, `max`, `off`) |
| `/zero-g park <idea>` | Save a side idea, stay on task |
| `/zero-g parked` · `done #2` · `drop #2` | See, close or drop parked ideas |
| `/zero-g debrief` | Log where you stopped and your next move |
| `/zero-g resume` | Pick up exactly where you left off |
| `/zero-g always max` | On in every session (`lite`, `standard`, `max`, `off`) |
| `/zero-g status` · `help` | Current level and phase · all commands |
| `/zero-g off` | Back to Earth |

## ✦ Missions: from brief to production

Hand it a requirements document (PRD, brief, spec, issue) or a
one-line idea. It runs 8 phases and stops at 3 gates where you decide.

| # | Phase | What happens | You |
|:-:|---|---|---|
| 1 | **Intake** | Reads every page, maps features, asks up to 5 questions with recommended answers | `defaults` |
| 2 | **Spec** | One spec per feature, observable checks, every requirement traced | 🟢 **go** |
| 3 | **Plan** | Flight plan of small tasks, each linked to checks, with estimates | 🟢 **go** |
| 4 | **Build** | Task by task, tests and one commit per task | watch |
| 5 | **Review** | Reviews the diff against the spec, fixes blockers | |
| 6 | **Security** | Secrets, dependency audit, injection/auth/input checks | |
| 7 | **Verify** | Full tests, lint, types, build | |
| 8 | **Launch** | Pre-flight checklist, PR, changelog, rollback plan | 🚀 **launch** |

```text
You:    /zero-g mission docs/requirements.pdf
Agent:  Mission 1/8 · INTAKE · Shop v2
        Feature map: 1. Order export · M   2. Promo codes · M
        Open questions (reply "defaults"): …
You:    defaults
Agent:  Mission 2/8 · SPEC · 2 specs · requirements covered 14/14
        GO / NO-GO · spec
You:    go
Agent:  Mission 3/8 · PLAN · 9 tasks · ~6 h · covers checks 11/11
        GO / NO-GO · plan
You:    build it
Agent:  task 1/9 · add orders.exported_at migration … task 9/9
        Review · 1 blocker fixed · 2 should-fix
        Security · 1 high fixed (missing ownership check) · npm audit clean
        Verify · checks 11/11 · tests 64/64 · build ok
        LAUNCH · Shop v2 · pre-flight 9/9 · reply "launch" to push
```

Everything is written to `specs/` in your repo: specs, flight plans with
review and security reports, and the mission log. The next session or
teammate knows what was promised, what was checked, and how to roll back.

> [!IMPORTANT]
> Nothing is pushed, merged or deployed without your explicit yes, one step
> at a time. No force push, ever. Review and security are skipped only if you
> say so, and the skip is written into the PR.

## ✦ Auto-model: ask, it picks the model

Type `/auto-model on` once. Then just ask. Each prompt is sorted by a small
model, and your session answers on the one that fits:

| You type | It runs on |
|---|---|
| "Thanks! What's the capital of Japan?" | **Haiku** |
| "Explain what `calc.py` does" | **Sonnet** |
| "Fix the bug in `add` and write a test" | **Opus** |

- **It stays on until you say off**, in every session. `/auto-model off` puts
  you back on your `/model` choice.
- **Your own mapping:** `/auto-model question=opus quick=sonnet`.
- **If a question turns into editing,** the rest of the turn moves to the code
  model.
- **In a long conversation it steps aside.** Past 100,000 tokens your own model
  answers: a new model would have to read everything again without the cache.

Claude Code plugin only, tested on version 2.1.345. Sorting adds one small
Haiku request per prompt, with the start of your message and of the one
before. Answers take a little longer, and it costs less only when you mostly
ask questions: [see the benchmark](#does-auto-model-save-money).

## ✦ Crew: the right model for each task

Searching a repo does not need your strongest model. A payment change does.
`/zero-g crew auto` sends each piece of work to a subagent that fits:

| Role | Does | Model |
|---|---|---|
| 🛰️ **scout** | Searches, reads logs, runs tests | Haiku |
| 🔧 **builder** | Builds one planned task with its tests | Sonnet, or Opus if risky |
| 🔭 **inspector** | Reviews the diff, security pass | Opus |

- **Risk decides, not size.** Auth, payments, personal data and migrations
  always get the top model, even in `eco`.
- **It escalates.** Two failures on one model: the next one up takes over,
  with the error and what was already ruled out.
- **Small work stays put.** A subagent starts cold, so quick edits and
  questions stay in your session.

Off by default. In a mission, the plan shows the crew before you say go. The
crew never changes your session's own model; `/auto-model` does that. The three agents come
with the Claude Code plugin; for a manual install, also copy `agents/` to
`~/.claude/agents/`.

## ✦ Orbit: never lose the thread

```text
You:    /zero-g park add rate limiting to the login route
Agent:  Parked (#3). Back to: order export tests.

You:    done for today
Agent:  Want a debrief before you go?
You:    /zero-g debrief
Agent:  Logged to specs/LOG.md · Next: run `npm test -- export.test.ts`
        Next time: /zero-g resume

(next morning)
You:    /zero-g resume
Agent:  Last session (2026-12-05): CSV export works for 10k orders
        Where: Mission 7/8 · VERIFY · checks 2/3
        Next: run `npm test -- export.test.ts`, fix the date-format failure
        Parked: 3 ideas · /zero-g parked to see them
```

Plain Markdown in your repo: `specs/LOG.md` and `specs/PARKED.md`.

## ✦ Always on

`/zero-g always` saves your level to `~/.claude/zero-g`. The plugin's
session-start hook switches zero-g on in every new session, and offers
`/zero-g resume` when the project has a mission log. A `.claude/zero-g` file
in a repo overrides it for that project (`off` works too).

Without the plugin, add this line to your `CLAUDE.md` or `AGENTS.md`:

```text
Use the zero-g skill at standard level in every session.
```

## ✦ Never compressed

Security warnings, destructive commands (it asks first), the questions it asks
you, and everything it writes to disk: code, comments, commits, docs, specs.
Code, paths, numbers, error text and words like *not* or *only* are never cut.

## ✦ FAQ

<details>
<summary><b>Is it only for ADHD?</b></summary>
<br>

No. It is designed around how distractible readers act on text, and that
helps anyone reading agent output between two other tasks.

</details>

<details>
<summary><b>Does every task become a mission?</b></summary>
<br>

No. Questions and small edits go straight to work, bugs go to `/zero-g fix`.
It only offers a mission for features that touch 3+ files or have fuzzy
requirements.

</details>

<details>
<summary><b>Does it work outside Claude Code?</b></summary>
<br>

Yes. Any agent that reads skills gets it through `npx skills add`. Cursor,
Copilot, Windsurf and agents that read `AGENTS.md` or `GEMINI.md` get a
one-file rule from [integrations/](integrations/README.md). The always-on
hook is Claude Code only.

</details>

<details>
<summary><b>Will it make answers too short to be useful?</b></summary>
<br>

Ask "explain" or "walk me through" and it switches to full length for that
answer. Security warnings and questions to you are always in full sentences.
The benchmark checks that required facts survive the cut.

</details>

<br>

<div align="center">

If zero-g saves you tokens or keeps you on track, a ⭐ helps others find it.

MIT © [astronaute-cloud](https://github.com/astronaute-cloud)

</div>

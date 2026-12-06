# 🚀 zero-g

**Zero gravity for your coding agent.** No dead weight in its answers: the
next move comes first, every exact detail stays, and big features fly as
missions with a go/no-go before any code.

![zero-g review in a terminal](assets/demo.svg)

| | Without zero-g | With zero-g |
|---|---|---|
| **Payload first** | Intro, restated question, recap, "let me know!" | The fix on line 1, exact strings kept |
| **Momentum** | Wall of text, you lose your place | Numbered moves, `[2/4]` markers, real time estimates |
| **Missions** | Agent guesses, skips review, "works on my machine" | Requirements doc to production: spec, plan, build, review, security, verify, launch |
| **Orbit** | Side ideas derail you, tomorrow you forget where you were | Park ideas in one line, resume any session in 10 seconds |

## Before / after

**Before**
> Thanks for sharing that! Docker build caching can definitely be confusing,
> so let's walk through what might be going on. When Docker builds an image,
> it caches each layer, and if any layer changes, every layer after it…
> *(15 more lines)* …Hope that helps, feel free to ask if anything is unclear!

**After `/zero-g`**
> Move `COPY . .` below `RUN pip install -r requirements.txt` in your
> `Dockerfile`. Any source edit currently invalidates the install layer.
>
> 1. `COPY requirements.txt .`
> 2. `RUN pip install -r requirements.txt`
> 3. `COPY . .`
>
> ~2 min. Next: `docker build .` twice and check the second says `CACHED`.

More in [examples/](examples/before-after.md).

## Install

**Claude Code**
```bash
claude plugin marketplace add astronaute-cloud/zero-g
claude plugin install zero-g@zero-g
```

**Any agent with skills (Cursor, Codex, Gemini CLI, OpenCode…)**
```bash
npx skills add astronaute-cloud/zero-g
```

**Cursor, Copilot, Windsurf, or an agent without skills:** a one-file rule
for each, in [integrations/](integrations/).

**Manual:** copy `skills/zero-g/` into your agent's skills folder
(Claude Code: `~/.claude/skills/`).

## Controls

| Command | Effect |
|---|---|
| `/zero-g` | On |
| `/zero-g lite` | Structure only, normal sentences |
| `/zero-g max` | Densest output |
| `/zero-g mission <idea or file>` | Requirements to production, 3 gates |
| `/zero-g review` | Review + security check of your current changes, findings ranked |
| `/zero-g fix <bug>` | Reproduce, find the cause, fix, prove it with a regression test |
| `/zero-g park <idea>` | Save a side idea, stay on task |
| `/zero-g parked` | See parked ideas, "do #2" to start one |
| `/zero-g done #2` / `drop #2` | Close a parked idea |
| `/zero-g debrief` | Log where you stopped and your next move |
| `/zero-g resume` | Pick up exactly where you left off |
| `/zero-g always max` | On in every session (`lite`, `standard`, `max`, `off`) |
| `/zero-g status` | Level and mission phase |
| `/zero-g help` | All commands, in chat |
| `/zero-g off` | Back to Earth |

## Orbit: never lose the thread

```
You:    /zero-g park add rate limiting to the login route
Agent:  Parked (#3). Back to: order export tests.

You:    done for today
Agent:  Want a debrief before you go?
You:    /zero-g debrief
Agent:  ## 2026-12-05 18:40
        - Done: CSV export works for 10k orders in 2.1 s
        - State: Mission 4/5 · Verify · checks 2/3
        - Next: run `npm test -- export.test.ts`, fix the date-format failure
        - Open: none
        - Parked: 3 ideas
        Logged. Next time: /zero-g resume

(next morning)
You:    /zero-g resume
Agent:  Last session (2026-12-05): CSV export works for 10k orders
        Where: Mission 4/5 · Verify · checks 2/3
        Next: run `npm test -- export.test.ts`, fix the date-format failure
        Parked: 3 ideas · /zero-g parked to see them
```

Everything lives in `specs/LOG.md` and `specs/PARKED.md`, plain Markdown in
your repo.

## Always on

`/zero-g always` saves your level to `~/.claude/zero-g`. The plugin's
session-start hook then switches zero-g on in every new session, and offers
`/zero-g resume` when the project has a mission log. Put a `.claude/zero-g`
file in a repo to override it for that project (`off` works too).

Without the plugin (manual install or other agents), add this line to your
`CLAUDE.md` or `AGENTS.md`:

```
Use the zero-g skill at standard level in every session.
```

## Missions: requirements doc to production

Hand it a requirements document (PRD, brief, cahier des charges, issue) or a
one-line idea. It runs 8 phases and stops at 3 gates where you decide.

| # | Phase | What happens | You |
|---|---|---|---|
| 1 | Intake | Reads every page, maps features, asks up to 5 questions with recommended answers | "defaults" |
| 2 | Spec | One spec per feature, observable checks, every requirement traced | **gate: "go"** |
| 3 | Plan | Flight plan of small tasks, each linked to checks, with estimates | **gate: "go"** |
| 4 | Build | Works the plan task by task, tests and one commit per task | watch |
| 5 | Review | Reviews the diff against the spec, fixes blockers | |
| 6 | Security | Secrets, dependency audit, injection/auth/input checks, fixes critical and high | |
| 7 | Verify | Full tests, lint, types, build | |
| 8 | Launch | Pre-flight checklist, PR, changelog, rollback plan | **gate: "launch"**, each push/deploy confirmed |

```
You:    /zero-g mission docs/cahier-des-charges.pdf
Agent:  Mission 1/8 · INTAKE · Shop v2
        Summary: … Feature map: 1. Order export · M  2. Promo codes · M …
        Open questions (reply "defaults"): …
You:    defaults
Agent:  Mission 2/8 · SPEC · 2 specs written · requirements covered 14/14
        GO / NO-GO · spec
You:    go
Agent:  Mission 3/8 · PLAN · 9 tasks · ~6 h · covers checks 11/11
        GO / NO-GO · plan
You:    fais le todo
Agent:  task 1/9 · add orders.exported_at migration … task 9/9 ✓
        Review · 1 blocker fixed · 2 should-fix
        Security · 1 high fixed (missing ownership check) · npm audit clean
        Verify · checks 11/11 · tests 64/64 · build ok
        LAUNCH · Shop v2 · pre-flight 8/8 · Reply "launch" to push
```

Everything is written to your repo under `specs/` (specs, flight plans with
review and security reports, mission log), so the next session or teammate
knows what was promised, what was checked, and how to roll back.

Safety: nothing is pushed, merged or deployed without your explicit yes, step
by step. No force push, ever. Review and security can only be skipped if you
say so, and the skip is written into the PR.

## Never compressed

Security warnings, destructive commands (it asks first), questions it asks
you, and everything it writes to disk: code, comments, commits, docs, specs.
Code, paths, numbers, error text and words like *not* or *only* are never cut.

## FAQ

**Does it save tokens?** Yes, measured. 12 dev questions, 3 runs each, on
Claude Opus 5.5 through Claude Code:

![zero-g benchmark: -51% answer tokens with /zero-g max, 100% of required facts kept](assets/benchmark.svg)

`/zero-g max` cuts answers by half and still keeps every required fact.
Standard level is about as short as a plain "Be concise." (−31% vs −30%);
what it adds is the shape: next move first, numbered steps, nothing dropped.
Raw answers and the method are in [`bench/`](bench/); run it on your own
model and tasks.

**Is it only for ADHD?** No. It is designed around how distractible readers
act on text, and that helps anyone reading agent output between other tasks.

**Does every task become a mission?** No. Questions, bug fixes and small edits
go straight to work. It only offers a mission for features that touch 3+ files
or have fuzzy requirements.

## License

MIT © astronaute-cloud

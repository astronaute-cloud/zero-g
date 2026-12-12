# Crew: the right model for each task

Easy work does not need the strongest model, and risky work should not get the
cheapest. The crew sends each piece of work to a subagent on a fitting model.
The session's own model stays in command: it talks to the user, decides, and
checks what comes back. A skill cannot change the session's model; that is the
user's `/model`, or the plugin's `/auto-model on`, which picks one per prompt.

## When the crew may be used

- **Off** by default outside missions. `/zero-g crew auto`, `eco` or `max`
  turns it on.
- **In a mission**, the plan gate shows the crew line. The user's "go" on that
  gate approves it for phases 4 to 7. "go, no crew" runs everything in the
  session.
- If the harness or the user restricts subagents, that wins.

## Delegate or do it here

A subagent starts cold: it must re-read what you already know. Delegate only
when one of these is true:

- It must read a lot to return a little (wide search, long logs, test output).
- It is a planned task with its files and checks already written down.
- It needs fresh eyes (review, security, a bug that resisted two attempts).

Do it here when it is a question, an edit of about 20 lines or less, anything
that takes fewer than about 5 tool calls, anything that depends on the
conversation, or anything that needs the user.

## Who does what

| Role | Work | `eco` | `auto` | `max` |
|---|---|---|---|---|
| `scout` | Search, trace usages, read logs, run tests | haiku | haiku | sonnet |
| `builder` | One planned task with its tests | sonnet | sonnet | opus |
| `builder`, risky task | Same, on a risk listed below | opus | opus | opus |
| `inspector` | Diff review | sonnet | opus | opus |
| `inspector`, security | Security pass, resisting bugs | opus | opus | opus |

**Risky:** auth, permissions, payments, personal data, secrets, migrations,
deleting data, concurrency, cryptography, a public API others depend on.
Risk picks the model, not size: a 3-line auth change is risky, a 300-line
rename is not. No profile lowers a risky task or the security pass.

## Sending

Claude Code plugin: use the agent types `zero-g:scout`, `zero-g:builder` and
`zero-g:inspector`, and pass `model` when the table differs from the role's
default (haiku, sonnet, opus). Types not installed: use a general-purpose
agent with that `model`, and put the role's rules in the brief (scout and
inspector never edit; builder stays in its files and never commits).

No subagents, or no choice of model: do the work in the session, and say so
once. Other model families: small, middle and top model of that family. Never
name a model you have not confirmed exists. A model that is refused or
unavailable: use the session's model.

Every brief stands alone:

```
Task: <one outcome>
Files: <paths it may touch or should start from>
Checks: <the "Done when" lines it must meet>
Known: <decisions and facts already established>
Return: <the role's reply form>
```

Never put secrets in a brief.

- Scouts and inspectors can run in parallel.
- Builders run one at a time, unless their file lists do not overlap at all.
- The session commits, after checking. Subagents never commit or push.

## Check, then escalate

A subagent's report is a claim. Before ticking a task, look at the diff and
run the task's tests. Confirm a blocker at its `file:line` before fixing it.

When a result is wrong, `FAILED`, or fails its checks:

1. Bad brief (missing file, unclear check): fix the brief, same model, once.
2. Good brief: one model up (haiku, sonnet, opus), and pass on the error and
   what was ruled out. Never a third try on the same model.
3. Failed on the top model: stop, `HOLD`, and tell the user what is known.

`BLOCKED` is not a failure: answer it or ask the user. Do not escalate.

Say an escalation in one line: `task 4/11 · sonnet failed twice on <error> ·
retrying on opus`.

## Showing it

- Plan gate: `Crew auto: 6 tasks sonnet · 2 tasks opus (auth, migration) ·
  review + security opus`.
- Progress: add the model, `task 4/11 · <task> · sonnet · checks 6/20`.
- `/zero-g crew` alone: current profile and its column of the table, nothing
  else.

Never claim money or tokens saved unless you measured them.

## Saving the choice

`/zero-g crew <profile>` lasts for the session. `/zero-g crew <profile>
always` writes the one word to `~/.claude/zero-g-crew` (or
`<project>/.claude/zero-g-crew` for one project). The plugin hook reads it at
session start, when zero-g itself is always on.

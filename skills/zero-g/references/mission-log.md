# Mission log, parking and always-on

Read this for `/zero-g debrief`, `/zero-g resume`, `/zero-g park`,
`/zero-g parked`, `/zero-g done`, `/zero-g drop`, or `/zero-g always`.

All files live in the project's `specs/` folder. No repo or no write access:
show the entry in chat, say "not saved", and stop there.

## Debrief · `specs/LOG.md`

Goal: tomorrow's session starts in 10 seconds instead of 10 minutes.

1. Look at what happened this session: files changed, tests run, mission
   phase, open questions.
2. Prepend one entry to `specs/LOG.md` (create it with a `# Mission log` title
   if missing). Newest entry on top. Keep the 20 latest; delete older ones.
3. Do not repeat the entry in chat. Reply in two lines:
   `Logged to specs/LOG.md · Next: <Next line>` then `Next time: /zero-g resume`.

Time comes from the system clock (`date`, `Get-Date`). If you cannot read it,
write the date only.

Entry format, 4–6 lines, no prose paragraphs:

```markdown
## YYYY-MM-DD HH:MM
- Done: <what now works, concrete>
- State: <Mission 3/5 · Build · checks 2/5 · specs/features/<file>.md> or <no mission>
- Next: <one move under 2 minutes, with the exact file or command>
- Open: <blocker or question, or "none">
- Parked: <count> ideas in specs/PARKED.md
```

"Next" is the most important line. Make it startable cold: "Run
`npm test -- export.test.ts`, fix the first failure", not "continue tests".
When the next move is a decision, write it as one: "Reply `go` to launch
order export".

Offer a debrief in one line when the user signals the end of a session
("done for today", "see you tomorrow", "gotta go", "bye", or the same in
the user's language). If a question is still
pending, fold both into that line: "Launch is still waiting on your yes.
Debrief before you go?"

## Resume

1. Read the top entry of `specs/LOG.md`, any `Draft` rows in
   `specs/features/INDEX.md`, and the open count in `specs/PARKED.md`.
2. Reply in at most 4 lines:
   ```
   Last session (YYYY-MM-DD): <Done line>
   Where: <State line>
   Next: <Next line>
   Parked: <n> ideas · /zero-g parked to see them
   ```
3. Check the "Next" step is still valid before presenting it, with read-only
   checks only: files exist, `git log` / `git status`, running the test suite.
   Never edit files during resume. If it is stale, say so and give the
   corrected next move.
4. Wait for the user. Do not start the work unasked.

`/zero-g resume` also turns zero-g on (standard level) if it was off.

No log: "No mission log yet. Run /zero-g debrief at the end of a session."

## Park · `specs/PARKED.md`

Goal: an idea that shows up mid-task is saved in one line, and focus returns
to the task immediately.

`/zero-g park <idea>`:

1. Append to `specs/PARKED.md` (create it with a `# Parked` title if missing):
   ```markdown
   - [ ] YYYY-MM-DD · <idea, one line> · from: <current task, 3–6 words>
   ```
2. Reply in one line: `Parked (#<n>). Back to: <current task>.`
   `#n` is the item's position among all item lines in the file (`- [ ]`,
   `- [x]`, `- [-]`), counted from 1. Items are only appended, never
   removed, so `#n` never changes.
   If you were mid-work, continue in the same reply (mission header included).
   If the task is waiting on the user, restate that one pending question
   instead, in one line.

"Also noticed" lines offer two answers: "Want it next, or park it?". If the
user says "park", park it the same way.

`/zero-g parked`: list open items, newest first, at most 5, each with its
stable `#n`, then `<n> open`. None open: `No open ideas · <n> closed.`
"do #2" means the item with `#2`, not the second line of the list. It starts
that item: append ` · started YYYY-MM-DD` (it stays open until `done`), then
treat it as a new request (a mission if it qualifies).

Closing an item, only on the user's word. Never delete a line: `#n` must
stay stable, so items are marked, not removed.

- `/zero-g done #n`: the idea was done (here or elsewhere). Change `- [ ]` to
  `- [x]` and append ` · done YYYY-MM-DD`. Reply `Closed #n.`
- `/zero-g drop #n`: the idea is not worth doing. Change `- [ ]` to `- [-]`
  and append ` · dropped YYYY-MM-DD`. Reply `Dropped #n.`
- Several at once: `drop #2 #5`, reply `Dropped #2 #5.` Unknown number: say
  so and show `/zero-g parked`. Already closed: `#3 was already done
  (YYYY-MM-DD). Nothing changed.`

`/zero-g parked` shows only `- [ ]` items. Never park, close or drop on your
own.

## Always-on

`/zero-g always [lite|standard|max]`: write the level to `~/.claude/zero-g`
(all projects) or, if the user says "this project", to
`<project>/.claude/zero-g`. It also switches the current session to that
level. Confirm in one line where it was saved.
`/zero-g always off`: write `off` to the same file. A project file overrides
the user file.

This works through the plugin's SessionStart hook. You cannot see whether the
plugin is installed, so add one line to the confirmation: "Needs the zero-g
plugin. Manual install? Add the line below to CLAUDE.md or AGENTS.md." Ask
before editing those files yourself:

```
Use the zero-g skill at standard level in every session.
```

# Mission pipeline: requirements to production

Eight phases, three gates. A gate needs the user's explicit word ("go",
"yes", "approved", "build it", "ship it", or the same in the user's
language). Silence, "ok?" or "looks fine
but…" is not a go. Nothing past a gate starts before it.

```
1 Intake  2 Spec [gate]  3 Plan [gate]  4 Build  5 Review  6 Security  7 Verify  8 Launch [gate]
```

Header on every mission reply: `Mission <n>/8 · <PHASE> · <mission name>`.
It is the first line; the action or question the user needs comes right
after it, unless the reply ends with a gate block, which already carries the
question (do not ask it twice). A reply that covers several phases repeats the header at the start
of each phase.

After the plan gate, phases 4 to 7 run back to back with no stop: "build
it" means build, review, secure and verify. The run stops early only on a
`HOLD`, a `NO-GO`, or a finding that needs the user's decision; otherwise the
next stop is the Launch gate.

---

## 1. Intake

Input can be a file path (`.md`, `.txt`, `.pdf`, `.docx`, …), a folder, a URL
the user gave, pasted text, or a one-line idea.

1. Read everything. Every page, every attachment, every linked file inside the
   repo. If a file cannot be opened, say which one and ask for a paste. Never
   pretend to have read what you could not open.
2. Read the repo too: stack, structure, existing `specs/`, test setup, CI
   and deploy files. The plan must fit what exists. No `specs/` yet: it is
   scaffolded in the Spec phase, plus baseline files (dated `0000-01-01`,
   `Live`) only for existing features this mission touches. See
   `spec-workflow.md`.
3. Extract, for yourself: goals, users, features, business rules, data,
   integrations, non-functional needs (performance, security, accessibility,
   GDPR/RGPD, i18n), constraints (stack, hosting, budget, deadline), and
   anything contradictory or missing.
4. Reply:

```
Mission 1/8 · INTAKE · <name>

Summary
<5 lines max: what is being built, for whom, key constraint>

Feature map (build order)
1. <feature> · <size S/M/L> · <why this order>
2. …

Open questions (reply "defaults" to accept my picks)
1. <question>? Recommended: <answer>, because <reason>.
…

Out of scope as I read it: <list, or "nothing">
```

At most 5 questions, the ones that change the design. Contradictions in the
document are always a question. A one-line idea gets at most 3 questions and a
one-item feature map.

Large document (more than ~8 features): propose a first release of the most
important features and park the rest with `/zero-g park`, after a yes.

## 2. Spec (gate)

1. After the answers, write one spec per feature in
   `specs/features/YYYY-MM-DD-<slug>.md` from `templates.md`, status `Draft`.
2. Each spec: 4–8 "Done when" checks, observable by a person or a test.
   Non-functional requirements from the document become checks too
   ("Search returns in under 300 ms with 10,000 products").
3. Trace: every requirement in the document maps to a check, to "Not
   included", or to a parked item. Constraints that are not behavior
   (deadline, budget, stack, hosting) go to the plan's "Constraints" line.
   Nothing silently dropped.
4. Reply with the file paths, then the gate:

```
GO / NO-GO · spec · <name>
<feature 1>
  [ ] <check>
  [ ] <check>
<feature 2>
  [ ] <check>
Requirements covered: <n>/<n> (unmapped: none)
Reply "go" to plan, or say what to change.
```

Changes requested: edit the specs, show only what changed, re-print the gate.

## 3. Plan (gate)

Write `specs/plans/YYYY-MM-DD-<slug>.md` from `templates.md`.

Rules for tasks:
- Ordered so the app works after each task where possible (thin vertical
  slices before polish).
- Each task under ~1 hour of agent work, one clear outcome, names the files it
  touches, lists the checks it covers, and includes its own tests.
- First tasks: setup the mission needs (dependencies, migrations, config),
  each a separate task.
- Last tasks are fixed: `Review`, `Security`, `Verify`, `Launch`.
- Every check is covered by at least one task.

Reply with the path, the task list (numbered, full, no five-item cap), the
total estimate, then:

`<n> tasks` counts build tasks only, not the four fixed phases.

```
GO / NO-GO · plan · <name>
<n> tasks + review, security, verify, launch · ~<estimate> · covers checks <n>/<n>
Risky steps: <migrations, data changes, new dependencies, or "none">
Crew <profile>: <n> tasks <model> · <n> tasks <model> (<risk>) · review + security <model>
Reply "go" to build ("build it" works too), or say what to change.
```

The crew line follows `crew.md` (`auto` unless the user chose a profile).
Leave it out when the harness has no subagents or the user turned the crew
off; everything then runs in the session. "go, no crew" does the same.

## 4. Build

- Work the tasks in order. One progress line per task when it lands:
  `task 4/11 · <task> · <n> tests · checks 6/20`.
- After each: tick it in the plan file (`- [x]`), note files changed and tests
  added. Run that task's tests before moving on.
- With a crew: one builder per task, then check its diff and tests yourself
  before ticking and committing. Escalation rules are in `crew.md`.
- Commit after each task if the repo uses git and the user has not said
  otherwise: one commit per task, message `<type>: <task outcome>`. Never push
  during Build.
- Blocked: `HOLD` (spec unclear) or `NO-GO` (clash) as in SKILL.md, then stop
  and wait. Do not guess around a blocker.
- A task turns out bigger than planned: split it in the plan file, say so in
  one line, continue.
- Anything not in the plan goes to "Also noticed" or park, never into the code.
- Between tasks, report only progress lines. Full report at the end of Build:
  `Build done · tasks <n>/<n> · checks <n>/<n> covered · <n> commits`.

## 5. Review

Use the review checklist in `review-security.md` on the whole mission diff
(`git diff <base>...HEAD`).

- Blockers in the mission's own code: fix them now, one commit each, re-run
  the affected tests.
- Other findings: write them in the plan file's "Review" section with
  severity and `file:line`.
- Reply: `Review · <n> blockers fixed · <n> should-fix · <n> nits` plus the
  list of what is still open (max 5 shown, all in the file).

## 6. Security

Run the security pass in `review-security.md`.

- Critical and high in the mission's code: fix now, one commit each.
- Critical or high outside the mission (old code, a dependency with no safe
  upgrade): do not touch it; report it and ask "fix now, or accept for this
  launch?". An accepted finding is recorded as `accepted by user` in the plan
  and the PR description, and no longer blocks Launch.
- Installing a scanner or upgrading a major dependency version: ask first.
- Write all findings in the plan file's "Security" section.
- Reply: `Security · <n> fixed · <n> open (<severities>) · tools run: <list>`.
  Name any check you could not run and why.

## 7. Verify

Run, using the commands the repo already defines (package scripts, Makefile,
CI config): full test suite, lint, type check, production build. Also a smoke
run of the app if it can start locally.

Reply: `Verify · checks <n>/<n> · tests <passed>/<total> · lint ok · types ok · build ok`.
Any failure: fix if it is in mission code, then re-run everything. Do not move
to Launch with a red line.

## 8. Launch (gate)

Pre-flight, every line answered in the plan file:

- [ ] Branch up to date with the target branch, no conflicts
- [ ] Verify all green on the final commit
- [ ] Migrations: a down migration exists, and any down that deletes user
      data has a written backup step (`pg_dump -t <table>` or equivalent).
      A down that drops data without a backup step does not count as reversible.
- [ ] New env vars / secrets listed, with where to set them
- [ ] Changelog entry written (no changelog in the repo: create `CHANGELOG.md`)
- [ ] Version bumped if the project versions releases
- [ ] Rollback plan: the exact command or steps to undo
- [ ] No open critical/high, except ones the user accepted (listed by name)
- [ ] Specs and indexes updated for launch (see below), committed on the work branch

Launch bookkeeping goes into the PR, before merge: in a final commit on the
work branch, tick the checks, set the specs to `Live`, update
`features/INDEX.md`, `OVERVIEW.md` and the plan file (status `Launching`). That
way nothing needs to be pushed to the target branch after deploy. A commit that
only touches `specs/` and `CHANGELOG.md` does not require Verify to run again.

Say in the gate when the target branch has no CI on pull requests: then only
the local Verify stands between this code and production.

Persistent files (specs, plans, changelog) are written in the user's
language; template headings may stay as they are.

Then prepare (do not send yet): PR title and description built from the specs
and plan (what, why, checks, tests, security notes, accepted risks, rollback).

Find how the repo ships: CI workflows, deploy scripts, docs. State it plainly
in the gate, in particular when **merging is deploying** (a workflow deploys
on push to the target branch). Merging a PR through the host (`gh pr merge`,
or the repo's documented merge method) is a standard step; a deploy command
that is not in the repo is never invented. No deploy path found: stop after
the PR and say so.

Gate:

```
LAUNCH · <name>
Pre-flight <n>/<n>
Will run, one at a time, each needing your yes:
1. git push -u origin <branch>
2. gh pr create … (description ready)
3. <merge or deploy command, from the repo>
Rollback: <command>
Reply "launch" to run step 1.
```

Each step gets its own yes. Never force push. Never deploy from a dirty tree.
After the last step succeeds:

1. Write a `specs/LOG.md` entry (debrief format) with the PR link and deploy
   date, set the plan file to `Launched` with the PR link, and leave both
   uncommitted. Never push to the target branch just for
   docs: when merging deploys, that push would deploy again. It goes in with
   the next mission's branch.
2. Reply: what is live, where to see it, the rollback command, and one line
   saying the log entry is waiting to be committed.

## Rolling back

A rollback is a launch in reverse and gets its own gate: `ROLLBACK · <what,
exact commands>`, each step with its own yes. When merging deploys, a revert
merged to the target branch is itself a production deploy; say so. Code
reverts do not undo migrations. Running a down migration against production
is the user's job: give the exact commands (backup first), never run them.

## Skips and restarts

- The user can skip Review or Security only with an explicit word ("skip
  security"). Record it in the plan file and in the PR description. Never skip
  on your own.
- "Back to spec" at any phase: update specs, re-print the spec gate, then
  re-plan only the affected tasks.
- Resume a mission: read its plan file; the first unticked task is next.

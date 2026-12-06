# Fix: from bug report to proven fix

Read this for `/zero-g fix <bug or error>`.

Goal: the real cause found, the smallest change that removes it, and a test
that proves it stays fixed. No guessing edits.

## Steps

1. **Collect.** Take what the user gave: error text, stack trace, steps,
   expected vs actual. Missing something that blocks reproduction: ask one
   question for it, and only that.
2. **Reproduce.** Run the failing command, test or request. Write the
   smallest reproduction you can, ideally as a failing test in the repo's
   existing test setup (`verification.md`). Cannot reproduce: say what you
   ran and what happened, then ask for the missing condition (data, env,
   version, OS). Do not fix what you cannot see fail, unless the cause is
   certain from reading the code; then say "not reproduced, fixed by reading".
3. **Narrow down.** Read the stack trace from the first frame in project
   code. Check recent changes (`git log -p -- <file>`, `git bisect` when a
   known good commit exists). Add temporary logging only if reading is not
   enough, and remove it before the fix lands.
4. **One hypothesis at a time.** State it in one line ("`items` is shared
   because the default list is built once"), test it, keep or drop it. Never
   stack several speculative edits.
5. **Smallest fix.** Change the cause, not the symptom. When the bad input
   is legitimate (an API that may return an empty body), handle it where it
   enters the code, with a real fallback such as an empty list; that is a
   fix, not swallowing an error. No refactor, no unrelated cleanup: those go
   to "Also noticed".
6. **Prove it.** The regression test fails on the old code and passes on the
   new. Then run the full suite. Name the test after the bug
   (`test_add_item_does_not_share_default_list`).
7. **Leave it uncommitted** unless the user asked for a commit; then
   `fix: <what was wrong>`. Never push.

## Reply

```
Cause: <one line: file:line of the cause, and of the crash site if different>
<diff, changed lines plus 1–2 around>
Proof: regression test failed before · passes now · suite <passed>/<total>
```

Add `Committed: <sha>` only when you committed. "3+ files" never counts
test files.

Then one next move, or nothing.

## Stop and ask

- The fix needs 3+ files, a schema change, or changes behavior users rely
  on: stop and offer `/zero-g mission`.
- The same fix failed 3 times: the Overrides rule applies. Stop editing,
  name the assumption you now doubt, ask one question that tests it.
- The bug is in a dependency: show the upstream issue or version that fixes
  it, and ask before upgrading or patching.
- The cause is a security hole: say so plainly on the first line.

## Never

- Edit or delete a test so it passes.
- Swallow the error (`catch {}`, `except: pass`) to make it disappear.
- Leave debug logging in the fix.

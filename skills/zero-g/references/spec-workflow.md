# Mission log: keeping `specs/` healthy

Read this when a mission launches, a feature is retired, a decision is
recorded, or the `specs/` folder needs repair.

## Folder

```
specs/
├── OVERVIEW.md               # what the product is, main flows, what it won't do, latest changes
├── LOG.md                    # mission log: one entry per /zero-g debrief, newest first
├── PARKED.md                 # side ideas saved with /zero-g park
├── plans/
│   └── YYYY-MM-DD-<slug>.md  # flight plan: tasks, review, security, verify, launch
├── features/
│   ├── INDEX.md              # Draft / Live / Retired tables
│   └── YYYY-MM-DD-<slug>.md
└── decisions/
    ├── INDEX.md              # Current / Replaced tables
    └── YYYY-MM-DD-<slug>.md
```

## Lifecycle

| Status | Can edit? | Meaning |
|---|---|---|
| `Draft` | Yes | Being briefed or built |
| `Live` | Links only | Shipped and verified. New behavior means a new feature file; only the "Links" section may gain lines |
| `Retired` | Append only | Removed from the product. Add why and when |
| `Replaced` | Append only | Decisions only. Points to the decision that replaced it |

Frozen files stay frozen so the history stays honest. To change a `Live`
feature, write a new mission and link it from the old file's "Links".

## Launch a feature

1. Feature file: tick every check, `Status: Live`, update `Updated:`.
2. `features/INDEX.md`: move the row from Draft to Live.
3. `OVERVIEW.md` → "Latest changes": add one dated line at the top. Keep the
   last 8; git history holds the rest.

## Retire a feature

1. `Status: Retired`, then append a "Retired" section: date and reason.
2. Move its row to Retired. Add a line to "Latest changes".

## Record a decision

Worth a record when a choice affects several features, or someone will ask
"why is it built like this?" in six months. Not worth one for formatting,
naming, or team process.

- Frame the context as the problem, not the answer: "Users lose drafts when the
  tab closes", not "Use IndexedDB".
- Reasons speak to what users or maintainers gain, not "X is faster".

Replacing a decision: mark the old one `Replaced`, append the date and the
new file's link, write the new record linking back, move the old row.

## Joining an existing codebase

Before the first mission, read the code and write "baseline" feature files
dated `0000-01-01`, status `Live`, checks ticked, for each major existing
feature. Same for design choices already baked in. Missions then build on a
true picture.

## Leave specs alone for

Bug fixes, refactors, dependency bumps, internal renames. Specs describe what
the product does for people, not how the code is arranged.

## Review rule

Review a mission's code against its checks. Style or micro-performance is only
in scope when a check names it.

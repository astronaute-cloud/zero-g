# Templates

## Feature · `specs/features/YYYY-MM-DD-<slug>.md`

```markdown
# <Feature name>

Status: Draft
Created: YYYY-MM-DD
Updated: YYYY-MM-DD

## Why it matters
<Who gets what. One short paragraph.>

## Flow
<What the person does and sees, step by step. Short.>

## Edge cases
- <situation>: <what happens>

## Done when
- [ ] <observable check>
- [ ] <observable check>

## Not included
- <explicitly out of this mission>

## Links
- <related feature or decision>

## Build notes
- <hints for the implementer>
```

Good checks are observable by a person or a test: "Export button downloads a
`.csv` with one row per order". Weak checks describe intent: "Export works".

## Flight plan · `specs/plans/YYYY-MM-DD-<slug>.md`

```markdown
# Plan: <mission name>

Status: Planned | Building | Reviewing | Launching | Launched
Source: <requirements file or "chat, YYYY-MM-DD">
Specs: <links to specs/features/… files>
Base branch: <main> · Work branch: <zero-g/<slug>>
Ships by: <"merge to main deploys via .github/workflows/deploy.yml" | command | "no deploy path found">
Constraints: <deadline, budget, stack, hosting from the source document>
Estimate: ~<total>

## Tasks
- [ ] 1. <outcome> · files: <paths> · checks: <feature#check> · ~<time>
- [ ] 2. …
- [ ] Review
- [ ] Security
- [ ] Verify
- [ ] Launch

## Build notes
- <task n>: <commit sha> · <files changed> · <tests added>

## Review
<severity> · <file>:<line> · <problem> · <fix> · <fixed in sha | open>

## Security
Tools run: <list> · Not run: <list and why>
<severity> · <file>:<line> · <problem> · <fix> · <fixed in sha | open>

## Verify
checks <n>/<n> · tests <passed>/<total> · lint · types · build

## Launch
- [ ] Branch up to date, no conflicts
- [ ] Verify green on final commit
- [ ] Down migration exists; backup step written for any down that deletes data
- [ ] New env vars / secrets listed
- [ ] Changelog entry
- [ ] Version bump (if versioned)
- [ ] Rollback plan: <command>
- [ ] No open critical/high, except accepted ones: <list or "none">
- [ ] Specs Live + indexes updated, committed on the work branch
PR: <link> · Deployed: <date, command>
Skipped by user: <phase, or "none">
Accepted by user: <finding, or "none">
```

## Decision · `specs/decisions/YYYY-MM-DD-<slug>.md`

```markdown
# <Decision title>

Status: Current
Date: YYYY-MM-DD
Area: <data | auth | performance | infra | …>

## Context
<The problem that forced a choice. 1–3 sentences.>

## Choice
<What we picked, in one or two plain sentences.>

## Reasons
<What users or maintainers gain. Short paragraphs.>

## Trade-offs
<What we accept by choosing this.>

## Options rejected
- <option>: <why not>

## History
- YYYY-MM-DD: chosen
```

## `specs/OVERVIEW.md`

```markdown
# <Product>

<What it is and who it is for, in one paragraph.>

## Main flows
- <flow>: <one line, link to features>

## Won't do
- 

## Limits
- <hard constraints: platforms, budgets, regulations>

## Indexes
- [Features](features/INDEX.md)
- [Decisions](decisions/INDEX.md)

## Latest changes
- (none yet)
```

## `specs/features/INDEX.md`

```markdown
# Features

## Draft
| Feature | Started | Summary |
|---|---|---|

## Live
| Feature | Launched | Summary |
|---|---|---|

## Retired
| Feature | Retired | Why |
|---|---|---|
```

## `specs/decisions/INDEX.md`

```markdown
# Decisions

## Current
| Decision | Area | Date | Summary |
|---|---|---|---|

## Replaced
| Decision | Replaced by |
|---|---|
```

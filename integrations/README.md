# zero-g in other agents

Agents without skill support read a rules file instead. Each file here is a
short pointer to the skill, so there is one copy of the rules to keep up to
date.

## 1. Put the skill in your project

```bash
npx degit astronaute-cloud/zero-g/skills/zero-g .zero-g
```

No Node? Clone the repo and copy `skills/zero-g/` to `.zero-g/` at the root
of your project.

## 2. Add the rule for your agent

| Agent | File here | Copy it to |
|---|---|---|
| Cursor | [`cursor.mdc`](cursor.mdc) | `.cursor/rules/zero-g.mdc` |
| Codex, OpenCode, Amp, Jules, Zed, Aider… | [`AGENTS.md`](AGENTS.md) | `AGENTS.md` (append if it exists) |
| Gemini CLI | [`GEMINI.md`](GEMINI.md) | `GEMINI.md` (append if it exists) |
| GitHub Copilot | [`copilot-instructions.md`](copilot-instructions.md) | `.github/copilot-instructions.md` |
| Windsurf | [`windsurf.md`](windsurf.md) | `.windsurf/rules/zero-g.md` |

## 3. Use it

Type the commands as plain chat text: `/zero-g review`, `/zero-g fix <bug>`,
`/zero-g help`. If your agent grabs `/` for its own menu, drop the slash:
`zero-g review` works the same.

Always-on through a hook is Claude Code only. In other agents the rule file
is what keeps it on; to turn it off for a session, type `/zero-g off`.

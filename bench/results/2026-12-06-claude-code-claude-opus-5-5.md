Model `claude-opus-5-5` · effort `default` · via claude-code · 12 prompts × 3 runs · 2026-12-06

| Setup | Answer tokens (median) | vs baseline | Billed output tokens (median) | Words (median) | Facts kept |
|---|---:|---:|---:|---:|---:|
| baseline | 438.5 | — | 679.5 | 271 | 93/93 (100%) |
| concise | 309 | -30% | 465.5 | 186 | 93/93 (100%) |
| zero-g | 304.5 | -31% | 499.5 | 192 | 93/93 (100%) |
| zero-g-max | 213.5 | -51% | 354 | 124 | 93/93 (100%) |

Run through Claude Code (`claude -p`, tools off): every setup keeps Claude Code's own system prompt, and zero-g or "Be concise." is appended to it. Answer tokens are estimated at 4 characters per token.

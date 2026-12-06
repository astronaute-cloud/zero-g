# Review and security passes

In a mission, both run on the mission's whole diff and fix what the pipeline
says. With `/zero-g review`, they run on the scope named in SKILL.md section
5, fix nothing until the user picks, and "spec coverage" checks the intent
named there instead. Everything is reported in chat; no plan file is
written. Security `critical`/`high` count as blockers. Scope rules that say
"the mission" mean the reviewed scope. A scanner that is not installed is
reported as "not run", never installed unasked.

Findings use one format:

```
<severity> · <file>:<line> · <problem> · <fix>
```

## Review

Severity: `blocker` (wrong behavior, data loss, crash, check not met),
`should-fix` (likely bug, missing edge case, missing test, confusing code),
`nit` (style, naming; only listed, never fixed unasked).

Go through, in this order:

1. **Spec coverage.** Every "Done when" check is implemented and has a test
   named after it. Nothing built that the spec does not ask for.
2. **Correctness.** Edge cases from the spec, empty/null inputs, off-by-one,
   time zones and dates, concurrency (double submit, parallel requests),
   error paths actually handled, not swallowed.
3. **Data.** Migrations match the models, indexes on new query filters,
   no N+1 queries in new loops, transactions where several writes must succeed
   together.
4. **Tests.** They fail when the feature breaks (no assertion-free tests), no
   real network or clock dependence, no shared state between tests.
5. **Fit.** Follows the repo's existing patterns, naming and folder layout. No
   new dependency when the repo already has one for the job. No dead code, no
   leftover debug logs, no commented-out blocks.
6. **Readability.** Functions do one thing; names say what, not how; comments
   explain why, only where the why is not obvious.

Do not flag: personal style preferences, refactors of code the mission did not
touch, micro-optimizations without a measured problem.

## Security

Severity: `critical` (exploitable now, or secret exposed), `high`
(exploitable with some effort, or sensitive data at risk), `medium`
(defense missing, hard to exploit), `low` (hardening).

### A. Secrets

- Search the diff and new files for keys, tokens, passwords, private keys,
  connection strings: patterns like `sk-`, `AKIA`, `ghp_`, `xox`, `-----BEGIN`,
  `password=`, `secret=`, long random strings in code.
- `.env` and credential files are git-ignored and not committed. If a secret
  was ever committed, removing it is not enough: it must be rotated. Report it
  as critical and tell the user to rotate it.
- If `gitleaks` or `trufflehog` is installed, run it on the branch.

### B. Dependencies

Run the stack's own audit if it exists, without installing new tools unasked:

| Stack | Command |
|---|---|
| npm / pnpm / yarn | `npm audit --omit=dev` · `pnpm audit --prod` · `yarn npm audit` |
| Python | `pip-audit` |
| Go | `govulncheck ./...` |
| Rust | `cargo audit` |
| Ruby | `bundle audit` |
| PHP | `composer audit` |

New dependencies added by the mission: well maintained, license compatible,
pinned via the lockfile. Report each new dependency in one line.

### C. Code (on the diff)

1. **Injection.** SQL built from strings, shell commands with user input,
   template injection, path traversal (`../` in file paths), unsafe `eval`.
2. **Auth.** Every new route or action checks authentication and that the user
   may act on that specific resource (no fetching order 42 by changing the id).
3. **Input.** Validated on the server with a schema or explicit checks: type,
   length, range, format. Client-side validation does not count.
4. **Output.** User content escaped in HTML; no `dangerouslySetInnerHTML`,
   `v-html` or `innerHTML` with user data.
5. **Web.** CSRF protection on state-changing requests with cookie auth; CORS
   limited to known origins; no open redirects; SSRF checks when fetching
   user-given URLs.
6. **Files.** Uploads limited in size and type, stored outside the web root,
   names not trusted.
7. **Data exposure.** No secrets, tokens or personal data in logs, error
   messages or API responses beyond what the client needs.
8. **Abuse.** Rate limits on login, signup, password reset, and expensive
   endpoints.
9. **Crypto.** Passwords hashed with bcrypt/argon2/scrypt; no home-made
   crypto; random tokens from a secure generator.

### D. Config

Debug mode off in production config, secure cookie flags (`HttpOnly`,
`Secure`, `SameSite`), security headers if the app serves HTML, HTTPS-only
URLs in production config, least-privilege database user if visible.

### Report

In the plan file's "Security" section: every finding in the shared format,
what was fixed (with commit), what is open, which tools ran, which checks
could not run and why. Never claim a check passed if it did not run.

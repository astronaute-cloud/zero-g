# Examples

**English** · [Français](examples.fr.md)

Every block shows what you type (`>`) and what comes back. These are real
answers from Claude Opus 5.5 in Claude Code, on a small Python shop project.
`…` marks a cut.

## 1. Start

In your terminal, go to your project and open Claude Code:

```bash
cd shop
claude
```

Then, inside Claude Code:

```text
> /zero-g
  Zero-g on, standard level. What are we working on?
```

It is on for the whole session. `/zero-g off` stops it.

## 2. Ask a question

**You type:** `My Docker build reinstalls all pip packages every time I change one line of code. Why?`

**Without zero-g** (199 words)

> Your `Dockerfile` copies all your code before it installs packages:
>
> ```dockerfile
> COPY . .                              # line 3
> RUN pip install -r requirements.txt   # line 4
> ```
>
> Docker caches each step as a layer, and when one layer changes, it rebuilds
> every layer after it. Changing any file invalidates `COPY . .`, so
> `pip install` reruns even though `requirements.txt` is the same.
>
> To fix it, copy `requirements.txt` and install first, then copy the rest:
>
> ```dockerfile
> FROM python:3.12-slim
> WORKDIR /app
> COPY requirements.txt .
> RUN pip install -r requirements.txt
> COPY . .
> CMD ["python", "-m", "api.server"]
> ```
>
> The first build after this change will still install everything. After that,
> pip only reruns when `requirements.txt` or the base image changes, or if the
> build cache is cleared.
>
> I noticed two other things:
> - **Missing `.dockerignore`:** `COPY . .` also copies `.git`, `__pycache__`
>   and any local virtualenv into the image. Add a `.dockerignore` listing
>   those, so commits and stray files don't invalidate that layer or bloat the
>   image.
> - **Missing `api.server`:** `CMD` runs `api.server`, but there's no
>   `api/server.py` in the tracked files. Unless it's untracked or generated
>   elsewhere, the container will fail on startup.
>
> Want me to reorder the `Dockerfile` and add the `.dockerignore`?

**With `/zero-g`** (119 words)

> Copy `requirements.txt` and install before copying the rest of the code. In
> your `Dockerfile`, `COPY . .` (line 3) runs before `pip install` (line 4). Any
> changed file invalidates the `COPY` layer, and Docker then rebuilds every
> layer after it.
>
> ```diff
>  WORKDIR /app
> -COPY . .
> +COPY requirements.txt .
>  RUN pip install -r requirements.txt
> +COPY . .
>  CMD ["python", "-m", "api.server"]
> ```
>
> Now pip reruns only when `requirements.txt` or the base image changes.
>
> Check: build once, edit a line in `api/orders.py`, then build again. The
> `pip install` step should show `CACHED`.
>
> Also noticed: `CMD` runs `api.server`, but there is no `api/server.py` tracked
> in the repo, so the container will likely fail at startup. Want it next, or
> park it?

**With `/zero-g max`** (56 words)

> `COPY . .` probably comes before `pip install` in your Dockerfile. Any code
> change invalidates that layer and every layer after it, including the install.
>
> Fix: copy only the requirements first.
>
> ```dockerfile
> COPY requirements.txt .
> RUN pip install -r requirements.txt
> COPY . .
> ```
>
> `pip install` then reruns only when `requirements.txt` or an earlier layer
> changes.

## 3. Fix a bug

**You type:** `/zero-g fix parse_discount("12.5%") crashes`

> Cause: `api/discounts.py:3` parses with `int()`, which rejects the string `12.5`.
>
> ```diff
>  def parse_discount(text):
>      """'10%' -> 0.10"""
> -    return int(text.strip("%")) / 100
> +    return float(text.strip("%")) / 100
> ```
>
> Proof: regression test failed before · passes now · suite 4/4
>
> The tests are in `tests/test_discounts.py`. Nothing is committed. …

## 4. Review your changes

**You type:** `/zero-g review`

> Review · uncommitted diff (`api/orders.py`, …) · 2 blockers · 3 should-fix · 1 nit
>
> 1. critical · `api/orders.py:10` · The ownership check was removed, so any
>    user can read any order by changing the id. … · Restore the `user_id` check
>    and `raise PermissionError("not your order")`.
> 2. blocker · `api/orders.py:14` · Above 99, `qty` is ignored:
>    `total([10], 99)` is 990, `total([10], 100)` is 10. · Remove the
>    `if qty > 99` branch. …
> 3. should-fix · `api/orders.py:13` · Zero and negative `qty` are accepted:
>    `total([10], -1)` returns -10. · Raise `ValueError` when `qty < 1`.
>
> …
>
> Fix the blockers? (yes / numbers / no)

**You type:** `yes`

> Both blockers are fixed in `api/orders.py`, uncommitted.
>
> - **#1:** `get_order` checks ownership again. `get_order(1, 9)` raises `PermissionError`.
> - **#2:** the `qty > 99` branch is gone. `total([10], 100)` returns 1000.
>
> Proof: 2 new tests in `tests/test_orders.py` failed before · pass now · suite 6/6. …

Nothing changes until you answer. `1 3` fixes only those two.

## 5. Stop today, pick up tomorrow

```text
> /zero-g park add rate limiting to the login route
  Parked (#1). Back to: fix #3 by raising `ValueError` when `qty < 1` …

> /zero-g debrief
  Logged to specs/LOG.md · Next: in `total` (`api/orders.py`), raise `ValueError` when `qty < 1` …
  Next time: /zero-g resume
```

In a new session:

```text
> /zero-g resume
  Last session (2026-12-12): both review blockers fixed. `get_order` checks ownership again, …
  Next: confirm that `total` should reject `qty < 1`, since it has no check today. …
  Parked: 1 idea · `/zero-g parked` to see it
```

## 6. Let it pick the model

Claude Code plugin only. Type it once, then ask as usual. The model in brackets
is the one that answered; we added it here.

```text
> /auto-model on
  auto-model on · quick haiku · question sonnet · code opus

> Hi! How do you say thank you in Japanese? One line.
  [haiku]   ありがとう (arigatō, casual) or ありがとうございます (arigatō gozaimasu, polite).

> Explain in 2 sentences what calc.py does, without changing anything.
  [sonnet]  calc.py defines one function, add(a, b), … It returns a - b, … which looks like a bug.

> Fix the bug in add and write a small test.
  [opus]    I fixed add: it now returns a + b instead of a - b (calc.py:2). …

> /auto-model off
  auto-model off · every prompt uses your /model choice
```

This session was in French; the text is translated.

## 7. Build a feature

```text
> /zero-g mission add discount codes to total(): WELCOME10 takes 10% off, VIP25 takes 25% off …
  Mission 1/8 · INTAKE · Discount codes
  Open questions (reply "defaults" to accept my picks) …

> defaults
  Mission 2/8 · SPEC · Discount codes
  GO / NO-GO · spec
    [ ] total([10, 20], "WELCOME10") returns 27.0
    [ ] total([10, 20], "BOGUS") returns 30, with no exception …

> go
  Mission 3/8 · PLAN · Discount codes
  GO / NO-GO · plan
  1 task + review, security, verify, launch · ~15 min · covers checks 7/7 …

> go, build it
  Mission 4/8 · BUILD · Discount codes …
  Mission 5/8 · REVIEW · 0 blockers · 2 should-fix …
  Mission 6/8 · SECURITY · 0 fixed · 0 open …
```

Every phase stops for your word until the plan is approved. Nothing was pushed.

With `/auto-model on` and `/zero-g crew auto`, this mission ran on Opus, and the
review went to a separate Opus agent. The change was small, so no Sonnet builder
was needed: the plan said so before the build.

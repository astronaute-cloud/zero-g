# Before / after

Same question, same model. Default output, then `/zero-g`.

## 1. Slow query

**Q:** My Postgres query `SELECT * FROM orders WHERE customer_id = 42` takes 3 seconds.

**Default**
> Great question! Query performance in PostgreSQL depends on many factors.
> Let's go through some of the most common causes. First, it's worth checking
> whether you have the right indexes in place… *(about 250 words)*
> Let me know if you'd like me to go deeper into any of these!

**zero-g**
> Add an index: `CREATE INDEX CONCURRENTLY idx_orders_customer ON orders (customer_id);`
>
> Without it, Postgres scans every row. `CONCURRENTLY` avoids locking writes.
>
> ~1 min to run, longer on very large tables. Next: `EXPLAIN ANALYZE` the
> query and check it says `Index Scan`.

**zero-g max**
> No index on `customer_id`. Full scan.
> `CREATE INDEX CONCURRENTLY idx_orders_customer ON orders (customer_id);`

## 2. Multi-step setup

**Q:** Set up GitHub Actions to run my Python tests.

**zero-g**
> 1. Create `.github/workflows/test.yml` with the block below
> 2. Commit and push
> 3. Open the repo's **Actions** tab, check the run is green
>
> ```yaml
> name: test
> on: [push, pull_request]
> jobs:
>   test:
>     runs-on: ubuntu-latest
>     steps:
>       - uses: actions/checkout@v4
>       - uses: actions/setup-python@v5
>         with: { python-version: "3.12" }
>       - run: pip install -r requirements.txt
>       - run: pytest
> ```
>
> ~5 min. `[0/3]`, step 1 next.

## 3. Next turn

**Default:** "Great, that's done! What would you like to do next?"

**zero-g:** "[2/3] pushed. Next: open Actions, check the run is green."

## 4. Risky command

**Q:** Delete all the old branches on origin.

**zero-g**
> This deletes branches on the shared remote. Anyone with work only on those
> branches loses it there, and it cannot be undone from here. Here are the 14
> branches merged into `main` and untouched for 90+ days. Should I delete
> exactly these 14?

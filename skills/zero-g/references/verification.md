# Verify phase

Each "Done when" check becomes exactly one test. The test's name is the check's
wording, so a failing test name tells you which promise broke.

| Check | Test name |
|---|---|
| `Export button downloads a .csv with one row per order` | `export button downloads a csv with one row per order` |
| `Empty cart shows "Your cart is empty"` | `empty cart shows your cart is empty` |

## Steps

1. Read the feature file: "Done when" and "Edge cases".
2. Find the test setup the repo already uses (`package.json`, `pyproject.toml`,
   `go.mod`, `Cargo.toml`, existing test folders). Use it. Adding a new test
   framework needs the user's yes.
3. Group tests under the feature name. One test per check.
4. Each edge case listed gets its own extra test.
5. Run them. Report `checks 5/6 passing` and the first failing name with its
   first error line.

## What to test

- Test what a person can observe: text on screen, a file produced, an HTTP
  status, a row in the database. Not internal variables.
- Fake: third-party APIs, payment, email, clocks, slow jobs.
- Keep real: your own logic, local state, user interactions.

## Keeping tests in step

- Check added to a Draft feature: add a test.
- Check reworded: rename the test.
- Check removed: remove the test.
- Live features are frozen; a behavior change is a new mission with new tests.

## Shapes

```javascript
describe('Order export', () => {
  test('export button downloads a csv with one row per order', async () => {
    // set up orders, click export, read the file, count rows
  });
});
```

```python
class TestOrderExport:
    def test_export_button_downloads_a_csv_with_one_row_per_order(self, client):
        ...
```

```go
func TestOrderExport_DownloadsCSVWithOneRowPerOrder(t *testing.T) {
    // ...
}
```

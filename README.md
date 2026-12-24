# csv-diff-report

Compare two CSV files row by row using a key column, and report what was added, removed and changed at field level. Row order does not matter, so a re-sorted export shows no changes.

## Layout

```
csvdiff/diff.py       diff, read_rows, render, CSVError
tests/test_diff.py    7 tests
demo.py               the run below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
added: 1
removed: 1
changed: 2
unchanged: 1
  + 1005
  - 1003
  ~ 1001: stock: '12' -> '9'
  ~ 1002: price: '25.50' -> '27.00'

the changed rows, field by field:
  1001 stock: '12' -> '9'
  1002 price: '25.50' -> '27.00'

a reordered copy of the old file: added 0, removed 0, changed 0, unchanged 4
```

`python -m pytest -q`:

```
.......                                                                  [100%]
7 passed in 0.01s
```

## What the numbers say

- A four-row catalogue against an updated one: 1 added, 1 removed, 2 changed, 1 unchanged, and the report names the field that moved (`stock: '12' -> '9'`, `price: '25.50' -> '27.00'`).
- The same file with its rows reordered reports zero changes and four unchanged rows.
- Duplicate keys, a missing key column and an empty key value all raise instead of producing a misleading diff.

## Limits

- Every value is a string, so `10.0` and `10.00` are a change and `true` and `True` are a change. Numeric tolerance is not implemented.
- The key must be present and unique. There is no composite key and no fallback matching.
- Comma delimiter only; quoting follows the `csv` module's defaults and nothing is configurable.
- Both files are read fully into memory.
- The output is a report, not a patch. There is no way to apply it back to the old file.

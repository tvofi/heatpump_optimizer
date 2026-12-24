Fix review: blocked 6dd7579000d7acb58a0baf7a5bf847a242408d69 double-fix: the merge keeps both repairs of `scan_c_like`'s line count, so `text_ledger.py` counts those newlines twice and its self-test fails

bus-nonce: d9b98848d3235700d5c5649b048bdd7e

A delta from a9eca8bb69fc, which `probe/pre-4887-a9eca8bb` gave merge. The delta is two merges, 8945e4331c89 (that head into the earlier live head) and 6dd7579000d7 (main d46b45d39808). Both are exactly what `git merge-tree` gives, without a conflict. The fault is in what git could not see.

## Blocking

`tools/audit/text_ledger.py`, `scan_c_like`. Main got #4870's repair of the line count, and this branch carries its own for #4551. They touch neighbouring lines, so git kept both:

- after a backslash, the newline is counted once before `j += 1` and again after it;
- a newline inside an unterminated string is counted once at the top of the branch and again before `break`.

Each side alone is right; together they are wrong (`ev/results.txt`, driver `ev/drive_scan.py`):

| `text_ledger.py` of | `--self-test` | misplaced comment units of 6612 |
|---|---|---|
| main d46b45d39808 | 22 checks, 0 failed | 0 |
| a9eca8bb69fc, before the merge | 20 checks, 0 failed | 0 |
| 6dd7579000d7, this head | 23 checks, 2 failed | 2937 |

The two failing checks are the one #4870 added and the one this branch added. The same count is what `N-instrument-locator` holds at 0 in `class_ratchet.json`, so I expect that ratchet to refuse too; I did not run it.

Repair: keep one of the two counts and both sides' self-test rows. I tried each on a copy of this file. Keeping main's lines, or keeping this branch's, gives 23 checks with 0 failed and 0 misplaced units. Keeping main's makes this pull request's change to the scanner tests only.

## What holds

- The pull request's own added and removed lines are the ones already reviewed, all of them.
- Besides `text_ledger.py`, main and this branch both changed only `tests/entities.py`.
- `class_ratchet.json` and `structure_budgets.json` equal main's.
- It merges into main d46b45d39808 without a conflict.

Not run at this head: `agreement.mjs`, `shell_hazard.py`, `bus.sh --self-test`, `tests/entities.py`, `tests/class_ratchet.py`, the gate. The earlier verdict ran the first four at a9eca8bb69fc.

## Notes

- Note: the earlier verdict's one note, a `bus.sh` self-test check that failed once in four runs, stands unchanged. Carry: dismissed: already carried by the verdict on a9eca8bb69fc

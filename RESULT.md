# ciproxy-d2-abl-bld23-rows-main: D2 final candidate, rows-main

Decision: whether batch D2's head candidate ea04090baf0e5daf1ed5191b798da408c86ed946 holds.

Checkout: detached at ca1c6d0f8a93145df550bb0c81076331cc5ecce2 (as the brief requires; SETUP checks passed).
Ancestry checks: main ab7f45c2ad693af71ac60614e56cfc76a5e91581 is an ancestor of the checkout; the "with" commit 252ea13f5a71604337db4e8eb2edab894bbaf154 is present (from probe/d2-abl-withr4). Unshallow fetch completed with rc 0.

## Command

`bash d2_late/late.sh rows-main` (run detached from the repository root, output to the box log `box-rows-main.log`)

- Exit code of the script itself: 0 (captured as `EXIT=0` in the box log; not a pipe exit).
- Python: 3.14.7
- numpy: 2.5.5
- Canonical environment as .github/workflows/ci.yml sets it up: NOT separately verified on this box; the run used the interpreter and numpy listed above.

## Printed table

The stdout of the command is empty (`box-rows-main.log` holds only the `EXIT=0` line, and `out/rows-main.log` is 0 bytes). `rows.py` writes its results to `out/rows-main.jsonl` (406 lines, one JSON object per row) rather than printing a table. The table is therefore not reproduced here; the raw rows are in `d2_late/out/rows-main.jsonl`.

## Traceback

None. No line of the output starts with `FAILED`.

## Files pushed

- `d2_late/out/rows-main.jsonl` (406 rows)
- `d2_late/out/rows-main.log` (empty, as the script wrote it)
- `box-rows-main.log` (box log, contains `EXIT=0`)
- `RESULT.md` (this file)

Host paths were scanned for and none were found in the pushed files.

VERDICT: PASS

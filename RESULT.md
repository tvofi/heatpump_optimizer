# ciproxy-d2-abl-bld10cond: result

head=c99b6c4e8c26e1bd1c301eb5681c6f5ec4ab0a3a
code=3727eabcc31821d98091a19354d2f0c72cbdce84
main=381da76e7e8f303993c2fafa6b79775b8ae1e422

Command run from the checkout root, detached, nothing else running beside it:

    bash d2_late/cond2.sh 3727eabcc31821d98091a19354d2f0c72cbdce84 python3

| step | output | rows | rc |
|---|---|---|---|
| cond.py on main (12 zone-group rows) | d2_late/out/cond2-main.jsonl | 12 | not recorded by the wrapper; completed, no traceback |
| cond.py on head (12 rows) | d2_late/out/cond2-head.jsonl | 12 | not recorded by the wrapper; completed, no traceback |
| cond.py on head, all rows (12 rows) | d2_late/out/cond2-all.jsonl | 12 | not recorded by the wrapper; completed, no traceback |

The wrapper script did not write its exit status, so the rc column is inferred from the outputs: each arm wrote its full 12 rows, the combined log d2_late/out/cond2.txt (36 lines) holds no traceback, and each following arm starts only after the previous one exits 0 (`|| exit 1` in cond2.sh). Wall seconds were not recorded; the per-row CPU seconds are in each jsonl.

Nothing was judged here: the raw rows are published as produced.

VERDICT: PASS

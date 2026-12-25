DONE: R12-EVAL-COVERAGE-READ round 2, head a6e7e8371fcc3b5970d6455da8b58fd449b2c28d on handoff/eval-coverage-read-r2.

body_push.sh refuses one line only: tests/structure.py on an export of the head merged with main (inherited_excess_loc 810, budget 811). An export of main alone, 638ef80fdb, gives the same refusal, rc 2.

Next step: once main records that row, run body_push.sh eval-coverage-read-r2 again with this body. The code head needs no change. Merging main here to record the row was not done: fixer.md step 6 allows that merge only on a conflict, and there is none.

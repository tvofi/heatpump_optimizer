Fix review: merge 11d04935b443af7a1801468afa55df1c2b9137e9
bus-nonce: 5b21a3f6b8319fd04c29608a2a847fdb

Round: r6 delta review (PR #4964, head `b170718fa5aad1f289709b6bb3cf0154c3984b61`, prior certified head `9ccce04a6ab22299bb327945402bd2c98099e2f0`, `origin/main` `ae18a63e4df35cc7dcfc8ab00ca944a005c95529`).

## Delta verified

- `r5..r6` is strictly the `origin/main` merge (`ae18a63e4df`) plus 1-file `tests/closures.json` classifying `dev/audit/harnesses/r12_solve_frame_ab.py` (`closures` for `['tests/class_ratchet.py', 'tests/entities.py', 'tests/harness_headers.py']`).
- `git merge-tree --write-tree origin/main HEAD`: rc=0 (`f6b4f2d55bd70929149009d4cbd6cbc64a2e518d`).
- `closure.orphan_files()`: `[]`.

## Independent checks

- RESULT `tests/closure.py no-copies`: rc=0 `closure: no test file defines a symbol production also defines`
- RESULT `tests/env_drift.py --claims-only origin/main`: rc=0 `claims hygiene: origin/main ok`
- RESULT `tests/guard_pins.py`: rc=0 `ALL 662 GUARD PIN CHECKS PASSED`
- RESULT `tests/structure.py`: rc=0 `STRUCTURE RATCHET PASSED` (`module_excess_loc 19627 <= 19627`, 0 raises)

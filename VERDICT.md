Fix review: merge 82bc47388a4cc66cddfed2597981e9ad93dd46fa
bus-nonce: ac16b690cdd4dfd2b38fc945f7184311

Round: r10 delta review (PR #4970, head `59a3a3fa1d7fd9ec1565bdae2236200105b37252`, prior certified head `e760bbdd5d85b1bff5ece4b29484d59689ee1926`, `origin/main` `ae18a63e4df35cc7dcfc8ab00ca944a005c95529`).

## Delta verified

- `r9..r10` is strictly the `origin/main` merge (`ae18a63e4df`) plus 1-file `tests/closures.json` classifying `dev/audit/harnesses/disinfection_{cycle,guarded,reopen,solve}.py` (`closures` for `['tests/class_ratchet.py', 'tests/entities.py', 'tests/harness_headers.py']`).
- `git merge-tree --write-tree origin/main HEAD`: rc=0 (`df83a9efd64e5c368d34e607ca3f77d500771bc1`).
- `closure.orphan_files()`: `[]`.

## Independent checks

- RESULT `tests/closure.py no-copies`: rc=0 `closure: no test file defines a symbol production also defines`
- RESULT `tests/env_drift.py --claims-only origin/main`: rc=0 `claims hygiene: origin/main ok`
- RESULT `tests/guard_pins.py`: rc=0 `ALL 663 GUARD PIN CHECKS PASSED`
- RESULT `tests/structure.py`: rc=0 `STRUCTURE RATCHET PASSED` (`module_excess_loc 19580 <= 19580`, 0 raises)

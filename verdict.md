Fix review: merge fcaac374dd60a1689f30291e205892040079f571

Round: Batch E r5 delta review (head `fcaac374dd60a1689f30291e205892040079f571`, prior certified parent `4a1ec171a321`).

## Delta verified

- `git diff --stat 4a1ec171a321..fcaac374dd60`: `tests/features_actuation.py` ONLY (`+5/-4` lines: updates `_zr_flow` to `learners_of(coord)` and sets `dhw_everyday_max_c=55.0` in `_af_coord`).

## Independent checks

- RESULT `closure.orphan_files()`: rc=0 `[]`
- RESULT `tests/closure.py no-copies`: rc=0 `closure: no test file defines a symbol production also defines`
- RESULT `tests/features_actuation.py`: rc=0 `ALL 667 FEATURE CHECKS (ACTUATION SEAM) PASSED`
- RESULT `tests/guard_pins.py`: rc=0 `ALL 667 GUARD PIN CHECKS PASSED`
- RESULT `tests/structure.py`: rc=0 `STRUCTURE RATCHET PASSED` (`module_excess_loc 18228 <= 18228`, `seam_cut_total 306 <= 306`, 0 raises)

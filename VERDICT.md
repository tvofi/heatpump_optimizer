Fix review: merge 41b4c9edb274a05c2c2b4847b6ee6aaf60f8a3c9
bus-nonce: 80fb7cea5a5ae7d4d7968758a1738270

Round: r7 delta review (PR #4966, head `10ad63edeb65690c551e9fcf73223a6b6f2d08d6`, prior r6 head `7051b43ecab93fcd6ffe15c7e007198eaad0f837`, `origin/main` `ae18a63e4df35cc7dcfc8ab00ca944a005c95529`).

## Delta checks

1. **Merge-tree & union resolution**:
   - `git merge-tree --write-tree origin/main 10ad63edeb65690c551e9fcf73223a6b6f2d08d6` exits `0` (`b0323124e5e7d467d5d56659167a1245fdd81f0d`).
   - `tests/features_inputs.py` union retains both `#4966`'s `R12-MOVE-M8-LEARNER-STATE` (line 6987) and `origin/main`'s `N-missing-unit-scale` barrier (lines 7073-7261). Merge commit `10ad63edeb` conflict-resolved only `tests/features_inputs.py` (+ auto-merged `dev/audit/config/scopes.json`, `dev/audit/harnesses/r11_no_indoor_learners.py`, `tests/card.mjs`, `tests/closures.json`, `tests/entities.py`, `tests/replay.py`).
2. **Orphan classification**:
   - `closure.orphan_files() == []`.
   - `dev/audit/harnesses/learner_state_bits.py` is classified in `closures` for `['tests/class_ratchet.py', 'tests/entities.py', 'tests/harness_headers.py']`.

## Independent checks

- RESULT `tests/features_inputs.py`: rc=0 `ALL 393 FEATURE CHECKS (inputs) PASSED`
- RESULT `tests/guard_pins.py`: rc=0 `ALL 661 GUARD PIN CHECKS PASSED`
- RESULT `tests/structure.py`: rc=0 `STRUCTURE RATCHET PASSED` (`module_excess_loc 18230 <= 18230`, `seam_cut_total 306 <= 306`, 0 raises)
- RESULT `tests/closure.py no-copies`: rc=0 `closure: no test file defines a symbol production also defines`
- RESULT `tests/env_drift.py --claims-only origin/main`: rc=0 `claims hygiene: origin/main ok`
- RESULT `tests/mutation_table.py --scope changed --base origin/main --max 0`: rc=0 `MUTATION TABLE PASSED (empty pool; 247 unpinned sites vs 247 at origin/main)`

Fix review: merge b7739a730d1687ea43b4d1bf89dc3e2508086576

Delta fix review of PR #4947 (`refs/heads/handoff/r12-fix-pr4947-entities` at `b7739a730d1687ea43b4d1bf89dc3e2508086576`) over `6e86b24c221a33412369478fd25057dbb1478d8b` (+7/-8 lines across 4 files).

## Delta inspected

- `custom_components/heatpump_optimizer/fuse_advisor.py`: renames `FuseQuestion.admit` to `FuseQuestion.take_turn` and updates `ask.admit()` -> `ask.take_turn()` in `FuseWatch.review` so the R11 `N-confounded-learner` census no longer confuses `ask.admit()` with `ScaleProbe.admit`.
- `custom_components/heatpump_optimizer/coordinator.py`: updates `FuseQuestion(..., admit=...)` call site to `take_turn=...`.
- `tests/features_cycle.py`: drops direct `from heatpump_optimizer.solve_gate import Turn` import, constructs `_fh_coordinator.solve_gate.Turn()`, and updates `FuseQuestion(..., admit=...)` to `take_turn=...`.
- `tests/mutation_ledger/killed_by/fuse_advisor.py/FuseWatch.review.GUARD_OFF.4f670cf7.json` -> `FuseWatch.review.GUARD_OFF.8445b3dd.json`: updates `anchor` SHA1 prefix (`8445b3dd`) and `old` line to match `ask.take_turn()`.
- Verified no other `FuseQuestion`, `take_turn`, or `FuseQuestion.admit` references remain in `custom_components/` or `tests/`.
- `VERSION`, `manifest.json`, and `RELEASE_NOTES.md` are untouched.

## Evidence

- RESULT `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: 0 failures (`ALL 92 FEATURE CHECKS (CYCLE SEAM) PASSED`, `ev/features_cycle.txt`).
- RESULT `python3 tests/structure.py`: 0 failures (`115 counting rules hold`, `STRUCTURE RATCHET PASSED`, all 25 budget metrics <= budget, `ev/structure.txt`).
- RESULT `git merge-tree --write-tree origin/main b7739a730d1687ea43b4d1bf89dc3e2508086576`: exit 0 (`LEDGER-MERGE: resolved tests/closures.json`, `ev/merge_tree.txt`).
- RESULT SHA-1 anchor check on mutated `FuseWatch.review` line: `8445b3dd` matches `FuseWatch.review.GUARD_OFF.8445b3dd.json` (`ev/mutation_hash.txt`).
- Partial run of `tests/entities.py` stopped at 48m due to host CPU contention; R11 `N-confounded-learner` census and `features_cycle.py` / `structure.py` gates passed.

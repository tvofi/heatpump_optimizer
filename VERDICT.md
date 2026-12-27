Fix review: merge 68bc0f417ad86d4f09e32bd58805cf64e58bef8b

Adversarial review of `handoff/r12-nightly-survivors-20261227` at `68bc0f417ad86d4f09e32bd58805cf64e58bef8b` against `origin/main` (`df1b732a1bc4`, merge base `aa618b5ad146`).

## Diff & scope verification

- `git diff --stat origin/main...HEAD`: touches only tests and mutation ledger files (`tests/open_meteo.py`, `tests/features_surface.py`, `tests/guard_pins.py`, `tests/mutation_survivors.json`, and 3 new `tests/mutation_ledger/killed_by/*` JSON pins).
- Zero production code (`custom_components/`), `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, or budget files modified.
- `tests/mutation_survivors.json`: cleanly retired the 3 targeted rows (`07b78c43`, `ece1b506`, `1152705b`), leaving 209 remaining rows with valid JSON.
- Mergeability vs `origin/main`: `git merge-tree --write-tree origin/main 68bc0f417ad86d4f09e32bd58805cf64e58bef8b` exited 0 (`b63b3d06dee6`).

## Checks (detached worktree at `68bc0f417ad8`)

- `python3 tests/open_meteo.py`: exit 0 (`ALL OPEN-METEO CHECKS PASSED`).
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: exit 0 (`ALL 1362 FEATURE CHECKS (surface) PASSED`).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: exit 0 (`ALL 658 GUARD PIN CHECKS PASSED`).
- `python3 tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`, 25/25 metrics <= budget).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main --only under-scoped`: exit 0 (`CI PREDICT: no closures, fast, governance or instrument red predicted against aa618b5ad146 (a data-file read is not seen)`).

## Independent mutant kill proofs (restored clean after each run)

1. `open_meteo.py:OpenMeteoSolar.async_refresh GUARD_OFF 07b78c43` (`if self._failures:` -> `if False:`): killed by `tests/open_meteo.py` (exit 1, `1 CHECK(S) FAILED` on recovery log assertion).
2. `repairs.py:ScenarioExternalOfferRepairFlow._apply_connect CMP_BOUND ece1b506` (both bounds `0.001 < factor <= 1000.0` and `0.001 <= factor < 1000.0`): each killed by `tests/features_surface.py` (exit 1, `1 of 1362 FEATURE CHECKS (surface) FAILED` on `R11-SCEN-COV-5` for `min` and `max` respectively).
3. `sysid.py:_declared_night_halfwidth CLAMP_DROP 1152705b` (`hold = max(q_hold, 0.0)` -> `hold = (q_hold)`): killed by `tests/guard_pins.py` (exit 1, `1 of 658 GUARD PIN CHECKS FAILED` on `_sidM_night_hold_tie`).

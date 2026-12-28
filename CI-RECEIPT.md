# CI Receipt: Batch I-2 r8

Status: PASS-WITH-PREEXISTING-NOTES
Target: 4e050f7ee39f907de116e1651479673e0aa5ae06
Ref: handoff/r12-batch-i2-r8
Environment: CT 121 (`<venv-ci>`, `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub`)

## Checks
| Check | Exit Code | Summary | Log |
| --- | --- | --- | --- |
| `git merge-tree --write-tree origin/main HEAD` | 0 | `LEDGER-MERGE: resolved tests/closures.json`, tree `e9fe5af9b042885f9bfaf1183e3ce9d4fea22dbf` | `logs/merge_tree.log` |
| version/release files diff check | 0 | No changes to `VERSION`, `manifest.json`, or `RELEASE_NOTES.md` vs `2386678fec11` | `logs/version_check.log` |
| `tests/features_inputs.py` | 0 | `ALL 392 FEATURE CHECKS (inputs) PASSED` | `logs/features_inputs.log` |
| `tests/guard_pins.py` | 0 | `ALL 667 GUARD PIN CHECKS PASSED` | `logs/guard_pins.log` |
| `tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` (0 raises) | `logs/structure.log` |
| `tests/closure.py no-copies` | 0 | `closure: no test file defines a symbol production also defines` | `logs/closure_no_copies.log` |
| `r11_inputs_freshness_current_weather.py` | 0 | `h0_match=1`, `wind_mismatch_hours=0`, `outdoor_sibling_mismatch_hours=0` | `logs/harness_current_weather.log` |
| `tests/closure.py selftest` | 1 | 1/137 failed: pre-existing on `origin/main` (`3af4ce039c` in `.github/workflows/tests.yml:1031-1032`) | `logs/closure_selftest.log` |
| `tests/mutation_table.py --scope changed --base 21c033c7f2 --max 0` | 1 | 0 `ADDED UNPINNED` vs r7, 0 in `setpoint_check.py`; global `1173 > max_unpinned_sites=779` (stack-inherited) | `logs/mutation_table_vs_r7.log` |
| `tests/mutation_table.py --scope changed --base 2386678fec11 --max 0` | 1 | `1173` total (`931` added across stacked branches beneath r7, `0` in `setpoint_check.py`) | `logs/mutation_table.log` |
| `r11_inputs_freshness_outdoor_companion.py` | 1 | Stale R11 rig (`D17/s2/rig.py:117` asserts `user_sensors`, R12 flow opens `price_tibber`) | `logs/harness_outdoor_companion.log` |

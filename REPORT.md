# r12-post1500-w3-fix-batch-t-r4-features-cycle

- `bus-nonce`: `bb0a120a`
- Base: `handoff/r12-batch-t-r3` (`0914beb31d44c5b578baa79683c8477b7b651518`)
- Head: `handoff/r12-batch-t-r4` (`875e088d7f80ede96e2a232b0a9d65d12000f576`)

## Root Causes & Fixes
1. `tests/features_cycle.py` (`R12-MOVE-M2-SOLVE-PIPELINE` ordering checks): `_SpResult` was missing `work_budget`, `work_spent`, `solve_time_ms`, and `work_dropped` read by `solve_gate.solve_finished`. Added those fields with defaults (`None`, `0`, `0.0`, `0`).
2. `custom_components/heatpump_optimizer/thermal_model.py` (`R9-P3` single-floor rule): `1.0 - dhw_charge_below` was floored in both `charge_below_kw` and `dhw_added_power_kw`. Extracted `_top_charge_share(p)` and called it from both functions.

## Verification
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: PASS (`ALL 96 FEATURE CHECKS (CYCLE SEAM) PASSED`, rc=0)
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: PASS (`STRUCTURE RATCHET PASSED`, rc=0)
- `python3 tests/closure.py no-copies`: PASS (`closure: no test file defines a symbol production also defines`, rc=0)

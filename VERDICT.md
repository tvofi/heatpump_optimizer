Fix review: blocked 875e088d7f80ede96e2a232b0a9d65d12000f576

bus-nonce: 10b689e4
target: 875e088d7f80ede96e2a232b0a9d65d12000f576
base: 0914beb31d44c5b578baa79683c8477b7b651518

Delta review findings:
- `tests/features_cycle.py` (+4 lines in `_SpResult`): adds `work_budget`, `work_spent`, `solve_time_ms`, and `work_dropped` defaults to satisfy `solve_finished` fields. Verified: all 96 feature checks pass (`rc=0`).
- `custom_components/heatpump_optimizer/thermal_model.py` (+5 net lines, `_top_charge_share` extraction): cleanly deduplicates `max(1.0 - p.dhw_charge_below, 1e-6)` between `charge_below_kw` and `dhw_added_power_kw` and satisfies R9-P3.
- Blocking issue: `tests/structure.py` fails (`rc=1`) with `FAIL module_excess_loc 18970 > 18965 (+5)`. The 5 net lines added to `thermal_model.py` breach the `module_excess_loc` budget. Pay for the 5 lines elsewhere (or trim the helper/blank lines in `thermal_model.py`) and re-run `tests/structure.py`.
- `tests/closure.py no-copies`: passed (`rc=0`).

Checks:
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: PASS (exit 0, 96/96)
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: FAIL (exit 1, `module_excess_loc 18970 > 18965 (+5)`)
- `python3 tests/closure.py no-copies`: PASS (exit 0)

# Cloud CI-Proxy Certification Receipt

- Target: `origin/handoff/r12-batch-i2-r9-over-qag6`
- Target SHA: `56f2e5b9016ae4805f326dd07f6c5076ff4f71ff`
- Base SHA: `2179f8a75488506e58825178808dd85c8ed31da2`
- UTC Timestamp: `2026-12-29T16:37:57Z`
- Status: FAIL

## Run Mode

```
MODE: FULL -- every test script runs, nothing is scoped out.
reason: tests/closure.py changes the gate itself, so every closure is suspect
```

## Command Exit Codes

| # | Command | Exit Code | Result |
|---|---|---|---|
| 1 | `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=2179f8a75488506e58825178808dd85c8ed31da2 ./tests/run.sh` | 1 | FAIL (16 TEST SCRIPT(S) FAILED) |
| 2 | `python3 tests/entities.py` | 1 | FAIL (26 of 3494 ENTITY CHECKS FAILED) |
| 3 | `python3 tests/structure.py` | 1 | FAIL (1 STRUCTURE BUDGET(S) BREACHED) |
| 4 | `python3 tests/closure.py no-copies` | 0 | PASS |
| 5 | `node tools/policy/policy_lint.mjs && node tools/policy/brief_lint.mjs` | 0 | PASS |

## Failure Summaries

### 1. `./tests/run.sh` (exit 1; 22985s TOTAL, 3 lane(s); 16 test script(s) failed)

- `tests/closure.py selftest` (12s): 1 of 137 closure shrink pins FAILED (`tests/closures.json` layout entries out of order).
- `tests/features.py` (333s): exited 1 before summary (`TypeError: _thermostat_demand() takes 8 positional arguments but 9 were given`).
- `tests/features_plan.py` (10301s): 11 of 679 FEATURE CHECKS (PLAN SEAM) FAILED.
- `tests/features_surface.py` (744s): 1 of 1457 FEATURE CHECKS (surface) FAILED (`R12-ONE-ENGINE-P3`: direct slab `valve_flow_set` and `flow_target_for_indoor`).
- `tests/features_inputs.py` (343s): exited 1 before summary (`AttributeError: module 'heatpump_optimizer.away' has no attribute 'DEFAULT_AWAY_TEMPERATURE'`; 3 group checks failed).
- `tests/features_model.py` (1490s): `AttributeError: 'HeatPumpOptimizerCoordinator' object has no attribute '_thermal_learning_payload'`.
- `tests/features_actuation.py` (60s): exited 1 before summary (`TypeError: resolve() missing 1 required keyword-only argument: 'comfort_temp'`).
- `tests/entities.py` (2909s): 26 of 3494 ENTITY CHECKS FAILED.
- `tests/doc_claims.py` (1278s): 1 of 493 checks FAILED (comment ratchet in `optimizer.py`: long units `52 -> 53`).
- `tests/cycle_lane.py` (395s): FAILED 1 of 30 checks (`winter/1z/dhw solves=2 record=1 limit=1`).
- `tests/structure.py` (91s): 1 STRUCTURE BUDGET(S) BREACHED (`recorded_at 0a62438dcd9d` is not `main`'s `c7a197c4b1ca` or a descendant; unrecorded gains `class_excess_loc 14815 -> 14814`, `module_excess_loc 17935 -> 17934`).
- `tests/class_ratchet.py` (230s): exited 1 before summary (`RESULT classes=27 controls_run=25 void=1 failed=1`; `N-swallowed-failure` `54` vs `53`; `CONTROL N-leaf-imports-solver` void).
- `tests/env_drift.py --all 2179f8a75488506e58825178808dd85c8ed31da2` (2036s): 5 MAY-DRIFT scenario(s) moved, plan only; exited 1.
- `tests/card.mjs` (1927s): 2 CARD CHECK(S) FAILED (tidy up 32 zones; zone groups fixtures).
- `tests/stress.py` (2669s): 8 of 140 STRESS CHECKS FAILED (solver/simulate work, warm production/solver coverage, memory peak budgets, sweep duration 1.6481x vs 1.414x).
- `tests/harness_headers.py` (411s): 6 of 120 HARNESS HEADER CHECKS FAILED (`r12_direct_slab_curve.py`, `D6/claims.py` counts and dirty files, `sysid_estimator_frontier.py` CPU bound, `h9_batch_cost_loop.py` CPU bound).

### 2. `python3 tests/entities.py` (exit 1; 26 of 3494 ENTITY CHECKS FAILED)

- P2 owners: `state_age`, `dhw_window_in_force`, and P2 null controls.
- `D17-s3-51`: flat every-day hot-water windows consumers and null controls.
- `#1745`: `entry_config` migration/disposition census (`thermal_learning.py`, `coordinator.py`, unclassified modules).
- Translations and config/options menus: `de.json` UI item labels, `menu_overview_setup` ordering across `strings.json`/`da`/`de`/`fi`/`nb`/`sv`, label walk coverage.
- `ci-ratchet`: `# type: ignore` pragma cap (`cap=9 measured=8`), NaN floor null control, every-script-once budget (`budget 76, count 78`).
- `R10 N-log-flood`: `entry_config.py::warn_refused_zone_groups` count mismatch `(2, 1)`.
- `R11 N-confounded-learner`: unlisted/stale seams and guard-missing/sneak/reroute/seedless controls.
- `ThermalLearning`: `self._learned` handed to `async_wait_for_keys` / `async_apply_param_edit` in `coordinator.py`.

### 3. `python3 tests/structure.py` (exit 1; 1 STRUCTURE BUDGET(S) BREACHED)

- `FAIL structure_budgets.json: recorded_at 0a62438dcd9d is not main's c7a197c4b1ca or a descendant of it`.
- Unrecorded improvements: `class_excess_loc 14815 -> 14814 (-1)`, `module_excess_loc 17935 -> 17934 (-1)`.

### 4. `python3 tests/closure.py no-copies` (exit 0)

- `closure: no test file defines a symbol production also defines`.

### 5. `node tools/policy/policy_lint.mjs && node tools/policy/brief_lint.mjs` (exit 0)

- `policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok`.
- `brief_lint.mjs`: `TOTAL: 0 error(s) across 42 file(s)`, all acceptance checks `ok`.

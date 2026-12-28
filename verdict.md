Fix review: merge c29e1417880ed6305fac9a94c4f2285560ad3562
bus-nonce: 9cd53d657e4939773dd620de25a7e66d
pending-ci: gate

Delta adversarial fix-review of PR #4962 stack r2 (`c29e1417880ed6305fac9a94c4f2285560ad3562`, parent `eaa5f16e923724518b403326f32341dcb6b99642` merging `4e8e9bd15dc1` + `r12-pr4951-stack-r2` `67de17c30c6f`) against prior blocking verdict `probe/rev-4962-4805c9de` (`4e8e9bd15dc1584ed5ffb767d0b5b0a227a26106`).

Round: second stack review of #4962 (delta `4e8e9bd15dc1..c29e1417880e`).

## Prior blocking findings (probe/rev-4962-4805c9de)

1. **`tests/features_actuation.py:9253` (`_ts_zones`)**: **Resolved.** Uses `read_zones(..., params.two_floors)` and `floor_rails(params, seen, (0.0,), listed)`. Zero remaining `pump_schedule.zone_temps` references. Full `tests/features_actuation.py` exits `0` (`ALL 716 FEATURE CHECKS (ACTUATION SEAM) PASSED`).
2. **`dev/audit/harnesses/r12_circulation_tank_stop.py:174` (`play`)**: **Resolved.** Passes `rails=[(t, lo) for t in s.T]` to `PS.space_pump_should_run`. Verified via `play()` on synthetic `summer_warm`/`summer_typical` (`step_h=2.0`, `hours=24`, `settle=0`): `today` `still=0.0`, `stop` `still=5.517`, `longest=5.517`, no `TypeError`/`AttributeError`.
3. **Two stale mutation ledger pins**: **Resolved.**
   - `away.py/_planned_fields.RETURN_DEL.a238aded.json` matches `away.py:454` uniquely (`_solve_fields`); `away_454_return_del` `KILLED`.
   - `off_restore.py/async_let_go.GUARD_OFF.543eae2e.json` matches `off_restore.py:820` uniquely (`# no listener since the unload, or in this process at all`); `or_820_remove_guard_off` `KILLED`.
   - Base stale pin `coordinator.py/HeatPumpOptimizerCoordinator._command_valve_target.BOOLOP.ebd49933.json` is also removed via `eaa5f16e92` (`67de17c30c` from `r12-pr4951-stack-r2`), alongside `00855fd152` restoring `_live_reader` fallback and dropping duplicate `hold_steps`.
4. **Merge-corrupted `R.section` lines in `tests/features_model.py`**: **Resolved.** Split cleanly onto `# ====` and `R.section(...)` lines (lines `2856` and `4684`). `ast.parse` succeeds and the `R12-OWNER-CIRCULATION-PLANNING` slice passes `2/2`.
5. **`off_restore.async_let_go` timeout bound and `remove` watch leak**: **Resolved.** `off_restore.py:822-831` uses `asyncio.timeout_at(held.let_go_by)` inside `if any(_STOP_RESTORES.get(key) ...)` and calls `_unwatch(held)` unconditionally. Verified directly:
   - `reason="remove"` with no `_STOP_RESTORES` key armed/writing: `before=1 after=0 called=1` (`or_831_drop_unwatch` `KILLED`: `remove leaked watch: 1`).
   - `reason="stop"` with `before_stop` consuming `STOP_WAIT_S / 2` and `async_restore` hanging: `restore_entered=True`, `elapsed=0.242s` for `STOP_WAIT_S=0.24s`, `watches_left=0` (`or_824_timeout_not_at` `KILLED`: `0.362s`).

## Additional verified checks

- `away.py:448`: `_planned_fields` annotated with `OptimizationConfig`. `tests/typing_ruler.py --mypy` (pinned `mypy 2.4.1`, `homeassistant-stubs 2026.9.3`, `scipy-stubs 1.18.1.1`): `ALL 9 typing-ruler checks PASSED` (0 errors grew, 0 type_ignores grew).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=15197`, `max_class_loc=6495`, `module_excess_loc=19493`, `methods_over_150=10`, `methods_over_200=5`, `functions_cc_over_15=23`, `in_function_copies=0`, `seam_cut_total=397`).
- `python3 tests/closure.py no-copies`: PASS.
- `PYTHONPATH=tests/hastub python3 -u tests/guard_pins.py`: `ALL 670 GUARD PIN CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only`: `claims hygiene: origin/main ok`.
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok`.
- `git merge-tree --write-tree origin/main HEAD`: exit `0` (`b49a8d8b6fbbb77d3a82c984d4e4318aefb27f71`); `dev/governance/roles/` diff empty; protected files untouched vs `e4261c786f`; `handoff/r12-pr4962-stack-r2` unchanged at `c29e1417880ed6305fac9a94c4f2285560ad3562`.
- Delta mutation checks (`ev/delta_mutants.txt`): `NULL_CONTROL` `SURVIVED`, 4/4 mutants `KILLED` (`away_454_return_del`, `or_820_remove_guard_off`, `or_824_timeout_not_at`, `or_831_drop_unwatch`).
- Privacy: `ref_privacy.py --check` (`0 refused`) and `ref_privacy.py guard` over `eaa5f16e92 --strict` (exit `0`).

## Notes

- Note: body-head-mismatch: `handoff-body/r12-pr4962-r3:BODY.md` names `d8ffd46d0e11623efcb3aa8d342d324d9136bf2a`, not pre-stacked head `c29e1417880ed6305fac9a94c4f2285560ad3562`.
- Note: test-gap: `tests/features_actuation.py` does not directly assert the `STOP_WAIT_S` total cap when `before_stop` consumes `STOP_WAIT_S / 2` and `async_restore` hangs, nor `_unwatch(held)` on `reason="remove"` when no `_STOP_RESTORES` key is armed; both were verified by this review's delta probe (`ev/delta_mutants.txt`).
- Note: brief-lint-base: `node tools/policy/brief_lint.mjs` reports 3 pre-existing errors in `dev/programme/carries/carry-{4451,4590,4658}.json` (`R12-SEAM-solver-objective`), untouched by `#4962`.
- Note: circ-read-zones-arg: `circulation.py:168` passes `params.two_zone_enabled` (rather than `params.two_floors`) to `pump_schedule.read_zones`; equivalent while `tank_between` refuses `nzone_active`.
- Note: pending-ci: live GitHub check-runs, full `GATE_SCOPE=auto` suite, full `tests/features_model.py`, and full `r12_circulation_tank_stop.py` D12 sweep (`d12_no_worse/rows.json` absent) were not run in this seat.

## Results

RESULT verdict=merge head=c29e1417880ed6305fac9a94c4f2285560ad3562 base=e4261c786f00a360a6ae8411ae711f7bcc11da11
RESULT structure=PASS guard_pins=670/670 typing_ruler=PASS features_actuation=716/716 features_model_slice=2/2 harness_play=PASS delta_mutants=4/4 merge_tree=0

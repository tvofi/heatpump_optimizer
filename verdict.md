Fix review: blocked 4e8e9bd15dc1584ed5ffb767d0b5b0a227a26106 harness: tests/features_actuation.py:9253 calls removed pump_schedule.zone_temps; dev/audit/harnesses/r12_circulation_tank_stop.py:174 calls space_pump_should_run with removed zone_temps/floor_temp kwargs; 2 stale mutation ledger pins; merge-corrupted R.section lines in tests/features_model.py
bus-nonce: 4805c9def93d9afa2f9ae466881c72de

Round: stack review of #4962 (4e8e9bd15dc1584ed5ffb767d0b5b0a227a26106) against stack base #4951 (e4261c786f00a360a6ae8411ae711f7bcc11da11); delta merge commit c4258adad2 + structure budget commit 4e8e9bd15d.

## Blocking findings

1. **Test crash in `tests/features_actuation.py:9253`** (`ev/features_actuation_tail.txt`):
   `_ts_zones` calls `_ts_ps.zone_temps(seen, params.two_zone_enabled, listed)`, which was replaced by `pump_schedule.floor_rails` on stack base `e4261c786f00a360a6ae8411ae711f7bcc11da11`. Running `PYTHONPATH=tests/hastub python3 -u tests/features_actuation.py` exits 1 with `AttributeError: module 'heatpump_optimizer.pump_schedule' has no attribute 'zone_temps'` after the first 7 R12 checks pass. Replace the call in `_ts_zones` with `_ts_ps.floor_rails` (and adjust the assertion tuple accordingly). Carry: #4962

2. **Committed harness crash in `dev/audit/harnesses/r12_circulation_tank_stop.py:174`** (`ev/harness_crash.txt`):
   `play()` calls `PS.space_pump_should_run(..., zone_temps=list(s.T), floor_temp=lo, outdoor_temp=out)`, but `space_pump_should_run` on `e4261c786f00a360a6ae8411ae711f7bcc11da11` takes keyword `rails: Sequence[tuple[float, float]]` and rejects `zone_temps`. Direct reproduction exits with `TypeError: space_pump_should_run() got an unexpected keyword argument 'zone_temps'`. Update the call site to pass `rails=[(t, lo) for t in s.T]`. Carry: #4962

3. **Two stale mutation ledger pins introduced by the delta** (`ev/merge_defects.txt`):
   - `tests/mutation_ledger/killed_by/away.py/_planned_fields.RETURN_DEL.a238aded.json` (new in diff): `old` expects `_widened(_setback_fields(opt_config, None), widen_by)`, while `away.py:454` calls `_solve_fields(opt_config, None, widen_by)`.
   - `tests/mutation_ledger/killed_by/off_restore.py/async_let_go.GUARD_OFF.543eae2e.json` (not stale at `e4261c786f00a360a6ae8411ae711f7bcc11da11`): `old` expects comment `# an entry not loaded since a restart was never watched`, while `off_restore.py:820` has `# no listener since the unload, or in this process at all`.
   - (Pre-existing on base `e4261c786f00a360a6ae8411ae711f7bcc11da11`, not introduced here: `tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_valve_target.BOOLOP.ebd49933.json`.)
   Carry: #4962

4. **Merge-corrupted `R.section` lines in `tests/features_model.py:2855` and `4682`** (`ev/merge_defects.txt`):
   Both `e4261c786f00a360a6ae8411ae711f7bcc11da11` and `4a90b20185` had separate `# ====` and `R.section(...)` lines; merge commit `c4258adad2` concatenated them onto single commented lines (`# ====...R.section(...)`), disabling both section headers. Carry: #4962

5. **`off_restore.async_let_go` shutdown timeout bound and `remove` watch leak** (`ev/merge_defects.txt`):
   - `custom_components/heatpump_optimizer/off_restore.py:825` uses `asyncio.timeout(STOP_WAIT_S)` instead of `asyncio.timeout_at(held.let_go_by)`. When `_run_before_stop` consumes `STOP_WAIT_S / 2`, total shutdown wait can reach `1.5 * STOP_WAIT_S` (reproduced in `ev/merge_defects.txt`), contradicting the docstring at `off_restore.py:82`.
   - `custom_components/heatpump_optimizer/off_restore.py:822-823` returns before `_unwatch(held)` when no `_STOP_RESTORES` key is armed or writing (reproduced on `reason="remove"`: `before=1 after=1`; base `e4261c786f00a360a6ae8411ae711f7bcc11da11` always called `_unwatch(held)`).
   Carry: #4962

## Non-blocking notes

- Note: body-head-mismatch: `handoff-body/r12-pr4962-r3:BODY.md` names `d8ffd46d0e11623efcb3aa8d342d324d9136bf2a`, not pre-stacked head `4e8e9bd15dc1584ed5ffb767d0b5b0a227a26106`. Carry: #4962
- Note: typing-annotation: `custom_components/heatpump_optimizer/away.py:448` annotates `_planned_fields(opt_config: _SetbackConfig, ...)` while calling `_solve_fields(opt_config, ...)` (expects `OptimizationConfig`); mypy was not executed here. Carry: #4962
- Note: base-stale-pin: `tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_valve_target.BOOLOP.ebd49933.json` was already stale at `e4261c786f00a360a6ae8411ae711f7bcc11da11`. Carry: #4951
- Note: floor-fallback: `custom_components/heatpump_optimizer/circulation.py:167` defaults `floor = 0.0` when `space.rails` is empty; safe only while `coord._floor_rails` stays non-empty whenever a zone is read. Carry: dismissed: invariant holds via coordinator._floor_rails
- Note: unrun-full-gate: `GATE_SCOPE=auto bash tests/run.sh` selects 40 scripts via `tests/closure.py select --diff e4261c786f00a360a6ae8411ae711f7bcc11da11` and was not run end-to-end because `tests/features_actuation.py` already fails at line 9253; targeted checks below ran instead. Carry: dismissed: blocked by finding 1

## Verified checks

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (exit 0; `ev/structure_summary.txt`). Budget tightenings in `4e8e9bd15d` (`class_excess_loc 15207->15197`, `max_class_loc 6517->6495`, `module_excess_loc 19503->19493`) match real extraction (`HeatPumpOptimizerCoordinator` -22, `_space_facts` +11, `EntryConfig` +1, `coordinator.py` -10; `ev/stack_delta.txt`).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 670 GUARD PIN CHECKS PASSED` (exit 0; `ev/guard_pins_summary.txt`).
- `python3 -I tools/audit/archscore/gate.py --base e4261c786f00a360a6ae8411ae711f7bcc11da11 --head 4e8e9bd15dc1584ed5ffb767d0b5b0a227a26106`: `PASS: dS +0.0035 IMPROVES, no gate metric rose` (`coord_footprint 2478 -> 2472 +0.0035`; `ev/archscore.txt`).
- `R12-OWNER-CIRCULATION-PLANNING` slice of `tests/features_model.py`: `ALL 2 FEATURE CHECKS (MODEL SEAM) PASSED` (`ev/features_model_slice.txt`).
- `python3 tests/closure.py no-copies`: PASS; `python3 tests/env_drift.py --claims-only`: `claims hygiene: origin/main ok`; `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok`; `node tools/policy/brief_lint.mjs`: exit 0; `git merge-tree --write-tree origin/main 4e8e9bd15dc1584ed5ffb767d0b5b0a227a26106`: exit 0 (`829f45c1f0a061e1017d9eafcc461defe5daa241`); `VERSION`, `manifest.json`, `RELEASE_NOTES.md`: untouched (`ev/fast_checks.txt`).
- `strings.json` and all 6 `translations/*.json` locales carry the updated `space_circulation_pump_entity` `data_description` string.

## Results

RESULT verdict=blocked head=4e8e9bd15dc1584ed5ffb767d0b5b0a227a26106 base=e4261c786f00a360a6ae8411ae711f7bcc11da11
RESULT structure=PASS guard_pins=670/670 archscore_dS=+0.0035 features_actuation=FAIL features_model_slice=2/2 harness_play=FAIL stale_new_pins=2 merge_tree=0

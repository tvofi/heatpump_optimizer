Fix review: merge 5419a3f212a173cf49780aa34d3ea07ed0c49fe7
pending-ci: gate

Round 2 delta review. Own diff read: `f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d..5419a3f212a173cf49780aa34d3ea07ed0c49fe7` (detached worktrees at base and head). Base `f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d` (`handoff/r12-simplify-p08`) is an ancestor of `5419a3f212a173cf49780aa34d3ea07ed0c49fe7` (`git merge-base --is-ancestor` ok). Prior round 1 blocked verdict: `f3ffaeb974ed6499713df4d74c2921a36ef7dab4`. No bus nonce was given.

## Prior blockers resolved

1. **Blocker #1 (harness `dev/audit/harnesses/r12_simplify_p09.py`): resolved.**
   - Re-plan interval is no longer hardcoded to 3 h: `dev/audit/harnesses/r12_simplify_p09.py:180,191-192,241` uses `p08.minutes` (`10..120`, multiple of 15), defaults to `const.DEFAULT_OPTIMIZATION_INTERVAL` (30 min, 2 steps), and records `plan.power_schedule[:k]` / `plan.dhw_power_schedule[:k]`.
   - `dhw_enabled` is no longer forced `False`: `hot` is preserved per row and `EXTRA_ROWS` covers DHW-on, duty-leg arbitration (`dhw_duty_two_cold`), combi direct and valved, low supply ceiling (`35 C`, 1- and 2-zone, with and without DHW), one-speed pump (`on_off_one_dhw_cold`), actuator write (`valve_write_two_dhw_cold`), summer negative tariff (`summer_one_neg`), extreme tariff (`tariff_extreme_two_dhw_cold`), and narrow-window wood tank (`wood_narrow_two_dhw_cold`).
   - Starts are settled for 24 h via `p08.settled(..., args.settle_days, ...)` (`--settle-days` default `1`).
   - Settings enter through the stored configuration dict; `compressor_cycling_cost` mirrors `coordinator.py:5527` (`EntryConfig.from_mapping(full_stored).compressor_cycling_cost`); `_assert_settings_effective` checks effective values and perturbation-checks default-valued keys (`SETTINGS_VERIFIED`).
   - Compressor starts use `tm.planned_draws_run(ran_space, ran_dhw if hot else None)` across space and DHW (`r12_simplify_p09.py:266-267`).
   - Independent targeted comparison (seed `0`, base `f6ffcce2a12c` vs head `5419a3f212a1`):
     - Single-solve:
       - `clamped_one_mild_0`: `37.7041` -> `37.6999` (`d=-0.0042`, `missed_hot_water=0.0000`)
       - `ceil35_two_dhw_cold_0`: `80.6781` -> `80.7512` (`d=+0.0731`, `missed_hot_water=1475220.5141` both)
       - `wood_narrow_two_dhw_cold_0`: `120.3518` -> `120.3518` (`d=0.0000`, `missed_hot_water=336526.7879` both)
     - Followed (`--loop 1.0 --every 120 --settle-days 1`):
       - `clamped_one_mild_0`: `-81.6019` -> `-82.2794` (`d=-0.6775`, `starts=2`, `missed_hot_water=0.0000` both)
       - `ceil35_two_dhw_cold_0`: `1312377.0122` -> `1312377.0122` (`d=0.0000`, `starts=5`, `missed_hot_water=1312436.5363` both)
       - `wood_narrow_two_dhw_cold_0` (head only): `342870.4151` (`base_score=342870.4151`, `starts=3`, `missed_hot_water=342923.4095`)

2. **Blocker #2 (M22 `dhw_coil_debit`): resolved.**
   - `custom_components/heatpump_optimizer/dhw_planner.py` is byte-identical to `f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d` (0-byte diff; `cmp -s` identical).
   - `tests/features_model.py:7613` restores exact equality (`if _plan != _walk:`).
   - `tests/features_model.py:7617-7637` adds the narrow-window check (`50 L`, `600 L/day`, `06:00-07:00`, `dt=0.25 h`, `wood_tank_temperature` in `(40.0, 55.0)`). Verified directly: `active=True`, `raw=31.3200 > lim=20.8800`, exact `_plan == _walk` across `(50.0, 500.0) L`, wood `(9.0, 12.0, 30.0, 40.0, 55.0, 60.0) C`, rates `(0.0, 5.0, 25.0, raw)`.
   - `tests/features_plan.py:10485` tests `dt in (0.25, 1.0)` for `t in (25.0, 40.0, 55.0)`; verified directly (`DT_025_10_OK`).

## Checked and sound

- Production diff covers 5 files (`dhw_charges.py`, `duty_legs.py`, `lockstep.py`, `optimizer.py`, `valve_store.py`); `dhw_planner.py` unchanged.
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched.
- `tests/structure.py` passed (`STRUCTURE RATCHET PASSED`, `module_excess_loc 19914 <= 19914`, `class_excess_loc 15518 <= 15518`, 0 budget raises; lowered from `19950`).
- `tests/features.py` stays at `106093` lines matching `tests/features_frozen_budgets.json` (`"lines": 106093`; 6 ins / 6 del in place).
- `node tools/policy/policy_lint.mjs` exited `0` (`TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 97 error(s) hold 299 pins`).
- `tools/audit/seat/tmp_paths.py --check` exited `0` (`0 refused, 0 stale allow entries`).
- `tests/env_drift.py --claims-only f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d` exited `0` (`ok`).
- Zero remaining references to `_Descents`, `run_in_order`, `evaluations_in_order`, `_turned`, `_SERVED_ROUNDS`, `_COP_COLUMNS`, `_cop_column` in `custom_components/`, `tests/`, or `tools/`. `PAUSE_S` remains used at `lockstep.py:125`.
- `weather.dhw_power_kw` in `thermal_model.py:3894,4023` is only added to `power_schedule`, so passing all-zeros `dhw` from `_padded_nonneg` matches `None` in `_tighten_buffer_caps` (`optimizer.py:5230-5233`).
- All 8 deleted `tests/mutation_ledger/killed_by/` files correspond to removed or re-indented anchors (the sole remaining text match `if served is space:` at `duty_legs.py:425` has a new pin `90845236`). 3 new ledger pins added.
- `tests/closures.json` classifies `dev/audit/harnesses/r12_simplify_p09.py` under `inert_reads`.
- Settings spy verified `dhw_sched=True`, expected `clamp_planned_levels`, `mixing_valve_mode`, `cycling_cost`, and tariff ranges (`summer_one_neg` `min_p=-0.12..0.55`, `tariff_extreme_two_dhw_cold` `min_p=0.9..7.4`) across `clamped_one_mild`, `ceil35_two_dhw_cold`, `wood_narrow_two_dhw_cold`, `summer_one_neg`, `on_off_one_dhw_cold`, `valve_write_two_dhw_cold`, and `tariff_extreme_two_dhw_cold`.

## Notes

1. Note: harness-wood-state: `wood_narrow_two_dhw_cold` (`dev/audit/harnesses/r12_simplify_p09.py:40-52,89,225` with `r12_simplify_p08.py:284-286`) builds `ThermalState` without `wood_tank_temperature`, so it defaults to `None` (`thermal_model.py:2077`). Although `_assert_settings_effective` checks `dhw_coil_active` and `raw_max (31.32) > limit (20.88)`, both `dhw_planner.py:820` and `thermal_model.py:4316` skip the coil when `wood_tank_temperature is None` (verified by spy: `COIL_DEBIT_CALLS=0`, `PLANNER_WOOD_NONNONE=[False, False]`). Non-blocking because M22 is restored (`dhw_planner.py` byte-identical) and pinned with `wood_tank_temperature` in `(40.0, 55.0)` by `tests/features_model.py:7617-7637`.
   Carry: R12-SIMPLIFY-P09
2. Note: single-solve-delta: `ceil35_two_dhw_cold_0` single-solve objective moved `80.6781 -> 80.7512` (`d=+0.0731`, `missed_hot_water=1475220.5141` both), while the followed plant (`--loop 1.0 --every 120 --settle-days 1`) matched identically (`1312377.0122 == 1312377.0122`, `starts=5`, `missed_hot_water=1312436.5363` both).
   Carry: R12-SIMPLIFY-P09
3. Note: harness-start-edge: `r12_simplify_p09.py:266` seeds `on[0] = False` instead of `bool(tm.planned_draws_run([last])[0])` from the end of settling, so `starts` can over-count step 0 by 1 identically on base and head if the settling thermostat ended running.
   Carry: dismissed: symmetric on base and head
4. Note: harness-interval-step: `p08.minutes` (`r12_simplify_p09.py:180`) requires multiples of 15 in `10..120` (default 30 min and max 120 min accepted; non-multiples rejected). `p08.settled` (`r12_simplify_p08.py:334`) steps space heating via `simulate_step`, leaving `dhw_temperature` at 48.0 (or `store_c` for combi).
   Carry: dismissed: harness limit
5. Note: pre-existing-warning: `dhw_charges.py:463` (head) / `479` (base) emits `RuntimeWarning: divide by zero encountered in divide` on `ceil35_two_dhw_cold`.
   Carry: dismissed: inherited from base
6. Note: freeze-script-name: `tests/features_freeze.py` does not exist on this branch; the freeze line count lives in `tests/features_frozen_budgets.json` (`106093`, matching `tests/features.py`) and is enforced by `tests/entities.py`.
   Carry: dismissed: check path note
7. Note: policy-lint-ref: `node tools/policy/policy_lint.mjs` emitted `fatal: Not a valid object name audit-round2-evidence` (ref absent in clone) and still exited `0` with `0 error(s)` and `FIXTURE ok`.
   Carry: dismissed: clone ref absent
8. Note: carried-round1: round 1 non-blocking notes on retained M08/M01, `hot_water_gaps` scope omission, >37 descents from P08 continuation, and `origin/main` merge conflicts inherited from P08 base remain as recorded in `f3ffaeb974ed6499713df4d74c2921a36ef7dab4`.
   Carry: R12-SIMPLIFY-P09

## Not run

Full `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`, `tests/guard_pins.py`, `tests/entities.py`, `tests/env_drift.py --all`, `tests/optimality.py`, `tests/backtest.py`, `tests/generality_matrix.py --all`, full multi-seed `--every 30` / `--every 120` harness sweeps, mutation table, and live CI gate (`pending-ci: gate`).

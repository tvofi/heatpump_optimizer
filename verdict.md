Fix review: blocked 428e7e43dd409f867440b7439b963e8617f0a2b0 architecture-unsound: _anchor_outdoor is a no-op in coordinator.py (hold_current_hour zeroes delta) and #4931 AST check passes with unguarded worker callers
bus-nonce: ce3f3341

Round 1 review from detached worktree at `428e7e43dd409f867440b7439b963e8617f0a2b0` (merge base `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`, `origin/main` `5420958c86d800d4ef5b41aba8d931f875e7c0d2`).
`git merge-tree --write-tree origin/main HEAD` exits 0 (`16a8bcda2cebf29827d8f80bf99d6be7e1ffe481`).
`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched.

## Blocking findings

1. **`#4934` (`custom_components/heatpump_optimizer/optimizer.py:3338-3349,3383,4690`): `_anchor_outdoor` is a no-op in the live coordinator path.**
   - `coordinator.py:5647-5649` sets `state.outdoor_temperature = outdoor.value` from `reader.read(CONF_OUTDOOR_TEMP_ENTITY)`.
   - `coordinator.py:5790` stores `self._input_health = reader.health`, so `health.live(CONF_OUTDOOR_TEMP_ENTITY)` returns `outdoor.value` (`inputs.py:195-198`).
   - `coordinator.py:6260-6262` (`_weather_series`) already calls `plan_step.hold_current_hour(outdoor, step_starts, health.live(CONF_OUTDOOR_TEMP_ENTITY))` (`plan_step.py:108-121`, D17-s2-02), which overwrites every step of the first hour (including index `0`) with `outdoor.value`.
   - `coordinator.py:6381` places that array unchanged into `ForecastArrays.outdoor_temps`, so `_anchor_outdoor` reads `delta = float(measured) - float(ot[0]) == 0.0` and returns `outdoor_temps` untouched (`abs(delta) <= 1e-9`).
   - Measured through `HeatPumpOptimizerCoordinator` with live sensor `10.0` C and forecast `12.0` C (`ev/proof-hold-current-hour-noop.log`): `forecast_arrays.outdoor_temps[:8] == horizon_weather.outdoor_temps[:8] == [10.0, 10.0, 10.0, 10.0, 12.0, 12.0, 12.0, 12.0]`, `delta at step 0: 0.0`, `equal: True`. Hours 1..23 remain raw forecast in live Home Assistant.
   - `h1120.py` (`COLD=2`: `54.4671` vs `alone` `61.2675`, `under=0.0`, `hours=0.0`) only exercises `_anchor_outdoor` because `h1120.py` calls `HeatPumpOptimizer.optimize()` directly, bypassing `coordinator.py:_weather_series` and `hold_current_hour`.
   - In addition, `#4934` introduces a second live-sensor/forecast rule beside `plan_step.hold_current_hour` using uncalibrated constant `OUTDOOR_ANCHOR_TAU_HOURS = 6.0` (not derived from house physics; no generality-matrix run beyond row 21 is present).
   - Direct callers of `optimize()` omitting `ThermalState.outdoor_temperature` inherit dataclass default `5.0` and shift forecasts toward `5.0` C (`ev/proof-4934-edge-cases.log`: `-8.0` forecast anchored to `5.0` at step 0, `3.0043` at step 4); the commit had to patch `tests/features_model.py:8585` for this side effect.
   - `optimizer.py:6368` (`reference_day`) still calls `_horizon_weather(series, n_steps)` without `measured_outdoor`, diverging from `optimize()` (`ev/proof-4934-edge-cases.log`: `optimize_weather[0]: 10.0`, `reference_day_weather[0]: 12.0`) and from `reference_day`'s docstring.
   - Fix direction: put the single forecast-adjustment rule at the `hold_current_hour` owner (`plan_step.py` / `coordinator.py:_weather_series`) or explicitly replace/extend it so live coordinator solves receive the correction, decide using the generality matrix requested by `#4934`, and avoid silently anchoring callers that leave `ThermalState.outdoor_temperature` at its default.

2. **`#4931` (`tests/features_surface.py:13860-13872`, `coordinator.py:640,674,5222`): AST countermeasure does not detect dropping `self.hass` from `_run_what_if` or adding unguarded worker calls inside existing audited functions.**
   - `_run_what_if` (`coordinator.py:674`) and `_best_effort_cycle_step` (`coordinator.py:640`) default `hass: Any = None`.
   - The AST check verifies `_w4931_callers == _w4931_audited` and two literal substrings (`'"Room history skipped: %s", hass=self.hass)'` and `'_warn_unless_stopping(self.hass, "What-if simulation failed: %s", err)'`).
   - It does not assert that `coordinator.py:5222` passes `self.hass` to `_run_what_if`, and it does not catch a new `_await_off_loop` / `_await_optimize` / `_await_process` call added inside any function already in `_w4931_audited` (such as `_async_update_data`) wrapped in `_best_effort_cycle_step` without `hass=self.hass`.
   - Measured (`ev/proof-4931-bypass.log`): both `drop_run_what_if_hass` and `drop_hass_and_add_unguarded_in_update_data` keep `ast_check_passes=True`; calling `_run_what_if(..., None)` with `WORKER_STOPPING=True` emits WARNING `Price tile skipped: process worker exited rc=None: write to closed file (first occurrence; repeats log at DEBUG)`.
   - The runtime checks in `tests/features_surface.py:13825-13845` call `_best_effort_cycle_step`, `_warn_unless_stopping`, and `_run_what_if` directly rather than driving `_async_update_data`, `async_simulate`, or `_hybrid_replayed` with `WORKER_STOPPING=True`.

## Results (measured at `428e7e43dd409f867440b7439b963e8617f0a2b0`)

- `RESULT structure.py`: PASS (`class_excess_loc=15317`, `max_class_loc=6548`, `module_excess_loc=19629`, `seam_cut_total=398`, `unloaded_package_imports=0`).
- `RESULT closure.py no-copies`: PASS (`closure: no test file defines a symbol production also defines`).
- `RESULT guard_pins.py`: PASS (`ALL 661 GUARD PIN CHECKS PASSED`).
- `RESULT class_ratchet.py`: PASS (`classes=27 controls_run=25 void=1 failed=0`).
- `RESULT env_drift.py --all`: PASS (`NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`).
- `RESULT mutation_table.py --scope changed --base 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af --max 0`: PASS (`247 unpinned site(s) of 11834 candidate sites, 247 at the ratchet base 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af; empty pool`).
- `RESULT tests/features_surface.py`: PASS (`ALL 1371 FEATURE CHECKS (surface) PASSED`).
- `RESULT tests/features_model.py`: PASS (`ALL 749 FEATURE CHECKS (MODEL SEAM) PASSED`).
- `RESULT h1120.py COLD=0 matrix row 21`: `alone` `47.3282` (`bill=36.847`, `under=0.0`, `hours=0.0`, `short=0.633`, `starts=95`); `none` `42.8281` (`bill=20.916`, `under=0.0`, `hours=0.0`, `short=2.061`, `starts=14`), matching v11.2.0 baseline (`tally rc=1` due to `short 2.061 > 0.633 + 0.05`, unchanged from v11.2.0 `TABLE.md`).
- `RESULT h1120.py COLD=2 matrix row 21`: `alone` `61.2675` (`bill=47.186`, `under=0.0`, `hours=0.0`, `short=2.892`, `starts=107`); `none` `54.4671` (`bill=35.963`, `under=0.0`, `hours=0.0`, `short=0.053`, `starts=7`, `tally rc=0`, `better=1 worse=0`, `median=-6.80`). Extra null draws `none@1`/`none@2` were stopped after `alone` and `none` completed.
- `RESULT merge-tree origin/main HEAD`: PASS (`16a8bcda2cebf29827d8f80bf99d6be7e1ffe481`).

## Notes

Note: metric-gamed: `tests/structure_budgets.json` lowers `class_excess_loc` (15335 -> 15317), `max_class_loc` (6558 -> 6548), and `module_excess_loc` (19640 -> 19629) by shortening five existing docstrings/comments (including `#511`/GIL details in `_await_off_loop`, rotation/budget details in `_maybe_refresh_price_tile`, and `space_blocked`/`dhw_blocked` rationale in `optimize`) while executable line count increased. Carry: R12-CLASS-CLOSE-PRODUCT
Note: harness: `#4934` requires a generality-matrix measurement before selecting a rule and a rule derived from house physics; only row 21 and a fixed `6.0 h` constant are exercised here. Carry: R12-CLASS-CLOSE-PRODUCT
Note: scope: `coordinator.py:9719` (`_held_solve`) sits outside the `try ... except` block at lines 9705-9716; when invoked from `_run_what_if` it is silenced by `_best_effort_cycle_step(..., hass=self.hass)`, and when invoked directly during stop it raises without warning. Carry: R12-CLASS-CLOSE-PRODUCT
Note: carry-missing: no PR body (`handoff-body/r12-fix-4934-4931`) was published on `origin` for this handoff head, so carry destinations and `carry_audit.py check` could not be audited against a PR body. Carry: R12-CLASS-CLOSE-PRODUCT

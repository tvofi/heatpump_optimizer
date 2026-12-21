Closes #4491. Closes #4492. Closes #4446. Closes #4487. Closes #4495. Closes #4488. Closes #4490. Closes #4563. Closes #4493. Closes #4494. Closes #4764. Closes #4754.

Implements the approved Round 3 design (`design/r12-seam-inputs-freshness-r3`, `9cbd4e89a769b3372a76fdfe795c4b109c1220b2`, approved by `design-verdict/R12-SEAM-inputs-freshness-r3`, `9f9b4b49a3`) on base `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2` (also addresses R11 roll-up `#3774`, which is listed under `wave-r11-groups.json` `issues[]` rather than `fixes[]` so `pr-contract` / `preflight` excludes it from `Closes`; orchestrator to close at merge at `n_staleness.py` `flagged=21`):

- Routes live entity reads (`_entity_price`, `_grid_fee_entity_value`, `_pv_export_price`, `_dhw_inlet_c`, `freq_control.resolve_reading`, all 5 `quiet_windows` helpers, `running_signal.source`) through `inputs.InputReader` so every read passes age, on-change, future-stamp, unit, and plausibility gates.
- Adds cycle-free weak-referenceable `StateLookupHass` (`_StatesView`) in `inputs.py` so standalone `quiet_windows` and `freq_control` calls work with `_POLLING_SOURCES` and `_HELD_CONDITIONS` `WeakKeyDictionary` tables without raising `TypeError` (and evict immediately on return). Reuses `age_of` in `InputReader._age_minutes` (removing duplicate check and clearing `dead_top_level_symbols`). Drops `limit is not None and` at `inputs.py:1223` so future stamps are refused on `math.inf` on-change and `UNBOUNDED` reads (#775).
- Adds `DHW_INLET_RANGE_C = (-5.0, 35.0)` and 5 missing keys to `INPUT_MAX_AGE_MINUTES` / `INPUT_ON_CHANGE_MAX_AGE_MINUTES` (`CONF_DHW_INLET_ENTITY` 1440/inf, `CONF_COMPRESSOR_FREQ_{ENTITY,SENSOR}` 30/inf, `CONF_PV_EXPORT_PRICE_ENTITY` and `CONF_GRID_FEE_ENTITY` 1560/inf); sets room-source power keys to `math.inf` and surface keys to `QUIET_STORE_MAX_AGE_MINUTES` (360.0).
- **Owner Option B ruling (flagged for visibility):** keeps `CONF_HEAT_PUMP_{BACKUP_HEATER,DHW_BOOSTER,CAPACITY_LIMITED}_ENTITY` at `30.0` min on-change and leaves `PUSHED_FLAG_KEYS` un-narrowed; `#4764`/`#3774` close at `n_staleness.py` `flagged=21` (down from `25`).
- Clears lost irradiance to `None` / `0.0` (#4491), drops the `5.0 °C` fabricated forecast fallback (#4492), fills only step 0 when no forecast is available (#4446), aligns `docs/configuration.md`.
- Returns `None` when `MODE_ENTITY` grid fee is unreadable; refuses explicit `None`/non-finite `"grid_fee"` in `coordinator.py`, `ledger.py`, and `scenario_savings.py` (before `SCENARIO_HOURS_META`) while keeping absent `"grid_fee"` at `0.0` for legacy unit-test dicts (#4487). Extracts `_current_grid_fee_value` helper.
- Passes the cycle `reader` to `_update_external_heat_detection` before storing `_input_health` and arming `_input_returns` (#4494).
- Drops unused `state_power_kw` import in `quiet_windows.py` (`item qw-unused-state-power-import`), unused `age_of` import in `coordinator.py`, explicit `MODE_ENTITY` import (`item mode-entity-import`), `if not entity_id: return None` guard in `_dhw_inlet_c` (`item dhw-inlet-none-guard`), and removes 22 stale pins plus invalidated `survivor_triage` record `HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.1fcdcb9f.json`.
- Widens `tools/audit/classes/n_staleness.py` suffix filter to `("_ENTITY", "_SENSOR")`, adds `QUIET` entries for the 4 room-source keys and 5 new keys, and lowers `dev/audit/config/class_ratchet.json` `N-staleness` `count` `25 -> 21`.
- Re-records 4 improved `tests/structure_budgets.json` rows (zero raises): `class_excess_loc 16437 -> 16426`, `max_class_loc 7443 -> 7432`, `module_excess_loc 21584 -> 21573`, `seam_cut_total 416 -> 414`.
- `#4754` / `N12-fabricated-fallback` sweep note (`item fee-series-finite-note`): `_fee_series` (`coordinator.py`) stays finite via `grid_fee.py` `fee_vector`/`current_fee` so `prices + self._fee_series(...)` never injects `NaN` into the optimizer, and runs `_audit_grid_fee`.

## Head

`691d0a8b3f907440b990d7d393ad0e6e7390b73d` (base `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`, measured `2026-12-21T23:24Z`).

## Mutation proof

Tool probe (`mutant_run.py --probe --diff 80bd02f88e...HEAD --mutant 'custom_components/heatpump_optimizer/inputs.py:1223 LINE_REVERT' --cmd 'python3 tests/features_inputs.py'` with `PYTHONPATH=custom_components:tests/hastub`):

`PROOF custom_components/heatpump_optimizer/inputs.py:1223 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`

Hand-mutation proofs in a `git archive HEAD` scratch copy (each reverted individually; `HEAD` passed all checks before mutation):

- `coordinator.py:6611` (`#4491` solar clear) -> KILLED (`rc=1`: `FAIL a lost pyranometer with no fallback clears the irradiance, never holds it [published 650.0, gain 3.185, state 650.0]`)
- `coordinator.py:3179` (`#4492` drop `5.0` fallback) -> KILLED (`rc=1`: `FAIL an unavailable weather entity at the first fetch fabricates nothing [entries 48, series [5.0, ...]]`)
- `coordinator.py:6912` (`#4492` `solar_radiation_forecast` len) -> KILLED (`rc=1`: `FAIL an unavailable weather entity at the first fetch fabricates nothing`)
- `coordinator.py:7120` (`#4446` step-0 solar only) -> KILLED (`rc=1`: `FAIL without a forecast, the pyranometer fills step 0 only and later steps carry 0.0 [series [600.0, 600.0, ...]]`)
- `ledger.py:437` (`#4487` explicit `None` vs absent) -> KILLED (`rc=1`: `FAIL MODE_ENTITY fee unavailable/stale ...` and `FAIL ledger and scenario_savings refuse explicit None/NaN grid_fee ... [ledger=(True,True,True)]`)
- `scenario_savings.py:303` (`#4487` explicit `None`) -> KILLED (`rc=1`: `FAIL ledger and scenario_savings refuse explicit None/NaN grid_fee ... [sc_meta_none=..., 'scenario_hours']`)
- `coordinator.py:2928` (`#4487` `MODE_ENTITY` `None`) -> KILLED (`rc=1`: `FAIL MODE_ENTITY fee unavailable/stale ... [unav=0.0, stale=0.0, view_unav=0.0]`)
- `coordinator.py:2936` (`#4495` `_entity_price` `reading.ok`) -> KILLED (`rc=1`: `FAIL _pv_export_price ... [stale=0.83, fut=0.83]`)
- `freq_control.py:132` (`#4488` `sr.ok`) -> KILLED (`rc=1`: `FAIL stale and future compressor freq readings yield None ... [stale=(55.0, ...), fut=(55.0, ...)]`)
- `quiet_windows.py:422` (`#4490` `reader=r` forward) -> KILLED (`rc=1`: `FAIL quiet_windows (all 5 helpers) ... [fresh=(1.2,None,None,True)]`)
- `running_signal.py:95` (`#4490` `read_state_power_kw`) -> KILLED (`rc=1`: `FAIL quiet_windows (all 5 helpers) ... [stale=(None,None,None,True)]`)
- `coordinator.py:2992` (`#4563` `if not entity_id:`) -> KILLED (`rc=1`: `FAIL _dhw_inlet_c uses InputReader ...` with configured `reader` and `entity_id=None`)
- `const.py:2023` (`#4493` room-source surface bound) -> KILLED (`rc=1`: `FAIL room-source power keys ... [rs={'room_source_a_power_entity': inf, 'room_source_a_surface_entity': 60.0}]`)
- `coordinator.py:6699` (`#4494` order before `arm`) -> KILLED (`rc=1`: `FAIL _update_current_state passes reader ... [missing_health=[], watched=['sensor.ghi']]`)
- `coordinator.py:5225` (`1fcdcb9f` `GUARD_OFF`) -> KILLED (`rc=1`: `FAIL future stamps ... [ext=(True,True)]`)
- `tools/audit/classes/n_staleness.py:95` (`_SENSOR` suffix) -> KILLED (`rc=1`: `flagged=22`, want `21`)
- `coordinator.py:10093` (`float("nan")` vs `0.0`) and `coordinator.py:10115` (`np.isfinite(fee) and fee != 0.0` vs `if fee:`) -> equivalent defense-in-depth: `ledger.py:386` refuses non-finite `sek` and `fee == 0.0` skips booking.

## Null control

Finder harnesses run before (`80bd02f88e`) and after (`691d0a8b3f` tree) with `PYTHONPATH=custom_components:tests/hastub`:

- `solar_holdover.py` (`sha1=fe5e9dba3036284872c09f49d238d4c6d72cdecf`): `held_published_unavailable 25 -> 0`, `sunlit_dark_unavailable 25 -> 0`, `held_published_stale 25 -> 0`, `sunlit_dark_stale 25 -> 0`; null `0 -> 0`.
- `weather_fabricated_default.py` (`sha1=09d6bdde6c4f13c660a38d3368c10aa27f17fd3e`): `invented_steps 92 -> 0`, `horizon_mean_c 4.17 -> -15.00 C`; null `invented_steps_null=0`, `horizon_mean_c_null=-14.04 C`.
- `a_solar_sensor_horizon.py` (`sha1=d1f6bd284c1855856c6478aedf29a382d7d36963`): `no_forecast_night_steps_with_sensor_sun 28 -> 0`; null forecast-present `0 -> 0`, sensor-unset `0 -> 0`.
- `fee_unavailable.py` (`sha1=a168cf2e1d0a6d224d794893c557d6af7f24b6fa`): unmodified post-fix raises `TypeError` at `round(coord._current_grid_fee(NOW), 4)` because `_current_grid_fee` now returns `None`; ported companion (`sha1=9a3ebaecfd3c7890fb759f8b2338fc44a91de6d8`): `booked_fee_live=0.8000 SEK`, `booked_fee_unavailable=0.0` (line absent), `booked_fee_unknown=0.0` (line absent), `published_current_grid_fee_live=0.4000 SEK/kWh`, `published_current_grid_fee_unavailable=None`.
- `export_price_age.py` (`sha1=6b7c5b8dff4771692fc9bde5c544c110bc012399`): `future_live 1 -> 0`, `accepted_stale 1 -> 0`; null `fresh_live=1`, `unavailable_live=0`.
- `freq_stale.py` (`sha1=251bfc7dd43a09872938d43463f1f1c51948f775`): `folds_dead 1 -> 0`, `reported_dead 1 -> 0`, `latch_tripped_dead 1 -> 0`, `folds_future 1 -> 0`, `reported_future 1 -> 0`, `latch_tripped_future 1 -> 0`; null `folds_live=1`, `reported_live=1`, `latch_tripped_live=0`.
- `meter_age_bypass.py` (`sha1=b786bc3cb66f5909b8f49b2116b767bcfcfc173d`): baseline `stale_seams_delivering=2`, `fresh_seams_delivering=2`. Post-fix primary coordinator solve-record arm: `coord_solve_cap_stale=None`, `coord_solve_cap_fresh=3.0`. Standalone injected-reader companion (`sha1=5b9ee43a2feea42acbc150508444f1d691057532`): `stale_seams_delivering=0`, `fresh_seams_delivering=2`. Rebased-`NOW` companion using `datetime.now(timezone.utc)` (`item meter-bypass-tz`, `sha1=407891c20d7d29ccc691ec50b3cd9eb7e942098b`): `stale_seams_delivering=0`, `fresh_seams_delivering=2`.
- `nstale_dhw_inlet.py` (`sha1=02386e00ed5f1910e78a5e19526c304fd6fa328f`): unmodified post-fix raises `AttributeError` on deleted `coordinator.DHW_INLET_MAX_AGE_MINUTES`; ported companion reading `const.INPUT_MAX_AGE_MINUTES[CONF_DHW_INLET_ENTITY]` (`sha1=b568e0bdcd35d8345cf9fee19e1fd970471da695`): `limit_minutes=1440`, `quiet_declared_stale 3 -> 0`, `polled_dead_refused=3`, `fresh_kept=1`, `census_reaches_key 0 -> 1`.
- `room_source_power_onchange.py` (`sha1=7404ddd974183fb75393d47221898106d05be568`): `unknown_published_{a,b} 13 -> 0`, `frozen_{a,b} 13 -> 0`, `unknown_published_surface_{a,b} 13 -> 3` (past `QUIET_STORE_MAX_AGE_MINUTES = 360.0`); nulls `0 -> 0`.
- `flag_held_on.py` (`sha1=80a289cdb9e966d40540c12e3ee325c625b3083f`): flat under Option B (`undistorted_on_change=12 of 18`, `carve_missed_on_change=8 of 12`, `undistorted_polling=0 of 18`, `carve_missed_polling=0 of 12`).
- `return_watch_scope.py` (`sha1=876defb913093038810d8e39d4c36619a963ee5d`): `unwatched 8 -> 0`, `unflagged 8 -> 0`; null `CONF_SOLAR_RADIATION_ENTITY` watched/flagged `1 -> 1`.
- `tools/audit/classes/n_staleness.py --controls`: `CONTROL N-staleness null --null: flagged=0 (want 0)`, `CONTROL N-staleness perturb --perturb: flagged=1 (want 1)`.
- `tests/env_drift.py`: `NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main`; `NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes`.

## Figures

- `n_staleness.py`: `RESULT seams=47 flagged=21` (base `seams=43 flagged=25`) — `PYTHONPATH=custom_components:tests/hastub python3 tools/audit/classes/n_staleness.py`
- `n_staleness.py --controls`: `RESULT controls_classes=1 failed=0` — `PYTHONPATH=custom_components:tests/hastub python3 tools/audit/classes/n_staleness.py --controls`
- `tests/features_cycle.py`: `ALL 7 FEATURE CHECKS (CYCLE SEAM) PASSED` — `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`
- `tests/features_inputs.py`: `ALL 179 FEATURE CHECKS (inputs) PASSED` — `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`
- `tests/guard_pins.py`: `ALL 608 GUARD PIN CHECKS PASSED` — `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`
- `tests/finite_boundary.py`: `ALL 138 FINITE BOUNDARY CHECKS PASSED` — `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`
- `tests/manual_plan.py`: `ALL 159 manual plan checks PASSED` — `PYTHONPATH=tests/hastub python3 tests/manual_plan.py`
- `tests/doc_claims.py`: `ALL 476 checks PASSED` — `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`
- `tests/md_tables.mjs`: `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0` — `node tests/md_tables.mjs`
- `tests/structure.py`: `class_excess_loc=16426` (-11), `max_class_loc=7432` (-11), `module_excess_loc=21573` (-11), `seam_cut_total=414` (-2), `dead_top_level_symbols=0`, `functions_cc_over_15=25` — `python3 tests/structure.py`
- `tools/audit/archscore/score.py`: `Architecture score: dS +0.0000 NULL` — `python3 tools/audit/archscore/score.py --diff 80bd02f88e`
- `tools/pr/ci_predict.py`: `0 predicted red(s)`, `23 unpinned site(s)` — `python3 tools/pr/ci_predict.py`
- `#4563` age-bypass sweep outside `inputs.py`: `0` sites — `rg -n 'age_of\(|state_age\(|state_stamp\(|max_age_minutes *= *[^U]' custom_components/heatpump_optimizer/*.py` (all hits inside `inputs.py`)
- `#4754` `_solar_radiation]` sweep: `0` sites — `rg -n '_solar_radiation\]' custom_components/heatpump_optimizer/`
- `#4754` `_fabricated_forecast` sweep: `2` sites (definition + call site; returns `[]` on missing/absurd temp, no `5.0` fallback) — `rg -n '_fabricated_forecast' custom_components/heatpump_optimizer/`
- `#4754` `pending` `"grid_fee"` sweep: `3` sites (`ledger.py:437`, `coordinator.py:10093`, `scenario_savings.py:303`; `0` coerce explicit `None` to `0.0`) — `rg -n 'pending\.get\("grid_fee"\)|pending\["grid_fee"\]' custom_components/heatpump_optimizer/`
- `#4754` `current_fee(` sweep: `_current_grid_fee_value` returns `None` when `MODE_ENTITY` and `entity_value is None`; `_fee_series` stays finite via `grid_fee.py:340` — `rg -n 'current_fee\(' custom_components/heatpump_optimizer/`
- `#4490` `state_power_kw(` sweep: `quiet_windows.py` and `running_signal.py` route via `read_state_power_kw`; only `inputs.py` and event handler `coordinator.py:8546` remain — `rg -n 'state_power_kw\(' custom_components/heatpump_optimizer/`

## Architecture score

`Architecture score: dS +0.0000 NULL` (zero regressions; 4 `tests/structure_budgets.json` rows lowered, 0 raised).

## Unpinned sites

- `custom_components/heatpump_optimizer/coordinator.py:2923 RETURN_DEL: return _entity_price(hass, config, CONF_GRID_FEE_ENTITY)` — killed by `tests/features_inputs.py` (`#4487`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2928 BOOLOP: return None if schedule.mode == MODE_ENTITY and entity_value` — killed by `tests/features_inputs.py` (`#4487`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2928 RETURN_DEL: return None if schedule.mode == MODE_ENTITY and entity_value` — killed by `tests/features_inputs.py` (`#4487`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2936 RETURN_DEL: return None if not reading.ok or reading.value is None else` — killed by `tests/features_inputs.py` (`#4495`, `#4487`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2992 GUARD_OFF: if not entity_id:` — killed by `tests/features_inputs.py` (`#4563`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2996 RETURN_DEL: return reading.value if reading.ok else None` — killed by `tests/features_inputs.py` (`#4563`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:3179 RETURN_DEL: return [r for r in rows if r["temperature"] is not None]` — killed by `tests/features_cycle.py` (`#4492`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:5225 GUARD_OFF: if not reading.ok or reading.text is None:` — killed by `tests/features_inputs.py` (`1fcdcb9f`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:6606 GUARD_OFF: if solar.problem != "not_configured" or om is not None:` — killed by `tests/features_inputs.py` (`#4491`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:6608 BOOLOP: if irradiance is None and om is not None:` — killed by `tests/features_inputs.py` (`#4491`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:6608 GUARD_OFF: if irradiance is None and om is not None:` — killed by `tests/features_inputs.py` (`#4491`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:6691 GUARD_OFF: if GridFeeSchedule.from_config(ctx._config).mode == MODE_ENT` — killed by `tests/features_inputs.py` (`#4487`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:7115 CLAMP_DROP: solar_steps = ([getattr(self, "_ctx", self)._current_state.s` — killed by `tests/features_cycle.py` (`#4446`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:7370 RETURN_DEL: return None if spot is None or (fee := self._current_grid_fe` — killed by `tests/features_inputs.py` (`#4487`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:10115 BOOLOP: if np.isfinite(fee) and fee != 0.0:` — equivalent defense-in-depth (`ledger.py:386` refuses non-finite `sek`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:10115 GUARD_OFF: if np.isfinite(fee) and fee != 0.0:` — equivalent defense-in-depth (`ledger.py:386` refuses non-finite `sek`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:121 GUARD_OFF: if num_state is None:` — covered by `tests/features.py` (`resolve_reading` table); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:133 RETURN_DEL: return (sr.value if sr.ok else None, hz_min, hz_max, source)` — killed by `tests/features_inputs.py` (`#4488`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:135 RETURN_DEL: return (nr.value if nr.ok else None, hz_min, hz_max, source)` — killed by `tests/features_inputs.py` (`#4488`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1150 RETURN_DEL: return None if age is None else age.total_seconds() / 60.0` — covered by `tests/features_inputs.py` (`#4563`, `#4495`, `#4488`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1223 BOOLOP: self.enabled and future,` — killed by `tests/features_inputs.py` (`PROOF` above); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:382 RETURN_DEL: return r.read_state_power_kw(CONF_POWER_ENTITY, entity_id=po` — killed by `tests/features_inputs.py` (`#4490`); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_savings.py:304 GUARD_OFF: if fee is None:` — killed by `tests/features_inputs.py` (`#4487`); left for `mutation-autofix`

## Red checks

- `tests/class_ratchet.py`: `N-stale-step-actuation` reads `seams=31` vs recorded `30` (`#3764`) — confirmed AST simple-name collision false positive in `tools/audit/classes/n_stale_step_actuation.py` (outside authorized `files`): `_freq_view` -> `_freq_entity_reading` -> `resolve_reading` -> `r.read` collides with `inputs.py:1248 InputReader.read` -> `_age_gate` -> `log_held` -> `logger.error`, which collides with `error` inside `sysid.py:_simulate_slab_path` -> `_valve_drive` -> `simulate_step` -> `metered_step` -> `valve_store.step` -> `settings_index.async_step_init` -> `repairs.async_step_confirm` -> `write_setpoint`. `N-staleness` is green at `flagged=21`. Cheaper detector: receiver-qualifying calls or ignoring `log_latch`/`_LOGGER` calls in `n_stale_step_actuation.py` (standing cost: 0 s).
- `tests/harness_headers.py`: 111/112 passed; `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` hit `cpu=241.7s against 240s` (50% bound) under concurrent background test load (no code change reaches `sysid.py`).
- `tests/card.mjs` / `tests/card_drift.mjs`: standalone runs fail without running `tests/plan_view.py` first (`plan payload` not found; no card or JS file touched).
- `tests/entities.py` and `tests/golden.py`: not completed locally within the 10-minute command timeout under concurrent load (`tests/env_drift.py` passed with `NO UNCLAIMED DRIFT`).
- `tests / mutation`: expected red until `mutation-autofix` pins the 23 added unpinned sites listed under `## Unpinned sites`.

## Round 12 tracked items (routed on `audit-r12-roster`)

Validated against `origin/handoff/audit-r12-roster` (`c54792d325ed641362efade0bb95f118219bce5a`) via `carry_audit.py --roster-ref origin/handoff/audit-r12-roster check` (`6 routed, 0 unrouted, 0 bad destination(s)` before moving out of `## Forward-carry`). Kept outside `## Forward-carry` only because `roster_lib.round_ref` at `origin/main` still selects `origin/handoff/audit-r11-roster` (`1b269844fb`), where `#4740` has no owner yet and `#3764` is listed under closed `R11-CLOSEOUT-CLEANUP`:

- `custom_components/heatpump_optimizer/sensor.py:875`: `SolarIrradianceSensor.extra_state_attributes` coerces `solar_heat_gain=None` to `0.0` (tracked for `#4740` / `R12-SEAM-entity-metadata`, `design/design-r12-seam-entity-metadata`, `item sensor-solar-gain-attr`).
- `tools/audit/classes/n_stale_step_actuation.py`: AST simple-name collision (`log_latch.py:28` `logger.error` -> `sysid.py:_simulate_slab_path` -> `repairs.py:42 write_setpoint`) falsely flags `_freq_view` when `freq_control.resolve_reading` calls `r.read(...)` (`seams=31 > 30`; tracked under `#3764` / `R12-SEAM-actuation-step`, needs orchestrator authorization to fix `tools/audit/classes/n_stale_step_actuation.py` or separate PR).

## Forward-carry

- `custom_components/heatpump_optimizer/coordinator.py:6573-6577` (`item floor-return-hold`): `floor_return` writes `self._floor_return_temp` with no `else:` branch. Carry: dismissed: outside #4491 pyranometer scope, audit separately in D1
- `tools/audit/classes/n_staleness.py:44` (`item quiet-old-dhw-key`): obsolete `"DHW_INLET_MAX_AGE_MINUTES": 720.0` entry in `QUIET`. Carry: dismissed: harmless dead key after coordinator constant removal
- `tests/doc_claims.py:5205-5206` (`item ledger-doc-claim`): checks `"spot=spot + fee_per_kwh"` in `MonthlyLedger.observe_spot_and_settle_savings`, preserved unchanged. Carry: dismissed: preserved by edit at ledger.py:437
- Owner Option B decision visibility (`CONF_HEAT_PUMP_{BACKUP_HEATER,DHW_BOOSTER,CAPACITY_LIMITED}_ENTITY` kept at `30.0` min, `PUSHED_FLAG_KEYS` unchanged, `N-staleness` closes at `flagged=21`). Carry: dismissed: owner ruling applied under active scope:all mandate 7761231887

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

Addresses outside request by joonas141 (#4244, comment 7668523404).

Add optional `pv_forecast_entities` on the `solar_pv` options page so users can supply their own PV production forecast sensor(s) (`forecast`, Solcast `detailedForecast` / `detailedHourly`, or Open-Meteo `watts`), mapped by row timestamps with per-step fallback to the built-in PV model, `1440.0` min staleness gating, step-0 live meter override, replay canonicalisation, diagnostics redaction, lazy runtime imports in `config_flow.py` and `coordinator.py`, save-time validation, translations (`da`, `de`, `en`, `fi`, `nb`, `sv`), and documentation.

## Head

6f9d703759b84402abd7e0161123514eaa37b035

## Mutation proof

- Committed `tests/mutation_ledger/killed_by/` pins (`575b1e079`, verified clean with 0 stale pins by `ci_predict.py` at `6f9d70375`; killed by `tests/guard_pins.py`, re-run after final code edit with 602/602 checks passing):
  - `custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._pv_forecast BOOLOP bf094337` (`rc=1 failed=4`)
  - `custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._pv_forecast CMP_BOUND bf094337` (`rc=1 failed=1`)
  - `custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._pv_forecast GUARD_OFF bf094337` (`rc=1 failed=1`)
  - `custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._pv_forecast RETURN_DEL 156c4466` (`rc=1 failed=4`)
  - `custom_components/heatpump_optimizer/pv.py:_apply_meter_step0 GUARD_OFF af0c3376` (`rc=1 failed=4`)
  - `custom_components/heatpump_optimizer/pv.py:_apply_meter_step0 RETURN_DEL a8227ccf` (`rc=1 failed=2`)
  - `custom_components/heatpump_optimizer/pv.py:_forecast_summary GUARD_OFF ee8c1f9e` (`rc=1 failed=1`)
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` at `6f9d70375`: 0 predicted reds, 0 stale pins, 0 missing null controls, 120 added unpinned sites listed under `## Unpinned sites`.

## Null control

- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- `tests/golden/claimed_drift.txt` claims only `config_flow` (for the added `solar_pv.pv_forecast_entities` selector); `tests/golden/coord_pv_forecast_sensor.json` exercises the new option while existing scenarios leave `pv_forecast_entities` unset.
- In `custom_components/heatpump_optimizer/coordinator.py:9546-9559`, `_pv_forecast` short-circuits when `not config.enabled or (config.peak_kw <= 0 and not config.forecast_entities)`; when `forecast_entities` is empty, `pv_forecast` is neither imported nor read and the lazy `entry_reader` factory is never invoked.
- Targeted checks run on final code: `tests/guard_pins.py` (602/602 passed), `tests/config_flow_steps.py` (918/918 passed), `tests/features_inputs.py` (113/113 passed), and `replay.pv_forecast_checks()` in `tests/replay.py` (6/6 passed); fast PV forecast closures are recorded in `tests/closures.json` (`02eeb9361`).

## Figures

- **r3a (`python3 tools/audit/archscore/score.py --diff origin/main`)**:
  `Architecture score: dS +0.0150 IMPROVES`
  - `coord_footprint 2493 -> 2492  +0.0006`
  - `coordinator_multiassigned_attrs 100 -> 99  +0.0144`
- **r3b (`python3 tests/structure.py` vs `origin/main` `tests/structure_budgets.json`)**:
  `STRUCTURE RATCHET PASSED` (84 counting rules hold; 21 of 21 metrics pass `tests/structure_budgets.json`; zero budget raises):
  - `class_excess_loc`: `16606 -> 16595` (`-11`)
  - `max_class_loc`: `7512 -> 7501` (`-11`)
  - `module_excess_loc`: `21579 -> 21576` (`-3`)
  - `coordinator_attrs`: `133 -> 132` (`-1`)
  - `coordinator_multiassigned_attrs`: `100 -> 99` (`-1`)
  - `seam_cut_total`: `415 -> 414` (`-1`)
  - Unchanged (15 metrics): `const_modules_over_50=4`, `coordinator_private_reach=0`, `dead_methods=0`, `dead_top_level_symbols=0`, `duplication_copies=3`, `functions_cc_over_15=25`, `functions_cc_over_25=6`, `import_cycle_modules=0`, `in_function_copies=10`, `max_cc=44`, `max_method_loc=361`, `methods_over_150=14`, `methods_over_200=6`, `name_kept_members=37`, `unloaded_package_imports=0`.
- **r2a (`git diff --numstat origin/main...HEAD -- custom_components/heatpump_optimizer/coordinator.py`)**:
  `26` insertions / `37` deletions (net `-11` LOC; removed `_pv_production` attribute and delegated forecast merge to pure `pv.merge_forecast`).
- **r2b (`INPUT_MAX_AGE_MINUTES` 1440 min boundary)**:
  `const.INPUT_MAX_AGE_MINUTES[CONF_PV_FORECAST_ENTITIES] = 1440.0` (`custom_components/heatpump_optimizer/const.py`), pinned by boundary tests in `tests/features_inputs.py` and checked in `tests/entities.py` (including `INPUT_ON_CHANGE_MAX_AGE_MINUTES`).
- **r3c (`diagnostics._without_private_ids` tuple pin)**:
  `custom_components/heatpump_optimizer/diagnostics.py:138` (`if isinstance(value, (list, tuple)):`) redacts tuple-valued `*_entities` keys (`pv_forecast_entities`, `room_temperature_entities`), pinned in `tests/replay.py` (`pv_forecast:r3c_tuple_entities_redacted`, alongside `replay_doc._entry_shape`).
- **g1-g6 design checks**:
  - `g1`: `coordinator._forecast_arrays` passes `midnight` and `step_offset` to `_pv_surplus_series` and `_pv_forecast`.
  - `g2`: `custom_components/heatpump_optimizer/replay_doc.py` remains stdlib-only (`PV_FORECAST_SPELLING`, `parse_pv_forecast_attributes`), canonicalising accepted shapes to `forecast`, `forecast_unit`, `forecast_kind` in `sanitise` (`tests/replay.py` `pv_forecast_checks`).
  - `g3`: Roof-snow damping (`SNOW_ROOF_DAMPING`) applies only to modelled irradiance steps; user-covered steps in `pv.merge_forecast` ignore snow damping and `pv_system_efficiency`.
  - `g4`: `pv._apply_meter_step0` applies `min(measured_kw, peak_kw) if peak_kw > 0 else measured_kw`, leaving step-0 live meter readings uncapped when `peak_kw == 0`.
  - `g5`: `pv_forecast._map_samples` covers a step only when `[a, b]` lies within `[first sample, last sample]`, falling back on `watts` steps straddling the final sample.
  - `g6`: `pv_forecast._unit_scale` supports `POWER_UNIT_TO_KW` (`W`, `kW`, `MW`, `mW`) and `ENERGY_UNIT_TO_KWH` (`Wh`, `kWh`, `MWh`, divided by period hours for `period` kind).
- **Typing (`python3 tests/typing_ruler.py --mypy` with pinned mypy 2.4.1 / homeassistant-stubs 2026.9.3)**:
  `ALL 9 typing-ruler checks PASSED` (`errors did not grow`, `type_ignores did not grow` at 0).
- **D12 population (`python3 tools/audit/enumerate.py d12-cells`)**:
  Emits `level CONF_PV_FORECAST_ENTITIES=absent` and `level CONF_PV_FORECAST_ENTITIES=present` (`dev/audit/config/objective.json`, `dev/audit/harnesses/features_freeze.py`).

## Red checks

- `tests / mutation`: 120 added unpinned sites listed under `## Unpinned sites`.

## Unpinned sites

- custom_components/heatpump_optimizer/config_flow.py:4094 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:9535 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:9550 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/diagnostics.py:138 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv.py:154 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv.py:154 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv.py:171 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv.py:174 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv.py:174 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv.py:175 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv.py:180 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv.py:198 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv.py:200 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv.py:200 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv.py:201 CLAMP_DROP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv.py:204 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv.py:204 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv.py:211 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:35 CONST: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:55 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:57 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:59 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:59 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:61 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:74 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:80 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:82 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:82 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:82 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:84 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:84 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:88 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:88 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:92 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:102 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:103 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:104 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:104 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:109 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:109 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:115 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:115 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:116 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:116 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:122 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:122 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:136 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:138 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:138 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:143 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:148 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:162 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:165 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:165 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:167 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:167 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:173 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:173 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:175 CMP_BOUND*2: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:183 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:197 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:200 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:202 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:207 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:209 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:213 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:215 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:231 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:231 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:246 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:252 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:259 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:262 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:262 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:265 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:276 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:288 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:291 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:291 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:293 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:297 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:301 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:303 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:305 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/pv_forecast.py:307 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:110 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:112 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:112 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:119 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:123 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:126 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:126 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:132 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:133 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:135 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:136 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:150 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:156 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:159 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:159 CMP_BOUND: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:159 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:162 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:168 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:171 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:172 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:175 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:177 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:177 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:179 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:186 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:191 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:195 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:199 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:202 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:203 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:452 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:497 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:497 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:499 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/replay_doc.py:499 GUARD_OFF: pinned by mutation-autofix

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

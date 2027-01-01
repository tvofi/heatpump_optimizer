# Audit Round 13 — D17-s2-twin Report

- **Dimension**: D17 (Feature behaviour against documented effect)
- **Seat**: `D17-s2-twin` (scope `D17-s2`: `config-step` + `config-field`)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Model**: `neon-high`

## Exposure

Read `custom_components/heatpump_optimizer/strings.json`, `README.md`, `docs/configuration.md`, and `docs/setup.md` as the D17.M1/M2 documentation oracle (per `dev/governance/dimensions/D17.md`). Did not read earlier audit findings, registers, `probe/*` or `handoff/*` refs, or the paired finder directory (`dev/audit/rounds/round13/D17/s2/`).

## Coverage

Enumerators:
- `python3 -I tools/audit/enumerate.py d17-features --repo . --kind config-step` (22 lines)
- `python3 -I tools/audit/enumerate.py d17-features --repo . --kind config-field` (138 lines: 124 unique + 14 `user_sensors.* #2` section duplicates)

| Step | Universe | Examined | Not reached | Redispatched |
| --- | ---: | ---: | ---: | --- |
| D17.M1 | 160 | 160 | 0 | C6: `not_reached` (spans s1, s2, s3; D17-s2 completed 160/160 fresh from baseline) |
| D17.M2 | 160 | 160 | 0 | C7: `not_reached` (spans s1, s2, s3; D17-s2 built pre-code oracles for 160/160) |
| D17.M3 | 160 | 160 | 0 | C1/C2/C4: `not_reached` (`option` cells held by D17-s1); C3: `not_reached` (backup heater & DHW booster are D17-s1 `option` cells; `device_prefill.heat_pump_capacity_limited_entity` IS in D17-s2 and passed its multi-cycle arm); C5: `examined`; C8: `not_reached` (spans s1, s2, s3) |

## Findings

### D17-s2-71 (high, bug, `N-missing-unit-scale`) — `device_prefill` name match accepts W as kW and K as °C with fixed scale 1.0

- **Step**: `D17.M3`
- **Instrumented symbol**: `heatpump_optimizer.name_match:_FAMILIES`
- **Harness**: `dev/audit/rounds/round13/D17/s2-twin/f71_unit_scale.py`
- **Command**: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2-twin/f71_unit_scale.py`
- **Baseline result**: `wrong_unit_suggestions=4 count` (`cap_60W:heat_pump_max_power=17.1`, `dhw_set_55K:dhw_setpoint=55.0`, `dhw_min_45K:dhw_min_temperature=45.0`, `dhw_leg_60K:dhw_legionella_temperature=60.0`; `cap_14000W_infer=4000.0` silently dropped by `_prefill_fits`)
- **Perturbation**: Patch `name_match._FAMILIES` in memory to `{"temperature": frozenset({"c", "degc", "celsius"}), "frequency": frozenset({"hz"}), "power": frozenset({"kw"})}` -> `perturbed_wrong_unit_suggestions=0 count`, `cap_14000W_infer=None` (`to_zero`).
- **Metrics**: `thread_factor=1.000`, `load1=1.08`, `swapins=0`.
- **Files**: `name_match.py`, `device_prefill.py`, `modbus_prefill.py`.

### D17-s2-72 (medium, bug, `new`) — Fresh `quick_setup` persists wood tank probes when `wood_buffer_tank=False`, flipping stored answer back to `True`

- **Step**: `D17.M3`
- **Instrumented symbol**: `heatpump_optimizer.quick_setup:derive`
- **Harness**: `dev/audit/rounds/round13/D17/s2-twin/f72_wood_probe_leak.py`
- **Command**: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2-twin/f72_wood_probe_leak.py`
- **Baseline result**: `leaked_probe_keys=2 count`, `stored_wood_buffer_flipped=1 count`, `wood_furnace_inferred=True`.
- **Perturbation**: Patch `quick_setup.derive` in memory to omit `CONF_WOOD_TANK_TOP_ENTITY` and `CONF_WOOD_TANK_BOTTOM_ENTITY` when `answers["wood_buffer_tank"]` is `False` -> `perturbed_leaked_probe_keys=0 count`, `perturbed_stored_wood_buffer_flipped=0 count`, `wood_furnace_inferred=False` (`to_zero`).
- **Metrics**: `thread_factor=1.000`, `load1=1.08`, `swapins=0`.
- **Files**: `quick_setup.py`.

### D17-s2-73 (low, bug, `new`) — `async_step_dhw` refuses invalid `dhw_windows` and close `dhw_min_temperature` even when `dhw_enabled=False`

- **Step**: `D17.M3`
- **Instrumented symbol**: `heatpump_optimizer.config_flow:dhw_spec_problem`
- **Harness**: `dev/audit/rounds/round13/D17/s2-twin/f73_dhw_disabled_validation.py`
- **Command**: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2-twin/f73_dhw_disabled_validation.py`
- **Baseline result**: `disabled_dhw_refusals=2 count` (`invalid_dhw_windows`, `dhw_min_too_close`).
- **Perturbation**: Patch `config_flow.dhw_spec_problem` -> `None` and `config_flow._dhw_min_too_close` -> `False` -> `perturbed_disabled_dhw_refusals=0 count` (`to_zero`).
- **Metrics**: `thread_factor=1.000`, `load1=1.16`, `swapins=0`.
- **Files**: `config_flow.py`.

## Non-findings

- `m1_m2_inventory.py`: `m1_config_step_total=22`, `m1_config_field_total=138` (124 unique + 14 identical `user_sensors` section duplicates), `m1_missing_docs=0`, `m2_oracles_defined=160` (`thread_factor=1.000`, `load1=1.26`, `swapins=0`).
- `h1_config_flow.py`: `h1_steps_exercised=22`, `h1_fields_unique_exercised=124`, `h1_fields_section_dups_exercised=14`, `h1_checks_total=79`, `h1_checks_failed=3` (only D17-s2-72 and D17-s2-73; `thread_factor=1.000`, `load1=1.13`, `swapins=0`). Covers C5 restart arms across flow-only, entity-role, `user.*`, `reauth_confirm`, `device_prefill.*`, `user_sensors` (defrost/online/fault/switch/mode), `quick_setup`, `zone_groups`, and `scenario_savings`.
- `h2_plan_and_restart.py`: `h2_checks_total=55`, `h2_checks_failed=0` (`thread_factor=1.000`, `load1=1.07`, `swapins=0`). Covers all plan-observable `dhw.*`, `temperature.*`, `thermal.*`, `weather_sensitivity.*`, `zones.*`, `building_describe.*`, restart determinism (`8.551` vs `8.551`), and weekday vs weekend named state on `dhw.dhw_windows`.
- `h3_special_arms.py`: `h3_checks_total=25`, `h3_checks_failed=3` (D17-s2-71's two checks plus `device_prefill` storing `heat_pump_fault_text_entities=[]` which `EntryConfig` normalizes identically to absent; `thread_factor=1.000`, `load1=1.57`, `swapins=0`). Closes C3's D17-s2 member (`device_prefill.heat_pump_capacity_limited_entity`): `_cop_fold_blocked` and `_freq_fold_blocked` return `True` while on, `DrawRange` collects 0 vs 3 samples, and `_interval_space_power()` stays `2.0`. Also confirms `floor_return_temp_entity` 12 K rule + radiator exceptions + `setup_check.loop_level`, `fault_hold` 10-min hold, `fault_log` text & hex recording, `heat_pump_mode_entity`, `wood_tank` probe math, `quick_setup` Configure reset/clear, solar/Open-Meteo gating, `scenario_savings` live pricing, `zone_groups` replace/revert, and `off_restore` unload behavior.
- Known open `D17-s2-02`: did not reproduce on the `_fetch_weather_forecast` + `_update_current_state` + `_forecast_arrays` path (`sensor.outdoor=-15.0` reached `state.outdoor_temperature=-15.0` and `forecast_outdoor[:8]=[-15.0, -15.0, -15.0, -15.0, -11.16, -10.3, -9.47, -8.68]` against a 48-row `10.0 °C` forecast).

## Leads

- `D17-s1` | `custom_components/heatpump_optimizer/name_match.py:_FAMILIES`: options flow `modbus_prefill` shares `device_prefill.resolve_with_fallback` and `name_match._FAMILIES` (same unit-scale exposure as D17-s2-71).
- `D17-s1` | `custom_components/heatpump_optimizer/config_flow.py:_prefill_errors`: options prefill validation runs `dhw_spec_problem` and `_dhw_min_too_close` without checking `dhw_enabled`.

## Harnesses

- `dev/audit/rounds/round13/D17/s2-twin/m1_m2_inventory.py`
- `dev/audit/rounds/round13/D17/s2-twin/h1_config_flow.py`
- `dev/audit/rounds/round13/D17/s2-twin/h2_plan_and_restart.py`
- `dev/audit/rounds/round13/D17/s2-twin/h3_special_arms.py`
- `dev/audit/rounds/round13/D17/s2-twin/f71_unit_scale.py`
- `dev/audit/rounds/round13/D17/s2-twin/f72_wood_probe_leak.py`
- `dev/audit/rounds/round13/D17/s2-twin/f73_dhw_disabled_validation.py`

## Unfinished

None for `D17-s2` cells (`config-step` and `config-field`). Carried items `C1`, `C2`, `C4`, the option-only portion of `C3`, and the `s1`/`s3` portions of `C6`/`C7`/`C8` belong to other seats.

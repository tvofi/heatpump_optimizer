# Audit Round 13 — D8-s3-twin (`D8.M4`, `D8.M5`)

- Baseline SHA: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- Scope: `D8-s3` (`M4+M5` across `binary_sensor.py`, `button.py`, `climate.py`, `entity.py`, `sensor.py`, `switch.py`)
- Independent twin directory: `dev/audit/rounds/round13/D8/s3-twin/`
- Exposure: `none` (read-only export of baseline; no earlier round findings, paired seat files, issues, or PRs read)
- Unfinished: `none`

## Method & Coverage Closure

Enumerator: `python3 tools/audit/enumerate.py d8-cells` → `1152` facets (92 unique entities × 6 languages: `da`, `de`, `en`, `fi`, `nb`, `sv` across name, state, and attribute facets).

| Step | Enumerator | Universe | Examined | Not Reached | Redispatched |
|---|---|---|---|---|---|
| `D8.M4` | `python3 tools/audit/enumerate.py d8-cells` | 1152 | 1152 | `[]` | `C1: examined` |
| `D8.M5` | `python3 tools/audit/enumerate.py d8-cells` | 1152 | 1152 | `[]` | `C2: examined` |

Six standalone, deterministic, zero-network harnesses were executed against the pinned baseline using `PYTHONPATH=tests/hastub` (all 16 base/perturbation/null-control runs exited `0`, `thread_factor=1.000`, `swapins=0`):

1. `dev/audit/rounds/round13/D8/s3-twin/d8_s3_matrix.py` — 29 live coordinator cells (`6` `golden.coordinator_scenarios()` + `23` feature-toggle cells), 2-cycle refresh checks, `1152` `d8-cells` translation/placeholder/ENUM checks, non-finite/numpy/orjson serialization checks, HA-scoped `(platform, unique_id)` uniqueness, README census alignment, `--check-determinism`, and 4 perturbations.
2. `dev/audit/rounds/round13/D8/s3-twin/d8_s3_observed_cop.py` — `D8-s3-71`.
3. `dev/audit/rounds/round13/D8/s3-twin/d8_s3_ecl110_displace.py` — `D8-s3-72`.
4. `dev/audit/rounds/round13/D8/s3-twin/d8_s3_gap_advisor_zero.py` — `D8-s3-73`.
5. `dev/audit/rounds/round13/D8/s3-twin/d8_s3_raw_float.py` — `D8-s3-74`.
6. `dev/audit/rounds/round13/D8/s3-twin/d8_s3_card_gate.py` — `D8-s3-78`.

Counts are contention-immune; shared-VM load at run time ranged `load1=2.55..3.04` with `thread_factor=1.000` and `swapins=0`. No wall/CPU/RSS benchmark claims are made.

## Findings (`D8-s3-71` .. `D8-s3-79`)

### `D8-s3-71` (`D8.M4`, `P2`, `medium`, `bug`)
**`ObservedCOPSensor._modelled_cop` bypasses `effective_outdoor` and falls back to `5.0 °C`**
- Location: `custom_components/heatpump_optimizer/sensor.py:1781-1786`
- Base (`d8_s3_observed_cop.py`): `RESULT modelled_cop_mismatches=3 count` (`stale_no_fc:cur=None,obs=3.94`, `default_no_fc:cur=None,obs=3.32`, `default_vs_fc:cur=2.45,obs=3.32`).
- Perturbation `--perturb route_effective_outdoor`: `RESULT modelled_cop_mismatches=0 count` (`stale_no_fc:cur=None,obs=None`, `default_no_fc:cur=None,obs=None`, `default_vs_fc:cur=2.45,obs=2.45`).
- Sole reader of `outdoor_temperature` across the 6 D8 files outside `entity.effective_outdoor`.

### `D8-s3-72` (`D8.M4`, `P2`, `medium`, `bug`)
**`ECL110EffectiveDisplaceSensor` disagrees with `climate.py` on state-topic-only installs**
- Location: `custom_components/heatpump_optimizer/sensor.py:1455-1477`, `climate.py:237`, `entity.py:518-531`
- Base (`d8_s3_ecl110_displace.py`): `RESULT ecl110_effective_disagreements=2 count` (`before_msg:sensor_avail=True,sensor=0.0,climate=None`, `after_msg:sensor_avail=True,sensor=2.5,climate=None`).
- Perturbation `--perturb add_command_topic`: `RESULT ecl110_effective_disagreements=0 count` (`before_msg:sensor=0.0,climate=0.0`, `after_msg:sensor=2.5,climate=2.5`).
- `ECL110DisplaceSensor` (`sensor.py:1436`) shares `_input_slots = ECL110_TOPIC_SLOTS`.

### `D8-s3-73` (`D8.M4`, `new`, `medium`, `bug`)
**`SensorGapAdvisorSensor._gaps` coerces explicit `price_per_kw=0.0` to `45.0` via truthy `or`**
- Location: `custom_components/heatpump_optimizer/sensor.py:2974`
- Base (`d8_s3_gap_advisor_zero.py`): `RESULT gap_advisor_sek_per_month=26.25 currency_per_month` (`top_slot='house_power_entity'`).
- Perturbation `--perturb price_0001`: `RESULT gap_advisor_sek_per_month=0.00 currency_per_month` (`top_slot=None`).
- Null control `--null-control` (empty meter series at `price_per_kw=0.0`): `RESULT gap_advisor_sek_per_month=0.00 currency_per_month` (`top_slot=None`).

### `D8-s3-74` (`D8.M4`, `P1`, `medium`, `bug`)
**Raw `float()` casts and unguarded `horizon["outdoor"][i]` in `binary_sensor.py` and `entity.py`**
- Location: `custom_components/heatpump_optimizer/binary_sensor.py:189,212`, `entity.py:101,139`
- Base (`d8_s3_raw_float.py`): `RESULT raw_float_and_bounds_defects=6 count` (`mold_bool:is_on=True`, `mold_str:ValueError`, `mold_none:TypeError`, `mold_short_outdoor:IndexError`, `action_channels_bool_power:(True, False)`, `switched_on_bool_pnorm:True`).
- Perturbation `--perturb guard_casts`: `RESULT raw_float_and_bounds_defects=0 count` (all 6 clean).

### `D8-s3-75` (`D8.M4`, `P2`, `low`, `bug`)
**`DHWHeavyDaySensor.available` omits `has_hot_water(self.coordinator)` gate**
- Location: `custom_components/heatpump_optimizer/sensor.py:2607-2637`
- Base (`d8_s3_matrix.py --check-determinism`): `RESULT dhw_ungated_when_no_dhw=1 count` (`feat:finish_setup_now:DHWHeavyDaySensor available=True val=3.2`).
- Perturbation `--perturb dhw_heavy_gate`: `RESULT dhw_ungated_when_no_dhw=0 count`.
- Defense-in-depth note: `coordinator._dhw_view()` (`coordinator.py:5401-5402`) currently emits `{}` when `not params.dhw_enabled`; `tests/entities.py:6966` misses it because `_no_dhw` has empty `dhw_draw_stats`.

### `D8-s3-76` (`D8.M4`, `P2`, `medium`, `bug`)
**Enabled-by-default entities ship unavailable without `waiting_for` on minimal and duty installs**
- Location: `custom_components/heatpump_optimizer/sensor.py:705,968,2275,2306`, `climate.py:146`
- Base (`d8_s3_matrix.py --check-determinism`): `RESULT enabled_dead_no_marker=29 count` — `IndoorTempSensor`, `ThermalBatterySensor`, `ThermalBatteryEnergySensor`, and `HeatPumpOptimizerClimate` across `feat:finish_setup_now` and all 6 `golden.coordinator_scenarios()` (28 cells), plus `DutyStepSensor` on `feat:pump_duty_control` (1 cell).
- Perturbation `--perturb enabled_dead`: `RESULT enabled_dead_no_marker=0 count`.
- `tests/entities.py:15165` misses all 5 because `_honest_coordinator()` (`tests/entities.py:2809-2827`) hardcodes indoor, outdoor, and DHW and leaves `pump_duty_mode` off.

### `D8-s3-77` (`D8.M4`, `P2`, `low`, `bug`)
**9 opt-in entities stay statically disabled even when their feature or input is configured**
- Location: `custom_components/heatpump_optimizer/sensor.py:1735,2186,2230,2441,2487,2757,2791,3004`, `binary_sensor.py:297`
- Base (`d8_s3_matrix.py --check-determinism`): `RESULT opt_in_live_but_disabled=5 count` (`PVSurplusSensor`, `MonthlyPeakSensor`, `PowerHeadroomSensor`, `MeasuredPowerSensor`, `CompressorStartsSensor`) and `RESULT opt_in_waiting_but_disabled=4 count` (`WoodBurnAdvisorSensor`, `WoodCheaperBinarySensor`, `ContractComparisonSensor`, `FrequencyAdvisorSensor`).
- Perturbation `--perturb opt_in_gate`: `RESULT opt_in_live_but_disabled=0 count` and `RESULT opt_in_waiting_but_disabled=0 count` (note: unconditional `True` drives `enabled_dead_no_marker` from `29` to `221`, confirming dynamic gating is required).
- `tests/entities.py:15252-15257` holds 6 of these in `_INPUT_GATE_EXCEPTIONS` as pending ruling.

### `D8-s3-78` (`D8.M4`, `N-structure-blind`, `medium`, `bug`)
**`tests/entities.py` card-read gate misses `ADVISOR_SUFFIXES`, `HEALTH_WAITING`, and `statEntity(...)`**
- Location: `tests/entities.py:15344-15370` (contract comment in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:14950-14955`)
- Base (`d8_s3_card_gate.py`): `RESULT card_ids_seen=10 count`, `RESULT card_disabled_missed=3 count` (`sensor.heat_pump_optimizer_compressor_frequency_advisor`, `sensor.heat_pump_optimizer_valve_target_recommendation`, `sensor.heat_pump_optimizer_wood_burn_advisor`).
- Perturbation `--perturb include_runtime_tables`: `RESULT card_ids_seen=21 count`, `RESULT card_disabled_missed=0 count`.

### `D8-s3-79` (`D8.M5`, `new`, `medium`, `bug`)
**No `tests/*.py` script graduates the D8 entity matrix**
- Location: `tests/entities.py`, `tests/golden.py:880-881`
- Base (`d8_s3_matrix.py --check-determinism`): `RESULT graduation_gap=1 count`.
- Perturbation `--perturb graduation_check`: `RESULT graduation_gap=0 count`.

## Matrix Summary (`d8_s3_matrix.py --check-determinism`)

```
RESULT d8_cells_examined=1152 count
RESULT feature_cells=29 count
RESULT deterministic=1 bool
RESULT cycle2_stale=0 count
RESULT d8_cell_translation_gap=0 count
RESULT dhw_ungated_when_no_dhw=1 count
RESULT duplicate_identity=0 count
RESULT enabled_dead_no_marker=29 count
RESULT enum_or_type_or_serial=0 count
RESULT graduation_gap=1 count
RESULT opt_in_live_but_disabled=5 count
RESULT opt_in_waiting_but_disabled=4 count
RESULT readme_count_mismatch=0 count
RESULT readme_disabled_mismatch=0 count
RESULT role_default_leak=0 count
RESULT thread_factor=1.000 ratio
RESULT load1=2.67 load
RESULT swapins=0 count
```

## Non-Findings

- `d8-cells` translations (all `1152` facets across `da, de, en, fi, nb, sv`): `missing=0`, `empty=0`, `extra=0`, `placeholder_mismatch=0`, `enum_option_gap=0`.
- 2-cycle refresh, serialization (`orjson`, non-finite, numpy, enum), HA-scoped `(platform, unique_id)` uniqueness, and `finish_setup_now` role default-leak checks: all `0`.
- `README.md` entity census: `readme_all_count=84`, `actual_ord_count=84`, `actual_min_count=84`, `readme_dis_count=20`, `actual_ord_disabled_count=20`, `actual_min_disabled_count=28`, `readme_count_mismatch=0`, `readme_disabled_mismatch=0`.
- Currency update `coord.currency = "EUR"` propagated cleanly across 7 monetary sensors (`EUR`, `EUR/kWh`).
- `HeatPumpOptimizerClimate._attr_preset_modes = ['auto', 'comfort', 'economy', 'boost']` vs `strings.json` `['auto', 'economy']`: intentional per `climate.py:100-101` (`comfort` and `boost` use HA built-ins).

## Leads (Outside D8-s3 Scope; No Harness)

- `D6-s1` | `README.md` | `DHW Heavy Day Demand`: line 491 says available "once the first hot-water window has closed", whereas line 613 says "available after one draw occurrence" (`dhw_learning.py:768-772` folds open draw occurrences).
- `D4-s1` | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` | `ADVISOR_OPT_IN.frequency`: lines 14975-14976 check only `topoSlot(topo, "compressor_freq_sensor")`, missing installs configured with only `compressor_freq_entity`.

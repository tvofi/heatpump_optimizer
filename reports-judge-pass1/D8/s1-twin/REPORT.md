# Round 13 — D8-s1-twin Report

- **Dimension**: `D8` (Sensor verification and ordering)
- **Seat**: `D8-s1-twin` (scope `D8-s1`: steps `D8.M1`, `D8.M2`)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Exposure**: Worked solely from stripped baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Did not run `gh`, did not read GitHub or earlier audit findings, and did not inspect `dev/audit/rounds/round13/D8/s1/`. Checked `dev/audit/config/finding.schema.json`, `dev/audit/config/scopes.json`, and lines 1-800 of `dev/audit/config/bugclasses.json` for schema/class-id lookup only, plus `tests/golden/coord_minimal.json` and `tests/entities.py` references after running the matrix.

## Coverage

| Step | Enumerator | Universe | Examined | Not reached | Redispatched |
|---|---|---:|---:|---|---|
| `D8.M1` | `python3 tools/audit/enumerate.py d8-cells` | 1152 | 1152 | `[]` | C1 (`examined`), C2 (`examined`), C3 (`examined`), C4 (`examined`) |
| `D8.M2` | `python3 tools/audit/enumerate.py d8-cells` | 1152 | 1152 | `[]` | C5 (`examined`) |

Unfinished: none.

## Method

1. Ran `dev/audit/rounds/round13/D8/s1-twin/d8_matrix.py` across all 6 `tests/golden.py:coordinator_scenarios()` plus 6 feature-toggle scenarios (`dhw_with_probe`, `valve_storage`, `two_tank_combi_coil`, `ecl110`, `tuya_dhw_only`, `away_and_all`) covering DHW, two-zone, room list, upper slab, valve storage, two-tank/combi/coil, wood, ECL110, PV, capacity tariff, grid fee, Tuya mode, away, pump duty control, hybrid source, measured power/energy/frequency, mold guard, and debug collect.
2. Constructed every entity across all 6 platforms (`sensor`, `binary_sensor`, `climate`, `switch`, `button`, `datetime` — 92 unique `(platform, translation_key)` entity types) via `async_setup_entry`.
3. Executed pre-refresh (`data=None`), Cycle 1, Cycle 2 (changed inputs + 15 min clock step), and Cycle 3 (unavailable inputs).
4. Checked all 1152 `d8-cells` lines across `da`, `de`, `en`, `fi`, `nb`, `sv`, including C1 (`de datetime.away_return name`), C2 (`en datetime.away_return name`), and C3 (`sv datetime.away_return name`).
5. Executed dedicated real-pipeline oracle harnesses for `ObservedCOPSensor`, single-channel `boost.overlay` blocks, Tuya DHW-only mode (`select.hp_mode="DHW (Hot Water)"`), explicit zero capacity tariff price, `DHWScheduleSensor` under `dhw_blocked=True`, non-modulating `min_electrical_power` merged plan slots, and `house_heat_loss_scale=1.35` under flat weather and flat prices.

## Findings

### D8-s1-71 (`medium`, `P2`, `D8.M2`) — `ObservedCOPSensor._modelled_cop` bypasses `effective_outdoor`
- **File**: `custom_components/heatpump_optimizer/sensor.py:1785`
- **Harness**: `dev/audit/rounds/round13/D8/s1-twin/h71_observed_modelled_cop.py`
- **Measured**: With `reading_ok["outdoor_temperature"]=False` and `-5.0 °C` forecast, `ObservedCOPSensor.extra_state_attributes["modelled_cop"]` publishes `3.32` (at `5.0 °C` constructor default) while `CurrentCOPSensor` publishes `2.45` (`cop_gap_missing=0.87`). With stale `12.0 °C` reading it publishes `3.94` (`cop_gap_stale=1.49`). At `-15.0 °C` forecast, the gap grows to `1.75` (`cop_gap_perturbed=1.75`). Patching `_modelled_cop` to use `entity.effective_outdoor(data)` drives the gap to `0.00` (`cop_gap_fixed_patch=0.00`); null control with `reading_ok=True` at `-5.0 °C` yields `0.00`. Also present in all 6 `tests/golden/coord_*.json` fixtures.
- **load1 / thread_factor**: `2.28` / `1.000` (contention-immune COP value).

### D8-s1-72 (`medium`, `P2`, `D8.M2`) — `heat_pump_on` attribute reports `True` when a single-channel block zeroes all draw
- **Files**: `custom_components/heatpump_optimizer/sensor.py:958`, `custom_components/heatpump_optimizer/climate.py:235`
- **Harness**: `dev/audit/rounds/round13/D8/s1-twin/h72_blocked_heat_pump_on.py`
- **Measured**: Through `boost.overlay`, a single-channel block over the sole active channel (space-only + space block; DHW-only + DHW block) leaves `action["heat_pump_on"]=True` for the supply-switch actuator while zeroing all draw. Both `HeatPumpActionSensor` and `HeatPumpOptimizerClimate` report `idle` and `0.0 kW`, yet publish `extra_state_attributes["heat_pump_on"]=True` (`disagreeing_attrs=4` across 2 cases x 2 entities). Adding an unblocked `1.2 kW` DHW channel drops disagreements to `0` (`disagreeing_attrs_perturbed=0`); full block null control yields `0`.
- **load1 / thread_factor**: `2.28` / `1.000` (contention-immune count).

### D8-s1-73 (`medium`, `new`, `D8.M2`) — `SensorGapAdvisorSensor._gaps` replaces explicit `price_per_kw=0.0` with `45.0` SEK/kW
- **File**: `custom_components/heatpump_optimizer/sensor.py:2974`
- **Harness**: `dev/audit/rounds/round13/D8/s1-twin/h73_gap_advisor_zero_peak.py`
- **Measured**: With `peak_tariff_enabled=True` and `peak_tariff_price_per_kw=0.0` (allowed by `config_flow._money` and emitted verbatim by `tariff.billing_summary`), `peak.get("price_per_kw") or 45.0` evaluates `0.0` as falsy and substitutes `45.0`. `SensorGapAdvisorSensor.native_value` reports `39.38 SEK/month` (`top_slot=house_power_entity`), dropping to `0.88 SEK/month` when `price_per_kw` is raised to `1.0` (`ratio_zero_over_one=44.75`). Positive controls scale linearly (`2.0 -> 1.75`, `45.0 -> 39.38`).
- **load1 / thread_factor**: `2.26` / `1.000` (contention-immune deterministic value).

### D8-s1-74 (`low`, `P2`, `D8.M2`) — `DHWScheduleSensor` reports `"0 heating periods"` when `dhw_plan.slots` is empty
- **File**: `custom_components/heatpump_optimizer/sensor.py:1318-1319`
- **Harness**: `dev/audit/rounds/round13/D8/s1-twin/h74_dhw_schedule_zero_periods.py`
- **Measured**: When `select.hp_mode="Heating"` (`dhw_blocked=True`), `dhw_plan.slots` is `[]` and `DHWHeatingPlanSensor` publishes `"no heating planned"`, while `horizon["dhw_power"]` still has 96 zero rows so `DHWScheduleSensor` publishes `"0 heating periods"` (`mismatch_dhw_blocked=1`). Switching to `"Heating + DHW"` produces 7 slots and `"7 heating periods"` (`mismatch_perturbed_both=0`); null control with no horizon yields `"no schedule"` (`mismatch_null_no_horizon=0`).
- **load1 / thread_factor**: `2.24` / `1.000` (contention-immune count).

### D8-s1-75 (`medium`, `P2`, `D8.M2`) — `classify_space_steps` tags flat-price heating steps `cheap_price`, masking `later_floor`
- **Files**: `custom_components/heatpump_optimizer/optimizer.py:2252`, `custom_components/heatpump_optimizer/sensor.py`
- **Harness**: `dev/audit/rounds/round13/D8/s1-twin/h75_flat_price_cheap_reason.py`
- **Measured**: Under a flat 24 h price profile (`1.0` everywhere), `optimizer.py:2252` omits `< dearest` (unlike line 2249), so `46/47` active steps (`58/62` at `house_heat_loss_scale=1.35`) are labelled `cheap_price` and `PlanNarrativeSensor` reports `cheap_price`. Patching `classify_space_steps` in-process (via `_run_in_process`, `hook_hits=1`) to require `cheap_cut < dearest` yields `cheap_on_flat_patched=0` and reveals `narrative_on_flat_patched=later_floor`. Note: `preheat_weather` under flat weather is `0` at both `scale=1.0` and `1.35`.
- **load1 / thread_factor**: `2.16` / `1.000` (contention-immune count).

## Non-findings

- **All 1152 `d8-cells` across 6 languages**: `cells_universe=1152`, `cells_examined=1152`, `cell_violations=0` (non-empty trimmed strings, matching placeholders, matching built entity classes for all 92 types; includes C1/C2/C3 `de`/`en`/`sv datetime.away_return name`).
- **HA 2026.12.4 metadata, typing, serialisation, staleness, availability**: `d8_matrix.py` reported `matrix_violations=0` across 12 scenarios x 4 phases (pre-refresh, Cycle 1, Cycle 2, Cycle 3 unavailable).
- **Tuya DHW-only mode (`select.hp_mode="DHW (Hot Water)"`)**: All 12 operating-state and power outputs agreed with the plan draw oracle (`power=0.0`, `dhw_power=4.0`, `heat_pump_on=True`).
- **`house_heat_loss_scale=1.35` under flat weather**: `preheat_weather` count is `0` (`h75_flat_price_cheap_reason.py`).
- **Non-modulating pump (`on_off`, `min_electrical_power=2.0`)**: All merged `space_plan` and `dhw_plan` slot `avg_power_kw` values equal `energy_kwh/duration_hours` and sit in `[2.0, max_kw]`.
- **Dynamic currency, icons, vocab, no-DHW stats**: Currency switch `SEK -> EUR` updated all 11 currency-bearing sensors; `missing_icons=0`; `plan_narrative` strings match `narrative.TEMPLATES["en"]`; `model_status` `pump_{min,max}_power_{source,reason}` vocab matches `draw_range.py`; `dhw_draw_stats` is gated on `params.dhw_enabled`.

## Harnesses

- `dev/audit/rounds/round13/D8/s1-twin/d8_matrix.py`
- `dev/audit/rounds/round13/D8/s1-twin/h71_observed_modelled_cop.py`
- `dev/audit/rounds/round13/D8/s1-twin/h72_blocked_heat_pump_on.py`
- `dev/audit/rounds/round13/D8/s1-twin/h73_gap_advisor_zero_peak.py`
- `dev/audit/rounds/round13/D8/s1-twin/h74_dhw_schedule_zero_periods.py`
- `dev/audit/rounds/round13/D8/s1-twin/h75_flat_price_cheap_reason.py`

## Leads (outside D8-s1)

1. **`D1-s3`** — `custom_components/heatpump_optimizer/sensor.py` (`CurrentPowerSensor.extra_state_attributes`, `SolarIrradianceSensor.extra_state_attributes`, `SensorGapAdvisorSensor._gaps`, `PredictiveInsightSensor.native_value`), `binary_sensor.py` (`MoldFloorBreachBinarySensor._floor`): unguarded `round()`/`int()`/`float()`/`<` crash on corrupt `None`/`bool`/`str`/`NaN`/`inf` payloads (no live coordinator emitter observed).
2. **`D0-s1`** — `custom_components/heatpump_optimizer/dhw_planner.py`: under `compressor_modulation="modulating"`, `heat_pump_min_power=1.5`, `heat_pump_max_power=4.0`, real solve produced `dhw_power` steps `[0.9, 1.01]` kW below `1.5` kW.
3. **`D8-s2`** — `custom_components/heatpump_optimizer/sensor.py:957` (`HeatPumpActionSensor.extra_state_attributes`): `power_normalized` publishes `0.0` alongside `power_kw=4.0` during Tuya DHW-only full-power heating (space-only fraction).

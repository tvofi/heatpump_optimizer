# Round 13 Audit Report — D2-s2-twin (`D2.M2`)

- **Dimension / Scope / Step**: `D2` / `D2-s2` / `D2.M2` (COP and derates)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Enumerator**: `python3 tools/audit/enumerate.py d2-identities --cells | grep '^M2 '` (`39` lines)
- **Coverage**: `39 / 39` cells examined (`not_reached: []`, `unfinished: []`)
- **Redispatched carry**: `C1` (`examined` — full M2 universe executed from scratch)
- **Known open at baseline**: `D2-s3-06` (`tariff.py` `peak_cost`) is outside `D2.M2` and was not re-reported.
- **Files in scope**: `160` files via `check_scopes.py --seat D2-s2`.

## Findings Summary (8 total: 5 medium, 3 low)

| ID | Severity | Class | Symbol | Key Executed Measurement |
| --- | --- | --- | --- | --- |
| `D2-s2-71` | medium | `N-wrong-law` | `cop_law:map_cop` | Carnot-valid map hits `1.1736×` Carnot at `(-20, 45.5)` and `1.2631×` clamped at `(-25, 45.5)`; `cop_scale=1.6` lifts `0.65×` map to `1.0322×`; non-monotone map accepted |
| `D2-s2-72` | low | `P2` | `cop_law:priced` | `cop_map` returns `NaN` for `outdoor=NaN` and `flow=inf` (`2/2`), vs nameplate `1.0` (`0/2`) |
| `D2-s2-73` | medium | `P2` | `defrost:DefrostDerate.observe` | Single `NaN` `predicted_power_kw` passes `delivered_ratio` → `observe`, poisoning `factors[2][1]` permanently to `NaN` and turning scalar + batch COP `NaN` (`0 -> 2`) |
| `D2-s2-74` | medium | `P2` | `coordinator:_max_pump_rise` | Omits `flow_temp`/`marginal_cop`/taper: `1.6098×` at `55 °C / 7 °C` (direct DHW & throttled buffer), `1.8877×` at `65 °C` DHW; `ExternalHeatDetector` misses `103.46 °C/h` rise (`0 -> 1`) |
| `D2-s2-75` | medium | `P2` | `coordinator:_interval_space_power` | Resistive element split divides by unlifted `compute_cop`: `3.2857` vs `3.6406 kW` (`-0.3549 kW` elec / `-0.5430 kW` thermal at `1 kW` elem; `-1.2900 kW` elec at `3 kW` elem) |
| `D2-s2-76` | medium | `N-confounded-learner` | `thermal_learning:_fold_capacity` | Humid defrost derate (`0.7391`) baked into `capacity_envelope` caps healthy `6.0 kW` pump on dry `35% RH` forecast at `4.8818 kW` (`pl=0.0`, `-1.1182 kW`) / `4.4153 kW` (`pl=0.25`, `-1.5847 kW`) |
| `D2-s2-77` | low | `P2` | `quiet_windows:measured_ceiling_kw` | `compressor_freq_sensor` branch lacks `on_threshold_kw` standby check: `5 Hz` (`0.3 kW` equiv) returns `0.30 kW` → `silent_cap_kw = 3.60 kW` vs `None` on `power_entity` |
| `D2-s2-78` | low | `P2` | `flow_lift:FlowCurveBias.observe` | Rejects `80.0 °C` (`samples=0`) but accepts `-10.0 °C` (`samples=1, bias_k=-15.0 K`), erasing curve lift above `35 °C` (`COP -20 °C`: `1.1143 -> 1.1375`) |

## Verified Non-Findings

- **Nameplate monotonicity & Carnot band** (`m2_sweep.py`): `0` monotonicity violations and `0` Carnot violations across all 5 climates, 3 modes (`direct_no_curve`, `direct_curve`, `valved_carnot`), `cop_nominal` in `{2.5, 3.5, 4.5, 5.5, 6.0}`, `cop_scale` in `{0.5, 1.0, 1.6}` at default `cop_flow_reference_temp=35.0`, and flows `25..75 °C` (max `eta = 0.9348` at `summer_cool/valved_carnot/nom=6.0/s=1.6/t=22.0/ft=75.0`).
- **Scalar/batch COP parity**: `parity_max_diff = 0.000000000000` across valve, curve, charge offset, outlet cap, map, outdoor, and humidity (including `NaN`) when evaluated with `charging_outlet_c`.
- **Derates & unit intervals**: `derate_viols = 0`, `max_edge_jump = 0.00000013` across all `TEMP_EDGES`/`TEMP_CENTERS`/`FROST_BAND_*`, `pl_rt_errs = 0` (`< 1e-9`), `carnot_ratio_viols = 0`, `derated_parity_viols = 0`.
- **Baseline 15-cell `capacity-envelope` round-trip**: `capacity_rt_max_err = 0.000000 kW` across `5 climates × 3 modulations` when humidity matches fold conditions and `cop_scale` is unchanged.
- **`dhw_planner._plan_dhw_min_cost` combi `dhw_charge_below=0.5`**: `refill_premium` yields `headroom == 0` wherever `premium > 0` (`combi_hr_nonzero_at_prem = 0`), so `(1 - dhw_charge_below)` scales both objective and displacement slope uniformly (`lp_early_kwh = 0.2488`). Only `shortfall_price = 1000 * (max(|prices|) + 1)` remains unscaled.
- **`silent_mode.compose` on `on_off` pump**: keeps `3.6 kW` while `quiet_windows.compose` drops caps under `level_floor_kw`, but `config_flow._silent_floor_errors` blocks saving that combination through the UI (`{'silent_mode_power_fraction': 'silent_mode_under_floor'}`).

## `priced-inputs-surface` Classification (9 cells)

Across `space_setpoint_unit` in `{flow, indoor, return}` × `compressor_modulation` in `{auto, modulating, on_off}` (`flow_setpoint_driven` and `ceiling_probe_install` are `True` for all `flow` and `return` cells and `False` for all `indoor` cells):

| Input | Classification | Notes |
| --- | --- | --- |
| `cop_nominal`, `cop_reference_temp`, `cop_scale`, `cop_map` | modelled term | Nameplate or tabulated COP basis (`cop_law.priced`, `ThermalModel._cop_law`) |
| `defrost_derate`, `ambient_humidity` | modelled term | Bilinear frost derate (skipped when `cop_map.includes_defrost=True`) |
| `cop_flow_carnot`, `cop_flow_reference_temp` | modelled term / documented constant | Carnot lift gate; `cop_flow_reference_temp` fixed at `35.0 °C` |
| `flow_curve_cop`, `flow_curve_bias`, `flow_curve_indoor_target` | modelled term | Direct-plant weather curve lift + learned bias (`D2-s2-78`) |
| `charge_offset_space_k`, `charge_offset_dhw_k`, `pump_max_outlet_c` | modelled term | Store charging outlet temperature and taper ceiling (`D2-s2-74`) |
| `cop_partload_derate`, `min_electrical_power`, `max_electrical_power` | modelled term | Part-load COP curve (`delivered_heat_kw`, `power_for_heat_kw`; `D2-s2-75`) |
| `space_setpoint_unit`, `compressor_modulation` | out of scope (control surface) | Governs `flow_setpoint_driven` / `ceiling_probe_install` and `level_floor_kw`, not the priced COP formula directly |
| `flow_heat_c`, `flow_min_lift_k` | out of scope (arbiter mapping) | Used by flow-setpoint actuation rather than COP evaluation |

## Leads Outside `D2.M2`

1. **`D2-s1`** — `custom_components/heatpump_optimizer/thermal_model.py` (`ThermalModel.effective_heat_loss_coefficient`): `rain_intensity` jumps `0.0 -> 0.05` at `precipitation = 0.1 mm/h` instead of ramping continuously from `0.1` to `2.0 mm/h`.
2. **`unknown`** — `custom_components/heatpump_optimizer/pump_arbiter.py` (`sweep_band_k`) and `sysid.py:2823` (`ceiling_probe_install`): `flow_setpoint_driven` is `True` for `flow`/`return` + `on_off` without `space_setpoint_entity`; `_flow_command` checks `written['space_setpoint']` whereas `sweep_band_k` and `sysid` do not.
3. **`unknown`** — `custom_components/heatpump_optimizer/sensor.py` (`CurrentCOPSensor.native_value`, `ObservedCOPSensor._modelled_cop`): omits `flow_temp`, publishing unlifted COP beside `measured_cop` on throttling-valve installs.
4. **`unknown`** — `custom_components/heatpump_optimizer/coordinator.py` (line `5453`): publishes `defrost_derate` even when `cop_map.includes_defrost=True` disables it in `cop_law.priced`.

## Harnesses

All harnesses live in `dev/audit/rounds/round13/D2/s2-twin/` and run standalone from repository root with `PYTHONPATH=tests/hastub python3 <harness>`:

- `m2_sweep.py`
- `d2_s2_71_cop_map_carnot.py`
- `d2_s2_72_cop_map_nonfinite.py`
- `d2_s2_73_defrost_nan_poison.py`
- `d2_s2_74_max_pump_rise_lift.py`
- `d2_s2_75_interval_space_power_element.py`
- `d2_s2_76_capacity_envelope_defrost.py`
- `d2_s2_77_quiet_windows_hz_standby.py`
- `d2_s2_78_flow_curve_bias_lower_bound.py`

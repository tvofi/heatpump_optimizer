# Audit Round 13 — D2-s4-twin (`D2.M5` Estimators)

- **Seat**: `D2-s4-twin` (independent twin of `D2-s4`)
- **Dimension / Step**: `D2` / `D2.M5`
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Machine**: Linux x86_64, 4 vCPU, Python 3.14.7, numpy 2.5.5, scipy 1.18.1
- **Exposure**: none (`""`)
- **Coverage**: `python3 tools/audit/enumerate.py d2-identities --cells | grep '^M5 '` — **29 / 29 examined**, `not_reached: []`, `unfinished: []`.
- **Known open at baseline**: `D2-s3-06` (`tariff.py`, `peak_cost` sums the `k` smallest window excesses) is outside `D2.M5` estimators and was not re-reported.
- **Note on timings**: all wall/CPU/RSS numbers emitted by harnesses were taken on a shared container and are provisional.

## Findings (`D2-s4-71` .. `D2-s4-79`)

| ID | Severity | Class | File / Symbol | Key Executed Result | Perturbation Result |
| --- | --- | --- | --- | --- | --- |
| `D2-s4-71` | medium | `N-confounded-learner` | `sysid.py:_slab_ua_told_halfwidth` | `cop_bias_p20`: `admit=1`, `weight=0.5747`, `ua_err_pct=+17.21 %`, `hw_pct=4.14 %`, `told_hw_pct=1.55 %` (`m20`: `-17.20 %`, `weight=0.4048`) | `power_bias=1.0` -> `0.00 %` (`hw=5.11 %`) |
| `D2-s4-72` | medium | `new` | `sysid.py:_reading_noise_attenuation` | `quant_attenuation_clean=0.262500` -> `single_001_step=0.002570` (`drop_ratio=0.0098`, 102× collapse) | `np.median(steps)` -> `0.077740` (`drop_ratio=0.2962`) |
| `D2-s4-73` | medium | `N-confounded-learner` | `thermal_learning.py:ThermalLearning._fold_aperture` | Constant `-1.0 kW` surplus (zero solar slope): `n30_scale=0.5738` (`-42.62 %`), `white=-48.05 %`, `quantised_0.1C=-45.87 %`, `drifting=-45.34 %` | `SOLAR_APERTURE_MIN_SAMPLES=100` -> `n30_err=0.00 %` (`n120` still `0.7841`) |
| `D2-s4-74` | medium | `P2` | `fabric_learning.py:SENSOR_LEARNERS` | `swapped_count=0` for `heat_pump_return_temp_entity`, `flow_meter_entity`, `house_flow_meter_entity`, `valve_outlet_temp_entity`, `house_supply_temp_entity`, `power_entity`, `thermal_power_entity`, `solar_radiation_entity`; `emitter_retained=1`, `accuracy_retained=1` on every swap | Augmented `SENSOR_LEARNERS` -> `return/flow/thermal: 6`, `power: 7`, `solar: 2`, `emitter_retained=0`, `accuracy_retained=0` |
| `D2-s4-75` | medium | `new` | `dhw_learning.py:DhwProfileLearner.async_learn_dynamics` | `scenB_pending_before=1`, `pending_after=0`, `open_after=0`, `due_replayed=0` when closing interval is occupied-frozen (all 3 combi types; live on `external_station` & `internal_coil`) | Unfrozen closing interval -> `due_replayed=2` |
| `D2-s4-76` | low | `P2` | `dhw_learning.py:DhwProfileLearner.async_learn_dynamics` | Line 714 passes closing `previous_time` as `since` on `UnflaggedCharge` release (`scenC_since_is_closing_not_held=1`, `scenC2_frozen_open_admitted_kwh=0.3367`) | `since=fall.now - dt_h` -> `0.0000 kWh` |
| `D2-s4-77` | low | `P2` | `thermal_model.py:heat_loss_basis` / `thermal_learning.py:_load_folds` | `CONF_POWER_SOURCE="estimate"` without thermal entity reports `heat_loss_basis="metered"` (`HEAT_LOSS_BASES[1]`) and `emitter_metered_flag=1` despite `cop_estimated=1` | Clear `measured_power` on estimate -> `"commanded"`, `emitter_metered_flag=0` |
| `D2-s4-78` | low | `P1` | `dhw_learning.py:StandbyCooling.apply` / `comfort_learning.py:ComfortLearner.from_dict` | `violations=3`: `sb_nan=nan`, `cmf_from_nan=(nan, nan)`, `cmf_from_inf=(40.0, inf)` (defense-in-depth; `store_schema` guards JSON loads) | `math.isfinite` wrappers -> `violations=0` |
| `D2-s4-79` | medium | `N-staleness` | `draw_range.py:DrawRange._run_asked` | After `floor_kw` lifts `0.8 -> 1.6 kW`, `ask_evidence` stays `does_not_follow` through 276 consecutive exact pairs in `[1.6, 3.7]` kW (`post_lift_blocked_at_276=1`), recovering only at `+336` | Filter by `floor_in_force_kw` -> `follows` at `+50/+150/+276/+336`, `blocked_at_276=0` |

## Harnesses

All run from repo root with `PYTHONPATH=tests/hastub:custom_components` (and thread env pins set to `1` before importing numpy):

1. `dev/audit/rounds/round13/D2/s4-twin/m5_booked_vs_metered.py` (10 cells: 5 layouts × 2 emitters)
2. `dev/audit/rounds/round13/D2/s4-twin/m5_covariate_moved.py` (4 cells: `flow`, `indoor`, `outdoor`, `tank`)
3. `dev/audit/rounds/round13/D2/s4-twin/m5_cross_covariate.py` (3 cells: `white`, `quantised_0.1C`, `drifting`)
4. `dev/audit/rounds/round13/D2/s4-twin/m5_draw_range.py` (2 cells: `uncensored`, `censored_at_minimum_power`)
5. `dev/audit/rounds/round13/D2/s4-twin/m5_learner_clamps.py` (2 cells: `zero`, `on_clamp`)
6. `dev/audit/rounds/round13/D2/s4-twin/m5_power_source.py` (2 cells: `metered`, `pump_estimate`)
7. `dev/audit/rounds/round13/D2/s4-twin/m5_sysid_bias.py` (3 cells: `white`, `quantised_0.1C`, `drifting`)
8. `dev/audit/rounds/round13/D2/s4-twin/m5_tank_fall.py` (3 cells: `external_station`, `internal_coil`, `tank_in_tank`)

## Non-Findings (Checked and Held)

- `booked-against-metered`: `stored_diff_plan_kwh=0.0000` and `cal=1.0` on all 8 non-wood layout × emitter cells (`no_valve`, `single_tank_valve`, `slab_shunt`, `valve_upper_direct_slab` × `{floor, radiators}`).
- `two_tank_4way`: `stored_diff_plan_kwh=4.5623` (floor) / `5.6732` (radiators) reflects the documented exclusion of the wood tank trajectory in `optimizer._settlement_schedule` (`optimizer.py:927-929`).
- 24 h thermostat baseline converges across layouts (`27.57..28.75 kWh` floor, `23.18..23.47 kWh` radiators).
- `identify_slab` AR(1) drift gate refuses linear room-sensor drift (`rad_drift_m08`: `admit=0`, `hw=38.07 %`, flipping to `admit=1` when `_slab_drift_bias_halfwidth` is disabled); `slab_clean` admits at `ua_err_pct=0.00 %`, `hw=4.82 %`.
- `JointGainsMoments` gate (`192.0`) sits above `internal_gains_gate_open` (`house_loss_confidence(192)=0.9793 >= 0.9`).
- `CONF_POWER_SOURCE="estimate"` properly blocks `measured_cop`, `cop_baseline`, and `capacity_envelope` (`cop_observability=estimated_inputs`) while retaining `cop_scale` learning per ruling; heat+electric counters override estimated power (`cop_measured_space=1`).
- Zero-evidence and clamp/corrupt-load checks passed (`ok=1`) on `ThermalLearning` scalars/solar, `CurveLearner`, `EmitterLearner`, `FlowCurveBias`, `DefrostDerate`, `DrawStats`, `dhw_approach.Approach`, `Cusum`, `zone_learning.Split`, `MeasuredCop`, and `DrawRange`.
- `dhw_approach.km_median` matches documented right-censoring and tie rules (`km_unc=3.0`, `km_cen_hi=5.0`, `km_cen_all=4.0`, `km_tie=4.0`, `km_half_tail_cen=10.0`, `km_half_tail_pass=8.0`, `km_est_all_cen_unraised=0.0`).
- `ChargeSettle` dip starting heated and recovering inside the settle window (`scenA2`) books `0.0000 kWh` across all 3 combi constructions; `scenA` (`0.4396 kWh`) is the intended pre-charge draw ending on the first heated sample.

## Leads (Outside `D2.M5`)

1. `unknown` — `custom_components/heatpump_optimizer/thermal_model.py:store_as_two_tanks` (line 1233): uses `DEFAULT_COMBI_DHW_EFFECTIVENESS` (`0.85`, `internal_coil`) rather than `COMBI_TANK_PRESETS[kind].effectiveness` (`0.75` for `external_station`, `0.95` for `tank_in_tank`) when migrating unset effectiveness.
2. `D2-s3` — `custom_components/heatpump_optimizer/zone_solver.py:thermostat_demand_kw`: unvalved/direct-slab floor layouts (`no_valve`, `valve_upper_direct_slab`) saturate the thermostat baseline at `6.0 kW` for 3.5–4 h on a morning setback step (`32.607` vs `19.775 kWh` on a 12 h window ending after recovery; `28.75` vs `27.93 kWh` over 24 h).

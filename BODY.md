Unifies plant physical laws and shared helpers across simulation, pricing, validation, and entity code for Round 12 `R12-SEAM-plant-laws`.

Closes #4549
Closes #4648
Closes #4649
Closes #4650
Closes #4651
Closes #4652
Closes #4656
Closes #4693
Closes #4695
Closes #4706
Closes #4729
Closes #4769

Summary of changes:
- #4651 / #4656: apply the resistive COP floor (1.0 where COP >= 1.0) after part-load derating in `cop_law.derated_cop`, `thermal_model.delivered_heat_kw`, `dhw_heat_kw`, `dhw_planner`, and `heat_price.derated_cops`; evaluate two-leg part-load factors at combined compressor draw `space + dhw` in simulation and `heat_price`, updating P5/P6 checks in `tests/features_model.py` and `tests/wood_advisor.py`.
- #4706: route `coordinator._max_pump_rise`, `scenario_savings._thermostat_weight`, and `sysid.SystemIdentification.step` (via `HousePlant.delivered_heat`, populated by `HousePlant.of_params` at `coordinator.py:10801`) through `delivered_heat_kw` / `power_for_heat_kw`. Updated `_mpc_rise` `SimpleNamespace` stub in `tests/guard_pins.py` with `cop_partload_derate=0.0`.
- #4650: enforce configured `flow_heat_c` / `pump_max_outlet_c` supply ceiling on unvalved direct plants in scalar and batch steps via `valve_store.direct_flow_ceiling`, `direct_cap_heat`, and `direct_two_zone_cap`.
- #4652: reject COP map cells above Carnot COP in `cop_law._grid_refusal` and add `cop_map_above_carnot` in `strings.json` and all 6 translation files.
- #4649: bound combi store DHW draw debit by heat held above `min(inlet, ambient)` via `valve_store.combi_floor_draw_kw` and subdivide net combi draws (`exo_0 < 0`) across `n_sub` via `valve_store.combi_space_step` so emitters cannot double-draw below the floor while preserving bit-parity on charging combi steps.
- #4648: cap `apply_dhw_coil` wood-tank debit at heat held above `inlet` via `valve_store.dhw_coil_debit` and return excess to `draw_kw`.
- #4693: share `valve_store.buffer_loss_kw` and `valve_store.floor_weighted_room` across scalar, batch, and `valve_store` paths; pass `hour_of_day` into `_single_zone_rates`.
- #4695: share `wood_fuel._no_advice()` returning a fresh dict at all three exits of `night_advice`.
- #4549: share `battery._soc`, `entity.KeyedEntityMixin`, and `optimizer._capped_value`.
- #4729: add two-zone preset `upper_emitter=floor` mass checks killing `presets.py:264 GUARD_OFF`.
- Refactor/typing/architecture: move pure unledgered helpers (`declared_modulation`, `onto_band`, `project_space_against`, `flow_setpoint_for_level`, `upper_free_heat_kw`, `combi_space_step`, `direct_*`, `combi_floor_draw_kw`, `dhw_coil_debit`) into `valve_store.py` with explicit `X as X` re-exports in `thermal_model.py`, deduplicate batch state-array writes, and group parameters so `archscore` improves cleanly with 0 mypy errors.
- Mutation ledger: removed 28 stale `tests/mutation_ledger/` pin files whose old lines were replaced/moved by the changes above (`ci_predict.py` clean: 0 predicted reds).
- #4769: class roll-up `R12-N12-missing-physical-bound` has no enumerator in `tools/audit/classes/` or `dev/audit/config/class_ratchet.json`; closes per ADR-R12-029 on member fixes (#4650, #4652) and the physical-bound sweep under `## Figures`.

## Head

6203c7f3228eaff00cc02067d9283ff8c6447b35

## Mutation proof

Run via `tools/audit/seat/mutant_run.py --probe --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD` (model mutants against `env PYTHONPATH=tests/hastub python3 tests/features_model.py`; wood mutant against `env PYTHONPATH=tests/hastub python3 tests/wood_advisor.py`):

- `SURVIVED NULL`
- `KILLED 4695_no_advice`
- `PROOF 4648_coil_cap: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF 4649_combi_floor: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF 4649_combi_substep: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF 4650_direct_ceiling: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF 4651_resistive_floor: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF 4652_carnot_refusal: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF 4656_combined_partload: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF 4693_buffer_loss: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF 4706_max_pump_rise: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF 4706_thermostat_weight: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF 4706_sysid_step: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF 4729_presets_264: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (`ADVISORY 4729_presets_264 rule C: the mutant edits no line the diff added, so its kill pins a neighbour`)
- `PROOF 4549_battery_soc: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

## Null control

At base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`:
- `#4549`: `detect.py --repo .` reports `groups=3`, `seams=3137 instances=3`.
- `#4648`: `ec_energy.py --no-golden --coil-config` reports `V50/L500`: `max=1.583e-01 kWh`, `fix_dhw_overstatement=0.4550 K`; `V50/L1000`: `max=9.499e-01 kWh`, `fix_dhw_overstatement=2.7297 K`; `V500` null arms all `<= 1.889e-14 kWh`, `0.0000 K`.
- `#4649`: `mb_combi_floor.py` reports `combi_floor_violations=2702`, `combi_floor_min_margin=-162.1897 K`; separate tank null arm `separate_tank_floor_violations=0`, `separate_tank_floor_min_margin=0.0000 K`. Two-zone `vol=100L`, `T0=12.0`, `D=0.0` reaches `9.9420 C` at step 96 (`upper=9.8617 C`), which is the excluded seam (b).
- `#4650`: `mb_direct_ceiling.py` reports `direct_over_ceiling_total=1356` (`precip_snow` max `74.183C`, `everything_on` max `56.869C`, `peak_masked` max `58.181C`); valved null arm `valved_over_ceiling_total=0`.
- `#4651`: `m2_copcarnot_partload_floor.py` (`winter_cold`, of 288) reports `sim_dhw=15/29/56/184` and `pub_price=15/28/56/183` for `d=0.05/0.1/0.15/0.3` (min `0.976367`..`0.719428`); `d=0.0` null arm `0` (min `1.027754`); `sim_space=0` everywhere.
- `#4652`: `m2_copcarnot_map_admits.py` reports `map_typo_accepted=1`, `super_carnot_typo[winter_cold]=127`; documented map null arm `map_doc_accepted=1`, `super_carnot_doc=0` all 5 climates.
- `#4656`: companion probe on `heat_price` at `1.4 + 3.0 kW`, `derate=0.3`: solo draw differs from combined by `+0.6750` space / `+0.2100` dhw; `derate=0.0` null arm returns `3.0000`, `2.0000`.
- `#4706`: `M8-C_physics_money_agreement.py --repo .` reports `seams_heat_power=16`, `coordinator:_max_pump_rise=6`, `scenario_savings:_thermostat_weight=7`, `sysid:SystemIdentification.step=12`, `null_derate0=0`.
- `#4729`: `probe.py presets264` reports `base={'upper_floor_thermal_mass': 4.55}` vs `mutant={'upper_floor_thermal_mass': 1.4}`, `differs=1`.
- `tests/env_drift.py 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `NO UNCLAIMED DRIFT: 5 scenario(s) checked`, `NO STALE FIXTURE`.

## Figures

- `detect.py --repo .` (`#4549`): `groups=0`, `seams=3149 instances=0` (base `groups=3`, `instances=3`).
- `ec_energy.py --no-golden --coil-config` (`#4648`): `V50/L200=1.680e-14 kWh` (`0.0000 K`), `V50/L500=1.860e-14 kWh` (`0.0000 K`), `V50/L1000=2.206e-14 kWh` (`0.0000 K`), `V500/L200=1.677e-14 kWh`, `V500/L500=1.741e-14 kWh`, `V500/L1000=1.889e-14 kWh` (all `fix_dhw_overstatement=0.0000 K`).
- `mb_combi_floor.py` (`#4649`): `combi_floor_violations=76`, `combi_floor_min_margin=-0.1215 K`, `separate_tank_floor_violations=0`, `separate_tank_floor_min_margin=0.0000 K`. All single-zone cases have `0` violations (`min_store >= 10.0000 C`); remaining `76` violations (`9.8785–9.9892 C` at step 96) are the excluded two-zone radiator-cooling seam (b).
- `mb_direct_ceiling.py` (`#4650`): `direct_over_ceiling_total=0`, `valved_over_ceiling_total=0` (`precip_snow` max `49.990C`, `everything_on` max `48.749C`, `peak_masked` max `47.476C`).
- `m2_copcarnot_partload_floor.py` (`#4651`, `winter_cold`): `sim_dhw=0`, `pub_dhw=0`, `pub_price=0`, `sim_space=0` for `d` in `{0.0, 0.05, 0.1, 0.15, 0.3}`; min delivered COP `1.000000` for `d > 0` (`1.027754` for `d=0.0`). `shoulder` and `summer_cool` also all `0`.
- `m2_copcarnot_map_admits.py` (`#4652`): `map_typo_accepted=0`, `super_carnot_typo[*]=0` across all 5 climates (`eta_max` `0.3052–0.3291`), `map_doc_accepted=1`, `super_carnot_doc[*]=0` all 5 climates.
- `#4656` companion probe (`heat_price.space_heat_cops`/`dhw_heat_cops`, `1.4 + 3.0 kW`, `derate=0.3`): `space_cop_err=0.000000e+00`, `dhw_cop_err=0.000000e+00`; null `derate=0`: `3.0000`, `2.0000`.
- `M8-C_physics_money_agreement.py --repo . --list` (`#4706`): `seams_heat_power=13` (down from 16), `coordinator:_max_pump_rise=0`, `scenario_savings:_thermostat_weight=0`, `null_derate0=0`. Companion probe passing `house=HousePlant.of_params(p)` (matching `coordinator.py:10801`) over 6 outdoor temps x 3 powers: `max_err=0.000000e+00`, `disagreements=0`. Harness reports `sysid:SystemIdentification.step=12` because it omits `house`.
- `M8-C` `SEAM heat_power` disposition (13 sites): `thermal_model:power_for_heat_kw:2651` is the new inverse owner of `delivered_heat_kw`; `accuracy:heat_ask_kw:919`, `coordinator:_fold_capacity_envelope:9082`, `dhw_planner:_baseline_dhw_economics:464`, `flow_lift:observe_cop:382`, `flow_meter:cop_evidence:315`, `flow_meter:cop_evidence:316`, `optimizer:_wood_covered_share:1034`, `sysid:_begin_bounded:1661`, `sysid:_size_step_power:1975`, `sysid:_valve_drive:305`, `sysid:_size_step_power:2008`, `topology:outdoor_cop_miss_sek:1364` are pre-existing sites outside the three driven seams.
- `rg -n 'carnot_cop|MAP_COP_RANGE|direct_flow_ceiling|buffer_max_temp|dhw_hard_max_temp|WOOD_TANK_MAX_TEMP|combi_floor_draw_kw|dhw_coil_debit|floor = min\(' custom_components/heatpump_optimizer/` (`#4769` sweep): 81 references across the package; no enumerator exists for `N12-missing-physical-bound` in `tools/audit/classes/` or `dev/audit/config/class_ratchet.json` (closes per ADR-R12-029).
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `dS +2.9147 IMPROVES` (`duplication_copies 9 -> 7  +2.8741`, `literal_clone_copies 107 -> 104  +0.0406`, `shape_copies 29 -> 23`).
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `class_excess_loc=16437`, `module_excess_loc=21545`, `duplication_copies=3`, `in_function_copies=8`, `functions_cc_over_15=25`, `max_cc=44` (recorded improved budgets in `tests/structure_budgets.json`: `in_function_copies 10 -> 8`, `module_excess_loc 21584 -> 21545`).
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED` (`0` errors under mypy 2.4.1 / HA stubs 2026.9.3).
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 333 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/wood_advisor.py`: `ALL 29 wood-advisor checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 606 GUARD PIN CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 1041 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`.
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`: `ALL 29 FEATURE CHECKS (DHW SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`: `ALL 138 FINITE BOUNDARY CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/deployment_shape.py`: `ALL DEPLOYMENT SHAPE CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/edge.py`: `ALL EDGE CASES PASS`.
- `PYTHONPATH=tests/hastub python3 tests/validate.py`: `NO ISSUES`.
- `python3 tools/pr/ci_predict.py --base 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 --only <arm>` for `orphans`, `layout`, `privacy`, `wiring`, `under-scoped`, `inert-siblings`, `left-inert`, `no-recording`: all clean.

## Architecture score

`python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` reports `Architecture score: dS +2.9147 IMPROVES` (`duplication_copies 9 -> 7  +2.8741`, `literal_clone_copies 107 -> 104  +0.0406`, `shape_copies 29 -> 23`), with zero inadmissible regressions after grouping tuple arguments for `direct_two_zone_cap` and `combi_space_step` and renaming `_onto_band` to `onto_band`.

## Red checks

- `tests / mutation` at 6203c7f3228e: red by construction on the 109 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

## Unpinned sites

Added lines listed by `ci_predict.py` for `mutation-autofix` after the push.

- `custom_components/heatpump_optimizer/battery.py:39 CMP_BOUND: if usable_capacity_kwh <= 1e-9:`
- `custom_components/heatpump_optimizer/battery.py:39 GUARD_OFF: if usable_capacity_kwh <= 1e-9:`
- `custom_components/heatpump_optimizer/battery.py:41 CLAMP_DROP: return min(1.0, stored_kwh / usable_capacity_kwh)`
- `custom_components/heatpump_optimizer/battery.py:41 RETURN_DEL: return min(1.0, stored_kwh / usable_capacity_kwh)`
- `custom_components/heatpump_optimizer/battery.py:73 RETURN_DEL: return _soc(self.stored_kwh, self.usable_capacity_kwh)`
- `custom_components/heatpump_optimizer/coordinator.py:5153 CLAMP_DROP: thermal_kw = float(delivered_heat_kw(params, max(cop, 1.0),`
- `custom_components/heatpump_optimizer/cop_law.py:135 CMP_BOUND: return (supply_c + 273.15) / (supply_c - outdoor_c) if suppl`
- `custom_components/heatpump_optimizer/cop_law.py:135 RETURN_DEL: return (supply_c + 273.15) / (supply_c - outdoor_c) if suppl`
- `custom_components/heatpump_optimizer/cop_law.py:141 GUARD_OFF: if np.ndim(prod) == 0:`
- `custom_components/heatpump_optimizer/cop_law.py:142 CLAMP_DROP: return max(prod, 1.0) if cop >= 1.0 else prod`
- `custom_components/heatpump_optimizer/cop_law.py:142 CMP_BOUND: return max(prod, 1.0) if cop >= 1.0 else prod`
- `custom_components/heatpump_optimizer/cop_law.py:143 CLAMP_DROP: return np.where(np.asarray(cop) >= 1.0, np.maximum(prod, 1.0`
- `custom_components/heatpump_optimizer/cop_law.py:143 CMP_BOUND: return np.where(np.asarray(cop) >= 1.0, np.maximum(prod, 1.0`
- `custom_components/heatpump_optimizer/cop_law.py:143 RETURN_DEL: return np.where(np.asarray(cop) >= 1.0, np.maximum(prod, 1.0`
- `custom_components/heatpump_optimizer/cop_law.py:159 CMP_BOUND: if v > carnot_cop(s, o):`
- `custom_components/heatpump_optimizer/cop_law.py:159 GUARD_OFF: if v > carnot_cop(s, o):`
- `custom_components/heatpump_optimizer/dhw_planner.py:1453 CLAMP_DROP: energy_max = np.maximum(dhw_heat_kw(params, cop, cop_temps,`
- `custom_components/heatpump_optimizer/heat_price.py:87 RETURN_DEL: return [float(derated_cop(c, f)) for c, f in zip(cops, partl`
- `custom_components/heatpump_optimizer/heat_price.py:101 BOOLOP: both = own + max(0.0, finite_float(other[i], 0.0)) if own >`
- `custom_components/heatpump_optimizer/heat_price.py:101 CLAMP_DROP: both = own + max(0.0, finite_float(other[i], 0.0)) if own >`
- `custom_components/heatpump_optimizer/heat_price.py:101 CMP_BOUND*2: both = own + max(0.0, finite_float(other[i], 0.0)) if own >`
- `custom_components/heatpump_optimizer/heat_price.py:103 RETURN_DEL: return derated_cops(out, levels)`
- `custom_components/heatpump_optimizer/optimizer.py:2352 CLAMP_DROP: return min(value, cap) if cap is not None else value`
- `custom_components/heatpump_optimizer/optimizer.py:2352 RETURN_DEL: return min(value, cap) if cap is not None else value`
- `custom_components/heatpump_optimizer/scenario_savings.py:431 CLAMP_DROP*2: return min(p.max_electrical_power, max(0.0, power_for_heat_k`
- `custom_components/heatpump_optimizer/scenario_savings.py:431 RETURN_DEL: return min(p.max_electrical_power, max(0.0, power_for_heat_k`
- `custom_components/heatpump_optimizer/sysid.py:383 RETURN_DEL: return float(delivered_heat_kw(params, cop, electrical_power`
- `custom_components/heatpump_optimizer/sysid.py:2175 CLAMP_DROP: self.samples[-1].power_kw = house.delivered_heat(thermal_cop`
- `custom_components/heatpump_optimizer/thermal_model.py:1738 RETURN_DEL: return onto_band(np.asarray(power, dtype=float), float(p_min`
- `custom_components/heatpump_optimizer/thermal_model.py:2146 RETURN_DEL: return charge - combi_floor_draw_kw(store, temp, charge, dra`
- `custom_components/heatpump_optimizer/thermal_model.py:2162 CMP_BOUND: if partload_power_kw is not None and dhw_power_kw > 0.0 and`
- `custom_components/heatpump_optimizer/thermal_model.py:2162 GUARD_OFF: if partload_power_kw is not None and dhw_power_kw > 0.0 and`
- `custom_components/heatpump_optimizer/thermal_model.py:2166 RETURN_DEL: return float(dhw_heat_kw(p, cop, temp, hpc, power_kw=dhw_pow`
- `custom_components/heatpump_optimizer/thermal_model.py:2605 BOOLOP: if power_kw is not None and params.cop_partload_derate:`
- `custom_components/heatpump_optimizer/thermal_model.py:2605 GUARD_OFF: if power_kw is not None and params.cop_partload_derate:`
- `custom_components/heatpump_optimizer/thermal_model.py:2608 CLAMP_DROP: np.where(np.asarray(cop) >= 1.0, np.maximum(raw, power_kw),`
- `custom_components/heatpump_optimizer/thermal_model.py:2608 CMP_BOUND: np.where(np.asarray(cop) >= 1.0, np.maximum(raw, power_kw),`
- `custom_components/heatpump_optimizer/thermal_model.py:2609 CMP_BOUND*3: if np.ndim(raw) > 0 or np.ndim(cop) > 0 or np.ndim(power_kw)`
- `custom_components/heatpump_optimizer/thermal_model.py:2610 CLAMP_DROP: else (max(raw, power_kw) if cop >= 1.0 else raw)`
- `custom_components/heatpump_optimizer/thermal_model.py:2610 CMP_BOUND: else (max(raw, power_kw) if cop >= 1.0 else raw)`
- `custom_components/heatpump_optimizer/thermal_model.py:2612 CLAMP_DROP: return floored if cap is None else np.minimum(floored, cop *`
- `custom_components/heatpump_optimizer/thermal_model.py:2612 RETURN_DEL: return floored if cap is None else np.minimum(floored, cop *`
- `custom_components/heatpump_optimizer/thermal_model.py:2642 GUARD_OFF: if params.cop_partload_derate:`
- `custom_components/heatpump_optimizer/thermal_model.py:2646 RETURN_DEL: return cop_law.derated_cop(cop, pl) * electrical_power`
- `custom_components/heatpump_optimizer/thermal_model.py:2647 RETURN_DEL: return cop * electrical_power`
- `custom_components/heatpump_optimizer/thermal_model.py:2652 GUARD_OFF: if not params.cop_partload_derate:`
- `custom_components/heatpump_optimizer/thermal_model.py:2655 BOOLOP: if cop >= 1.0 and cop * float(partload_factor(params, power)`
- `custom_components/heatpump_optimizer/thermal_model.py:2655 CMP_BOUND*2: if cop >= 1.0 and cop * float(partload_factor(params, power)`
- `custom_components/heatpump_optimizer/thermal_model.py:2655 GUARD_OFF: if cop >= 1.0 and cop * float(partload_factor(params, power)`
- `custom_components/heatpump_optimizer/thermal_model.py:2657 RETURN_DEL: return power`
- `custom_components/heatpump_optimizer/thermal_model.py:2662 CMP_BOUND*2: return sp_kw + dw_kw if params.cop_partload_derate and sp_kw`
- `custom_components/heatpump_optimizer/thermal_model.py:2662 RETURN_DEL: return sp_kw + dw_kw if params.cop_partload_derate and sp_kw`
- `custom_components/heatpump_optimizer/thermal_model.py:3735 BOOLOP: if not throttled and measured_heat_kw is None:`
- `custom_components/heatpump_optimizer/thermal_model.py:3735 GUARD_OFF: if not throttled and measured_heat_kw is None:`
- `custom_components/heatpump_optimizer/thermal_model.py:3871 GUARD_OFF: if measured_heat_kw is None:`
- `custom_components/heatpump_optimizer/thermal_model.py:4581 GUARD_OFF: if not throttled:`
- `custom_components/heatpump_optimizer/thermal_model.py:4613 BOOLOP: if wood is not None and T_wood is not None:`
- `custom_components/heatpump_optimizer/thermal_model.py:4613 GUARD_OFF: if wood is not None and T_wood is not None:`
- `custom_components/heatpump_optimizer/valve_store.py:41 RETURN_DEL: return p.buffer_tank_heat_loss_coefficient * (tank_temp - p.`
- `custom_components/heatpump_optimizer/valve_store.py:47 RETURN_DEL: return upper * area_ratio + lower * (1.0 - area_ratio)`
- `custom_components/heatpump_optimizer/valve_store.py:52 CLAMP_DROP: return p.flow_heat_c if p.pump_max_outlet_c is None else min`
- `custom_components/heatpump_optimizer/valve_store.py:52 RETURN_DEL: return p.flow_heat_c if p.pump_max_outlet_c is None else min`
- `custom_components/heatpump_optimizer/valve_store.py:60 CMP_BOUND: hot = temp > ceiling - design_dt`
- `custom_components/heatpump_optimizer/valve_store.py:61 GUARD_OFF: if np.ndim(temp) == 0:`
- `custom_components/heatpump_optimizer/valve_store.py:62 GUARD_OFF: if not hot:`
- `custom_components/heatpump_optimizer/valve_store.py:64 CLAMP_DROP*2: factor = min(1.0, max(0.0, (ceiling - temp) / design_dt))`
- `custom_components/heatpump_optimizer/valve_store.py:65 CLAMP_DROP*2: cap = max(0.0, (ceiling - temp) * mass / max(dt_hours, 1e-6)`
- `custom_components/heatpump_optimizer/valve_store.py:66 CLAMP_DROP: return min(heat_kw * factor, cap)`
- `custom_components/heatpump_optimizer/valve_store.py:66 RETURN_DEL: return min(heat_kw * factor, cap)`
- `custom_components/heatpump_optimizer/valve_store.py:67 GUARD_OFF: if not np.any(hot):`
- `custom_components/heatpump_optimizer/valve_store.py:69 CLAMP_DROP: factor = np.clip((ceiling - temp) / design_dt, 0.0, 1.0)`
- `custom_components/heatpump_optimizer/valve_store.py:70 CLAMP_DROP*2: cap = np.maximum(0.0, (ceiling - temp) * mass / max(dt_hours`
- `custom_components/heatpump_optimizer/valve_store.py:71 CLAMP_DROP: return np.where(hot, np.minimum(heat_kw * factor, cap), heat`
- `custom_components/heatpump_optimizer/valve_store.py:71 RETURN_DEL: return np.where(hot, np.minimum(heat_kw * factor, cap), heat`
- `custom_components/heatpump_optimizer/valve_store.py:85 CMP_BOUND: hot_f = T_slab > ceiling - design_dt`
- `custom_components/heatpump_optimizer/valve_store.py:86 CMP_BOUND: hot_r = T_upper > ceiling - design_dt`
- `custom_components/heatpump_optimizer/valve_store.py:87 GUARD_OFF: if np.ndim(T_upper) == 0:`
- `custom_components/heatpump_optimizer/valve_store.py:88 BOOLOP: if not hot_f and not hot_r:`
- `custom_components/heatpump_optimizer/valve_store.py:88 GUARD_OFF: if not hot_f and not hot_r:`
- `custom_components/heatpump_optimizer/valve_store.py:90 GUARD_OFF: if hot_f:`
- `custom_components/heatpump_optimizer/valve_store.py:95 GUARD_OFF: if hot_r:`
- `custom_components/heatpump_optimizer/valve_store.py:98 RETURN_DEL: return q_rad, q_floor, q_rad + q_floor`
- `custom_components/heatpump_optimizer/valve_store.py:99 BOOLOP: if not np.any(hot_f) and not np.any(hot_r):`
- `custom_components/heatpump_optimizer/valve_store.py:99 GUARD_OFF: if not np.any(hot_f) and not np.any(hot_r):`
- `custom_components/heatpump_optimizer/valve_store.py:105 GUARD_OFF: if np.any(hot_r):`
- `custom_components/heatpump_optimizer/valve_store.py:108 RETURN_DEL: return q_rad, q_floor, q_rad + q_floor`
- `custom_components/heatpump_optimizer/valve_store.py:115 CMP_BOUND*2: if dt_hours is not None and dt_hours > 0.0 and store.capacit`
- `custom_components/heatpump_optimizer/valve_store.py:115 GUARD_OFF: if dt_hours is not None and dt_hours > 0.0 and store.capacit`
- `custom_components/heatpump_optimizer/valve_store.py:116 CLAMP_DROP: floor = min(store.inlet_c, store.ambient_c)`
- `custom_components/heatpump_optimizer/valve_store.py:117 CLAMP_DROP: held = max(0.0, temp - floor) * store.capacity_kwh_per_c / d`
- `custom_components/heatpump_optimizer/valve_store.py:119 CLAMP_DROP*2: return float(min(draw, max(0.0, charge - loss + held)))`
- `custom_components/heatpump_optimizer/valve_store.py:119 RETURN_DEL: return float(min(draw, max(0.0, charge - loss + held)))`
- `custom_components/heatpump_optimizer/valve_store.py:120 RETURN_DEL: return draw`
- `custom_components/heatpump_optimizer/valve_store.py:131 CMP_BOUND: if scale <= 0.0:`
- `custom_components/heatpump_optimizer/valve_store.py:131 GUARD_OFF: if scale <= 0.0:`
- `custom_components/heatpump_optimizer/valve_store.py:133 CLAMP_DROP*2: held = max(0.0, wood - inlet) * mass / max(dt_hours, 1e-6)`
- `custom_components/heatpump_optimizer/valve_store.py:135 CMP_BOUND: if debited > held:`
- `custom_components/heatpump_optimizer/valve_store.py:135 GUARD_OFF: if debited > held:`
- `custom_components/heatpump_optimizer/valve_store.py:137 CLAMP_DROP: return max(inlet, wood - debited * dt_hours / mass), 0.0`
- `custom_components/heatpump_optimizer/valve_store.py:137 RETURN_DEL: return max(inlet, wood - debited * dt_hours / mass), 0.0`
- `custom_components/heatpump_optimizer/valve_store.py:278 RETURN_DEL: return float(q_solar_u + q_int * area_ratio + (room_heat_kw[`
- `custom_components/heatpump_optimizer/valve_store.py:292 GUARD_OFF: if store is None:`
- `custom_components/heatpump_optimizer/valve_store.py:300 RETURN_DEL: return state, model._step_source_kw`
- `custom_components/heatpump_optimizer/valve_store.py:305 CMP_BOUND: n_sub = model._substeps_and_loss(wind, rain, dt_hours)[0] if`
- `custom_components/heatpump_optimizer/valve_store.py:306 GUARD_OFF: if n_sub == 1:`
- `custom_components/heatpump_optimizer/valve_store.py:314 RETURN_DEL: return state, model._step_source_kw`
- `custom_components/heatpump_optimizer/valve_store.py:330 RETURN_DEL: return state, source_sum / n_sub`
- `custom_components/heatpump_optimizer/wood_fuel.py:304 RETURN_DEL: return {"action": "none", "text": "", "when": None, "reason"`
- `custom_components/heatpump_optimizer/wood_fuel.py:342 RETURN_DEL: return _no_advice()`

One owner per physical law in the plant model (`R12-SEAM-plant-laws`), built to the approved note `design/R12-SEAM-plant-laws` 781b4e5dc1. Heat at a draw, its inverse, the part-load level, the supply ceiling, the combi and coil floors, the Carnot bound and three duplicated terms each have one spelling, read by the scalar steps, the batch, the planner, the published prices and the experiment.

- #4651, #4706, #4656: `cop_law.derated_cop` floors the derated COP at 1.0; `delivered_heat_kw` and `power_for_heat_per_cop_kw` are the forward law and its inverse everywhere, floored alike. The factor is read at the compressor's level: both walks pass it, and `WeatherSeries.dhw_power_kw` carries the hot-water draw into the space solve and into the buffer-cap repair, which inverts for one leg beside the other.
- #4706, the experiment: `HousePlant.pump` carries the band and derate, so the bookings, the sizer, the probe's top heat and the adoptability check use the delivered heat, and `_valve_drive` replays a booking as the draw that ran.
- #4650: an unvalved circuit takes at most `min(ua, C/dt) * (ceiling - T)`, the valved branch's law at the hottest flow. The excess comes off the pump's heat, the circuit and the balance, and is booked as refused.
- #4649: a combi's net draw is held at each stability sub-step, scalar and batch, to what the store has above min(inlet, ambient).
- #4648: a coil debit is held to the wood tank's heat above inlet, on the walk and in the planner's credit; the rest stays on the draw.
- #4652: a map cell above the Carnot COP is refused, with its own message in all six languages.
- #4693, #4549, #4695: `buffer_loss_kw`, `floor_weighted_room`, `_single_zone_rates`, `battery._soc`, `entity.KeyedHeatPumpOptimizerEntity` (the note's `KeyedEntity`, named so the round instruments that count the base's users keep counting it), `optimizer._capped_value`, `wood_fuel._no_advice`.
- #4729: production was right and unpinned; the check is added.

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

Behaviour per setup. In every row, with no derate and below every bound, the floats are main's.

| setup | what differs | cell |
|---|---|---|
| no hot water | ceiling if unvalved; floor and inverse with a derate | `4769 sweep`, hot water `none` |
| one zone, unvalved | slab held at the ceiling | `unvalved direct plant caps slab ... (two_zone=False)` |
| several zones, unvalved | upper floor and slab each held by their own share | the same check, `two_zone=True` |
| valved | ceiling not reached: the tank bounds the flow | `4769 sweep`, valve `manual` |
| combi tank | draw held at the floor; charge derated at both legs' level | `a combi's net draw is held at each stability sub-step`, one and two zones |
| separate tanks | two-leg steps derated at the combined level | `the space solve's simulations derate at space + hot water` |
| wood tank with coil | relief and debit bounded, plan and walk | `the planner's coil credit is the walk's own` |
| hybrid source | pump heat compared at the combined level | `D12 P5 DHW axis` and `tests/wood_advisor.py` |

A stored map that holds a super-Carnot cell falls back to the modelled curve, as any refused map does, until the cell is corrected.

## Head

05b5085eb52a281e640a1e34f9c81bbd6563d61f, base `origin/main` c2f41ca8ac4ee9382702b0d19c31ab8dfb575871, measured 2026-12-23T02:54:40Z.

## Mutation proof

`PROOF custom_components/heatpump_optimizer/scenario_savings.py:431 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

The added lines, mutated by hand, with the checks of `tests/features_model.py` that go red:

- `derated_cop` returns the bare product: `part-load derate floors delivered COP at 1.0 ...`, `power_for_heat_kw inverts delivered_heat_kw ...`, `the hot-water and top-up inverses undo the floored forward law ...`, 5 in all.
- `direct_excess_kw` returns 0: `unvalved direct plant caps slab and upper at flow_heat_c ...` on one and two zones, `the ceiling's excess is booked ...`, 6 in all.
- `combi_net_floored_kw` returns its input: `combi store draw stays at or above min(inlet, ambient) ...`, `a combi's net draw is held at each stability sub-step ...`, 6 in all.
- `dhw_coil_debit` returns no excess: `apply_dhw_coil caps debit ...`, `dhw_coil_debit: a tank at or under inlet gives nothing ...`.
- `_grid_refusal` without the Carnot test: `4769 sweep: a wood tank ... every COP reader at or under Carnot ...`.
- the level dropped from the combi charge, from the hot-water leg, and from the batch: one check each, `a combi store's hot-water charge beside space heat ...`, `part-load derate floors ...`, `the space solve's simulations derate at space + hot water ...`.
- `_valve_drive` back to `q / cop`: `a booked draw replays as itself behind a valve ...`. The step booking back to `P * cop`: `sysid books the step, sizes it and tops a probe ...`.
- the buffer-cap repair on the bare weather: `the buffer-cap repair replays and cuts at space + hot water ...`.
- `presets.derive`'s `upper_emitter == EMITTER_FLOOR` off: both `two-zone preset with upper_emitter=floor ...` checks.

## Null control

- An inert comment on `derated_cop`: every check green.
- Goldens: `tests/env_drift.py --all` reads no unclaimed drift and no stale fixture; no fixture is claimed and both claim files are main's.
- Derate 0: the harnesses' own null arms read 0 at both ends, and the round-trip, sizer and level checks carry derate 0 as a row.

## Figures

Finder harnesses, main then head. Each runs from a worktree root with the source at the named ref.

- `ec_energy.py --no-golden --coil-config` (`r12pre/find/D2-k1`, sha1 fa64859977): 50 L, 1000 L/day, one hour: residual 9.499e-01 to 1.895e-14 kWh, tank overstated 2.7297 to 0.0000 K. 500 L/day in half an hour: 1.583e-01 to 1.952e-14 kWh. The 500 L null arms are equal at both ends.
- `mb_combi_floor.py` (`r12pre/find/D2-k1`, sha1 17a0b5c68f): violations 2702 to 75, margin -162.1897 to -0.1222 K. The 75 are the seam the issue excludes: an unheated two-zone house below 10 C draws on the tank. At 100 L with no hot-water draw the store still reads 9.9420 C, and 9.9117 C with combi off, beside a zone or slab at 9.85 C or less.
- `mb_direct_ceiling.py` (`r12pre/find/D2-k1`, sha1 1233f58499): `direct_over_ceiling_total` 1356 to 0; `valved_over_ceiling_total` 0 at both ends.
- `m2_copcarnot_partload_floor.py` (`r12pre/find/D2-k2`, sha1 e123d4fba9): winter_cold at derate 0.15, `sim_dhw`, `pub_dhw` and `pub_price` 56, 56, 56 to 0, 0, 0, least delivered COP 0.873591 to 1.000000; at derate 0, 0 and 1.027754 at both ends.
- `m2_copcarnot_map_admits.py` (`r12pre/find/D2-k2`, sha1 0cee4bf5f0): `map_typo_accepted` 1 to 0, `super_carnot_typo[winter_cold]` 127 to 0; `map_doc_accepted` 1 at both ends.
- `m2_priced_bothstep.py --partload 0.3` (`r12pre/find/D2-k2`, sha1 ff856d68ad): `both_partload_overstate` 0.0719 to 0.0819 on main, 0.0000 at head, where the plans it solves no longer hold a two-leg step at that derate. It computes its ratio from the schedule, not from the booking, so it cannot show the booking: the `part-load derate floors ...` and `the space solve's simulations ...` checks do, on a fixed two-leg schedule.
- `M8-C_physics_money_agreement.py --repo .` (`r12pre/find/D7-k3`, sha1 ea09d11362): `_max_pump_rise` 6 to 0, `_thermostat_weight` 7 to 0, `SystemIdentification.step` 12 at both ends, total 25 to 12; the derate 0 null 0 at both ends. It calls `step` with no `house`, so its 12 read the bare product by design; `sysid books the step ...` and `a booked draw replays as itself ...` cover that seam.
- the `N-duplicated-rule` whole-body census (`r12pre/find/D14-k1`, sha1 a6d183f22e): instances 3 to 0.
- `probe.py presets264` (`r12pre/find/D3-k3`, sha1 727ed58f19): flat at both ends, since production is unchanged; the check it asked for is added.

Sweep for #4769: the `4769 sweep` checks in `tests/features_model.py` drive 144 store cells (one and two zones, valve or none, no, separate or combi hot water, 35 and 55 C heating flow, full power and a 60 kW tap), a wood tank with its coil, and 360 COP cells against Carnot. Over the bound at main: 40 store cells (32 unvalved ceilings, 8 combi floors) and 14 COP cells. At head: 0 and 0. The class has no `class_ratchet.json` entry; this census is its enumerator.

Census of the inverses: `every production call of a power inverse carries the COP that floors it` reads the package's tree and refuses a call without one.

- Scoped prepr at the head: `PRE-PR: 05b5085eb52a281e640a1e34f9c81bbd6563d61f 0000000000000000000 rc=0`, code and closure steps skipped as ruled.
- Suites the scope names, each at the head or at a parent whose later delta does not reach it, all rc 0: `features.py` and `features_plan.py` at 6a77b6e16c, `entities.py` at fa60606dec, `env_drift.py --all` (57 scenarios, no drift) at 6a77b6e16c, and `features_model.py`, `guard_pins.py`, `optimality.py`, `finite_boundary.py`, `features_surface.py`, `backtest.py`, `typing_ruler.py` and the smaller lanes. `harness_headers.py` read two reds: one was this branch's class name, repaired, with both `qs_rules.py` instruments back at main's figures; the other is a CPU bound on a loaded box (255 s against 240 s). `stress.py` and the card lanes are left to CI.
- `python3 tests/structure.py`: ratchet passed; `class_excess_loc`, `max_class_loc` and `in_function_copies` recorded lower, no budget raised.
- `python3 tools/audit/archscore/score.py --diff c2f41ca8ac4ee9382702b0d19c31ab8dfb575871`: the score line below.

## Architecture score

Architecture score: dS +1.3976 IMPROVES (`duplication_copies` 9 to 8, `literal_clone_copies` 107 to 104)

Alternatives and why each lost are in the design note. The prototype's move of compressor-level functions into `valve_store.py` is undone; the lines are paid by reducing `flow_setpoint_for_level` to its guards and folding `simulate_step`'s four dispatches into one.

## Unpinned sites

Left for `mutation-autofix` to record. Each was driven on its own; the script named takes the mutant from green to red. Two equivalence triages main carries (`_plan_dhw_min_cost` CLAMP_DROP, `_pump_unreachable` CMP_BOUND) are re-keyed to their edited lines.

- `custom_components/heatpump_optimizer/battery.py:39 CMP_BOUND: if usable_capacity_kwh <= 1e-9:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/battery.py:39 GUARD_OFF: if usable_capacity_kwh <= 1e-9:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/battery.py:41 CLAMP_DROP: return min(1.0, stored_kwh / usable_capacity_kwh)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/battery.py:41 RETURN_DEL: return min(1.0, stored_kwh / usable_capacity_kwh)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/battery.py:73 RETURN_DEL: return _soc(self.stored_kwh, self.usable_capacity_kwh)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/battery.py:392 CLAMP_DROP: charge_heat_per_cop_kw=heat_per_cop_kw(params, params.max_electrical_power, max(cop, 0.1)),` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/coordinator.py:5143 CLAMP_DROP: thermal_kw = float(delivered_heat_kw(params, max(cop, 1.0), params.max_electrical_power))` -- killed by `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/coordinator.py:9098 CLAMP_DROP: cap_i = float(np.clip(power_for_heat_kw(model.params, cop_i, float(entry[0])), floor, p_max))` -- killed by `tests/features.py` on the line this one replaces (main's record), not driven here
- `custom_components/heatpump_optimizer/cop_law.py:135 CMP_BOUND: return (supply_c + 273.15) / (supply_c - outdoor_c) if supply_c > outdoor_c else math.inf` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:135 RETURN_DEL: return (supply_c + 273.15) / (supply_c - outdoor_c) if supply_c > outdoor_c else math.inf` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:141 CLAMP_DROP: return np.where(np.asarray(cop) >= 1.0, np.maximum(prod, 1.0), prod)[()]` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:141 CMP_BOUND: return np.where(np.asarray(cop) >= 1.0, np.maximum(prod, 1.0), prod)[()]` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:141 RETURN_DEL: return np.where(np.asarray(cop) >= 1.0, np.maximum(prod, 1.0), prod)[()]` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:147 CLAMP_DROP: return np.where(np.asarray(cop) >= 1.0, np.maximum(factor, 1.0 / cop), factor)[()]` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:147 CMP_BOUND: return np.where(np.asarray(cop) >= 1.0, np.maximum(factor, 1.0 / cop), factor)[()]` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:147 RETURN_DEL: return np.where(np.asarray(cop) >= 1.0, np.maximum(factor, 1.0 / cop), factor)[()]` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:163 CMP_BOUND: if v > carnot_cop(s, o):` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/cop_law.py:163 GUARD_OFF: if v > carnot_cop(s, o):` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/dhw_charges.py:189 RETURN_DEL: return dhw_power_kw(self.params, temp, np.where(fills, share, 0.0) * full, cop), fills` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/heat_price.py:86 RETURN_DEL: return [float(derated_cop(c, f)) for c, f in zip(cops, partload, strict=False)] + cops[len(partload)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/heat_price.py:100 BOOLOP: both = own + finite_float(other[i], 0.0) if own > 0.0 and i < len(other) else own` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/heat_price.py:100 CMP_BOUND*2: both = own + finite_float(other[i], 0.0) if own > 0.0 and i < len(other) else own` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/heat_price.py:102 RETURN_DEL: return derated_cops(out, levels)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:1172 RETURN_DEL: return bool(power_for_heat_kw(p, cop, made_kw) > p.max_electrical_power)` -- killed by `tests/features.py` on the line this one replaces (main's record), not driven here
- `custom_components/heatpump_optimizer/optimizer.py:1343 CLAMP_DROP: need += max(0.0, buffer_loss_kw(p, state.buffer_tank_temperature))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:1972 BOOLOP: if buffer_exo_kw is None and dhw_power_kw is None:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:1972 GUARD_OFF: if buffer_exo_kw is None and dhw_power_kw is None:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:1974 RETURN_DEL: return replace(weather, buffer_exo_kw=buffer_exo_kw, dhw_power_kw=dhw_power_kw)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:1992 RETURN_DEL: return combi_dhw_net_series(model, temps, schedule, draw_rates, h.outdoor_temps, h.humidity, dt_hour` -- killed by `tests/features.py` on the line this one replaces (main's record), not driven here
- `custom_components/heatpump_optimizer/optimizer.py:2355 CLAMP_DROP: return min(value, cap) if cap is not None else value` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:2355 RETURN_DEL: return min(value, cap) if cap is not None else value` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:3627 RETURN_DEL: return lambda heat_per_cop, heat: refill_power_kwh(params, heat_per_cop, hours, heat)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:3636 RETURN_DEL: return heat_per_cop if law is None else law(heat_per_cop, heat)` -- killed by `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/optimizer.py:3703 CLAMP_DROP*2: bought = deficit / max(cop_end, 1e-6) + buffer_deficit / max(cop_buffer, 1e-6)` -- killed by `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/optimizer.py:3704 RETURN_DEL: return refill_price * (bought if refill is None else refill(bought, deficit + buffer_deficit))` -- killed by `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/optimizer.py:3707 CLAMP_DROP: return refill_price * refill(deficit / max(cop_end, 1e-6), deficit)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:6321 CLAMP_DROP: return heat - q_house - max(0.0, float(buffer_loss_kw(p, temp)))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/optimizer.py:6321 RETURN_DEL: return heat - q_house - max(0.0, float(buffer_loss_kw(p, temp)))` -- killed by `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/optimizer.py:6524 CLAMP_DROP: power = min(power_for_heat_kw(p, cop, required_thermal), p.max_electrical_power)` -- killed by `tests/features.py` on the line this one replaces (main's record), not driven here
- `custom_components/heatpump_optimizer/scenario_savings.py:431 CLAMP_DROP*2: return min(p.max_electrical_power, max(0.0, power_for_heat_kw(p, cop_h, demand_th)))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/scenario_savings.py:431 RETURN_DEL: return min(p.max_electrical_power, max(0.0, power_for_heat_kw(p, cop_h, demand_th)))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/sysid.py:386 RETURN_DEL: return cop * power_kw if self.pump is None else float(delivered_heat_kw(self.pump, cop, power_kw))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/sysid.py:390 RETURN_DEL: return heat_kw / cop if self.pump is None else power_for_heat_kw(self.pump, cop, heat_kw)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/sysid.py:2073 CLAMP_DROP: unadoptable = self._unadoptable(house.delivered_heat(max(cop, 0.1), sized), outdoor_temp)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/sysid.py:2170 CLAMP_DROP: self.samples[-1].power_kw = house.delivered_heat(thermal_cop, max(plan_power_kw, 0.0))` -- killed by `tests/guard_pins.py`
- `custom_components/heatpump_optimizer/thermal_model.py:1852 GUARD_OFF: if planned is None or lo is None or hi is None or floor is None or not math.isfinite(heat):` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:1854 CMP_BOUND*2: if planned <= 0.0 or hi - lo <= 0.1:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:1854 GUARD_OFF: if planned <= 0.0 or hi - lo <= 0.1:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:1856 CLAMP_DROP: low = min(floor, heat)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:1857 CLAMP_DROP*2: return low + min(max((planned - lo) / (hi - lo), 0.0), 1.0) * (heat - low)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:1857 RETURN_DEL: return low + min(max((planned - lo) / (hi - lo), 0.0), 1.0) * (heat - low)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2221 RETURN_DEL: return float(combi_net_floored_kw(store, temp, charge - draw, dt_hours))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2233 RETURN_DEL: return float(dhw_heat_kw(model.params, cop, temp, dhw_power_kw, level_kw))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2573 GUARD_OFF: if not params.cop_partload_derate:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2576 RETURN_DEL: return electrical_power * (factor if cop is None else cop_law.derated_factor(cop, factor))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2589 RETURN_DEL: return float(delivered_heat_kw(model.params, cop, power_kw))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2622 GUARD_OFF: if cop is not None:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2623 CLAMP_DROP: power = np.where(np.asarray(cop) >= 1.0, np.minimum(power, h * cop), power)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2623 CMP_BOUND: power = np.where(np.asarray(cop) >= 1.0, np.minimum(power, h * cop), power)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2624 RETURN_DEL: return float(power) if np.ndim(power) == 0 else power` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2639 BOOLOP: cop = abs(heat_kwh / heat_per_cop_kwh) if heat_kwh and heat_per_cop_kwh else None` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2640 RETURN_DEL: return math.copysign(power_for_heat_per_cop_kw(params, abs(heat_per_cop_kwh), hours, cop), heat_per_` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2674 CLAMP_DROP: return per_cop if cap is None else np.minimum(per_cop, cap)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2674 RETURN_DEL: return per_cop if cap is None else np.minimum(per_cop, cap)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2684 CLAMP_DROP: return heat if cap is None else np.minimum(heat, cop * cap)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2684 RETURN_DEL: return heat if cap is None else np.minimum(heat, cop * cap)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2691 RETURN_DEL: return dhw_added_power_kw(params, temp, 0.0, heat_per_cop, cop)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2699 CLAMP_DROP*2: heat_per_cop = np.minimum(heat_per_cop, np.maximum(cap - heat_per_cop_kw(params, power_kw, cop), 0.0` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2700 RETURN_DEL: return added_power_for_heat_per_cop_kw(params, power_kw, heat_per_cop, cop)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2717 GUARD_OFF: if not params.cop_partload_derate:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2719 GUARD_OFF: if factor is None:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2721 RETURN_DEL: return cop_law.derated_cop(cop, factor) * electrical_power` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2729 RETURN_DEL: return float(power_for_heat_per_cop_kw(params, heat / cop, hours, cop))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2737 GUARD_OFF: if measured_heat_kw is not None:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:2739 RETURN_DEL: return float(delivered_heat_kw(params, cop, electrical_power, level_kw))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:3813 BOOLOP: if not throttled and measured_heat_kw is None:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:3813 GUARD_OFF: if not throttled and measured_heat_kw is None:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:3951 GUARD_OFF: if measured_heat_kw is None:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:3985 CLAMP_DROP*2: dT_wood_cap = max(0.0, WOOD_TANK_MAX_TEMP - wood_temp) / max(dt_hours, 1e-6)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:4123 CMP_BOUND: _cop=self.compute_cop(outdoor_temp, humidity=humidity) if n_sub > 1 else None)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:4127 CMP_BOUND: exo_kw = buffer_exo_kw if buffer_exo_kw >= 0.0 else float(` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:4512 BOOLOP: ua_valve = emitter_ua if throttled and not p.two_zone_enabled else 0.0` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:4556 CMP_BOUND: exo_sub = exo_i if exo_i >= 0.0 else combi_net_floored_kw(store, T_buf, exo_i, dt)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:4627 GUARD_OFF: if not throttled:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/thermal_model.py:4661 GUARD_OFF: if wood is not None:` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:38 RETURN_DEL: return p.buffer_tank_heat_loss_coefficient * (tank_temp - p.buffer_room_temp)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:44 RETURN_DEL: return upper * area_ratio + lower * (1.0 - area_ratio)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:52 CLAMP_DROP*2: held = np.maximum(temp - min(store.inlet_c, store.ambient_c), 0.0) * store.capacity_kwh_per_c` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:54 CLAMP_DROP*3: return np.maximum(net_kw, np.minimum(loss - held / max(dt_hours, 1e-6), 0.0))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:54 RETURN_DEL: return np.maximum(net_kw, np.minimum(loss - held / max(dt_hours, 1e-6), 0.0))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:65 CLAMP_DROP*2: served = min(asked, max(0.0, wood - inlet) * mass)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:66 CLAMP_DROP: return wood - served / mass, (asked - served) / max(scale * dt_hours, 1e-9)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:66 RETURN_DEL: return wood - served / mass, (asked - served) / max(scale * dt_hours, 1e-9)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:188 CLAMP_DROP: ceiling = p.flow_heat_c if p.pump_max_outlet_c is None else min(p.flow_heat_c, p.pump_max_outlet_c)` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:189 RETURN_DEL: return valve_ua(p), ceiling` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:195 RETURN_DEL: return 0.5 * (x + abs(x))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:205 CLAMP_DROP*2: return _positive(heat_kw - min(ua, mass / max(dt_hours, 1e-6)) * _positive(ceiling_c - temp))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/valve_store.py:205 RETURN_DEL: return _positive(heat_kw - min(ua, mass / max(dt_hours, 1e-6)) * _positive(ceiling_c - temp))` -- killed by `tests/features_model.py`
- `custom_components/heatpump_optimizer/wood_fuel.py:304 RETURN_DEL: return {"action": "none", "text": "", "when": None, "reason": ""}` -- killed by `tests/wood_advisor.py`
- `custom_components/heatpump_optimizer/wood_fuel.py:342 RETURN_DEL: return _no_advice()` -- killed by `tests/wood_advisor.py`

## Red checks

- `mutation`: the sites listed under `## Unpinned sites` carry no recorded killer until `mutation-autofix` writes it. The cheaper detector exists and ran before the handoff: `prepr.sh` names each site in under a minute. No new detector is owed.
- `tests / mutation` at 05b5085eb52a: red by construction on the 100 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

- The hot-water planner prices a charge before a space plan exists, so its search derates at its own draw; the walk re-prices what ships. Opt-in, derate above 0. It lands in `custom_components/heatpump_optimizer/dhw_planner.py`. `Carry: R12-SEAM-solver-dhw-legs`. Carry: dismissed: R12-SEAM-solver-dhw-legs is in the round-12 plan and on no roster yet, so its marker cannot resolve; the orchestrator routes it.
- `optimizer._deferred_energy_cost` now calls `_capped_value` and hands `_bought_back` the heat it buys: the later of the two groups re-reads this. `Carry: R12-SEAM-solver-objective`. Carry: dismissed: R12-SEAM-solver-objective is in the round-12 plan and on no roster yet, so its marker cannot resolve; the orchestrator routes it.
- `valve_store.direct_excess_kw` is per circuit, for the zone module to take per zone. `Carry: R12-NZONE-PHYSICS`. Carry: dismissed: R12-NZONE-PHYSICS is in the round-12 plan and on no roster yet, so its marker cannot resolve; the orchestrator routes it.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

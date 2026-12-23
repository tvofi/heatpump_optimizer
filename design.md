# Architect note: R12-SEAM-plant-laws, round 2

Read at `origin/main` 7aaeca63f4 and the prototype 6203c7f322. Issues 4549, 4648, 4649, 4650, 4651, 4652, 4656 (into 4706), 4693, 4695, 4706, 4729, roll-up 4769. Round 1 is f5c324a327; the verdict's points are marked (r1) to (r7).

## Owners

`thermal_model.py` owns power to heat and the integrators; `valve_store.py`, below it, store and emitter terms; `cop_law.py` what a COP may be.

| law | owner | readers |
|---|---|---|
| Delivered COP: cop x part-load factor, floored at 1.0 where the bare COP is 1.0 or more (4651) | `cop_law.derated_cop` | `delivered_heat_kw`, `heat_price.derated_cops` |
| Heat at a draw (4706) | `delivered_heat_kw` | scalar steps, batch, `dhw_heat_kw`, `pump_heat_now_kw`, `_max_pump_rise`, `HousePlant.delivered_heat` |
| Draw for a heat (4706, 4651) (r4) | `power_for_heat_per_cop_kw`, taking the `cop` that floors it; `power_for_heat_kw` over it | `_thermostat_weight`, `_valve_drive`, `HousePlant.power_for_heat`, `added_power_for_heat_per_cop_kw`, `dhw_power_kw`, `dhw_added_power_kw`, `refill_power_kwh`, the baseline, reachability, setpoint-sweep and capacity-cap inverses |
| The level that sets the factor is the compressor's (4656) | the caller that holds both legs passes `level_kw`; for the solver, a new last field `WeatherSeries.dhw_power_kw` | both walks, `simulate_trajectory`, `simulate_trajectory_batch`, `dhw_charge_kw`, `space_heat_cops`, `dhw_heat_cops` |
| Supply ceiling, unvalved (4650) | `valve_store.direct_excess_kw` | single and two-zone step, both batch branches |
| Combi net draw held above min(inlet, ambient) (4649) | `valve_store.combi_net_floored_kw` | `combi_dhw_net_kw`; every stability sub-step, scalar and batch |
| Coil debit held to the wood tank's heat above inlet (4648) (r5) | `valve_store.dhw_coil_debit` | `apply_dhw_coil`, `_dhw_planner_draws` |
| Map cell at or under Carnot (4652) | `cop_law._grid_refusal`, key `cop_map_above_carnot` | options flow, `parse_map` |
| Buffer loss; floor-weighted room; the hour's gains (4693) (r6) | `buffer_loss_kw`, `floor_weighted_room`, `_single_zone_rates` | steps, batch, valve equilibrium, hold draw, `sysid._held_equilibrium`; the two clamped losses in `optimizer.py` become `max(0, buffer_loss_kw)` |
| State of charge; keyed entity; store cap; no-advice record (4549, 4695) | `battery._soc`, `entity.KeyedEntity`, `optimizer._capped_value`, `wood_fuel._no_advice` | their call sites |

4729 needs no production change: the check only.

## The experiment (r1, r2, r3)

`HousePlant` carries `pump`, the `ThermalParameters` it was made from, and answers `delivered_heat(cop, kw)` and `power_for_heat(cop, heat)`; with no `pump` both are the bare product and quotient, so a caller that omits it books as today. `HousePlant.of_params` fills it; the coordinator already passes that record. Through it go the settling and step bookings, the top heat of a probe and a sweep, the sizer's maximum and its answer, and the adoptability check's step heat. In the same change `_valve_drive` inverts with `power_for_heat_kw`, so booking then replay returns the draw that ran.

Harness M8-C calls `step` with no `house`, so its reading at head is `_max_pump_rise` 6 to 0, `_thermostat_weight` 7 to 0, `step` 12 unchanged, total 25 to 12. The 12 are covered by `tests/features_model.py`: settling, step, sizer and probe at derate 0.2 against the law, and the round trip (book, `_valve_drive`, compare the draw) on a valved plant over 1 to 4 kW, with derate 0 as its null.

## The solver's level (decision a)

`WeatherSeries` already carries what the hot-water plan does to the space step (`buffer_exo_kw`); its draw joins it there. `optimizer._with_buffer_exo` sets both, from the hot-water plan the objective is already handed. Read only where a derate is set. The planner that searches the hot-water plan runs before a space plan exists, so it prices a charge at its own draw: `Carry: R12-SEAM-solver-dhw-legs`, which holds `dhw_planner.py`. The walk re-prices what ships.

## Shape of the bounds

- **Ceiling.** Deliverable = `min(ua, C/dt) * max(0, ceiling - T)`: the valved branch's law at the hottest flow, `ua` the circuit's share of `valve_ua`, ceiling the configured heating flow or the pump's outlet if lower. The excess comes off the pump's own heat, the circuit and the balance alike, and is booked as refused. A metered step and a stove's heat are not bounded.
- **Combi.** The flux is read once per step, as today, and held at each sub-step to what the emitters left. Where the floor is not reached it is its own float, so walk and batch keep their identity.
- **Coil.** What the tank cannot give stays on the draw. The planner bounds its relief at a draw scale of 1, the most a tap can ask, so it never plans on more than the walk gives.

## Census dispositions (r2)

`M8-C_physics_money_agreement.py --list`: `sysid.py` sizing and bookings, routed above. `accuracy.py` `heat_ask_kw`: a kW times the learned scale, no COP. `coordinator.py` capacity learner: observed COP times measured draw, a measurement. `dhw_planner.py` baseline: already the inverse. `flow_lift.py`: an energy-weighted mean COP. `flow_meter.py`: the learner's observation from the commanded draw, a ratio over the measured one, unchanged. `optimizer.py` wood reserve: nominal COP by design, no draw. `sysid.py` `cop_scale`: a fitted factor on heat already booked. `topology.py`: a difference of reciprocal COPs with no draw.

`grep -nE "power_for_heat|added_power|dhw_power_kw|refill_power" custom_components/heatpump_optimizer/*.py` enumerates the inverses; a check in `tests/features_model.py` reads the tree and refuses a production call of one without its floor.

## Sweep for 4769 (r7)

The class is "a modelled store or COP passes a physical bound". Its enumerator is a census in `tests/features_model.py`, not a source pattern: {one, two zones} x {valve, none} x {separate, combi, no hot water}, each driven at maximum power and at maximum draw, every store read against its own ceiling (heating flow, buffer, hot-water or wood maximum) and floor; and every COP reader (`compute_cop`, `compute_cop_dhw`, `marginal_cop` per store) against `carnot_cop` over the documented outdoor and supply range. It counts cells, asserts that count, and prints any cell over. The body cites it. A cell found over is fixed here if it is this seam's, else named with its owner.

## Lost alternatives

Floor the factor at 1.0: disables the derate. Scale electrical power near the ceiling: bills less than the pump draws. Clamp the combi store after the step: the fault 4648 reports. Clamp a super-Carnot cell: prices a slip silently. Re-read the combi flux each sub-step: breaks the walk-to-batch identity. Hand sysid a derated COP: settling and step run at different draws. The prototype's move of compressor-level functions into `valve_store.py`: they are not stores; the module budget is paid by reducing `flow_setpoint_for_level` and folding the four step dispatches of `simulate_step` into one.

## Behaviour per setup

| setup | with no derate, below every bound | what differs |
|---|---|---|
| no hot water | unchanged | ceiling if unvalved; floor and inverse with a derate |
| one zone or several, unvalved | unchanged | each circuit bounded at the ceiling by its own share |
| valved | unchanged | ceiling not reached: the tank bounds the flow |
| combi | unchanged | draw held at the floor |
| separate tanks | unchanged | combined level on two-leg steps with a derate |
| wood tank with coil | unchanged | relief and debit bounded at inlet, plan and walk |
| hybrid | unchanged | compared at the combined level |

Null control: goldens byte-identical, confirmed by running them, including the four where the bound binds on search candidates (dr1-1). A 35 C heating flow is a case of the 4650 check (dr1-2). A stored map with a super-Carnot cell falls back to the modelled curve, as any refused map does.

## Files (decision b) and order

Beyond the roster: `valve_store.py` (the bounds, 4648 to 4650, 4693); `heat_price.py` (`derated_cops`, `_heat_cops`); `optimizer.py` (`_capped_value`, `_with_buffer_exo` and its callers, the inverses' callers, two clamped losses); `dhw_planner.py` (`dhw_heat_kw` and inverse calls, `_dhw_planner_draws`); `dhw_charges.py` (`_rise`, `_to_ceiling`); `entity.py`, `button.py` (4549); `strings.json` and six translations (one key). `sysid.py` and `optimizer.py` hunks are re-derived on main (dr1-4). R12-SEAM-solver-objective shares `_deferred_energy_cost`: the later re-reads the earlier (dr1-5). R12-NZONE-PHYSICS follows and takes `direct_excess_kw` per zone.

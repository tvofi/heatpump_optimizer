# Architect note: R12-SEAM-plant-laws

Read at `origin/main` 7aaeca63f4 and the prototype 6203c7f322 (merge base 8178ae9f36). Issues 4549, 4648, 4649, 4650, 4651, 4652, 4656 (into 4706), 4693, 4695, 4706, 4729, roll-up 4769. Since the prototype's base, main changed none of `thermal_model.py`, `valve_store.py`, `heat_price.py`, `cop_law.py`, so it fixed none of these another way.

## Seam and owners

The plant model: `thermal_model.py` owns power to heat and the integrators; `valve_store.py` owns store and emitter terms and sits below it; `cop_law.py` owns what a COP may be. Nothing in `homeassistant` is imported by any of them.

| law | owner after | readers | what it replaces |
|---|---|---|---|
| Delivered COP: cop x part-load factor, floored at 1.0 where the bare COP is 1.0 or more (4651) | `cop_law.derated_cop` | `delivered_heat_kw`, `heat_price.derated_cops` | the floor applied before the derate |
| Heat at a draw, and its inverse (4706) | `delivered_heat_kw`, new `power_for_heat_kw` | both scalar steps, the batch, `dhw_heat_kw`, `_max_pump_rise`, `_thermostat_weight`, both `SystemIdentification.step` bookings, the scalar inverses in `optimizer.py` and `coordinator.py` | bare `cop * P` and `heat / cop` |
| The level that sets the factor is the compressor's, space + hot water on a two-leg step (4656) | `simulate_trajectory_with_dhw` passes it down | `simulate_step`, `dhw_charge_kw`, `space_heat_cops`, `dhw_heat_cops` | each channel's own draw |
| Hot-water charge: delivered heat, then the outlet taper | `dhw_heat_kw(params, cop, temp, power_kw, level_kw)` | planner, `dhw_charges.py`, both walks | eight callers each composing `heat_per_cop_kw` first |
| Supply ceiling on an unvalved plant (4650) | `valve_store.direct_excess_kw` | single and two-zone step, both batch branches | no bound |
| Combi draw bounded by the heat above min(inlet, ambient) (4649) | `valve_store.combi_floor_draw_kw` | `combi_dhw_net_kw`, hence the walk and `combi_dhw_net_series` | an unbounded debit |
| Coil debit bounded by the wood tank's heat above inlet (4648) | `valve_store.dhw_coil_debit` | `apply_dhw_coil` | a clamp that booked nothing |
| Map cell at or under the Carnot COP (4652) | `cop_law._grid_refusal`, key `cop_map_above_carnot` in all six languages | options flow, `parse_map` | the flat 1-10 range alone |
| Buffer standing loss; floor-weighted room; the hour's gains (4693) | `buffer_loss_kw`, `floor_weighted_room`, `_single_zone_rates` | scalar, batch, valve equilibrium, hold draw | four, three and two spellings |
| State of charge; keyed entity initialiser; store cap; no-advice record (4549, 4695) | `battery._soc`, `entity.KeyedEntity`, `optimizer._capped_value`, `wood_fuel._no_advice` | their two to three call sites | whole-body copies |

4729 needs no production change: `presets.derive` is right and unpinned; it gets the check.

## Shape of the three physical bounds

- **Ceiling.** The valved branch passes `ua * (t_mix - T)`. The unvalved one gets the same law at the hottest flow the pump may make: deliverable = `min(ua, C/dt) * max(0, ceiling - T)`, with `ua` the circuit's share of `valve_ua` and ceiling = the configured heating flow, or the pump's maximum outlet if lower. `C/dt` stops one Euler step passing the ceiling. The excess is subtracted from the pump's own heat, never from a stove's, and booked as refused heat. Excess 0 subtracts 0, so an unbounded step keeps its bits. A metered step is not bounded: the meter is the fact.
- **Combi.** The debit is min(draw, charge - loss + heat above floor per step). The walk re-reads it per stability sub-step, because the emitters draw on the same store between them.
- **Coil.** What the wood tank cannot give stays on the hot-water draw.

## Deleted against the prototype

The prototype moved `declared_modulation`, the band projection and `flow_setpoint_for_level` into `valve_store.py`. They are compressor levels, not stores: they return to `thermal_model.py`, and the module budget is paid by reducing `flow_setpoint_for_level` to its four guards. Also gone: `combi_space_step` (three copies of one call, taking its callee as an argument), `direct_two_zone_cap` and `upper_free_heat_kw` (a second ceiling law, whose batch rows could differ from the scalar by an ulp beside a hot row), the optional `power_kw` and `dt_hours` whose omission silently dropped the floor.

## Alternatives that lost

- Floor the part-load factor at 1.0: disables the derate, so the null arm passes for the wrong reason.
- Scale the pump's electrical power near the ceiling: the plan would then be billed for less than the pump draws.
- Clamp the combi store at its floor after the step: conserves nothing; it is the fault 4648 reports.
- Clamp a super-Carnot cell instead of refusing it: prices a typing slip silently.
- Hand sysid a derated COP from the coordinator: the settling and step bookings run at different draws, so one COP cannot serve both.

## Behaviour per setup

| setup | derate 0, below bounds | what differs |
|---|---|---|
| no hot water | unchanged | ceiling if unvalved; floor and inverse with a derate |
| one zone, unvalved | unchanged | slab bounded at the ceiling |
| several zones, unvalved | unchanged | upper floor and slab each bounded by their own share |
| valved, any zones | unchanged | ceiling law not reached: the tank already bounds the flow |
| combi tank | unchanged | draw bounded at the floor, sub-stepped where stability asks |
| separate tanks | unchanged | combined level on two-leg steps with a derate |
| wood tank with coil | unchanged | debit bounded at inlet |
| hybrid source | unchanged | `space_heat_cops` compares at the combined level |

Null control: every golden of an install with no derate stays byte-identical.

An install whose stored map holds a super-Carnot cell falls back to the modelled curve, as any refused map does, until the cell is corrected.

## Evidence

`tests/features_model.py` section R12-SEAM-plant-laws, one check per issue, red at main; `tests/wood_advisor.py` for 4695 and the hybrid level. Finder harnesses on `r12pre/find/*` at main and head. Mutation proof on the floor in `derated_cop` and the bound in `direct_excess_kw`. No golden is expected to move, so no claim.

## Files, order, carries

Hot: `thermal_model.py`, `valve_store.py`, `optimizer.py` (one conflict, resolved to main's `buffer_modelled` gate with this group's `_capped_value`). No predecessor. After this: R12-NZONE-PHYSICS takes `direct_excess_kw` per zone.

- `Carry: R12-SEAM-solver-dhw-legs`: the space solve's batch and the hot-water planner search each leg at its own draw; the published walk books the combined level. Opt-in (derate above 0). Its files, and it owns the legs.
- `Carry: R12-SEAM-solver-dhw-legs`: the hot-water inverses `dhw_power_kw` and `dhw_added_power_kw` carry no resistive floor, so a floored step asks for more draw than it needs, never less.

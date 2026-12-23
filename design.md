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

`M8-C_physics_money_agreement.py --list` (1d6300f827): `sysid.py` sizing and bookings, routed above. `accuracy.py` `heat_ask_kw`: a kW times the learned scale, no COP. `coordinator.py` capacity learner: observed COP times measured draw, a measurement. `dhw_planner.py` baseline: already the inverse. `flow_lift.py`: an energy-weighted mean COP. `flow_meter.py`: the learner's observation from the commanded draw, a ratio over the measured one, unchanged. `optimizer.py` wood reserve: nominal COP by design, no draw. `sysid.py` `cop_scale`: a fitted factor on heat already booked. `topology.py`: a difference of reciprocal COPs with no draw.

`grep -nE "power_for_heat|dhw_added_power_kw|dhw_power_kw|refill_power_kwh" custom_components/heatpump_optimizer/*.py` enumerates the inverses; a check in `tests/features_model.py` reads the tree and refuses a production call of one without its floor.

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

## Delta: a start above the ceiling

Read at a585cd63b7, main d5d04e266d; the prototypes are at 6b9ad86ffd. The laws above are unchanged; two citations in them were made resolvable, the pattern matching the same lines. The finding is the owner section of the fixer's body on `handoff-body/r12-fix-4859`; `proto/run_all.sh` reproduces its counts exactly.

**Shape.** The start is not trimmed. Its descent and polish run on the batch with the ceiling lifted, where too much heat still costs comfort; the law decides what stands. Scores and the shipped plan keep the law. Where the law's value at the run's end is the lifted one to the bit, the plan holds no refused heat and stands. Else that start runs again under the law with an empty memo, and so does every later start of the `_multi_start_minimize` call. The two-zone continuation and the re-solves of committed runs stay under the law. The lifted value is the run memo's at that point, not the result's `fun`: after a failed line search that is another point's, and reading it sent 7 sweep scenarios that refuse nothing back to the law. A point the memo has dropped costs one row.

**Interfaces.** `direct_limits`, `simulate_trajectory_batch` and the batch objective take a flag, held by default; lifted is a ceiling at infinity. No option, no payload key. `valve_store.py` still owns the bound, `optimizer.py` when a descent lifts it. `proto/spike.patch` is the whole change.

**Alternatives.** Steps are multiples of main's on the six scenarios. "Binds" is six winter plants at a 28, 32 or 36 C heating flow, against a585cd63b7: total steps, worst objective change.

| variant | six scenarios | plan gap to main, kW | controls, steps | binds |
|---|---|---|---|---|
| leave it | 1.86 to 2.06 | 0.0011 | 0 | 1.00, 0 |
| trim onto the ceiling | 1.01 to 2.02 | 0.0004 | +480 | 1.03, +0.49 |
| trim to 1 K under | 0.95 to 1.01 | 0.0003 | +480 | 1.06, +0.41 |
| trim to 5 K under | 0.96 to 1.08 | 0.0003 | +480 | 0.97, +0.31 |
| drop the start | 0.26 to 0.89 | 0.0020 | +480 | 0.41, +0.30 |
| half slope, law never priced | 1.00 to 1.18 | 0.0005 | 0 | 0.85, +15.6 |
| lifted, law never priced | 1.00 | 0 | 0 | 0.61, +617.6 |
| lifted, law from the run's end | 1.00 | 0 | 0 | 1.08, +1.42 |
| **lifted, else the law from the start** | **1.00** | **0** | **0** | **1.04, 0** |

A start on the ceiling is still on the flat stretch. Every trim, and the drop, ships a worse plan on some plant that binds.

**Recommended: the last row.** Steps, evaluations, objective and plan are main's to the bit on the six and the controls:

| scenario | a585cd63b7 | recommended | objective |
|---|---|---|---|
| `light_new/shoulder` | 2482470, 558 | 1337190, 314 | 1131.655903 |
| `summer/1z/dhw` | 434104, 110 | 210616, 62 | 6437.293437 |
| `summer/2z/dhw` | 154936, 58 | 80440, 42 | 10599.640819 |
| `summer/2z/dhw/pin-off` | 153400, 58 | 79672, 42 | 10599.640819 |
| `summer_negative/1z/dhw` | 434634, 110 | 211146, 62 | 6436.521615 |
| `summer_negative/2z/dhw` | 164778, 60 | 80970, 42 | 10598.868997 |
| control `winter/1z/dhw` | 269714, 74 | 269714, 74 | 69.479645 |
| control `winter/1z/space` | 224448, 66 | 224448, 66 | 60.104278 |

**Cost** (`proto/sweep.sh`, 54 stress scenarios). 53 take main's steps and ship main's plan exactly. In `light_new/winter` the ceiling binds: a585cd63b7's plan ships at 5653394 steps, 1.55 times main's and 1.17 times a585cd63b7's, for the first descent thrown away; the work factor is 1.80. No plant measured that binds pays more than 1.17. `winter_mild/2z/space` and `winter_mild/1z/space` return to main's plans, whose objectives are 0.2004 and 0.0050 above the ones a585cd63b7's path met. Not cured: a two-zone summer house without hot water at a 28 to 36 C flow takes 0.47 of a585cd63b7's steps, but 4 to 11 times main's, since its continuation is under the law. Lifting that too costs a worse plan where the ceiling binds (+0.53), or with a check a walk that `tests/stress.py` refuses on `summer/2z/space` (1.057 times main's production calls, 1.05 allowed).

**Evidence for the fixer.** (1) Failing test in `tests/features_model.py`: an unvalved summer solve with a start over the ceiling takes the evaluations it takes with the law lifted throughout. (2) A winter plant at 28 C flow, one and two zones, ships the plan of the same solve given no lifted batch. (3) Null: a valved plant moves no evaluation. (4) Mutants: never return to the law reds 2; read `fun` reds a count on `shoulder/tariff`; keep the memo across the switch reds 2 on two zones (+0.24). (5) `tests/stress.py` on the spike: every step, evaluation and production-call check green, cold and warm; 1 of 133 red, the whole-sweep CPU ratio, 72.44x against 68.54x, read beside other suites, so the fixer takes it alone. The fixer's body has main itself at 69.62x in one of two runs; counted steps are 1.008 times main's. Exit 0 on the spike: `tests/features.py`, `tests/env_drift.py --all`, `tests/features_model.py`, `tests/guard_pins.py`, `tests/optimality.py`.

**Budgets, no raise.** Alone the change breaches four rows. The spike pays by moving the finite-difference kernel, which reads no solver state, to its own module, and the continuation out of its method: `class_excess_loc` and `module_excess_loc` fall, no row rises, `Architecture score: dS +0.0000 NULL`. The new module needs a closure entry; `tests/guard_pins.py` an import; one stub in `tests/features_model.py` the flag. Hot files: `optimizer.py`, `thermal_model.py`, `valve_store.py`. No carry.

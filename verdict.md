Design review: revise eb8931858bf1509b6c889594a3b5fe62d284e74c

Round 2. Read: the delta from 71913e96b0744aca0ac45d9d1cd5e310c4f80b92, the whole umbrella note and its three parts, the spike and its five tables, against the code at 4a44a6f34277cbe03b5208247b718418bf136c6e. All eight points of round 1 are resolved. Two points remain; both are product faults, both concern what the plan is compared with or carried out by, and neither changes the shape: the ceiling as the unknown, one law for the opening, one writer.

## The eight points of round 1

| point | state | where seen |
|---|---|---|
| 1 ceiling against C9 | resolved | part 1 Shape 1 and 5: one opening law, and the spike runs the rule that will be built |
| 2 yardsticks | resolved | part 1 Shape 8; `zone_caps`, `thermostat_demand_kw`, `held_zones` unchanged, with a mutation |
| 3 throttling valve | resolved | part 1 Shape 4 agrees with `nzone_valve_delivery` (inlet = min(supply, curve)); the curve and the target sent are named; valved houses are in the spike |
| 4 rises and minimum flow | resolved | C4, C9; part 2 Shape 4 and 5, four mutations |
| 5 one lower bound | resolved | C3; the same pair in part 2 |
| 6 rules, score, failing row, slab | resolved | the table of rules, `archscore-base.json`, the matrix's last paragraph, one block rule. The after-score cannot exist before code; the note asks it of each part |
| 7 missing rows | resolved | each axis of `check_scopes.py --population` has a row. One row is served wrongly: point 2 below |
| 8 screens | resolved | four mock pictures and a table from matrix row to picture |

## Revise

1. `architecture-unsound` - design.md, "What the spike shows", C11 and part-1-solver.md Shape 1 and 7: today's house is taken to be one whose thermostats never limit, and the judge compares two different houses.
   - Shape 7 judges a first plan solved without the thermostat law against a candidate solved with it. By Shape 1 a room we do not control has its own thermostat's opening in the candidate, and is fully open in the first plan. So the candidate is credited with, or charged for, what a thermostat we never touch does today anyway. Measured with one uncontrolled room whose thermostat stands at the wanted temperature: "sun in one room" without a tank is judged 68.7 against 63.2, a gain of 5.5. In one physics, planning again with no ceiling at all gives the same 63.2. E7 would count such a day as evidence. The other way round, with two slabs the judge refuses, and today's plan really costs 66.7 where replanning alone gives 54.8.
   - An off or silent thermostat is 0 in C9, so by Shape 1 its room gets no heat in the candidate and full heat in the first plan. C7 calls the same room "planned as uncontrolled", and C8 says an uncontrolled room is always open and its need still sets the pump's heat. These cannot all hold.
   - The controlled rooms have found setpoints as well, and C11 returns to them. The spike has no such arm: its "today" is all open. With today's thermostats at the wanted temperature, or 1 K over it, and both arms planned again every 6 hours for two days (the note's own loop), the rule is worse than today by more than 1 in J in 8 of 84 cells. The largest: small emitter without a tank, right model, 254.3 to 319.3; small emitter behind the valve, leakier and lighter plant, +118.6; one room wanted at 17 behind the valve, same plant, +27.2; leaky room without a tank, tighter plant, +24.3. "Never worse than today in any of the 42 cells" holds only for a house with all thermostats open.
   Fix: one physics for both plans of a house with a controlled room. The first plan is solved with every thermostat at the setpoint it reports or was found at, and the candidate differs only in the ceilings we choose. The found setpoints are then also a start for the descent, which covers the small-emitter case. Say separately what the plan assumes for a silent thermostat (its last reported setpoint) and what C9 counts (0). Give the null arm of `tests/room_plant.py` found setpoints: open, at the wanted temperature, and between, and run the spike's loop again with them. A house without a controlled room stays bit-identical.
   Carry: R13-PER-ROOM-SOLVER-ALLOC
2. `architecture-unsound` - part-1-solver.md Shape 3, and design.md matrix rows `no_valve`, "pump surfaces" and "heat-curve kind": without a tank the pump's heat is taken as given and the water as following. The product does not command heat on these surfaces. `optimizer.py` `_power_to_displace_schedule` (6478) turns the planned share of power into a curve offset, and `thermal_model.py` `flow_setpoint_for_level` (1839) into a flow setpoint. Both set a water temperature, and neither reads an emitter. When a room closes, the water stays as it was, the closed room's heat is not made, and the other rooms get nothing extra. The plan counted on them getting it. The note says this for the valve (Shape 4) and leaves it out here. The only correction in the tree is `pump_arbiter.py` `_feedback`, which needs a power meter and a flow setpoint; the curve offset has none, and the curve learner only lowers.
   Measured on the designer's spike with one line changed: the water temperature is the one that gives the planned heat with every emitter open. Null: with all open both pumps give the same J in all seven houses. Rule minus today, no tank:

   | house | as the note assumes, one day | water commanded, one day | water commanded, loop of two days |
   |---|---|---|---|
   | equal rooms | 0.0 | 0.0 | 0.0 |
   | sun in one room | -10.8 | -2.6 | -16.6 |
   | one room wanted at 17 | -43.7 | +3.3 | -79.1 |
   | one small emitter | -99.6 | +16.0 | +195.5 |
   | one leaky room | -130.4 | +59.9 | +457.4 |
   | two slabs, sun | -1.6 | +2.5 | +4.2 |
   | sun, evening fire | -15.6 | -13.3 | -31.1 |

   In the leaky house the time under the wanted temperature goes from 50 to 88 Kh. The judge cannot see it, because it judges in the plan's own physics, and E7 then counts the days as gains. This is a D12 row made worse, which the owner's order blocks.
   Fix: say for each way the pump is commanded whether it fixes heat or water. Then either the command is made from the water temperature the open circuits need for the planned heat (Shape 3 has that figure already), up to the pump's limits; or the plan takes the water as given there, with the same law as behind a valve. One rule for all surfaces, not a branch per surface. Add a pump that holds a water temperature to the spike and to `tests/room_plant.py`, with and without the power-meter correction, and name the function that changes; part 1 now says it writes nothing and part 2 writes only thermostats, so neither owns it.
   Carry: R13-PER-ROOM-SOLVER-ALLOC

## Decisions, no revise points

- decision: owner. The four items under "Decisions pending owner confirmation" in design.md are still open. Item 1 departs from ADR-R12-036. Item 4 rests on E7, whose count is only sound once both points above are met. No fixer is dispatched before the rulings are quoted.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE

## Notes for the fixer

- Part 1 Shape 5 asks for a hand-written backward pass. `StepOperators` has no derivative today, and the outer solver already runs a batched finite-difference gradient (`fd_gradient.py`). A backward pass is a second copy of the rollout, with the stores, the refused heat and the common lift in it. Measure the batched one with 32 rooms first and write the backward pass only if the D9 budget fails.
  Carry: R13-PER-ROOM-SOLVER-ALLOC
- C3's bounds can be empty: a room may have its minimum and maximum equal, and half a band is added to the minimum. Say what the ceiling is then.
  Carry: R13-PER-ROOM-SOLVER-ALLOC
- Shape 3's `curve_flow_temp` returns None without a configured curve. Say which supply the COP ratio starts from then.
  Carry: R13-PER-ROOM-SOLVER-ALLOC
- C6 reads any value that is neither ours nor the one before as a person's. A thermostat in Fahrenheit or one that rounds in its own way reports a value near ours: compare after the device's own unit and step, and add that row.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- Part 2 Evidence, case (d), a room warmer than planned: the listener hears the thermostat, not a separate room sensor. With such a sensor the rise comes at the next cycle. Listen to it too, or let the test say so.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- `min_flow_share` is documented as 0 to 1, but the reader checks only that it is a number. The bound belongs in the validator once C9 reads it.
  Carry: R13-PER-ROOM-ACTUATION-CLIMATE
- E3's `MIN_PAIRS` is three days only at half-hour steps.
  Carry: dismissed: existing constant, unchanged by this design
- `design/r12-nzone-physics-r2` and its reconcile note place the use of `ZoneActuationSlot` in `pump_arbiter.py`; this design places it in `room_actuation.py`. The code has neither yet, so there is no second owner, but the older sentence is out of date.
  Carry: dismissed: superseded by C2 of this design

## Not checked

No product test was run: there is no code. The figures are from the designer's plant with the changes named above, not from an independent one, and that plant knows no learned curve bias, no power-meter correction and no cycle shorter than 6 hours. They show the sign of the two faults and not their size in a house. Minimum flow was off in both probes. The mock pictures were described to this reviewer by a helper, which saw no clipped text, overlap or missing row; they were not opened here.

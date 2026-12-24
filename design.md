# R12-OWNER-EMITTER-CONDUCTANCE: what the emitters really take from the store

Size L, hotfix class, severity high. No finder harness: owner report. Evidence: the measurements in the brief and the inbox, and this note's probes (`proto/`).
Read at `origin/main` `dc1c2124` (v11.0.8); for zone groups at batch D `c74c9d8a` and the zone learner `f988e0f2`.

**In short**

- One function owns the emitters' heat output. Its first value comes from the heat the house needs, not from the size of the pump. Where today's figure is 0.667 kW/K, radiators then get 0.05 to 0.08 in ordinary houses. Measured: 0.071 to 0.073, at most 0.24 with every assumption stretched.
- Four parts. **Part 1** (one day, on main) stops the harm. **Part 2** gives radiators their real curve, adds one setting and lets the valve law read its sensor. **Part 3** is the learner. **Part 4** covers circulation that stops with the heat pump.
- The learner uses the store's own heat balance. It finds the total within 7 % in 8 days, whatever the first value. The split between radiators and floor needs a second source, is slower, and says how unsure it is.
- Houses without a mixing valve keep every number.

## 1. Owner

`valve_store.py`. New there: `emitter_circuits(p)`, returning each circuit's output law and design difference (K). `valve_ua` and `two_zone_uas` become reads of it.

| Site | Today | After |
|---|---|---|
| `valve_store.py` `valve_ua`, `two_zone_uas` | two formulas | reads of the owner |
| `sysid.py` `_held_equilibrium`, valve branch | own copy | owner |
| `thermal_model.py` `flow_target_for_indoor`, last branch; `valve_store.py` `direct_limits` | copy; `valve_ua` | the owner's no-valve figure: same number |
| `valve_store.py`, callers of `series_lift` | the one 15 K | the circuit's own design difference, or the return temperature is wrong |
| Batch D: `valve_store.py` (three uses of `valve_ua(p) * zones.emitter_share`), `zone_physics.py` `nzone_substeps` | total times share | the owner's value per group |
| `process_plant.py` and the card | the pump's water flow from 15 K | unchanged: not an emitter figure |

Found with `git grep -nE 'emitter_design_delta_t|valve_ua|two_zone_uas|cop_nominal_floored' -- custom_components`.

**Without a valve** the emitters get what the pump makes, and the figure only bounds it at the hottest flow. The owner returns today's number there, never learned.

## 2. The first value

Per circuit, only behind a throttling valve: `min(today's value, design heat / design difference)`.

- Design heat: the *configured* loss times 36 K (21 °C inside, -15 °C outside), times the circuit's share. The learned loss scale stays out: its replays use this figure, so following it would be a loop.
- Design difference: 55 °C flow for radiators, 35 °C for floors, less 21 °C; for a floor also less what its slab needs above the room. Never under 5 K.
- Radiators get their value at half the design heat (0.85 of the full one), since Part 1 still uses one constant.
- `min`: no house gets a higher figure than today.
- A one-zone house has everything on the slab. It takes the floor's flow unless its stored emitter answer says radiators. A zone group follows its `emitter_kind`.

`proto/start.py`, radiators and floor half each, kW/K:

| Loss, kW/K | Pump, kW heat | Today, each | Radiators | Floor |
|---|---|---|---|---|
| 0.12 | 20 | 0.667 | 0.054 | 0.191 |
| 0.18 | 20 | 0.667 | 0.081 | 0.326 |
| 0.18 | 7 | 0.233 | 0.081 | 0.233 |
| 0.35 | 20 | 0.667 | 0.158 | 0.667 |

The product's own step, pump off one hour, against a house with 0.08 and 0.15:

| Tank | Upper room, today | Upper room, new | Tank, today | Tank, new |
|---|---|---|---|---|
| 28 °C, 500 L | +0.52 K | -0.01 K | -3.8 K | -0.9 K |
| 38 °C, 500 L | +1.00 K | -0.03 K | -7.8 K | -2.7 K |
| 38 °C, 100 L | +0.15 K | -0.06 K | -2.3 K | -1.0 K |

What remains is the floor circuit, which Part 3 learns. Design weather of -5 or -25 °C instead of -15 moves the value by about a third.

**After the update** the value is there in the first cycle, from settings already stored: no relearning gap. Two stored values were learned against the old curve:

- `flow_bias` (one number, K). The curve rises: at 0 °C from 24.4 to 32.5 °C in the example. On the first load, shift it by old curve less new curve at the present outdoor temperature, clamp as today, and mark the store so it happens once. No outdoor reading: wait. It reaches the plan only with the flow-curve COP option on.
- `house_heat_loss_scale` stays. It may be too high from lukewarm hours. That errs toward more heat, and its learner corrects it. The size is not measured: section 7's 40-day row does, and over 10 % is a stop.

## 3. Part 1, one pull request on main

1. The owner, the first value, the copies gone, the `flow_bias` shift.
2. **A ceiling on the written flow.** `_command_valve_target` sends `flow_target_for_indoor` to a real valve, bounded only by the entity's own range. The curve now rises, so hotter water would be ordered. Ceiling: 45 °C with a floor circuit behind the valve, else 55 °C, never above the pump's maximum outlet. In that mode the model's curve gets the same ceiling, or the plan counts on heat the valve does not pass.
3. **The circulation pump rail.** Confirmed in the code: `space_pump_should_run` stops the pump named in "Heating circulation pump switch" when no heat is planned, it is 0 °C or warmer, and no zone is within 0.3 K of its minimum. No simulation module knows that, so the plan heats the rooms from the store while the water stands still. Cure on the writing side: a rail `store_feeding` keeps the pump on while the model's own draw (`_circuit_draw`, present state) is over 0.05 kW behind a valve. Reality then follows the plan, and the solver is untouched. The option still saves with a cool store or a satisfied curve.

If this is too much for a day, item 3 can be its own pull request. Items 1 and 2 must not be split.

## 4. Part 2: the radiators' curve, the setting, the sensor

**Law.** Radiators: `rated kW x (excess / 30 K)^1.3`, excess being flow less room. Floor: kW per K to its slab, linear, as now. With loss 0.18 the radiators then have 0.066, 0.077 and 0.095 kW/K at 10, 17 and 34 K.

**What the planner gains.** The tank's temperature already costs COP in the plant. With the exponent it also buys more than proportional output, so the solver weighs the two by itself; no new cost term. The test: raising the store from 35 to 50 °C (room 21 °C) moves 2.5 times the radiator heat, not 2.1, and the plan heats earlier or hotter when that is what holds the minimum.

**What the exponent touches**, all in `valve_store.py` unless named:

- `valve_flow_set`: solve for the flow by a fixed number of repetitions (each shrinks the error about four times), one result for scalar and batch.
- `valve_hold_temperature`: the draw is no longer a straight line between its kinks; bisect inside the piece.
- `valve_top_equilibrium` and `sysid.py` `_held_equilibrium`: repeat the linear solve with the conductance at the last answer.
- `_substeps_and_loss` and `nzone_substeps`: 1.3 times the conductance at the hottest excess.
- The power is written once, for a float and for an array. The scalar step and its batch twin must agree to the bit; numpy does not promise that for a power, so the fixer proves it on both CPU types first.

**The setting.** One optional number in the thermal model step, `emitter_design_flow_temp`: "Flow temperature your heating needs on the coldest days", 30 to 75 °C. It replaces 55 and 35, and the ceiling on the written flow. Radiator size was the alternative: few people know it, and it needs a table per type. Learned evidence wins over the setting; changing the setting clears the evidence.

**The valve law reads its sensor**, now that the output is right (before that it makes the prediction worse). Only where the plan does not command the valve (`manual`, `smart_read`):

- Outlet at least 2 K under the tank: the valve regulates. Shift = outlet less the model's curve.
- Else it is open, and the real curve is at or above the outlet. Shift = the larger of the last shift and outlet less curve.
- The shift is added to the curve at every step of the plan, within -15 to +25 K and never above the tank's maximum. In memory only. Unread or older than 60 min: 0, the result without the sensor to the bit.

The sensor's field (`valve_outlet_temp_entity`) shows only with a wood furnace today; it must also show with a throttling valve. Its present readers (`external_heat.py`, `wood_fuel.py`, `flow_anchor.py`) must not change on a house without wood: the fixer proves it.

## 5. Part 3: the learner

`emitter_learning.py`, new and pure. Two unknowns: the radiators' rated kW and the floor's kW/K.

```mermaid
sequenceDiagram
    participant C as coordinator (cycle)
    participant E as emitter_learning
    participant V as valve_store
    C->>E: tank, outlet, rooms, pump heat, circulation
    E->>E: add to the open window, or void it
    E-->>C: both values, their uncertainty, the count
    C->>V: ThermalParameters
    V-->>C: emitter_circuits for plan, replays and sysid
```

**Source 1, the store: the total.** Heat put in, less standing loss, less what the tank gained, equals what the emitters took. Every term is tens of kelvin, so rooms read in 0.5 K steps are good enough; no room slope is used. A window closes after at least 1 h, once 0.5 kWh and 1 K of tank were drawn, and is dropped after 6 h. The slab is carried by the *measured* draw, never by the learned floor value: my first version did that, and its error fed itself to 7 times too high.

**Source 2, the upper floor over a whole day: the split.** Its loss, its exchange with the floor below and its gains say how much heat it used. Rooms change by several sensor steps' worth of heat in a day, not in an hour. The observation carries 30 % for a wrong loss and half a sensor step at each end.

**One law for both**: least squares starting from the first values (70 % uncertain), bounded to 0.1 to 5 times them. Its covariance is the published uncertainty. Weight fades so that a year-old window counts half.

**Never two learners on one unexplained difference.** The store balance contains no house loss, so the total competes with nothing. The split and the lower floor's loss ratio do compete. Hence: the split uses the configured loss times the house's level, never the learned ratio; and behind a valve with both circuits, the ratio learns only in windows where the emitters gave under a quarter of the loss.

**Water temperatures.** Windows count at any temperature. A store charged by a fire or an immersion heater teaches as soon as that heat has stopped, with the pump off. For 35, 45 and 55 °C water the learner publishes the expected output with its uncertainty, and the average and hottest excess it has learned at. Away from the average, 0.1 uncertainty in the exponent is added. The learner row says "learned up to X °C water".

**Gates, all its own**:

- An outlet reading (`valve_outlet_temp_entity`, else `house_supply_temp_entity`). None: no learning, reason `no_outlet`.
- With a heat meter, all windows. Without, only windows with the pump off; they need no COP.
- A missing reading voids the window and the next opens 2 h later: outages and restarts.
- Circulation known to be off voids it: the pump entity reads off, the house flow meter reads zero, or Part 4's answer. Never guessed from temperatures.
- Hot-water movement in a combi store, unmetered heat going into the store (also a tank that rises with the pump off), a second source running, defrost, cooling.
- Upper rooms' thermostats closed, where known.

**With other learners frozen, source 1 still learns.** Sun, open windows, away and comfort overrides freeze the others because of the room, which this balance does not contain. Source 2 obeys the loss learner's freeze.

**Pump on against pump off.** The measured gap has no proven cause: with no floor exchange both states fit one value near 0.13, so it may be the assumed floor. The learned split can close it. No state is modelled. If after ten windows of each the two states' leftovers still differ by over 30 % of the draw, the values are held and the report says `states_disagree`, with both figures.

`proto/learn.py`: own one-minute plant, readings every 5 min, rooms in 0.5 K steps, exponent 1.3, worst of three seeds. Error of the *total* at 35 °C and 55 °C water:

| Case (10 days, source 1 only) | After 1 day, 35 °C | After 10 days, 35 °C | 55 °C |
|---|---|---|---|
| Null: first values right | -0.01 | -0.02 | -0.03 |
| Both 2 times too high; 2 times too low | -0.01; -0.05 | -0.03; -0.02 | -0.03; -0.03 |
| Both 6 times too high, as today | -0.02 | -0.05 | -0.04 |
| Only lukewarm water, 2 times too high | -0.02 | -0.05 | -0.07 (says 0.10) |
| True exponent 1.4, only lukewarm | -0.01 | -0.04 | -0.10 (says 0.04, see below) |
| Fires, no heat meter | +0.02 | +0.06 | +0.03 |
| Tank 35, 100, 1000 L | +0.02, -0.02, -0.03 | -0.07, -0.04, -0.03 | -0.06, -0.04, -0.02 |
| Tank and outlet in 1 K steps | -0.02 | -0.04 | -0.04 |
| Floor takes nothing | +0.06 | -0.01 | -0.03 |
| Outages | -0.01 | -0.03 | -0.02 |
| Pump heat 15 % wrong; pump-off windows only | +0.13; +0.01 | +0.13; -0.01 | +0.12; -0.01 |
| Circulation stops with the pump, nobody said so | -0.44 | **-0.80** | -0.80 |

The last row is why circulation must be told, and why disagreement holds the values. The exponent row claims too little: the probe counted the exponent's uncertainty from the *hottest* excess it had seen. The product counts from the average one, and the fixer proves that the true value then lies within twice what is claimed.

| Split wrong by 2 times each way | Radiators | Floor | Says (ratio) |
|---|---|---|---|
| Source 1 only, 10 days | -0.50 | +0.46 | 0.84 |
| Both sources, 20 days | -0.15 | +0.12 | 0.35 |
| Same, upper loss configured 20 % low; 40 % high | -0.31; +0.04 | +0.27; -0.06 | 0.31; 0.41 |
| First split right (null); same with loss 40 % high | 0.00; +0.37 | -0.04; -0.37 | 0.36; 0.52 |

So the store alone cannot tell radiators from floor, also not with hot fires, and it says so. With the day's use the split is only as good as the configured loss of the upper floor.

**Why the outlet is required.** Without it the mixed temperature must come from the model's curve, and a real valve set otherwise gives a wrong value that looks certain. Total at 35 °C water, first values 1.8 times too high:

| Real valve | Outlet not read | Says | Outlet read |
|---|---|---|---|
| Close to the model's curve | -0.07 | 0.05 | -0.03 (from 2 times) |
| Fixed 32 °C, tank 12 K hotter | -0.57 | 0.06 | -0.03 |
| Fixed 50 °C | +1.28 | 0.06 | -0.01 |

Such a house keeps the first value or uses the setting.

**Stored**: `emitter_output` (both values, their covariance, counts, hottest excess, the first values it started from) in the thermal learning payload; snapshots carry it. Added key only, no migration. **Shown**: a learner row; value, uncertainty, source (`first_value`, `setting`, `learned`) and reason in diagnostics.

## 6. Part 4: circulation as a known input

One answer: "The heating circulation pump runs: always (default) / only with the heat pump". With the second, the valve laws' `emitter_factor` becomes the step's running share, `min(1, power / minimum power)`: continuous, so the solver keeps its gradient. `simulate_trajectory_batch` has no such factor and gets it per row. Default: same bits. Own part, because it changes the solver's problem. If the optimizer later switches this pump with the heat pump, the same input carries it.

## 7. Setups (D12) and tests

"Same" is the same bits as the base.

| Setup | Behaviour | Null control |
|---|---|---|
| No store; one tank without valve; combi without valve | Same, all parts | Pin fails if the no-valve branch is swapped |
| Valve, two zones, both circuits | Parts 1 to 3 | True values equal to the first: total within 0.05 |
| Radiators only (share 1); floor only (share 0) | The absent circuit is exactly 0; no split to learn; floor only has no exponent | As above |
| One zone behind a valve: floor or unanswered; radiators | The floor's value; the radiators' value | Without a valve: same |
| Direct slab, radiators behind the valve | Value per circuit; ceiling 55 °C | Without a valve: same |
| Combi with valve | Learns outside hot-water movement | A draw in the window: no fold |
| Wood tank as its own store | Balance over both tanks if both are read | A fire, or one tank unread: no fold |
| Second source on the flow | Return temperature per circuit; not learned while it runs | Source off: the store law's bits |
| Zone groups: 1, 3 and 8, mixed kinds | Value per group; all radiators share one learned factor, all floors another | Two floors stated as groups: the two-zone values |
| Groups, some calling | Window weighed by the open part; unknown: no fold | All calling: the plain window |
| No outlet; outlet lost | First value or setting; shift 0 | Back: learns |
| No heat meter | Pump-off windows only | Meter: the same values |
| Circulation entity off; its reading lost | No fold | On: folds |
| Every sensor in 0.5 K steps | Total within 0.07 | Fine sensors: same bound |
| Old store, restart, snapshot restored | `flow_bias` shifted once, no jump at the second load | No valve: store unchanged |
| 40 days over the update | Loss scale back within 10 %; minimum held at least as well as before | First value equal to today's: same |

**Part 1's failing test**: section 2's product-step table in `tests/features_model.py`: over 0.5 K too warm before, under 0.1 K after. A solve in `tests/features_plan.py`: lukewarm 500 L store at 0 °C; replayed on the 0.08 house, the old plan falls below the minimum and the new one holds it. The pump rail in `tests/features.py`; ceiling and shift in `tests/features_cycle.py`, on a real coordinator.
**Goldens**: `valve_storage*.json`, `valve_upper_direct_slab.json` and `wood_two_tank*.json` may move, claimed with direction (tank hotter, radiators slower). One that moves without a valve is a defect. Part 2 moves `config_flow.json`.
**The real house**: the local seat re-runs its 34 pump-off windows and the pump-on windows at each part's head. Part 1's claim: mean error at one hour under 0.3 K, from 1.7 K.
**Mutation targets**: the `min`; each design flow; the slab term; the configured, not learned, loss; the 5 K floor; the valve branch; the ceiling; the once-only mark; the exponent; each gate and window bound; the 2 h wait; the 2 K test and the `max` of the shift; the slab's measured draw; the quarter rule.
The new module is classified for `tests/closure.py`. No budget raise is planned.

## 8. One value with the zone learner (batch D)

- The zone learner owns each group's *loss*, this group the *output*. Loss replays read the output; the total never reads a loss. The split reads only the configured loss and the level.
- `replay_params` in `zone_learning.py` divides `emitter_design_delta_t` by the open part. Behind a valve that field no longer sets the output. `ThermalParameters` gets `emitter_open_part` (1.0), the owner multiplies it in, and `replay_params` sets that.
- `emitter_share` keeps splitting the pump's heat without a valve. Behind one, output comes per group from the owner.

## 9. Rejected

- *Only a larger number than 15 K*: 0.08 needs 125 K, and it still follows the pump: 7 and 20 kW pumps in one house would differ 2.9 times.
- *Fit it on the room's rise*: shares its evidence with loss, sun and slab, and an hour's change is below a 0.5 K step.
- *Learn the exponent*: at one house's water temperatures it cannot be told from the rated output; 1.3 is the usual figure, and 1.2 or 1.4 costs at most 10 % at 55 °C.
- *A pump-off value*: would absorb heat nobody has explained.
- *Tell the solver about the optimizer's own pump switching*: the switch depends on the plan and would put a step in its problem.

## 10. Order, hot files, carries

Part 1 on main before batch D merges; Parts 2 and 3 on batch D's merged head, in that order; Part 4 last. Hot: `valve_store.py`, `thermal_model.py`, `coordinator.py`; one coordinator slot each.

- Carry: batch D (item oec-1): when it takes Part 1, move section 1's group sites to the owner and re-run its valve rows.
- Carry: R12-NZONE-LEARNER (item oec-2): `emitter_open_part` in `replay_params`; the quarter rule on every ratio behind a valve.
- Carry: R12-NZONE-CARD-DOCS (item oec-3): document the setting, the sources and the reasons.

**Not run**: any product test suite, the solver, the exponent in the product's step, the architecture score, wood tank and combi in the learner probe, the quarter rule, the states-disagree hold, the fading weight, the thermostat gate alone, the first value on the real house's settings. The probes read nothing from a real installation. My questions to the local seat (its settings, the outlet's level per state, the store balance) were open at handoff; an answer moves a number in section 2 or 5, not the shape.

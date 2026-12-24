# R12-OWNER-EMITTER-CONDUCTANCE: what the emitters really take from the store

Size L, hotfix class, severity high. No finder harness: owner report. Evidence: the measurements in the brief and the inbox (notes 1 to 9), and this note's probes (`proto/`).
Read at `origin/main` `dc1c2124` (v11.0.8); for zone groups at batch D `c74c9d8a` the zone learner `f988e0f2` and the zone forms `f756df06`.

**In short**

- One function owns every emitter's heat output, per zone and per kind. Its first value comes from the kind and size of the emitter, or, without a size, from the heat the zone needs. Never from the pump.
- Where today's figure is 0.667 kW/K, radiators get 0.05 to 0.08 and floors 0.19 to 0.33 in ordinary houses. Measured: 0.08 to 0.10 and 0.18 to 0.29.
- **A second defect, found on the way**: the forms ask for the emitter of each floor, but the model does not follow. It always puts one circuit in the upper floor's air and one in the lower floor's slab. In three of the four combinations heat goes to the wrong floor (section 3).
- **Part 1** (one day, on main): the right first values, for all four combinations. **Part 2**: each zone has its own emitters in the model, also mixed ones, and radiators their real curve. **Part 3**: a learner for each zone's total emitter strength. **Part 4**: the valve law reads its sensor.
- Nobody has to know a radiator's rating. A size is optional, and the learner takes over.
- It lands on today's one- and two-zone model first. Zone groups call the same functions; there is no second copy.
- Houses without a mixing valve keep every number in Part 1.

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

Only behind a throttling valve. Per circuit: `design heat / design difference`.

- Design heat: the *configured* loss times 36 K (21 °C inside, -15 °C outside), times the circuit's share. The learned loss scale stays out: its replays use this figure, so following it would be a loop.
- Design difference: 55 °C flow for radiators, 35 °C for floors, less 21 °C; for a floor also less what its slab needs above the room. Never under 5 K.
- Radiators get their value at half the design heat (0.85 of the full one), since Part 1 still uses one constant.
- The kind: in today's step the air circuit is always radiators and the slab circuit always floor heating, in all four combinations (the setup already gives a share of 0 or 1 where only one kind exists). So Part 1 needs no answer from the form. A one-zone house has everything on the slab and takes its stored answer, `lower_floor_emitter`; unanswered means floor. A zone group follows its `emitter_kind`.
- Part 2 adds the size (section 4), which then replaces the design heat.

`proto/start.py`, radiators and floor half each, kW/K:

| Loss, kW/K | Pump, kW heat | Today, each | Radiators | Floor |
|---|---|---|---|---|
| 0.12 | 20 | 0.667 | 0.054 | 0.191 |
| 0.18 | 20 | 0.667 | 0.081 | 0.326 |
| 0.18 | 7 | 0.233 | 0.081 | 0.326 |
| 0.35 | 20 | 0.667 | 0.158 | 1.029 |

The product's own step, pump off one hour, against a house with 0.08 and 0.15:

| Tank | Upper room, today | Upper room, new | Tank, today | Tank, new |
|---|---|---|---|---|
| 28 °C, 500 L | +0.52 K | -0.01 K | -3.8 K | -0.9 K |
| 38 °C, 500 L | +1.00 K | -0.03 K | -7.8 K | -2.7 K |
| 38 °C, 100 L | +0.15 K | -0.06 K | -2.3 K | -1.0 K |

The measured radiators, about 6 kW at 50 K excess, are 3.1 kW at 30 K; the first value for a loss of 0.18 is 2.75 kW. What remains is the floor circuit, which Part 3 learns. Design weather of -5 or -25 °C instead of -15 moves the value by about a third.

**After the update** the value is there in the first cycle, from settings already stored: no relearning gap. Two stored values were learned against the old curve:

- `flow_bias` (one number, K). The curve rises: at 0 °C from 24.4 to 32.5 °C in the example. On the first load, shift it by old curve less new curve at the present outdoor temperature, clamp as today, and mark the store so it happens once. No outdoor reading: wait. It reaches the plan only with the flow-curve COP option on.
- `house_heat_loss_scale` stays. It may be too high from lukewarm hours. That errs toward more heat, and its learner corrects it. The size is not measured: section 7's 40-day row does, and over 10 % is a stop.

## 3. Part 1, one pull request on main

1. The owner, the first value, the copies gone, the `flow_bias` shift.
2. **A ceiling on the written flow.** `_command_valve_target` sends `flow_target_for_indoor` to a real valve, bounded only by the entity's own range. The curve now rises, so hotter water would be ordered. Ceiling: 45 °C with a floor circuit behind the valve, else 55 °C (which kind sits where is read as in section 2), never above the pump's maximum outlet. In that mode the model's curve gets the same ceiling, or the plan counts on heat the valve does not pass.

**For R12-OWNER-CIRCULATION-PLANNING, not here.** Confirmed in the code: `space_pump_should_run` stops the pump named in "Heating circulation pump switch" when no heat is planned, it is 0 °C or warmer, and no zone is within 0.3 K of its minimum. No simulation module knows that, so the plan heats the rooms from the store while the water stands still. Proposed there as the first cure: a rail that keeps the pump on while the model's own draw (`_circuit_draw`, present state) is over 0.05 kW. Reality then follows the plan and the solver is untouched.

## 4. Part 2: every zone its own emitters

**The defect.** The emitter answers are read by `presets.py` and the setup, never by the model. The step puts the share `radiator_power_fraction` in the upper floor's air and the rest in the one slab, which heats only the lower floor. What `presets.py` stores, r being the upper floor's part of the area:

| Upper / lower | Stored share | What the model then does |
|---|---|---|
| Radiators / floor heating | r | Right |
| Floor heating / floor heating | 0 | All heat in the lower slab; the upper floor gets none |
| Radiators / radiators | 1 | All heat in the upper floor's air; the lower floor gets none |
| Floor heating / radiators | 1 - r | The radiators' heat goes to the upper floor, the slab's to the lower: exchanged |

Run on the product's step (`proto/combos.py`): on floor / floor the upper floor holds 0 % of the heat, on radiators / radiators the lower floor 0 %. The exchange between floors hides part of it in a real house.

**Cure.**

- The share means "the upper floor's part of the heat", in every combination. A stored share that equals the setup's 0, 1 or 1 - r for its combination is read as r in `from_config`; any other number is the user's and is kept. Nothing is rewritten in the store.
- `ThermalParameters` carries the kind of each floor from the stored answers. No answer: radiators above, floor below, today's bits.
- A radiator circuit heats its own floor's air. A floor circuit heats its own floor's slab. So an upper floor with floor heating gets a slab of its own: state `upper_slab_temperature`, mass 0.045 kWh/K and transfer 0.010 kW/K per m² of its area, as `presets.py` has them. The mass the setup put in that floor's air for it is taken out again where it is unchanged.
- A lower floor with radiators has no slab node. The setup's small "radiator loop" is not used by the model any more.
- `emitter_circuits(p)` returns a list of circuits: zone, kind, output law, node, whether it bypasses the valve, and **`water_moves`** (yes by default). At no, the circuit gives nothing. That last input is what R12-OWNER-CIRCULATION-PLANNING sets, per zone and per step. The two-zone step and the group step of batch D both loop over it, and `legacy_zone_groups` reads the kinds from it.

**Sites that equate a floor with a kind**, each to follow the choice:

| File | Where |
|---|---|
| `thermal_model.py` | `_two_zone_rates`, the valve delivery and its batch twin, both unvalved splits |
| `optimizer.py` | `_thermostat_demand_two_zone`, and the slab headroom that says only the lower floor has a slab |
| `sysid.py`, `slab_seed.py` | the held state; which floor a slab reading belongs to |
| `presets.py`, `topology.py` | the stored share; the check that calls the other combinations a contradiction |
| Batch D `zone_groups.py` | `legacy_zone_groups`: upper always direct, lower always slab, one zone always slab |
| `sensor.py`, the texts in all six languages, the card | "Lower floor (slab)", "radiator-heated upper floor", the upper box's fixed label, the slab sensor |

This part changes houses without a valve too, in the three wrong combinations only.

**Several kinds in one zone.** A zone's emitters are a list. Each entry has a kind and an optional size:

| Kind | Law | Heats | First value from |
|---|---|---|---|
| `radiators` | rated kW x (excess / 30 K)^1.3, excess being flow less room | the zone's air | 55 °C flow |
| `floor` | kW per K, linear | the zone's own slab | 35 °C flow |
| `fan_convectors` | kW per K, linear in flow less room | the zone's air | 45 °C flow |

- Without sizes, the entries of one zone share its design heat equally. With sizes on all of them, by size.
- Stored as one new optional key, `zone_emitters`: zone id to list. Absent: made from the two floor answers, or a group's `emitter_kind` (`direct` is radiators). So nothing is migrated now, nor when a kind is added. An unknown kind reads as radiators, with a repair notice.
- Fan convectors are in the stored format, the law and the forms from Part 2, with the fan taken as running. Their fan's state and speed are a later part of its own: an optional entity per zone, `water_moves`' sibling. Until then a stopped fan is error the learner averages over, and the form says so.
- The measured data cannot tell 1.3 from 1; the exponent is physics. With a loss of 0.18 the radiators have 0.066, 0.077 and 0.095 kW/K at 10, 17 and 34 K.

**What the planner gains.** The tank's temperature already costs COP in the plant. With the exponent it also buys more than proportional output, so the solver weighs the two by itself; no new cost term. The test: raising the store from 35 to 50 °C (room 21 °C) moves 2.5 times the radiator heat, not 2.1, and the plan heats earlier or hotter when that is what holds the minimum.

**What the exponent touches**, all in `valve_store.py` unless named:

- `valve_flow_set`: solve for the flow by a fixed number of repetitions (each shrinks the error about four times), one result for scalar and batch.
- `valve_hold_temperature`: the draw is no longer a straight line between its kinks; bisect inside the piece.
- `valve_top_equilibrium` and `sysid.py` `_held_equilibrium`: repeat the linear solve with the conductance at the last answer.
- `_substeps_and_loss` and `nzone_substeps`: 1.3 times the conductance at the hottest excess.
- The power is written once, for a float and for an array. The scalar step and its batch twin must agree to the bit; numpy does not promise that for a power, so the fixer proves it on both CPU types first.

**The size.** Always optional, one per entry: for radiators and fan convectors "Total output at 75/65/20 °C, kW" (50 K; times 0.515 at 30 K for radiators, 0.6 for fan convectors), for floors "Heated floor area, m²" (0.010 kW/K per m²). Without it, the design heat stands in. Changing a size or a kind clears what that zone learned.

## 5. Part 3: the learner

`emitter_learning.py`, new and pure. **One number per zone: its total emitter strength**, a factor on the zone's first values, for any number of zones. The kinds give only the first value and the law; in a mixed zone the proportion between its entries stays as entered.

```mermaid
sequenceDiagram
    participant C as coordinator (cycle)
    participant E as emitter_learning
    participant V as valve_store
    C->>E: tank, outlet, rooms, pump heat, circulation
    E->>E: add to the open window, or void it
    E-->>C: one value per zone, its uncertainty, the count
    C->>V: ThermalParameters
    V-->>C: emitter_circuits for plan, replays and sysid
```

**Source 1, the store: the total.** Heat put in, less standing loss, less what the tank gained, equals what the emitters took. Every term is tens of kelvin, so rooms read in 0.5 K steps are good enough; no room slope is used. A window closes after at least 1 h, once 0.5 kWh and 1 K of tank were drawn, and is dropped after 6 h. The slab is carried by the *measured* draw, never by the learned floor value: my first version did that, and its error fed itself to 7 times too high.

**Source 2, each zone's own use over a whole day: who got it.** For every zone with a thermometer, its loss, its exchange with the neighbours, its slab's gain and its gains from people say how much heat it used. Rooms change by several sensor steps' worth of heat in a day, not in an hour. The observation carries 30 % for a wrong loss, 70 % of the exchange for a wrong exchange, and half a sensor step at each end. The measured exchange, 0.2 to 0.3 against the configured 0.5, is why that second term is there; nothing learns the exchange.

**Source 3, for free**: a thermostat that reports closing. A closed zone draws a tenth, so the store's balance then shows the others.

**One law for all**: least squares starting from the first values (70 % uncertain), each bounded to 0.1 to 5 times its own. Its covariance is the published uncertainty. Weight fades so that a year-old window counts half.

**Never two learners on one unexplained difference.** The store balance contains no house loss, so the total competes with nothing. A zone's part and its loss ratio do compete. Hence: source 2 uses the configured loss times the house's level, never the learned ratio; and behind a valve with more than one circuit, a ratio learns only in windows where that zone's emitter gave under a quarter of its loss.

**Water temperatures.** Windows count at any temperature. A store charged by a fire or an immersion heater teaches as soon as that heat has stopped, with the pump off. For 35, 45 and 55 °C water the learner publishes the expected output with its uncertainty, and the average and hottest excess it has learned at. Away from the average, 0.1 uncertainty in the exponent is added. The learner row says "learned up to X °C water".

**Gates, all its own**:

- An outlet reading (`valve_outlet_temp_entity`, else `house_supply_temp_entity`). None: no learning, reason `no_outlet`.
- With a heat meter, all windows. Without, only windows with the pump off; they need no COP.
- A missing reading voids the window and the next opens 2 h later: outages and restarts.
- `water_moves` is no for every zone, or the pump entity reads off, or the house flow meter reads zero: the window is void. No for one zone: that zone counts as closed. Never guessed from temperatures.
- Hot-water movement in a combi store, unmetered heat going into the store (also a tank that rises with the pump off), a second source running, defrost, cooling.

**With other learners frozen, source 1 still learns.** Sun, open windows, away and comfort overrides freeze the others because of the room, which this balance does not contain. Source 2 obeys the loss learner's freeze.

**No pump-off state.** The latest measurement gives the radiators the same value with the pump on, off, and with the store heated by another source. As a guard, leftovers are kept by pump state: after ten windows of each, a difference over 30 % of the draw holds the values and reports `states_disagree`, with both figures.

`proto/learn.py`: own one-minute plant, readings every 5 min, rooms in 0.5 K steps, exponent 1.3, worst of three seeds. Radiators above, floor below. Error of the *total* at 35 °C and 55 °C water, store only:

| Case (10 days) | After 1 day, 35 °C | After 10 days, 35 °C | 55 °C |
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

The last row is why `water_moves` must be told, and why disagreement holds the values. The exponent row claims too little: the probe counted the exponent's uncertainty from the *hottest* excess it had seen. The product counts from the average one, and the fixer proves that the true value then lies within twice what is claimed.

`proto/zones.py`, all sources, 20 days, exchange truly 0.25, no thermostats unless said. Error of each zone's own value, upper then lower, and in brackets what the learner claims:

| Case | Radiators / floor | Floor / floor | Radiators / radiators | Floor / radiators |
|---|---|---|---|---|
| Null: first values right | -0.08, +0.02 (0.27, 0.11) | -0.01, 0.00 | -0.03, -0.01 | +0.01, -0.05 |
| Both truly 2 times bigger | -0.06, +0.03 | +0.01, -0.04 | -0.01, -0.02 | +0.03, -0.06 |
| Upper 1.5, lower 0.6 times | -0.05, +0.05 (0.16, 0.12) | -0.07, +0.06 | -0.02, 0.00 | -0.05, +0.05 |
| Same, exchange configured 0.5 | -0.22, +0.21 (0.22, 0.12) | +0.01, -0.06 | +0.11, -0.29 (0.12, 0.43) | +0.02, -0.16 |
| Same, lower floor not read | -0.09, +0.09 | -0.08, +0.07 | -0.04, +0.05 | -0.05, +0.06 |
| Same, upper loss configured 40 % high | +0.06, -0.05 | +0.01, -0.05 | +0.06, -0.17 | 0.00, -0.09 |
| Same, thermostats that report closing | +0.02, -0.07 | -0.05, +0.02 | -0.02, 0.00 | -0.14, +0.12 (0.06, 0.12) |
| Same, source 1 only | -0.34, +0.35 (0.61, 0.26) | -0.12, +0.12 | -0.27, +0.56 (0.47, 0.49) | -0.06, +0.08 |

Every zone comes within 0.1 where loss and exchange are configured right, and the error stays within about twice what is claimed.

**What it can tell apart when zones share one supply and one meter:**

- The *total* always, from the store or the meter.
- *Different kinds*, partly: a slab lags and radiators curve. On radiators / floor from the store alone it was 0.35 off and said 0.61.
- *Two like zones* not at all from the store: 0.56 off, said 0.49. What separates them is a thermometer in each zone, or thermostats that report closing at different times.
- *Kinds inside one zone* never. It does not try.

When it cannot, least squares moves the zones together: the total is right, and the proportion stays that of the first values. A zone whose claim is over 0.3 reports `total_only` and names what would help: `no_sensor` or `calling_unknown`.

**Why the outlet is required.** Without it the mixed temperature must come from the model's curve, and a real valve set otherwise gives a wrong value that looks certain. Total at 35 °C water, first values 1.8 times too high:

| Real valve | Outlet not read | Says | Outlet read |
|---|---|---|---|
| Close to the model's curve | -0.07 | 0.05 | -0.03 (from 2 times) |
| Fixed 32 °C, tank 12 K hotter | -0.57 | 0.06 | -0.03 |
| Fixed 50 °C | +1.28 | 0.06 | -0.01 |

Such a house keeps the first value, or the one from its size.

**Stored**: `emitter_output` (per zone id: value, first value, count, hottest excess; and the covariance) in the thermal learning payload; snapshots carry it. Added key only, no migration. **Shown**: a learner row per zone; value, uncertainty, source (`first_value`, `size`, `learned`), per zone, and reason in diagnostics.

## 6. Part 4: the valve law reads its sensor

The outlet reading corrects the curve, now that the output is right (before that it makes the prediction worse). Only where the plan does not command the valve (`manual`, `smart_read`):

- Outlet at least 2 K under the tank: the valve regulates. Shift = outlet less the model's curve.
- Else it is open, and the real curve is at or above the outlet. Shift = the larger of the last shift and outlet less curve.
- The shift is added to the curve at every step of the plan, within -15 to +25 K and never above the tank's maximum. In memory only. Unread or older than 60 min: 0, the result without the sensor to the bit.

The sensor's field (`valve_outlet_temp_entity`) shows only with a wood furnace today; it must also show with a throttling valve. Its present readers (`external_heat.py`, `wood_fuel.py`, `flow_anchor.py`) must not change on a house without wood: the fixer proves it.

Part 3 already needs the field shown, so that form change goes there.

## 7. Setups (D12) and tests

"Same" is the same bits as the base.

| Setup | Behaviour | Null control |
|---|---|---|
| No store; one tank without valve; combi without valve | Same, all parts | Pin fails if the no-valve branch is swapped |
| Valve, two zones, each of the four combinations | Each circuit heats its own floor; each zone learns | Radiators / floor: Part 2 with exponent 1 gives Part 1's bits. Floors alike and equal loads: both floors move alike |
| No valve, each of the four combinations | Part 2 moves the three wrong ones | Radiators / floor, or unanswered: same |
| Share changed by the user | Kept as entered | The setup's own number: read as r |
| Radiators only; floor only, one zone or two | No other kind's term anywhere; floor only has no exponent | True values equal to the first: each within 0.1 |
| One zone behind a valve: floor or unanswered; radiators | The floor's value; the radiators' value | Without a valve: same |
| Lower floor fed past the valve, its kind either way | Value per circuit; ceiling by what is behind the valve | Without a valve: same |
| Floor and radiators in one zone; radiators and fan convectors in one zone | Each entry heats its own node; one strength is learned | One kind listed twice at half size: that kind alone |
| Fan convectors in one zone | Linear on air, 45 °C | With 55 °C flow and exponent 1.3: radiators |
| `water_moves` no in one zone, in all | That zone gets nothing; the store only stands | Yes everywhere: same |
| Combi with valve | Learns outside hot-water movement | A draw in the window: no fold |
| Wood tank as its own store | Balance over both tanks if both are read | A fire, or one tank unread: no fold |
| Second source on the flow | Return temperature per circuit; not learned while it runs | Source off: the store law's bits |
| Zone groups: 1, 3 and 8, mixed kinds | One learned value per group, by the same module | Two floors stated as groups: the two-zone values |
| Groups, some calling | Window weighed by the open part; unknown: no fold | All calling: the plain window |
| No outlet; outlet lost | First value or size; shift 0 | Back: learns |
| No heat meter | Pump-off windows only | Meter: the same values |
| Circulation entity off; its reading lost | No fold | On: folds |
| Every sensor in 0.5 K steps | Total within 0.07, each zone within 0.1 | Fine sensors: same bounds |
| Old store, restart, snapshot restored | `flow_bias` shifted once, no jump at the second load | No valve: store unchanged |
| 40 days over the update | Loss scale back within 10 %; minimum held at least as well as before | First value equal to today's: same |

**Part 1's failing test**: section 2's product-step table in `tests/features_model.py`: over 0.5 K too warm before, under 0.1 K after. A solve in `tests/features_plan.py`: lukewarm 500 L store at 0 °C; replayed on the 0.08 house, the old plan falls below the minimum and the new one holds it. Ceiling and shift in `tests/features_cycle.py`, on a real coordinator.
**Part 2's failing test**: the four combinations, equal floors, valve and no valve, one day at constant heat: each floor's emitter heat equals its share to 1e-9. Today it is 0 for the upper floor on floor / floor.
**Goldens**: `valve_storage*.json`, `valve_upper_direct_slab.json` and `wood_two_tank*.json` may move, claimed with direction (tank hotter, radiators slower). One that moves without a valve is a defect. Parts 2 and 3 move `config_flow.json`.
**The real house**: the local seat re-runs its 34 pump-off windows and the pump-on windows at each part's head. Part 1's claim: mean error at one hour under 0.3 K, from 1.7 K.
**Mutation targets**: each design flow; the kind read per circuit; the share's re-reading per combination; the upper slab's node; the slab term; the configured, not learned, loss; the 5 K floor; the valve branch; the ceiling; the once-only mark; the exponent; each gate and window bound; the 2 h wait; the 2 K test and the `max` of the shift; the slab's measured draw; the quarter rule.
The new module is classified for `tests/closure.py`. No budget raise is planned.

## 8. One value with the zone learner (batch D)

- The zone learner owns each group's *loss*, this group the *output*. Loss replays read the output; the total never reads a loss. Source 2 reads only the configured loss and the level.
- `replay_params` in `zone_learning.py` divides `emitter_design_delta_t` by the open part. Behind a valve that field no longer sets the output. `ThermalParameters` gets `emitter_open_part` (1.0), the owner multiplies it in, and `replay_params` sets that.
- `emitter_share` keeps splitting the pump's heat without a valve. Behind one, output comes per group from the owner.

## 9. Rejected

- *Only a larger number than 15 K*: 0.08 needs 125 K, and it still follows the pump: 7 and 20 kW pumps in one house would differ 2.9 times.
- *Only another share*: the total is 0.3 to 0.4 measured against 1.33, so a share cures nothing.
- *Never above today's figure* (my first version): that is still the pump's nameplate, and 7 kW of pump would hold a floor below its size.
- *Turn every two-floor house into zone groups*: the order is today's model first, and the group step has other bits.
- *Fit it on the room's rise*: shares its evidence with loss, sun and slab, and an hour's change is below a 0.5 K step.
- *Learn the exponent*: at one house's water temperatures it cannot be told from the rated output; 1.3 is the usual figure, and 1.2 or 1.4 costs at most 10 % at 55 °C.
- *A pump-off value*: measured not to exist.
- *A learned number per kind inside a zone*: nothing there can tell them apart.

## 10. Order, hot files, carries

Part 1 on main before batch D merges. Then 2, 3, 4 in that order. Part 2 also on main if batch D is not merged by then; batch D then takes it by merge. Hot: `valve_store.py`, `thermal_model.py`, `coordinator.py`; one coordinator slot each.

**Shared code with the groups in flight:**

| Group | With Part 1 | Later |
|---|---|---|
| R12-NZONE-LEARNER, open part (`f988e0f2`) | **Yes, an edge.** `sysid.py`: it adds an early return in `_held_equilibrium`, beside my changed line, and a new `_held_groups` that uses `valve_ua(p)` times share. `zone_learning.py` `replay_params`: divides `emitter_design_delta_t`, which after Part 1 does nothing behind a valve, silently. Whichever lands second adapts both | Part 3: the quarter rule, `coordinator.py` |
| R12-NZONE-CONFIG-FLOW (`f756df06`) | **None.** It touches neither `valve_store.py`, `thermal_model.py` nor `sysid.py` | Part 2: `zone_answers.py` (`EMITTER_KINDS`, `_emitter`), `zone_flow.py`, `quick_setup.py`, `topology.py`, all texts: an edge there |

- Carry: batch D (item oec-1): when it takes Part 1, move section 1's group sites to the owner and re-run its valve rows.
- Carry: R12-NZONE-LEARNER (item oec-2): `emitter_open_part` in `replay_params`; the quarter rule on every ratio behind a valve. The configured exchange 0.5 against the measured 0.2 to 0.3 biases its ratios as well: this group gives the exchange no owner, the roster must.
- Carry: R12-OWNER-CIRCULATION-PLANNING (item oec-4): `water_moves` per zone and step is its input; the rail and the finding of section 3. A share between 0 and 1 is allowed, so a pump that runs with the heat pump stays continuous for the solver; `simulate_trajectory_batch` has no such factor today.
- Carry: R12-NZONE-CONFIG-FLOW (item oec-5): its `emitter` answer keeps one kind; `zone_emitters` is the place for more.
- Carry: R12-NZONE-CARD-DOCS (item oec-3): document the sizes, the sources and the reasons.

**Not run**: any product test suite, the solver, the exponent and mixed zones in the product's step, fan convectors, more than two zones in the learner probe, the `total_only` report, the architecture score, wood tank and combi in the learner probe, the quarter rule, the states-disagree hold, the fading weight, the thermostat gate alone, the first value on the real house's settings. The probes read nothing from a real installation. My questions to the local seat (its settings, the outlet's level per state, the store balance) were open at handoff; an answer moves a number in section 2 or 5, not the shape.

# R12-OWNER-EMITTER-CONDUCTANCE: what the emitters really take from the store

Size XL, hotfix class, severity high. No finder harness: owner report. Evidence: the measurements in the brief and the inbox, and the probes in `proto/`.
Read at `origin/main` `dc1c2124` (v11.0.8); for zone groups at batch D `c74c9d8a`, the zone learner `f988e0f2` and the zone forms `f756df06`.
Revision 2, after the verdict `2f0eaa7e` on `7c813fbe` and the orders of 25 December. Paths are under `custom_components/heatpump_optimizer/`. Longer than two pages, because the orders ask for the reader census and the matrix here.

**In short**

- Today's figure (pump nameplate over 15 K) makes emitters 3 to 10 times too strong in the measured house. In my closed-loop probe that house spends 102 kelvin-hours of 72 h under its 20 °C minimum.
- **The lower first value must not be applied at once.** It helps most houses, but it leaves two of twelve probed setups worse off by the owner's measure of 25 December: a one-zone house with large radiators, and large emitters with a direct slab. Revision 1 would have done that.
- So Part 1 starts every house at today's value and moves towards the first value only as the house's own tank shows it. In the probe the measured house moved after 6 hours, and the large-emitter house stayed near today's (position 0.2 of 1). No setup got worse.
- Without the readings that show it, the house stays as today, bit for bit, and diagnostics say why.
- **Part 1** can be built and merged alone. **Part 2**: every zone its own emitters, and a slab for each floor that has floor heating. **Part 3**: a learner per zone. **Part 4**: the valve law reads its sensor.
- The three revise points are cured in sections 2, 3 and 4. Every further reader of the slab and of the emitter figure is listed in section 5.

## 1. Owner

`valve_store.py`. New: `emitter_circuits(p)`, each circuit's conductance, kW/K. `valve_ua` and `two_zone_uas` become reads of it. Each circuit has two end points:

- `today`: the nameplate formula, kept as it is.
- `first`: section 2.

`ThermalParameters.emitter_evidence` (0 to 1, default 0) says where between them the house is: `today^(1-e) * first^e`, per circuit. At 0 the owner returns today's expression itself, not a power, so the bits are the same.
Without a throttling valve the owner always returns `today`: there the figure only bounds the hottest flow.

## 2. The first value

Per circuit: the output wanted is `design heat / design difference`, kW/K.

- Design heat: the *configured* loss times 36 K (21 °C inside, -15 °C outside), times the circuit's share. The learned loss scale stays out, because its replays use this figure.
- Design difference: 34 K for radiators (55 °C flow), 14 K for floors (35 °C flow). Radiators get 0.85 of it, their conductance at half load.
- **In series.** A circuit that heats the room through a slab or a loop of transfer `k` gets the emitter value that gives the wanted output *together with* `k`: `ua = want * k / (k - want)`. This one line serves the floor circuit, a one-zone floor and one-zone radiators.
- **A loop too weak.** Where `k` is under 4/3 of what is wanted, no sensible emitter value reaches it: `ua` stops at 4 times the wanted output. The model then gives less than intended, which is what the configured transfer says, and diagnostics report `loop_too_weak`. Part 2 removes the case: radiators then heat the room's air directly.
- **The kind.** In two zones the air circuit is radiators and the slab circuit is floor heating, as the step has them today. **One zone needs its stored answer, so Part 1 adds `lower_floor_emitter` to `ThermalParameters`** (only the first value reads it). Unanswered means floor.

`proto/start.py`, one zone, 20 kW nameplate, loop from `presets.py`, curve at -15 °C:

| House | Kind | Wanted, kW/K | In series | Curve today | Curve, first value | Loop left out (revision 1) |
|---|---|---|---|---|---|---|
| 120 m², 0.12 kW/K | radiators | 0.108 | 0.108 | 42.2 | 60.9 | 78.9 |
| 150 m², 0.18 | radiators | 0.162 | 0.162 | 47.5 | 60.9 | 82.5 |
| 200 m², 0.35 | radiators | 0.316 | 0.304, loop too weak | 62.0 | 62.5 | 92.4 |
| 150 m², 0.18 | floor | 0.463 | 0.463 | 30.2 | 35.0 | 39.3 |

60.9 °C is 55 °C divided by the 0.85; Part 2's exponent brings it to 55. Two zones, radiators and floor half each: loss 0.12 gives 0.054 and 0.191; 0.18 gives 0.081 and 0.326; 0.35 gives 0.158 and 1.029 kW/K, whatever the pump.

## 3. Part 1: one pull request on main, buildable alone

**3.1 The evidence.** A pure module, `emitter_evidence.py`, fed once per cycle with readings.

- A window closes after at least 1 h, when the emitters have drawn 0.5 kWh and as much as 1 K of tank holds. It is dropped after 6 h.
- Drawn = the tank's fall, plus the pump's heat into it, less the standing loss. No room slope is used, so 0.5 K room sensors do.
- Eleven positions between `today` and `first` each predict the draw from the outlet, the room and the modelled slab. The slab is carried by the measured draw. Each window adds to each position's score; the error allowed is 30 % of the draw and 25 % of the pump's heat.
- The house moves to the best position after 3 windows, when it beats the present one by 3 in log likelihood. That is about 20 to 1.
- It can never leave the span between the two values. What lies outside is for Part 3.

**Needs**: a throttling valve; a tank reading; an outlet reading (`valve_outlet_temp_entity`, else `house_supply_temp_entity`, which the form already shows on every install, so Part 1 changes no form); the pump's heat from a heat meter or from measured power times COP. Without either, only hours with the pump off count.
**A window is void** on a missing reading and for 2 h after, on hot-water movement in a combi store, a second source or a fire running, defrost, cooling, a circulation entity that reads off, or one of two modelled tanks unread.
**Stored** in the thermal learning payload: position, the eleven scores, count, and the two end points they were scored on. When an end point changes (loss, share, kind, nameplate) it starts again at today's value. Added key only.
**Shown** in diagnostics: position, count, both values, and the reason it stands still: `no_valve`, `no_outlet`, `no_tank`, `combi`, `direct_slab`, `no_pump_heat`, `collecting`.

**3.2 Written and planned flow are one.** `flow_target_for_indoor` loses its test on `slab_fed_direct`. Every throttling layout asks `valve_flow_set`, which already has the direct-slab branch the plan uses; only a house without a valve reaches the last branch. `sysid.py` `_valve_regulates` gets the same answer. `proto/start.py`, target 21 °C:

| Outdoor, direct slab | Written if left as it is | Written, cured | Planned |
|---|---|---|---|
| 10 °C | 22.48 | 25.87 | 25.87 |
| 0 °C | 23.84 | 30.29 | 30.29 |
| -15 °C | 25.86 | 36.93 | 36.93 |

The single-tank valve is equal in all six cases too. At today's value the cure changes nothing (22.48, 23.84, 25.86).

**3.3 A ceiling on the written flow.** 45 °C with a floor circuit behind the valve, else 55 °C, and never above the pump's maximum outlet. It is never lower than what today's value would write, so it can only limit the rise. In `smart_write` with a flow target the model's curve gets the same ceiling.

**3.4 The pump's own set-point.** `pump_arbiter.py` `_flow_target` writes the curve plus the learned `flow_bias` when no duty is planned (35 °C or the curve, whichever is higher). At each move of the position `flow_bias` shifts by the old curve less the new one at the present outdoor temperature, clamped as today. So this written value does not jump. No outdoor reading: the move waits.

**3.5 The direct slab stays at today's value in Part 1**, by name (`direct_slab`). The probe below shows why.

### Before and after

`proto/rows.py`: the product's solver (24 h horizon, re-solved every 6 h) against an own plant with one-minute steps, its own emitters with the exponent, its own valve curve, rooms read in 0.5 K steps and the pump's heat read 15 % too high. 72 h, -6 to +2 °C, minimum 20 °C, maximum 23 °C. "Noise" is today again with the tank 0.2 K warmer.

**The one number** (`proto/score.py`, owner decision of 25 December): the bill, plus the comfort terms from the solver's own `_comfort_terms` on the plant's true floors, less the end heat at what it costs to make again. Worse means it rises by more than the noise row. Comfort is taken once an hour, as in these solves. The product has no factor for step length, so at its 15 minutes comfort weighs about four times more.

Each cell: today / noise / first value at once / evidence.

| Setup | The one number | Of it the bill | Under 20 °C, Kh | Over 23 °C, Kh | Starts | Position |
|---|---|---|---|---|---|---|
| Measured house, 500 L | 5422.2 / 5449.4 / 797.8 / 965.5 | 89.8 / 89.4 / 109.9 / 115.3 | 102.1 / 102.5 / 30.0 / 34.6 | 0.00 / 0.00 / 0.00 / 0.00 | 13 / 11 / 7 / 5 | 1.0 |
| Large emitters, today's figure right | 159.1 / 163.4 / 142.7 / 107.6 | 96.9 / 96.9 / 139.3 / 97.1 | 3.9 / 4.3 / 0.0 / 0.6 | 0.00 / 0.00 / 0.00 / 0.00 | 11 / 13 / 5 / 13 | 0.2 |
| One zone, floor | 96.6 / 96.0 / 95.9 / 96.6 | 92.2 / 92.2 / 92.2 / 92.2 | 0.0 / 0.0 / 0.0 / 0.0 | 0.00 / 0.00 / 0.00 / 0.00 | 9 / 8 / 9 / 9 | 0.0 |
| One zone, radiators | 414.7 / 400.6 / 113.4 / 122.5 | 103.4 / 103.7 / 103.1 / 103.3 | 12.5 / 11.7 / 0.4 / 0.8 | 0.00 / 0.00 / 0.00 / 0.00 | 12 / 13 / 13 / 12 | 0.9 |
| Measured, direct slab | 3732.7 / 3452.8 / 325.6 / 351.8 | 97.4 / 96.2 / 120.4 / 134.1 | 82.4 / 78.6 / 8.1 / 8.7 | 0.00 / 0.00 / 15.33 / 15.30 | 6 / 11 / 3 / 5 | 1.0 |
| Measured, flow written | 56687.2 / 56693.5 / 4606.6 / 7486.4 | 111.7 / 118.1 / 112.3 / 114.0 | 303.7 / 303.7 / 92.5 / 125.9 | 0.00 / 0.00 / 0.00 / 0.00 | 5 / 5 / 5 / 7 | 1.0 |
| Large emitters, direct slab | 121.2 / 127.1 / 166.4 / 107.1 | 91.9 / 92.0 / 139.6 / 96.7 | 1.9 / 2.2 / 0.0 / 0.5 | 0.00 / 0.00 / 4.55 / 0.00 | 10 / 11 / 6 / 9 | 0.3 |
| Large emitters, flow written | 539.5 / 526.4 / 138.4 / 366.3 | 106.6 / 107.6 / 122.8 / 105.0 | 21.8 / 21.4 / 0.0 / 13.9 | 0.00 / 0.00 / 0.00 / 0.00 | 11 / 10 / 6 / 11 | 0.2 |
| One zone, large radiators | 105.1 / 105.6 / 109.7 / 105.1 | 104.1 / 104.8 / 109.3 / 104.1 | 0.0 / 0.0 / 0.0 / 0.0 | 0.00 / 0.00 / 0.00 / 0.00 | 10 / 10 / 10 / 10 | 0.0 |
| Small pump, today's floor value too low | 4040.7 / 3892.7 / 1673.7 / 2855.2 | 145.3 / 145.1 / 171.2 / 158.3 | 86.7 / 84.9 / 49.5 / 70.4 | 0.00 / 0.00 / 0.00 / 0.00 | 4 / 5 / 1 / 2 | 0.8 |
| Measured, 100 L | 3802.6 / 3756.3 / 957.5 / 1157.6 | 113.3 / 113.2 / 137.5 / 137.9 | 83.8 / 83.2 / 33.7 / 39.1 | 0.00 / 0.00 / 0.00 / 0.00 | 5 / 8 / 1 / 1 | 1.0 |
| Measured, hot water | 5254.3 / 5327.8 / 778.4 / 833.2 | 98.1 / 100.1 / 126.6 / 129.1 | 100.3 / 101.2 / 28.9 / 30.6 | 0.00 / 0.00 / 0.00 / 0.00 | 10 / 14 / 3 / 4 | 1.0 |

The two direct-slab rows let the evidence in, against 3.5, to show what it would do.

What it shows:

- **With evidence no setup is worse.** Eight of the ten where Part 1 lets it in gain far more than the noise. One-zone floor and one-zone large radiators do not move.
- **The first value at once** is worse for one-zone large radiators (+4.6, noise 0.6) and for large emitters on a direct slab (+45.2, noise 5.8). For large emitters with two zones it is better than today, but it costs 142.7 where evidence reaches 107.6, because the bill rises from 97 to 139.
- **Evidence costs a little time.** In every measured house, and for the small pump, the first value at once ends better, most of all with the flow written (4607 against 7486). Evidence waits 6 to 12 hours, and later the plan starts from a colder house. That is the price of not knowing the house.
- **The direct slab stays at today's value** although its number improves. In the measured house its hottest floor goes over the 23 °C maximum, 15.3 Kh against none today, and a limit broken is never bought with money. Its lower floor takes raw tank water, so a tank warmed for the upper floor probably overheats it. I did not trace which limit the solver applies there; Part 2 owes that before it lets the layout in.
- The hot water's lowest temperature is the same in all runs. Starts fall or stay within the noise row's spread, except the measured house with the flow written: 7 against 5.
- The measured houses still spend 31 to 126 Kh under the minimum. I did not split what is left by cause. One constant for radiators and the ceiling on the written flow are the likely ones; Parts 2 and 3 take up the first.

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

- The share means "the upper floor's part of the heat", in every combination. A stored share that equals the setup's 0, 1 or 1 - r for its combination is read as r in `from_config`; any other number is the user's and is kept. A stored 0 or 1 is read as r in every combination, so one left behind by an older emitter answer does no harm; the form offers no floor without emitters. Nothing is rewritten in the store.
- `ThermalParameters` carries the kind of each floor from the stored answers. No answer: radiators above, floor below, today's bits.
- A radiator circuit heats its own floor's air. A floor circuit heats its own floor's slab. So an upper floor with floor heating gets a slab of its own: state `upper_slab_temperature`, mass 0.045 kWh/K and transfer 0.010 kW/K per m² of its area, as `presets.py` has them. The mass the setup put in that floor's air for it is taken out again where it is unchanged.
- A lower floor with radiators has no slab node. The setup's small "radiator loop" is not used by the model any more, and one-zone radiators heat the room's air the same way.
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

**One list of slabs.** `thermal_model.py` gets `slabs(p, state)`: for each slab its name, mass, transfer, temperature, the floor it heats, that floor's loss, its part of the gains, and its cap key. No upper slab: one entry, today's. Every reader of stored heat below loops over it, so a new reader cannot forget one. A shape test fails on `slab_thermal_mass` or `slab_temperature` read outside a short list of allowed functions.

**Each reader of stored heat, and its treatment** (verdict point 3). Every line number is at `dc1c2124`.

| Reader | Today | Upper slab in Part 2 |
|---|---|---|
| `optimizer.py:3521-3545` `slab_settlement_cap` | Sized by the lower floor's loss and gains | One cap per slab, sized by its own floor's loss, its share of the gains and room heat, its own transfer. The lower one keeps its bits |
| `optimizer.py:6113-6190` `_settlement_caps` | Key `slab` | Second key `upper_slab`. The tank's cap, where it is no store, takes the higher of the two |
| `optimizer.py:3996-4006`, `:4033` end-of-horizon stores and their end temperatures | Upper, lower, slab | Fourth store, own cap, survival 1.0 |
| `optimizer.py:6503-6540` `_stored_thermal_energy` | Same three | Fourth term, same cap |
| `optimizer.py:924-980` `_settlement_schedule` | Unpacks (room, slab, upper, lower) | `trajectories` becomes a named tuple with `upper_slab`; it sets that state at every step |
| `optimizer.py:4167`, `:5559-5578`, `:5618`, `:5763`, `:5803`, `:6009`, `:6053` | Pass that tuple on | Pass the named tuple |
| `optimizer.py:1040-1054` `_held_zones` | One slab at its steady offset | Each slab at its own floor's steady offset |
| `optimizer.py:1258-1312` `_thermostat_demand_two_zone` | Upper by air, lower by slab | Each floor by its kind: the air rule or the slab rule, both already there |
| `battery.py:285-318` | Component `slab` | Component `upper_slab`, own cap |
| `thermal_model.py:635-648` `envelope_thermal_mass` | Zones and slab | Adds the upper slab. The mass left the floor's air, so the sum is the same as today |
| `valve_store.py:208-226` `direct_limits` | Radiator share bounded by the air, the rest by the slab | Each circuit bounded by the mass it heats |

`proto/slabs.py`, today's product: 1 kWh in the lower slab counts 1.00 kWh at the horizon's end; in the upper floor's emitter mass it counts **0.00**, since air is capped at the target. With one cap per slab both count 1.00, with equal caps (23.24 °C) on equal floors.
**Test**: two like floors with floor heating. Put 1 kWh in either slab: the end-of-horizon term, `_stored_thermal_energy`, the settlement row and the battery view each change alike to 1e-9. With unequal floors, each slab stops counting at its own floor's cap.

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

## 5. Every other reader, over the whole package

Searched by shape in all Python files, the card, the services and the forms: names (`slab_*`, `emitter_*`, `valve_ua`, `two_zone_uas`), the product of nameplate power and COP, tuples and arrays that carry a slab, the key `"slab"`, sums of house mass, and text that ties a floor to a kind.

**The slab** (those of section 4's table not repeated)

| Reader | Treatment |
|---|---|
| `thermal_model.py` state (`:1982`), `_two_zone_rates`, `simulate_trajectory`, its batch twin, the hot-water twin, `_seeded_tracks` | New state and one more track. The batch dictionary gets a key, the returned tuples a last field |
| `thermal_model.py` `_substeps_and_loss` (`:4225-4262`) | One more rate in the stability count: (transfer + emitter) / mass |
| `thermal_model.py` `_direct_two_zone_excess`, `valve_store.py` `_valve_draw_circuits`, `two_zone_lift`, `lift_delivery` | Node read from the circuit |
| `valve_store.py` `valve_flow_set`, `valve_top_equilibrium`; `sysid.py` `_held_equilibrium` | Upper circuit in series with its slab; one more unknown in each linear solve |
| `thermal_model.py` `update_slab_from_return_temp`, `slab_seed.py`, the sensor map in `coordinator.py:1664` | The floor-return reading belongs to the lower slab where there is one, else to the upper. The other slab is modelled only |
| `coordinator.py` `_propagated_slab`, `:6731-6750`; `slab_keep.py`; `store.py:795` | Both slabs carried and kept. Added key `upper_slab_c`, no migration |
| `sysid.py` slab fit (`:626-697`, `:719-775`, `:904-920`, `:1017`, `:2664-2758`) | The fit stays one pair of factors, on mass and on transfer, put on both slabs alike. One sensor cannot tell two slabs apart |
| `fabric_learning.py` `slab_prior`; `coordinator.py` `_async_learn_lower_floor_loss` | Replays start from both slabs |
| `optimizer.py` `slab_temp_trajectory`; `coordinator.py:7675`; `payload.py:859`; `sensor.py:872-892`; `climate.py:230` | `slab_temperature` stays the lower floor's slab, or the upper's where only that exists. A second key only where there are two |
| `presets.py:225-285` | Upper slab's mass and transfer from the upper floor's area; taken out of its air |
| `coordinator.py:10748` battery view | Passes both caps |
| `heat_energy.py` `slab_space_split`; `optimizer.py` `_house_ua_kw_per_c`, `hold_demand_kw`; `topology.py:1544` | None needed: hot water against heating, the whole house's loss, an entity-name list |
| `accuracy.py`, `ledger.py`, `away.py`, `boost.py`, `early_cutoff.py`, `notifier.py`, `price_tiles.py`, `diagnosis.py`, `learner_progress.py`, `quick_setup.py` | Comments or text only |
| Solver gradient | None by hand: finite differences over the batch twin |

**The emitter figure**

| Reader | Part 1 |
|---|---|
| `valve_store.py` `valve_ua`, `two_zone_uas`; through them `single_valve_rates`, `valve_flow_set`, `two_zone_flow_set`, `_valve_draw_circuits`, `valve_hold_temperature`, `valve_top_draw`, `valve_top_equilibrium`, `valve_charge_demand`, `two_zone_lift` | Reads of the owner |
| `thermal_model.py:2285`, `:4230`, `:4254`, `:4472`: step, stability count, batch twin | Same |
| `thermal_model.py:3476-3483` | No-valve houses only (section 3.2): today's number |
| `valve_store.py` `direct_limits` | No-valve houses only: today's number |
| `sysid.py:241` `_held_equilibrium`, own copy of the formula | The owner |
| `sysid.py:289` `_valve_regulates`; `coordinator.py:7570`, the valve write | Through `flow_target_for_indoor` (3.2) |
| `flow_lift.py` `curve_supply_temp`; then `thermal_model.py` `curve_flow_temp`, `pump_arbiter.py:849` (a write), `coordinator.py:1002-1014` (the `flow_bias` learner) | Curve moves; bias shifts (3.4). Behind a valve the plan prices the tank, not this curve |
| `optimizer.py:1096`, `:1154-1160`, `:1195`, `:1341`: the reference thermostat | Moves with the plan, so the savings row compares like with like |
| `valve_store.py:343`, `:701`: 15 K as the circuit's design spread under a second source | The circuit's own 34 or 14 K, by the same position as the conductance |
| `process_plant.py:372`, the card's flows | Unchanged: that is the pump's water flow |
| `optimizer.py:1037`, `heat_energy.py:568` | Nameplate only, no emitter: unchanged |

**A floor tied to a kind** (Part 2): `topology.py:886-899` (other combinations counted as contradictions), the card's fixed "Lower floor (slab)" and slab glyph, the texts in all six languages, and section 4's list.

## 6. Part 3: the learner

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

**One law for all**: least squares starting from the values Part 1's evidence has reached (70 % uncertain). It replaces that evidence, and reads its stored position once, each bounded to 0.1 to 5 times its own. Its covariance is the published uncertainty. Weight fades so that a year-old window counts half.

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

Such a house keeps today's value, or the one from its size.

**Stored**: `emitter_output` (per zone id: value, first value, count, hottest excess; and the covariance) in the thermal learning payload; snapshots carry it. Added key only, no migration. **Shown**: a learner row per zone; value, uncertainty, source (`first_value`, `size`, `learned`), per zone, and reason in diagnostics.

## 7. Part 4: the valve law reads its sensor

The outlet reading corrects the curve, now that the output is right (before that it makes the prediction worse). Only where the plan does not command the valve (`manual`, `smart_read`):

- Outlet at least 2 K under the tank: the valve regulates. Shift = outlet less the model's curve.
- Else it is open, and the real curve is at or above the outlet. Shift = the larger of the last shift and outlet less curve.
- The shift is added to the curve at every step of the plan, within -15 to +25 K and never above the tank's maximum. In memory only. Unread or older than 60 min: 0, the result without the sensor to the bit.

The sensor's field (`valve_outlet_temp_entity`) shows only with a wood furnace today; it must also show with a throttling valve. Its present readers (`external_heat.py`, `wood_fuel.py`, `flow_anchor.py`) must not change on a house without wood: the fixer proves it.

Part 3 brings that form change, since its zones can need the outlet itself.

## 8. Combination matrix and tests

From `topology.py`, `config_flow.py`, `const.py`, `mixing_valve.py` and `presets.py`; population `check_scopes.py --population`: 236 levels, 27 477 pairs. **Not offered at this commit**: zone groups (batch D brings them), a pump per zone, a selectable `slab_shunt` layout, fan convectors, planned cooling. "Same" is the base's bits. T1: `tests/features_model.py`. T2: `tests/features_plan.py`. T3: `tests/features_cycle.py`.

| Setup | Part 1 | Test | Parts 2 and 3 |
|---|---|---|---|
| No valve: one zone, two zones, no store, buffer, wood into it | Same | T1, every golden without a valve | Part 2 moves only the three wrong combinations |
| Valve, two zones, radiators / floor, both readings | Evidence; plan follows | T2: `rows.py` rows `measured`, `large_emitters`, `small_pump`, `measured_100L` | Own learner per zone |
| Valve, two zones, floor / floor or radiators / radiators | One circuit, all heat; evidence for it | T1 | Own slab or air per floor |
| Valve, two zones, floor / radiators | Evidence on the total; floors still exchanged as today | T1 | Cured |
| Valve, one zone, floor, radiators, or unanswered | Series value by the stored answer | T1: `start.py` table; T2: rows `one_*` | Radiators heat the air; loop gone |
| Direct slab, any mode | Same, reason `direct_slab`; written equals planned at any position | T1: 3.2's table with the position forced to 0, 0.5 and 1 | Re-tested with own slabs before it is let in |
| Valve set by hand, or read only | Nothing written; plan only | T3 | Part 4 |
| Valve written, room target | Written value is the plan's room target, no curve | T3 | Same |
| Valve written, flow target, two zones | Curve and ceiling | T3; T2: rows `*_flow_write` | Exponent |
| The same, one zone | Refused as today | T3 | Same |
| 4-way valve, wood tank, return into its bottom | Balance over both tanks if both are read and no fire burns; else same | T1: a fire gives no fold | Same rule |
| Wood folded into the pump's tank | Void while burning and for 2 h after | T1 | Same |
| Combi store, all types | Same, reason `combi` | T1 | Part 3 learns outside draws |
| Hot water in its own tank, or off | Heat to hot water is not counted | T2: row `measured_hot_water` | Same |
| Second source on the flow | Void while it runs; spread per circuit | T1: source off gives the store law's bits | Same |
| Heat curve, supply set-point, frequency, on/off switch | Through the plan only; fallback set-point by 3.4 | T3: one case each | Same |
| Cooling mode | Void; nothing written | T3 | Same |
| Outlet, tank, meter, power, circulation entity: each present and absent | 3.1's needs; absent means same or pump-off hours only | T1: one case each, reason checked | Section 6's gates |
| Lower-floor thermometer or floor return absent | Works: the total needs neither | T1 | `total_only` |
| A thermostat closes circuits, nobody says so | Looks like weak emitters: never past the first value | T1: position capped at 1 | Section 6 |
| Valve with flow target and a fallback hold | No jump at a move | T3 | Same |
| Update, restart, snapshot restored, settings changed | Position kept; new end points start at today | T3 | Seeded from Part 1 |
| Zone groups: 1, 3 and 8 groups, mixed kinds, one pump or several, some calling (batch D) | Same until the learner takes the owner | Batch D's valve rows re-run | One strength per group, same module |
| Several kinds in one zone, fan convectors | Not offered | None | Section 4 |

**Null control**: evidence never fed gives byte-identical plans and writes in every row (T2 over the generality matrix's vectors, T3 for writes).
**Before and after, every row**: `rows.py` becomes `dev/audit/harnesses/r12_emitter_rows.py`, extended to the rows it lacks. Each row is judged by section 3's one number, at the product's own step length, with hours under the minimum, overshoot, starts and hot water beside it. A row worse than its noise, or with hot water missed or the maximum broken where today keeps it, blocks the merge or stays at today's value by name.

**Part 1's failing test, first**: (a) 3.2: written equals planned on the direct slab, position 1. (b) one-zone radiators: emitter and loop in series give the wanted output to 1e-9, and the too-weak loop gives its stated part. (c) 24 h of synthetic windows of the measured house: position 1; of the large-emitter house: under 0.3; the plan replayed on each house holds the minimum at least as well as before.
**Part 2's failing test**: four combinations, equal floors, valve and no valve, one day at constant heat: each floor's emitter heat equals its share to 1e-9; today it is 0 for the upper floor on floor / floor. Then section 4's equal-heat test. Then an emitter answer changed after setup: a share of 0 or 1 left from the old combination is read as r; the user's own number is kept.
**Parts 2 and 3** change labels, the slab sensor and learner rows on the card. Previews in light and dark, desktop and mobile, for each setup, are due before approval.
**Goldens**: in Part 1 none move, since no golden feeds evidence; one that moves is a defect. Part 2 moves houses without a valve in the three wrong combinations, claimed with direction. Parts 2 and 3 move `config_flow.json`.
**The real house**: the local seat re-runs its windows at each part's head. Part 1's claim: position 1 within two days of readings, and a mean error at one hour under 0.3 K, from 1.7 K.
**Mutation targets**, Part 1: the series term, the 4 times stop, the 0.85, the kind of one zone, position 0's exact bits, the 3 windows, the 3 in likelihood, the draw's three terms, each void rule, the 2 h wait, the ceiling's `max`, the sign of the bias shift, the direct-slab stay, the end-point check. Part 2: the share's re-reading, the upper slab's node, each row of section 4's table. Part 3: the slab term, the configured loss, each gate, the quarter rule. Part 4: the 2 K test and the `max` of the shift.
The new modules are classified for `tests/closure.py`. No budget raise is planned.

## 9. One value with the zone learner (batch D)

- The zone learner owns each group's *loss*, this group the *output*. Loss replays read the output; the total never reads a loss.
- `replay_params` in `zone_learning.py` divides `emitter_design_delta_t` by the open part. At position 0 that still works; past it, it does nothing, silently. `ThermalParameters` gets `emitter_open_part` (1.0), the owner multiplies it in, and `replay_params` sets that.
- `emitter_share` keeps splitting the pump's heat without a valve. Behind one, output comes per group from the owner.

## 10. Rejected

- *The first value at once* (revision 1): worse in two of twelve setups; section 3's table.
- *Hold the house at today's value where the two values are close*: the small-pump house then loses all of its gain.
- *Never lower than today, or a fixed half step*: leaves the measured house cold; nothing in the settings tells the two houses apart.
- *Start from Home Assistant's history*: the package reads it only for the debug replay, and the live evidence needs hours, not weeks.
- *Parts 1 and 3 in one release*: possible, but Part 3 needs Part 2's circuits. The evidence is the small piece that makes Part 1 safe alone.
- *Only pump-off windows*: one window in three cold days in the probe.
- *Only a larger number than 15 K, or another share*: still follows the pump; the total is 0.3 to 0.4 against 1.33.
- *An upper slab kept in the floor's air mass*: its heat counts nothing at the end of the plan (section 4).
- *Every two-floor house as zone groups*: the order is today's model first, and the group step has other bits.
- *Fit on the room's rise; learn the exponent; a pump-off value; a number per kind inside a zone*: the evidence is shared, too weak, measured not to exist, or cannot be told apart.

## 11. Order, hot files, carries

Part 1 on main before batch D merges, then 2, 3, 4. Part 2 also on main if batch D is not merged by then; batch D then takes it by merge. Hot: `valve_store.py`, `thermal_model.py`, `coordinator.py`; one coordinator slot each.

| Group | With Part 1 | Later |
|---|---|---|
| R12-NZONE-LEARNER, open part (`f988e0f2`) | **Yes, an edge.** `sysid.py`: its early return in `_held_equilibrium` sits beside my changed line, and `_held_groups` uses `valve_ua(p)` times share. `zone_learning.py` `replay_params` (section 9). Whichever lands second adapts both | Part 3: the quarter rule, `coordinator.py` |
| R12-NZONE-CONFIG-FLOW (`f756df06`) | **None** | Part 2: `zone_answers.py`, `zone_flow.py`, `quick_setup.py`, `topology.py`, all texts: an edge there |

- Carry: R12-NZONE-LEARNER (item oec-1): the group sites take their output from the owner (`valve_store.py`, three uses of `valve_ua(p) * zones.emitter_share`; `zone_physics.py` `nzone_substeps`) and its valve rows are re-run. The roster assigns another group if this one no longer owns those files.
- Carry: R12-NZONE-LEARNER (item oec-2): `emitter_open_part` in `replay_params`; the quarter rule on every ratio behind a valve. The configured exchange 0.5 against the measured 0.2 to 0.3 biases its ratios as well: this group gives the exchange no owner, the roster must.
- Carry: R12-OWNER-CIRCULATION-PLANNING (item oec-4): `water_moves` per zone and step is its input. Confirmed in the code: `space_pump_should_run` can stop the circulation pump while the plan lets the store heat the rooms. Proposed first cure: keep the pump on while the model's own draw is over 0.05 kW. `simulate_trajectory_batch` has no such factor today.
- Carry: R12-NZONE-CONFIG-FLOW (item oec-5): its `emitter` answer keeps one kind; `zone_emitters` is the place for more.
- Carry: R12-NZONE-CARD-DOCS (item oec-3): document the sizes, the sources and the reasons.

**Not run**: any product test suite; the evidence inside the coordinator, at the cycle's own length (the probe reads every 5 min), with an outlet that is not the emitters' real flow, with a reading lost, or beyond 72 h; `rows.py` for wood, combi, second source, floor / floor, radiators / radiators, floor / radiators, zone groups and each actuator; the upper slab in the product's step; the exponent, mixed zones and fan convectors in the product's step; the learner probe of section 6 on Part 1's position; the architecture score. The matrix rows without a `rows.py` run are read from the code. The probes read nothing from a real installation, and the local seat's answers on its settings were not in the inbox at handoff. Sections 6 and 7 are unchanged from revision 1 apart from where the learner starts and which part shows the outlet field.


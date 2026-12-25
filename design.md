# R12-OWNER-EMITTER-CONDUCTANCE: what the emitters really take from the store

Size XL, hotfix class, severity high. No finder harness: owner report. Evidence: the measurements in the brief and the inbox, and the probes in `proto/`.
Read at `origin/main` `dc1c2124` (v11.0.8); for zone groups at batch D `c74c9d8a`, the zone learner `f988e0f2` and the zone forms `f756df06`.
Revision 5, after the verdict `049739bf` on `5e493c48`. Section 3.1 is new and shorter: two physical conditions replace revision 4's guard and its cold-room rule. Everything else of Part 1 stands as reviewed. Paths are under `custom_components/heatpump_optimizer/`. R12-OWNER-CIRCULATION-PLANNING read at `07e77e49`. Longer than two pages, because the orders ask for the reader census and the matrix here.

**In short**

- Today's figure (pump nameplate over 15 K) makes emitters 3 to 10 times too strong in the measured house. In the closed-loop probe that house is far under its 20 °C minimum (section 3's table).
- **The lower first value must not be applied at once**, and not to every house. Part 1 starts every house at today's value and moves towards the first value only as the house's own tank shows it, and only where that can warm a cold floor.
- **Stays at today's value by name, bit for bit, reason in diagnostics:** no valve, direct slab, radiators on both floors, floor heating on both floors, two floors whose emitter question was never answered, combi store, wood furnace, second source, and any house without the readings.
- **Part 1** can be built and merged alone, and it brings the outlet field to every house with a throttling valve. **Part 2**: every zone its own emitters, and a slab for each floor that has floor heating. **Part 3**: a learner per zone. **Part 4**: the valve law reads its sensor.
- **The two conditions** (3.1): *a floor is cold*, and *the store is what holds the heat back*, seen from the outlet following the tank. They answer the verdict's point: a shut thermostat, on either floor, also makes the valve throttle, and then nothing moves.
- **Measured at 15 minutes, three starts each: 144 rows, none worse.** The measured house moves at hour 12 (upper bound: plans are made every 6 h) and reaches 1.0 of the way. Only houses with a cold floor move; the others keep today's bits.
- **Wood houses are out of Part 1**, by the decision quoted in section 11. A cold house with a wood furnace gets nothing from Part 1.

### The measured house, and when it is reached

From the coordinator's note, one real house. The shipped figure gives its radiators 0.67 kW/K (20 kW over 15 K, split in half). The corrected model gives 0.09, between 0.07 and 0.10 across the assumptions tried; the exponent 1.3 fits as well as 1.0. The exchange between its floors is 0.26 kW/K, not the configured 0.5.

| | Shipped | Corrected | Null: radiators off |
|---|---|---|---|
| Error one hour ahead, pump resting | +1.57 K | -0.11 K (radiators at 0.08) | -0.39 K |
| Blind check, days outside the fit, per hour | +2.40 K | -0.05 K | |
| Closed loop, two cold periods, hours under the minimum | 3.8 and 4.2 | 0 and 0 | |

**A second, independent reading** (the coordinator's note, one plant, derived): the rate at which the store cools while the heat source rests implies about 0.31 kW/K for the whole house, against 1.33 shipped and about 0.3 corrected.

**The start value reaches it**: section 2 gives 0.081 kW/K for its loss and share, inside the measured span. **From the shipped figure, after how long**, in the probe's copy of that house (rows `measured*`):

- **Part 1**: first move at hour 12, in the three starts. It ends at 1.0, the first value itself. Over ten days (one start) it is under its minimum 113 Kh instead of 365, position 1.0 at the end. First moves of the same house with the pump's heat read 15 % low: 12; hot water: 12; the exchange configured 0.5 and truly 0.25: 12; a 4-way valve: 12; radiator thermostats at 21 °C: 12; the minimum at 19 °C: 24; tank and outlet read in 0.5 K steps: 12; 5 K colder: 12; the flow written: 12; a 100 L tank: 12; a 3000 L store: 18; an outlet renewed every 2 h: never; a circulation that stops every night: never.
- **Part 3, the learner**: the total within 5 % after **1 day**, also from 6 times too high (section 6). Each floor's own part was measured after **20 days**: within 0.1 with the exchange configured right, about 0.2 off with 0.5 configured; shorter times were not measured per floor.
- Those hours count only from the moment the outlet field is filled in (3.6), with both emitter questions answered (3.5), and not at all in a wood house (3.5).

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

**3.1 The evidence.** A pure module, `emitter_evidence.py`, fed once per cycle with readings. One number for the house, its *position*: 0 is today's value, 1 the first value.

- **What the draw says.** A window closes after an hour, when the emitters have drawn 0.5 kWh and as much as 1 K of tank holds; it is dropped after 6 h. Drawn = the tank's fall, plus the pump's heat into it, less the standing loss. No room slope is used, so 0.5 K room sensors do.
- Eleven positions between `today` and `first` each predict the draw from the outlet, the room and the modelled slab. The slab is carried by the measured draw. Each window adds to each position's score; the error allowed is 30 % of the draw and 25 % of the pump's heat. The house moves to the best position when three windows have been seen and it beats the present one by 3 in log likelihood, about 20 to 1.
- **It counts and moves only while two things hold.** They are the two halves of one question: would a truer figure warm somebody?
  1. **A floor is cold**: a floor behind the valve reads under the minimum the user has set (`min_temperature`, not one lowered by away, a holiday or economy). A floor without its own thermometer cannot be cold. Else the window is void, reason `no_cold_floor`.
  2. **The store is what holds the heat back**: over the last day the outlet follows the tank, hour to hour, by at least half. An outlet that follows its tank moves with it, and at most as much as the tank. So "follows" is the sum of the products of the two hourly changes over the larger of their two sums of squares: 1 when they move alike, near 0 when either moves without the other. Else a position may not rise, reason `store_not_the_limit`; it may always go back down.
- **Why the second one.** The figure can only change what the plan does with the store. A floor stays cold for one of two reasons:
  - The store is too cool. The valve then stands wide open, and the outlet goes up and down with the tank. A truer figure makes the plan keep the store warmer, and the floor gets it.
  - Something behind the store holds the heat back: a thermostat that has shut, a floor kept cool on purpose, a valve set too low by hand, a circulation pump that stands. The valve then throttles, or the water stands, and the outlet does not follow the tank. A warmer store costs money and warms nobody.

  Room, draw and emitter strength can look alike in both. The outlet does not: when a house of the matrix moved, its outlet followed by 0.50 to 1.00; in a house that was held at today's value throughout it never followed by more than 0.48 (`measured_trv20`).
- **Why the larger of the two.** Divided by the tank's change alone, a tank that stands still makes any drift of the outlet look like following. In `one_rad_mid_trv17` the weather moved the outlet 0.5 to 0.7 K an hour beside a tank that moved 0.1: that read 1.4 to 2.2, the house moved, and its bill rose by 8 to 10 for no warmth. Now it reads 0.32 at most: today's bits.
- The change is compared, not the level, so a 4-way valve whose outlet lies some degrees under the store passes when it stands open.
- **Where the plan itself sets the valve** (`smart_write` with a flow target) the plan's own flow is what holds the heat back, and the truer figure raises it. Condition 2 is met by that. Rows: `measured_flow_write` -184440.6 (1.8), and also behind shut thermostats, `large_trv17_21_flow_write` -13389.9 (2.2), `large_trv21_19_flow_write` -9841.9 (2.1), `large_trv19_21_flow_write` -6313.1 (1.3) (noise in brackets). Today's value there instead would lose all of that.
- It can never leave the span between the two values. What lies outside is for Part 3.

**The verdict's class: one floor's evidence that stands for another's.** Revision 4 let one cold floor vouch for the other floor's thermostats, and scored the draw of both. Now it does not matter whose thermostat is shut: the verdict's rows keep today's bits (`weak_floor_heat_low_trv21_all`, `large_trv22_19_all`, `weak_above_strong_below_trv21_19_all`, `large_trv19_21_all`, `large_trv19_22_all`, `large_heat_low_trv21_19_all`, `large_heat_low_trv19_21_all`, `weak_floor_trv21_all`, `measured_trv21_19_all`, `measured_trv19_21_all`, `middling_trv21_19_all`, `floor_rad_strong_trv21_19_all`, `floor_rad_strong_trv19_21_all`, `large_trv19_21_one_thermometer`, `weak_floor_trv21_one_thermometer`, `large_4way_trv21_19_all`, `large_stop_trv21_19_all`, `large_trv21_19_hot_valve`, `weak_above_strong_below_trv21_19_mild_sun`, `strong_above_weak_below_trv19_21_all`, `large_trv21_19_all`); the others of that kind get better or stay within the noise (`weak_trv21_19_open_valve` -334.2 (162.8)).

| Way | What closes it |
|---|---|
| One floor cold, the other's thermostats shut (the verdict) | Condition 2. Rows `*_trv21_19*`, `*_trv22_19*`, `*_trv19_2*`, `weak_floor*` |
| The cold floor is the shut one, kept cool on purpose under the house's minimum | Condition 2. Rows `*_trv17_21*`, `*_trv21_17*` |
| One position moves both circuits, so a weak floor lowers a strong one's figure too | Condition 2: it moves only where more heat arrives. Rows `weak_above_strong_below*`, `strong_above_weak_below*`: `weak_above_strong_below` -2919.3 (243.7); `strong_above_weak_below` today's bits; `weak_above_strong_below_trv21_19_all` today's bits; `weak_above_strong_below_trv21_all` today's bits; `weak_above_strong_below_low_curve` today's bits; `strong_above_weak_below_trv21_all` -139.3 (101.8) |
| The reading that stands in for a floor without a thermometer | That floor is never cold. Rows `*_one_thermometer` |
| A thermometer that reads low | Condition 2, in a house that is really warm. 0.5 K low, three starts: `one_rad_large_trv20` today's bits; `one_rad_mid_trv20` today's bits; `large_trv20` today's bits; `large_trv20_all` today's bits; `one_rad_mid_trv21` today's bits; `large_trv21_all` today's bits; `large_trv19_21_all` today's bits; `large_trv21_19_all` today's bits; `large_trv21_open_valve` today's bits; `large_trv20_flow_write` -5083.9 at a noise of 1.9 |
| Every other zone behind the same store (zone groups, batch D) | Both conditions hold for the valve, whatever the number of zones |

**What each condition is for**, the same rows without it, first start:

| Left out | Rows worse | The clearest | `measured` |
|---|---|---|---|
| a floor is cold | 10 of the 21 that move | `large_heat_low_trv21_all` +51.3, `large_trv21_all` +35.2, `weak_floor_heat_low_trv21_all` +43.7, `weak_floor_trv21_all` +43.7, `weak_floor_trv21_one_thermometer` +42.1, `large_trv21_open_valve` +51.2, `large_trv21_hot_valve` +45.4, `one_rad_mid_trv21` +4.9 | not run: it moves anyway |
| the store is the limit | 17 of the 97 that move | `large_trv17_21_colder` +82.1, `large_trv21_19_all` +22.4, `large_heat_low_trv21_19_all` +22.4, `weak_above_strong_below_trv21_19_all` +14.3, `one_rad_mid_trv19` +10.1, `large_trv22_19_all` +27.4, `large_trv17_21_sun` +21.4, `large_trv17_21_stove` +21.4 | -12125.8 (539.4) |
| nothing | 0 of the 39 that move (three starts) | - | -11758.4 (539.4) |

**Every constant, with its reason**

| Constant | Reason | Without it, or with another value |
|---|---|---|
| The configured minimum | The user's own setting: under it the house is cold | Revision 4 had 0.5 K under it and a cap at 20 °C; condition 2 made both needless |
| Outlet follows the tank by half | An open valve gives 1, a shut or standing one 0; half is the middle, and says that the valve stood open more than not | 135 of 144 rows are never near it when it is asked. Between 0.4 and 0.6: `measured_low_curve` today's bits, `measured_trv19_21_all` today's bits, `large_trv21_19_hot_valve` today's bits, `measured_trv20` today's bits, `large_min21_trv21_all` -6.2 (69.1), `floor_rad_weak` -351.1 (82.7), `measured_min19` -5569.5 (139.2), `weak_above_strong_below` -2919.3 (243.7), `strong_above_weak_below_trv21_all` -139.3 (101.8). The whole matrix at 0.3 and 0.7 is not run |
| The larger of the two changes | An outlet that follows moves at most as much as its tank | Weather beside a still tank counts as following: `one_rad_mid_trv17` worse by 8 to 10 |
| Over the last day | One turn of weather, prices and hot water | Shorter sees only one part of the day |
| Hour to hour | The windows' own length | Over minutes a thermometer's own steps rule; over many hours an open and a shut valve blend |
| 0.5 kWh and 1 K of tank, 1 h, 6 h | What a tank thermometer and a meter can tell from their own error (revision 2, reviewed) | Smaller windows are the thermometer's steps; without an end, one window mixes several states of the house |
| 30 % and 25 % | The error of the draw and of power times COP (revision 2, reviewed) | At 0 a single misread hour decides; larger only needs more windows |
| Three windows, 3 in log likelihood | 20 to 1, the usual line for one test (revision 2, reviewed) | Fewer: one odd hour moves the house; more: the same move, later |
| 2 h void after a lost reading | The store and the slab have moved unseen | The first window would book their change as draw |
| Section 2: 36 K, 34 and 14 K, 0.85, the stop at 4 times; 3.3: 45 and 55 °C | The usual design day, flows and half-load output, and the usual limits for floors and radiators | They set only where the span ends. The house's own tank decides how far into it the house goes, and the configured loss carries climate and size |

**What it cannot see.** *A valve that never throttles, with thermostats doing all the work* (curve 25 K too hot): the outlet follows and part of the heat does not arrive. `large_trv17_21_open_valve` -711.4 (43.0), Kh 167.8 → 166.4 to 166.6, bill +29; `large_trv21_open_valve` today's bits; `weak_trv21_19_open_valve` -334.2 (162.8), Kh 36.4 to 36.5 → 35.1, bill +16; `measured_trv21_open_valve` -9785.3 (783.4), Kh 67.8 to 70.5 → 10.4 to 11.7, bill +23. No floor gets colder, and no row is worse.
*Water that stands while the outlet's sensor warms through the pipe* (time constant 1 h) is seen: the six `*_stop` rows and the six `*_warm_pipe` rows keep today's bits on every start, where the outlet follows by 0.31 at most.

**Needs**: a throttling valve; a tank reading; an outlet reading (`valve_outlet_temp_entity`, else `house_supply_temp_entity` where a house flow meter keeps it: section 3.6); the pump's heat from a heat meter or from measured power times COP. Without that heat the draw cannot be told while the pump runs, so the house stays at today's value (`no_pump_heat`).
**A window is void** on a missing reading and for 2 h after, on defrost, cooling, and a circulation entity that reads off.
**Stored** in the thermal learning payload: position, the scores and the count, and the two end points they were scored on. When an end point changes (loss, share, kind, nameplate) it starts again at today's value. Added key only. The last day's tank and outlet are in memory only: after a restart the rule sees what has come since.
**Shown** in diagnostics: position, count, both values, how far the outlet follows the tank, the floor that reads cold, the most the outlet has been over the plan's valve curve in the last day (`outlet_over_curve`), and the reason it stands still: `no_valve`, `no_outlet`, `no_tank`, `no_pump_heat`, `combi`, `wood`, `second_source`, `direct_slab`, `one_kind_two_floors`, `emitters_unanswered`, `no_cold_floor`, `collecting`, `store_not_the_limit`.

**3.2 Written and planned flow are one.** `flow_target_for_indoor` loses its test on `slab_fed_direct`. Every throttling layout asks `valve_flow_set`, which already has the direct-slab branch the plan uses; only a house without a valve reaches the last branch. `sysid.py` `_valve_regulates` gets the same answer. `proto/start.py`, target 21 °C:

| Outdoor, direct slab | Written if left as it is | Written, cured | Planned |
|---|---|---|---|
| 10 °C | 22.48 | 25.87 | 25.87 |
| 0 °C | 23.84 | 30.29 | 30.29 |
| -15 °C | 25.86 | 36.93 | 36.93 |

The single-tank valve is equal in all six cases too. At today's value the cure changes nothing (22.48, 23.84, 25.86).

**3.3 A ceiling on the written flow.** 45 °C with a floor circuit behind the valve, else 55 °C, and never above the pump's maximum outlet. It is never lower than what today's value would write, so it can only limit the rise. In `smart_write` with a flow target the model's curve gets the same ceiling.

**3.4 The pump's own set-point does not follow the position.** `pump_arbiter.py` `_flow_target` writes the curve, `curve_flow_temp`, when no duty is planned. `coordinator.py:1002-1014` learns `flow_bias` against the same curve; the bias is stored, reset and shown, and is never added to a written value. Both keep reading the `today` end point, at every position. So the written value and the learner are byte-identical to today, with nothing to shift, clamp or wait for. Revision 2 shifted the bias instead; the review showed that this ran into its 15 K limit at -20 °C and was right at one outdoor temperature only. **Test**: at positions 0, 0.5 and 1 and at -20, -5 and +10 °C, the written fallback and the learned bias equal today's bits.

**3.5 What stays at today's value, by name.** One function in `valve_store.py`, `evidence_stay(p)`, returns the reason or None; the owner returns `today` whenever it gives a reason.

| Setup | Reason | Read from | Until |
|---|---|---|---|
| Direct slab, any mode | `direct_slab` | `topology_layout` | Part 2: not measured with the two conditions (section 3) |
| Two floors, radiators on both or floor heating on both | `one_kind_two_floors` | the two stored emitter answers; also a stored share of 0 or 1 | Part 2: the model puts all heat on one floor, so a truer total steers a wrong split |
| Two floors, the emitter question not answered for one of them or both | `emitters_unanswered` | the two stored answers as given, None kept as None: `topology.py` `_zone_emitters` reads them so, and `config_flow.py` lists both keys in `_ABSENT_IS_NOT_DEFAULT` | The user answers; then the rows above and below apply |
| Combi store | `combi` | the combi switch | Part 3 learns outside draws |
| Second source on the flow or in a room | `second_source` | its configuration | its row in section 8 passes |
| Wood furnace set up, whatever the valve or tank | `wood` | `wood_furnace_on` | its row passes with the product's own fire forecast in the loop |

A one-zone house has one circuit, so its share of 0 or 1 is no reason. Its missing answer is read as floor and is no stay either: the rows `one_rad*_unanswered` are not worse.
In two zones a missing answer is never read as radiators above and floor below here: the model does so, but a floor / floor house set up without the questionnaire is then given the evidence that its answered twin is refused. `evidence_stay(p)` therefore needs the raw answers: Part 1 carries `upper_floor_emitter` and `lower_floor_emitter` in `ThermalParameters` as given or None, with no default filled in.
**The release note and diagnostics say it plainly**: a house with two floors gets nothing from Part 1 until both emitter questions are answered, on the options page *building preset*.
**Test**: each row with evidence for position 1 fed to it: the plan and the writes are today's bits, and diagnostics name the reason.

**3.6 The outlet field.** The review is right: a valve house without wood and without a house flow meter cannot store an outlet reading today. `proto/form.py` drives the real options flow in memory:

| | As it is | Proposed |
|---|---|---|
| Valve, no wood: field shown on the building page | no; a submit with it is refused | yes; saved, and read back when the page reopens |
| House supply probe without a house flow meter | dropped | dropped, unchanged |
| No valve, no wood | not shown | not shown, same saved options |
| Wood, with or without a valve | shown under wood | shown under wood, same saved options |
| Field emptied | (not shown) | cleared |
| Valve chosen for the first time | - | the field shows when the page is opened next |

- **Shape**: a second `_F` row for `valve_outlet_temp_entity` in `config_flow.py`, group `valve`, shown with a throttling valve and no wood furnace. The wood row stays as it is; one of the two shows at a time. One row moved to the valve group would have moved the field for wood houses.
- **Its present readers on a house without wood**, checked in the same probe: `wood_fuel.py` gives None with and without it, `external_heat.py` detects the same with no wood top probe. `flow_anchor.py` uses it as the *last* rung, only when the pump's return, the tank and the floor return are all unread, and never for a return target. That code stays as it is: a house with an outlet and no wood exists today through the setup diagram, and keeps its bits. A house that fills in the new field meets the rung only while its tank sensor is lost; the null control has a case for it.
- **What moves with it**: label and help under `options.step.building.sections.valve` in `strings.json` and all languages; `tests/golden/config_flow.json`, claimed; `tests/config_flow_steps.py` `_PREDICATE_PAIRS` (a pair that flips the new condition); the gate registry in `tests/doc_claims.py`.
- **Test** (failing first): save the building page of a valve house without wood with the outlet filled, reopen it, read the key back, and see `no_outlet` gone from the diagnostics.
- **After the update** a house keeps today's value until its owner fills in the field. The release note says so, and diagnostics say `no_outlet`.

### Before and after

`proto/rows.py`: the product's solver at its own 15 minutes (24 h horizon, re-solved every 6 h) against an own plant with one-minute steps, its own emitters with the exponent, a slab for each floor that has floor heating, its own valve curve, rooms read in 0.5 K steps and the pump's heat read 15 % too high (`_heat_low`: 15 % too low). 72 h, -6 to +2 °C (`_cold`: 5 K colder), minimum 20 °C, maximum 23 °C. Three starts, the tank 0, 0.2 and 0.4 K warmer. True emitters: `measured` 0.09 and 0.24 kW/K on a 20 kW nameplate, `large` 0.35 each on 10.5 kW, `one_rad_mid` 0.30 on 10.5 kW. Raw runs: `proto/rows.jsonl`.

**The one number** (owner decision of 25 December): the bill, plus the solver's own `_comfort_terms` on the plant's true floors for every 15 minutes, less the end heat at what it costs to make again. **Noise** is today's own spread over the three starts. **Worse** means the mean rises by more than that.

**With the two conditions and the stays: 144 rows, none worse.** 39 move and are in the first table, 105 keep today's bits and are in the second. The hot water's lowest temperature is the same (44.4 °C).

**The rows' names.** `_trv19` to `_trv22`: radiators with thermostats at that temperature that report nothing, open 0.5 K under it and shut 0.5 K over it; `_trv21_19`: 21 °C above and 19 °C below, and so on; `_all`: the floor loops too. `_min19`, `_min21`: the configured minimum. `middling`: true emitters 0.20 and 0.30 kW/K. `_unanswered`: the emitter question not answered. `weak_floor`: a floor loop that gives 40 %. `large_lossy_*`: one floor truly loses 1.6 times what is configured. `_low_curve`, `_hot_valve`, `_open_valve`: the valve curve 3 to 6 K too low, 8 K and 25 K too hot; at 25 K the valve never throttles. `_coarse_outlet`, `_slow_outlet`: tank and outlet in 0.5 K steps, the outlet renewed every 2 h. `_stop`: the water stands whenever the heat pump is off; `_warm_pipe`: and the outlet's sensor still warms towards the store. `_sun`, `_mild`, `_stove`, `_colder`: heat or weather the evidence does not know.

**Why the measured house is still cold after the move.** The probe's valve curve, not the figure. It is set, as an installer does, so that all emitters together cover the whole house's loss, with 1 K to spare. That holds the *average* of the two floors. The weak radiators are above, so with a store that is never short the upper floor still settles at 19.7 °C and the lower at 23.1 °C at -6 °C outside, 19.9 and 22.9 at -2 °C (`proto/balance.py`, no plan and no solver in it). Over the 72 hours that alone is 23.6 Kh under 20 °C, and no plan can go below it. The rest is the start: with the store at 30 °C for the first 6 hours it is 44, for the first 18 hours 89, because a house that has cooled comes back slowly on 1 K to spare. Now it is 48 to 49, with the first value from hour 6 on 31 to 32, today 91 to 93. A curve 1 K hotter gives 4.6 Kh, but puts the lower floor over 23 °C. The closed loop in the evidence had its own valve and weather, and was under its minimum only 3.8 and 4.2 hours with today's figure; so the probe's hours say how the rows compare, not how cold the real house will be.

**The maximum.** It is a comfort limit like the minimum (section 8, point 5). Rows that go over 23 °C where today does not:

- `measured_trv21_hot_curve`: thermostats on the radiators only, and a valve curve set hot enough for half-closed ones, so the open floor loop gets water that is too warm once the store is warm. Hottest floor 23.08 to 23.17 °C, 0.3 to 1.0 Kh over 23. Under plus over: 86 to 89 Kh today, 28 to 35 after.
- `measured_hot_valve`: a valve curve set 8 K too hot by hand, and a floor loop without a thermostat. Today's wrong figure keeps the store so cool that nobody notices the curve. Hottest floor 23.57 to 23.72 °C, 10.4 to 10.8 Kh over 23. Under plus over: 79 to 84 Kh today, 26 to 31 after.

Part 1 does not cure it: the user sets that valve, and the plan takes its curve to be right. Part 4 does, by reading the curve from the outlet. **What the user can see meanwhile**: the warm floor on its own thermometer, which the plan also reads; and `outlet_over_curve` in diagnostics. That figure shows a hot curve only after the store has been hotter than the plan's curve, since a cooler store hides it. No repair notice: a curve above the plan's is no fault in itself, a house with weaker emitters needs one.

| Row | Today | After | Mean change (noise) | Verdict | Under the minimum, Kh | Starts | Position | First move, h |
|---|---|---|---|---|---|---|---|---|
| `measured` | 17495.4 - 18034.8 | 5909.1 - 6140.4 | -11758.4 (539.4) | better | 91.3 - 93.0 → 48.1 - 49.3 | 13 - 15 → 4 - 7 | 1.0 | 12, 12, 12 |
| `measured_100L` | 13658.3 - 13769.6 | 6773.9 - 6929.4 | -6836.7 (111.2) | better | 80.3 - 80.6 → 52.5 - 53.4 | 10 - 12 → 4 | 1.0 | 12, 12, 12 |
| `measured_hot_water` | 17735.6 - 17963.1 | 5459.6 - 6188.3 | -12042.2 (227.5) | better | 92.0 - 92.6 → 45.6 - 49.5 | 19 - 21 → 4 - 5 | 1.0 | 12, 12, 12 |
| `measured_flow_write` | 224277.8 - 224279.6 | 39836.8 - 39839.2 | -184440.6 (1.8) | better | 303.9 → 147.6 | 4 - 5 → 5 - 6 | 1.0 | 12, 12, 12 |
| `measured_heat_low` | 17495.4 - 18034.8 | 5909.1 - 6140.4 | -11758.4 (539.4) | better | 91.3 - 93.0 → 48.1 - 49.3 | 13 - 15 → 4 - 7 | 1.0 | 12, 12, 12 |
| `measured_cold` | 31026.2 - 31380.3 | 11585.5 - 11969.4 | -19419.7 (354.1) | better | 126.7 - 127.6 → 72.5 - 73.8 | 14 → 4 | 1.0 | 12, 12, 12 |
| `large_flow_write` | 1366.7 - 1388.3 | 1110.6 - 1314.7 | -134.3 (21.6) | better | 16.9 - 17.1 → 14.0 - 16.4 | 12 - 15 → 12 - 15 | 0.2 | 66, 60, 66 |
| `measured_exchange` | 18564.0 - 19131.5 | 6792.4 - 7027.6 | -11987.6 (567.5) | better | 94.4 - 95.9 → 52.7 - 53.9 | 15 → 7 - 8 | 1.0 | 12, 12, 12 |
| `small_pump` | 14249.8 - 14347.0 | 9330.5 - 9847.5 | -4769.3 (97.2) | better | 82.1 - 82.5 → 63.9 - 66.0 | 6 - 7 → 2 - 3 | 1.0 | 12, 12, 12 |
| `floor_rad_weak` | 909.3 - 992.0 | 583.5 - 640.9 | -351.1 (82.7) | better | 12.5 - 13.5 → 7.4 - 8.2 | 7 - 9 → 9 - 14 | 0.8 | 42, 42, 42 |
| `measured_4way` | 22831.5 - 23916.0 | 8675.6 - 9555.8 | -14228.7 (1084.5) | better | 106.3 - 109.2 → 61.2 - 65.0 | 17 - 18 → 5 | 1.0 | 12, 12, 12 |
| `measured_trv21` | 17685.3 - 17984.6 | 5927.0 - 6296.8 | -11706.1 (299.3) | better | 91.9 - 93.1 → 48.2 - 50.3 | 15 - 16 → 5 - 6 | 1.0 | 12, 12, 12 |
| `measured_trv21_hot_curve` | 15878.2 - 16716.2 | 2898.5 - 4197.9 | -12668.7 (838.0) | better | 86.4 - 88.9 → 26.8 - 34.8 | 14 - 16 → 5 - 6 | 1.0 | 12, 18, 18 |
| `one_rad_trv20` | 1165.7 - 1225.1 | 704.0 - 777.8 | -461.6 (59.4) | better | 11.7 - 12.4 → 7.1 - 7.9 | 16 - 19 → 15 - 17 | 1.0 | 24, 24, 30 |
| `large_flow_write_trv21_all` | 1507.9 - 1523.1 | 1433.4 - 1523.1 | -49.7 (15.1) | better | 18.4 - 18.6 → 17.7 - 18.6 | 12 - 15 → 11 - 15 | 0.2 | -, 66, 66 |
| `measured_trv21_all` | 13813.0 - 14224.1 | 5750.8 - 5964.3 | -8125.5 (411.1) | better | 79.3 - 80.6 → 47.5 - 48.6 | 15 - 17 → 8 - 9 | 1.0 | 18, 18, 18 |
| `measured_min19` | 7529.5 - 7668.7 | 1928.3 - 2098.6 | -5569.5 (139.2) | better | 53.1 - 53.7 → 18.8 - 20.3 | 13 - 15 → 9 - 11 | 1.0 | 24, 24, 24 |
| `large_min21_trv21_all` | 1299.2 - 1368.3 | 1299.2 - 1349.7 | -6.2 (69.1) | within noise | 15.1 - 15.7 → 15.1 - 15.5 | 7 - 8 → 7 - 8 | 0.0 - 0.5 | 66, -, - |
| `middling` | 2570.7 - 2577.3 | 360.1 - 406.6 | -2195.1 (6.6) | better | 27.4 - 27.5 → 3.4 - 3.9 | 18 - 21 → 7 - 9 | 0.8 | 18, 18, 18 |
| `large_lossy_floor_heat_low` | 2143.6 - 2236.3 | 455.9 - 964.9 | -1448.5 (92.7) | better | 23.1 - 23.8 → 3.9 - 9.8 | 14 → 9 - 11 | 0.5 - 0.6 | 24, 24, 18 |
| `large_lossy_top_heat_low` | 7142.2 - 7251.3 | 2622.0 - 2758.2 | -4530.1 (109.1) | better | 52.9 - 53.6 → 17.2 - 20.8 | 12 - 16 → 6 - 10 | 0.6 | 12, 12, 12 |
| `measured_one_thermometer` | 12851.6 - 12932.4 | 4974.2 - 5217.5 | -7792.7 (80.8) | better | 76.9 - 77.2 → 42.8 - 44.2 | 14 - 16 → 6 - 7 | 1.0 | 12, 12, 12 |
| `large_trv17_21_flow_write` | 66552.4 - 66554.6 | 53162.9 - 53164.9 | -13389.9 (2.2) | better | 188.7 → 174.1 | 8 → 3 | 1.0 | 12, 12, 12 |
| `measured_coarse_outlet` | 17495.4 - 18034.8 | 5909.1 - 6140.4 | -11758.4 (539.4) | better | 91.3 - 93.0 → 48.1 - 49.3 | 13 - 15 → 4 - 7 | 1.0 | 12, 12, 12 |
| `measured_big_tank` | 13004.5 - 13405.8 | 4671.2 - 5062.3 | -8329.6 (401.3) | better | 74.6 - 75.9 → 41.6 - 43.8 | 4 → 6 - 8 | 1.0 | 18, 18, 18 |
| `measured_4way_coarse_outlet` | 22831.5 - 23916.0 | 8675.6 - 9555.8 | -14228.7 (1084.5) | better | 106.3 - 109.2 → 61.2 - 65.0 | 17 - 18 → 5 | 1.0 | 12, 12, 12 |
| `large_trv17_21_open_valve` | 49641.1 - 49684.0 | 48923.8 - 48999.6 | -711.4 (43.0) | better | 167.8 → 166.4 - 166.6 | 8 - 10 → 3 - 5 | 1.0 | 12, 12, 12 |
| `weak_trv21_19_open_valve` | 3817.4 - 3980.2 | 3564.1 - 3566.6 | -334.2 (162.8) | better | 36.4 - 36.5 → 35.1 | 12 - 14 → 6 - 8 | 1.0 | 18, 18, 18 |
| `measured_trv21_open_valve` | 10712.0 - 11495.5 | 1279.6 - 1468.5 | -9785.3 (783.4) | better | 67.8 - 70.5 → 10.4 - 11.7 | 16 - 17 → 7 - 10 | 1.0 | 18, 18, 18 |
| `large_trv20_flow_write` | 5356.0 - 5356.3 | 750.3 - 753.3 | -4604.1 (0.2) | better | 38.2 → 6.8 | 10 - 14 → 3 - 4 | 0.9 | 12, 12, 12 |
| `large_trv21_19_flow_write` | 15770.7 - 15772.8 | 5925.8 - 5937.5 | -9841.9 (2.1) | better | 66.2 → 47.4 | 8 - 9 → 6 - 7 | 1.0 | 18, 18, 18 |
| `large_trv19_21_flow_write` | 14370.5 - 14371.9 | 8057.2 - 8059.0 | -6313.1 (1.3) | better | 83.9 → 60.4 | 13 - 17 → 3 - 4 | 1.0 | 12, 12, 12 |
| `large_trv21_17_flow_write` | 56430.4 - 56431.4 | 37376.8 - 37381.0 | -19051.8 (0.9) | better | 146.2 → 133.8 | 7 - 9 → 4 - 8 | 1.0 | 18, 18, 18 |
| `measured_hot_valve` | 13686.8 - 15113.6 | 2243.6 - 2957.9 | -11745.3 (1426.8) | better | 78.9 - 83.8 → 15.5 - 20.6 | 14 - 15 → 7 - 10 | 1.0 | 18, 18, 18 |
| `measured_trv21_hot_valve` | 10868.5 - 11532.4 | 1330.3 - 1449.9 | -9840.2 (663.9) | better | 68.4 - 70.7 → 10.9 - 11.8 | 16 - 20 → 7 - 10 | 1.0 | 18, 18, 18 |
| `measured_mild_sun` | 5266.4 - 5579.6 | 2623.7 - 2782.4 | -2750.1 (313.2) | better | 38.9 - 40.4 → 21.1 - 22.0 | 11 - 17 → 9 - 12 | 1.0 | 12, 12, 12 |
| `measured_colder` | 26863.6 - 27377.0 | 8792.3 - 8969.4 | -18193.0 (513.4) | better | 113.6 - 114.8 → 61.5 - 62.2 | 12 - 13 → 4 | 1.0 | 12, 12, 12 |
| `weak_above_strong_below` | 27145.4 - 27389.1 | 18631.2 - 27307.4 | -2919.3 (243.7) | better | 118.4 - 119.0 → 96.6 - 118.8 | 12 → 5 - 12 | 0.0 - 0.7 | 12, -, - |
| `strong_above_weak_below_trv21_all` | 1349.8 - 1451.7 | 1148.7 - 1395.2 | -139.3 (101.8) | better | 16.0 - 17.0 → 13.9 - 16.4 | 15 - 18 → 13 - 15 | 0.0 - 1.0 | 54, -, 54 |

**Today's bits**, 105 rows, by what holds them (today's number in brackets):

| Reason | Rows |
|---|---|
| `no_cold_floor` | `large` (105.1 - 105.4), `large_exchange` (105.3 - 105.4), `large_heat_low` (105.1 - 105.4), `large_cold` (343.9 - 351.6), `one_floor` (90.4 - 90.8), `one_rad` (117.0 - 117.6), `one_rad_mid` (118.5 - 118.9), `one_rad_mid_heat_low` (118.5 - 118.9), `one_rad_large` (115.5), `one_rad_large_heat_low` (115.5), `floor_rad_strong` (103.8 - 104.1), `floor_rad_strong_heat_low` (103.8 - 104.1), `floor_rad_strong_stop_cold` (185.2 - 188.6), `one_rad_large_stop` (619.7 - 698.9), `large_4way` (321.5 - 343.7), `one_rad_large_4way` (116.4 - 116.5), `large_trv21` (106.8 - 106.9), `one_rad_mid_trv21` (121.4 - 121.7), `one_rad_large_trv21` (116.4 - 116.8), `one_rad_mid_trv22` (118.5 - 118.9), `large_trv20` (1263.0 - 1279.7), `one_rad_mid_trv20` (187.8 - 188.3), `one_rad_large_trv20` (181.8 - 182.1), `one_rad_mid_heat_low_trv20` (187.8 - 188.3), `large_trv21_all` (103.2), `large_heat_low_trv21_all` (103.2), `large_cold_trv21_all` (292.7 - 301.1), `large_trv22_all` (105.1 - 105.4), `large_heat_low_trv20_all` (701.3 - 716.1), `large_trv20_all` (701.3 - 716.1), `one_floor_trv21_all` (94.1 - 94.2), `large_4way_trv21_all` (176.9 - 183.5), `floor_rad_strong_trv21` (107.0 - 107.3), `large_min19` (120.4 - 121.1), `large_min19_trv21_all` (120.6 - 121.4), `one_rad_mid_min21_trv21` (218.6 - 224.2), `one_rad_unanswered` (149.3 - 168.5), `one_rad_mid_unanswered` (119.2 - 119.7), `one_rad_large_unanswered` (106.6), `weak_floor_trv21_all` (110.5 - 110.8), `weak_floor_heat_low_trv21_all` (110.5 - 110.8), `weak_floor_trv21_one_thermometer` (111.7 - 112.1), `large_trv21_open_valve` (101.0 - 101.6), `large_hot_valve` (101.4 - 101.7), `large_trv21_hot_valve` (101.0 - 101.6), `one_rad_mid_low_curve` (32233.6 - 32235.8) |
| `store_not_the_limit` | `measured_stop` (55953.2 - 66304.5), `large_stop` (3256.8 - 4273.2), `floor_rad_weak_stop` (5631.5 - 12231.3), `one_floor_stop` (8641.5 - 12172.5), `one_rad_stop` (13272.9 - 14037.9), `measured_stop_warm_pipe` (55953.2 - 66304.5), `large_stop_warm_pipe` (3256.8 - 4273.2), `one_rad_stop_warm_pipe` (13272.9 - 14037.9), `one_rad_large_stop_warm_pipe` (619.7 - 698.9), `one_floor_stop_warm_pipe` (8641.5 - 12172.5), `measured_night` (54378.1 - 56158.8), `large_night` (11491.8 - 11991.4), `measured_trv20` (18741.5 - 19040.6), `one_floor_trv20_all` (1628.9 - 1632.5), `large_trv19` (9724.9 - 9746.4), `one_rad_mid_trv19` (14458.3 - 14458.8), `large_stop_trv21_all` (739.0 - 776.0), `large_trv21_19_all` (5749.2 - 5750.2), `large_trv22_19_all` (6688.2 - 6689.9), `large_trv19_21_all` (8900.5 - 8921.2), `large_trv19_22_all` (8636.7 - 8655.3), `large_heat_low_trv21_19_all` (5749.2 - 5750.2), `large_heat_low_trv19_21_all` (8900.5 - 8921.2), `measured_trv21_19_all` (22823.5 - 22927.7), `measured_trv19_21_all` (19024.8 - 19162.8), `middling_trv21_19_all` (5906.6 - 5931.5), `floor_rad_strong_trv21_19_all` (7285.2 - 7287.2), `floor_rad_strong_trv19_21_all` (7314.6 - 7315.0), `large_trv19_21_one_thermometer` (8803.5 - 8805.7), `large_4way_trv21_19_all` (5829.4 - 5836.1), `large_stop_trv21_19_all` (7493.3 - 7703.9), `large_trv17_21_all` (55365.0 - 55366.7), `large_trv21_17_all` (35747.6 - 35751.6), `measured_trv21_17_all` (75592.9 - 75596.9), `one_rad_mid_trv17` (113719.8 - 113720.9), `one_floor_trv17_all` (105004.9 - 105012.6), `large_trv17_21_hot_valve` (50929.2 - 50986.4), `large_trv21_19_hot_valve` (4562.4 - 4570.1), `large_trv17_21_4way` (55365.0 - 55371.9), `measured_night_trv21_all` (49142.2 - 50344.6), `measured_slow_outlet` (17495.4 - 18034.8), `large_trv17_21_coarse_outlet` (55365.0 - 55366.7), `large_trv17_21_slow_outlet` (55365.0 - 55366.7), `large_trv17_21_big_tank` (55403.8 - 55408.1), `large_trv17_21_hot_valve_slow_outlet` (50929.2 - 50986.4), `large_trv17_21_mild_sun` (45767.7 - 45770.9), `large_trv17_21_sun` (53786.4 - 53787.7), `large_trv17_21_stove` (50016.8 - 50018.4), `large_trv17_21_colder` (57357.5 - 57359.6), `weak_above_strong_below_trv21_19_mild_sun` (32283.3 - 32284.5), `strong_above_weak_below` (2106.3 - 2124.3), `weak_above_strong_below_trv21_19_all` (63561.4 - 63562.1), `strong_above_weak_below_trv19_21_all` (13464.8 - 13542.6), `weak_above_strong_below_trv21_all` (29961.6 - 30033.1), `measured_low_curve` (29382.5 - 29534.6), `large_low_curve` (15068.1 - 15069.5), `weak_above_strong_below_low_curve` (49610.4 - 49807.1) |
| `no_cold_floor`, `store_not_the_limit` | `floor_rad_strong_stop` (468.7 - 672.4), `floor_rad_strong_stop_warm_pipe` (468.7 - 672.4) |

**The stays, with the evidence let in against 3.5** (the direct slab and the two floors of one kind without either condition, as revision 2 had it):

| Row | Today | After | Mean change (noise) | Verdict | Under the minimum, Kh | Starts | Position | First move, h |
|---|---|---|---|---|---|---|---|---|
| `measured_fire`, let in | 13334.7 - 13512.0 | 5444.5 - 5638.9 | -7834.8 (177.4) | better | 78.2 - 79.0 → 45.6 - 46.5 | 15 - 16 → 7 - 8 | 1.0 | 12, 12, 12 |
| `large_fire`, let in | 80.2 - 80.3 | 80.2 - 80.3 | +0.0 (0.1) | same bits | 0.0 → 0.0 | 15 → 15 | 0.0 | -, -, - |
| `one_rad_large_fire`, let in | 99.9 - 100.0 | 99.9 - 100.0 | +0.0 (0.1) | same bits | 0.0 → 0.0 | 15 - 17 → 15 - 17 | 0.0 | -, -, - |
| `large_heat_low_fire`, let in | 80.2 - 80.3 | 80.2 - 80.3 | +0.0 (0.1) | same bits | 0.0 → 0.0 | 15 → 15 | 0.0 | -, -, - |
| `large_4way_fire`, let in | 86.6 - 86.9 | 86.6 - 86.9 | +0.0 (0.4) | same bits | 0.1 → 0.1 | 18 → 18 | 0.0 | -, -, - |
| `one_rad_fire`, let in | 88.0 - 88.1 | 88.0 - 88.1 | +0.0 (0.2) | same bits | 0.0 → 0.0 | 27 - 28 → 27 - 28 | 0.0 | -, -, - |
| `small_pump_fire`, let in | 11579.4 - 11645.9 | 9246.0 - 9326.8 | -2311.9 (66.5) | better | 72.9 - 73.2 → 63.6 - 64.0 | 11 → 3 - 4 | 1.0 | 12, 12, 12 |
| `rad_rad_weak`, forced | 136.8 - 138.4 | 145.9 - 148.0 | +9.2 (1.5) | **worse** | 0.0 → 0.0 | 12 - 13 → 7 - 12 | 0.9 | 6, 6, 6 |
| `rad_rad_strong`, forced | 164.3 - 165.2 | 163.8 - 164.4 | -0.5 (0.8) | within noise | 0.0 → 0.0 | 8 - 9 → 9 - 10 | 0.2 | 18, 18, 18 |
| `floor_floor_weak`, forced | 165.1 - 167.6 | 162.1 - 166.7 | -2.0 (2.5) | within noise | 0.0 → 0.0 | 8 - 11 → 6 - 9 | 1.0 | 6, 6, 6 |
| `floor_floor_strong`, forced | 194.8 - 195.4 | 201.7 - 202.5 | +7.1 (0.5) | **worse** | 0.0 → 0.0 | 4 - 5 → 4 - 5 | 1.0 | 12, 12, 12 |
| `floor_floor_weak_unanswered`, let in | 92.6 - 94.0 | 92.6 - 94.0 | +0.0 (1.4) | same bits | 0.0 → 0.0 | 14 - 16 → 14 - 16 | 0.0 | -, -, - |
| `rad_rad_strong_unanswered`, let in | 107.2 | 107.2 | +0.0 (0.1) | same bits | 0.0 → 0.0 | 13 → 13 | 0.0 | -, -, - |
| `floor_floor_strong_unanswered`, let in | 95.9 - 96.1 | 95.9 - 96.1 | +0.0 (0.2) | same bits | 0.0 → 0.0 | 14 - 15 → 14 - 15 | 0.0 | -, -, - |
| `rad_rad_weak_unanswered`, let in | 3470.9 - 3828.2 | 517.6 - 602.6 | -3114.2 (357.3) | better | 33.2 - 35.2 → 5.0 - 6.1 | 16 - 21 → 6 - 10 | 1.0 | 18, 18, 18 |
| `measured_unanswered`, let in | 17495.4 - 18034.8 | 5909.1 - 6140.4 | -11758.4 (539.4) | better | 91.3 - 93.0 → 48.1 - 49.3 | 13 - 15 → 4 - 7 | 1.0 | 12, 12, 12 |
| `measured_direct`, forced | 12853.4 - 13133.5 | 1102.4 - 1115.7 | -11883.3 (280.0) | better | 77.1 - 78.1 → 9.4 - 9.6 | 14 - 15 → 6 - 10 | 1.0 | 6, 6, 6 |
| `large_direct`, forced | 167.2 - 171.4 | 118.4 - 122.4 | -48.4 (4.2) | better | 1.2 - 1.3 → 0.3 - 0.4 | 13 - 15 → 10 - 11 | 0.2 - 0.3 | 24, 24, 24 |

- *Two floors of one kind*, forced: `rad_rad_weak` +9.2 (1.5); `rad_rad_strong` -0.5 (0.8); `floor_floor_weak` -2.0 (2.5); `floor_floor_strong` +7.1 (0.5). All four stay.
- *Two floors, never answered*, let in: `floor_floor_weak_unanswered` today's bits; `floor_floor_strong_unanswered` today's bits; `rad_rad_strong_unanswered` today's bits; `rad_rad_weak_unanswered` -3114.2 (357.3); `measured_unanswered` -11758.4 (539.4). The stay is kept all the same: those rows are one plant, and a cold floor / floor house is refused when it answers, so it must not be let in because it did not. The cost is the last such row: the measured house itself, unanswered, stays cold until it answers.
- *Direct slab*, forced: both rows improve. In `measured_direct` the hottest floor reaches 23.45 °C, and under plus over falls from 77 to 78 to 27 Kh, which the rule on the maximum allows. The stay is kept: these runs are without the two conditions, the direct slab is fed past the valve so that condition 2 has not been tried on it, and two rows are not its whole matrix. After wood it is the next stay to try in Part 2.
- **Wood.** In revision 3 three of the seven let-in rows were worse, by 0.2 to 3.2: houses that are not cold bought heat before a fire the plan does not know. With the two conditions: `one_rad_large_fire` today's bits; `large_fire` today's bits; `large_heat_low_fire` today's bits; `large_4way_fire` today's bits; `one_rad_fire` today's bits; `small_pump_fire` -2311.9 (66.5); `measured_fire` -7834.8 (177.4). The stay is kept by the decision in section 11. The probe gives the plan no fire forecast; the product has one. Held at fixed positions `large_fire` goes 80.2, 80.7, 81.0, 82.0 at 0, 0.1, 0.2, 0.3, so the harm is there once a warm wood house moves.

**On v11.0.9** (main at `771c3df7`; it changes how the solver picks its plan), with revision 4's rules: six rows, today and after, first start, gave the same twelve numbers as on the base. `zone_groups.py` is on main now and `envelope_thermal_mass` sums over its groups. The line numbers in this note are those of `dc1c2124`; the fixer looks them up again.

**What Part 1 gives up**, for not one worse row: cold houses whose outlet does not follow, and that revision 4 let move: `measured_night` (-6758 then, today's bits now), `large_night` (-1044 then, today's bits now), `large_trv19` (-29 then, today's bits now), `large_flow_write_trv21_all` (-75 then, -49.7 (15.1) now), `one_floor_trv20_all` (-8 then, today's bits now). Houses that are never cold keep today's bits, as in revision 4: `large` gave up 0.4, `one_rad` 3.2 of revision 3's gains, `large_4way` 99.5.

**What condition 2 costs**, first start: the rows it holds at today's value although they would be better without it, beside those it saves.

| Better without it: what else holds the heat | Rows | Change of the number, and Kh under the minimum |
|---|---|---|
| The water stands when the pump is off, or at night | 13 | `measured_stop` -49575, 185 → 90 Kh; `measured_stop_warm_pipe` -49575, 185 → 90 Kh; `measured_night_trv21_all` -10423, 161 → 143 Kh; `measured_night` -9692, 168 → 153 Kh; the others by 8257 at most |
| The outlet reading is slow | 2 | `measured_slow_outlet` -12126, 93 → 48 Kh; `large_trv17_21_hot_valve_slow_outlet` -135, 170 → 170 Kh |
| Thermostats shut part of the house | 17 | `measured_trv20` -11508, 98 → 56 Kh; `measured_trv19_21_all` -3121, 100 → 90 Kh; `weak_above_strong_below_trv21_all` -676, 124 → 122 Kh; `large_trv19_22_all` -414, 63 → 61 Kh; the others by 145 at most |
| The valve is set too low by hand | 1 | `measured_low_curve` -932, 122 → 120 Kh |
| One floor strong, the other weak | 1 | `strong_above_weak_below` -741, 22 → 16 Kh |

Saved by it: 17 rows that would pay 5 to 82 more, and none of them gets a warmer floor for it. So the condition gives up much warmth in some cold houses to spare others a small bill. It is kept because no house may be worse, and because the tank, the outlet and the rooms alone do not tell the two groups apart. What does, later: `water_moves` and thermostats that report (Part 3), and the valve's real curve (Part 4). A slow outlet reading needs a faster sensor; diagnostics show how far the outlet follows.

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
| `heat_energy.py` `slab_space_split`; `optimizer.py` `_house_ua_kw_per_c`, `hold_demand_kw` | None needed: hot water against heating, the whole house's loss |
| `topology.py:1544` | A list of model states: the sensor advisor replays the model and compares them. Gets `upper_slab_temperature` |
| `away.py`, `diagnosis.py` | Call `simulate_step` and copy the whole state. Nothing to change; a test with two slabs shows it |
| `accuracy.py`, `ledger.py`, `boost.py`, `early_cutoff.py`, `notifier.py`, `price_tiles.py`, `learner_progress.py`, `quick_setup.py` | Comments or text only |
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
| `flow_lift.py` `curve_supply_temp`; then `thermal_model.py` `curve_flow_temp`, `pump_arbiter.py:849` (a write), `coordinator.py:1002-1014` (the `flow_bias` learner) | The plan's curve moves; the arbiter's write and the bias learner keep the `today` end point (3.4). Behind a valve the plan prices the tank, not this curve |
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

The outlet reading corrects the curve, now that the output is right (before that it makes the prediction worse). Only where the plan does not command the valve (`manual`, `smart_read`).

**The dividing line, shared with R12-OWNER-CIRCULATION-PLANNING.** One outlet sample moves one learner at most:

| The rooms behind the valve | The sample belongs to | What moves |
|---|---|---|
| All read, all over the set point | the circulation group's drop | the drop; never the shift |
| All read, all under it | this part | the shift; never the drop |
| One over and one under, or exactly at it | nobody | neither |
| Any of them unread, or older than its limit | nobody | neither |

One pure function, `valve_sample_owner(outlet, tank, rooms, target)` in `valve_store.py`, returns `drop`, `shift` or None, and both learners ask it. Whichever of the two groups lands first brings the function with its test. No drop learner exists yet: at `07e77e49` it is a carry of the circulation group, so until then a `drop` sample moves nothing. `proto/line.py`, the measured house at the first value, a 4-way valve giving 4 K under the store:

| Outdoor, store | Curve | Rooms over: shift, drop | Rooms under | Mixed, at it, or one unread | Revision 2, rooms not asked |
|---|---|---|---|---|---|
| 10 °C, 45 °C | 27.0 | 0, sample 4 K | shift +14.0 | neither | shift +14.0 |
| 5 °C, 55 °C | 30.0 | 0, sample 4 K | shift +21.0 | neither | shift +21.0 |
| -5 °C, 60 °C | 36.1 | 0, sample 4 K | shift +19.9 | neither | shift +19.9 |

**A sample that is the shift's**: outlet at least 2 K under the tank means the valve regulates, shift = outlet less the model's curve. Else it is open, and the real curve is at or above the outlet: shift = the larger of the last shift and outlet less curve. The shift is added to the curve at every step of the plan, within -15 to +25 K and never above the tank's maximum. In memory only. Outlet unread or older than 60 min: 0, the result without the sensor to the bit.

**A learned shift does not outlive its half of the line.** It applies to steps where the plan has the rooms under the set point. Above it the drop applies if learned, else today's law. So a shift learned in a cold morning cannot raise the planned draw at 21 °C and above.

**4-way valves, all of them.** The rule asks for no layout, so it holds where the 4-way valve is stored as `two_tank_4way` and where it reads as `single_tank_valve` (no wood tank probe, or one zone). The layout only decides whether the *circulation* group learns the drop. A 3-way valve over its set point is closed: its sample goes to the drop side, which learns that nothing passes.

**Tests**: for each layout, one and two zones, and each row of the first table: feed one sample, and exactly the named learner changes, the other to the bit. Item ocp-4's case is among them: a 4-way plant, the outlet at the stores' bottoms, the room 1 K over, then 1 K under. A room over the set point with 14 K between outlet and curve leaves the shift at 0. The form is already there from Part 1.

## 8. Combination matrix and tests

From `topology.py`, `config_flow.py`, `const.py`, `mixing_valve.py` and `presets.py`; population `check_scopes.py --population`: 236 levels, 27 477 pairs. **Not offered at this commit**: zone groups (batch D brings them), a pump per zone, a selectable `slab_shunt` layout, fan convectors, planned cooling. "Same" is the base's bits. T1: `tests/features_model.py`. T2: `tests/features_plan.py`. T3: `tests/features_cycle.py`.

| Setup | Part 1 | Test | Parts 2 and 3 |
|---|---|---|---|
| No valve: one zone, two zones, no store, buffer, wood into it | Same | T1, every golden without a valve | Part 2 moves only the three wrong combinations |
| Valve, two zones, radiators / floor, both readings | Evidence; plan follows | T2: `rows.py` rows `measured*`, `large*`, `small_pump` | Own learner per zone |
| Valve, two zones, floor / floor or radiators / radiators | **Same, reason `one_kind_two_floors`** | T1, T2: rows `floor_floor_*`, `rad_rad_*` | Own slab or air per floor |
| Valve, two zones, floor / radiators | Evidence on the total; floors still exchanged as today | T2: rows `floor_rad_*` | Cured |
| Valve, one zone, floor, radiators, or unanswered | Series value by the stored answer | T1: `start.py` table; T2: rows `one_*` | Radiators heat the air; loop gone |
| **Circulation stops with the heat pump, or by the clock, and no entity says so** | The outlet does not follow the tank: `store_not_the_limit` | T2: rows `*_stop`, `*_stop_cold`, `*_night`, `*_warm_pipe` | `water_moves` |
| Pump's heat read 15 % high, 15 % low | A wrong heat moves the position by its own size, inside the span, and only in a cold house whose store is the limit | T2: every row reads 15 % high; rows `*_heat_low` read 15 % low | Section 6's gates |
| Direct slab, any mode | Same, reason `direct_slab`; written equals planned at any position | T1: 3.2's table with the position forced to 0, 0.5 and 1 | Re-tested with own slabs before it is let in |
| Valve set by hand, or read only | Nothing written; plan only | T3 | Part 4 |
| Valve written, room target | Written value is the plan's room target, no curve | T3 | Same |
| Valve written, flow target, two zones | Curve and ceiling | T3; T2: rows `*_flow_write` | Exponent |
| The same, one zone | Refused as today | T3 | Same |
| 4-way valve on one store, or stored as `single_tank_valve` | Evidence: the outlet is read, not assumed | T2: rows `*_4way` | Part 4's line, section 7 |
| 4-way valve, own wood tank, return into its bottom | Same, reason `wood` | T1 | Let in when its row passes; Part 4's line |
| Wood folded into the pump's tank | Same, reason `wood` | T1; T2: rows `*_fire`, let in, show why | Let in when their rows pass |
| Combi store, all types | Same, reason `combi` | T1 | Part 3 learns outside draws |
| Hot water in its own tank, or off | Heat to hot water is not counted | T2: row `measured_hot_water` | Same |
| Second source on the flow | Same, reason `second_source`; the 15 K spread stays | T1: today's bits | Let in when its row passes |
| Heat curve, supply set-point, frequency, on/off switch | Through the plan only; fallback set-point unchanged (3.4) | T3: one case each | Same |
| Cooling mode | Void; nothing written | T3 | Same |
| Outlet, tank, meter, power, circulation entity: each present and absent | 3.1's needs; absent means same, with its reason | T1: one case each, reason checked; form: 3.6's test | Section 6's gates |
| Lower-floor thermometer or floor return absent | Works: the draw needs neither. A floor without a thermometer cannot be cold | T1: the stand-in reading makes no floor cold; T2: rows `*_one_thermometer` | `total_only` |
| Thermostats close circuits, nobody says so: radiators only or the floor loops too, one setting or one per floor, 17 to 22 °C, behind a valve curve that fits, is too low or too hot | The valve throttles: `store_not_the_limit`. No floor cold: `no_cold_floor` | T1: item (f); T2: rows `*_trv*`, `*_low_curve`, `*_hot_valve*`, `*_open_valve` | The same two conditions hold until thermostats are known |
| Outlet or tank read in 0.5 K steps, an outlet renewed every 2 h, a store that hardly moves | Counts where the outlet is seen to follow, else today's value: `measured_coarse_outlet` -11758.4 (539.4); `measured_4way_coarse_outlet` -14228.7 (1084.5); `measured_slow_outlet` today's bits; `measured_big_tank` -8329.6 (401.3); `large_trv17_21_coarse_outlet` today's bits; `large_trv17_21_slow_outlet` today's bits; `large_trv17_21_big_tank` today's bits; `large_trv17_21_hot_valve_slow_outlet` today's bits | T1: item (g); T2: rows `*_coarse_outlet`, `*_slow_outlet`, `*_big_tank` | Section 6's gates |
| Minimum set to 19 °C (the default) or 21 °C | Cold is under that minimum | T1: a room at the minimum is not cold, one thermometer step under it is; T2: rows `*_min19*`, `*_min21*` | Same |
| Valve, two zones, the emitter question unanswered for either floor | **Same, reason `emitters_unanswered`** | T1: neither, upper only, lower only, both answered; T2: rows `*_unanswered` let in show why | Part 2: no answer keeps today's bits |
| Valve with flow target and a fallback hold | The fallback is today's to the bit | T3 | Same |
| Update, restart, snapshot restored, settings changed | Position kept; new end points start at today | T3 | Seeded from Part 1 |
| Zone groups: 1, 3 and 8 groups, mixed kinds, one pump or several, some calling (batch D) | Same until the learner takes the owner | Batch D's valve rows re-run | One strength per group, same module |
| Several kinds in one zone, fan convectors | Not offered | None | Section 4 |

**Null control**: evidence never fed gives byte-identical plans and writes in every row (T2 over the generality matrix's vectors, T3 for writes).
**Before and after, every row: two harnesses, one list of rows.**

1. **The null: `d12_no_worse/` at `fe7dcf0c`.** At each part's head, against its base: every one of its rows equal. It solves single plans on the product's own model, so evidence never moves there. A pass proves only that a house without evidence is untouched; it is not used for more. Run with the position forced to 1, it must also show the setups of 3.5 equal and at least one valve row different, or it was not looking.
2. **The effect: the closed loop.** `rows.py` becomes `dev/audit/harnesses/r12_emitter_rows.py`: independent plant, 15-minute solves, three starts, evidence as the product computes it.
3. **One list.** `proto/coverage.py` reads the D12 population from `enumerate.py d12-cells` and places every level: played by a named closed-loop row, `null` with its reason, `void`, or not read by Part 1. It exits with an error on a level nobody placed. Now: 236 of 236 (`proto/coverage.out`). A pair of levels falls under the first of the two that is `null`; else both rows play. The fixer keeps this table beside the harness, and a new level in the population fails it.
4. **No evidence to play, and why**: no valve; direct slab; one kind on two floors; combi; wood; second source; no outlet, tank or pump heat. These are 3.5 and 3.1's reasons, and the harness prints them.
5. **The verdict**: the one number of section 3 at the product's 15 minutes. Worse means the mean of three starts rises by more than today's own spread over them. A worse row, missed hot water, or a maximum broken against the rule below, blocks the merge or joins 3.5 by name.
   - **The maximum, decided by the orchestrator in the owner's place, 2026-12-25**: the maximum room temperature is a comfort limit like the minimum. A row where a floor goes over it, and today does not, passes when the Kh under the minimum plus the Kh over the maximum fall by more than today's own spread. Money never enters that comparison. Section 3, *The maximum*, names the rows.
6. **Before a stay of 3.5 is lifted**, its own closed-loop row must pass: a wood fire with the product's forecast of it, into the pump's tank and into its own; second source on the flow; combi with draws.

**Part 1's failing test, first**: (a) 3.6: save the page, read the outlet back. (b) each stay of 3.5 gives today's bits with evidence for position 1. (c) 3.2: written equals planned on the direct slab, position forced to 1. (d) one-zone radiators: emitter and loop in series give the wanted output to 1e-9, and the too-weak loop gives its stated part. (e) synthetic windows of the measured house, a floor cold and the outlet following the tank: position 1; of the large-emitter house: under 0.3. (f) the windows of (e) with the outlet held on its curve while the tank moves: no move, `store_not_the_limit`, with either floor the cold one; with the tank standing still while the outlet drifts with the weather: no move, the same reason; with every room at the minimum: no move, `no_cold_floor`; with the outlet 4 K under the tank and moving with it: position 1; a house already past 0 goes down without condition 2; with the valve written by the plan: condition 2 is not asked. `outlet_over_curve` is the most by which the outlet passed the curve of the plan, 0 where it never did. (g) an outlet that stands still while the tank moves, as from a slow sensor: no move. (h) a two-floor house with either answer missing: today's bits, `emitters_unanswered`. (i) (e) with the pump's heat 15 % low and 15 % high: the measured house still past 0.8.
**Part 2's failing test**: four combinations, equal floors, valve and no valve, one day at constant heat: each floor's emitter heat equals its share to 1e-9; today it is 0 for the upper floor on floor / floor. Then section 4's equal-heat test. Then an emitter answer changed after setup: a share of 0 or 1 left from the old combination is read as r; the user's own number is kept.
**Parts 2 and 3** change labels, the slab sensor and learner rows on the card. Previews in light and dark, desktop and mobile, for each setup, are due before approval.
**Goldens**: in Part 1 only `config_flow.json` moves, by the new field; no golden feeds evidence, so any other is a defect. Part 2 moves houses without a valve in the three wrong combinations, claimed with direction. Part 2 moves `config_flow.json` too.
**The real house**: the local seat re-runs its windows at each part's head. Part 1's claim: position 1 within two days of readings in which a floor was under the minimum and the outlet followed the tank, and a mean error at one hour under 0.3 K, from 1.7 K. The seat's first check is condition 2 itself: whether the outlet followed the tank in the cold hours of the recorded data. Where it did not, the figure is not what kept the house cold, and Part 1 will not move it.
**Mutation targets**, Part 1: the series term, the 4 times stop, the 0.85, the kind of one zone, position 0's exact bits, the three windows, the 3 in likelihood, the minimum and its comparison at exactly the minimum, the thermometer that is a stand-in, the half and its comparison, the larger of the two sums, hour to hour, the last day, that condition 2 holds only a rise, that a written valve is not asked, each stay of 3.5, a missing answer kept as None, the form row's condition, the draw's three terms, each void rule, the 2 h wait, the ceiling's `max`, the `today` end point of the fallback and its learner, the end-point check. Part 2: the share's re-reading, the upper slab's node, each row of section 4's table. Part 3: the slab term, the configured loss, each gate, the quarter rule. Part 4: each row of the dividing line, the 2 K test and the `max` of the shift.
The new modules are classified for `tests/closure.py`. No budget raise is planned. The fixer's handoff carries `tools/audit/archscore/` before and after: this note has no production code to score.

## 9. One value with the zone learner (batch D)

- The zone learner owns each group's *loss*, this group the *output*. Loss replays read the output; the total never reads a loss.
- `replay_params` in `zone_learning.py` divides `emitter_design_delta_t` by the open part. At position 0 that still works; past it, it does nothing, silently. `ThermalParameters` gets `emitter_open_part` (1.0), the owner multiplies it in, and `replay_params` sets that.
- **Its separability gate stays, and this design works with it.** A judge measured the gate again on 2026-12-25 (`b752a0e03207`): where only one group calls, the room error is worse without it in 13 of 18 cells, and it learns ratios of 0.31 and 2.16 where the truth is 1. Part 1 has one number for the house. It asks for no ratio and no verdict, and a move opens the gate for nobody: a group held as not separable stays at its configured ratio. In Part 3 *who got it* (source 2) asks that same verdict instead of a gate of its own: a zone that is not separable moves only with the total and reports `total_only`. That is section 6's row *source 1 only*.
- `emitter_share` keeps splitting the pump's heat without a valve. Behind one, output comes per group from the owner.

## 10. Rejected

- *Evidence for two floors of one kind* (revision 2): worse in the review's runs and in two of four rows of section 3.
- *Pump-on windows against pump-off windows* (revisions 3 and 4, by a ruling now withdrawn): made for a circulation pump that stops and tells nobody. Condition 2 sees the same stop, and the comparison cost the measured house six hours and about 1 900 of its number.
- *Each floor's evidence for its own circuit only, as a range of draw* (the verdict's proposal): it works, with 137 rows and none worse once condition 2 is there, but it needs a least and a most draw, two modelled slabs and a rule for equal positions, and the measured house stops at 0.6 of the way for good, 68 to 71 Kh under its minimum in three days. Condition 2 alone closes the same rows.
- *A trial step*: move half the way, watch the floor for 24 or 48 hours, keep the step only if it got warmer by heat from the store. No floor passed, not even the measured house's weak one, whose thermometer moves by less than one step in that time; and the step itself cost 2.7 to 6.5 at a noise of 0.7 to 1.7 in the houses with a cool floor. Decided by the orchestrator in the owner's place, 2026-12-25: read it from what the plant shows, instead of trying or asking.
- *A question, "one floor is kept cooler on purpose"*: with the cool floor named, `weak_above_strong_below_trv21_19` was still 13.8 worse at a noise of 0.4, because its valve throttles. And until it is answered the measured house stays cold.
- *A position per circuit*: `strong_above_weak_below` 19.9 worse at a noise of 18.1, where one position makes it better.
- *Wood houses let in with their fire hours void*: section 3's table.
- *A cold limit of its own, 0.5 K under the minimum and never over 20 °C* (revision 4): needless with condition 2.
- *A question in the form about thermostats*: users would not know at what temperature they close, and a missing answer would still need the rule.
- *A question in the form on the circulation pump*: users would not know, and a wrong answer looks like evidence.
- *Shift `flow_bias` at each move* (revision 2): section 3.4.
- *The first value at once* (revision 1): worse in two of twelve setups in revision 2's table (`f92d238c`).
- *Hold the house at today's value where the two values are close*: the small-pump house then loses all of its gain.
- *Never lower than today, or a fixed half step*: leaves the measured house cold; nothing in the settings tells the two houses apart.
- *Start from Home Assistant's history*: the package reads it only for the debug replay, and the live evidence needs hours, not weeks.
- *Parts 1 and 3 in one release*: possible, but Part 3 needs Part 2's circuits. The evidence is the small piece that makes Part 1 safe alone.
- *Only pump-off windows*: too few in cold weather, and a standing pump looks like weak emitters.
- *Only a larger number than 15 K, or another share*: still follows the pump; the total is 0.3 to 0.4 against 1.33.
- *An upper slab kept in the floor's air mass*: its heat counts nothing at the end of the plan (section 4).
- *Every two-floor house as zone groups*: the order is today's model first, and the group step has other bits.
- *Fit on the room's rise; learn the exponent; a pump-off value; a number per kind inside a zone*: the evidence is shared, too weak, measured not to exist, or cannot be told apart.

## 11. Order, hot files, carries

Part 1 on main before batch D merges, then 2, 3, 4. Part 2 also on main if batch D is not merged by then; batch D then takes it by merge. Hot: `valve_store.py`, `thermal_model.py`, `coordinator.py`; one coordinator slot each.

| Group | With Part 1 | Later |
|---|---|---|
| R12-NZONE-LEARNER (design tip `899771ef`; its open part was read at `f988e0f2`) | **Yes, an edge.** `sysid.py`: its early return in `_held_equilibrium` sits beside my changed line, and `_held_groups` uses `valve_ua(p)` times share. `zone_learning.py` `replay_params` (section 9). Whichever lands second adapts both | Part 3: the quarter rule, `coordinator.py` |
| R12-SEAM-plant-laws (`394865fc`, not on main at `771c3df7`) | **Yes, an edge.** `valve_store.py`, `sysid._held_equilibrium`, and a supply ceiling that takes `valve_ua` in houses without a valve: there the owner returns `today`, so its numbers do not move. Whichever lands second keeps that | Part 2: the circuits it bounds |
| r12-move-m4-options-schema (`843b3cb9`, not on main either) | **Yes, an edge.** It reworks `_OPTION_FIELDS` in `config_flow.py`; the new `_F` row of 3.6 is added in the table's form at that time | - |
| R12-NZONE-CONFIG-FLOW (`f756df06`) | **Yes, an edge now.** One row in `config_flow.py`, one label and help per language, `config_flow.json`: whichever lands second re-records that golden | Part 2: `zone_answers.py`, `zone_flow.py`, `quick_setup.py`, `topology.py`, all texts: an edge there |

- Carry: R12-NZONE-LEARNER (item oec-1): the group sites take their output from the owner (`valve_store.py`, three uses of `valve_ua(p) * zones.emitter_share`; `zone_physics.py` `nzone_substeps`) and its valve rows are re-run. The roster assigns another group if this one no longer owns those files.
- Carry: R12-NZONE-LEARNER (item oec-2): `emitter_open_part` in `replay_params`; the quarter rule on every ratio behind a valve. The configured exchange 0.5 against the measured 0.2 to 0.3 biases its ratios as well: this group gives the exchange no owner, the roster must.
- Carry: R12-OWNER-CIRCULATION-PLANNING (item oec-4): `water_moves` per zone and step is its input. Confirmed in the code: `space_pump_should_run` can stop the circulation pump while the plan lets the store heat the rooms. Revision 2's proposal to keep the pump on while the model draws heat is **withdrawn**: that group measured it and refused it (its item ocp-1). Until its part lands, a stop through the pump's entity voids the window. Its Part 3 asks `valve_sample_owner` (section 7) for each outlet sample; that is its item ocp-4, with the test it asks for; the function comes with whichever group lands first. Its tip `07e77e49` is Part 1 alone: it stops the pump only when a floor is at its top and none is under the day's target, so never while a floor is cold here. Those hours read off and are void here. `simulate_trajectory_batch` has no such factor today.
- Carry: R12-NZONE-CONFIG-FLOW (item oec-5): its `emitter` answer keeps one kind; `zone_emitters` is the place for more.
- Carry: R12-NZONE-CARD-DOCS (item oec-3): document the sizes, the sources and the reasons.

- **Wood, decided**: "Wood houses keep today's value in Part 1, because three of seven rows are worse. The row with the fire forecast is the FIRST thing of the next part, not a later wish: decided by the orchestrator in the owner's place, 2026-12-25."
  - So Part 2 opens with that row: a wood fire with the product's own forecast of it, into the pump's tank and into its own. If it passes, the `wood` stay is lifted there.
  - **Measured after that decision**: the three worse rows were revision 3's. Now none of the seven is worse (section 3). The stay does not change by that; whoever took the decision may want to know it. Cold wood houses are what waits: `measured_fire` is under its minimum 78 to 79 Kh today, 46 to 47 let in.

**The two decisions of 2026-12-25**, by the orchestrator in the owner's place. The maximum as a comfort limit: section 8, point 5, used by `measured_trv21_hot_curve` and `measured_hot_valve`. The thermometer 0.5 K low as a fault of a reading: no row needs it any more, 3.1's table.

**Tasks for the fixer, from the verdict's notes** (the fifth, why the probe's measured house stays cold, is answered in section 3):

1. **3.4**: the written fallback is the curve alone. Test the curve at the three positions, and the learned bias beside it.
2. **An answered house may never have answered.** `quick_setup.derive` stores radiators above and floor heating below even when the two answers are missing, and nothing later tells that from an answer. No harm is shown by the four wrong-kind rows, let in. The release note asks owners of two-floor houses to *check* both answers, not only to give them.
3. **`proto/coverage.py` before the table guards anything**: a heat meter that is present is not `no_pump_heat`; a room source's power entity is a `second_source` stay and not `measured_heat_low`; the COP and house supply entities are read by 3.1 and are not "through the plan". Each level is placed by its own line.
4. **The seam has moved**: `ff7324ce56` took the two-zone and valve code out of `thermal_model.py` into `valve_store.py`. Section 5's census is made again on the branch's base: the readers, not only their line numbers.

**Run here**, on the base, on machines of their own (`proto/box.sh`): every row of `proto/rows.py`, three starts, 144 rows judged, the stays let in or forced (`proto/rows.jsonl`, `proto/rows.out`). The rows that never moved were run at `e021d40d`, where *follows* was divided by the tank's change alone. The definition of 3.1 is never larger, so it can only refuse more, and a row that never moved there does not move here; five of them were run again as a check. Every row that condition 2 let move there was run again with the definition of 3.1. Where the plan writes the valve condition 2 is not asked, so those runs stand. First start only: every row without condition 2 (`proto/no_store.jsonl`), and without condition 1 the 46 rows that it alone holds (`proto/no_cold.jsonl`). Ten rows with thermometers 0.5 K low (`proto/bias.jsonl`); 6 over ten days, one start (`proto/long.jsonl`); `proto/balance.py`. The rejected ways of section 10 were run with `proto/rows.py` as it stands at `2fd88b5e` and `18e749c4` on this ref. `form.py`, `coverage.py`, `line.py`, `start.py`, `slabs.py` and `combos.py` are unchanged since a review reproduced them; `limits.jsonl` is revision 4's.
**Not run**: any product test suite; the evidence inside the coordinator, at the cycle's own length (the probe reads every 5 min), with a reading lost, or beyond ten days; `d12_no_worse/` (there is no code to run it on); closed-loop rows for combi, second source, a wood tank of its own, zone groups, cooling, the direct slab with floor heating above, and each heat pump actuator: the first three are stays, the rest are read from the code; a fire with the product's forecast; Part 4's shift inside a plan; the upper slab, the exponent, mixed zones and fan convectors in the product's step; the learner probes of section 6 (`learn.py`, `zones.py`), unchanged from revision 2; the architecture score. The form probe uses the test suite's stand-in for Home Assistant. The probes read nothing from a real installation.

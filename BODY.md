Behind a buffer tank the heating circulation pump now stands while the rooms are warm, so the heat stays in the tank instead of running into rooms that are already at the top of their band (Part 1). The plan is made with the water still for the hours it expects the pump to stand (Part 2). Parts 3 and 4 of the design are carries.

Part 1 is ece754ae17f00b46d90f04029485a7a207012a14 and its reviewed code is not touched. Part 2's delta is `git diff ece754ae17f00b46d90f04029485a7a207012a14...HEAD`. The whole is stacked on batch D at 4a44a6f34277cbe03b5208247b718418bf136c6e.

The approved note 07e77e49 covers Part 1 and carries Part 2 to section 4 of its earlier version d22ec1fd, which is what is built here. That section kept every store that also makes hot water out of Part 2, by an explicit list, because the told plan missed more hot water there. The coordinator's order of 25 December asks for no row exception, so there is no list. Its warning shows again in the first question below.

## Questions that must be ruled on before the merge

The four rows of the blocking verdict, three days, both valves, both start tanks, three draws, 48 pairs a rule:

1. **The missed hot water of the verdict came from the harness, not from Part 1.** Installs 661, 8 and 655 have a hot-water coil in the wood tank. The plan counts on it; the harness's plant had none, so the plant ran short of heat that a real house takes from the wood tank. With the coil in the plant, at the plan's own effectiveness and up to 15 % off like every other parameter, **Part 1 alone misses more hot water in 0 of 48 pairs, and install 661 in none**. On the old plant (`--no-coil`) install 661 is not cleared by Part 2 either: 3 of its 4 cells still miss more. So Part 2 is not what clears 661.
2. **Part 2 makes one cell worse.** Install 8, 3-way valve, start tank 65: missed hot water in three days is 0.78, 0.32 and 0.33 h today, 0.48, 0.17 and 0.03 h with Part 1, and 0.75 h in all three draws with Part 2. Install 8 from 50 behind the 3-way valve is over in one draw of three by 0.08 h. Over the row's four cells Part 2 still misses less than today in every draw (3.88, 2.33, 3.99 h against 5.19, 3.13, 4.49 h). Cause: the told plan credits the warmer wood tank, buys no hot water in the morning of the first day where the untold plan buys 0.25 kWh, and has no margin when the plant draws more than the plan expects.
3. **Matrix row 7 behind the 3-way valve stays worse, with either part**: +5.2 on 399 from 50, +7.8 on 660 from 65, in all three draws; behind the 4-way valve it is better by 42 and 153. Cause: that row buys no space heat in any solve, so its bill is the same 6.36 and no plan can change it. Stored fire heat reaches the slab on a later hot day. It is when Part 1 releases the heat, not what the plan knows.

What Part 2 gains in these rows is small: install 655, 4-way from 65, falls from 160 to 139, and the bill falls by up to about 1 in other cells of installs 655 and 8.

Question: do Part 1 and Part 2 land together with the cell of point 2 open, or does Part 1 land alone, which on the corrected plant misses no more hot water in any of these pairs? And is matrix row 7 judged by the cell or by the row, whose four cells together fall? I added no limit and no exception for either.

**The wide three-day play of every case where the stop acts is owed.** It runs once, on the head joined with batch D2's final head, which is not named yet. Part 1's own three-day figures below were made on the plant without the coil, so their hot water does not hold for houses with one.

## What a user sees change

- In a house with a mixing valve, a buffer tank of 100 litres or more whose volume is entered, a heating pump entity, no combi store and no zone groups: the pump stops when a room reaches the top of the comfort band while every room is over the day's highest target. It runs again when any room is back at that target.
- It runs at once when it freezes outside, when a room is within 0.3 °C of its floor, when a tank that a fire or another outside source heats is over its maximum less 3 °C (67 °C by default), when a reading it needs is lost, and under boost, comfort mode, a fault hold or a second source that heats.
- A stand of 24 hours is broken by a run of 10 minutes, so that the pump does not seize.
- When Home Assistant stops, a pump that only this stop holds is told to run.
- Every other house: nothing changes. The help text and the guide say which houses these are, in all six languages.

## How it is built

Part 2:

- `WeatherSeries.space_flow`, one optional number for each step, multiplies the heat drawn behind the valve in the step, the joint walk and the batch, where the metered step's factor already stood. None is today's plant bit for bit.
- `pump_schedule.PlannedStop.flow` walks `tank_stop` on the solved plan. `circulation.planned_flow_of` hands it to the solve as `SolveInputs.flow_of`; the optimizer does not know the rule, only that a plan has a flow. Then one more solve, started from the first plan.
- Payment: `optimize()` freed hand pins in three copies of one loop. They are two functions in `manual_plan.py`, beside the encoding they read. `class_excess_loc` falls to 15429 and no row rises.
- The savings reference and the what-if pair keep today's pump, on both sides of each comparison.

Part 1:


- `pump_schedule.py` decides and stays pure. `space_pump_should_run` is not edited; the command is today's answer and not `tank_stop`, so the change can only add a stop.
- `away.py` gives the band (`delivered_band`) from the fields the solve itself is given (`_planned_fields`, now shared with `solve_bands`).
- `circulation.py` writes, remembers the stop and hands back. `learning_freeze.py` holds the learners' one new fact. The coordinator only passes values.

### The five notes of the design's verdict

1. **The band after a return.** The steps from `away_until` on read the configured band. Check: "away with a return inside 24 h: a room between the away target and the configured one is heated for the return, never held".
2. **The hand-back when Home Assistant stops** waits for a write in flight (`off_restore.async_landed`), sends through `off_restore.writing`, and only then calls `async_close`. The check records the `closing` flag at each send: false at both. A pump that today's rule has stopped is left alone and nothing is closed.
3. **The stop is forgotten when the pump is handed back**: Off, a stale plan, a day of cooling, and an Off whose restore wrote nothing. Null control: a stop that nobody handed back is still there the next day.
4. **The curve's comfort evidence and the occupancy evidence are refused** while the pump stands or has just changed, like the other room readings. A room that is warm with no water moving says nothing of the curve, nor that the resident is content with what the plan did. A learner that waits an hour loses an hour; one that learns from it keeps the error.
5. **The full run** is under Figures.

### Departures from the design, each to the safe side

- **Zone groups stay as today.** The design read a tree where they were not built. Groups have their own targets, and one band for the house does not answer for them. The harness has no plant with groups. This is the design's carry ocp-5.
- **A listed room's own thermostat target counts**, up to the top of the band. A room that asks for 23 °C is not held at 22 °C.
- **Outside heat that is detected but not configured** also draws the tank line, so an undeclared fire cannot overheat a tank behind a standing pump.
- **The tank line reads the wood tank's top thermometer.** With only the bottom one the store counts as unread, and today's answer stands.

## Rules and constants

Every one this change adds. None was added for one row of a test. The limits come from the user's own settings, from physics or from the pump.

| Rule or constant | Where it comes from | Without it |
|---|---|---|
| Begins with a zone at the top of the band | the user's maximum | begun 0.2 K earlier, install 974 pays 0.035 more in each of 6 solves |
| Begins and holds with every zone over the day's highest target | the user's targets, over the 24 h the solve plans | the plan has to buy heat again for the target that comes; the first form, which read the hour's target and the warmest zone, is worse on install 978 |
| A listed room's thermostat target counts, up to the top of the band | the user's setting on that room | a room that asks for heat is held cool |
| The rooms' floors with the existing 0.3 K, freezing at 0 °C | the two rails today's rule already has, same constants | a cold room or a frozen circuit |
| Only a reading of this cycle counts | the rule every actuator follows | a pump stopped on a held or planned temperature |
| `TANK_LINE_MARGIN_K` = 3 K under the user's buffer maximum, only for a store that heat we do not command warms | physics: a fire cannot be switched off, so the tank needs a way out before its ceiling; the heat pump stops itself | a fire fills a closed-off tank |
| `STOP_WAIT_S` = 30 min between two changes | wear: a relay and a pump motor that would follow a sensor's noise at the limit | chatter |
| `STAND_MAX_S` = 24 h, `EXERCISE_S` = 10 min | a wet pump that stands for days seizes | a seized pump after a warm week |
| A proven tank: throttling valve, an entered volume, 100 L (`buffer_is_store`, the product's own line) | physics: without a store behind the valve a standing pump keeps no heat | today's pump is right there |
| Not a combi store | its water is also the hot water, which this part does not plan; the design measured a higher bill there and Part 4 finds out why | installs 119, 407 and 513 pay more |
| Not zone groups | they have targets of their own and one house band does not answer for them | a group could be held under its own target |
| Overridden by boost, comfort mode, a fault hold, no plan, a second source that heats | someone or something else decides then | the stop would work against it |

Part 2 adds no constant and no threshold:

| Rule | Where it comes from | Without it |
|---|---|---|
| Where the plan expects the pump to stand is `tank_stop` itself, walked on the plan's own rooms, from the stop that holds now | the live pump's own rule, one judgement for both | the plan and the pump disagree by construction |
| At a standing step every circuit behind the valve draws nothing | physics: no water moves | the plan empties a tank that stays full |
| A plan with no stand in it is not made again | nothing changed | a second solve for the same plan |
| A day pinned by hand keeps the plan its pins made | the existing rule of the valve's hold schedule | the release of an unsafe pin would have to run again |

### Combination matrix

"P" is played in the closed loop, "W" is a check of what the coordinator writes, "L" a check of what the learners are told.

| Setup | Behaviour | Proof |
|---|---|---|
| No pump entity | nothing written, nothing remembered | W, L |
| No throttling valve; volume not entered; tank under 100 L | as today | W, L |
| Combi store | as today | W, L |
| Zone groups | as today | check on `tank_between` |
| Valve and tank, one zone, radiators or floor (111 rows) | stops | P, W |
| Valve and tank, two zones (136 rows), direct slab, two tanks on a 4-way valve, joined or separate | stops when one zone is at its top and none under the day's target | P, W |
| Two zones, lower thermometer missing | judged on the zone that is read | W |
| Hot water off, from its own tank, or from a coil in the wood tank | stops | P |
| Wood furnace with its own tank | stops while its top is at or under the line | P; installs 974 and 978 by name |
| Wood furnace into the buffer | the same line on the buffer | P (setting added), W |
| Outside heat entity, or outside heat detected | the same line | W |
| Tank thermometer missing | with a fire: as today; without: not read | W |
| Second source under manual control, delivering or unknown | as today | W |
| Curve range from 0 | today's stop kept, the new one added | P, W |
| Valve set by hand, read or written | stops | W |
| Economy, auto | stops | W |
| Comfort mode, boost mode, space boost, fault hold, no plan | as today | W |
| Off, stale plan, cooling | handed back, the stop forgotten | W |
| Away, holiday, day and night targets | the band the solve is given | checks on `delivered_band`, W |
| Outdoor lost; all zones lost | as today | W |
| Freezing; a room near its floor | runs | P, W |
| Pump entity unread | the learners are told "mixed" | L |
| Thermostats that close zones | not on this tree | carry |
| Part 2: every row above that stops | the plan is told, with the zones that are read and the store the fire warms | checks on the solve's inputs; parity of step, joint walk and batch for one zone, two zones, a wood tank, a direct slab and a second source |
| Part 2: every row above that stays as today; a reading lost; hand pins | the solve is told nothing | null checks on the solve's inputs and on the plan |
| Part 2: a wood tank the plan does not model apart (one zone) | its heat is read on the one store the plan has | check on `fired_track` |

## Head

0d93479e41e951918029a19ceeeff418d6fd2c8e

## Mutation proof

Part 2: 14 places of the table's own operators, each red on a mutated copy, and 20 more by hand on what the operators do not draw, all red. Three of the 20 survived at first and got a check each. Examples:

- the flow factor dropped from any one of the six laws or walks: "a stand is the same to the last bit in the batch, the step by step and the joint walk" fails.
- the stop that holds now not handed over: "a stop that holds now is where the plan's own begins" fails.
- the repair of a full tank left on the old weather: "the full tank's repair walks the plan with the water still too" fails.

Part 1:

Every site the diff adds or edits was mutated on a copy of the tree and the two new sections run against it: every one is red. 35 more by hand, on what the table's operators do not draw (the 24 hours, the 30 and the 10 minutes, the coldest zone against the warmest, each part of `tank_between`, whose heat the line reads, the buffer's ceiling, each override, the wait for a write in flight, the close, the hand-back's listener, the forgotten stop, the return inside the plan): 35 of 35 red. Examples:

- `min(temps) > house.target_c` as `max(...)`: "it holds until the coldest zone is back at that target" fails.
- `**_planned_fields(...)` as `_solve_fields(...)`: "away with a return inside 24 h" and the band's table fail.
- `restored=_space_restored` dropped: "the stop is forgotten when the pump is handed back" fails.
- the wait for a write in flight dropped: "when Home Assistant stops" fails.
- `boost` or `fault_hold` out of `overridden`: "every row that stays as today" fails.

## Unpinned sites

None from this change. `tests/mutation_table.py` counts 1139 unpinned places at batch D, 1139 after Part 1 and 1139 here. Each new place has a row under `tests/mutation_ledger/`, measured on the new section run alone; one, `if TYPE_CHECKING:` in `circulation.py`, is triaged as equivalent. Seven rows went with the lines that left the coordinator and `solve_bands`.

The check measures against main, so it also counts what batch D adds. These 647 places are batch D's, each left to batch D's own pull request:

<details><summary>batch D's places</summary>

- custom_components/heatpump_optimizer/arbiter_record.py:151 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/arbiter_record.py:152 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/arbiter_record.py:153 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/arbiter_record.py:170 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/arbiter_record.py:176 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/arbiter_record.py:266 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/away.py:404 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/away.py:407 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/away.py:440 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/away.py:448 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/away.py:451 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/batchmath.py:73 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/batchmath.py:73 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/batchmath.py:74 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/batchmath.py:75 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/batchmath.py:76 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/batchmath.py:76 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/comfort_band.py:121 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/comfort_band.py:121 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/comfort_band.py:121 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/comfort_floor.py:15 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/comfort_floor.py:46 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/comfort_floor.py:46 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:1332 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:2053 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:2779 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:2791 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:2798 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:2806 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:2817 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:2817 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:2820 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:3029 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:3588 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:3624 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:3626 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:3627 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:3629 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/config_flow.py:3834 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:978 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:978 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1145 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1147 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1149 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1149 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1150 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1152 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1154 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1168 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1169 CMP_BOUND*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1169 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1171 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1182 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1184 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1188 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1260 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1294 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:1321 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:2515 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:4726 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:4726 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:5018 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:5023 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:5175 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:5179 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:5179 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:5270 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:6398 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:6695 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:6790 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:6843 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:6843 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:6862 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:6881 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:6881 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:7874 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/coordinator.py:7874 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:41 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:46 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:359 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:361 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:371 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:372 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:375 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:376 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:379 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:390 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:394 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:394 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:411 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:414 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:422 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:422 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:424 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:434 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:435 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:437 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:438 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:445 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_charges.py:445 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/dhw_planner.py:714 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/disinfection.py:93 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/disinfection.py:93 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/disinfection.py:243 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/disinfection.py:261 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/disinfection.py:261 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/disinfection.py:263 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/disinfection.py:273 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/drift.py:108 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/drift.py:108 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/drift.py:108 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/duty_switch.py:666 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/duty_switch.py:666 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:192 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:211 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:269 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:269 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:288 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:288 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:299 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:323 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:325 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:325 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:326 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:328 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:328 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:341 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:356 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/early_cutoff.py:356 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/entity.py:56 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/entry_config.py:186 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/entry_config.py:187 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/entry_config.py:475 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/external_heat.py:184 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/external_heat.py:185 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/external_heat.py:186 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/external_heat.py:188 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/external_heat.py:188 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/external_heat.py:417 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/external_heat.py:460 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/fabric_learning.py:167 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/fabric_learning.py:182 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/fabric_learning.py:186 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/fabric_learning.py:434 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/fabric_learning.py:489 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/fabric_learning.py:582 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/fabric_learning.py:593 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/fabric_learning.py:598 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/fabric_learning.py:611 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/fd_gradient.py:37 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_curve.py:275 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_curve.py:275 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_curve.py:296 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_curve.py:463 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_curve.py:463 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_curve.py:623 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_curve.py:665 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_curve.py:679 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_curve.py:684 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_price.py:39 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_price.py:45 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_price.py:47 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_price.py:49 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_price.py:60 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_price.py:61 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/heat_price.py:71 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/inputs.py:1508 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/inputs.py:1510 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/inputs.py:1573 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/inputs.py:1575 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/inputs.py:1591 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/inputs.py:1593 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/inputs.py:1596 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/inputs.py:1601 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/learner_progress.py:263 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/learner_progress.py:263 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/learner_progress.py:268 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/learner_progress.py:277 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/learner_progress.py:281 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/learner_progress.py:325 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/learner_progress.py:338 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/ledger.py:92 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/legionella.py:548 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:32 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:57 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:71 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:83 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:86 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:107 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:123 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:125 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:143 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:162 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:162 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:164 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:176 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:178 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:180 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:193 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:193 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:196 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:199 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:208 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:213 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/lockstep.py:213 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/manual_plan.py:322 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/manual_plan.py:322 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/notifier.py:131 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/off_restore.py:269 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/off_restore.py:271 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/off_restore.py:271 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/off_restore.py:273 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/off_restore.py:277 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/off_restore.py:469 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/off_restore.py:469 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/off_restore.py:471 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:312 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:314 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:397 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:400 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:405 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:411 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:413 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:414 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:899 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:908 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:994 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:996 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:996 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:996 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:999 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1072 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1095 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1108 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1109 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1109 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1109 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1112 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1119 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1121 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1122 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1126 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1139 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1139 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1303 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1305 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1336 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1353 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1355 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1365 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1435 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1741 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1748 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1764 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1772 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1835 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1842 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1905 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1956 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1966 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1967 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1969 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1986 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1986 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1986 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2050 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2050 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2050 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2054 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2061 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2065 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2067 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2078 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2171 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2181 CMP_BOUND*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2188 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2189 CMP_BOUND*3: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2190 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2193 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2196 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2197 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2208 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2211 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2212 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2898 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2909 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3425 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3425 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3425 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3426 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3587 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3590 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3641 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3677 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3685 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3686 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3698 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3698 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3700 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3715 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3719 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3860 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3860 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3862 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3869 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:4136 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:4184 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5015 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5017 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5036 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5046 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5120 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5185 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5260 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5260 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5297 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5310 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5376 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5499 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5590 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5595 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5765 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5765 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5873 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5880 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5882 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5894 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:5896 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6176 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6180 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6187 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6187 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6189 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6191 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6324 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6413 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6417 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:6419 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/plan_rows.py:21 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/plan_rows.py:30 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/plan_rows.py:44 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/plan_rows.py:50 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/plan_rows.py:56 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/plan_rows.py:70 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/price_tiles.py:239 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:96 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:100 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:101 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:127 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:127 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:137 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:139 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:144 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:164 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:176 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:191 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:195 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:195 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/published_plan.py:207 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:625 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:669 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:709 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:1504 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:1504 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:1702 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:1704 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:1747 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:1750 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:1761 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:1761 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:2059 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:2064 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:2066 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:2265 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_arbiter.py:2286 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:118 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:120 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:123 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:125 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:157 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:157 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quick_setup.py:202 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quick_setup.py:204 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quick_setup.py:208 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quick_setup.py:215 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quick_setup.py:215 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quick_setup.py:217 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quick_setup.py:219 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quick_setup.py:221 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quick_setup.py:250 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quick_setup.py:252 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quick_setup.py:252 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quick_setup.py:256 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quick_setup.py:258 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quiet_windows.py:247 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quiet_windows.py:247 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quiet_windows.py:275 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quiet_windows.py:340 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quiet_windows.py:408 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quiet_windows.py:408 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quiet_windows.py:436 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/quiet_windows.py:442 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_history.py:312 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_history.py:353 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:359 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:361 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:362 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:368 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:368 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:370 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:379 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:380 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:580 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:610 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:619 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/room_source.py:620 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:339 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:341 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:366 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:404 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:408 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:410 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:420 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:422 CLAMP_DROP*3: batch D's, dispositioned there
- custom_components/heatpump_optimizer/rooms.py:423 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/running_signal.py:105 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/sensor.py:1037 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/sensor.py:1070 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/sensor.py:1294 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/sensor.py:1485 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/sensor.py:2029 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/settings_index.py:216 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/slot_drivers.py:120 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/slot_drivers.py:123 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/store.py:1337 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/store.py:1346 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/store.py:1355 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/store.py:1358 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/sysid.py:232 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/sysid.py:293 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/sysid.py:305 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/sysid.py:410 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/sysid.py:412 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/sysid.py:455 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/sysid.py:455 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/sysid.py:1968 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/sysid.py:1971 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/sysid.py:1971 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:779 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:785 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:861 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:867 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:916 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:921 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:923 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/tariff.py:928 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:632 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:632 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:643 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:651 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:695 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:695 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:697 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:698 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:698 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:704 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:705 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:705 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:956 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:956 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:959 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:959 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:1939 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2188 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2188 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2188 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2210 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2211 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2294 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2294 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2336 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2343 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2355 CMP_BOUND*3: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2355 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2357 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2358 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2363 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/thermal_model.py:2363 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/topology.py:1269 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:213 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:215 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:517 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:519 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:521 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:538 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:544 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:548 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:550 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:551 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:557 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:1300 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:1313 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:1316 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/valve_store.py:1322 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_groups.py:444 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_groups.py:468 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_groups.py:468 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_groups.py:469 CMP_BOUND*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_groups.py:476 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_groups.py:486 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_groups.py:526 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_groups.py:526 CMP_BOUND*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_groups.py:526 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_groups.py:529 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_groups.py:532 CMP_BOUND*3: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_groups.py:533 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:69 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:74 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:77 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:80 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:93 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:93 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:93 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:103 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:137 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:150 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:158 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:161 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:161 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:165 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:166 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:168 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:168 CMP_BOUND*3: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:170 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:170 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:178 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:189 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:192 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:192 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:194 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:205 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:205 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:221 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:229 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:240 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:240 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:242 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:247 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:250 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:264 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:275 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:277 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:285 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:289 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:298 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:320 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:325 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:338 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:342 CMP_BOUND*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:342 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:344 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:347 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:352 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:375 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:379 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:392 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_learning.py:404 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:33 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:59 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:83 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:83 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:90 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:91 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:92 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:93 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:94 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:116 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:121 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:125 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:127 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:128 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:132 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:133 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:134 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:134 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:137 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:139 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:141 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:150 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:152 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:155 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:161 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:164 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:165 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:169 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:170 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:182 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:186 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:187 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:191 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:196 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:202 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:211 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:220 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:220 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:226 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:239 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:239 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:240 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:241 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:242 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:276 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:302 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:304 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:306 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:312 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:317 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:325 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:359 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:374 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:374 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:378 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:382 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:387 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:392 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:394 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:414 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:418 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:419 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:420 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:421 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:434 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:455 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:458 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:460 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:461 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:485 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:486 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:500 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:503 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:515 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:519 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:520 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:525 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:528 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:540 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/zone_solver.py:549 RETURN_DEL: batch D's, dispositioned there

</details>

## Null control

- On the base the first check of a warm house with 500 L and planned heat fails: the pump is told to run.
- 19 setups that stay as today tell the pump to run and record no stop. A grid of 24 states: wherever today's rule stops the pump, the command is stop; without the entered volume the two agree in every state.
- The harness's own controls: a price moved by a millionth against itself, and three planted forms. The earlier start (0.2 K under the top) is worse on install 974, the first form on install 978, a pump that stands all day on install 974.

## Figures

Part 2, the short checks: `python3 dev/audit/harnesses/r12_circulation_tank_stop.py judge` on what `play` writes with `--hours 72 --rules today,part1,stop` and the draws `@1` and `@2`, on installs 661, 8 and 655 and matrix row 7. `stop` is the product, `part1` the same stop with a plan that is not told.

| Rule against today, plant with the coil | Pairs | Better | Same | Worse on the number | More hot water missed |
|---|---|---|---|---|---|
| Part 1 alone | 48 | 36 | 6 | 6, all matrix row 7, 3-way | 0 |
| Part 1 and 2 | 48 | 36 | 6 | the same 6 | 3, all install 8, 3-way |

| Rule against today, the old plant (`--no-coil`), one draw | Pairs | Worse on the number | More hot water missed |
|---|---|---|---|
| Part 1 alone | 16 | 2, matrix row 7 | 6 |
| Part 1 and 2 | 16 | 2, matrix row 7 | 7 |

- Heat pump starts fall by 66 with Part 1 and by 82 with both, over the 48 pairs.
- Install 8's own hot water under today's rule moves by up to 0.63 h between draws of a millionth in the price, so its single cells are noisy; in the cell of question 2 the told plan gives 0.75 h in every draw.
- Tried and not kept: the stand hours are read on the first plan's rooms, which moving water heated, so late in the day they are too many (95 steps against 24 in one solve). Walking the same schedule again with the water still until it agrees changed no hour that is acted on: the same 0.75 h in all three draws. It is a known limit.
- Scoped suites at this head: green on it are `features`, `features_actuation` (433 checks), `features_model` (672), `features_plan`, `golden` (57 scenarios, no drift against ece754ae17f0), `env_drift`, `guard_pins`, `cycle_lane`, `class_ratchet`, `doc_claims`, `structure` and `typing_ruler`; the other scoped scripts ran at f1e42c8b93, before the last tidying of Part 2's code. Three plays repeated on this head give the decisive run's figures to the last digit. The freeze check of `features.py` holds, run by itself.

Part 1, on the plant without the coil:

The plays come from `python3 dev/audit/harnesses/r12_circulation_tank_stop.py judge`, on what its `play` writes. Its rows are `d12_no_worse/rows.json` at 80b11054. The plant has no ThermalModel. "Worse" is more than 0.02 or 0.1 % on the one number. "Pairs" are plays of today and of the stop from the same solve.

| Run | Pairs | Stop acts | Better | Same | Worse |
|---|---|---|---|---|---|
| All 247 rows, both valves, both start temperatures, default curve range | 988 | 269 | 175 | 813 | 0 |
| The same with the curve range from 0 | 988 | 258 | 168 | 820 | 0 |
| Every 13th row, two more solves a side | 152 | 44 | 28 | 124 | 0 |
| A fire into the buffer, every third row without a fire | 140 | 48 | 36 | 104 | 0 |
| A solve every hour, 19 cases where the stop acts | 19 | 19 | 11 | 8 | 0 |
| Three days, 103 cases where the stop acts | 103 | 103 | 64 | 38 | 1 |

- In the two full runs no case has more hot water missed, longer time under the minimum or a peak more than 0.05 K higher. Heat pump starts rise by 13 over the 988 days of each run. The bill alone rises by more than 0.02 in 6 and 5 cases, where the comfort it buys is worth more.
- With a fire into the buffer the peak is 0.2 K higher in one house, install 817, in 2 of its cases: 4.36 K against 4.17 K over the top. Its number falls by 4 %.
- Six paired solves each. Install 974 is the same as today in all six; begun 0.2 K earlier it is 0.035 worse in all six. Install 978 is better in all six and the first form worse in all six.
- The 10 minute run after 24 hours costs nothing: 8 three-day cases that reach it give the same number to three decimals with and without it, where the pump would stand 55 to 64 hours.
- The run was made at a snapshot of this branch. `tank_stop` was rewritten once after it, for its complexity: 200000 random states give the same answer before and after, and the repeats and extra plays above ran on the new form. The solver is the base's.
- Suites at this head, all green: `features`, its seam scripts `_actuation`, `_cycle`, `_dhw`, `_inputs`, `_model`, `_plan`, `_surface`, `config_flow_steps`, `golden`, `env_drift`, `doc_claims`, `guard_pins`, `class_ratchet`, `typing_ruler`, `structure`. No golden moves and both claim files are untouched.
- Structure: `python3 tests/structure.py` records three rows lower (class_excess_loc 15435, max_class_loc and module_excess_loc 19964). No row rises.

## Architecture score

Architecture score: dS +0.0000 NULL (Part 2, ece754ae17f0 to this head; `hub_solve_writes` is left out on both sides, see Red checks)

Part 1 alone, as it was handed off:

Architecture score: dS +0.0035

coord_footprint 2469 to 2463, batch D at 4a44a6f3 to this head. One metric is left out on both sides, `hub_solve_writes`: on batch D's tree it does not end (see Red checks).

## Raise justification

Neither part raises a cap. Measured against main the diff holds one, in `tests/features_frozen_budgets.json`, and it is batch D's: that file is the same at 4a44a6f3 and at this head.

Payments tried: none here, since nothing here is raised; batch D's own pull request answers for its raise.

Part 1 alone, from batch D, reads dS +0.0035, and Part 2 dS +0.0000. The line below is what the gate asks for, main to this head, so batch D is in it. `hub_solve_writes` is left out on both sides (see Red checks). "WORSENS" comes from two rises: `coord_footprint` 2445 to 2463, batch D's (2469 before Part 1, which lowers it), and `computed_attr_access` 26 to 27, already 27 at ece754ae17f0.

Architecture score: dS +7.7913 WORSENS

## Red checks

None of these comes from this change. Each is red on the base too, except where noted.

- `tests/arch_score_head.py` and the end of `tests/entities.py` are killed for want of memory (15 GB). The cause measured for the first: `hub_solve_writes` passes 5 GB on batch D's tree and does not end, where main at 88b4b398 takes 115 s and 739 MB. The last part of `tests/entities.py` is therefore not run here; what ran before it is green but for the next line. A memory limit on that one metric would name it at once.
- `tests/entities.py`, "the unpinned total may only fall": 1139 places against a cap of 779. The base has the same 1139.
- `tests/harness_headers.py`: `qs_rules.py` reads the device rule as not done, on the base too, since the device's name fields became plain.
- `tests/mutation_table.py`: the ledger held one row for a line of `entity.py` that batch D rewrote. The last commit deletes it.
- `budget-raise-gate`: the spans that batch D takes out of `tests/features_frozen_budgets.json`. This change does not touch that file. The gate is the detector, and it is cheap; batch D's own review answers it.
- `tests/stress.py`: 2 of 136 red at this head, "the probed scenarios' memory peaks" and "shoulder: cheaper than holding the setpoint" (4.76 against 3.96). Both are red at ece754ae17f0 too, the second with the same figures, where 4 more are red that compare the head with its base. None is new here.
- `governance / wave-script` at 0d93479e41e9: red by the conflict with main, on which CI runs nothing. This head does not merge cleanly with main at 381da76e7ea9: `optimizer.py` (`_lowest_arm`), the card, `docs/dashboard-card.md`, `features_plan.py`, `features_surface.py` and the claims file. ece754ae17f0 conflicts in the same six files and no line of Part 2 is in a conflict: it is batch D against main, and batch D2 is being rebuilt there. Not merged here.
- `tests/typing_ruler.py` was red once from Part 2, one argument type, and is fixed; the detector is that script, 32 s.
- Not run: `card_browser.mjs` (no card file changes), and the red history of the commits, which is read once before the merge.
- `tests / mutation` at 0d93479e41e9: red by construction on the 647 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

- The wide three-day play on the head joined with batch D2, with the coil in the plant, and the two open questions above. Carry: dismissed: meant for R12-OWNER-CIRCULATION-PLANNING on the round 12 roster (handoff/audit-r12-roster at 0b30e8b4a196), which is not on main yet; the orchestrator writes it there
- Part 3, the 4-way valve's law; Part 4, why the bill rises in combi stores. Carry: dismissed: meant for R12-OWNER-CIRCULATION-PLANNING on the round 12 roster (handoff/audit-r12-roster at 0b30e8b4a196), which is not on main yet; the orchestrator writes it there
- Houses with zone groups get the stop once `delivered_band` in `custom_components/heatpump_optimizer/away.py` answers per group. Carry: dismissed: meant for R12-NZONE-CYCLE-SURFACE on the round 12 roster (handoff/audit-r12-roster at 0b30e8b4a196), which is not on main yet; the orchestrator writes it there
- `tools/audit/archscore/metrics/hub_solve_writes.py` does not end on batch D's tree (see Red checks). Carry: dismissed: meant for batch D on the round 12 roster (handoff/audit-r12-roster at 0b30e8b4a196), which is not on main yet; the orchestrator writes it there

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

Behind a buffer tank the heating circulation pump stands while the rooms are warm, so the heat stays in the tank instead of running into rooms that are already at the top of their band. This is Part 1 and Part 2 of the approved design (`design/r12-owner-circulation-planning` at 07e77e49, verdict c44fe6bc): the stop itself, and a plan that knows where the water stands.

**This round** answers the block at 0d93479e41e951918029a19ceeeff418d6fd2c8e: matrix row 7 was dearer with the stop. The plan is now made both ways, and a stand begins only where the plan with it is lower.

It is stacked on batch D at 4a44a6f34277cbe03b5208247b718418bf136c6e. Its own change is `git diff 4a44a6f34277cbe03b5208247b718418bf136c6e...HEAD`; this round's is `git diff 0d93479e41e951918029a19ceeeff418d6fd2c8e...HEAD`.

## The block: matrix row 7

**Where the money went.** All of it is in the band terms, none in the bill. An evening fire warms a wood tank. The stop held that heat back from 21:15, through the coolest hours, and let it out in the morning, into the next hot day. No space heat is bought in this row, so the kept heat saved nothing.

**Why the plan did not see it.** This install's plan models one tank, the buffer, at about 21 °C. The heat stood in the wood tank, which that plan does not hold. The plan read the day with the stand and without it as the same to the last digit at the solve that began it, and nothing asked: the plan with the stand shipped uncompared, and the live stop acted whatever the plan said.

**The harness played a stop the product never makes here.** Row 7 names only a bottom thermometer on its wood tank. The live rule reads the top one, finds none and keeps today's pump. The harness handed the rule the plant's own top temperature. 26 of its 247 rows were played that way. It now reads only what an install names.

**The repair is for the houses like row 7 that do name one**, 56 rows, where the product did stop:

1. **The plan ranks the stand.** Both days are solved in full, as before, and the stand begins only where its day is lower by the plan's own number: bill, band, missed hot water, end heat. On a tie the pump runs.
2. **A stand that has begun stays** until the rooms, the frost or the fire line end it. I first let the ranking end it too. That was wrong: see install 974 under Figures.
3. **No stand where the plan does not hold the store the heat is in.** There its ranking says nothing. With the ranking alone such a house was still worse behind the 4-way valve: +27.2 on 1589 and +26.6 on 1445, 65 °C, in two plants.

No row, season, layout list or new constant is in it. The four notes of the verdict: the wrong name is mended; the row's figures are taken again below; the second plan is now compared with the first; the harness takes `--seed`.

## What a user sees change

- In a house with a mixing valve, a buffer tank of 100 litres or more whose volume is entered, a heating pump entity, no combi store, no zone groups, and no wood tank outside the plan: the pump stops when a room reaches the top of the comfort band while every room is over the day's highest target, if the plan is better for it. It runs again when any room is back at that target.
- It runs at once when it freezes outside, when a room is within 0.3 °C of its floor, when a tank that a fire or another outside source heats is over its maximum less 3 °C (67 °C by default), when a reading it needs is lost, and under boost, comfort mode, a fault hold or a second source that heats.
- A stand of 24 hours is broken by a run of 10 minutes, so that the pump does not seize.
- When Home Assistant stops, a pump that only this stop holds is told to run.
- Every other house: nothing changes. The help text and the guide say which houses these are, in all six languages.

## How it is built

- `pump_schedule.py` decides and stays pure. `space_pump_should_run` is not edited; the command is today's answer and not `tank_stop`, so the change can only add a stop. `PlannedStop.flow` says where the plan's own rooms make the pump stand, and `PlannedStop.keeps` which of the two plans ships.
- `optimizer.py` makes the second plan, ships one of the two and records the answer in `OptimizationResult.pump_stands`. It gained no solve in this round. A refused plan leaves no state behind.
- `WeatherSeries.space_flow`, one optional number for each step, multiplies the heat drawn behind the valve in the step, the joint walk and the batch. None is today's plant bit for bit. The savings reference and the what-if pair keep today's pump, on both sides of each comparison.
- `away.py` gives the band (`delivered_band`) from the fields the solve itself is given (`_planned_fields`, now shared with `solve_bands`).
- `circulation.py` writes, remembers the stop and hands back; `planned_stop_of` tells the solve. `learning_freeze.py` holds the learners' one new fact. The coordinator only passes values.
- Two helpers of `circulation.py` are renamed, `_flow_since` and `_stand_of`: `closure.py no-copies` refused their old names, which two test scripts use for something else.

### The five notes of the design's verdict

1. **The band after a return.** The steps from `away_until` on read the configured band. Check: "away with a return inside 24 h: a room between the away target and the configured one is heated for the return, never held".
2. **The hand-back when Home Assistant stops** waits for a write in flight (`off_restore.async_landed`), sends through `off_restore.writing`, and only then calls `async_close`. The check records the `closing` flag at each send: false at both. A pump that today's rule has stopped is left alone and nothing is closed.
3. **The stop is forgotten when the pump is handed back**: Off, a stale plan, a day of cooling, and an Off whose restore wrote nothing. Null control: a stop that nobody handed back is still there the next day.
4. **The curve's comfort evidence and the occupancy evidence are refused** while the pump stands or has just changed, like the other room readings. A room that is warm with no water moving says nothing of the curve, nor that the resident is content with what the plan did. A learner that waits an hour loses an hour; one that learns from it keeps the error.
5. **The full run** is under Figures.

### Departures from the design, each to the safe side

- **A wood tank outside the plan's model stays as today**, for the reason given under the block.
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
| Begins only where the plan with the stand is lower than the plan without it, by the plan's own number | the solve: bill, band, hot water and end heat, both days solved in full | heat is held back that saves no bought heat, and comes out into the next warm day |
| Stays, once begun, until the rooms, the frost or the fire line end it | the hot water planned since counts on the heat it keeps | a later plan ends the stand and empties the tank just before the morning's hot water: install 974 missed 0.16 h more in six of six draws |
| A listed room's thermostat target counts, up to the top of the band | the user's setting on that room | a room that asks for heat is held cool |
| The rooms' floors with the existing 0.3 K, freezing at 0 °C | the two rails today's rule already has, same constants | a cold room or a frozen circuit |
| Only a reading of this cycle counts | the rule every actuator follows | a pump stopped on a held or planned temperature |
| `TANK_LINE_MARGIN_K` = 3 K under the user's buffer maximum, only for a store that heat we do not command warms | physics: a fire cannot be switched off, so the tank needs a way out before its ceiling; the heat pump stops itself | a fire fills a closed-off tank |
| `STOP_WAIT_S` = 30 min between two changes | wear: a relay and a pump motor that would follow a sensor's noise at the limit | chatter |
| `STAND_MAX_S` = 24 h, `EXERCISE_S` = 10 min | a wet pump that stands for days seizes | a seized pump after a warm week |
| A proven tank: throttling valve, an entered volume, 100 L (`buffer_is_store`, the product's own line) | physics: without a store behind the valve a standing pump keeps no heat | today's pump is right there |
| Not a combi store | its water is also the hot water, which this part does not plan; the design measured a higher bill there and Part 4 finds out why | installs 119, 407 and 513 pay more |
| Not zone groups | they have targets of their own and one house band does not answer for them | a group could be held under its own target |
| Not where a wood tank stands outside the plan's model (any layout but two tanks with a 4-way valve) | the plan cannot rank a stand whose heat it does not hold | matrix row 7 with a top thermometer pays more in 24 of 28 pairs |
| Overridden by boost, comfort mode, a fault hold, no plan, a second source that heats | someone or something else decides then | the stop would work against it |

### Combination matrix

"P" is played in the closed loop, "W" is a check of what the coordinator writes, "L" a check of what the learners are told.

| Setup | Behaviour | Proof |
|---|---|---|
| No pump entity | nothing written, nothing remembered | W, L |
| No throttling valve; volume not entered; tank under 100 L | as today | W, L |
| Combi store | as today | W, L |
| A wood tank the plan does not model, in any layout but two tanks with a 4-way valve (62 rows, matrix row 7 among them) | as today, bit for bit | P, W, check on `tank_between` |
| A stand the plan is no lower with | as today | W, checks on the solve |
| Hand pins on the plan | no stand begins; one that has begun goes on | check on the solve |
| Zone groups | as today | check on `tank_between` |
| Valve and tank, one zone, radiators or floor | stops where the plan is lower for it | P, W |
| Valve and tank, two zones, direct slab, two tanks on a 4-way valve, joined or separate | the same, when one zone is at its top and none under the day's target | P, W |
| Two zones, lower thermometer missing | judged on the zone that is read | W |
| Hot water off, from its own tank, or from a coil in the wood tank | stops | P |
| Wood furnace with its own tank in the plan | stops while its top is at or under the line | P; installs 974 and 978 by name |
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

## Head

b9759189e037f00d6e201dd1fe4c9143343486c9

## Mutation proof

Every place the mutation table draws on this round's lines is red against this group's two sections alone, and so are 14 mutants by hand on what it does not draw. The copy without a mutant is green. By hand: a begun stand ranked again; a stand that begins on a tie; the live stop ended by the ranking, not told of it, or deaf to it; the exercise run left out of a stand; the unmodelled wood tank let in, the modelled one kept out; the plan's own walk without a stand; the full tank's repair with moving water; a refused stand published, or its solve's state left behind; the answer not published; the solve never told.

- `return self.was.begun or better(running, still) is still` as `pass`: "no stand begins on a tie" fails.
- `wanted = (was.begun or house.pays) and ...` as `... or ...`: "it holds until the coldest zone is back at that target" fails.

## Unpinned sites

None from this change. `tests/mutation_table.py` counts 1139 unpinned places at the base of this round and 1139 here. `if TYPE_CHECKING:` in `optimizer.py` is triaged as equivalent, like the others of its kind.

The check measures against main, so it also counts what batch D adds. These 676 places are batch D's, each left to batch D's own pull request:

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
- custom_components/heatpump_optimizer/optimizer.py:315 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:317 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:400 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:403 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:408 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:414 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:416 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:417 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:902 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:911 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:997 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:999 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:999 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:999 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1002 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1075 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1098 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1111 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1112 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1112 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1112 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1115 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1122 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1124 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1125 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1129 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1142 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1142 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1306 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1308 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1339 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1356 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1358 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1368 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1438 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1744 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1751 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1767 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1775 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1838 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1845 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1908 CONST: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1959 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1969 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1970 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1972 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1989 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1989 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:1989 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2053 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2053 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2053 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2057 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2064 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2068 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2070 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2081 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2174 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2184 CMP_BOUND*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2191 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2192 CMP_BOUND*3: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2193 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2196 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2199 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2200 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2211 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2214 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2215 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2902 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:2913 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3428 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3428 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3428 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3429 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3590 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3593 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3644 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3680 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3688 CLAMP_DROP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3689 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3701 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3701 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3703 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3718 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3722 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3863 BOOLOP: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3863 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3865 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:3872 CLAMP_DROP*2: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:4139 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/optimizer.py:4187 GUARD_OFF: batch D's, dispositioned there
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
- custom_components/heatpump_optimizer/pump_schedule.py:119 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:121 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:124 GUARD_OFF: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:126 RETURN_DEL: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:158 CMP_BOUND: batch D's, dispositioned there
- custom_components/heatpump_optimizer/pump_schedule.py:158 GUARD_OFF: batch D's, dispositioned there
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

- A house that never sets the stop's keys solves as before: `golden` and `env_drift` are green and no golden moves.
- 21 setups that stay as today tell the pump to run and record no stop. A grid of 24 states: wherever today's rule stops the pump the command is stop, and without the entered volume the two agree in every state.
- A plan with no stand in it, and a cold house whose stand is refused, ship the same schedule and the same number as a solve that was never told.
- In the plays, today's rule on a price moved by a millionth, beside every figure below.

## Figures

From `python3 dev/audit/harnesses/r12_circulation_tank_stop.py play ROWS 0/1 OUT --hours 72 --seed N --rules today,stop,null`, three days, a solve every 6 hours, in a plant without a ThermalModel. ROWS is `d12_no_worse/rows.json` at 80b11054. "Worse" is more than 0.02 and 0.1 % on the one number. A seed redraws the plant within 15 %. "Null" is today on the price moved by a millionth.

| Rows | Pairs | Stop acts | Better | Same | Worse | Hot water missed, today and stop, h | Largest rise, stop | Largest rise, null |
|---|---|---|---|---|---|---|---|---|
| **Matrix row 7, seven plants** | 28 | 0 | 0 | 28 | 0 | 0.00, 0.00 | 0.000 | below 0 |
| Row 7 with a top thermometer (`--set wood_tank_top_entity=sensor.w`), seven plants | 28 | 0 | 0 | 28 | 0 | 0.00, 0.00 | 0.000 | not played |
| Install 661, seven plants | 28 | 28 | 27 | 1 | 0 | 0.62, 0.00 | below 0 | 0.066 |
| Install 8, seven plants | 28 | 21 | 21 | 7 | 0 | 32.63, 30.30 | 0.000 | 0.047 |
| Install 655, seven plants | 28 | 16 | 16 | 11 | 1 | 4.13, 3.82 | 0.032 | 0.481 |
| Install 974, four plants | 16 | 6 | 6 | 10 | 0 | 3.93, 3.62 | 0.227 | 0.058 |
| Install 978, four plants | 16 | 16 | 16 | 0 | 0 | 2.40, 2.40 | below 0 | 402.497 |
| Install 817, four plants | 16 | 0 | 0 | 16 | 0 | 18.67, 18.67 | 0.000 | below 0 |
| Every reached row in a summer or shoulder climate, one cell each, 16 plants | 107 | 30 | 29 | 78 | 0 | 107.95, 107.80 | 0.001 | 636.359 |
| Every reached row in a winter climate, one cell each, 8 plants | 58 | 2 | 1 | 57 | 0 | 42.83, 42.83 | 0.000 | 7175.210 |

- **Where each play ran.** Every play of today, of the null and of row 7 at 75fe1cc3a0. Every cell in which the stop acted there was played again with the stop at 7e72f291ed, which changed only how a stand ends. After 7e72f291ed no production line changes but docstrings and one comment.
- **Row 7 under the rule that was blocked** (`--rules part1`, the thermometer named): worse in 24 of 28, the largest +43.8 on 1042. Those are the verdict's own numbers for plants 11 to 16. All 28 are now today's play to the last digit.
- **The one worse pair**, install 655, plant 12, 50 °C, 3-way: +0.032 on 28.70, a thousandth. In six paired draws it is 40.3 better in sum, and worse in one draw by 0.036. The null moves this install by up to 0.481.
- **Install 974, rise 0.227**: under a thousandth of its number, so it counts as the same.
- **Why the ranking does not end a stand.** It did at first. In install 974, plant 13, 65 °C, 3-way, the plan of midnight counted on a tank at 49 °C and bought less hot water. The plan of 06:00 ranked lower with the pump running and emptied that tank just before the morning draw: 0.16 h more missed in six of six paired draws. Now it is 0.48 h today and 0.45 h with the stop, over the six.
- **Hot water, cell by cell.** The null alone misses more than today by over 0.05 h in 34 of its 325 pairs, the stop in 2 of 353. Both of those I played in six paired draws. Install 655, plant 2, 65 °C, 4-way: 0.00 h on both sides in all six.
- **What is left, and not hidden:** install 8, plant 16, 65 °C, 3-way misses more in six of six draws, 0.02 to 0.33 h in three days, on 0.80 to 1.00 h today; its number falls from 175.7 to 22.3. The plan is 4 to 5 °C too hopeful about the coil in this plant's wood tank, with the stop and without it (planned low 45.8 °C, real 41.5 °C today; 44.0 and 39.1 with it), and it leans on that coil more when the tank is kept warm. Over the install's 28 pairs 2.3 h less is missed. The verdict judged this install not a block. The cure is the coil's law in the plan, not the pump: see Forward-carry. **Question for the reviewer: does the row decide, as the owner's rule says, or this one cell?**

- Reach, over the harness's 247 rows with a store behind a valve: the product can stop in 165. 62 have a wood tank outside the plan, 6 of them with no thermometer the stop could read. 20 more lack the thermometer of the tank a fire warms.
- Solve time: this round adds no solve. The verdict's measured ratio, up to 1.8 on a day of install 8 whose plan holds a stand, still stands; I have no figure for a small computer.
- Not played again: the one-day run of 988 pairs, the curve range from 0, and the fire into a buffer. The three-day plays of every reached row take their place.

Suites at this head: all green at 9f4b0de399, two commits before the head, which only drop two sentences of comment and one docstring; `doc_claims` and `_actuation` again at the head: `features`, its seam scripts `_actuation`, `_cycle`, `_dhw`, `_inputs`, `_model`, `_plan`, `_surface`, `config_flow_steps`, `golden`, `env_drift`, `doc_claims`, `guard_pins`, `class_ratchet`, `typing_ruler`, `structure`, `manual_plan`, `edge`, `validate`, `optimality`, `finite_boundary`, `block_duty`, `plan_view`, `deployment_shape`. Both claim files are untouched.

- Structure: `python3 tests/structure.py` records one row lower, class_excess_loc 15429 to 15426. No row rises.

## Architecture score

Architecture score: dS +0.0035

coord_footprint 2469 to 2463, batch D at 4a44a6f3 to this head; from the last handoff to this head it is dS +0.0000 NULL. One metric is left out on both sides, `hub_solve_writes`: on batch D's tree it does not end (see Red checks).

## Raise justification

This change raises no cap. Measured against main the diff holds one, in `tests/features_frozen_budgets.json`, and it is batch D's: that file is the same at 4a44a6f3 and at this head.

Payments tried: none is owed, since nothing here is raised. Where this round first went over two rows (class_excess_loc by 8, module_excess_loc by 13) it was paid with code: the choice moved to the class that owns the stop, and the hold candidate's comment lost its history.

The line below is the merge base with main to this head, so batch D is in it, with `hub_solve_writes` left out on both sides. It reads WORSENS for two rises: `coord_footprint` 2445 to 2463, batch D's (2469 before Part 1, which lowers it), and `computed_attr_access` 26 to 27, already 27 at the last handoff.

The gate's own run of the scorer does not end here (see Red checks). This line is that scorer with the one metric left out; the gate has not confirmed it.

Architecture score: dS +7.7913 WORSENS

## Red checks

None of these comes from this change. Each is red on the base too, except where noted.

- `tests/arch_score_head.py` and the end of `tests/entities.py` do not end for want of memory: `hub_solve_writes` passes 5 GB on batch D's tree, where main at 88b4b398 takes 115 s and 739 MB. The last part of `tests/entities.py` is therefore not run here; what ran before it is green but for the next line. Its freeze check was run by itself from `dev/audit/harnesses/features_freeze.py`: no refusal.
- `tests/entities.py`, "the unpinned total may only fall": 1139 places against a cap of 779. The base has the same 1139.
- `tests/harness_headers.py`: `qs_rules.py` reads the device rule as not done, on the base too.
- `python3 tests/closure.py no-copies`: `_drive`, batch D's in `lockstep.py`. This group's two were red at the last handoff and are mended. The check takes seconds and is in no step this seat's scoped `prepr.sh` runs; it is the cheaper detector, and it exists.
- `budget-raise-gate`: the spans that batch D takes out of `tests/features_frozen_budgets.json`. This change does not touch that file. In this seat the gate could not judge the body: the scorer it starts runs into `hub_solve_writes` and ends in a lack of memory, under seven limits from 2.5 to 5.2 GB alike. `prepr.sh` refuses for that reason.
- `governance / wave-script`: red by the conflict with main, on which CI runs nothing. This head and the last handoff conflict with main at 659aa761 in the same files, so none of it is this round's: it is batch D against main. Not merged here, since batch D2 is being rebuilt there and lands first.
- Not run: `tests/stress.py` (at the last handoff 2 of 136 were red, both on the base too), `card_browser.mjs` (no card file changes), and the red history of the commits, which was not read here and is read once before the merge.
- `tests / mutation` at 0d93479e41e9: red by construction on the 647 lines under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

- Part 3, the 4-way valve's law; Part 4, why the bill rises in combi stores. Carry: dismissed: meant for R12-OWNER-CIRCULATION-PLANNING on the round 12 roster (handoff/audit-r12-roster at 0b30e8b4a196), which is not on main yet; the orchestrator writes it there
- A house whose wood tank the plan does not model gets the stop once the plan holds that tank. Carry: dismissed: meant for R12-OWNER-CIRCULATION-PLANNING on the round 12 roster (handoff/audit-r12-roster at 0b30e8b4a196), which is not on main yet; the orchestrator writes it there
- The plan counts on more heat from the wood tank's hot-water coil than a weaker coil gives, with and without the stop; a kept tank makes it lean on it more (install 8, plant 16, under Figures). Carry: dismissed: meant for R12-OWNER-CIRCULATION-PLANNING on the round 12 roster (handoff/audit-r12-roster at 0b30e8b4a196), which is not on main yet; the orchestrator writes it there
- Houses with zone groups get the stop once `delivered_band` in `custom_components/heatpump_optimizer/away.py` answers per group. Carry: dismissed: meant for R12-NZONE-CYCLE-SURFACE on the round 12 roster (handoff/audit-r12-roster at 0b30e8b4a196), which is not on main yet; the orchestrator writes it there
- `tools/audit/archscore/metrics/hub_solve_writes.py` does not end on batch D's tree (see Red checks). Carry: dismissed: meant for batch D on the round 12 roster (handoff/audit-r12-roster at 0b30e8b4a196), which is not on main yet; the orchestrator writes it there

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

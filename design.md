# R12-OWNER-CIRCULATION-PLANNING: when the heating water stands still

Size L. No finder harness: owner report. Round 4, after the verdict `5e490b4f` on `853350e6`, its rulings and the orders of 25 December.
Read at `dc1c2124` (v11.0.8). On `origin/main` `0e6d4a5b` the pump's decision (`_async_drive_pumps`, `pump_schedule.py`, `circulation.py`, `learning_freeze.py`, `off_restore.py`) and the curve value (`_power_to_displace_schedule`) are unchanged. Emitter design read at `f92d238c5cd84b27184c3f7f39cc93ee13f57b83`, its section 7 at `ecb5027ffa607a6b4c64ef24055b1ff82863ef8e`.
Paths without a folder are under `custom_components/heatpump_optimizer/`. Longer than two pages, because the orders ask for the matrix here.

**In short**

- **With the default curve range the space pump all but never stops while a plan is in force.** `_async_drive_pumps` (`coordinator.py:4611`) calls the curve "driven" when the *computed* curve value is not zero, and does not ask whether the house has a curve to write to. In 10 solved houses without one, 960 of 960 steps force the pump on (`proto/driven.py`). Where the value happens to pass through 0 it can stop for a step: once, for 15 minutes, in all plays here.
- **A curve range that starts at 0** (the form allows -30 to 0, `config_flow.py:1829`) does give a value of 0 when no heat is planned. There today's pump stops when idle and warm. That stop is kept.
- **Part 1 adds one stop and removes none.** The pump runs when today's rule says run **and** the new stop does not hold. The new stop: behind a proven tank, the pump stands from the moment a room is at the top of its band until any room is back at the day's highest target. It never stands while a room is under that. The plan is not touched.
- **A combi store keeps today's pump**, by name. Three such rows were worse in the last review. Why is Part 4, on its own, and nothing waits for it.
- **In a closed loop over every row Part 1 changes** (247 rows, both valves, 494 plays), by the one number: better 123, same 371, worse 0. With the range from 0 (62 rows, 124 plays): better 23, same 101, worse 0. In no play is there more missed hot water, more time under the minimum, or a higher peak over the top.
- **The first form was worse in one row, and its repair leaned worse in a second, so the rule is now narrower**: no stop while any room is under the day's highest target, and a full tank ends the stop only when a fire can overheat it (section 2).
- **Merely dropping the curve reason is refused**: 7 of 30 re-solved cases worse, 7 miss more hot water.
- **Part 2**, telling the plan, gives more, but misses more hot water in 18 re-solved cases, all with a store that also makes hot water. Those setups stay out.
- Without a pump entity, nothing changes: same plans, same writes.

## 1. Owner

`pump_schedule.py` owns the one decision and stays pure. `coordinator.py` hands it the facts, `circulation.py` writes and hands back. Only Part 2 and Part 4 may touch `optimizer.py`, `thermal_model.py` and `valve_store.py`.

## 2. Part 1: one live stop

**The pump runs = today's answer, and not the new stop.** `space_pump_should_run` works out today's answer first, by today's lines and in today's order; the new stop can only turn a "run" into a "stop". Two optional inputs; not given, it answers as today, to the byte:

- `tank_between` (bool, default False): section 3. False: today's answer.
- `band`: the top the plan uses for this step, and **the highest target it uses in the next 24 h**, both taken from the plan's own steps (the coordinator's `_delivered_floor` gives the bottom only), and whether **the new stop** held at the last cycle. A stop that today's rule made is not remembered as one of ours.

| The new stop | When |
|---|---|
| **begins** | the warmest zone is within 0.2 K of the top, and every read zone is over the day's highest target |
| **holds on** | while every read zone is over the day's highest target |
| **may not hold, and ends at once** | outdoor unread or below 0 °C; a read zone within 0.3 K of its floor; no zone read, or band unknown; a store that a fire or other heat we do not command warms (the wood tank, or the buffer when the furnace or `external_heat_entity` feeds it) within 3 K of its maximum, or unread; boost, comfort mode, fault hold, no plan; a priced source lifting the flow |
| **waits** | 30 min between two changes of its own, except to end for a line above |

Three of these lines were changed by the play of every row (section 7):

- **The coldest room decides when it ends, not the warmest.** With one zone it is the same line. With two, the first form stopped the pump on a warm upper floor while the lower one was still cold, in the cheapest hours; the tank filled up and the heat was bought again at two to five times the price.
- **The day's highest target, not the hour's.** At 3 in the night the target is 19.5 °C and a floor at 19.9 looks warm, while the plan is heating it for the 21 °C of the day.
- **The tank line is only for heat we do not command.** The heat pump stops itself at the tank's maximum. A fire does not. The first form let a tank that a negative price had filled run into rooms already over their top.

The rows of the third line of the table are not reasons to run. They hand the pump back to today's answer, so a stop that today's rule makes stays made. The curve being driven and the plan heating now or next stay reasons to run in today's rule, and the new stop goes over them: that is its whole effect.

- **Heat pump running, minimum flow, defrost.** Behind a proven tank the heat pump charges the tank with its own pump, so the space pump may stand. Without one it is today's pump.
- **Why the curve forces the pump on, and when that is needed.** Moving the curve without water trips a unit whose own flow this pump is. Behind a tank the curve only sets how hot the tank gets.
- **Two zones, one pump**: the warmest zone stops it, the coldest frees it. A warm zone beside a cold one keeps today's pump: the overshoot there is not cured by this part.
- **A slab** goes on heating its room while the water stands. Water in the pipes holds under 1 kWh: a named limit.
- **Wear**: the wide gap between stop and start is the cap. Measured starts are in section 7.
- A stop after which no room comes back to the target (summer) has no end by itself. 24 h of standing gives a 10 min run against seizing; the harness must show it costs nothing.
- **Learners** (needed at once, since the pump will now really stand). One new fact in `learning_freeze.py`, read from the entity, never from the command:

| The pump in the interval | What happens |
|---|---|
| On throughout, or no entity | As today |
| Still throughout | Tank standing loss: its best window. `ROOM_AIR`, `SPACE_HEAT`, `METERED_SPACE_HEAT`, `DELIVERED_RATIO`: refused until Part 2 can replay a standing pump |
| Changed inside, or unread | Those four and `STORE`: refused |

- **Handing back.** Off, unload, stale plan and cooling: `off_restore.py`, as today. New (its text says that a stop changes nothing, so the text moves too): when Home Assistant stops, a pump that was told to stand is told to run. Two other stop listeners exist (`fault_log.py:320`, `room_record.py:66`), plus the worker's; the hand-back must not depend on their order. It is built on the one wait at shutdown that R12-SEAM-cycle-lifecycle designs (`3dfeec06`).
- **Restart**: the first cycle has no plan and says run; the stop is not remembered. **Power cut**: nothing can be sent; the help text asks for a relay that comes back on. Below 0 °C the pump is already running.
- **Pinned heat**: a pin moves heat into the tank, so the lines above hold unchanged. With the heating pinned off, the curve value is the lower end of the range (`manual_plan.py:417`): at 0, today's stop.

## 3. Which plumbing is proven

`tank_between` is true only when `buffer_is_store` holds **and** `buffer_tank_volume` is stored in the entry **and** `combi_tank_active` is false. The form drops an untouched default (`_omit_unstored_defaults`, `config_flow.py:2530`), so a stored number is an answer; the default of 35 L is under the 100 L limit in any case. **Quick setup** stores 500 L when the user says yes to a tank "large enough to store heat" (`quick_setup.py:87`). The yes is the answer: a tank stands between, only its size is a guess, and no line of section 2 reads the size. `topology_layout` is not read for this: it is derived, and names a tank that nobody entered.

So a mixing valve with no volume, or with 10 to 95 L, keeps today's pump. So does a combi store: `combi_tank_active` is what the plan itself uses, so a combi setting that the product ignores (no store, or a coil in the wood tank) is judged by what is really there.

## 4. Part 2: the plan is told

- The per-step weather series (`WeatherSeries`) gets one optional series, the space flow, 1 or 0. It multiplies the drawn heat where `emitter_factor` does. None: today's code, bit for bit.
- The batch path has no such factor at three calls: `_valve_two_zone_batch`, `two_zone_lift` (`thermal_model.py:4528`) and `single_valve_rates` (`thermal_model.py:4596`). All get it, with the bitwise-parity test on one zone, a direct slab and a second source.
- The mask is walked on the plan and the plan is solved once more. With pinned heat, no second solve.
- **Admitted per setup**, combi stores never (section 3), by an explicit list in `pump_schedule.py`. Its key is what the house is, never how hot the tank is today: layout, number of zones, and whether the store makes hot water. A key enters only when all its rows pass, over both start temperatures, every climate and both kinds of valve.
- **A store that also makes hot water (combi, or a hot-water coil in the wood tank) is refused by measurement**: the plan then buys less heat for the rooms, and the store is too cold at the tap.
- The free choice among masks (first round, section 3 step 2) is dropped. It won no row.

## 5. Part 3: the 4-way valve

A 4-way valve is not a fault. Above its set point it gives return water, and the return meets the **bottoms** of the stores.

- **Law**: outlet = the larger of (the smaller of hottest top and curve) and (the mean of the bottoms of the stores that are read). One tank: its bottom. Tanks joined: one common bottom. Bottom not measured: the store's temperature less a learned drop, 0 to 30 K.
- **Told apart** for every throttling layout by what the outlet (`valve_outlet_temp_entity`) reads while the pump runs and every room is over its set point. It follows the bottoms: 4-way. It falls to the room: nothing passes. 30 min windows, three days of agreement. A stored `two_tank_4way` says it at once.
- **Neither outlet nor stored layout**: today's law, by name in the matrix. A stored `two_tank_4way` without a wood probe or without two zones reads back as `single_tank_valve` (`const.py:459`), so those houses need the outlet.
- **One sample moves one learner, never both**, by the shared line of the emitter design's section 7 (read at `ecb5027ffa607a6b4c64ef24055b1ff82863ef8e`). All rooms behind the valve read and all over the set point: the drop, never the shift. All read and all under it: the curve shift, never the drop. **One over and one under, or exactly at it, or any of them unread or too old: nobody.** One pure function in `valve_store.py`, named there `valve_sample_owner`, answers; both learners ask it, and this part writes no second line.

Part 1 needs none of this: it looks at the room, not at the valve.

## 6. Combination matrix

Axes from `python3 -I tools/audit/check_scopes.py --population` (236 levels, 27 477 pairs), rows from `d12_no_worse/rows.json` at `80b110546be2e613db59dfa0233fe80ed6cfb04c` (1116). P: played in the closed loop. W: write test. D: byte-identical digest.

| Setup | Part 1 | Part 2 | Test |
|---|---|---|---|
| No pump entity, any of the 1116 rows | nothing | nothing | **null: D** |
| No throttling valve (512 rows) | as today: the pump may be the heat pump's own | as today | D, W: runs in every step the heat pump runs, defrosts or has its curve driven |
| Valve, volume not entered | as today | as today | D, same W |
| Valve, 10 to 95 L (112 rows) | as today | as today | D, same W |
| Valve and tank, not combi, one zone, radiators or floor (111 rows) | stops | by its row | P |
| Same, two zones, each pair of emitters (136 rows) | stops when one is at its top and none is under the day's target; else today's answer | by its row | P |
| `valve_upper_direct_slab`, not combi (9 rows) | stops; the direct slab stands too | by its row | P |
| `two_tank_4way`, joined or separate, not combi (80 rows) | stops | by its row; law of section 5 | P |
| `slab_shunt` | the form refuses it | - | none |
| Stored layout no longer valid | read as derived | same | P, in the rows |
| **Combi store**, each exchanger (194 rows) | **as today**: worse than today in installs 119, 407 and 513, leaning worse in 353 and 117 (section 7) | **refused** | D: the answer is today's for every input; W |
| Hot-water coil in the wood tank (21 rows) | stops | **refused** | P with draws |
| **Curve range starting at 0**, or so near it that the smoothed value rounds to 0 | today's stop kept, plus the new one: installs 657, 535, 45 and matrix row 35 (section 7) | by its row, on the kept stop | P with the product's own curve value; W: idle, warm, value 0, tank proven: the command is off, as today |
| Quick setup: tank "yes" (500 L written) | stops | by its row | W: a tank stands between; no answer depends on the litres |
| Hot water off, or its own tank | stops; its pump is another entity | by its row | P |
| Wood furnace with its own tank (142 rows) | stops until that tank is 3 K under its maximum, then today's answer | by its row | P, a fire the plan does not know |
| Wood furnace into the buffer | the same on the buffer | by its row | W; none of the 247 rows has it, so the fixer adds one to the play |
| Second source in the flow / in a room | today's answer while it lifts / stops | as today / by its row | W / P |
| `mixing_valve_mode` manual, smart_read, smart_write | stops in all | hold schedule first, then the mask | P |
| Curve offset or persistent, supply set point, frequency, on/off, none | stops in all; the actuator is not touched | same | P per kind |
| Duty mode off or observe | nothing written, as today (played as if written, too) | not told | D |
| Mode off; cooling | nothing written; handed back | same | W |
| Boost, comfort mode, manual plan with heating pinned off | today's answer / today's answer / stops | as today | W |
| Away, holiday, day and night targets | the step's own top, the highest target of the next 24 h | same | P, `extra.json` |
| Heat pinned by hand | section 2 | no second solve | P, `extra.json` |
| Outdoor sensor lost / all zones lost / one zone lost | today's answer / today's answer / zone skipped | as today | W each |
| Tank thermometer missing | a store with a fire: today's answer; no fire: the tank is not read | same | W each |
| `external_heat_entity` (solar, other heat into the store) | as with a fire into that store | by its row | W |
| Pump entity without a reading | commands go on, learners refuse | not told | W |
| Outlet, heat meter, flow meter: with and without | not read | section 5 | D for the plan |
| Below 0 °C | today's answer, which is run | same | P, W |
| Thermostats closing zones; zone groups, one pump | not on main: as today until they are | carry | carry |
| Zone groups, one pump per zone | refused until a group can name its pump; then one decision per group | carry | carry |

## 7. Evidence

**The one number** (order of 25 December): bill, plus the comfort terms of `_comfort_terms_batch` with the product's own weights, less the end heat at what it costs to make again (`d12_no_worse/compare.py`'s unit). Missed hot water and a broken hard limit refuse on their own. A case is worse when its best of four solves is over today's worst of four, by more than 0.02 or 0.1 %. The solves differ by a millionth in the price, which is the null: solver paths alone move single cases by a krona and more.

**Closed loop** (`proto/loop.py`): the plant has no `ThermalModel`. One-minute steps, two-node stores, both kinds of valve, emitters as strong as the plan believes or as a real house has, a fire from 17 to 21 the plan does not know, hot water drawn from the store or its own tank, a new solve every 6 h from the plant's state. 441 of 1116 rows have a tank between and a valve; 194 of them are combi stores and stay as today; **247 rows are what Part 1 changes**. 624 have none by the gate and 51 are bare tables without a house.

**Part 1 as section 2 states it** (`proto/part1.sh`, `proto/part1.out`). "Today" is now the product's own `space_pump_should_run` on the product's own curve value, step by step, no longer the constant "always runs".

| Against today, one solve | Rows | Plays | Better | Same | Worse | New stop acts in |
|---|---|---|---|---|---|---|
| **Default range**, every row, both valves, start tank 50 or 65 in turn | 247 | 494 | **123** | **371** | **0** | 166 |
| **Range from 0**, every fourth row, both valves | 62 | 124 | **23** | **101** | **0** | 34 |

- More hot water missed: 0. More hours under the minimum: 0. Peak over the top higher by over 0.05 K: 0; lower: 77 and 15.
- Pump starts where the stop acts: 0.6 a day on average and 3 at most; with the range from 0, 3.1 and 6, today's own included. Heat pump starts: 2 more in all 494 plays together.
- By setup (`proto/breakdown.py`, all in `proto/part1.out`): one zone and two, each layout, each valve mode, each climate, each curve kind, fire or none, coil or own hot-water tank: worse 0 in every line. `winter_cold`: 100 of 100 the same, the frost line holds.

**What the full play found, and changed.** The first form (stop until the *warmest* room is back at the *hour's* target; any tank near its maximum ends it) was over the limit in two rows. Solved again, install 978 stayed worse. Matrix row 20 fell inside the noise, but leaned worse (middle about 3 higher) once the tank line was narrowed for install 978, and its trace shows a real cause:

| Row, 4-way valve | Today | First form | Section 2 now | Cause, from the hourly trace |
|---|---|---|---|---|
| install 978: two zones, fire, summer, negative price | 5820 (6 solves alike) | 7426 to 7433 | **4783** (4 alike) | a tank filled at a negative price ended the stop and ran into rooms over their top |
| matrix row 20: two zones, night target, shoulder | 112.97 to 117.09 | 113.73 to 116.81; without the tank line 115.24 to 120.95 | **the same as today**, solve by solve | upper room at its top, lower floor under the day's target: heat cut off in the cheapest hours |

The better plays did not pay for it: 122 of 494 with the first form, 123 now. The first form is the planted control: on install 978 the harness must call it worse.

**The plant was wrong in one place and is corrected.** Above its set point the 4-way valve drew the same heat from every store's bottom, also from a cold one, down to -5 °C. Now the same *flow* goes through each bottom. All 4-way plays above are on the corrected plant; 3-way plays never reach that line. The tables of round 2 below are not replayed: their 4-way half stands on the old one, and so does install 353.

**The rules of round 2** (`proto/loop.out`, every ninth of the 441 rows, combi stores included, 98 cases, one solve). From `proto/loop.py` as it was at `853350e6`. "Stop, back at the target" is the first form of the new stop:

| Against today | Better | Same | Over the limit | More hot water missed |
|---|---|---|---|---|
| Null (today again) | 38 | 36 | 24 | 0 |
| Stop, back at the target | 33 | 64 | 1 (combi) | 0 |
| Stop, back 0.5 K under the top | 31 | 64 | 3 | 0 |
| Today's other rules without the curve reason | 65 | 19 | 14 | 7 |
| Part 2 (plan told, plus the stop) | 74 | 22 | 2 | 19 |
| Planted: the pump stands all day above 0 °C | 62 | 19 | 17 | 4 |

**Why combi stores stay out** (the review's third sample, six solves a side, "stop, back at the target"; `design-verdict` `5e490b4f`):

| Row | Today | With the stop | |
|---|---|---|---|
| install 119: one zone, wood, tank 65, 3-way | 29.17 to 30.46 | 32.51 to 32.83 | worse |
| install 407: two zones, tank 50, 3-way | 26.96 to 27.11 | 28.37 to 28.58 | worse |
| install 513: one zone, tank 50, 3-way | 23.91 to 24.00 | 24.98 to 25.04 | worse |
| install 353: one zone, wood, tank 50, 4-way | 173.37 to 220.05 | 175.07 to 221.30 | leans worse |
| install 117: one zone, wood, tank 50, 3-way (round 2, eight a side) | 27.83 to 28.85 | 28.60 to 29.26 | leans worse |

Combi stores also gained in 59 of the review's 96 cases, so they are worth a part of their own (section 9), not an exception by kind.

**The curve range from 0** (section 6). The review's three columns were today, round 2's Part 1 (which took today's stop away), and today's stop plus the new one: that last is section 2 now. Its four rows played again here, both valves and both start temperatures, four solves a side:

| Row, lower end 0 | Valve, start tank | Today | Section 2 now |
|---|---|---|---|
| install 657: two zones, fire, coil | 3-way, 50 and 65 | 1267 to 1271 | the same, solve by solve |
| | 4-way, 50 | 3057 | **2475** |
| | 4-way, 65 | 3197 to 3457 | 2809 to 3215, lower but overlapping |
| matrix row 35: two zones | 3-way, 50 and 65 | 272.1 to 272.9 | the same |
| | 4-way, 50 | 2239 to 2252 | **1591 to 1592** |
| | 4-way, 65 | 3301 to 3314 | **2817** |
| install 535: one zone, fire | all four | 0.54 to 2.45 | the same |
| install 45: one zone, coil | all four | 14.37 to 15.94 | the same |

Today's pump stands 10 to 22 h of the day in these rows; Part 1 keeps every hour of it.

**Solved again, four a side** (`proto/judge.py`, the 33 cases any rule of round 2 had over the limit):

- Restart at 0.5 K under the top: 2 worse, both a sun-heated house in summer. It empties the tank into rooms that are still warm. Hence no restart before the target.
- Without the curve reason: 7 worse, 7 missed hot water.
- Part 2: 0 worse, 3 lean worse within the noise, 18 missed more hot water, every one a store that makes hot water.

**Why every hot row lost in the first round** (`proto/hot.py`, terms of the number, 12 hot setups):

1. It was measured against a rule that never runs: the "today" column assumed an undriven curve. Against the pump as it runs today, all 12 hot setups win.
2. Against that column, comfort is equal: no broken limits on either side, pull to the target within 0.12 in ten setups and 0.6 in two. The rest is money: 0.00 to 0.33.
3. That money is the day's end. The plan that knows bought 2.7 instead of 6.0 kWh in one house. The other plan bought its 6.0 kWh in the last hour at 0.78, and the plant credits them at 0.91 and COP 4. In another house it bought 7.5 instead of 6.0 kWh, the extra at night into a tank that was already hot. One day solved once cannot tell this from a real loss; the closed loop can.
4. One real fault did show: heat bought at night turned the pump on ("the plan heats now"), and ran the hot tank into warm rooms. Without the live stop that broke the top limit (penalty 398 to 3418) in three 4-way setups. So the stop stands above the plan's line in section 2.

**For the fixer**

- **Failing test first**, `tests/features_plan.py`: valve, 500 L entered, no combi store, pump entity, no curve entity, a zone at the top of its band, 5 °C outside: the command is off. Today it is on. Nulls, each unchanged from today: the same house without the volume; the same house with the combi store on.
- **The rule that a stop is only added**: over a grid of today's inputs and the new ones, "today stops" implies "the command is stop". It is the property that round 2 broke.
- **Range from 0**: lower end 0, no heat planned, rooms warm but under the target, tank proven: off, as today.
- **Harness**: `proto/loop.py` goes to `dev/audit/harnesses/`, classified in `tests/closure.py`. All 247 rows, both valves and both start temperatures (played here: one start for each row), the default range and the range from 0, a solve every hour, and `extra.json`'s 120 day features played instead of skipped. It prints the rows without a mask. The product's own no-worse run stays the null for the rows without the entity; it cannot see this feature.
- **Planted controls**: the first form on install 978 (4-way, tank 50) must come out worse; a pump that stands all day must miss hot water or money somewhere.
- **Two-zone tests**: one room at its top, the other under the day's target: today's answer. At night with a night target, a room between the two targets: today's answer. Tank 1 K under its maximum: no fire, stands; a fire into that store, today's answer.
- **Goldens**: none may move. No fixture has the entity but `tests/golden/config_flow.json`, whose fields stay.
- **Mutations**: each line of section 2's table, the "and" between today's answer and the new stop, coldest against warmest, the 24 h of the target, whose heat the tank line reads, the 0.2 K, the 30 min, `tank_between`'s three parts, the learner table, the hand-back on stop. Part 2: the factor in both twins, the list.
- **Siblings** (`grep -rn "simulate_step(\|simulate_trajectory"`), Part 2 only: `optimizer.py` and `_replay_step` take the mask; the savings baseline takes today's pump, by today's rule; `dhw_planner.py`, `sysid.py`, `away.py`, `topology.py`, `diagnosis.py` and `flow_lift.py` stay, each named in the test.

## 8. Rejected

- **Repair the curve reason** by asking `heat_curve.commanded`: right in words, but it hands the pump to today's other rules: 7 worse. It would also stop the pump in houses with no proven tank.
- **"Nothing above: run"** behind a proven tank (round 2): it took today's stop away where the range starts at 0; two rows went from 1527 to 3239 and from 285 to 536.
- **Combi stores out by kind** (one zone with wood only): install 407 has two zones and no wood.
- **A frost look-ahead**: worse in 15 of 36 rows of the review. Today's line stays.
- **The pump follows the model's draw** (emitter design, item oec-4): longer under the minimum in 12 of 36 rows in the first round.
- **A binary in the solver**: L-BFGS-B has none.

## 9. Order, hot files, carries

1. **Part 1**, alone: `pump_schedule.py`, `circulation.py`, `learning_freeze.py`, one slot in `coordinator.py`. It reads no emitter value, so nothing in it depends on R12-OWNER-EMITTER-CONDUCTANCE part 1.
2. **Part 2**, after that part 1. Hot: `optimizer.py`, `thermal_model.py`, `valve_store.py`.
3. **Part 3**, after that group's Part 4.
4. **Part 4: why the bill rises in combi stores.** Holds nothing up. In the first solve of the review's rows the loss is in the bill (+1.0 to +2.9), not in comfort. First measurement: installs 119, 407 and 513, the bill split into room heat and hot water and by solve, with and without the stop. Not tested: that the plan, which thinks the water moves, meets a store other than it planned for at each new solve and buys for the tap again. A rule that comes out of it enters by one key, with all 194 rows not worse; else the combi store stays as today for good.

Serial with R12-SEAM-actuation-lifecycle and R12-SEAM-cycle-lifecycle (both `circulation.py`; the second makes the pump's send wait for its call and gives the shutdown one wait, which the hand-back uses) and R12-SEAM-solver-objective (`optimizer.py`).

- Carry: R12-OWNER-EMITTER-CONDUCTANCE (item ocp-1): do not build the rail of oec-4. `water_moves` is this group's mask, 1 or 0.
- Carry: R12-OWNER-EMITTER-CONDUCTANCE (item ocp-4): taken up in its section 7 with the test. Part 3 here only calls its function; whichever part lands first brings the function and the test.
- Carry: R12-NZONE-PHYSICS (item ocp-2): the zone step needs the same flow number per group.
- Carry: R12-NZONE-CONFIG-FLOW (item ocp-3): a pump entity per group, and a thermostat's closing.

No open owner decision: below 0 °C and the one number are both ruled.

**Not run**: any product test suite; of the 247 rows, the other start temperature; of the range from 0, three rows in four; 310 of the 494 plays were solved with the first tank line only (the stop had not acted, no room passed its top, the tanks ended under 60 °C), so a tank that was near its maximum for part of the day there would not show; a fire into the buffer; `external_heat_entity`; a solve every hour; the second source, defrost, pins, away days; the 24 h run; learners; section 5's law and its telling apart; Part 2's list; Part 4; solve time on a small computer. The plant is mine and simple. A tank within 3 K of its maximum still gets today's pump, into warm rooms, when a fire heats it: after a very hot fire the overshoot is not cured, nor is a warm room beside a cold one.

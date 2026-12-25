# R12-OWNER-CIRCULATION-PLANNING: when the heating water stands still

Size L. No finder harness: owner report. Second round, after the verdict `00b3c69a` on `ec8d7e98` and the orders of 25 December.
Read at `dc1c2124` (v11.0.8; `custom_components/` on `origin/main` `78ae7f5d` is the same) and the emitter design at `f92d238c5cd84b27184c3f7f39cc93ee13f57b83`.
Paths without a folder are under `custom_components/heatpump_optimizer/`. Longer than two pages, because the orders ask for the matrix here.

**In short**

- **Today the space pump never stops while a plan is in force.** `_async_drive_pumps` (`coordinator.py:4611`) calls the curve "driven" when the *computed* curve value is not zero. It is never zero, and no one asks whether the house has a curve to write to. In 10 solved houses without one, 960 of 960 steps force the pump on (`proto/driven.py`).
- So the curve-driven case is not a special house: it is every house with the pump entity, and "always on" is what today means.
- **Part 1**: behind a proven tank, the pump stops when the warmest zone reaches the top of its band, and starts again when that zone is back at its target. Nothing else changes, and the plan is not touched. In a closed loop over 89 of the 441 D12 rows with such a tank, by the one number: better in 59 of 188 plays, the same in 128, and one house leans worse inside the solver's noise (section 7).
- **Merely dropping the curve reason is refused.** Then the other rules of today take over, and 7 of 30 re-solved cases are worse and 7 miss more hot water.
- **Part 2**, telling the plan, gives more, but misses more hot water in 14 re-solved cases, all with a store that also makes hot water. Those setups stay out.
- Without a pump entity, nothing changes: same plans, same writes.

## 1. Owner

`pump_schedule.py` owns the one decision and stays pure. `coordinator.py` hands it the facts, `circulation.py` writes and hands back. Only Part 2 touches `optimizer.py`, `thermal_model.py` and `valve_store.py`.

## 2. Part 1: one live stop

`space_pump_should_run` gets two optional inputs. Not given, it answers as today, to the byte.

- `tank_between` (bool, default False): section 3.
- `band`: the target and the top the plan uses for this step, and whether the pump was told to run last time.

The first true line wins. With `tank_between` false, only today's lines exist.

| Line | With a proven tank | Else |
|---|---|---|
| Outdoor unread, or below 0 °C now | run | run, as today |
| A read zone within 0.3 K of its floor. An unread zone is skipped, as today | run | run, as today |
| No zone read at all; band unknown | run | as today |
| Tank or wood tank within 3 K of its maximum, or both unread | run: the rooms are the only way out | as today |
| Boost, comfort mode, fault hold, no plan | run, or let go as today | as today |
| A priced source is lifting the flow | run | as today |
| Changed under 30 min ago (starting for a line above is never delayed) | stay | - |
| **Warmest zone within 0.2 K of the top; or stopped, and warmest zone still over the target** | **stop** | - |
| Plan heats now or next; curve driven | run | run, as today |
| Nothing above | run | stop only as today |

- **Heat pump running, minimum flow, defrost.** Behind a proven tank the heat pump charges the tank with its own pump, so the space pump may stand. Without one it runs in every such step, as today.
- **Why the curve forces the pump on, and when that is needed.** Moving the curve without water trips a unit whose own flow this pump is. Behind a tank the curve only sets how hot the tank gets.
- **Two zones, one pump**: the warmest zone stops it, the coldest starts it.
- **A slab** goes on heating its room while the water stands. Water in the pipes holds under 1 kWh: a named limit.
- **Wear**: the wide gap between stop and start is the cap. Measured starts are in section 7.
- A stop after which the target is never reached again (summer) has no end by itself. 24 h of standing gives a 10 min run against seizing; the harness must show it costs nothing.
- **Learners** (needed at once, since the pump will now really stand). One new fact in `learning_freeze.py`, read from the entity, never from the command:

| The pump in the interval | What happens |
|---|---|
| On throughout, or no entity | As today |
| Still throughout | Tank standing loss: its best window. `ROOM_AIR`, `SPACE_HEAT`, `METERED_SPACE_HEAT`, `DELIVERED_RATIO`: refused until Part 2 can replay a standing pump |
| Changed inside, or unread | Those four and `STORE`: refused |

- **Handing back.** Off, unload, stale plan and cooling: `off_restore.py`, as today. New: when Home Assistant stops, a pump that was told to stand is told to run. Two other stop listeners exist (`fault_log.py:320`, `room_record.py:66`), plus the worker's; the hand-back must not depend on their order.
- **Restart**: the first cycle has no plan and says run; the stop is not remembered. **Power cut**: nothing can be sent; the help text asks for a relay that comes back on. Below 0 °C the pump is already running.
- **Pinned heat**: a pin moves heat into the tank, so the lines above hold unchanged.

## 3. Which plumbing is proven

`tank_between` is true only when `buffer_is_store` holds **and** `buffer_tank_volume` is stored in the entry. The form drops an untouched default (`_omit_unstored_defaults`, `config_flow.py:2530`), so a stored number is an answer; the default of 35 L is under the 100 L limit in any case. `topology_layout` is not read for this: it is derived, and names a tank that nobody entered.

So a mixing valve with no volume, or with 10 to 95 L, keeps today's pump.

## 4. Part 2: the plan is told

- The per-step weather series (`WeatherSeries`) gets one optional series, the space flow, 1 or 0. It multiplies the drawn heat where `emitter_factor` does. None: today's code, bit for bit.
- The batch path has no such factor at three calls: `_valve_two_zone_batch`, `two_zone_lift` (`thermal_model.py:4528`) and `single_valve_rates` (`thermal_model.py:4596`). All get it, with the bitwise-parity test on one zone, a direct slab and a second source.
- The mask is walked on the plan and the plan is solved once more. With pinned heat, no second solve.
- **Admitted per setup** by an explicit list in `pump_schedule.py`. Its key is what the house is, never how hot the tank is today: layout, number of zones, and whether the store makes hot water. A key enters only when all its rows pass, over both start temperatures, every climate and both kinds of valve.
- **A store that also makes hot water (combi, or a hot-water coil in the wood tank) is refused by measurement**: the plan then buys less heat for the rooms, and the store is too cold at the tap.
- The free choice among masks (first round, section 3 step 2) is dropped. It won no row.

## 5. Part 3: the 4-way valve

A 4-way valve is not a fault. Above its set point it gives return water, and the return meets the **bottoms** of the stores.

- **Law**: outlet = the larger of (the smaller of hottest top and curve) and (the mean of the bottoms of the stores that are read). One tank: its bottom. Tanks joined: one common bottom. Bottom not measured: the store's temperature less a learned drop, 0 to 30 K.
- **Told apart** for every throttling layout by what the outlet (`valve_outlet_temp_entity`) reads while the pump runs and a room is over its set point. It follows the bottoms: 4-way. It falls to the room: nothing passes. 30 min windows, three days of agreement. A stored `two_tank_4way` says it at once.
- **Neither outlet nor stored layout**: today's law, by name in the matrix. A stored `two_tank_4way` without a wood probe or without two zones reads back as `single_tank_valve` (`const.py:459`), so those houses need the outlet.
- **One sample moves one learner, never both.** Room over its set point: the drop. Else: the curve shift of the emitter design's section 7. That design does not have the line; carry ocp-4.

Part 1 needs none of this: it looks at the room, not at the valve.

## 6. Combination matrix

Axes from `python3 -I tools/audit/check_scopes.py --population` (236 levels, 27 477 pairs), rows from `d12_no_worse/rows.json` at `80b110546be2e613db59dfa0233fe80ed6cfb04c` (1116). P: played in the closed loop. W: write test. D: byte-identical digest.

| Setup | Part 1 | Part 2 | Test |
|---|---|---|---|
| No pump entity, any of the 1116 rows | nothing | nothing | **null: D** |
| No throttling valve (512 rows) | as today: the pump may be the heat pump's own | as today | D, W: runs in every step the heat pump runs, defrosts or has its curve driven |
| Valve, volume not entered | as today | as today | D, same W |
| Valve, 10 to 95 L (112 rows) | as today | as today | D, same W |
| Valve and tank, one zone, radiators or floor (208 rows) | stops | by its row | P |
| Same, two zones, each pair of emitters (95 rows) | stops: warmest stops, coldest starts | by its row | P |
| `valve_upper_direct_slab` (21 rows) | stops; the direct slab stands too | by its row | P |
| `two_tank_4way`, joined or separate (117 rows) | stops | by its row; law of section 5 | P |
| `slab_shunt` | the form refuses it | - | none |
| Stored layout no longer valid | read as derived | same | P, in the rows |
| Combi store, each exchanger; coil in the wood tank | stops | **refused** | P with draws |
| Hot water off, or its own tank | stops; its pump is another entity | by its row | P |
| Wood furnace, own tank or into the buffer | stops until 3 K under the maximum, then runs as today | by its row | P, a fire the plan does not know |
| Second source in the flow / in a room | runs while it lifts / stops | as today / by its row | W / P |
| `mixing_valve_mode` manual, smart_read, smart_write | stops in all | hold schedule first, then the mask | P |
| Curve offset or persistent, supply set point, frequency, on/off, none | stops in all; the actuator is not touched | same | P per kind |
| Duty mode off or observe | nothing written, as today | not told | D |
| Mode off; cooling | nothing written; handed back | same | W |
| Boost, comfort mode | runs | as today | W |
| Away, holiday, day and night targets | uses the step's own band | same | P, `extra.json` |
| Heat pinned by hand | section 2 | no second solve | P, `extra.json` |
| Outdoor sensor lost / all zones lost / one zone lost | run / run / skipped, as today | as today | W each |
| Tank thermometer missing | the model's own tank for the 3 K line | same | W |
| Pump entity without a reading | commands go on, learners refuse | not told | W |
| Outlet, heat meter, flow meter: with and without | not read | section 5 | D for the plan |
| Below 0 °C | always runs | same | P, W |
| Thermostats closing zones; zone groups, one pump | not on main: as today until they are | carry | carry |
| Zone groups, one pump per zone | refused until a group can name its pump; then one decision per group | carry | carry |

## 7. Evidence

**The one number** (order of 25 December): bill, plus the comfort terms of `_comfort_terms_batch` with the product's own weights, less the end heat at what it costs to make again (`d12_no_worse/compare.py`'s unit). Missed hot water and a broken hard limit refuse on their own. A case is worse when its best of four solves is over today's worst of four, by more than 0.02 or 0.1 %. The solves differ by a millionth in the price, which is the null: solver paths alone move single cases by a krona and more.

**Closed loop** (`proto/loop.py`): the plant has no `ThermalModel`. One-minute steps, two-node stores, both kinds of valve, emitters as strong as the plan believes or as a real house has, a fire from 17 to 21 the plan does not know, hot water drawn from the store or its own tank, a new solve every 6 h from the plant's state. 441 of 1116 rows have a mask to play; 624 have none by the gate and 51 are bare tables without a house. Every ninth row was played: 49 rows, 98 cases, five climates.

| Against today, 98 cases, one solve | Better | Same | Over the limit | More hot water missed |
|---|---|---|---|---|
| Null (today again) | 38 | 36 | 24 | 0 |
| **Part 1** | **33** | **64** | **1** | **0** |
| Part 1, but starting again 0.5 K under the top | 31 | 64 | 3 | 0 |
| Today's other rules without the curve reason | 65 | 19 | 14 | 7 |
| Part 2 (plan told, plus the stop) | 74 | 22 | 2 | 19 |
| Planted: the pump stands all day above 0 °C | 62 | 19 | 17 | 4 |

A second sample, every tenth row, Part 1 only (45 rows, 90 cases, 5 rows shared with the first): better 26, same 64, over the limit 0. In both samples together the pump stands in 74 cases, with 1.5 starts a day on average and 10 at most; hot water missed more: 0.

**The one case over the limit**: `install 117` (one zone, combi store, wood furnace, 3-way, tank 50). Eight solves a side: today 27.83 to 28.85, Part 1 28.60 to 29.26. The ranges overlap, so it is not worse by the rule, but the middle is 0.4 higher. The fixer plays its kind (one zone, combi, wood furnace) in all rows with eight solves a side; if the lean holds, that kind stays as today by name.

**Solved again, four a side** (`proto/judge.py`, the 33 cases any rule had over the limit):

- Restart at 0.5 K under the top: 2 worse, both a sun-heated house in summer. It empties the tank into rooms that are still warm. Hence the restart at the target.
- Without the curve reason: 7 worse, 7 missed hot water.
- Part 2: 0 worse, 3 lean worse within the noise, 14 missed hot water, every one a store that makes hot water.

**Why every hot row lost in the first round** (`proto/hot.py`, terms of the number, 12 hot setups):

1. It was measured against a rule that never runs: the "today" column assumed an undriven curve. Against the pump as it runs today, all 12 hot setups win.
2. Against that column, comfort is equal: no broken limits on either side, pull to the target within 0.12 in ten setups and 0.6 in two. The rest is money: 0.00 to 0.33.
3. That money is the day's end. The plan that knows bought 2.7 instead of 6.0 kWh in one house. The other plan bought its 6.0 kWh in the last hour at 0.78, and the plant credits them at 0.91 and COP 4. In another house it bought 7.5 instead of 6.0 kWh, the extra at night into a tank that was already hot. One day solved once cannot tell this from a real loss; the closed loop can.
4. One real fault did show: heat bought at night turned the pump on ("the plan heats now"), and ran the hot tank into warm rooms. Without the live stop that broke the top limit (penalty 398 to 3418) in three 4-way setups. So the stop stands above the plan's line in section 2.

**For the fixer**

- **Failing test first**, `tests/features_plan.py`: valve, 500 L entered, pump entity, no curve entity, a zone at the top of its band, 5 °C outside: the command is off. Today it is on. Null: the same house without the volume stays on.
- **Harness**: `proto/loop.py` goes to `dev/audit/harnesses/`, classified in `tests/closure.py`. All 441 rows, both valves and start temperatures, a solve every hour, and `extra.json`'s 120 day features played instead of skipped. It prints the rows without a mask. The product's own no-worse run stays the null for the rows without the entity; it cannot see this feature.
- **Planted control**: a pump that stays on in a hot 4-way row must come out worse than Part 1, and a pump that stands all day must miss hot water or money somewhere.
- **Goldens**: none may move. No fixture has the entity but `tests/golden/config_flow.json`, whose fields stay.
- **Mutations**: each line of section 2's table, the 0.2 K, the target, the 30 min, `tank_between`'s two halves, the learner table, the hand-back on stop. Part 2: the factor in both twins, the list.
- **Siblings** (`grep -rn "simulate_step(\|simulate_trajectory"`), Part 2 only: `optimizer.py` and `_replay_step` take the mask; the savings baseline takes today's pump, always on; `dhw_planner.py`, `sysid.py`, `away.py`, `topology.py`, `diagnosis.py` and `flow_lift.py` stay, each named in the test.

## 8. Rejected

- **Repair the curve reason** by asking `heat_curve.commanded`: right in words, but it hands the pump to today's other rules: 7 worse. It would also stop the pump in houses with no proven tank.
- **A frost look-ahead**: worse in 15 of 36 rows of the review. Today's line stays.
- **The pump follows the model's draw** (emitter design, item oec-4): longer under the minimum in 12 of 36 rows in the first round.
- **A binary in the solver**: L-BFGS-B has none.

## 9. Order, hot files, carries

1. **Part 1**, alone: `pump_schedule.py`, `circulation.py`, `learning_freeze.py`, one slot in `coordinator.py`. It reads no emitter value, so nothing in it depends on R12-OWNER-EMITTER-CONDUCTANCE part 1.
2. **Part 2**, after that part 1. Hot: `optimizer.py`, `thermal_model.py`, `valve_store.py`.
3. **Part 3**, after that group's Part 4.

Serial with R12-SEAM-actuation-lifecycle (`circulation.py`) and R12-SEAM-solver-objective (`optimizer.py`).

- Carry: R12-OWNER-EMITTER-CONDUCTANCE (item ocp-1): do not build the rail of oec-4. `water_moves` is this group's mask, 1 or 0.
- Carry: R12-OWNER-EMITTER-CONDUCTANCE (item ocp-4): with a room over its set point, an outlet sample never moves the curve shift of its section 7. Test: a 4-way plant, room 1 K over, outlet at the stores' bottoms: shift unchanged, drop moves; room 1 K under: the reverse.
- Carry: R12-NZONE-PHYSICS (item ocp-2): the zone step needs the same flow number per group.
- Carry: R12-NZONE-CONFIG-FLOW (item ocp-3): a pump entity per group, and a thermostat's closing.

No open owner decision: below 0 °C and the one number are both ruled.

**Not run**: any product test suite; the other rows of the 441; a solve every hour; the second source, defrost, pins, away days; the 24 h run; learners; section 5's law and its telling apart; Part 2's list; solve time on a small computer. The plant is mine and simple. Part 1's stop changes nothing in the 18 coldest cases, where the frost line holds the pump. A tank within 3 K of its maximum still runs the pump into warm rooms, as today: after a very hot fire the overshoot is not cured.

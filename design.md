# design/r13-per-room: one zone per room, the umbrella

Umbrella for R13-PER-ROOM-SOLVER-ALLOC, R13-PER-ROOM-ACTUATION-CLIMATE and R13-PER-ROOM-FLOW-CARD (ADR-R12-036, with 032 to 035). Round 3, after the review at 6fac5bf384ca44c8b8c9b1bee6fb651c900015e5 (`answers.md`). Read against batch D, 4a44a6f34277cbe03b5208247b718418bf136c6e. Built in round 13; this ref holds no production code. Parts: `part-1-solver.md`, `part-2-actuation.md`, `part-3-flow-card.md`; each has its own design review. This file wins where they differ. A name marked (new) does not exist yet.

## Where the code stands

- `zone_groups.py` holds up to `ZONE_GROUPS_MAX` groups, each with an optional `ZoneActuationSlot` (`climate_entities`, `valve_entities`, `control_mode`, `min_flow_share`) that nothing acts on. No form writes a group at this commit: R12-NZONE-CONFIG-FLOW does, and must have merged first.
- The physics shares one series of pump heat by `emitter_share`. There is no decision per room, and no term that makes a closed emitter raise the water temperature or lower the COP.
- `off_restore.py` restores one entity per consumer key; `register_release` serves a consumer with its own map. The adopt and hold rules in `pump_arbiter.py` are tied to the pump's slots.
- **A trap in today's readers:** `rooms.py` `largest_shortfall` reads a thermostat's setpoint as what the person wants and lifts the comfort floor of that room's group by it. Once the integration writes that setpoint it would follow its own command.

## What the spike shows (`spike.py`, `kernel.c`; tables `main`, `day`, `loop`, `loop-2h`, `edge`, `edge-2h`, `cycle`, `flow`, `plants`, `blocks`, each `.txt`)

An own plant with four rooms, no product import: without a tank, behind a throttling valve with a tank and a fixed curve, and the same with a target the plan writes. J is the bill with end heat priced by one yardstick, plus comfort. `rule` is what part 1 builds. One day, thermostats found open:

| house | no tank: today / wanted copied / rule | valve and tank: today / copied / rule |
|---|---|---|
| equal rooms | 62.0 / 76.2 / 62.0 (today's kept) | 59.7 / 72.4 / 59.7 (today's kept) |
| sun in one room | 68.7 / 70.3 / 57.9 | 65.5 / 66.6 / 54.6 |
| one room wanted at 17 | 102.6 / 67.1 / 58.8 | 96.5 / 65.2 / 56.7 |
| one small emitter | 251.2 / 113.9 / 140.3 | 263.0 / 218.2 / 240.9 |
| one leaky room | 378.6 / 291.1 / 339.2 | 355.7 / 287.4 / 332.4 |
| two slabs, sun in one | 53.5 / 67.9 / 53.0 | 51.8 / 63.4 / 50.8 |
| sun, a fire in the evening | 72.0 / 57.6 / 57.5 | 52.9 / 54.2 / 44.1 |

1. **What a ceiling earns is surplus.** The gain comes from rooms that no longer take heat they do not need: sun, a fire, a low wanted temperature. Rooms that are alike gain nothing, and the judge keeps today's plan.
2. **Copying the wanted temperature** to each thermostat is worse than today in three of seven houses without a tank and four with one. It beats the rule in the two houses that are short of heat (small emitter, leaky room), because it holds the other rooms half a band under what their people asked for. This design does not do that (C3), and gives that gain away knowingly.
3. **One physics** (C13, `day.txt`): solving again without a ceiling gains 0.00 in all 42 cells, whatever setpoints the thermostats were found at.
4. **The pump told a water temperature** (C14, `day.txt`): with today's command the same ceilings cost up to 204 more (small emitter, found at the wanted temperature, 317.9 against 114.0). With the shift the result is within 6 of the plan in every cell.
5. **Two days, planned again and again from the true state**, plant right or 15 % wrong in loss and mass or in emitter strength; seven houses, three found setpoints, both kinds of pump, and a valve. Every arm plans with the room losses the product's own learner fits.
   | planned every | cells | worse than today's code by more than 1 | the worst | median |
   |---|---|---|---|---|
   | 2 hours, every room controlled (`loop-2h.txt`) | 252 | 5 | +4.1 (1.0 %) | -26.5 |
   | 2 hours, limited command or some rooms controlled (`edge-2h.txt`) | 112 | 0 | -5.5 | -110.6 |
   | 6 hours, the same two (`loop.txt`, `edge.txt`) | 364 | 6 | +9.3 (1.0 %); in share +8.1 (5.4 %) | |

   With a right model no cell of `loop` is worse than today's code or than the first plan. **Not solved:** the five cells left at 2 hours are all behind the valve, with a loss and mass or an emitter strength 15 % wrong. Against the first plan, which no house runs today, 15 of the 364 cells lose more than 1, up to +14.4, all of them with a wrong model. By the owner's rule a row that stays worse in part 1's independent plant sends this design back; the spike cannot say whether these do, at the product's half hour and with its real learner.
6. **What cured the losing cells** (`cycle.txt`). With the wrong loss and commands down to the room's minimum, seven cells of 252 were worse than today by more than 1, the largest by 133 (`LEARN=0 LOW=-1.5 python3 spike.py loop`). The product already learns the level of the loss and a ratio per group; with that learner in every arm the largest was 13, in the small emitter without a tank whose emitters are weaker than configured. There the plan held the other rooms cool to help the short one, at a water limit where no more heat could reach it. With C3's lower bound at the wanted temperature that cell is 0.0.
7. Minimum flow is held exactly when the common lift of C9 is part of the rollout (`flow.txt`), at 40, 60 and 80 % of the emitters. It costs up to 22 in J and never made a plan worse than today's.
8. The width of the thermostat's band hardly matters: a plan made for 1 K is worse than today by 0.3 at most with a 2 K band and with an almost on/off thermostat (`plants.txt`).

It is a spike: one or two days, invented houses, no hot water, no starts. It picks the shape and proves no gain in a real house.

## The shared contract

**C1. A controlled room** is a zone group with exactly one room and a slot with `control_mode` "climate" and exactly one climate entity. Every other group (several rooms, no slot, "monitor", "valve") is uncontrolled: modelled as today, never written.

**C2. Three figures per room, each with one writer.**

| figure | meaning | writer |
|---|---|---|
| wanted | what the person wants now: the group's comfort day, night, minimum, maximum through `zone_configs`, away included; or a change in the room (C6) | the person: options, or the thermostat |
| ceiling | the temperature above which the plan lets the room take no more heat | the solver, part 1 |
| command | the setpoint on the thermostat: the ceiling in the thermostat's own scale, rounded up to its step | `room_actuation.py` (new), part 2, and nothing else |

A ceiling is a limit on heat, never a request: the pump's plan decides how much heat there is. No reader takes the command for the wanted figure.

**C3. Bounds, one pair for every hour.** A ceiling takes surplus from a room, never heat the room is still asking for. The lower bound is therefore the highest temperature the person wants in that room over the day (`zone_configs`, away and holiday left out) plus half the band, at which its own thermostat stands fully open at that temperature. So no room is held cool for another room's sake. A command also stays on the thermostat if Home Assistant stops, and this one is right at every later hour. A lower wish at night, away or on holiday is asked of the pump, which decides how much heat there is. The upper bound is the room's maximum. A ceiling is chosen between the two, cut to the thermostat's own range. Part 2 uses the same pair. When the two leave nothing between them, the ceiling is the lower bound: open at the wanted temperature comes first. The exceptions are a person's value (C6) and C9's lift, which may go above the maximum up to the thermostat's range: a limit is not a request, and today's house has none.

**C4. When a command changes.** A rise is written at once, whatever its reason: more flow and more heat allowed is always the safe way. A drop is written only for a new block, of which there are four a day, and once in it. That is the whole rule; it also bounds the wear, since between two drops a command can only climb. Ending control (C11) is not a command of the plan and is written at once.

**C5. Read-back.** What a thermostat reports is what the room does. The opening is computed from the reported setpoint, not from our command, so a slow, lost or ignored write counts as not made. It stays owed: a rise is sent again each cycle, a drop at the next block. A reading still at the value before the write is owed, not a person's.

**C6. A person's change in the room** is a reading that is neither our command nor the value before it, also while a write is owed; the owed write is then dropped. It wins at once.
- It becomes the room's wanted figure until the room's next day or night boundary, and for at least 2 hours (decision 2 below). Until then nothing is written to that thermostat, and the solver plans with ceiling = that figure, even outside minimum and maximum.
- A thermostat's own schedule looks the same and is treated the same: left alone until the boundary.
- Thermostat set to off: paused until someone turns it on, closed in both plans and in C9: it has said so itself. The integration never changes a mode.
- A change made while Home Assistant was stopped counts as a person's.

**C7. A thermostat that does not answer** (`delivers_to` false), or a room without a fresh temperature: nothing is sent, and the room is paused. Two figures, kept apart: both plans take it at the setpoint it last reported (C13), because that is what its valve most likely does, and C9 counts it as 0, because flow must not rest on a guess. The last report is the newest stored target in the room's history (`room_history.py` keeps it, restarts included); a thermostat that never reported is planned as open. When it answers again it goes on where it was, with C6 for a value that is not ours.

**C8. A room without a thermostat** (no climate entity in its slot or its room list) is uncontrolled and always open. A room with a thermostat we do not set is planned at the setpoint that thermostat reports (C13). It keeps its comfort terms, so its need still sets the pump's heat; the ceilings only return heat to it.

**C9. Minimum flow.** `min_flow_share` is, from here on, the share of the pump's minimum flow that the room's circuit carries while open. An unstored share counts as 0. At every moment the sum of share times opening is at least 1. The opening is the thermostat law of part 1, the same function in the plan and in the house. A room without a thermostat is 1; one with a thermostat we do not set follows that thermostat's own setpoint; a group of several rooms takes the least open of its thermostats; off or silent is 0.
- **One remedy:** when the sum falls short, all controlled rooms' ceilings are lifted by one common amount, the smallest that restores it. In the plan this is part of the rollout. In the house it is computed on measured temperatures each cycle and when a thermostat's state changes, and by C4 it is written at once.
- **Where it applies:** where the pump's water goes through the rooms. With `buffer_is_store` and `mixing_valve.is_throttling` the pump's flow goes through the tank and the sum is not asked for, groups with `bypasses_valve` included: they draw on the same tank. The tree has no key that tells a parallel tank from one in series, so no other tank counts. The circulation pump behind the valve is as today: these same thermostats can all close on their own.
- **Heat the pump does not make and cannot turn down** (`external_heat_kw` above 0: a fire, a solar collector, any plant, with or without a valve): in those blocks, and from the moment it is measured, every ceiling is at its upper bound. The pump can be planned lower when a room closes; this heat cannot, so it needs all the emitters. A room's own source (`room_heat_kw`) goes to the air, not the water, and a series source (`source_lifts`) heats only what is drawn: neither needs the rule.
- With no tank and no shares stored, no room is controlled: a default of 0 fails safe.
- If Home Assistant stops, no lift is computed; the thermostats then close by themselves as they do today, and the pump's own flow protection is the guard, as today.

**C10. Entry evidence, per house and room.** All must hold before the first write; the first that fails is the published reason.

| | evidence | from | reason |
|---|---|---|---|
| E1 | the person chose control for the room | `control_mode` | `not_selected` |
| E2 | the thermostat takes one target temperature, and its range overlaps C3's bounds | its state | `unsuitable` |
| E3 | the room answers its own heat: verdict `separable` in `group_identifiability_report`, over rows with no command of ours | room history, `MIN_PAIRS` as today | that verdict's code |
| E4 | the offset between thermostat and room sensor is known: their median difference over E3's rows. No limit on its size: a sensor that does not belong to the room fails E3 | room history | `short_history` |
| E5 | C9 can hold with every room open | slot, layout | `minimum_flow` |
| E6 | the plan reaches the pump (duty mode control), and the pump does not regulate on a room (a space setpoint entity is set and `space_setpoint_unit` is indoor; indoor alone is only the default) | options | `pump_not_driven` |
| E7 | on 7 of the last 10 days some plan had ceilings, that is, the judge of part 1 took them | part 1, shadow (decision 4 below) | `no_gain` |

E1 to E4 belong to the room, E5 to E7 to the house. E3 and E7 are stored with the bindings they were taken for and lapse when these change. E2, E5 and E6 are checked each cycle. E7 is the same count before and after entry: when fewer than 7 of the last 10 days had ceilings, it is lost. Rooms that follow each other read `collinear` in E3 and stay as today, which matches point 1 of the spike.

**C11. Restore.** At the first write the setpoint found is stored. It is written back, through `off_restore`, when control ends: not selected, off, cooling, stale plan (not while a fault hold stands), evidence lost, unload after its grace. A manual change in force at that moment stays, and nothing is written.

A plan without ceilings does not end control: the command is then the found setpoint, which is today's house, by C4. The stored value stays the first one found. A restore is recorded as our own command, so its echo is never read as a person's change. Home Assistant stopping writes nothing (C3) and the stored set survives the restart.

**C12. Who rules, highest first:** a person's change in the room; off and cooling; fault hold (commands stand, no new ones); away; the plan. Boost, manual plan and hot-water runs change the pump alone; ceilings stay.

**C13. One physics for both plans of a controlled house.** A house is controlled when at least one room passes E1 and E5. Its *first plan* is solved with the thermostat law and every thermostat where it is: at the setpoint it reports, or for a room we control at the setpoint found (C11), or at a person's value (C6). The *candidate* is the same in everything except the ceilings we choose. So what an untouched thermostat does today is in both, and planning again without a ceiling gains nothing (`day.txt`, column `again`: 0 in all 42 cells). Until the first write the pump runs today's plan, bit for bit, and both of these are shadow; from then on it runs the better of the two. Today's plan is the start of both, so the first plan is never worse than it in the same model.

**C14. What the pump is told.** The plan says how much heat. A pump that is told a water temperature gives that heat only if the temperature fits the circuits that are open. So one rule for every way of telling it:

> command = today's command + shift, where shift = (water the open circuits need for the planned heat) - (water all circuits would need for it), at the measured temperatures and reported setpoints, cut to what is left of the command's own scale.

Two readings decide all rows below, and no surface has a branch of its own: `fixes` (heat or water) and `room_left` (kelvin the command can still move at this planned heat). The plan uses the same `room_left`: heat the water cannot carry is refused in the plan too, so it never counts on it.

| pump is told | fixes | room left for the shift |
|---|---|---|
| compressor frequency (`freq_control_mode` control) | heat: the water follows by itself | the shift is not sent; `direct_limits` bounds the plan |
| flow setpoint (`space_setpoint_unit` flow or return) | water, on a map that reads the measured inlet (below); with `space_setpoint_power_feedback` the correction starts from the shifted figure and ends at the heat | heat ceiling (`_heat_ceiling_c`) minus today's target |
| curve offset, `offset` or `persistent`, entity or MQTT | water | `ecl110_displace_max` minus today's displacement, inside the offset band |
| `persistent` with its daily writes spent | water, and it stands | 0 until it may write again |
| switch, or a mode, on the pump's own curve | water | 0 |
| anything behind a throttling valve | heat into the tank (part 1 Shape 4) | no shift: the circuits are not in the pump's loop |

**A flow setpoint must not count a closed room twice.** `_flow_target` goes from a floor that follows the measured inlet (`_floor_on_c`) up to the ceiling, by the planned power's place in the band. When a room closes, the inlet rises by itself, and the floor with it. So "today's command" is there today's map read at (measured inlet - shift), and the shift is added to that. At place f in the band this is f x shift over today's figure for the same inlet, and never more than the shift over the figure the house would have with every room open. A curve offset reads no water temperature (`_power_to_displace_schedule`) and gets the whole shift. The spike's pump has no such inlet: `tests/room_plant.py` must have one, and one that regulates on the return.

The shift is above or at 0 when circuits are closed and exactly 0 when all are open, so a house without a controlled room sends today's bytes. It can never pass a limit today's command has. A person's boost, comfort mode and hot-water runs keep today's command, without a shift.

## The null control

A house with no controlled room (C1) is byte-identical in options, payload, stored records, service calls and all golden fixtures. Four sets prove it: every golden fixture unchanged; a house with groups but no slots; the present house in `tests/features_actuation.py` with "climate" slots on groups that hold no rooms, kept as it is; and beside it a house with slots in "monitor". Forms add the pickers only on the page of a one-room group, the one place where a golden fixture moves (part 3).

## Combination matrix (D12)

Axes from `check_scopes.py --population` and `enumerate.py d12-cells --pairs` (both under `tools/audit/`). R = rooms may be controlled after C10; T = stays as today, with the reason. Both arms of every row run in the plant (Evidence).

| row | outcome |
|---|---|
| no groups: one zone; upper and lower zone (`two_zone_mode` auto, on, off) | T: no room to name |
| groups of several rooms, or mixed with one-room groups | the several-room group T: it cannot be selected and shows nothing; one-room groups R |
| `no_valve` | R with shares (E5), else T `minimum_flow`; the pump is told by C14 |
| `single_tank_valve`, `two_tank_4way` (joined and separate) | throttling valve and store tank: R, part 1 Shape 4 |
| `valve_upper_direct_slab`, `slab_shunt` | R; the group past the valve draws on the tank at tank temperature |
| mixing valve none, manual, smart_read, smart_write; write kind indoor or flow | none: as `no_valve`. The rest R: the curve and the target sent are today's (part 1 Shape 4) |
| a second heat source in series behind the valve (`source_lifts`) | R; it heats what the circuits draw, fuel in the objective |
| a room's own source (`room_heat_kw`) | R; its heat is in the room's air, so its emitter may close |
| free hydronic heat without a valve (`_unvalved_flows` shares it over the emitters) | R with shares; C9's rule for heat the pump does not make |
| buffer absent, small, store size; tank and house size at minimum, default, maximum | under store size: as `no_valve` |
| emitter radiators, floor, mixed in one house | R; the slab is in the model, no rule of its own |
| pump modulating, on/off; duty mode control, observe, off | control: R, judged with starts; observe or off: T `pump_not_driven`, its ceilings would mean nothing |
| pump surfaces climate, number, switch, frequency | R; each is one line of C14's table, a switch with no room left. The pump's own setpoint entity is refused as a room's thermostat |
| heat-curve kind `offset`, `persistent` | R; both write the same displacement from the same plan. `persistent` has its own limit on writes a day, which can hold the pump's curve back: this row is run with that limit reached, C14 then has no room left |
| a model that is wrong: loss, mass, emitter strength | R. Loss is the product's learner's; mass and emitter strength have none. The cells that remain worse in the spike are here (point 5), so `tests/room_plant.py` runs every row with each of the three 15 % off |
| structure, foundation, era, house size, climate | R; they reach the feature only as the loss, mass and weather of the model. Run at the ends of each axis: they set how much a room gains, and E7 answers for a house without a gain |
| a space setpoint entity with unit indoor; flow or return | indoor: T `pump_not_driven`, the pump regulates on a room that the ceilings move; flow and return: R |
| hot water: none, station, coil, tank in tank | R; a hot-water run gives the rooms no heat, as today; hot-water plan unchanged |
| wood tank (always so in `two_tank_4way`), wood type and packing | R, with C9's rule for heat the pump does not make; a group that `bypasses_valve` beside a wood tank is refused at setup already (`validate_zone_groups_payload`) |
| solar gain, PV, grid fee, every price shape | R; through the objective |
| cooling | T while cooling: found setpoints restored |
| away, holiday, boost, operation modes, manual plan | by C12 |
| each optional sensor absent | only the room thermostat, room temperature and `hvac_action` matter: T with E2 to E4's reason. The rest as today |
| units, language, price and solar source, Home Assistant version | as today: read before or after the feature |
| every room controlled; some; one | R; C8 and C9 |
| wireless loss of one, half, all thermostats | C7: last reported setpoint in both plans, 0 in C9 |
| thermostats found open, at the wanted temperature, 1 K over it, or mixed | R; C13. Every row above runs with the first three |

**No row may get worse.** One number per row, in the independent plant: the bill plus the comfort terms with the product's own weights, end heat priced by what it costs to make again. Worse means above the paired null's noise. Missed hot water, a room under its minimum beyond today's, or flow under the minimum fails the row whatever the number says. A row that fails sends this design back. It is never switched off by name. A setup is left out only where a physical condition the product can read says why, as E5 and E6 do.

## Evidence all parts share

- `tests/room_plant.py` (new, part 1 builds it): the spike's plant with all layouts, a series source, free heat, room sources, hot water, an on/off pump with starts, thermostats with own schedule, loss of contact, and a person. Its pump takes either heat or water, with a meter's correction and without, and a scale with an end. Its null arm has found setpoints: open, at the wanted temperature, and 1 K over. It imports nothing from the product. No plant with several independent zones exists in the tree today.
- Rows: the pairwise rows of `tests/generality_matrix.py`, whose axes come from the population, times the slot axes above. That script solves without a plant and compares nothing; its rows are reused, not its verdict. It is red on two rows at this commit (`savings_oob`), which part 1 must not count as its own.
- Paired runs: same weather, prices and seeds, 14 days closed loop, with and without slots. Noise: the spread of the null pair over seeds.

## Rules and constants this design adds

Every one, with its source. What is not here is an existing constant or the person's option.

| rule or constant | source | without it |
|---|---|---|
| thermostat law, clip((ceiling - air) / band + 0.5, 0, 1) | how a proportional thermostat works | no link between a command and the heat |
| band 1 K | physics, the usual order of size of a radiator thermostat; measured to matter by 0.3 in J at most from near 0 to 2 K (`plants.txt`) | a figure per device that no device reports |
| four blocks a day | measured (`blocks.txt`): one a day loses up to 19 in J, two and four are within 3 of each other in every house, eight gains 5 at most and loses up to 14. Four is what every table was run with; two is as good on this evidence | a write at every plan, or no plan through the day |
| rises at once, drops at a block | physics: open is safe | a hold time and a daily count, and C9 waiting behind them |
| lower bound = wanted temperature + half the band | the person's option; law above; `cycle.txt` | rooms held cool for another room's sake, and worse than today where the water is at its limit |
| common lift for minimum flow | the pump's minimum flow, shares from the person | flow lost, or a ranking of rooms |
| heat the pump cannot turn down: ceilings at the upper bound | physics: energy balance | heat with nowhere to go |
| start of the descent at each room's block peak | where the law begins to limit; above it the gradient is zero | no descent |
| today's plan as the start; found setpoints, and all our rooms open, as starts of the descent | measured in round 3's first spike, with the old lower bound: from the found setpoints alone the plan was up to 11 in J worse than today's code in two days | a plan stuck where the thermostats happened to stand |
| last reported setpoint for a silent thermostat | the most recent fact there is | room heat invented or denied by the plan |
| shift of the pump's command | physics: heat = open conductance times (water - emitter) | the plan counts on heat the pump does not make (`day.txt`, column `old cmd`) |
| E1 to E6 | the person's choice, or a condition without which the command means nothing | control that cannot work |
| E7, 7 of 10 days | open, owner decision 4 | writes in a house where no plan gains |
| 2 hours at least for a person's change | open, owner decision 2 | a change made just before a boundary is lost at once |

Dropped since round 1, each for want of a source: 0.5 K as "open", 60 minutes, 8 writes a day, 15 minutes, 4 resends, 24 hours' retry, 60 minutes silent, 4 foreign changes in a day and the 7 days after them, step at most 1 K, 3 K between sensors, 3 days without a gain, 6-hour cut at day and night, the slab rule, the 15 % models, 1 % and 0.5 K2h, "cheapest room first", one room open for the circulation pump. The step needs no limit because ceilings are planned in the device's steps.

## Order and budgets

R12-NZONE-CONFIG-FLOW and R12-NZONE-CARD-DOCS, then part 1 (plans in shadow, writes nothing), part 2 (writes, reachable by stored options only), part 3 (the form that lets a person select it). So no install can turn control on before all three are in. Part 2 alone touches `coordinator.py`. Every budget row stands at its cap, so each part pays for its lines, and part 2 says with what.

**Architecture score** (`tools/audit/archscore/`). The base's vector is `archscore-base.json`, all but one metric measured one at a time with the tool's own `only`. `hub_solve_writes` is missing: it did not finish on this box in 200 s and 4 GB, and the whole tool passed 10 GB after 16 minutes; its recorded budget is 16 (`tests/ci_budgets.json`). The score is a difference between two trees, so there is no after-figure before there is code. Expected to be hardest: `coord_footprint` in part 2, which has to lose as many lines as it gains. Each part gives in its pull request the vector at its own base and at its head and `score.py --delta` between them; a part that reads WORSENS goes back to its fixer, not to a raise.

## Alternatives that lost

- **Every thermostat at its wanted temperature.** Point 2 of the spike: worse than today in seven of fourteen cases.
- **Commands down to the room's minimum** (rounds 1 and 2). It gains up to 91 more in J in the leaky house by keeping the other rooms under what their people want, and it is what lost against today when the emitters are weaker than configured.
- **A learner of our own for the heat each room lacks** (tried in this round). `house_heat_loss_scale` and the ratios of `zone_learning.py` fit the same residual, so there would be two owners of one error. It also did worse: up to 18 over today's code when planned every 6 hours, against 8 with the product's learner and the same lower bound.
- **Measuring the emitters' strength and planning with it.** With 5 % error in that figure the short house still lost by up to 51. The lower bound needs no such figure.
- **No ceiling above what the plan's own temperatures need.** It changed no losing cell.
- **The water taken as given without a tank too**, as behind a valve. The plan would be right, but it could no longer move heat from a closed room to a cold one, and the pump would run cooler than its scale allows. It is what C14 falls back to by itself where no room is left.
- **Leave the pump's command, and let a meter's correction find the heat.** It exists for one surface, needs a meter and a planned heat below the top of the range, and moves 0.2 K a minute.
- **A branch per surface.** Six rules to keep true instead of two figures.
- **First plan without the thermostat law** (round 2). It compares two houses.
- **Heat per room as the outer solver's variables.** Rooms times steps, by finite differences; refused by ADR-R12-033.
- **Control valves without a thermostat.** When Home Assistant stops, a closed valve stays closed and nothing holds the room's minimum (C3). "valve" stays stored and is read as "monitor".
- **Control all rooms once one passes.** Equal rooms gain nothing, and E3 cannot be read for them.
- **A new house key for minimum flow.** `min_flow_share` is stored already and has no reader.

## Decisions pending owner confirmation

1. "valve" mode stays without control in round 13. ADR-R12-036 names valves beside climates; C3 is the reason. Adding it needs a valve that opens by itself when it loses contact.
2. A manual change ends at the room's next day or night boundary, after 2 hours at least.
3. Minimum flow without a store tank needs shares the person types in; without them no room is controlled.
4. E7 asks for 7 of 10 days in shadow before the first write. Since C13 these days count only what the ceilings gain.

## Carries

- R12-NZONE-CONFIG-FLOW: an options save must keep a stored slot whole; the slot's meaning is C1 and C9.
- All three parts: `hub_solve_writes` must be measured at the part's base first, in CI or on a larger box, or the comparison leaves it out.
- R13-PER-ROOM-ACTUATION-CLIMATE: the shift of C14 at the two writers (part 2 Shape 11); the trap in `largest_shortfall`, and rows with a command of ours marked in the room history.

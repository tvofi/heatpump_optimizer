# R12-OWNER-CIRCULATION-PLANNING: the space pump may stand behind a proven tank

Size L. No finder harness: owner report. The re-cut to the smallest shape, after the verdict `c4546ac4` on `d22ec1fd` and the orchestrator's rulings on it. **This note is Part 1 only.** Parts 2 to 4 are carries (section 7).
Read at `origin/main` `771c3df7`. Paths without a folder are under `custom_components/heatpump_optimizer/`.

**In short**

- With the default curve range the space pump all but never stops while a plan is in force: `_async_drive_pumps` (`coordinator.py:4568`) calls the curve "driven" when its *computed* value is not zero, also in a house with no curve to write to (`proto/driven.py`: 960 of 960 steps). A hot tank then runs into warm rooms.
- **One stop is added, none is removed.** Behind a proven tank the pump stands from the moment a room is **at the top** of its band until any room is back at the day's highest target. The plan is not touched.
- **The tank line is 67 °C by default**: `buffer_max_temp` less 3 K, for the wood tank too, never the wood tank's own 95 °C.
- **Learners change only where `tank_between` is true.** Everywhere else they run as today.
- 65 wood tank cases with this form: better 51, same 14, worse 0. Install 974 is the same as today in each of six solves.
- No pump entity, no throttling valve, no entered tank of 100 L, or a combi store: as today.

## 1. Owner and shape

`pump_schedule.py` owns the decision and stays pure. `circulation.py` writes, remembers and hands back. `away.py` answers for the band, `learning_freeze.py` for the learners. `coordinator.py` only passes facts.

| Where | New | Why there |
|---|---|---|
| `pump_schedule.py` | `tank_stop(...) -> bool`, the table of section 2. **`space_pump_should_run` is not edited**; the command is `today and not tank_stop` | "only adds a stop" holds by construction, and the two other designs that edit that function do not collide |
| `away.py` | `delivered_band(opt_config, state, now, holidays) -> (top, day's highest target)`, beside `delivered_floor_c` and on the same `_setback_fields` and holiday dates; quarter-hour steps over 24 h | the plan's result carries neither series; `get_temp_bounds` and `get_comfort_temp` are what the solve reads, so `optimizer.py` stays closed |
| `circulation.py` | in the per-entry record: whether the new stop holds and since when, and the entity's reading at the last cycle | no new coordinator attribute |
| `learning_freeze.py` | one field in `Facts`, `space_pump`: None, `still`, `mixed` | the one predicate every learner asks |

Flow: facts, then today's answer, then `tank_stop`, then `circulation.command`. Before: the same without the third step.

`tank_between` is true only when `buffer_is_store` holds (throttling valve and 100 L or more), **and** `buffer_tank_volume` is stored in the entry, **and** `combi_tank_active` is false. The form drops an untouched default (`_omit_unstored_defaults`, `config_flow.py:2571`), so a stored number is an answer. Quick setup's yes to a tank stores 500 L (`quick_setup.py:89`): the yes is the answer, and no line below reads the litres.

## 2. The stop

| `tank_stop` | When |
|---|---|
| **begins** | the warmest read zone is **at or over the top** of the band, and every read zone is over the day's highest target |
| **holds on** | while every read zone is over the day's highest target |
| **may not hold, and ends at once** | `tank_between` false; outdoor unread or under 0 °C; a read zone within 0.3 K of its floor; no zone read, or band unknown; **a store that heat we do not command warms is over `buffer_max_temp` less 3 K (67 °C by default), or unread**; boost, comfort mode, fault hold, no plan; a priced source lifting the flow |
| **waits** | 30 min between two changes of its own, except to end for the line above |

- **The tank line's number.** One number for every store, as played. The wood tank's own maximum is 95 °C (`WOOD_TANK_MAX_TEMP`, `const.py:396`); a line at 92 °C is refused: it made install 974 worse by 0.166 (the verdict's table). "Heat we do not command" is a fire or `external_heat_entity`: into the wood tank, that tank; into the buffer, the buffer. The heat pump stops itself, so a tank only it warms has no such line.
- **At the top, not 0.2 K under it.** The earlier start cured no overshoot in install 974 and cost 0.035 in all six solves.
- **Coldest room ends it, and the day's highest target, not the hour's**: both from the full play of the last round (matrix row 20, install 978).
- Ending hands the pump back to today's answer. A stop that today's rule makes is never recorded as ours.
- **After 24 h of standing**: a 10 min run against seizing. The harness must show it costs nothing.
- **Restart**: nothing is remembered; the first cycle has no plan and runs the pump.
- **Hand-back.** Off, unload, stale plan, cooling: `off_restore.py`, as today. New: when Home Assistant stops, a pump that our stop holds is told to run. `off_restore.py:61` says that a stop changes nothing, so that text moves too. It must not depend on the order of the two other stop listeners (`fault_log.py:320`, `room_record.py:66`) and uses the one wait at the end that R12-SEAM-cycle-lifecycle designs (`3dfeec06`).

**Learners.** `Facts.space_pump` is set only where `tank_between` is true. Otherwise it is None and every sample is judged as today, whatever the pump does. The reading is the entity's, never the command's.

| `tank_between` true, pump since the last cycle | `ROOM_AIR`, `SPACE_HEAT`, `METERED_SPACE_HEAT`, `DELIVERED_RATIO` | `STORE` |
|---|---|---|
| on throughout, or no entity: None | as today | as today |
| off throughout: `still` | refused | as today |
| changed, or unread: `mixed` | refused | refused |

- **The order matters.** `_async_learn_house_heat_loss` looks past one reason, `ventilation`, and goes on feeding the open-window detector. A pump reason ranked after it would let a tripped detector eat hours in which the replay heats a room that got nothing. So the reason stands **before** `ventilation` in `_shared`, for every kind of the table that passes there. `DELIVERED_RATIO` skips `_shared`, so it also needs its line in `_ADDITIVE`.
- `ROOM_AIR` is the default kind, so the accuracy scores pause with it. That is right: the plan scored there believed the water moved.
- The buffer's standing-loss learner is off behind every throttling valve already. The last note called a standing pump its best window; that was wrong, and nothing changes there.

**User text**, in the same pull request. In `strings.json:1227`, the same key in all six files under `translations/`, and the row "Heating circulation pump switch" in `docs/configuration.md`, "it always runs when heat is planned" becomes untrue. New help text:

> A switch controlling the heating circulation pump. It is paused in slots that are provably idle and warm. Behind a mixing valve with a buffer tank of 100 litres or more that does not also make your hot water, it is also paused while the rooms are warm, even when heat is planned: from the top of your comfort band until a room is back at the day's target. The heat then stays in the tank. It always runs when it is freezing outside or when any room is near its comfort floor. Use a relay that switches on again after a power cut.

The guide's row keeps its 0.3 °C and its setbacks. `docs/how-it-works.md:723` and the header of `pump_schedule.py` say the same as the old text and move too.

## 3. Alternatives that lost

- **A new branch inside `space_pump_should_run`**: two other designs edit that function, and "nothing above, so run" is how round 2 took today's stop away.
- **Start 0.2 K under the top**: better than this form in 54 of the 65 cases, but it makes install 974 worse than today. The rule forbids a worse row, so the smaller gain wins.
- **Tank line at 92 °C**: section 2.
- **Drop the curve reason instead**: 7 of 30 re-solved cases worse, 7 miss more hot water (`d22ec1fd`, section 7).
- **Band from the plan's result**: two new fields through `optimizer.py`, a hot file, for figures the configuration already gives.

## 4. Combination matrix

Axes: `tools/audit/check_scopes.py --population`; rows: `d12_no_worse/rows.json` at `80b11054` (1116, of which 247 have `tank_between` true). P: played in the closed loop. D: plan and writes byte-identical. W: write test. **L: pump entity off, then changed, then unread: each of the five sample kinds is accepted or refused exactly as today.**

| Setup | Part 1 | Test |
|---|---|---|
| No pump entity, any row | nothing | **null: D**, L |
| No throttling valve (512 rows) | as today, learners too | D, W, L |
| Valve, volume not entered | as today, learners too | D, W, L |
| Valve, 10 to 95 L (112 rows) | as today, learners too | D, W, L |
| **Combi store**, each exchanger (194 rows) | as today, learners too: installs 119, 407 and 513 were worse with a stop | D, W, L |
| Valve and tank, one zone, radiators or floor (111 rows) | stops | P |
| Same, two zones, each pair of emitters (136 rows) | stops when one is at its top and none is under the day's target | P |
| `valve_upper_direct_slab` (9 rows) | stops; the direct slab stands too | P |
| `two_tank_4way`, joined or separate (80 rows) | stops | P |
| `slab_shunt` | the form refuses it | none |
| Hot-water coil in the wood tank (21 rows) | stops | P with draws |
| Hot water off, or its own tank | stops; its pump is another entity | P |
| **Wood furnace with its own tank** (142 rows) | stops while that tank is at or under **67 °C** (`buffer_max_temp` less 3 K), over it today's answer | P; **install 974 and install 978 by name** |
| Wood furnace into the buffer; `external_heat_entity` | the same number, on the store that heat enters | the fixer adds the row, P; W |
| Second source in the flow / in a room | today's answer while it lifts / stops | W / P |
| **Curve range starting at 0** | today's stop kept, plus the new one | P with the product's own curve value; W |
| Quick setup, tank yes | stops | W: no answer depends on the litres |
| `mixing_valve_mode` manual, smart_read, smart_write | stops in all | P |
| Curve offset or persistent, supply set point, frequency, on/off, none | stops in all; the actuator is not touched | P per kind |
| Duty off or observe; mode off; cooling | as today | D; W; W |
| Boost, comfort mode | today's answer | W |
| Heat pinned by hand; heating pinned off | by section 2; at a curve value of 0, today's stop | P, W |
| Away, holiday, day and night targets | `delivered_band`: the same setback the solve uses | P; W on the band alone |
| Outdoor lost / all zones lost / one zone lost | today's answer / today's answer / zone skipped | W each |
| Tank thermometer missing | with a fire into it: today's answer; without: not read | W each |
| Pump entity without a reading | commands go on; `mixed` | W |
| Outlet, heat meter, flow meter, with and without | not read | D |
| Under 0 °C | today's answer, which is run | P, W |
| Thermostats closing zones; zone groups | not on main: carry (section 7) | carry |

## 5. Evidence

The one number, as ruled on 25 December: bill, comfort terms with the product's own weights, end heat at what it costs to make again; worse is over 0.02 or 0.1 %. Missed hot water and hard limits refuse on their own. The plant (`proto/loop.py`) has no `ThermalModel`.

**New here: 65 wood tank cases** (`proto/wood.sh`, `proto/wood.out`): all 52 summer rows with a wood tank that Part 1 changes, valve, start tank and emitters in turn, 13 rows twice. The review does not list its own 65, so these are not the same ones. The figures are from two stages: install 974 was replayed after its emitters were corrected, the rest was kept.

| Against today, one solve | Better | Same | Worse | More hot water missed, longer under the minimum, or higher peak |
|---|---|---|---|---|
| **Section 2: begins at the top** | **51** | **14** | **0** | 0 |
| Round 4's form: 0.2 K under it | 55 | 9 | 1 (install 974) | 0 |

Pump starts: 0.7 a day on average, 2 at most. Heat pump starts: as today.

| Solve by solve, six a side | Today | Section 2 | 0.2 K under the top |
|---|---|---|---|
| **install 974**: two zones, 100 L wood tank with coil, `summer_cool`, 3-way, tank 50 | 3.183 to 3.230 | **the same in all six** | +0.035 in all six |
| **install 978**: two zones, fire, negative price, 4-way, tank 50 | 5820 | **4395** | 4783 |

Install 974 gives the review's figures with emitters as strong as *the plan believes*. The verdict calls them "as strong as a real house's"; with those today is about 2.42 to 2.46 and both forms equal it.

**Carried over from `d22ec1fd`, with the start 0.2 K under the top**: default range, 494 plays over all 247 rows, better 123, same 371, worse 0; range from 0, 124 plays, better 23, same 101, worse 0. `proto/part1.out` is of that form; `proto/part1.sh` run today plays the new one. They hold for the tank line, the coldest room and the day's target. They do not prove the later start outside the 65 cases: the fixer's full run does, before the handoff.

**For the fixer**

- **Failing test first**, `tests/features_plan.py`: valve, 500 L entered, no combi store, pump entity, no curve entity, a zone at its top, 5 °C outside: the command is off. Today it is on. Nulls: the same house without the volume, and with the combi store on.
- **Harness**: `proto/loop.py` and `proto/wood.py` go to `dev/audit/harnesses/`, classified in `tests/closure.py`. All 247 rows, both valves, both start temperatures, default range and range from 0, compared **solve by solve**, installs 974 and 978 named. A worse row blocks.
- **Planted controls**: the 0.2 K start must be worse on install 974; the first form (`d22ec1fd`, section 7) worse on install 978; a pump that stands all day worse somewhere.
- **Property**: over a grid of inputs, "today stops" implies "the command is stop".
- **Learner tests**: L in the five as-today rows above; with `tank_between` true, the table of section 2 cell by cell; detector tripped and pump still: the detector is not fed.
- **Boundaries**: zone at the top, and 0.1 K under it; store at 67.0 and just over it with a fire, and at 80 without one; a zone between the night's and the day's target.
- **Mutations**: `>=` at the top, coldest against warmest, 24 h of the target, the 3 K, `buffer_max_temp` against the wood tank's maximum, whose heat the line reads, the 30 min, each part of `tank_between`, the gate on `space_pump`, its place before `ventilation`, the hand-back.
- **Goldens**: none move, and both claim files stay untouched. Only `tests/golden/config_flow.json` has the entity, and its fields stay.
- **Structure**: `coordinator.py` may not grow for free. Run `tests/structure.py` on the base first and pay by moving the space half's fact gathering out of `_async_drive_pumps`. No raise is asked for.

## 6. Order and neighbours

Files: `pump_schedule.py`, `circulation.py`, `away.py`, `learning_freeze.py`, `off_restore.py`, `coordinator.py`, the texts. Part 1 reads no emitter value, so nothing in it needs R12-OWNER-EMITTER-CONDUCTANCE; the roster's `after` edge stays the orchestrator's to change.

- **R12-NZONE-CYCLE-SURFACE** (`75477dff`, approved) replaces `zone_temps` with `floor_rails`, pairs of a temperature and its own floor, and gives `space_pump_should_run` a `rails` input. `tank_stop` reads **the same list** the call site hands that function, for the warmest zone, the coldest zone and each zone's floor. A group that no emitter heats is not in it, so a cold cellar cannot forbid the stop. Whichever lands second changes one argument.
- **R12-SEAM-actuation-release** has a hunk in `space_pump_should_run`, by the note above. This part has none there, so the order is free.
- **Serial** with R12-SEAM-actuation-lifecycle and R12-SEAM-cycle-lifecycle, both in `circulation.py`; the second before the hand-back.

## 7. Carries

Each is worked out in this file at `d22ec1fd72efab19d7a3d4a9c4b527f1a381335d`, in the section named.

- Carry: R12-OWNER-CIRCULATION-PLANNING (item ocp-p2): Part 2, the plan is told that the water stands (section 4). It missed more hot water in 18 re-solved cases, all with a store that makes hot water; those stay out. Learners may use a standing pump once the replay can.
- Carry: R12-OWNER-CIRCULATION-PLANNING (item ocp-p3): Part 3, the 4-way valve's law and how it is told apart (section 5), after the emitter group's Part 4.
- Carry: R12-OWNER-CIRCULATION-PLANNING (item ocp-p4): Part 4, why the bill rises in combi stores (section 9, point 4). Until then they stay as today.
- Carry: R12-OWNER-EMITTER-CONDUCTANCE (item ocp-1): do not build the rail of oec-4; `water_moves` is Part 2's mask.
- Carry: R12-OWNER-EMITTER-CONDUCTANCE (item ocp-4): `valve_sample_owner` in `valve_store.py`: the first to land brings it with its test.
- Carry: R12-NZONE-PHYSICS (item ocp-2): the zone step needs the same flow number per group.
- Carry: R12-NZONE-CONFIG-FLOW (item ocp-3): a pump entity per group, and a thermostat's closing. One pump per group is refused until then.
- Carry: R12-NZONE-CYCLE-SURFACE (item ocp-5): when groups have their own targets, `delivered_band` answers per group, as its floors do.

No owner decision is open.

**Known limits.** A warm room beside a cold one keeps today's pump. A fire that takes its tank over 67 °C gets today's pump into warm rooms. The slab goes on heating its room while the water stands. The open-window detector is blind while the pump stands.

**Not run**: any product suite; the 247 rows and the range from 0 with the start at the top; winter and shoulder rows of the wood tanks with it; a fire into the buffer (the review played 19 cases with the old start, none worse); `external_heat_entity`; a solve every hour; the 24 h run; the hand-back; the learner table in code; `delivered_band` in code (the plays read the solve's own series). The plant is mine and simple.

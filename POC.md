PoC done
# Trial for R13-NZONE-ACTUATION: answers for its designer or builder

**The group keeps its place in the plan and needs no new design.** Part 2 of the approved design no longer fits what has been built since in items 1, 2 and 7, and two of its rules do harm as written (4 and 6). The changes are small, and none touches how ceilings are chosen.

Heads: design `r13-per-room-r5` 50a1936267; hold ledger with the write door 52a3883b39; timed wish bccde33e90 with the thermostat prototype 831e49ed93; power loop, design 39bbaaeb0a, prototype 00bb1e5f74. None is on main yet: run the scripts again once they are. Tables are in `numbers.txt`, the way to make them in `STATE.md`. (A) marks an assumed figure. The houses are the design's own `spike.py` or small models written for this trial, not the product's plant.

## Answers

**1. Whose change is it? Neither C6's test nor the door's record is right alone** (`who.py`, 17 behaviours over one day). Minutes a person's change was written over / minutes a room was left alone though nobody had turned it:

| the thermostat | C6 | door | door + R1, R2 |
|---|---|---|---|
| control: nothing happens; turned to 19 by hand | 0 / 0 | 0 / 0 | 0 / 0 |
| turned back by hand to the value found | 599 / 0 | 0 / 0 | 0 / 0 |
| turned while it was away | 0 / 0 | 589 / 0 | 0 / 0 |
| rounds our value, or has a limit it does not state | 0 / 839 | 0 / 957 | 0 / 0 |
| second command before the first is answered | 0 / 820 | 0 / 0 | 0 / 0 |
| its own schedule | 0 / 600 | 0 / 600 | 0 / 600 |
| shown at once, never heard, corrected after 5 min | 0 / 0 | 0 / 834 | 0 / 834 |

Change: drop C5's and C6's own test of "ours" and use the door's `Standing` with `by_hand=True` and two rules, tried around the class and not in it. R1: the first value after a write that we never sent is the thermostat's form of ours if within 0.5 K, or if it comes within 2 min and lies between the value before and ours. R2: a thermostat back from an outage with a value neither ours nor from before was turned. Wrong later if `Standing.saw` changes.

**2. The hold ledger has no place for a key made at run time** (`ledger_rooms.py`, 20 rooms). After a stale plan or a switch to cooling no room gets its own value back, a reload gives all back at once instead of after its grace, and a deleted group keeps ours. Control: Off gives back all 20. Change: one `HOLDS` row for the family `room_thermostat/<group id>` with C11's exits, its factory given the id; every way out is then right. Removal calls the rooms one after another within 10 s: at 1 s a call 11 of 20 keep our value, all at once none.

**3. Send half degrees, whatever the entity states** (`writes.py`, `steps.py`). That is 0.9 to 2.9 commands a room and day from the plan and 0.6 to 4.3 from C9's lift, against up to 5.7 and 14.7 in tenths. The lift gives 20 rooms 40 commands in the busiest hour, in tenths 120; a radio band with 1 % sending time carries 36 to 100 (A). Half degrees keep at least 89 % of what tenths gain, whole degrees 65 % at worst; equal rooms (control) gain nothing at any step. FRITZ!Box, Homematic IP, Matter, ZHA and Z-Wave JS state no step in Home Assistant's source, so the door sends whole degrees, and 20.5 leaves as 20, under C3's bound. Change: 0.5 for a `climate` that states no step, never finer, rounded up.

**4. A lift sent at once runs over a scene** (`scene.py`, one scene turns 20 rooms down, 300 runs a case). On average 3 to 11 of the 20 changes are written over; with a wait of 10 s after the last change none, at worst one. Control, calls that take no time: none. Change to C9: wait 10 s and read each room again before its call. Wrong where a report takes longer.

**5. Persons can close more rooms than a lift makes good**, and the design does not say what then: more than 4, 6 or 10 of 20 rooms where the flow shares add up to 1.25, 1.5 or 2. Change: our rooms to their top, reason `minimum_flow`, nothing more. Thermostats that regulate instead of following C9's law (`flow.py`, textbook controller (A)) keep the flow while the water follows the curve (lowest sum 1.07, control 0.97), but at 1.5 they are lifted 1.9 K instead of 1.0 and the rooms are 0.6 to 0.7 K warmer. With water 5 K above the curve the flow falls short up to 7 % of the time (lowest 0.69) with either kind.

**6. Seven of ten days is a good way in and a bad way out** (`shadow.py`, 180 winter days, one plan a day on its true weather). A day counts when a plan of it had a ceiling the judge accepted. Grey days, mild days and days without a plan count against, and since E7 is also the condition for staying, four such days in ten end control.

| sun in one room | days that count | days in control as written (changes) | out only when none of ten counts |
|---|---|---|---|
| Stockholm | 113 | 71 (7) | 155 (3) |
| Copenhagen | 146 | 141 (9) | 173 (1) |
| Amsterdam | 158 | 149 (13) | 173 (1) |
| Munich | 172 | 173 (1) | 173 (1) |

A small emitter or one cooler room instead: 158 to 173 as written, 173 the other way. Equal rooms (control): 1 to 6 days count, never in control. Wrong later if the judge asks for a least gain: at over 1 %, Stockholm has 66 days that count.

**7. The timed wish already ends a person's change as C6 decides** (`wish.py`, `closed_room.py`). `thermostat.rest_of` is that rule, right over both clock changes, and 20 wishes ending together make one refresh. Rooms have no hours of their own, so the boundary is the house's. Misfit: a wish is read no lower than the room's minimum, so a thermostat turned to 12 is planned as 18, and the plan warms the closed room through its neighbours. With a minimum of 19: bill +2 to +27 %, those rooms +0.5 to +1.3 K (control: the wish read as it stands). Change: do not cut a wish from the room's own thermostat to the band.

**8. Under the power loop the builder adds no shift** (`loop.py`, the prototype's own step, 1.20 kW planned). The loop's design says the room shift "enters `LoopPass.water_c`, nowhere else"; it does so by itself, with the measured water, and the loop holds 1.24 kW with rooms limited. A shift of 3.5 K taken off there gives 0.50 kW and 12 stops in 8 h; added, 2.91 kW at the water's ceiling. Control, all rooms open: 1.23 in every loop arm. Without the loop the shift is needed: 0.90 kW without, 1.20 with. So C14's shift goes on today's command (`base_c`) and comes off what `_map_inputs`, `_hold_sweep`, `sweep_band_k`, `flow_anchor.note` and `FlowCurveBias.observe` compare: left in, 3 K teach the curve learner 2.15 K in 12 folds; taken off, 0 (`readers.py`).

**9. Two readers take our command for somebody's wish** (`readers.py`; wanted 21, air 21.4, our command 23). `rooms.largest_shortfall` says 1.6 K short; `rooms.highest_target_c`, newer than the design, says 23 and by the code (not run) keeps the circulation pump on. Control, thermostat at 21: nothing short, and 21.

## First failing tests

1. 20 run-time keys come back on a stale plan (today 0); so does a group deleted while held, after a restart.
2. 22.5 in answer to 22.3, and 22 to 22.5, are ours; 19 after an outage is somebody's.
3. 20.5 to a `climate` without a step leaves as 20.5 (today 20).
4. A thermostat at 12 is planned at 12 (today the minimum); both readers of 9 go by the wanted 21.
5. Ten reports within 10 s make one lift. Once ruled (6), four grey days in ten keep control.

## For the plan

- The edge to POWER-LOOP is for the shared file only; `decide` is pure and can be written before any predecessor merges.
- Cheapest where they arise: the family row and the joint removal of 2 in HOLD-LEDGER, the cut of 7 in THERMOSTAT.
- ROOM-LAW "stores nothing", so the seven days start with this group's release. If ROOM-LAW keeps the dates that count, they can be over by then.
- The roster's file list lacks `off_restore.py`, `write_record.py`, `inputs.py`, `thermostat.py`, `room_history.py`, `store_schema.py` and `tests/room_plant.py`, which the design tests on and which is not on main.

## Traps

- After a restart `Standing` is empty: fill it from the hold's `written` and `before`, or a turn made meanwhile goes unseen.
- Where a report takes minutes the 10 s of item 4 do not help: when somebody's value shows after our call and then ours, put theirs back.
- The first command to each of 20 rooms saves the store 40 times. C5's "again each cycle" is 48 calls a day; the door stops at 6.

**Left:** two rulings: may control stay until none of ten days counts (6), and does a room's wish outlive a later turn of the whole house (the thermostat prototype drops it, C6 keeps it to the boundary)? On real devices: what one command costs in sending time and battery, and who reports the valve's position. Items 4, 5 and 8 again on the product's own plant.

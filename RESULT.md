PoC done
# Trial for R13-NZONE-ACTUATION: what its builder starts from

**The group keeps its place in the plan and needs no new design.** But part 2 of the approved design no longer fits what has been built since (1, 2, 7, 8), and two of its rules do harm as written (4, 6). The changes are small; none touches how ceilings are chosen.

Heads: design `r13-per-room-r5` 50a1936267; hold ledger with the write door 52a3883b39; timed wish bccde33e90 with the thermostat prototype 831e49ed93; power loop, design 39bbaaeb0a, prototype 00bb1e5f74. Tables: `numbers.txt`, made again by the scripts beside it. (A) = assumed, not measured.

## Answers

**1. Whose change is it? Neither C6 nor the door's record is right alone** (`who.py`, 17 behaviours, one day). Minutes a person's change was written over / a room was left alone for nobody:

| the thermostat | C6 | door | door + R1, R2 |
|---|---|---|---|
| control: nothing happens; turned to 19 by hand | 0 / 0 | 0 / 0 | 0 / 0 |
| turned back by hand to the value found | 599 / 0 | 0 / 0 | 0 / 0 |
| turned while it was away | 0 / 0 | 589 / 0 | 0 / 0 |
| rounds our value, or has a limit it does not state | 0 / 839 | 0 / 957 | 0 / 0 |
| second command before the first is answered | 0 / 820 | 0 / 0 | 0 / 0 |
| window rule, 30 min, back to our value | 0 / 600 | 0 / 30 | 0 / 30 |
| own schedule; window rule back to its own value | 0 / 600 | 0 / 600 | 0 / 600 |
| shown at once, never heard, corrected after 5 min | 0 / 0 | 0 / 834 | 0 / 834 |

Change: drop C5's and C6's own test of "ours"; use `Standing` with `by_hand=True` and two rules. R1: the first value after a write that we never sent is the thermostat's form of ours if within 0.5 K of it, or within 2 min and between the value before and ours. R2: back from an outage with a value neither ours nor from before, it was turned. Wrong if `Standing.saw` changes.

**2. The ledger has no place for a key made at run time** (`ledger_rooms.py`, 20 rooms). A stale plan and cooling give back 0 of 20, a reload gives back at once instead of after its grace, a deleted group keeps our value. Control: Off and removal give back 20. Change: one `HOLDS` row for the family `room_thermostat/<group id>` with C11's exits, its factory given the id; then every way out is right. Removal calls one after another inside 10 s: at 1 s a call 11 of 20 keep our value, called together none.

**3. Send half degrees, whatever the entity states** (`writes.py`, `steps.py`). A room gets 0.9 to 2.9 commands a day from the plan and 0.6 to 4.3 from C9's lift; in tenths 1.0 to 5.7 and 3.1 to 14.7. A 20-room house's busiest hour has 40, in tenths 120. A radio band with 1 % sending time carries 36 to 100 an hour, at 1 to 0.36 s for each sleeping device (A). Half degrees keep at least 89 % of the gain of tenths, whole degrees 65 % at worst; equal rooms (control): no difference. FRITZ!Box, Homematic IP, Matter, ZHA and Z-Wave JS state no step in Home Assistant's source, so the door sends whole degrees: 20.5 to the nearest is 20, under C3's bound. Change: 0.5 for a `climate` without a step, never finer, rounded up; R1 takes the rest. Batteries were not measured.

**4. A lift sent at once runs over a scene** (`scene.py`, 20 rooms turned down, 300 runs a row). On average 3 to 11 persons' changes are written over; 10 s after the last change none, at worst one. Control, calls that take no time: none. Change to C9: wait 10 s after the last change and read each room again before its call. Wrong where reports take longer.

**5. Persons can close more rooms than a lift makes good**, and the design does not say what then. With shares adding up to 1.25, 1.5 or 2 that is past 4, 6 or 10 of 20 rooms. Change: our rooms to their top, reason `minimum_flow`, nothing more: the house as it is without us. Thermostats that regulate instead of following C9's law (`flow.py`, textbook controller (A)) still keep the flow (lowest sum 1.07, control 0.99), but are lifted 1.9 K instead of 1.0 and the rooms are 0.6 K warmer; reading the valve's position, where reported, gives 0.8 K.

**6. Seven of ten is a good way in and a bad way out** (`shadow.py`, 180 winter days, one plan a day on its true weather). A day counts when a plan of it had a ceiling the judge took. Grey days, mild days and days without a plan count against, and as E7 is also the condition to stay, four of them in ten end control.

| sun in one room | days that count | days under control as written (changes) | out only when none of ten counts |
|---|---|---|---|
| Stockholm | 113 | 71 (7) | 155 (3) |
| Copenhagen | 146 | 141 (9) | 173 (1) |
| Amsterdam | 158 | 149 (13) | 173 (1) |
| Munich | 172 | 173 (1) | 173 (1) |

A small emitter or one cooler room: 158 to 173 either way. Equal rooms (control): 1 to 6 days count, never in. Wrong if the judge asks for a least gain: over 1 %, Stockholm has 66 days.

**7. One wish a room exists, with C6's end** (`wish.py`, `closed_room.py`). `thermostat.rest_of` is the decided rule, right over both clock changes; 20 wishes ending together make one refresh. Rooms have no hours of their own, so the boundary is the house's. Misfit: a wish is read no lower than the room's minimum. A thermostat standing at 12 is planned as 18, and the plan heats other rooms for a closed one: bill +2 to +27 %, those rooms +0.5 to +1.3 K (control: read as it stands). Change: a wish taken from the room's own thermostat is not cut to the band.

**8. The power loop needs no shift, and `LoopPass.water_c` must not get one** (`loop.py`, the loop's own step on a small plant, planned 1.20 kW). Its design says the shift enters there, "nowhere else". On measured water the loop holds 1.24 kW with the rooms limited. Less a shift of 3.5 K it gives 0.50 kW and 12 stops, plus it 2.91 kW at the ceiling. Control, all rooms open: 1.23 in every arm. Without the loop the shift is needed: 0.90 kW without, 1.20 with. So it goes on today's command (`base_c`) and comes off what `_map_inputs`, `_hold_sweep`, `sweep_band_k`, `flow_anchor.note` and `FlowCurveBias.observe` compare: left in, 3 K teach the curve learner 2.2 K in 12 folds, taken off 0 (`readers.py`).

**9. Two readers take our command for a wish** (`readers.py`; wanted 21, air 21.4, command 23): `rooms.largest_shortfall` says 1.6 K short, `rooms.highest_target_c` (newer than the design; it keeps the circulation pump on) 23. Control, thermostat at 21: nothing short, 21.

## First failing tests

1. 20 run-time keys come back on a stale plan (today 0), and a group deleted while held after a restart.
2. 22.5 in answer to 22.3, and 22 to 22.5, are ours; 19 after an outage is somebody's.
3. 20.5 to a `climate` without a step leaves as 20.5 (today 20).
4. A thermostat at 12 is planned at 12 (today the minimum); both readers of 9 give the wanted 21.
5. Ten reports within 10 s make one lift. Four grey days in ten keep control.

## For the plan

- The edge to POWER-LOOP is for the shared file only. `decide` is pure and can be written before any predecessor merges.
- Cheapest where they arise: the family row and joint removal in HOLD-LEDGER, the cut of 7 in THERMOSTAT, the sentence of 8 in POWER-LOOP's design.
- ROOM-LAW "stores nothing", so the seven days start with this group's release. If it keeps the dates that count, they can be over by then.
- Missing in the roster's file list: `off_restore.py`, `write_record.py`, `inputs.py`, `thermostat.py`, `room_history.py`, `store_schema.py`.

## Left to ask

- Ruling: may control stay until none of ten days counts (6)? As decided, seven of ten holds both ways.
- Ruling: a room is turned, then the house. The thermostat prototype drops the room's wish; C6 keeps it to the boundary.
- On real devices: sending time and battery use of a command, and who reports the valve's position.

## Traps

- After a restart `Standing` is empty: fill it from the hold's `written` and `before`, or a turn made meanwhile goes unseen.
- Thermostats that report after minutes are not helped by the 10 s: when somebody's value shows after our call and then ours, put theirs back.
- One lift of 20 rooms saves the store 40 times. C5's "again each cycle" is 48 calls a day; the door stops at 6.

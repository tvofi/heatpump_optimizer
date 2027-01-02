# R13-NZONE-BARE-VALVES: rooms whose valve has no thermostat

Round 4: the lead's limits after the third review (`probe/pre-t-review-design-r13-nzone-bare-valves-3` at `5b826272b389`). Measured on main `4989674191b5` with the plan of the approved rooms design (`50a19362678f`; C1-C14 and E1-E8 are its rules). **R**: the reviews' own runs. `out/...` is under `spike/`; this round's are `out/r4-*.out`, from `spike/rule4.py` and `spike/count.py`. No predecessor is merged. **Re-read before building:** R13-NZONE-ACTUATION (`decide`, its store), R13-SEAM-HOLD-LEDGER (`HOLDS`, exits), R13-SEAM-WRITE-DOOR, R13-SAFE-STOP, R13-MESSAGE-PATH, and R13-NZONE-ROOM-LAW (`openings`, item rbv-openings).

**In short.** We are the room's thermostat. If Home Assistant stops, a valve stays where it is and the room cools. So a valve is turned down only as far as the weather allows:

| valve | mild | colder, or no reading or forecast |
|---|---|---|
| only open or shut, not proven | from **+5 C**: shut, at most half of the radiators | open |
| takes a position, not proven | from **+2 C**: 25 % at the lowest | 75 % at the lowest |
| **proven** to open by itself (B6), either kind | shut, or 25 % | the same |

In steady weather a room with its door shut then stays at 5 C or above (4.7 at -25 C). **If the weather turns cold after the crash it can still go under zero.** Only a proven valve ends that.

## Owners

| fact | owner |
|---|---|
| wanted temperature, ceiling | `rooms.py`, as approved |
| **the two numbers** | **new** `LOWER_FROM_C` in `rooms.py`, nowhere else; the words and the form read them from there |
| how far this valve may close now | **new, pure** `may(kind, proven, coldest)` in `rooms.py` |
| which valves stay lowered: half the radiators, least flow | **new, pure** `lowered(...)` in `room_law.py`, for the plan (every step and schedule) and for `decide` (one step): one loop, shape in `spike/count.py` |
| how cold it is | **new, pure** `coldest_ahead`: the lower of `frost_hold.outdoor_reading` and the forecast rows of the next 24 h |
| open or lowered now | `decide` of R13-NZONE-ACTUATION: one more kind beside the thermostat |
| what we hold, and each way out | the hold ledger: one row `HOLDS` for bare valves, with `STOP`; an entry a valve, value before = the position found |
| acceptance | a **new top-level options key**, a record a valve: entity, registry id, version of the words, time. Not in `zone_groups`: 12.0.0 refuses a group with a key it does not know |
| proof, and each monthly repeat | the evidence store of `room_actuation`, never the options: a change there reloads the integration |

`control_mode: "valve"` gets its first reader. For such a room C1's "a valve is not controlled" ends, and B8 replaces C10's E2-E4, which ask a thermostat.

**The seam with the room law.** `openings` does not change. (The law's note puts it in `room_alloc.py`; its fixer's branch, `dba2b8de8c05`, has it in `room_law.py`.) It knows two rooms already: one without a thermostat (setpoint +inf, open) and one that is off (-inf, closed). Before the call a bare valve becomes the first or the second, by `lowered`; after it, a lowered one passes its B3 share instead of 0. So bare valves open for the least flow before the law lifts any thermostat, as its note asks. Without a bare valve it is the same call: 4000 random houses, same to the last bit (`out/r4-count.out`).

## Rules

- **B1 Limits:** the table above. Judged each cycle and at each new forecast. *General reason:* what a room falls to after a crash follows the outdoor temperature, not the house: 5 C outdoors holds any shut room at 5 C. **As if cold** when the reading is missing or stale, the forecast covers less than 24 h, or it is marked stale: after a failed first fetch `_fabricated_forecast` (`coordinator.py`) invents 48 even hours from one reading. No separate way back: it would save about 10 of 34-42 changes a year.
- **B2 Law.** Lower at the ceiling + half the band, open at the ceiling - half the band, between them stay.
- **B3 The plan reckons with** 70 % of the heat at 25 %, 90 % at 75 %, 0 when shut, and an open room where B1 forbids lowering; for each step by the forecast of the 24 h after it, as far as it reaches. 70 % was worse than today in the fewest houses of 50, 70 and 90 (`out/reckon-limits.out`).
- **B4 One loop.** Unproven valves that are shut, or silent after being told to shut, are never more than half of all radiators we know: every valve and thermostat, a floor loop as one, rounded down (owner). What stands open carries the pump's least flow; lowered, silent and thermostat valves count 0. Otherwise the lowered room that is coolest against its ceiling opens, until both hold, and stays open until the next block. With a store tank one circuit stays open.
- **B5 No news, no lowering.** No **change of value** from the room's sensor for 2 h (`last_changed`; a frozen sensor still reports): open. Also on free heat in the water, a stale plan, Off and cooling. A person's own move stands (C6), with 2 points for a device's rounding.
- **B6 Proven**, all of it, in the setup test, for any valve, position valves and floor actuators too (item rbv-own-fallback):
  1. The person says that what opens it is set in the valve or its relay, not in Home Assistant or a hub.
  2. We lower it as far as B1 ever would and fall silent. Within 2 h it must read open, **75 % or more**, and the person feels the pipe warm.
  3. We lower it again, and right then the person cuts its power for a minute, or takes its battery out. Once it is back, the same.
  4. Any order from Home Assistant to it meanwhile voids the test.

  While a proven valve is lowered the command is repeated each cycle. Once in 30 days it is left to open by itself; if it does not, it is unproven, with a message. A valve that falls back on its own thermostat passes only if that one is set above the room. **With a battery** it counts as proven only while it reports 20 % or more: a flat battery is the one failure the test cannot show.
- **B7 No acceptance, no write**, for that entity and registry id.
- **B8 Sensor and valve of one room.** At setup, with the heat on, we shut one valve and the person confirms that the pipe in the room of that name goes cold, and warm again. Afterwards: a room under its minimum whose valve reads open keeps every bare valve open, with a message. Two swapped valves take a room to 16.2 C without this, 18.9 with it (R).

**Gone since round 3:** "very cold" at -5 C with half of the rooms, its way back at -4 C, and the count of thermostats as rooms. Houses of one room: an unproven open-or-shut valve is never shut, it is more than half; a position valve follows B1. 32,736 mixes of up to five rooms: no limit broken that an answering valve could mend.

## The coldest room

Home Assistant stops, the pump keeps our last order (6 K low), nobody comes. The review's model: no sun, **door shut, inner wall to the other rooms**, worst of four emitters. Steady weather, after 1 / 3 / 14 days, C (`out/r4-steady.out`):

| outdoors | valve stands | one room lowered | as many as the rule allows |
|---|---|---|---|
| -25 | open, as today | 13.9 / 12.8 / 12.7 | |
| +5 | shut | 11.0 / 7.8 / 6.9 | 10.8 / 7.3 / **6.3** (half) |
| +2 | 25 %, equal percentage | 10.8 / 7.8 / 7.1 | 10.0 / 6.2 / **5.1** (all) |
| +2 | 25 %, linear | 14.2 / 12.7 / 12.4 | 13.9 / 12.1 / 11.7 (all) |
| -5 | 75 %, equal percentage | 13.7 / 12.2 / 12.0 | 13.3 / 11.7 / 11.4 (all) |
| -25 | 75 %, equal percentage | 8.7 / 6.2 / 5.8 | 8.0 / 5.2 / **4.7** (all) |
| -25 | 75 %, linear | 13.3 / 12.1 / 11.9 | 13.2 / 11.9 / 11.8 (all) |

**The weather turns.** Ten Stockholm years, a crash every 12 h of the heating season, the weather goes on. Coldest within 3 / 7 / 14 days, and how many of the crashes that find the valve lowered bring the room under 5 C (`out/r4-turn.out`):

| valve stands | lowered allowed, % of crashes | coldest, C | under 5 C, % | under 0 C, % |
|---|---|---|---|---|
| shut, one room | 31 | 3.5 / -7.1 / -7.1 | 0.6 / 4.1 / 12.0 | 0.0 / 0.3 / 1.3 |
| shut, half the rooms | 31 | 2.9 / -8.4 / **-8.4** | 0.7 / 5.7 / **14.1** | 0.0 / 0.5 / 2.1 |
| 25 %, equal percentage, one room | 47 | 4.7 / -2.8 / -2.9 | 0.0 / 4.0 / 12.6 | 0.0 / 0.2 / 0.8 |
| 25 %, equal percentage, all rooms | 47 | 2.8 / -6.1 / **-6.2** | 1.3 / 12.6 / **21.8** | 0.0 / 0.6 / 2.5 |
| 25 %, linear, all rooms | 47 | 10.0 / 5.3 / 5.3 | 0 | 0 |
| 75 %, either, all rooms | 100 | 8.7 / 8.5 / 8.5 | 0 | 0 |
| proven, opens after 2 h, at -25 C | 100 | 11.9 (open all along: 12.9) | 0 | 0 |

With doors open half the rooms shut bring 1.1 % under 5 C in 14 days. No outdoor limit ends it: from +8 C for shut valves 4.2 % remain, from +5 C for 25 % 9.6 %. A proven valve whose timer then breaks has no limit: -25 C after 14 days at -25 C.

| other failure | what happens |
|---|---|
| one valve's battery or radio dies | that valve stays; milder than a crash, the pump runs on. Message after 2 h |
| planned stop, removal | `async_let_go` sends the heat pump's own order first, then all valves' orders, within the same 10 s: 48 of 48 stops give the pump back, 29 % of the valves are told (R); the rest as after a crash |
| start after a crash | the ledger's holds are judged first; no fresh reading: open |
| reads open, stands shut | B8 opens the others; its own room stays cold: -2.8 C after three days at -25 C (R) |
| flow after a crash | bare valves alone: never under the need; beside thermostats up to 1.0 h of 24 (`out/flow-limits.out`) |

## What is left of the gain

Cost plus discomfort in a year, % of today's, five kinds of room on the plant over the same ten years (`out/r4-year.out`):

| valve | not proven | proven | without the room wanted at 17 C | the number moved |
|---|---|---|---|---|
| open or shut | **-9.6** | -52.8 | -3.7, proven -24.1 | from 0 C -28.2; +2 -19.5; +8 -3.5 |
| equal percentage | **-45.2** | -50.6 | -13.9, proven -19.1 | from -5 C -49.9; 0 -47.1; +5 -42.6; 75 % always -40.1 |
| linear | **-24.9** | -44.8 | -7.0, proven -15.0 | from -5 C -40.3; 0 -30.2; +5 -18.9; 75 % always -12.9 |

So the proof is now worth most for open-or-shut valves: the form offers the test first.
**Worse than today:** one thick slab in a house short of heat, in frost, a day of 158: +7.8 (was +20.2; the approved thermostats +11.1), proven +12.2 to +20.2, carried to R13-NZONE-ROOM-LAW (item rbv-slab). Two slabs at a flat price, 75 %: +2.2 of 105. One small emitter, proven equal percentage: +0.8 of 578.
**Null control:** seven houses in four weathers with thermostats or no valve of ours: score and every minute the same to the last bit in every state of the rule (`out/r4-null.out`).

## Setups

| setup | what it does |
|---|---|
| several valves in one slot (floor loops) | moved together; one that may not be lowered keeps the slot open |
| valve found partly open | that position is given back at every exit, never under B1 |
| position made by a helper in Home Assistant; slot without a room sensor; pump that regulates on a room (E6); house behind a throttling valve (E8) | **off** |
| pump told an offset, a water temperature, a frequency, or only on and off | on |
| hot water by a diverter; extra heat in the water, in the room | on; water: B5 opens; room: the valve is lowered |
| no outdoor sensor | the forecast's value for now is the reading, as `outdoor_reading` does |
| no weather entity | always as if cold: position valves at 75 %, unproven open-or-shut ones never |
| no valve slot, or only thermostats | byte for byte as before |

From 12.0.0: a stored `"valve"` slot has no acceptance, so nothing is written and the form names it. Back to 12.0.0: the new key is ignored.

## The words: the same in form, card and `docs/configuration.md`

**Takes a position**
> **{valve} stays where it is when nobody steers it.** If Home Assistant stops, the valve's battery or radio dies, or this integration is removed while the valve is turned down, {room} gets only part of its heat until someone opens the valve. **If it then turns cold outdoors, the room can freeze, and water pipes in it too.** Less water may also flow through the heat pump, which can stop it.
> When it is 2 °C or warmer, now and in the forecast for the next 24 hours, this integration turns the valve down to 25 % open at the lowest. Otherwise it stays at least 75 % open.
> In simulated houses such a room, with its door shut, was at 10 °C after one day, 6 °C after three days and 5 °C after two weeks when it stayed 2 °C outdoors. When the weather turned cold afterwards, about one room in eight was below 5 °C within a week, and the coldest reached -6 °C. Your room can become colder than that.
> Find out how to open this valve by hand before you go on. Do not go away in winter without someone who can.
> [ ] I have read this and accept it for {valve}.

**Only open or shut**
> **{valve} stays shut if it is shut when nobody steers it.** It has not been shown to open by itself. If Home Assistant stops, the valve's battery or radio dies, or this integration is removed while the valve is shut, {room} gets no heat until someone opens the valve. **If it then turns cold outdoors, the room can freeze, and water pipes in it too.** Less water may also flow through the heat pump, which can stop it.
> This integration shuts the valve only when it is 5 °C or warmer, now and in the forecast for the next 24 hours, and never more than half of the house's radiators at the same time.
> In simulated houses such a room, with its door shut, was at 11 °C after one day, 7 °C after three days and 6 °C after two weeks when it stayed 5 °C outdoors. When the weather turned cold afterwards, about one room in seventeen was below 5 °C within a week, and one in seven within two weeks; the coldest reached -8 °C. Your room can become colder than that.
> Find out how to open this valve by hand before you go on. Do not go away in winter without someone who can.
> [ ] I have read this and accept it for {valve}.

**Proven** (after the test, either kind; the acceptance stands)
> {valve} opened by itself {n} minutes after this integration fell silent, and again after its power was cut. It may now be turned down in any weather. If the valve or its relay breaks while it is turned down, {room} can still freeze, and water pipes in it too. Test again if you change the valve, the relay or its settings.

They stay visible. Another valve, or changed words, ask again; a moved number changes the words.

## For the fixer: tests first

1. `tests/room_plant.py` (new with R13-NZONE-ACTUATION): each row of the steady table; no command under B1 over random rooms and weather. 2. `may` and `coldest_ahead`: each number from both sides, by the reading alone and by hour 24 alone; no reading, 23 h of forecast, a stale one, a fabricated one: cold. 3. No write without acceptance, or with another entity, registry id or older words. 4. A stop on one shared radio with a valve that never answers: the heat pump's order is first after the circulation pump's hook. 5. Start after a crash with no reading: the first write opens. 6. A 12.0.0 store with a `"valve"` slot: nothing written. 7. B6: the 96 combinations (3 pass, R), for a position valve too; one that goes to 50 % fails; a battery at 19 %. 8. Two swapped valves. 9. `lowered` against the rule room by room, and equal in plan and `decide`; `openings` unchanged without bare valves. 10. No golden moves.
Mutate: 5, 2, 24 h, 25, 75, 70, 90, the half and its rounding, each "as if cold", B5's 2 h, B6's second cut and its voiding, the 20 %, B7, B8, the order at the stop.
**Hot files:** `rooms.py`, `off_restore.py`, `docs/configuration.md` as in the plan, and now `room_law.py`, after R13-NZONE-ROOM-LAW (already a predecessor through R13-NZONE-ACTUATION).
To R13-NZONE-BARE-FORM: the test first for open-or-shut valves; B6 and B8 as steps, in mild weather with the person at home (item rbv-test-moment); the words.

## Refused

Every valve keeps 40 % of its flow, open-or-shut only when proven: unproven gain 0, and the lead set the numbers. Steps of 75, 50, 25 %: costs linear valves a fifth of the gain (R). A longer look ahead: 7 days held and took the whole gain (round 1). A curve question: a wrong answer would be a wrong limit. A limit from the house's own loss: we do not know what rooms give each other.

## Decided in the owner's place

A battery valve can be proven, while it reports 20 % or more. 75 % or more counts as open in the test. A forecast marked stale counts as none, so one failed fetch opens valves until the next good one.

## Not proven

- The change between mild and cold was not run on the plant: its days repeat, so each run is mild or cold throughout. Real forecasts err; here the forecast was perfect.
- The gain lays the plant's rows over real days by mean temperature (the rows at 5 and 10 C are R). 75 and 25 % were run as shares of heat (50 and 13 for equal percentage, 90 and 50 for linear). B3's 70 was chosen on cold days, its 90 in round 2.
- The cold tables are one model with four equal rooms, without sun or people; a room with no warm neighbour falls further, to -11.2 C shut (R).
- No valve, timer, battery or radio was measured. That a relay's timer starts anew with each repeated order: the test should show it (item rbv-timer). All figures need a running heat pump. Architecture score: no code to score.

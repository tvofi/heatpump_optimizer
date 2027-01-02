# R13-NZONE-BARE-VALVES: rooms whose valve has no thermostat

Round 3, with the owner's limits of 2 January 2027. Measured on main `4989674191b5` with the plan of the approved rooms design (`50a19362678f`; C1-C14 and E1-E8 are its rules). Figures marked **R** are the first review's own runs (`probe/pre-t-review-design-r13-nzone-bare-valves` at `8020af479a6e`). Files named `out/...` are under `spike/`; `spike/limits.py` and `spike/count.py` are this round's. No predecessor is merged. **Before building, re-read** R13-NZONE-ACTUATION (listener, `decide`, its store), R13-SEAM-HOLD-LEDGER (`HOLDS`, exits), R13-SEAM-WRITE-DOOR, R13-SAFE-STOP, R13-MESSAGE-PATH. Scores are cost plus discomfort minus today's code, two days; lower is better.

**In short.** We are the room's thermostat. A valve that can stand partly open is turned down to 25 % at the lowest. A valve that is only open or shut may be shut, but never more than half of the house's radiators until such valves are proven to open by themselves. Below -5 C outdoors at most half of the rooms are lowered at once. Each bare valve is used only after its person has accepted a warning.
**One crash can then freeze a room.** If Home Assistant stops while a valve is lowered, at -25 C outdoors that room is at 3-6 C after one day and under zero within three days, if the valve is shut or is of a kind that is almost shut at 25 %. At -5 C it stays above zero with its doors open and can go under with them shut. The limits keep other rooms warmer; they do not save the lowered one.

## Owners

| fact | owner |
|---|---|
| wanted temperature, ceiling, the sum for the pump's least flow | `rooms.py`, as approved |
| how far a valve may close, and whether it may be written | **new, pure** `least_opening(slot, proof, accepted)` in `rooms.py`: 100 (never written), 25, or 0 |
| how many may be lowered: flow, half the radiators, half the rooms | **new, pure** `lowered(rooms, cold, need)` in `rooms.py`, the one loop of B4, B9 and B10 (shape: `spike/count.py`) |
| how cold it is | `frost_hold.outdoor_reading`, and the lowest value of the plan's own forecast |
| open or lowered now | `decide` of R13-NZONE-ACTUATION: one more kind beside the thermostat |
| what we hold, and each way out | the hold ledger: **one row `HOLDS` for bare valves, with `STOP`**; an entry a valve, value before = the position found, given back but never under B1 |
| acceptance | a **new top-level options key**, one record a valve: entity, registry id, version of the words, time. Not in `zone_groups`: 12.0.0 refuses a group with a key it does not know |
| proof: test result, time, each monthly repeat | **the evidence store of `room_actuation`** (R13-NZONE-ACTUATION), never the options: a change there reloads the integration and opens every valve |

`control_mode: "valve"` of `ZoneActuationSlot` gets its first reader. Two approved rules change for such a room: C1's "a valve is not controlled" ends, and C10's E2-E4, which ask a thermostat, are replaced by B8. E1 and E5-E8 stay.

## Rules

- **B1 Lowest opening: 25 %** for every valve that takes and reports a position (owner). What that leaves depends on a curve nobody knows: 40-60 % of the heat through a linear valve, 68-82 % through a quick opening one, **5-18 % through an equal percentage one, 11-21 % through a ball valve** (`out/share25.out`). The tables below call them 50, 90 and 13 %. Only open or shut: 0, proven or not (owner), within B9.
- **B2 Law.** Lower at the ceiling + half the band, open at the ceiling - half the band, between them stay. Judged when the room's sensor speaks, and each cycle.
- **B3 The plan reckons with 70 %** of the heat through a lowered valve; 0 for one that is only open or shut. Of 50, 70 and 90 %, 70 leaves the fewest houses worse than today whatever the curve: 1 of 168, by 0.8 of 578; 50 % leaves 8, by up to 11.8 of 142; 90 % leaves 5, by up to 2.2 of 105. A room that a limit would open even if it alone were lowered is an open room in the plan; without this, two thermostats beside two shut valves cost up to 61 of 142.
- **B4 Flow, and which room opens first.** C9's sum, a lowered or silent valve counted 0. Too little, or over B9 or B10: the lowered room that is coolest against its ceiling opens, of those whose opening helps, until all hold; it stays open until the next block. Warmest first was tried: no better in sum (`out/order-limits.out`), and it heats the room that needs it least. With a store tank, one circuit stays open.
- **B5 No news, no lowering.** No **change of value** from the room's sensor for 2 h (`last_changed`; `inputs.state_age` reads `last_reported`, and a frozen sensor still reports): open until the next one. Open too on free heat in the water, a stale plan, Off and cooling. A person's own move stands, by C6, with a tolerance of 2 points for a device's rounding.
- **B6 Proven**, all of it, in the setup test:
  1. The person says that the timer is set in the relay itself, not in Home Assistant or a hub.
  2. We shut the valve and fall silent. It must read open within 2 h, and **the person feels the pipe warm**.
  3. **We shut it again, and right then** the person cuts its power for a minute. It must read open within 2 h after the power is back, and the pipe be warm again.
  4. **Any order from Home Assistant to the valve or its relay meanwhile voids the test.** So does a battery in the device.

  While a proven valve is shut the command is repeated each cycle. Once in 30 days it is left to open by itself; if it does not, it is no longer proven. Of 96 combinations of timer, power-on state, actuator, helper and report, 3 pass, all rightly (R); the first round's test passed 18, 16 wrongly.
- **B7 No acceptance, no write**, for that entity and registry id. An open-or-shut valve is accepted with the words for an unproven one; the proof later changes only how it is counted. Shadow days count without one: they write nothing.
- **B8 Sensor and valve of one room.** At setup, with the person there and the heat on, we shut one valve: the person confirms that the pipe **in the room of that name** goes cold, and warm again when it opens. Afterwards, always: **a room under its minimum whose valve reads open keeps every bare valve of the house open**, with a message. Two valves swapped at the manifold take a room to 16.2-17.5 C without this rule (proven valves 11.2-13.5), 18.9 C or more with it (R).
- **B9 Half of the radiators** (owner). Unproven open-or-shut valves that are shut, or silent after being told to shut, are never more than half of all radiators we know: every valve and thermostat of every room, a floor loop counting as one. Half rounds down. A proven valve, and one that takes a position, is not counted as shut.
- **B10 Very cold: below -5 C** (owner: half of the rooms). The lower of the reading and the plan's lowest forecast value; over at -4 C (`CLEAR_K`); no reading counts as very cold. Then at most half of the rooms, rounded down, are lowered at once, proven valves too; thermostats count as rooms, never as lowered.
  *Why a fixed limit:* -5 C is where a house with **every** room lowered to 13 % of its heat still ends above zero after 14 days without Home Assistant (1.4 C; 0.2 with the doors shut). The house's own figures do not give it: the outdoor temperature at which a lowered room passes 5 C moves by 2-9 K with the house's loss, and by as much with what the rooms give each other, which we do not learn (`out/edge-limits.out`).
  *What it costs:* at most 7.7 of 143 at -15 C. *What it buys:* the coldest room at -25 C is at -5.7 instead of -12.7 C.

| house | B9: how many unproven valves may be shut | B10: how many rooms in very cold weather |
|---|---|---|
| 4 rooms, one radiator each | 2 | 2 |
| 5 rooms | 2 | 2 |
| one room with one or two radiators | none until proven: all its radiators move together | none; a position valve neither |
| 3 rooms, one with two radiators | that room, or the two others | 1 |
| slab of 5 loops and 3 radiators | the radiators; the slab never until proven, it is more than half | 2 of 4 |
| slab of 3 loops and 3 radiators | the slab, or the radiators | 2 of 4 |
| 2 proven, 2 unproven | both unproven, and the proven beside them | 2, of any kind |
| 3 thermostats, 2 unproven | both | both |

21,824 houses of up to five rooms, every mix of kinds, one valve silent or none: no limit broken that a valve still answering could mend (`out/count.out`).

**What the monthly proof still buys.** Almost no money: B9 costs nothing in 56 cells and at most 7.7 of 143 in cold weather. It buys an end to the failure: a proven valve opens within 2 h, so its room falls 3-6 K at -25 C (R) instead of freezing. A house of one room, or a slab of most loops, is not lowered at all without it. A failed month puts the valve back under B9, with a message.

## When something fails

| what | what happens | measured |
|---|---|---|
| Home Assistant crashes | valves stay, **the pump keeps our last order** (-6.0 K) | next table |
| one valve's battery or radio dies | that valve stays; the rest goes on | next table, first part |
| weather turns cold after a crash at over -5 C | B10 had not acted: every room may be lowered | at -25 C: -12.7 C at 13 %, 2.9 C at 50 %; all shut (proven valves whose timers all fail): -24.9 |
| planned stop, restart, removal | `async_let_go` sends the heat pump's own order first, then all valves' orders together, within the same 10 s | one shared radio: pump's power back in 48 of 48 stops, 29 % of the valves told (R). The first round's order: 10 of 48. An untold valve stays as after a crash |
| start after a crash | the ledger's holds are judged first; no fresh reading: open | not run: test 4 |
| valve stuck or silent | sent again each cycle, counted 0 (B9: as shut), message after 2 h | mean -2 C: up to 7.8 K under its wish at 13 %, 14.7 K shut |
| valve reads open and stands shut | B8 opens the others; **its own room stays without heat** | -2.8 C after three days at -25 C; 0.1 C at -2 C with the door shut (R) |
| sensor dead or frozen | B5 | 24 h, mild: 1.6 K colder at most at 13 %, 2.0 shut. 2 h at -25 C: 1.4-2.8 K, behind a proven valve 2.9-5.7 (R) |
| flow too low | B4 | with bare valves alone never under the need, running or after a crash; beside thermostats, which close by themselves, up to 1.0 h of 24 after a crash (75 %: the same; R: 1.8 in spring) (`out/flow-limits.out`) |
| fire in the water circuit | valves open | crash during 4 kW: all heat finds a room; 8 kW: 3.7 kWh does not at 13 %, 5.1 behind shut valves (75 %: 0.4) |

**How cold.** The coldest of six kinds of room, C, no sun, houses that hold 21 C on a normal day (`out/days.out`). "1 / 3 / 14" are days after the failure.

| outdoors | valve | battery dies, 1 / 3 / 14 | crash, one room lowered | crash, half the rooms | crash, doors shut |
|---|---|---|---|---|---|
| -25 | open (today) | 16.5 / 15.5 / 15.5 | 13.6 / 11.6 / 11.5 | the same | 13.0 / 10.1 / 9.9 |
| | shut | 4.1 / -4.3 / -7.1 | 3.4 / -5.9 / **-8.9** | 2.8 / -8.5 / **-13.5** | 1.0 / -15.1 / -24.9 |
| | 25 %, 13 % heat | 7.3 / 0.8 / -0.6 | 5.9 / -1.3 / **-2.9** | 5.5 / -3.3 / **-5.7** | 4.0 / -8.8 / -15.1 |
| | 25 %, 50 % heat | 12.1 / 8.8 / 8.5 | 10.1 / 5.7 / 5.2 | 9.9 / 5.1 / 4.5 | 8.9 / 1.8 / 0.4 |
| -5 | open (today) | 17.0 / 17.0 / 17.0 | 15.6 / 14.0 / 13.9 | the same | 15.3 / 13.2 / 13.1 |
| | shut | 10.6 / 6.4 / 5.1 | 9.9 / 4.8 / **3.3** | 9.7 / 3.5 / **0.9** | 8.6 / 0.2 / -5.0 |
| | 25 %, 13 % heat | 12.5 / 9.6 / 8.8 | 11.1 / 7.4 / 6.4 | 10.9 / 6.5 / 5.0 | 10.0 / 3.8 / 0.2 |
| | 25 %, 50 % heat | 16.0 / 14.1 / 13.9 | 13.6 / 11.0 / 10.7 | 13.5 / 10.7 / 10.3 | 13.1 / 9.1 / 8.1 |

**What would keep a lowered room at 5 C** after one crash, doors open, in the worst of the six kinds (`out/need-limits.out`, `out/edge-limits.out`): half its heat at -25 C, which is a lowest opening of **72 %** for a valve of unknown curve; or no valve shut below **-2 C** (1 C with half the rooms), no valve at 25 % below **-8 C** (-5 C with half the rooms). With the doors shut: 84 %, 5 C and 1 C. These limits are not in the design; the owner ruled otherwise.

**Which open by themselves:** a wax actuator of the kind that is open without power, on a mains relay with its own off-timer (Shelly `auto_off`, Tasmota `PulseTime`, Zigbee relays with `on_time`). Only B6 decides, never a model name.

## Setups

| setup | what it does |
|---|---|
| several valves in one slot (floor loops) | moved together; each has its own acceptance and entry; one that may not be lowered keeps the slot open; the room reads open when all do |
| valve found partly open | that position is given back at every exit, never under B1 |
| mains valve with a position that comes back under B1 after a power cut | B6's cut is done for it too; it fails: **off**, left as today |
| position made by a helper in Home Assistant | **off**: nobody holds it after a crash. "Switch as valve" is allowed, for open-or-shut valves only |
| slot without a room sensor | **off** |
| house behind a throttling valve | **off** by E8, until that design's own proof. 28 cells of `out/cells-limits.out` show what it would give |
| pump that regulates on a room | **off** by E6 |
| pump told an offset or a water temperature | on; the crash row holds for the offset |
| pump told a frequency, or only on and off | on; its last order stays after a crash. If that is off, no valve matters |
| hot water by a diverter | on; rooms get no heat meanwhile, as today. Not run |
| extra heat in the water, or in the room | water: B5 opens. Room: it warms, and the valve is lowered |
| no valve slot, or only thermostats | byte for byte as before |

## What it gives

| room, at 0 / -15 / -25 C (today) | equal percentage: 75 % -> 25 % | linear: 75 % -> 25 % | open or shut, unproven (75 % note: 0) |
|---|---|---|---|
| sun, light (54 / 118 / 197) | -15 / -25 / -26 -> -23 / -32 / -29 | -5 / -10 / -8 -> -17 / -28 / -28 | -26 / -34 / -34 |
| sun, heavy (28 / 79 / 166) | 0 / -2 / -1 -> -1 / -2 / -6 | 0 / 0 / 0 -> 0 / -3 / -4 | -1 / -1 / -4 |
| sun, slab (42 / 99 / 191) | -3 / -10 / -1 -> -6 / -3 / -2 | 0 / -5 / -4 -> -5 / -7 / -8 | -7 / -2 / -5 |
| wanted at 17 (144 / 213 / 290) | -105 / -120 / -114 -> -113 / -122 / -108 | -38 / -62 / -73 -> -113 / -117 / -110 | -113 / -122 / -110 |
| sun, small emitter (31 / 143 / 340) | 0 / -34 / -74 -> +2 / -26 / -54 | 0 / -17 / -23 -> 0 / -28 / -62 | +1 / -28 / -51 |

With B10 at -15 and -25 C (`out/gain-limits.out`). **The step from 75 to 25 % pays for linear valves and for open-or-shut ones; for equal percentage valves it gives little, and in the cold sometimes less than 75 % did**, because there 75 % already halved the heat. Comfort moves with it: hours times K under the wish fall by 1.2-4.1 in the median room (today 3-9), at 75 % by 0.2-4.5.
Seven houses, four weathers, two ways to heat (56 cells, two days, `out/cells-limits.out`), all together: equal percentage -2.3 % (at 75 %: -2.9), linear -3.2, quick opening -1.3, unproven -2.7, proven -2.5.
**Worse than today, by name:** sun and one small emitter at 0 C: +1.8 of 31 (unproven +1.0). One small emitter at a flat price, equal percentage: +0.8 of 578. Two slabs, pump that needs 60 % of its flow, equal percentage: +8.4 of 135 (75 %: -2.5). The house short of heat with one thick slab, over six days: **+20.2 a day of 158** at 13 % of the heat, +13.4 at 50 %, +12.2 shut (75 %: +7.8; thermostats, the approved plan: +11.1; `out/slab6.out`), carried to R13-NZONE-ROOM-LAW (item rbv-slab). Behind a throttling valve one small emitter at a flat price: +16.6 of 596; such houses are off by E8.
**Null control:** seven houses in four weathers, only thermostats or nothing of ours: score and every minute's temperatures and openings the same to the last bit with and without the new limits (`out/null-limits.out`).
**Battery:** at most 10 moves a day; no figure for what a battery bears was found, so the shadow days count the moves.

## The words: the same in form, card and `docs/configuration.md`

**Takes a position**
> **{valve} stays where it is when nobody steers it.** If Home Assistant stops, the valve's battery or radio dies, or this integration is removed while the valve is turned down, {room} gets only part of its heat until someone opens the valve. **The room can freeze, and water pipes in it too.** Less water may also flow through the heat pump, which can stop it.
> This integration turns the valve down to 25 % open at the lowest. With some valves that is half of the room's heat, with others almost none.
> In simulated houses such a room, with its doors shut, was at 4 °C after one day and at -9 °C after three days when it was -25 °C outdoors, and at 4 °C after three days when it was -5 °C outdoors. Your room can become colder than that.
> Below -5 °C outdoors, at most half of the rooms are turned down at the same time. That helps the other rooms. It does not keep {room} from freezing.
> Find out how to open this valve by hand before you go on. Do not go away in winter without someone who can.
> [ ] I have read this and accept it for {valve}.

**Only open or shut**
> **{valve} stays shut if it is shut when nobody steers it.** It has not been shown to open by itself. If Home Assistant stops, the valve's battery or radio dies, or this integration is removed while the valve is shut, {room} gets no heat until someone opens the valve. **The room can freeze, and water pipes in it too.** Less water may also flow through the heat pump, which can stop it.
> In simulated houses such a room, with its doors shut, was at 1 °C after one day and at -15 °C after three days when it was -25 °C outdoors, and at 0 °C after three days when it was -5 °C outdoors. Your room can become colder than that.
> At most half of the house's radiators are shut at the same time until their valves are proven. That helps the other rooms. It does not keep {room} from freezing.
> Find out how to open this valve by hand before you go on. Do not go away in winter without someone who can. If the valve can open by itself, the test shows it; it then opens within about two hours, as long as the valve and its relay work.
> [ ] I have read this and accept it for {valve}.

**Proven** (shown after the test; the acceptance above stands)
> {valve} opened by itself {n} minutes after this integration fell silent, and again after its power was cut. If the valve or its relay breaks while it is shut, {room} can still freeze, and water pipes in it too. Test again if you change the valve, the relay or its timer.

They stay visible in the form and on the card. Another valve, or changed words, ask again.

## Updating

From 12.0.0: a stored `"valve"` slot has no acceptance, so nothing is written and the form names it. Back to 12.0.0: the new options key is ignored; the last unload opened the valves.

## For the fixer: tests first

1. `tests/room_plant.py` (new with R13-NZONE-ACTUATION): each row of both tables, and no command under B1 over random rooms and events. 2. No write without acceptance, or with another entity, registry id or older words. 3. A stop **on one shared radio, with the circulation pump's hook and a valve that never answers**: the heat pump's order is the first after the hook's, and its power is back. 4. Start after a crash with no reading: the first write opens. 5. A 12.0.0 store with a `"valve"` slot: nothing written. 6. The 96 combinations of B6: 3 pass; a failed month puts the valve back under B9. 7. Two swapped valves: B8. 8. A monthly repeat does not reload. 9. Null control: no golden moves. 10. `lowered()`: the eight houses of the table and the mixes of `spike/count.py`. 11. B10: no reading, a forecast that falls under -5 C while the reading is over it, and the way back at -4 C.
Mutate: 25, 70, both halves and their rounding, -5, the forecast in B10, the room that is open in the plan, B5's 2 h, B4's count, B6's second shut and its voiding, B7's check, B8, the order at the stop.
To R13-NZONE-BARE-FORM: B6 and B8 as steps, in mild weather and with the person at home (item rbv-test-moment: if Home Assistant dies meanwhile, 2.5 C after a day at -25 C); the words; the acceptance. No curve question.

## Refused

A curve question (owner's limit is one figure for all; a wrong answer would change only the plan). Opening now and then (a crash still finds it shut). A guard by forecast: 7 days held and took the whole gain, 3 days did not hold. Reckoning with 50 or 90 % (B3). Half a room's radiators shut: the plan would need a third kind of room, for houses of one room only. Half in all weather: the owner set it for very cold weather; at 0 C it would cost up to 3.7 of 54.

## Decided in the owner's place, as recommended

-5 C as "very cold". The figure that would also keep every room over 5 C when all are lowered to 13 % is 0 C, but then half would hold most of a northern winter. Half rounds down. Thermostats count as radiators and as rooms, never as shut. B6's two steps are proof enough, with no battery and the monthly repeat.

## Not proven

- 25 % was run as 13, 50 and 90 % of the heat, not as a position; valves that leak less than textbook curves say give less (5 % on 55/35 radiators).
- In the plant each of four rooms has one radiator, so B9 and B10 were both run as two of four; other houses only in `spike/count.py`. The plant knows no forecast: B10 was on for whole days, not switched.
- The far end of the pipe was not run at the new limits; at half the heat it took 18 K more with the door shut (R).
- B8's check at setup was not run, and its standing rule was measured by the review, not by the spike here. Whether B8 also helps the house short of heat was not run.
- `spike/fail.py` leaves the pump on its own curve after a crash (`spike/limits.py` leaves our last order), and `spike/stop.py` gives each order its own wire; the review's figures replace both.
- That a relay's timer starts anew with each repeated order (item rbv-timer): the test should show it; else the valve moves each time it runs out.
- Textbook curves, a dead travel of a tenth at most, no measured valve, no measured radio; simulated houses. All cold figures need a running heat pump.

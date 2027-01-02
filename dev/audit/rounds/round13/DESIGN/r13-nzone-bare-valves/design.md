# R13-NZONE-BARE-VALVES: rooms whose valve has no thermostat

Round 2. Measured on main `4989674191b5` with the plan of the approved rooms design (`50a19362678f`; C1-C14 and E1-E8 are its rules). Figures marked **R** are the first review's own runs (`probe/pre-t-review-design-r13-nzone-bare-valves` at `8020af479a6e`). **Changed without a new run:** see "Not proven". No predecessor is merged. **Before building, re-read** R13-NZONE-ACTUATION (listener, `decide`, its store), R13-SEAM-HOLD-LEDGER (`HOLDS`, exits), R13-SEAM-WRITE-DOOR, R13-SAFE-STOP, R13-MESSAGE-PATH. Scores are cost plus discomfort minus today's code, two days; lower is better.

**In short.** We are the room's thermostat. A valve that can stand partly open is never turned under 75 %, about half the room's heat or more. A valve that is only open or shut stays open, unless a test proves that it opens by itself. A crash can still leave a cold room, and with a second fault a frozen one; the warning says so.

## Owners

| fact | owner |
|---|---|
| wanted temperature, ceiling, the sum for the pump's least flow | `rooms.py`, as approved |
| how far a valve may close, and whether it may be written | **new, pure** `least_opening(slot, proof, accepted)` in `rooms.py`: 100 (never written), 75, or 0 |
| open or lowered now | `decide` of R13-NZONE-ACTUATION: one more kind beside the thermostat |
| what we hold, and each way out | the hold ledger: **one row `HOLDS` for bare valves, with `STOP`**; an entry a valve, value before = the position found, given back but never under B1 |
| acceptance | a **new top-level options key**, one record a valve: entity, registry id, version of the words, time. Not in `zone_groups`: 12.0.0 refuses a group with a key it does not know |
| proof: test result, time, each monthly repeat | **the evidence store of `room_actuation`** (R13-NZONE-ACTUATION), never the options: a change there reloads the integration and opens every valve |

`control_mode: "valve"` of `ZoneActuationSlot` gets its first reader. Two approved rules change for such a room: C1's "a valve is not controlled" ends, and C10's E2-E4, which ask a thermostat, are replaced by B8. E1 and E5-E8 stay.

## Rules

- **B1 Lowest opening: 75 %** for every valve that takes and reports a position. Nobody is asked for the valve's curve: an equal percentage valve named linear gives 13 % of the heat (R). Half the heat needs 33-72 % by the curve, on emitters that cool their water by 5 to 20 K (R). Only open or shut: 100, or 0 if proven (B6).
- **B2 Law.** Lower at the ceiling + half the band, open at the ceiling - half the band, between them stay. Judged when the room's sensor speaks, and each cycle.
- **B3 The plan reckons with 90 %** of the heat through a lowered valve; 0 for a proven one. A room whose valve may not be lowered is an open room in the plan.
- **B4 Flow.** C9's sum, a lowered or silent valve counted 0. Too little: the coolest lowered room opens, and stays open until the next block. With a store tank, one circuit stays open.
- **B5 No news, no lowering.** No **change of value** from the room's sensor for 2 h (`last_changed`; `inputs.state_age` reads `last_reported`, and a frozen sensor still reports): open until the next one. Open too on free heat in the water, a stale plan, Off and cooling. A person's own move stands, by C6, with a tolerance of 2 points for a device's rounding.
- **B6 Proven**, all of it, in the setup test:
  1. The person says that the timer is set in the relay itself, not in Home Assistant or a hub.
  2. We shut the valve and fall silent. It must read open within 2 h, and **the person feels the pipe warm**.
  3. **We shut it again, and right then** the person cuts its power for a minute. It must read open within 2 h after the power is back, and the pipe be warm again.
  4. **Any order from Home Assistant to the valve or its relay meanwhile voids the test.** So does a battery in the device.

  While a proven valve is shut the command is repeated each cycle. Once in 30 days it is left to open by itself; if it does not, it is no longer proven. Of 96 combinations of timer, power-on state, actuator, helper and report, 3 pass, all rightly (R); the first round's test passed 18, 16 wrongly.
- **B7 No acceptance, no write**, for that entity and registry id. Shadow days count without one: they write nothing.
- **B8 Sensor and valve of one room.** At setup, with the person there and the heat on, we shut one valve: the person confirms that the pipe **in the room of that name** goes cold, and warm again when it opens. Afterwards, always: **a room under its minimum whose valve reads open keeps every bare valve of the house open**, with a message. Two valves swapped at the manifold take a room to 16.2-17.5 C without this rule (proven valves 11.2-13.5), 18.9 C or more with it (R).

## When something fails

| what | what happens | measured |
|---|---|---|
| Home Assistant crashes; battery or radio dies | the valve stays at B1 or above, **the pump keeps our last order** | 14 days at -25 C, no sun, coldest of six kinds of room at half the heat. Pump left at -6.0 K: **5.2 C**, all rooms lowered **2.9 C**, today's house 11.5 (R). Pump on its own curve: 8.5 and 5.9, today 15.5 |
| the same, and a second thing wrong | nothing stops it | far end of the pipe and the door shut: **-5.1 C** at -25 C, 0.8 C at -15 C; today 13.6 and 15.5 (R) |
| planned stop, restart, removal | `async_let_go` sends the heat pump's own order first, then all valves' orders together, within the same 10 s | one shared radio: pump's power back in 48 of 48 stops, 29 % of the valves told (R). The first round's order: 10 of 48. An untold valve stays as after a crash |
| start after a crash | the ledger's holds are judged first; no fresh reading: open | not run: test 4 |
| valve stuck or silent | sent again each cycle, counted 0, message after 2 h | at half the heat, mild weather: 3.1 K under its wish at most |
| valve reads open and stands shut | B8 opens the others; **its own room stays without heat** | -2.8 C after three days at -25 C; 0.1 C at -2 C with the door shut (R) |
| sensor dead or frozen | B5 | 24 h, mild: 0.7 K colder at most. 2 h at -25 C: 1.4-2.8 K, behind a proven valve 2.9-5.7 (R) |
| flow too low | B4 | never worse than today; after a crash short for up to 1.8 h of 24 (R), only beside thermostats, which close by themselves |
| fire in the water circuit | valves open | crash during 4 kW: all heat finds a room; 8 kW: 0.4 kWh does not |

**Which open by themselves:** a wax actuator of the kind that is open without power, on a mains relay with its own off-timer (Shelly `auto_off`, Tasmota `PulseTime`, Zigbee relays with `on_time`). Only B6 decides, never a model name.

## Setups

| setup | what it does |
|---|---|
| several valves in one slot (floor loops) | moved together; each has its own acceptance and entry; one that may not be lowered keeps the slot open; the room reads open when all do |
| valve found partly open | that position is given back at every exit, never under B1 |
| mains valve with a position that comes back under B1 after a power cut | B6's cut is done for it too; it fails: **off**, left as today |
| position made by a helper in Home Assistant | **off**: nobody holds it after a crash. "Switch as valve" is allowed, for open-or-shut valves only |
| slot without a room sensor | **off** |
| house behind a throttling valve | **off** by E8, until that design's own proof. 28 of the 84 cells below are such houses: they show what it would give |
| pump that regulates on a room | **off** by E6 |
| pump told an offset or a water temperature | on; the crash row holds for the offset |
| pump told a frequency, or only on and off | on; its last order stays after a crash. If that is off, no valve matters |
| hot water by a diverter | on; rooms get no heat meanwhile, as today. Not run |
| extra heat in the water, or in the room | water: B5 opens. Room: it warms, and the valve is lowered |
| no valve slot, or only thermostats | byte for byte as before |

## What it gives

| room, at 0 / -15 / -25 C | 75 % gives half the heat | 75 % gives 90 % (linear, quick) |
|---|---|---|
| sun, light | -15 / -26 / -26 | -5 / -10 / -8 |
| sun, heavy | 0 / -1 / -1 | 0 / -1 / 0 |
| sun, slab | -3 / -11 / -1 | 0 / -5 / -4 |
| wanted at 17 | -105 / -120 / -114 | -38 / -62 / -73 |
| sun, small emitter | 0 / -35 / -74 | 0 / -17 / -23 |

Seven houses, four weathers, three ways to heat (84 cells, at half the heat): one worse than today, slabs at a flat price, +2.2 of 105, and better over six days. **This does not carry over to every house:** one short of heat, with one thick slab, is worse by 7.8 a day of 158 over six days, and so are 13 of 15 like it (R). That is the approved plan's own (with thermostats 11.1): carried to R13-NZONE-ROOM-LAW (item rbv-slab). **Battery:** at most 9 moves a day (R); no figure for what a battery bears was found, so the shadow days count the moves.

## The words: the same in form, card and `docs/configuration.md`

**Takes a position**
> **{valve} stays where it is when nobody steers it.** If Home Assistant stops, the valve's battery or radio dies, or this integration is removed while the valve is turned down, {room} gets only part of its heat until someone opens the valve. In winter the room can become very cold. It can freeze, and water pipes in it too. Less water may also flow through the heat pump, which can stop it.
> This integration never turns the valve below 75 % open. With most valves that is about half the room's heat. It is not a promise that the room stays warm.
> Find out how to open this valve by hand before you go on.
> [ ] I have read this and accept it for {valve}.

**Only open or shut, not proven**
> {valve} can only be open or shut, and has not been shown to open by itself. If Home Assistant stopped while it was shut, {room} could freeze, and water pipes in it too. It is therefore left open and is not controlled.

**Proven**
> {valve} opened by itself {n} minutes after this integration fell silent, and again after its power was cut. If the valve or its relay breaks while it is shut, {room} can still freeze, and water pipes in it too. Test again if you change the valve, the relay or its timer.
> [ ] I have read this and accept it for {valve}.

They stay visible in the form and on the card. Another valve, or changed words, ask again.

## Updating

From 12.0.0: a stored `"valve"` slot has no acceptance, so nothing is written and the form names it. Back to 12.0.0: the new options key is ignored; the last unload opened the valves.

## For the fixer: tests first

1. `tests/room_plant.py` (new with R13-NZONE-ACTUATION): each row of both tables, and no command under B1 over random rooms and events. 2. No write without acceptance, or with another entity, registry id or older words. 3. A stop **on one shared radio, with the circulation pump's hook and a valve that never answers**: the heat pump's order is the first after the hook's, and its power is back. 4. Start after a crash with no reading: the first write opens. 5. A 12.0.0 store with a `"valve"` slot: nothing written. 6. The 96 combinations of B6: 3 pass. 7. Two swapped valves: B8. 8. A monthly repeat does not reload. 9. Null control: no golden moves.
Mutate: 75, B5's 2 h, B4's count, B6's second shut and its voiding, B7's check, B8, the order at the stop.
To R13-NZONE-BARE-FORM: B6 and B8 as steps, in mild weather and with the person at home (item rbv-test-moment: if Home Assistant dies meanwhile, 2.5 C after a day at -25 C); the words; the acceptance. No curve question.

## Refused

A curve question (a wrong answer freezes the room). Opening now and then (a crash still finds it shut). A guard by forecast: 7 days held and took the whole gain, 3 days did not hold. Reckoning with 50 %: worse than today by up to 4.5 where the pipes help the valve.

## Decided in the owner's place, as recommended

An open-or-shut valve is left uncontrolled until it is proven. B6's two steps are proof enough, with no battery and the monthly repeat.

## Not proven

- **75 % was not run as a position.** It follows from the curves (72 % at most for half the heat); the houses were run at half and at 90 % of the heat.
- B8's check at setup was not run, and its standing rule was measured by the review, not by the spike here. Whether B8 also helps the house short of heat was not run.
- The spike's crash leaves the pump on its own curve, and `spike/stop.py` gives each order its own wire; the review's figures replace both.
- That a relay's timer starts anew with each repeated order (item rbv-timer): the test should show it; else the valve moves each time it runs out.
- Textbook curves, a dead travel of a tenth at most, no measured valve, no measured radio; simulated houses. All cold figures need a running heat pump.

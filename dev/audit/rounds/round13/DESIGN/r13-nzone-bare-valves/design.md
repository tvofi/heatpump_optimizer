# R13-NZONE-BARE-VALVES: rooms whose valve has no thermostat

Measured on main `4989674191b5` with the plan of the approved rooms design (`50a19362678f`; C1-C14 below are its rules). No predecessor is merged. **Before building, re-read** R13-NZONE-ACTUATION (listener, `decide`), R13-SEAM-HOLD-LEDGER (exits), R13-SEAM-WRITE-DOOR (`LANDED`, `OWED`), R13-SAFE-STOP, R13-MESSAGE-PATH. Harness and tables: `spike/`, `spike/out/`, a minute-by-minute house. Scores are cost plus discomfort minus today's code, two days; lower is better.

**In short.** We are the room's thermostat. A valve that can stand partly open never gives less than about half the room's heat, so that no room freezes when nobody steers it. A valve that is only open or shut stays open, unless a test proves that it opens by itself.

## Owners

| fact | owner |
|---|---|
| wanted temperature, ceiling, the sum for the pump's least flow | `rooms.py`, as approved |
| how far a valve may close, and whether it may be written | **new, pure** `least_opening(slot, proof, accepted)` in `rooms.py`: 100 (never written), a position, or 0 |
| open or lowered now | `decide` of R13-NZONE-ACTUATION: one more kind beside the thermostat |
| what we hold, and each way out of it | the hold ledger: one entry a valve, value before = open |
| curve, proof, acceptance | a **new top-level options key**, one record a valve: entity, registry id, curve, test result, version of the words, time. Not in `zone_groups`: 12.0.0 refuses a group with a key it does not know |

`control_mode: "valve"` of `ZoneActuationSlot` gets its first reader; C1's "a valve is not controlled" ends. Nothing else is deleted.

## Rules

- **B1 Lowest opening**, for a valve that takes and reports a position: 25 % (linear), 50 % (ball), 65 % (equal percentage), **70 % (curve not known)**: half the heat by the curve alone. Only open or shut: 100, or 0 if proven (B6).
- **B2 Law.** Lower at the ceiling + half the band, open at the ceiling - half the band, between them stay. Judged when the room's sensor speaks, and each cycle.
- **B3 The plan reckons with 90 %** of the heat through a lowered valve, whatever the curve; 0 for a proven one. A room whose valve may not be lowered is an open room in the plan.
- **B4 Flow.** C9's sum, a lowered or silent valve counted 0. Too little: the coolest lowered room opens, and stays open until the next block. With a store tank, one circuit stays open.
- **B5 No news, no lowering.** No new value from the room's sensor for 2 h: open until the next one. Open too on free heat in the water, a stale plan, Off and cooling. A person's own move stands, by C6.
- **B6 Proven.** The setup test shuts the valve and falls silent: it must read open within 2 h. Then the person cuts its power for a minute: it must read open again. A device with a battery is never proven. While a proven valve is shut, the command is repeated each cycle. Once in 30 days it is left to open by itself; if it does not, it is no longer proven.
- **B7 No acceptance, no write**, for that entity and registry id. Shadow days count without one: they write nothing.

## When something fails

| what | what happens | measured |
|---|---|---|
| Home Assistant crashes; battery or radio dies | the valve stays at B1 or above | 14 days at -25 C, no sun, coldest of six kinds of room: **8.5 C**; all rooms lowered **5.9 C**. At 40 % of the heat 6.5 and 2.8, at 30 % 4.2 and -1.2; shut, -17 |
| planned stop, restart, unload, removal | **all valves open at once, beside the restore table**, within its 10 s | one valve that never answers: as rows ahead of the pump's, the pump's power never returns; beside, it returns in 0.2 s and every other valve is told |
| start after a crash | the ledger's holds are judged first; no fresh reading: open | not run: test 4 |
| valve stuck or silent | sent again each cycle, counted 0, message after 2 h | room 3.1 K under its wish at most; flow kept |
| valve lies about opening | room under its own minimum: as above | the same |
| sensor dead or frozen | B5 | 24 h: up to 3.5 K colder with no rule, 1.8 K at 6 h, **0.7 K at 2 h** |
| flow too low | B4 | need 25-60 % of the circuits: never worse than today; after a crash short for at most 1.1 h of 24, only beside thermostats, which close by themselves |
| fire in the water circuit | valves open | crash during 4 kW: all heat finds a room; 8 kW: 0.4 kWh does not |

**Which open by themselves:** a wax actuator of the kind that is open without power, on a mains relay with its own off-timer (Shelly `auto_off`, Tasmota `PulseTime`, Zigbee relays with `on_time`). Not: an actuator shut without power, a motor valve without a return spring, anything on a battery. Relays come in through Home Assistant's "switch as valve" helper, which owns the direction. Only B6's test decides, never a model name.

## What it gives

| room, at 0 / -15 / -25 C | valve may shut | as designed | curve unknown, valve gives 90 % |
|---|---|---|---|
| sun, light | -26 / -33 / -34 | -15 / -26 / -26 | -5 / -10 / -8 |
| sun, heavy | -1 / -2 / -4 | 0 / -1 / -1 | 0 / -1 / 0 |
| sun, slab | -7 / -7 / -6 | -3 / -11 / -1 | 0 / -5 / -4 |
| wanted at 17 | -113 / -123 / -110 | -105 / -120 / -114 | -38 / -62 / -73 |
| sun, small emitter | +1 / -36 / -35 | 0 / -35 / -74 | 0 / -17 / -23 |
| sun, inner room (extreme) | -267 / -835 / -1344 | -69 / -374 / -692 | -8 / -64 / -113 |

Seven houses, four weathers, three ways to heat (84 cells): 83 no worse than today, **one worse: slabs at a flat price, +2.2 of 105**. Over six days the same house is 4.4 a day *better* (of 61): the slab's store hides the gain at first. Equal rooms: nothing changes. Judged every 30 min instead of at once: from 12 better to 22 worse. At most 8 moves a day.

## The words: the same in form, card and `docs/configuration.md`

**Takes a position, not proven**
> **{valve} stays where it is when nobody steers it.** {In the test it did not open by itself. | It has not been tested.} If Home Assistant stops, the valve's battery or radio dies, or this integration is removed while the valve is turned down, {room} gets only part of its heat until someone opens the valve. In winter it can become very cold. Less water may also flow through the heat pump, which can stop it.
> This integration never turns the valve below {n} % open. That is meant to keep the room above freezing while the heat pump runs. It does not help if the heat pump stops.
> Find out how to open this valve by hand before you go on.
> [ ] I have read this and accept it for {valve}.

**Only open or shut, not proven**
> {valve} can only be open or shut, and has not been shown to open by itself. If Home Assistant stopped while it was shut, {room} could freeze. It is therefore left open and is not controlled.

**Proven**
> {valve} opened by itself {n} minutes after Home Assistant went silent, and again when its power was cut. Test again if you change the valve, the relay or its timer.
> [ ] I have read this and accept it for {valve}.

They stay visible in the form and on the card. Another valve, or changed words, ask again.

## Who is unchanged, and updating

No valve slot, or only thermostats: byte for byte as before. From 12.0.0: a stored `"valve"` slot has no acceptance, so nothing is written and the form names it. Back to 12.0.0: the new key is ignored; the last unload opened the valves. Hot water, price areas and floors do not enter these rules. Slow machine: one comparison a room, as for thermostats; not timed.

## For the fixer: tests first

1. `tests/room_plant.py` (new with R13-NZONE-ACTUATION): each row of the failure table, and no command under B1's position over random rooms and events. 2. No write without acceptance, or with another entity, registry id or older words. 3. A stop with a valve that never answers: the pump's power is back within 1 s. 4. Start after a crash with no reading: the first write opens. 5. A 12.0.0 store with a `"valve"` slot: nothing written. 6. Null control: no golden moves.
Mutate: B1's constants and its unknown branch, B5's 2 h, B4's count, B7's check, the opening together at the stop.
To R13-NZONE-BARE-FORM: the curve question (default "I do not know"), B6's test, the words, the acceptance.

## Refused

Opening now and then (a crash still finds it shut). A guard by forecast: 7 days held and took the whole gain, 3 days did not hold. Reckoning with 50 %: better in most houses, but worse than today by up to 4.5 where the pipes help the valve. No curve question: a linear valve at 70 % loses about two thirds of its gain.

## For the owner

1. **Is a valve that is only open or shut left uncontrolled until it is proven?** Recommended: yes. At home: an on/off valve gives nothing until its relay has a timer.
2. **Is B6's test, with the power cut by the person, proof enough?** Recommended: yes, with no battery and the monthly repeat. At home: up to two hours of waiting and one walk to the plug or fuse.

## Weak points

B1's positions come from textbook curves, not from measured valves: one with more than a tenth of dead travel can give less than half. The cold numbers hold only while the heat pump runs. The houses are simulated.

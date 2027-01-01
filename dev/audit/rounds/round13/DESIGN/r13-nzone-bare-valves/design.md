# R13-NZONE-BARE-VALVES: rooms whose valve has no thermostat

Base: main `4989674191b5`. Rests on the approved rooms design (`50a19362678f`; its rules C1-C14 are meant below). None of the predecessors is merged: **re-read** R13-NZONE-ACTUATION (the listener and `decide`), R13-SEAM-HOLD-LEDGER (the exit table), R13-SEAM-WRITE-DOOR (`LANDED`/`OWED`), R13-SAFE-STOP and R13-MESSAGE-PATH before building. Harness and every table: `spike/`, a minute-by-minute house on top of that design's plan. Scores are cost plus discomfort over two days, minus today's code; lower is better.

**In short.** We are the room's thermostat. A valve that can stand partly open never gives less than half the room's heat, so no room freezes when nobody steers it. A valve that is only open or shut stays open, unless a test proves that it opens by itself. Every rule below is the same in every house.

## Owners

| fact | owner |
|---|---|
| wanted temperature, ceiling, the sum for the pump's least flow | `rooms.py`, as approved (C2-C4, C9) |
| how far this valve may close, and may it be written at all | **new** `least_opening(slot, proof, accepted)` in `rooms.py`, pure: 100 (never written), a position, or 0 |
| open or lowered, now | `decide` of R13-NZONE-ACTUATION, one more kind beside the thermostat |
| what we hold, and every way out of it | the hold ledger: one entry a valve, value before = open |
| the write and its read-back | the write door |
| proof, curve, acceptance | a **new top-level options key**, one record a valve: entity, registry id, curve, test result, words' version, time. Not inside `zone_groups`: version 12.0.0 refuses a group with a key it does not know |

Nothing is deleted: `control_mode: "valve"` of `ZoneActuationSlot` gets its first reader. C1's "a valve is not controlled" ends.

## The rules

- **B1 Lowest opening.** A valve that reports and takes a position: 25 % (linear), 50 % (ball), 65 % (equal percentage), **70 % (curve not known)**. Each gives half the heat or more, by the curve alone, with the pipes' help not counted. Only open/shut: 100, or 0 if proven (B6).
- **B2 Law.** Lower at ceiling + half the band, open at ceiling - half the band; between the two, as it stands. Judged when the room's sensor speaks, and each cycle.
- **B3 The plan reckons with 90 %** of the heat through a lowered valve (0 for a proven one), never with a shut room. A room whose valve may not be lowered at all is an open room in the plan.
- **B4 Flow.** C9's sum, a lowered or silent valve counted 0. Too little: the coolest lowered room opens and stays open until the next block. With a store tank as well, one circuit stays open.
- **B5 No news, no lowering.** No new value from the room's sensor for 2 h: the valve opens until the next one. C9's remedy, free heat in the water, a stale plan, Off, cooling and a person's own move open it too, or leave it as found (C6).
- **B6 Proven.** In the setup test we shut the valve and send nothing. It must read open within 2 h. Then the person cuts its power for a minute, and it must read open again. A device with a battery is never proven. While such a valve is shut, the command is sent anew each cycle. Once in 30 days we let it open by itself; if it does not, the proof is gone and it stays open.
- **B7 No acceptance, no write.** The writer refuses a valve without a stored acceptance for that entity and registry id. Shadow days count without one: they write nothing.

## When something fails

| what | what happens | measured |
|---|---|---|
| Home Assistant crashes, battery or radio dies | the valve stays at B1's opening | 14 days at -25 C without sun: coldest of six kinds of room **8.5 C**, all rooms lowered at once **5.9 C**. At 40 % of the heat 6.5 and 2.8 C, at 30 % 4.2 and -1.2 C |
| planned stop, restart, removal, unload | **all valves open at once, beside the restore table**, in the same 10 s | as rows before the pump's: one valve that never answers, and the pump's power never comes back. Beside: pump at 0.2 s, every other valve opened |
| start after a crash | the ledger's holds are judged first: no fresh reading, open | |
| valve sticks or does not answer | owed, sent again each cycle, counted 0, others open for the flow; message after 2 h | room at most **3.1 K under its wish**, flow never short, whether the valve says so or lies |
| valve says it opened and did not | the room falls under its own minimum: kept open, counted 0, message | same row |
| sensor dead or frozen | B5 | sensor dies while the valve is lowered, 24 h: 3.1-3.5 K colder without the rule, 0.8-1.8 K at 6 h, **at most 0.7 K at 2 h**; no cost where the sensor reports steps of 0.1 K |
| flow too low | B4 | live count: for a need of 25-60 % of the circuits never worse than today, at most 5 moves a day; after a crash the flow is short at most 1.1 h of 24, and only beside thermostats, which close by themselves. Counting thermostats as shut lost up to the whole gain |
| fire or sun heats the water | valves open | crash during a fire of 4 kW: no heat without a room; of 8 kW: 0.4 kWh, water 45.0 C, where today's house has 43.5 |

**Which valves open by themselves.** A wax actuator of the kind that is *open without power*, on a mains relay with its own off-timer: Shelly (`auto_off`), Tasmota (`PulseTime`), Zigbee relays with `on_time`. Not: an actuator that is shut without power, a motor valve with no return spring, anything on a battery. Relays come in through Home Assistant's own "switch as valve" helper, which owns the direction. The program knows only by B6's test; it never guesses from a model name.

## Measured (`spike/out/`)

Half the heat, the plan reckoning with 90 %, six kinds of room, at 0, -15 and -25 C:

| room | no limit | as designed | curve unknown, valve gives 90 % |
|---|---|---|---|
| sun, light | -26.4 / -33.4 / -33.7 | -14.6 / -25.7 / -25.6 | -5.0 / -9.9 / -8.5 |
| sun, heavy | -0.5 / -2.0 / -4.5 | 0.0 / -1.5 / -1.1 | 0.0 / -0.5 / -0.2 |
| sun, slab | -6.9 / -7.4 / -5.6 | -3.4 / -10.8 / -0.9 | -0.3 / -4.7 / -4.0 |
| wanted at 17 | -112.8 / -122.5 / -109.8 | -105.2 / -120.3 / -113.6 | -38.3 / -62.2 / -72.9 |
| sun, small emitter | +1.0 / -35.9 / -35.0 | 0.0 / -34.7 / -73.5 | -0.2 / -16.7 / -22.7 |
| sun, inner room | -267 / -835 / -1344 | -69 / -374 / -692 | -8 / -64 / -113 |

Worst of 54 cells: +0.04. A plan that believes in a shut valve, or in 50 % where the valve gives 90 %, came out worse than today in up to 2 of 6 kinds at -25 C (by at most 5.4). A guard by forecast ("shut only if the room stays over 5 C for 7 days") held, and took the whole gain; for 3 days it did not hold.

**All houses of the rooms design, four weathers, direct, by water temperature and through a mixing valve:** still running.

**Battery:** at most 5 moves a day. **Between two cycles** the sensor's own news decides: still running.

## The words: the same in the form, on the card and in `docs/configuration.md`

**Not proven, takes a position**
> **{valve} stays where it is when nobody steers it.** {In the test it did not open by itself. | It has not been tested.} If Home Assistant stops, the valve's battery or radio dies, or this integration is removed while the valve is turned down, {room} gets only part of its heat until someone opens the valve, and can become very cold in winter. Less water may also flow through the heat pump, which can stop it.
> This integration never turns the valve below {n} % open. That is meant to keep the room above freezing as long as the heat pump runs. It does not help if the heat pump stops.
> Find out how to open this valve by hand before you go on.
> [ ] I have read this and accept it for {valve}.

**Only open or shut, not proven**
> {valve} can only be open or shut, and it has not been shown to open by itself. If Home Assistant stopped while it was shut, {room} could freeze. This integration therefore leaves it open and does not control it.

**Proven**
> {valve} opened by itself {n} minutes after Home Assistant went silent, and when its power was cut. Test again if you change the valve, the relay or its timer.
> [ ] I have read this and accept it for {valve}.

The first two stay visible in the form and on the card. Another valve, or changed words, ask again.

## Houses, and who is unchanged

No valve slot, no acceptance, or only thermostats: byte for byte as before. Updating from 12.0.0: a stored `"valve"` slot has no acceptance, so it is refused and named in the form. Going back to 12.0.0: the new key is ignored, and the last unload has opened the valves. Hot water, price area and number of floors do not enter these rules. Slow machine: `decide` is a comparison a room, as for thermostats. A mixed house: thermostats as approved.

## For the fixer: tests first

1. `tests/room_plant.py`: each row of the failure table; no command ever under B1's position, over random rooms and every event. 2. The writer refuses without acceptance, with another entity, another registry id, older words. 3. Stop with one valve that never answers: pump's power back within 1 s, the others opened; with the valves as table rows it must fail. 4. Crash, start with no reading: first write opens. 5. A 12.0.0 store with a `"valve"` slot: nothing written. 6. Null control: the goldens do not move.
Mutate: `least_opening`'s constants and its unknown branch, the 2 h, the count of a lowered valve, the acceptance check, the gather at the stop.

Carried to R13-NZONE-BARE-FORM: the curve question (default "I do not know"), B6's two-step test, the words, the acceptance. Hot files and order as in the roster.

## Refused

Opening a valve now and then (a crash still finds it shut); a guard by forecast (above); a least opening of 30 or 40 % (freezes the small emitter and the slab); reckoning with the curve's own share (worse than today where the pipes help the valve); asking for no curve at all (a linear valve at 70 % loses two thirds of its gain).

## For the owner

1. **May a valve that is only open or shut be left uncontrolled unless it is proven?** Recommended: yes. At home: most simple on/off valves without a timer give nothing until a relay timer is set.
2. **Is the two-step test, with the power cut by the person, enough as proof?** Recommended: yes, with no battery and the monthly repeat. At home: two hours of test, one walk to the fuse or plug.

## Weak points

The heat shares are textbook valve curves, not measured valves; a valve whose first third is dead travel could give less than half. The cold numbers hold only while the heat pump itself runs after the crash. Rooms are simulated, and the inner room is an extreme.

# R13-NZONE-VALVE-HOUSES: the room law behind a mixing valve

Measured on main `33fe6194ce6a07596ec3d4f69a6a3cf71daa6a65`, with the plant, weathers and law of the room law's approved design (`50a19362678f`) and the product's own `EmitterLearner` and `ValveCurveShift` in the loop. No predecessor is merged. **Before building, re-read** R13-NZONE-ROOM-LAW (`room_alloc.py`, C10, C13), R13-EMITTER-KNOWN (it removes `emitter_evidence` and the second solve in `nzone_flow_set`) and R13-SENSOR-PLACEMENT (`room_trust.py`). Second version; the last column of the table is still being run.

**In short.** E8 (`throttled_valve`) keeps every house behind a mixing valve out of room control. Main already learns the emitters, but for zone groups it reads three things wrong: the gate lifted on those readings costs 19 more than today in the small-emitter house and in the sunny one, in every weather. With the three put right the learner is within 5 % of the truth in all five cells. Four cells are then no worse than today, and the sunny room too once each plan also starts from the ceilings of the last, as the room law's text says and its spike does not. So E8 turns from a blanket no into evidence, and its commit lands only when the proof below clears. No second learner.

## Owners

| fact | owner | today, for zone groups | here |
|---|---|---|---|
| what the valve lets through | `ValveCurveShift` (`valve_store.py`) | `observe_valve_shift` returns 0 when `nzone_active`. The curve is drawn from the learned emitters, so it moves when they do though nobody touched the valve | read off the outlet, as in other houses |
| how open a thermostat is | `openings` (`room_alloc.py`, room law) | `_open_parts` (`emitter_learning.py`): 1, or 0.1 | the sample carries the opening |
| the sun in a room | `_free_heat` (`zone_physics.py`) | not in the learner's day balance | the sample carries the same figure |
| how strong an emitter is | `EmitterLearner` | the same | unchanged |
| may a valve house be controlled | E8, in the room law's C10 | the option alone | `valve_evidence`, rule 1 |

## Rules

1. **The gate.** `valve_evidence(p, learner, shift) -> str | None` in `valve_store.py` replaces the option check in E8. The first that fails is the reason shown:
   - mode `manual`, `buffer_is_store` with the tank's temperature mapped, every circuit behind the valve, no second source, no combi store: else `throttled_valve`, as today. Each other kind is opened by its own rows of the proof, never by argument.
   - the outlet has been read while the valve regulated, under these bindings: else `valve_unread` (new). Stored as E3 and E7 are, so a restart does not end control.
   - the learner stands on the house's own heat (`_plan_stay_reason` and `reason` empty): else the learner's reason.

   The split between rooms needs no gate of its own: E3 admits a room only when it is `separable`, and that is when the learner takes the room's own days.
2. **Openings.** `nzone_valve_delivery(..., openings=None)` multiplies each circuit's `ua` by its opening; what a closed room leaves stays in the tank. None: today's path, bit for bit. `nzone_substeps` counts the thermostat's slope (`ua` times excess over the band), or a light room swings.
3. **The curve.** `observe_valve_shift` serves groups, on the groups' own measured rooms, with main's rules for when a sample counts and how long it holds.
4. **The thermostat.** Where a room's temperature and setpoint are read, the sample's `thermostat_open` is the room law's opening. The 0.1 threshold moves from `_open_parts` to the place that builds the sample: one owner.
5. **The sun.** `_DayWindow.accumulate` adds the sun that fell in the room to the gains.
6. **Who gets it.** Rules 2 to 5 act only where control is chosen for a room. Every other house is as today, bit for bit. In a house that has chosen it, the one learner is put right from that day, so today's plan changes before the first write, where C13 says bit for bit. Measured, that plan alone moves by -6.6 to +0.3 on the mean of a cell; its worst single weather is +10.2. The other way is two learners.

No constant is added. The band is the room law's; the 2 K under the tank that count as regulating, and the hour a reading holds, are main's.

## The proof

`spike/valve_houses.py`: a plan every 30 minutes, ten days of today's code first, then two days; nine weathers (the spike's own day and the eight of the room law's `recut-valve.txt`). One number a row: bill, comfort and the stores' end heat. A cell *clears* when its mean rise over today's code is not above the null pair's (today's code, tank 0.05 K warmer) and no room is colder; it *fails* when the mean is above that and above its own standard error; between the two it is *open*. The rule was written before the runs.

| cell | today | gate lifted on main's readings | rules 2 to 5 | and the last plan's ceilings as a start |
|---|---|---|---|---|
| one small emitter, open, emitters -15 % | 913 | **+19.2** (1.6), 7 of 7 worse | -8.2 (2.2), 1 of 7 | running |
| sun in one room, 1 K over, emitters -15 % | 130 | **+18.9** (1.5), 7 of 7 | **+5.8** (1.2), 7 of 7 | -1.8 (2.1), 2 of 6 |
| one small emitter, at wanted, leaky and light | 1279 | +2.4 (7.9), 2 of 7 | -17.3 (10.9), 0 of 7 | running |
| equal rooms, at wanted, leaky and light | 417 | -1.7 (2.2), 2 of 7 | -8.5 (5.9), 1 of 7 | running |
| one room at 17, at wanted, leaky and light | 272 | **+11.0** (6.3), 3 of 6 | -10.4 (3.2), 0 of 7 | running |

Mean rise over today (standard error), weathers worse of weathers run; bold fails. The null pair moves 0.1 to 1.1.

**What the learner reads**, over the truth, room by room: 0.60 to 1.42 on main's readings, 0.99 to 1.05 with rules 3 to 5. Each has its own cell: the curve (1.34 to 1.02 with one small emitter: a wrong curve spoils the loss learner, and that the day's balance), the thermostat (0.60 to 1.03 in the room at 17), the sun (1.17 to 1.03).

**What an error costs the law**, all else right, weather 0, in the order of the table without the last: the curve 3 K too low 173, 48, 142, 55; 3 K too high 17, 23, -3, 0. Three rooms' emitters 10 % too weak 26, 4, 105, 1. So both the curve and the learner stand in the gate.

**Not proven here.** Sensors are exact; the loss learner is the spike's, not the product's; the sun in the balance is the true one; 500 l; one valve mode; ten of the 84 rows or fewer. All are the fixer's (test 7).

## What a house gets when something fails

| | the house | shown |
|---|---|---|
| a cell of the proof fails | today's plan, for every house behind a valve: no measured fact tells a house that it is the cell that lost. Rules 2 to 5 land and the shadow runs; the gate's commit does not | `throttled_valve` |
| two tanks, wood, a slab before the valve, a second source, a combi store, a small buffer, smart_read, smart_write | the same | `throttled_valve` |
| no outlet or tank sensor; no heat meter and a pump that never rests | the same; the card names what is missing | rule 1's reason |
| evidence lost under control | C11 writes the found setpoints back, then the same | rule 1's reason |
| no switch, no room sensor, Off, cooling, hot water | as the room law: E2, E4, E6, C11, C12 | its reasons |

## Refused

- **A learner for one `valve_ua`** from the tank's energy (the room law's recut): a second owner of the emitters' strength, blind to rooms. R13-VALVE-UA-LEARN is struck from the text.
- **Main's bound for "known" (0.30) as the gate**: after ten days three of four rooms stand at 0.57 to 0.68 while right within 1 %. It would never open.
- **A gate on sunny rooms**: a branch for one row that failed. **Letting commands fall at every plan** (C4 off): changes the sunny cell by 1 to 2.
- **A curve reading that stands until the next** instead of one hour: better with one small emitter, worse in two cells; no gain that repeats.

## Tests, each red on main first

1. Groups behind a manual valve, outlet 4 K over the curve: the shift reads 4 (today 0).
2. A room held at 17 by its thermostat for ten days: its strength is right within 5 % (today 40 % low).
3. A sunny room: the same (today 17 % high).
4. A closed room's heat is left in the tank, energy balanced; None gives today's floats.
5. `valve_evidence`: one row a reason, and a restart.
6. Null control: every pair of `tools/audit/enumerate.py d12-cells --pairs` behind a valve with no room chosen gives main's plan bit for bit.
7. The proof over all 84 valve rows of the room law's `loop-2h.txt`, nine weathers, the product's loss learner, the rule above; and a row set for each kind to be opened. Mutation targets: the threshold, the sun's sign, the `nzone_active` return, each line of `valve_evidence`.

## What a home sees on updating

Nothing in the plan, unless a room is set to follow it. There the reason `throttled_valve` gives way to the one that applies, with the sensor that is missing.

## Order of commits

Openings in the delivery; the sample's opening and sun; the shift for groups; the proof's rows; closures and budgets; last `valve_evidence` with its texts in every language, left out if a cell fails.

## Needs from the groups beside it

- R13-NZONE-ROOM-LAW: every plan also starts from the standing ceilings (part 1, points 5 and 7), or the sunny cell fails; `openings` callable outside the solver; E8 as a call.
- R13-EMITTER-KNOWN: a loop seen to run, for a negative shift.
- R13-SENSOR-PLACEMENT: its verdict on a room's sensor freezes these readings as it does the learner.

# R13-NZONE-VALVE-HOUSES: the room law behind a mixing valve

Measured on main `33fe6194ce6a07596ec3d4f69a6a3cf71daa6a65`, with the plant, weathers and law of the room law's approved design (`50a19362678f`) and the product's own `EmitterLearner` and `ValveCurveShift` in the loop. No predecessor is merged. **Before building, re-read** R13-NZONE-ROOM-LAW (`room_alloc.py`, C10, C13), R13-EMITTER-KNOWN (it removes `emitter_evidence` and the second solve in `nzone_flow_set`) and R13-SENSOR-PLACEMENT (`room_trust.py`). Status: first version; the runs marked * are still going.

**In short.** E8 (`throttled_valve`) keeps every house behind a mixing valve out of room control. Main already learns the emitters, but for zone groups it reads three things wrong, and the gate lifted on those readings costs 17 to 19 more than today in the small-emitter and the sunny house, in every weather. With the three readings put right the learner lands within 5 % of the truth in all five cells, and four of them are no worse than today. The sunny room still is. So E8 turns from a blanket no into evidence, and opens only when the proof below clears all five cells; until then the house keeps today's plan. No second learner.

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
   - one tank with its temperature mapped, every circuit behind the valve, no second source, no combi store, mode manual or smart_read: else `throttled_valve`, as today. Nothing else has been proven.
   - the outlet has been read while the valve regulated: else `valve_unread` (new).
   - the learner stands on the house's own heat (`_plan_stay_reason` and `reason` empty): else the learner's reason.
   The split between rooms needs no gate of its own: E3 admits a room only when it is `separable`, and that is when the learner takes the room's own days.
2. **Openings.** `nzone_valve_delivery(..., openings=None)` multiplies each circuit's `ua` by its opening; what a closed room leaves stays in the tank. None: today's path, bit for bit. `nzone_substeps` counts the thermostat's slope (`ua` times excess over the band), or a light room swings.
3. **The curve.** `observe_valve_shift` serves groups, on the groups' own measured rooms. For them the last reading of a regulating valve stands until the next one, and is stored with its bindings as E3 and E7 are: a hand-set valve does not move when the tank is cold or the pump rests. Other houses keep the one-hour limit.
4. **The thermostat.** Where a room's temperature and setpoint are read, the sample's `thermostat_open` is the room law's opening. The 0.1 threshold moves from `_open_parts` to the place that builds the sample, so that there is one owner.
5. **The sun.** `_DayWindow.accumulate` adds the sun that fell in the room to the gains it takes off what the emitter gave.
6. **Who gets it.** Rules 2 to 5 act only in a house where control is chosen for a room, shadow included. Every other house is as today, bit for bit.

No constant is added. The band is the room law's; the 2 K under the tank that count as regulating are main's.

## What a house gets when something fails

| | the house | shown |
|---|---|---|
| a cell of the proof fails | today's plan, for every house behind a valve: no measured fact tells a house that it is the cell that lost. The readings and the shadow plan run | `throttled_valve` |
| evidence missing | today's plan, its thermostats untouched, shadow on | the reason of rule 1 |
| evidence lost under control | C11: the setpoints found are written back, then as above | the same |
| no outlet sensor, no tank sensor, no heat meter and a pump that never rests | never controlled; the card names the sensor that would change it | `valve_unread`, `throttled_valve`, or the learner's reason |
| no switch, no room sensor, Off, cooling | as the room law: E2, E4, C11 | its reasons |

## The proof

`spike/valve_houses.py`: a plan every 30 minutes, ten days of today's code first, then two days; nine weathers (the spike's own day and the eight of the room law's `recut-valve.txt`). One number a row: bill, comfort and the stores' end heat. A cell *clears* when its mean rise over today's code is not above the null pair's (the same house, tank 0.05 K warmer) and no room is colder than today; it *fails* when the mean is above that and above its own standard error; between the two it is *open*. The rule was written before the runs.

| cell | today | gate lifted on main's readings | with rules 3 to 5 | learned over true, main | with rules 3 to 5 |
|---|---|---|---|---|---|
| one small emitter, open, emitters -15 % | 913 | +19.2 (1.6), 7 of 7 worse | -8.2 (2.2), 1 of 7 | 1.24 to 1.42 | 1.02 |
| sun in one room, 1 K over, emitters -15 % | 130 | +18.9 (1.5), 7 of 7 | **+5.8 (1.2), 7 of 7: fails** | 1.10 to 1.18 | 1.03 to 1.05 |
| one small emitter, at wanted, leaky and light | 1326 | +4.5 (9.0), 2 of 6 | -10.9 (10.5), 0 of 6 | 0.79 to 1.11 | 0.99 to 1.01 |
| equal rooms, at wanted, leaky and light | 450 | -0.1 (1.8), 2 of 6 | -4.1 (4.6), 1 of 6 | 0.86 to 1.00 | 1.00 |
| one room at 17, at wanted, leaky and light | 290 | +9.4 (7.5), 2 of 5 | -9.7 (3.8), 0 of 6 | 0.60 to 1.00 | 1.00 to 1.01 |

Mean rise over today (standard error), weathers worse of weathers run.* The null pair is 0.1 to 1.2.

**Why the curve is the gate.** With every figure right and one put wrong (weather 0, rise over the same plan with all right): the curve 3 K too low costs 48, 173, 142 and 55 in the first four cells; 3 K too high 23, 17, 0 and 0. One room's emitter 20 % off costs 0 to 42.

**The sunny room.** It is the law here, not the readings: with loss, emitters and curve exact it is -6.2, +7.9 and -2.0 against today in three weathers, and beliefs that differ by 3 % land up to 13 apart. Commands free to fall at every plan (C4 off) change 1 to 2. The room law starts each plan from the ceilings of the last; its spike, and so this table, does not. That start is being run.*

## Refused

- **Lifting E8 as main stands**: the third column.
- **A learner for one `valve_ua`** from the tank's energy (the room law's recut): a second owner of the emitters' strength, and it cannot tell rooms apart. R13-VALVE-UA-LEARN is struck from the text.
- **Main's bound for "known" (0.30) as the gate**: after ten days three of four rooms stand at 0.57 to 0.75 while right within 1 %. It would never open.
- **A gate on sunny rooms**: a branch for one row that failed.

## Tests, each red on main first

1. Groups behind a manual valve, outlet 4 K over the curve: the shift reads 4 (today 0), and stands through a cold tank and a pump at rest.
2. A thermostat half open for a day: the learned strength is right within 5 % (today 34 % over).
3. Six kWh of sun in one room: the same (today 17 % over).
4. A closed room's heat is left in the tank, energy balanced to 1e-9; None gives today's floats.
5. `valve_evidence`: one row a reason, and a restart.
6. Null control: every pair of `tools/audit/enumerate.py d12-cells --pairs` behind a valve with no room chosen gives main's plan bit for bit (modes, two tanks, wood, slab before the valve, second source, hot water, sensors absent).
7. The proof over all 84 valve rows of the room law's `loop-2h.txt`, nine weathers, by the rule above. Mutation targets: the threshold, the sun's sign, the standing shift, each line of `valve_evidence`.

## What a home sees on updating

Nothing in the plan. Where a room is set to follow the plan, the reason `throttled_valve` gives way to the one that applies, with the sensor that is missing.

## Order of commits

Openings in the delivery; the sample's opening and sun; the shift for groups, stored; `valve_evidence` and its texts in every language; the proof's rows; closures and budgets. The gate's commit is last but one, and is left out if a cell fails.

## Needs from the groups beside it

- R13-NZONE-ROOM-LAW: `openings` callable on a room and a setpoint outside the solver, and E8 as a call, not a comparison.
- R13-EMITTER-KNOWN: a loop seen to run, for a negative shift.
- R13-SENSOR-PLACEMENT: its verdict on a room's sensor freezes these readings as it does the learner.

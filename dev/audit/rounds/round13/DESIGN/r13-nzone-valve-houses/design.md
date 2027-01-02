# R13-NZONE-VALVE-HOUSES: the room law behind a mixing valve

Measured on main `33fe6194ce6a07596ec3d4f69a6a3cf71daa6a65`, with the plant, weathers and law of the room law's approved design (`50a19362678f`) and the product's own `EmitterLearner` and `ValveCurveShift` in the loop. No predecessor is merged.

**In short. The gate does not open yet.** E8 (`throttled_valve`) keeps every house behind a mixing valve out of room control. Lifted on main's readings it costs 19 more than today in the small-emitter and the sunny house, in every weather. Main reads four things wrong for zone groups. With them put right, and each plan also starting from the last plan's ceilings, all five cells are on average cheaper than today (by 0.3 to 18). But 2 single weathers of 45 stay above the floor: one in the sunny room (+0.6), one in the equal rooms (+4.8). No house may be worse off, so the readings and the shadow land and the gate's commit waits for those two. No second learner.

## Owners

| fact | owner | today, for zone groups | here |
|---|---|---|---|
| the valve's curve | `ValveCurveShift` (`valve_store.py`) | `observe_valve_shift` returns 0 when `nzone_active`; the curve moves with the learned emitters though nobody touched the valve | read off the outlet, as in other houses |
| the outlet's sensor against the tank's | `ValveCurveShift.observe`, built by the hotfix `handoff-wip/r13-outlet-offset` | none: a sensor 2 K low makes an open valve look like a regulating one | the same function serves groups; the learner's sample takes its corrected outlet |
| how open a thermostat is | `openings` (`room_alloc.py`, room law) | `_open_parts` (`emitter_learning.py`): 1, or 0.1 | the sample carries the opening |
| the sun in a room | `_free_heat` (`zone_physics.py`) | not in the learner's day balance | the sample carries the same figure |
| may a valve house be controlled | E8, in the room law's C10 | the option alone | `valve_evidence`, rule 1 |

## Rules

1. **The gate.** `valve_evidence(p, learner, shift) -> str | None` in `valve_store.py` replaces the option check in E8. The first that fails is the reason shown:
   - mode `manual`, `buffer_is_store` with the tank's temperature mapped, every circuit behind the valve, no second source, no combi store: else `throttled_valve`. Each other kind is opened by its own rows of the proof, never by argument.
   - the valve has been seen open and seen regulating under these bindings: else `valve_unread` (new). Stored as E3 and E7 are.
   - the learner stands on the house's own heat (`_plan_stay_reason` and `reason` empty): else the learner's reason.

   The split between rooms needs no gate of its own: E3 admits only a `separable` room, and that is when the learner takes its days.
2. **Openings.** `nzone_valve_delivery(..., openings=None)` multiplies each circuit's `ua` by its opening; what a closed room leaves stays in the tank. None: today's path, bit for bit. `nzone_substeps` counts the thermostat's slope, or a light room swings.
3. **The curve.** `observe_valve_shift` serves groups, on all their measured rooms, with main's rules for when a sample counts and how long it holds. Groups use the shift whatever the rooms' temperature: a hand-set valve does not know them, and main's limit to rooms under target only says which learner owns a sample (`valve_sample_owner`).
4. **The outlet's sensor: one rule, one function, the hotfix's.** A regulating valve's outlet moves somewhere between not at all and as the drawn curve does, both moments drawn with the same slope. Once the tank has moved 2 K past that range, an outlet nearer the tank's move than the range was an open valve's. Water never leaves warmer than the tank, so the smallest gap seen while open is the offset between the sensors. Never seen open: no offset, no shift, gate shut. If the hotfix lands another form or name, groups take that one.
5. **The thermostat and the sun.** The sample's `thermostat_open` is the room law's opening where temperature and setpoint are read; the 0.1 threshold moves to the place that builds the sample. `_DayWindow.accumulate` adds the sun that fell in the room.
6. **Who gets it.** Only a house where control is chosen for a room; every other is as today, bit for bit. Until the first write the corrected readings feed a copy of the learner that only the shadow reads, so C13 holds. The first write makes the copy the house's one learner.

No constant is added: the band is the room law's, the 2 K and the hour are main's.

## The proof

`spike/valve_houses.py`, tabulated by `spike/final.py`: a plan every 30 minutes, ten days of today's code first, then two days; nine weathers (the spike's own day and the eight of `recut-valve.txt`). One number a row: bill, comfort and the stores' end heat. The floor is today's code with the tank 0.05 K warmer and colder, the larger move, per weather (0.02 to 3.1). A cell is clear when no weather is above it.

| cell | today | gate lifted on main's readings, 6 or 7 weathers | the rules, 9 weathers | weathers above the floor |
|---|---|---|---|---|
| one small emitter, open, emitters -15 % | 881 | **+19.2** (1.6), all worse | -17.8 (3.9); gate shut in 2 | none |
| sun in one room, 1 K over, emitters -15 % | 123 | **+18.9** (1.5), all worse | -5.1 (1.4) | **1: +0.6** |
| one small emitter, at wanted, leaky and light | 1207 | +2.4 (7.9), 2 of 7 worse | -0.3 (0.2); gate shut in 4 | none |
| equal rooms, at wanted, leaky and light | 367 | -1.7 (2.2), 2 of 7 | -13.6 (5.7) | **1: +4.8** |
| one room at 17, at wanted, leaky and light | 246 | **+11.0** (6.3), 3 of 6 | -12.5 (2.9) | none |

Mean rise over today (standard error). Without the last plan's ceilings as a start the sunny cell rises 5.8, in 7 weathers of 7.

**Comfort.** Time under a room's minimum (1.5 K under wanted) grows in the equal rooms' one bad weather, 1.69 to 1.92 Kh, and by 0.02 to 0.05 Kh of 23 to 29 in five weathers of the small-emitter cells. The coldest moment is up to 0.15 K colder in the room at 17, above its minimum. My first rule asked for no colder room at all: only the sunny cell meets that.

**What the learner reads**, over the truth: 0.60 to 1.43 on main's readings; 0.99 to 1.05 with the rules where the valve was seen open (39 runs of 45), 0.94 to 1.29 where not. Running the law in those costs up to 28 more: the reason for `valve_unread`.

**The outlet 2 K low**: the offset is found in 37 runs of 45, none in 8, never a wrong one; 2 K high: 6 of 6. Two earlier forms of rule 4 found 13.8 and 8.4 K once each (`spike/out/probe-m2-*.txt`).

**The two weathers left.** Sunny room: with main's limit on the shift two weathers stood at +2.9 and +2.8 and the law gained nothing over today's plan on the same readings (+1.0); without it the law gains 1.8 (0.6) there, and the other four cells do not move. Equal rooms: the house is 15 % lighter than its options say, and nothing here learns that.

**Open, not measured**: a nameplate 2.8 to 12 times too strong, and the start R13-EMITTER-KNOWN gives; a plant whose thermostats have another band, or a head 1 K off the sensor; noise, lag and standing water at the outlet; a true slope steeper than the learned; the product's loss learner (the spike's is used); tanks other than 500 l; other valve modes; the other rows of the 84; a shadow copy that learns while main's readings plan (here the ten days were planned on the corrected ones).

## What a house gets

| | the house | shown |
|---|---|---|
| now, and as long as a weather of any cell is above the floor | today's plan, for every house behind a valve: no measured fact tells a house that it is the one that loses. The shadow runs | `throttled_valve` |
| two tanks, wood, a slab before the valve, a second source, a combi store, a tank under 100 l, smart_read, smart_write, a bare lowered valve | the same, also after the gate opens | `throttled_valve`, with the part that is the cause |
| no outlet or tank sensor; no heat meter and a pump that never rests | the same; the card names what is missing | rule 1's reason |
| the valve never seen open, or not yet | the same | `valve_unread` |
| thermostats that never close | the same: E3 | `always_calling` |
| evidence lost under control | C11 writes the found setpoints back, then the same | rule 1's reason |
| no switch, no room sensor, Off, cooling, hot water | as the room law | its reasons |

## Answers to the live review

1. Today's plan changes in homes without control: **taken**, rule 6 (the readings alone move it by -6.6 to +0.3 on a cell's mean, +10.2 at worst).
2. Start from today's plan in the sunny cell: **refused**. The loss does sit in the first plan (+11.1, 9 weathers of 9), but the law already starts from the found setpoints; the last plan's ceilings take 13.3 of it away.
3. Report per weather: **taken**; it is why the gate stays shut.
4. The null was a gift of heat: **taken**, both signs.
5. Learned or given: **taken in part**. Half the sun unseen: +3.5, -11.2, -1.9 against +2.9, -10.5, -2.0. One emitter off by -40 or +50 %, weather 0, before rule 4: -50, -12, -35, and +0.9 where thermostats stay open and the split is not learned. The rest is open above.
6. The base moves: **taken**, first commit.
7. Owner and file of the curve: **taken**, rule 4 and the last section. Main drops the shift while any room is over target; groups do not, rule 3.
8. What stands in E8's place: **taken**, rule 1 and the table. The small-emitter cell with open thermostats is a house E3 keeps out; it proves the readings, not an admission.
9. Days 1 to 10: no control before 7 shadow days (E7). With seven days of history the rises are the same within 1.3.

## Refused

- **A learner for one `valve_ua`** from the tank's energy: a second owner, blind to rooms. R13-VALVE-UA-LEARN is struck.
- **Main's bound for "known" (0.30) as the gate**: three of four rooms stand at 0.57 to 0.68 while right within 1 %.
- **A gate on sunny rooms**: a branch for one row that failed. **Commands that may fall at every plan** (C4 off): changes the sunny cell by 1 to 2.
- **A curve reading that stands until the next**: worse in two cells.

## Tests, each red on main first

1. Groups behind a manual valve, outlet 4 K over the curve: the shift reads 4 (today 0), and the plan uses it with one room over target.
2. The outlet 2 K low and 2 K high, the learned slope twice the true one, a slope relearned between two readings: the offset is right or none.
3. A room held at 17 for ten days, and a sunny room: strength right within 5 % (today 40 % low, 17 % high).
4. A closed room's heat is left in the tank, energy balanced; None gives today's floats.
5. `valve_evidence`: one row a reason, and a restart.
6. Null control: every pair of `tools/audit/enumerate.py d12-cells --pairs` behind a valve, no room chosen, and a chosen room before its first write: main's plan bit for bit.
7. The proof over all 84 valve rows of `loop-2h.txt`, nine weathers, per weather. Mutation targets: the threshold, the sun's sign, the `nzone_active` return, each line of `valve_evidence`.

## What a home sees on updating

Nothing in the plan. A home that has chosen a room reads which reason applies.

## Order of commits

The proof re-run on the merged base, the two weathers first; openings in the delivery; the sample's opening and sun; shift and offset for groups; the shadow's copy; closures and budgets. Last, and only when no weather of any cell is above the floor, `valve_evidence` with its texts in every language.

## Needs from the groups beside it

- R13-NZONE-ROOM-LAW: every plan also starts from the standing ceilings (part 1, points 5 and 7); `openings` callable outside the solver; E8 as a call.
- `valve_store.py`, in this order: the outlet hotfix, R13-EMITTER-KNOWN (part 6), R13-SEAM-LEARN-EVIDENCE, this group. The roster's line for that file lacks this group.
- R13-SENSOR-PLACEMENT: its verdict on a room's sensor freezes these readings as it does the learner.

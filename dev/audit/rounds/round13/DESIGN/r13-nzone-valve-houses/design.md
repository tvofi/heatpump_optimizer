# R13-NZONE-VALVE-HOUSES: the room law behind a mixing valve

Measured on main `33fe6194ce6a07596ec3d4f69a6a3cf71daa6a65`, with the plant, weathers and law of the room law's approved design (`50a19362678f`) and the product's own `EmitterLearner` and `ValveCurveShift` in the loop. No predecessor is merged.

**In short. The gate does not open yet.** E8 (`throttled_valve`) keeps every house behind a mixing valve out of room control. Lifted on main's readings it costs 19 more than today in the small-emitter and the sunny house, in every weather. Main reads the valve's curve, the outlet's sensor and the thermostats wrong for zone groups. With them put right, and each plan also starting from the last plan's ceilings, all five cells are on average cheaper than today (by 0.3 to 18). But 1 weather of 45 stays above the floor, in the equal rooms (+4.8). No house may be worse off, so the readings and the shadow land and the gate's commit waits. No second learner.

## Owners

| fact | owner | today, for zone groups | here |
|---|---|---|---|
| the valve's curve | `ValveCurveShift` (`valve_store.py`) | `observe_valve_shift` returns 0 when `nzone_active`; the curve moves with the learned emitters though nobody touched the valve | read off the outlet, as in other houses |
| the outlet's sensor against the tank's | `ValveCurveShift.observe`, built by the hotfix `handoff-wip/r13-outlet-offset` | none: a sensor 2 K low makes an open valve look like a regulating one | the same function serves groups; the learner's sample takes its corrected outlet |
| how open a thermostat is | `openings` (`room_alloc.py`, room law) | `_open_parts` (`emitter_learning.py`): 1, or 0.1 | the sample carries the opening |
| may a valve house be controlled | E8, in the room law's C10 | the option alone | `valve_evidence`, rule 1 |

## Rules

1. **The gate.** `valve_evidence(p, learner, shift) -> str | None` stands beside E1 to E7 in `room_alloc.py` (`emitter_learning.py` imports `valve_store.py`) and replaces E8's option check. The first that fails is the reason shown:
   - mode `manual`, `buffer_is_store` with the tank's temperature mapped, every circuit behind the valve, no second source, no combi store: else `throttled_valve`. Each other kind is opened by its own rows of the proof, never by argument.
   - the valve has been seen open and seen regulating under these bindings: else `valve_unread` (new). Stored as E3 and E7 are.
   - the learner stands on the house's own heat: `_plan_stay_reason` empty, `states_disagree` false, E7's seven days counted. Stored figures, never `reason`: that is a word per sample and asks 0.30 of every room, which no house here reaches.

   A room enters only with days of its own in the learner. Rooms that call alike, or never stop, have none: E3.
2. **Openings.** `nzone_valve_delivery(..., openings=None)` multiplies each circuit's `ua` by its opening; what a closed room leaves stays in the tank. None: today's path, bit for bit. `nzone_substeps` counts the thermostat's slope, or a light room swings.
3. **The curve.** `observe_valve_shift` serves groups, on all their measured rooms, with main's rules for when a sample counts and how long it holds. Groups use the shift whatever the rooms' temperature: a hand-set valve does not know them, and main's limit to rooms under target only says which learner owns a sample (`valve_sample_owner`).
4. **The outlet's sensor: one rule, one function, the hotfix's.** A regulating valve's outlet moves somewhere between not at all and as the drawn curve does, both moments drawn with the same slope. Once the tank has moved 2 K past that range, an outlet nearer the tank's move than the range was an open valve's. Water never leaves warmer than the tank, so the smallest gap seen while open is the offset between the sensors. Never seen open: no offset, no shift, gate shut. If the hotfix lands another form or name, groups take that one.
5. **The thermostat.** The sample's `thermostat_open` is the room law's opening where the device throttles; where it reports on or off (`hvac_action`) the measured share stays. The 0.1 threshold moves to the place that builds the sample.
6. **Who gets it.** Only a house where control is chosen for a room; every other is as today, bit for bit. Until the first write the readings feed a copy of the learner that starts empty and that only the shadow reads, so C13 holds. The first write makes the copy the house's one learner.

No constant is added: the band and the seven days are the room law's, the 2 K and the hour main's.

## The proof

`spike/valve_houses.py`, tabulated by `spike/final.py`: a plan every 30 minutes, ten days of today's code first, then two days; nine weathers (the spike's own day and the eight of `recut-valve.txt`). One number a row: bill, comfort and the stores' end heat. The floor is today's code with the tank 0.05 K warmer and colder, the larger move, per weather (0.02 to 3.1). A cell is clear when no weather is above it.

| cell | today | gate lifted on main's readings, 6 or 7 weathers | the rules, 9 weathers | weathers above the floor |
|---|---|---|---|---|
| one small emitter, open, emitters -15 % | 881 | **+19.2** (1.6), all worse | -17.8 (3.9); gate shut in 2 | none |
| sun in one room, 1 K over, emitters -15 % | 123 | **+18.9** (1.5), all worse | -5.9 (1.4); gate shut in 1 | none |
| one small emitter, at wanted, leaky and light | 1207 | +2.4 (7.9), 2 of 7 worse | -0.3 (0.2); gate shut in 4 | none |
| equal rooms, at wanted, leaky and light | 367 | -1.7 (2.2), 2 of 7 | -13.6 (5.7) | **1: +4.8** |
| one room at 17, at wanted, leaky and light | 246 | **+11.0** (6.3), 3 of 6 | -12.5 (2.9) | none |

Mean rise over today (standard error). Without the last plan's ceilings as a start the sunny cell rises 5.8, in 7 weathers of 7.

**What the proof does not show.** In all five cells only the first room gives the learner days; the other three call alike (`out/days-per-room.txt`). E3 would let in that room alone, and none in the house whose thermostats stay open. The runs control all four rooms, on a split that is right because every emitter is off alike. Rows that control only the admitted rooms are owed before the gate opens.

**Comfort.** Time under a room's minimum (1.5 K under wanted) grows in the equal rooms' one bad weather, 1.69 to 1.92 Kh, and by 0.02 to 0.05 Kh of 23 to 29 in five weathers of the small-emitter cells. The coldest moment is up to 0.15 K colder in the room at 17, above its minimum. My first rule asked for no colder room at all: only the sunny cell meets that.

**What the learner reads**, over the truth: 0.60 to 1.43 on main's readings; 0.99 to 1.05 with the rules where the valve was seen open (1.16 to 1.20 in the sunny room, whose sun is left out), 0.94 to 1.29 where not. Running the law in those costs up to 28 more: the reason for `valve_unread`.

**The outlet 2 K low**: the offset is found in 37 runs of 45, none in 8, never a wrong one; 2 K high: 6 of 6. Two earlier forms of rule 4 found 13.8 and 8.4 K once each. **The real valve 3 K off its curve**, weather 0: 3 K under, sunny gate shut, equal rooms +2.8, room at 17 gate shut, small emitter open gate shut; 3 K over, sunny -8.2, equal rooms +4.7, room at 17 -39.9, small emitter open -72.2.

**The equal rooms' bad weather**: the house is 15 % lighter than its options say, and nothing here learns that.

**Open, not measured**: a nameplate 2.8 to 12 times too strong, and the start R13-EMITTER-KNOWN gives; thermostats of another band, on/off devices, a head 1 K off the sensor; noise, lag and standing water at the outlet; a true slope steeper than the learned; the product's loss learner (the spike's is used), and a loss figure inherited from main's readings; tanks other than 500 l; other valve modes; the other rows of the 84; a copy that learns while main's readings plan (here the corrected ones planned).

## What a house gets

| the house | what it gets | shown |
|---|---|---|
| any behind a valve, now and as long as a weather of any cell is above the floor | today's plan: no measured fact tells a house that it is the one that loses. The shadow runs | `throttled_valve` |
| two tanks, wood, a slab before the valve, a second source, a combi store, a tank under 100 l, smart_read, smart_write, a bare lowered valve | the same, also after the gate opens | `throttled_valve`, with the part that is the cause |
| no outlet or tank sensor; no heat meter and a pump that never rests | the same; the card names what is missing | rule 1's reason |
| the valve never seen open, or not yet | the same | `valve_unread` |
| rooms that call alike, or never stop | the same for those rooms | E3's reason |
| evidence lost under control | C11 writes the found setpoints back, then the same | rule 1's reason |
| no switch, no room sensor, Off, cooling, hot water | as the room law | its reasons |

## Answers to the live review (its second version)

1. Rule 1 never opens: **taken**, stored figures instead of `reason`.
2. The home that updates: **taken**. A month on main's readings costs +38 in the reviewer's run, so the copy starts empty. From empty, seven days give the same rises as ten, within 1.3.
3. The split: **taken**, above; the failing row of `split.txt` (+0.9) is a house E3 keeps out.
4. The sunny room clears on the readings: **mended** by rule 3. Against today's plan on the same readings the law was +1.0 and is -1.8 (0.6). Today's plan with the same extra start was not run.
5. The sun in the day's balance: **taken**, struck. Without it the sunny cell moves by -4.0 to +0.1 in eight weathers; in the ninth the valve is no longer seen open and the gate stays shut (the law there: +16.5).
6. On/off devices: **taken**, rule 5; their rows are owed.
7. Rule 6 against the table: **taken**, nothing reaches the live plan before the first write.
8. Colder rooms: **taken**, under Comfort; Kh per room is owed.
9. The real valve off its curve: **run**, above.
10. The builder's questions: **taken**, rule 1, tests 6 and 7.
11. The null, single weathers: **taken**. The learner's new start: the first commit.

Of its first version, starting from today's plan is **refused**: the loss does sit in the first plan (+11.1, 9 weathers of 9), but the law already starts from the found setpoints, and the last plan's ceilings take 13.3 of it away.

## Refused

- **A learner for one `valve_ua`** from the tank's energy: a second owner, blind to rooms. R13-VALVE-UA-LEARN is struck.
- **A gate on sunny rooms**: a branch for one row that failed. **Commands that may fall at every plan** (C4 off): changes the sunny cell by 1 to 2.
- **A curve reading that stands until the next**: worse in two cells.

## Tests, each red on main first

1. Groups behind a manual valve, outlet 4 K over the curve: the shift reads 4 (today 0), and the plan uses it with one room over target.
2. The outlet 2 K low and 2 K high, the learned slope twice the true one, a slope relearned between two readings: the offset is right or none.
3. A room held at 17 for ten days: strength right within 5 % (today 40 % low).
4. A closed room's heat is left in the tank, energy balanced; None gives today's floats.
5. `valve_evidence`: one row a reason, a restart, a hot-water run that must not end control.
6. Two plans in a row: the second starts from the first's ceilings.
7. In the suite one weather a cell (sunny 3, equal 0, small emitter 2 and 7, room at 17 1), about 15 s each, the harness moved to `dev/audit/harnesses/`. By hand before the gate's commit: all 84 valve rows of `loop-2h.txt`, nine weathers.
8. Null control: every pair of `tools/audit/enumerate.py d12-cells --pairs` behind a valve, no room chosen, and a chosen room before its first write: main's plan bit for bit.

Mutation targets: the threshold, the `nzone_active` return, each line of `valve_evidence`.

## On updating, and the order of commits

A home sees nothing in the plan; one that has chosen a room reads which reason applies. Commits: the proof re-run on the merged base, the equal rooms' bad weather first; openings in the delivery; the sample's opening; shift and offset for groups; the shadow's copy; closures and budgets. Last, and only when no weather of any cell is above the floor, `valve_evidence` with its texts in every language.

## Needs from the groups beside it

- R13-NZONE-ROOM-LAW: every plan also starts from the standing ceilings (part 1, points 5 and 7); `openings` callable outside the solver; E8 as a call.
- `valve_store.py`, in this order: the outlet hotfix, R13-EMITTER-KNOWN (part 6), R13-SEAM-LEARN-EVIDENCE, this group. The roster's line for that file lacks this group.
- R13-SENSOR-PLACEMENT: its verdict on a room's sensor freezes these readings as it does the learner.

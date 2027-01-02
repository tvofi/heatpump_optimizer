# R13-SENSOR-PLACEMENT: is this reading the room?

Plan `c789cdac7bd`, ADR-R13-008, size L. origin/main `33fe6194ce6a`. Measured on `d850748c0667` of `handoff-wip/r13-learn-evidence-wip` (the predecessor, not merged), designs read at `9cab63b45e1c` (learn-evidence) and `da1a06c1d66e` (message-path). Evidence in `spike/`; `prototype.patch` (4 files, +148) is not for merging. The simulated rooms have three nodes (air, surfaces, mass) and are not the product's model. Owner-reported: no finder's harness exists.

## The judgement

When the heat into a zone steps, the air of its rooms can rise within the hour by a bounded amount per W/m² of floor, whatever the house weighs or loses; the rest goes into the surfaces. A reading that jumps further follows a radiator, a pipe or warm air, not the room.

- **One step:** (reading an hour after − 2 × reading at the step + reading an hour before) / heat step, in K per W/m². It counts only in the dark, where the step is over half the zone's 72 h mean heat and the heat stood still (within a quarter of that mean) for the hour on each side. Behind a buffer tank the water spreads the steps, so the drive is the water's excess over the room at two reads an hour apart.
- **Verdict:** of the last 24 rises and the last 24 falls, at least 12 each, **two in three of both** pass **0.14** (0.21 for fan convectors, which heat only the air). It ends under 85 % of that.

## Owners

| fact | owner |
|---|---|
| is this reading the room | **new, pure** `room_trust.py`: `RoomTrust.close(seen)`, `.misplaced(entities)`, `.as_dict()`, `.load(stored)` |
| what the learners leave out | `learning_freeze.py`, `_shared`: one more reason, `swings_with_heating:<key>`, for `_ROOM_AIR_KINDS`, from a new field `Facts.misplaced` |
| what the sensor taught | the learner rows of `fabric_learning.py` (`LEARNERS` after learn-evidence): the verdict voids what a *replaced* sensor voids, no list of its own |
| is the notice up or ignored | `issues.py`: `set_issue`, and message-path's `standing(hass, entry_id)` |

Nothing else may compare a reading's swing with the heat. Nothing is deleted: no such test exists today.

**Data flow.** `thermal_learning.py`, `_close_interval` (the one place the baseline moves) gives one `Look(hours, temp_c, heat, dark, water)` for each reading the learners use: indoor (or the mean of its room list), lower floor, each zone group. Heat per m² is the zone's own: commanded split × heat, over its share of `heated_area_m2`. `coordinator.py`, `_freeze_facts` passes the verdicts on. Every learner then leaves the reading out through the question it already asks.
- `misplaced` stays out of `sensors_unsound` (learn-evidence part 1): the reading is alive, so snapshots and the drift check go on.
- **Two asks need a change:** the emitter window in `_async_learn_emitters` names only the indoor and outdoor sensors, so it must name the lower floor's too; `zone_learning.py`, `held_back` gets one more reason for a zone group. Sites: `git grep -n "_learning_frozen(\|ports.frozen(\|held_back(" -- custom_components`.
- Control goes on reading the sensor. Only learning and the notice change.

**Refusing is not enough.** The learner moves fastest in its first days, so by the verdict the wrong value is in. The verdict's start therefore voids it (`_void`, the one path there is). A weekly snapshot restored while the verdict stands is voided too; where a sensor hangs is today's fact, so a restore keeps the evidence.

**Stored:** key `room_trust` in the learners' document: entity -> the two lists, mean, hours, verdict. Additive, no version step. Absent after v12.0.0, or damaged: no evidence, learning as today until there are 12 steps each way. A sensor replaced by another starts anew. The two open hours are not stored: a restart costs at most one step.

**The notice** `sensor_swings`, one per sensor, in Repairs; urgency look, group sensors. The card's list of what is not learning shows the reason by itself. Text: *"{sensor} jumps with the heating more than a room can. It probably hangs near a radiator, a pipe or warm air, so your rooms are not as warm or cold as it says. Move it to an inner wall away from heat. Until then the program does not learn from it and uses the values you entered. This goes away by itself some days after the move."* It names no sun, window or draught: the judgement is silent for them. **Ignore** means "it hangs right": its readings teach again. Diagnostics carry the jump, the counts and the ceiling.

**It is silent**, with the reason in diagnostics, where the floor area is not entered (the default of 140 m² would make the W/m² a guess), where the optimization interval is over 62 minutes, and where there are no steps. A list of rooms is judged by its mean, as the learners read it: one bad room of five stops nothing and is not pointed out.

## Measured

40 houses a kind, 21 days, asked at every interval (`spike/final_12.txt`, `final_24.txt`; the second has looks 12 minutes off the heat's step).

| kind | warned, 12 min interval | 24 min, off step |
|---|---|---|
| **36 kinds of true room** (1440 houses): light, leaky, airing, stove, sun, each also in time with the heat, daily boost, 0.5 and 1 K sensors, cold, mild, on/off, modulating, short cycles, tank, floor, fan | **0** | **0** |
| highest true jump: radiators / fan | 0.13 / 0.174 | 0.125 / 0.162 |
| sensor adds 0.05 / 0.1 / 0.15 / 0.2 K per W/m² | 16 / 38 / 40 / 40 of 40 | 19 / 38 / 32 / 38 |
| 0.15 behind a tank, blocks / on-off | 20 / 17 | 28 / 22 |
| fan convectors, 0.2 | 39 | 26 |
| 0.15, pump modulates without blocks / short cycles / 0.2 over a heated floor | 40 / 0 / 0 | **0 / 0 / 0** |
| first verdict, median; after a move it ends, median and longest | 2 days; 0.8 and 2.1 days | 4-12 days; 2.4 and 4.7 days |

The product's learners (`spike/learners.txt`, `zones_restart.py`, `store.py`, `houses.txt`), true house loss 1.0:

| house | base | prototype |
|---|---|---|
| true room, 21 days | 0.966, 1007 folds | the same |
| sensor +0.15 K per W/m² | 1.785 | 1.0 from day 3 |
| the same, moved on day 10 | 1.145 on day 21 | 0.986, 459 folds |
| sensor +0.10 | 1.542 | **1.542: not seen** |
| two zones, upper sensor bad | not run | upper refused from day 3, lower alone not |
| 10 house kinds without a bad sensor | | the same folds and scales |
| stored, read back; v12.0.0 document; damaged; snapshot restored | | equal; empty; empty; void |

Floor area entered too small by 15 %: 0-3 of 40 houses of a kind warned falsely; by 30 %: up to 27 of 40 light houses. Architecture score: dS -1.0 for `CEILING_AIR`, which the prototype does not use yet; without that line 0.

## Refused

- *A rate limit in K per hour* (the report's own measure), *or the share of the lift that follows the heat*: a true light room and a badly placed sensor in a heavy one overlap.
- *Any two looks an hour apart, with the hour's mean heat*: a look that falls 24 minutes off the step reads true rooms at up to 0.33 (`spike/phase.txt`); steps that held read the same wherever the look falls (`held.txt`).
- *The mean of the middle half*: one true house with daily airing warned, no bad sensor more that matters (`spike/middles.txt`).
- *Refusing without the void*: the scale stays at what three days taught. *Correcting the reading*: its error is not constant.

## For the fixer

**Read again when they merge:** learn-evidence's final `_shared`, `Facts`, `_close_interval`, `LEARNERS` (its head has moved to `a6fa3a3cdc19` since the measurement); message-path's `MESSAGES` and `standing`; R13-SEAM-NOTICES' issue ids. Serial place: as in the plan's HOT-FILES.

**Failing tests first** (`tests/features_model.py`, `tests/features_surface.py`; synthetic series, quoting the owner's "a placement warning when there is unnatural swings"): (1) a sensor of +0.2 in a light room gives a verdict, one notice, and refusals at every room learner, emitter window and zone group; (2) the void, and after a restored snapshot; (3) the move ends all of it; (4) Ignore lets it learn. **Nulls:** each kind in the table, no floor area, 90-minute interval, restart between two looks, a v12.0.0 document.
**Mutation targets:** the darkness, stillness and size guards, `min` over the two directions, the 85 %, `LEAST`, the void's "began" and the restore.
**Goldens:** none should move; a fixture that does is a finding. Also owed: six languages and the new module's closure.
**Not run, to be measured:** full suites, `tests/structure.py`, stress, a slow machine (the cost is a few sums an interval), houses with zone groups, hot-water days and thermostat valves in the rig, cooling, flat prices, and the void of the emitter's and the zone ratios' records.

## Attack on this note

1. **It misses cases that do harm.** In the rig, whose room has no fast rise of its own, +0.10 teaches 54 % too much loss unseen. Houses whose pump modulates or short-cycles without blocks, or with a heated floor, get no verdict. Lowering the ceiling buys those with false warnings in true light houses. The owner's reported swing may itself fall under the ceiling: the report gives no W/m², and a heated room can do much of it.
2. The ceiling rests on simulated rooms and one standard's figure (15.5 W/m²K), on no measured house.
3. A wrong floor area or split scales the jump directly. That is why it must be entered, and why Ignore must end the refusal.
4. A second owner: none found. The drift check judges the model, not a sensor.
5. The void by learner rows is read, not run: the prototype voids the house loss alone. Repairs' ignored state is read from message-path's design, not run.

## Questions for the owner

1. **When the warning comes, should what that sensor taught be dropped?** Recommended: yes. The plan returns to the entered values at once; otherwise it heats for a wrong house for weeks after the move.
2. **Strict or eager?** Recommended: strict, as measured: no true house warned, mild cases missed. Eager would warn some people with light houses about a sensor that hangs right.
3. **Should Ignore let the program learn from the sensor again?** Recommended: yes. Otherwise a wrong warning stops learning for good.

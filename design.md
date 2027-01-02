# R13-SENSOR-PLACEMENT: is this reading the room?

Second round, after the review `3bb280295936` of `145b8381b587`. Plan `c789cdac7bd`, ADR-R13-008, size L. origin/main `33fe6194ce6a`. Measured on `d850748c0667` of `handoff-wip/r13-learn-evidence-wip` (the predecessor, not merged; its code read again at `fe63815685d7`); designs read at `9cab63b45e1c` (learn-evidence) and `da1a06c1d66e` (message-path). Evidence in `spike/`; `prototype.patch` is not for merging and holds the judgement, the refusal and the old void of the house loss. The set-aside of part 2 is run in `spike/aside.py` alone. Simulated rooms: three nodes (air, surfaces, mass), not the product's model. Owner-reported: no finder's harness exists. **[R]** marks the reviewer's figure, from houses of their own.

## 1. The judgement

When the heat into a zone steps, the air of its rooms can rise within the hour by a bounded amount per W/m² of floor: about 0.134 K for an evenly heated house of 50 kJ/m²K, so 0.14 holds down to about 45 [R]. A reading that jumps further follows a radiator, a pipe or warm air, or hangs in a room that gets far more heat than the rest.

- **One step:** (reading an hour after − 2 × reading at the step + reading an hour before) / heat step. It counts in the dark, where the step is over half the zone's 72 h mean heat and the heat stood still, within a quarter of that mean, for the hour on each side. Behind a buffer tank the drive is the water's excess over the room, two reads an hour apart.
- **The hour holds at least two intervals** (optimization interval up to 31 minutes; the default is 30). With one, "stood still" compares a value with itself: 114 of 640 true houses warned at 60 minutes [R]. Longer: silent, with its reason.
- **Verdict:** of the last 24 rises and 24 falls, at least 12 each, **two in three of both** pass the ceiling. It ends under 85 % of it. **0.21 K per W/m², and 0.14 only where the zone's emitter kinds are known to be radiators or floor alone.** Setup's own choice reads "Radiators or fan coils", so it does not tell.
- A stale or unread value gives no look, so a stuck sensor cannot end a verdict.

**The heat is the zone's own:** the house's space heat (`_commanded_split` takes the hot water out) × the floor's part from `emitters.py`, `heat_shares`, over the floor's part of `heated_area_m2`; a zone group by its own shares. That part is a setting: entered 0.4 and truly 0.6, 5 of 40 good houses are warned, truly 0.7 23 to 26 [R]. So a floor is judged only where both floors' emitters and the upper floor's part of the area are answered; else it is silent, and the one-floor house is not touched by this.

**The floor area:** both ways of setting up store 140 m² when nobody types one. A stored 140 therefore counts as not entered: silent, and the reason says "enter the floor area". A house of truly 140 m² stays unjudged until it enters 135 or 145.

## 2. What the sensor taught is set aside, not thrown away

Refusing alone is not enough: the learner moves fastest in its first days, so the wrong value is in by the verdict. But a false verdict stands a median of 94 to 98 days of a 120-day winter [R]. So:

1. **First beginning.** The `room_trust` record takes a copy (`aside`) of every row that `LEARNERS` in `fabric_learning.py` names for this sensor, with the loss scale's sample count. Then the live document goes through the product's own path for a replaced sensor, `coordinator.py`, `_apply_learner_payloads`, with this sensor's stored id changed. That path leaves five rows, which the same step must start again: `vent_cusum`, and in the accuracy store `lead_sigma`, `lead_counts`, `lead_pending`, `drift_days` (loaded without `ROOM_BAND_KEYS`, as the loader does at a swap). `_void` is not used.
2. **A later beginning** empties the rows again and never overwrites `aside`.
3. **Ignore** puts `aside` back by the same path, ends the refusal, and the record remembers it until the sensor is *replaced* (another entity id). No notice and no refusal for that sensor after that.
4. **The verdict ends by itself** (the sensor was moved, or the verdict was wrong: nobody can tell): the rows learn on from the entered values. `aside` stays, and Ignore at a later warning still brings it back.
5. **Weekly copies** taken while a verdict stands carry `aside` in place of the emptied rows, so eight weeks do not empty the ring. Restored while it stands, those rows are set aside again; evidence, verdict and Ignore are today's and no copy changes them.

Run (`spike/aside.txt`, every row of the indoor sensor planted that the rig can hold): after the verdict house loss, count, `vent_cusum`, gains profile, solar aperture, curve correction, `lead_sigma` and `lead_counts` start again and no other key moves; a second beginning leaves `aside` as it was; after Ignore all are as before, and what other learners learned meanwhile stays. One exception is the product's own rule: the curve correction loads only where the program sets the supply, which the rig does not. **Not proven:** both emitter rows, `lead_pending` and `drift_days` (empty in the rig), rule 5, and 60 days between.

The day after the drop the plan stands on the entered loss. Where the truth is 1.35 times that, a day at −10 °C leaves the room at 18.6 instead of 20.4 °C; 0.7 times, 23.9 instead of 22.2 [R]. The curve correction goes in the same cycle, so the set-point moves then. That is the price of a true warning, and why Ignore must undo a false one.

## Owners

| fact | owner |
|---|---|
| is this reading the room; `aside`; ignored | **new, pure** `room_trust.py`: `close(seen)`, `misplaced(entities)`, `as_dict()`, `load(stored)`, `trust(entity)` |
| which rows a sensor taught | `LEARNERS`; no second list |
| what the learners leave out | `learning_freeze.py`, `_shared`: one reason more, `swings_with_heating:<key>`, for `_ROOM_AIR_KINDS`, from a new field `Facts.misplaced` |
| is the notice ignored | Home Assistant's repairs registry, the notice's own row (`dismissed_version`), read in `issues.py`. Not message-path's `standing`: that is not built, and its `up_now` leaves ignored notices out |

Nothing else may compare a reading's swing with the heat. No such test exists today, so nothing is deleted.

**Flow.** `_close_interval` in `thermal_learning.py` gives one look for each reading the learners use: indoor (or the mean of its room list), lower floor, each zone group. `_freeze_facts` in `coordinator.py` passes the verdicts on; every learner leaves the reading out through the question it already asks. The coordinator, which owns both stores, does part 2. Two asks change: the emitter window in `_async_learn_emitters` must name the lower floor's sensor too, and `held_back` in `zone_learning.py` gets one reason more. Sites: `git grep -n "_learning_frozen(\|ports.frozen(\|held_back(" -- custom_components`. `misplaced` stays out of `sensors_unsound`: weekly copies go on; the drift check gets no samples while it stands.

**Stored:** key `room_trust` in the learners' document: entity -> rises, falls, mean, hours, verdict, `aside`, ignored. Additive. Absent after v12.0.0, or damaged: no evidence, learning as today. Another entity starts anew. A restart costs at most one step.

**The notice** `sensor_swings`, one per sensor, urgency look, group sensors: *"{sensor} jumps with the heating more than a room usually does. It may hang near a radiator, a pipe or warm air, or its room may get much more heat than the others. If it hangs near heat, move it to an inner wall: this goes away by itself some days or weeks later. Until then the program does not learn from it and uses the values you entered. If it hangs right, choose Ignore: the program takes back what it had learned and goes on."* The card needs its own sentence for this reason; today it would say "Paused until its inputs are usable again." Diagnostics and docs tell "not judged, because ..." from "judged, no swing found"; neither says that the sensor hangs right.

## Measured

40 houses a kind, 21 days, asked at every interval (`spike/final_12.txt`, `final_24.txt`, the second 12 minutes off the heat's step). "Adds" is a share of the emitter's excess; 0.05 / 0.1 / 0.15 / 0.2 are .022 / .045 / .092 / .104 K per W/m² in the median [R].

| kind | 12 min | 24 min, off step | 30 min, the default [R] | 60 min |
|---|---|---|---|---|
| true houses warned | 0 of 1440 (169 or more not judged) | 0 of 1440 (248 not judged) | 0 of 800 | silent (`final_60.txt`) |
| highest true jump, radiators / fan | 0.13 / 0.174 | 0.125 / 0.162 | .122 / .118 | |
| sensor adds 0.05 / 0.1 / 0.15 / 0.2, kind known | 16 / 38 / 40 / 40 | 19 / 38 / 32 / 38 | in true units .04 / .06 / .1 / .15: 24 / 31 / 38 / 36 | silent |
| the same, **kind not entered** (0.21, `ceiling21.txt`) | not run | **1 / 7 / 22 / 34** | not run | |
| true fan houses, kind not entered | | 0 of 80 | 0 of 80 | |
| 0.15 behind a tank, blocks / on-off | 20 / 17 | 28 / 22 | not run | |
| pump modulates without blocks / short cycles / heated floor | 40 / 0 / 0 | 0 / 0 / 0 | not run | |
| first verdict, median | 2 days | 4 to 12 | 11 to 14 | |
| the sensor's room gets 1.3 / 1.6 / 2 times the mean heat | | | 0 / 2 / **25** warned, its reading true | |

The product's learners in the finder's rig (`spike/learners.txt`, `zones_shares.txt`, `store.txt`, `houses.txt`), true loss 1.0, 21 days:

| house | base | prototype |
|---|---|---|
| true room | 0.966, 1007 folds | the same |
| sensor +15 K at full heat (0.15 K per W/m²) | 1.785 | 1.0 from day 3 |
| the same, moved on day 10 | 1.145 | 0.986 |
| sensor +10 K | 1.542 | **1.542, not seen** |
| two floors with `heat_shares`, upper sensor +10 / +15 K / good | not run | jump .142 / .201 / .022; verdict day 3 / day 3 / none; the lower floor is not refused |
| 10 house kinds without a bad sensor | | the same folds and scales |

Eight kinds of house with a good sensor and six whole-cycle scenarios are equal with and without the prototype, all stored documents included [R]. Floor area entered **too large** by 15 %: 0 to 3 of 40 good houses of a kind warned, by 30 % up to 27; too small hides a bad sensor. Architecture score: 0 once `CEILING_AIR` is used; to be taken again with part 2.

## Setup matrix

| setup | what the judgement does | null |
|---|---|---|
| no buffer / buffer | heat / the water's excess: valve outlet, else house supply, else tank | 0 warned each; about half the bad ones found behind a tank |
| stove, wood, immersion heater | no look while the product knows of it; an unseen stove hits one direction or some steps | 0 of 160 |
| mixing valve that throttles | needs the outlet's water; with no outlet or supply sensor: silent | not run |
| hot water on / off; diverter valve | a charge is heat the house does not get: a fall for the house, and still heat afterwards, or no step | `no_hot_water` equal; days with charges not run |
| power or heat reading present / absent | heat known / unknown: silent | `no_power` equal |
| outdoor sensor absent | only matters for the COP where no heat is metered: then silent | not run |
| solar reading absent | dark is the sun under the horizon, never "no figure" | not run |
| lower floor sensor absent | indoor alone is judged, if part 1's answers are there | two floors, lower dead: equal |
| room list | its mean is judged, as learned; one bad room of five is neither stopped nor named | not run |
| zone groups | each by its shares | not run |
| program sets the supply / not | the curve correction is set aside too / is not in use | read, not run |
| interval over 31 min, area 140, kind unknown | silent, silent, 0.21 | `final_60.txt`; not run; above |
| cooling, flat prices | no heat steps: silent | not run |

## Refused

- *A limit in K per hour, or the share of the lift that follows the heat*: a true light room and a bad sensor in a heavy one overlap.
- *Any two looks an hour apart with the hour's mean heat*: off the step, true rooms read up to 0.33 (`spike/phase.txt`, `held.txt`).
- *The mean of the middle half*: one true house with daily airing warned (`spike/middles.txt`).
- *Refusing without setting aside*: the scale stays at what three days taught. *Dropping for good*: a wrong warning costs a winter.
- *0.14 where the kind is unknown*: 13 of 16 judged fan houses warned [R].

## For the fixer

**Read again when merged:** learn-evidence's `_shared`, `Facts`, `_close_interval`, `LEARNERS`, `_apply_learner_payloads`; message-path's `MESSAGES`; R13-SEAM-NOTICES' issue ids. Serial place: the plan's HOT-FILES.
**Failing tests first** (`tests/features_model.py`, `tests/features_surface.py`): (1) a bad sensor in a light room: verdict, one notice, a refusal at every room learner, emitter window and zone group; (2) all 11 rows planted, verdict, all 11 read at their start; (3) verdict, 60 days, Ignore, each row as before; (4) a second beginning changes nothing in `aside`; (5) Ignore holds over the notice's end, a restart and a restored copy, and ends with another entity; (6) a move ends the verdict, a stuck reading does not; (7) two floors on `heat_shares`. **Nulls:** stored 140; 45, 60 and 90 minutes; kind not entered; every matrix row marked not run; a v12.0.0 document.
**Mutation targets:** darkness, stillness, size and two-interval guards, `min` over the directions, 85 %, `LEAST`, "first beginning only", Ignore. **Goldens:** none should move. Six languages and the new module's closure are owed.
**Not run:** full suites, `tests/structure.py`, stress, a slow machine, and all marked above.

## Attack on this note

1. **It misses cases that do harm.** +10 K at full heat teaches 54 % too much loss unseen. Pumps without heat steps and heated floors get no verdict, and with the emitter kind not entered a bad sensor must be about half again as bad to be seen. A missed sensor learns as today, no worse. The owner's reported swing may itself fall under the ceiling.
2. **A false verdict that ends by itself** leaves the house to learn anew until Ignore at a later warning. Near the ceiling a verdict comes and goes, up to 16 times in a winter [R]; no longer hold is proposed, as none was measured.
3. The ceiling rests on simulated rooms and one standard's figure (15.5 W/m²K), on no measured house.
4. A floor's share and the floor area are settings; wrong by half they warn good houses, and only Ignore ends that.

## The owner's answers, as given in his place

Drop what the sensor taught: yes, as part 2 bounds it. Strict rather than eager: yes. Ignore lets the program learn from the sensor again: yes. No question is open.

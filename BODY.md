When a plan step changed between rooms and hot water, the compressor could keep the frequency of the step before. The optimizer writes the pump's operating mode at each such step, and the frequency write then read that mode, as it stood at the last cycle, as a limit of the pump: a hot-water step after a heating step asked for 0 kW, so nothing was sent, and a step with both duties asked for its room share alone.

The frequency write, its published recommendation and its watchdog now read the plan's split from `PumpSignals.plan_split`, which a mode the optimizer wrote does not cut. A mode it did not write (cooling, or any mode while Control is off) still blocks as before.

The pump is not always in the duty of the plan's step. A minimum leg, a held disinfection, a power sweep that stands down for a cold tank, and a restart inside a leg the actual-duty sensor shows keep it in the other duty, and the step's frequency would then run a duty it was not planned for. `pump_arbiter.barred` asks the arbiter which duty a pass at this instant serves and compares it with what the action books. While the two differ nothing is sent or shown, as in v12.0.0. What ends that is the end of the leg, the hold or the stand-down: a withheld write counts as owed, the minute tick repeats it, and the step's frequency goes out in the minute the step's duty begins. Through a power sweep the tick writes nothing, so there the next cycle sends it.

The learners stay on the mode read, whoever wrote it. Putting them on the plan's split too changes what they store, so it is not done. The zero forecast they get at a change of duty is D15-s3-05 (#5346) and stays open.

**For somebody who updates.** With frequency control and a mode select under Control, the compressor gets the frequency planned for a new step as soon as the pump is in that step's duty; before, it could keep the previous step's frequency until the next cycle, half an hour at the default setting. With frequency on observe, the published recommendation changes in the same cases.

Closes #5209

**Cause.** `_commanded_split` cut the plan by `signals.mode` and `mode_observed` and never asked `mode_owned`, which came with the duty arbiter and was read by `space_blocked` and `dhw_blocked` only.
**Since.** v6.6.12, the first release holding the duty arbiter.
**Process state: (d).** The cut was sound while only a person changed the mode; the arbiter changed that, and the readers of the mode were not listed again.
**Cost test.** Countermeasure: four checks in `tests/features_actuation.py`, a few seconds per run: one drives the write, the view and the watchdog through six duty changes, three drive kept duties, their null control and the edges of the rule. The defect sends the compressor the wrong frequency for up to one cycle, and duty changes come several times a day, so the checks cost less. A census of all mode readers is refused: the remaining readers are the learners', which #5346 owns, and the disinfection switch's guard, which still asks the last cycle's mode: D16-s2-04 (#5210), group R13-SEAM-STEP-PASS.

## Head

6b117bc4d6bab2d1e49d14c79e00610ed807afd7, base origin/main 33fe6194ce6a07596ec3d4f69a6a3cf71daa6a65.

## Mutation proof

The repair of the kept duty taken apart by hand, 17 mutants (the rule out of `served_kw`, each of its conditions, each copy it reads on, the retry, a step that serves both duties let through again): each turns at least one of the three kept-duty checks red. With the product of 0d53f2b9b139 two of the three are red and their null control is green.

The three frequency readers put back on `_commanded_split()`, at 0d53f2b9b139: `tests/features_actuation.py` prints `1 of 765 FEATURE CHECKS (ACTUATION SEAM) FAILED`, the red being the check `#5209: a step that changes duty asks the compressor for the power the plan books`.

The watchdog's notice removed, at 0d53f2b9b139: `tests/features_surface.py` prints `1 of 1479 FEATURE CHECKS (surface) FAILED`, the red being `the frequency watchdog's stand-down raises one persistent notice naming the entity`.

`python3 tests/mutation_table.py --scope changed --base origin/main --pin-killed`: the sites `_commanded_split` RETURN_DEL, `_observe_frequency` CMP_BOUND, `_served` RETURN_DEL, `barred` GUARD_OFF and `barred` RETURN_DEL are killed and pinned.

## Null control

Houses the rule must not touch, driven minute by minute through the production coordinator: no mode select, a select with the combined mode only, pump duty on observe or off, no frequency entity, minimum legs of 0, steps long enough for every leg, steps that serve both duties, a heating boost: every frequency write keeps its minute and its value.

160 seeded houses of three hours, 0d53f2b9b139 against 38e8ece3d670: every other entity is written the same in all 160, and the 140 whose duty is never kept are the same in every write and reading.

32 kinds of house (one and two zones, 0 and 500 l buffer tank, valve none, manual, smart_read and smart_write, hot water on and off), two hours each, main against head:

| install | houses that move | what moves |
|---|---|---|
| Control, mode select, frequency control | the 16 with hot water | frequency writes and view: 560 wrong minutes to 0 |
| frequency on observe | the 16 with hot water | the published recommendation only |
| no mode select | 0 | |
| no frequency entity | 0 | |
| duty control off | 0 | |

## Figures

- Mode entity at once, 3 minutes late, never, turned by a person: 210, 210, 270, 210 wrong minutes to 0 each; turned to cooling 540 to 255; stored learner values that move: 0; the learned map is 0.00 Hz off; the house matrix above: `python3 dev/audit/harnesses/r13_freq_split.py --before <tree at the base>`.
- The finder's harness reads 365 of 1410 wrong minutes at the base and 0 at the head, null 0 at both. It rests on the finder's branch `handoff/audit-r13-find-B11` (D16/s2, freq_split.py, sha1 fb6d7a3433355ad08bf1e1daca1b6435ebce2992), not in this tree. It sets both minimum legs to 0, so it cannot see a kept duty.
- The longest wrong stretch at the base is one cycle: 10, 30, 55 and 115 minutes at a cycle of 10, 30, 60 and 120; 0 at the head.
- A kept duty that ends less than five minutes before the next step can delay that step's frequency, since two writes are five minutes apart: 11 of 27,234 minutes in 200 seeded houses aimed at it, at most 3 in a row.
- Structure, against the joined repairs: `class_excess_loc`, `max_class_loc` and `module_excess_loc` 8 lower, `seam_cut_total` 3 lower, recorded: `python3 tests/structure.py`.
- Production lines of this repair: 52 added, 54 removed: `git diff --numstat`.

## Red checks

none

## Forward-carry

- The learners' forecast of 0 kW at a change of duty stays with group R13-FIX-FREQ-SPLIT in `dev/programme/rosters/wave-r13-groups.json` (finding D15-s3-05, #5346). It is this repair's own group: #5346 is its second finding, a part this hotfix leaves out. `_commanded_power` reads 0 kW there, so the immersion check and the accuracy forecast miss that interval, as at the base. Carry: R13-FIX-FREQ-SPLIT

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

When a plan step changed between rooms and hot water, the compressor could keep the frequency of the step before. The optimizer writes the pump's operating mode at each such step, and the frequency write then read that mode, as it stood at the last cycle, as a limit of the pump: a hot-water step after a heating step asked for 0 kW, so nothing was sent, and a step with both duties asked for its room share alone.

The frequency write, its published recommendation and its watchdog now read the plan's split from `PumpSignals.plan_split`, which a mode the optimizer wrote does not cut. A mode it did not write (cooling, or any mode while Control is off) still blocks as before.

The learners stay on the mode read, whoever wrote it. Putting them on the plan's split too changes what they store, so it is not done. The zero forecast they get at a change of duty is D15-s3-05 (#5346) and stays open.

**For somebody who updates.** With frequency control and a mode select under Control, the compressor gets the frequency planned for a new step at once; before, it could keep the previous step's frequency for up to half an hour. With frequency on observe, the published recommendation changes in the same cases.

Closes #5209

**Cause.** `_commanded_split` cut the plan by `signals.mode` and `mode_observed` and never asked `mode_owned`, which came with the duty arbiter and was read by `space_blocked` and `dhw_blocked` only.
**Since.** v6.6.12, the first release holding the duty arbiter.
**Process state: (d).** The cut was sound while only a person changed the mode; the arbiter changed that, and the readers of the mode were not listed again.
**Cost test.** Countermeasure: one check in `tests/features_actuation.py`, under a second per run, driving the write, the view and the watchdog through six duty changes. The defect sends the compressor the wrong frequency for up to half of a booked hour, and duty changes come several times a day, so the check costs less. A census of all mode readers is refused: the remaining readers are the learners', which #5346 owns.

## Head

0d53f2b9b1392e5b18a20da24684af9db5af6401, base origin/main 4989674191b5ee3234660bd0163b33c0d2ca9c96.

## Mutation proof

The three frequency readers put back on `_commanded_split()`: `tests/features_actuation.py` prints `1 of 765 FEATURE CHECKS (ACTUATION SEAM) FAILED`, the red being the check `#5209: a step that changes duty asks the compressor for the power the plan books`.

The watchdog's notice removed: `tests/features_surface.py` prints `1 of 1479 FEATURE CHECKS (surface) FAILED`, the red being `the frequency watchdog's stand-down raises one persistent notice naming the entity`.

`python3 tests/mutation_table.py --scope changed --base origin/main --pin-killed`: 2 new sites, both killed and pinned, none left unpinned (`_commanded_split` RETURN_DEL by `tests/typing_ruler.py`, `_observe_frequency` CMP_BOUND by `tests/features.py`); `--max 0` prints `MUTATION TABLE PASSED`.

## Null control

With the three readers reverted, the other 764 checks of `tests/features_actuation.py` pass. Nothing planned is touched: only the frequency readers and `_commanded_split` call `plan_split`.

32 kinds of house (one and two zones, 0 and 500 l buffer tank, valve none, manual, smart_read and smart_write, hot water on and off), two hours each, base against head:

| install | houses that move | what moves |
|---|---|---|
| Control, mode select, frequency control | the 16 with hot water | frequency writes and view: 560 wrong minutes to 0 |
| frequency on observe | the 16 with hot water | the published recommendation only |
| no mode select | 0 | |
| no frequency entity | 0 | |
| duty control off | 0 | |

## Figures

- Mode entity at once, 3 minutes late, never, turned by a person: 210, 210, 270, 210 wrong minutes to 0 each; turned to cooling 540 to 255; stored learner values that move: 0; the learned map is 0.00 Hz off; the house matrix above: `python3 dev/audit/harnesses/r13_freq_split.py --before <tree at the base>`.
- The finder's harness reads 365 of 1410 wrong minutes at the base and 0 at the head, null 0 at both: `dev/audit/rounds/round13/D16/s2/freq_split.py` of `handoff/audit-r13-find-B11`, sha1 fb6d7a3433355ad08bf1e1daca1b6435ebce2992.
- Structure: `class_excess_loc`, `max_class_loc` and `module_excess_loc` 8 lower, `seam_cut_total` 3 lower, recorded: `python3 tests/structure.py`.
- Production lines: 12 added, 14 removed: `git diff --numstat`.

## Red checks

none

## Forward-carry

- The learners' forecast of 0 kW at a change of duty stays with group R13-FIX-FREQ-SPLIT in `dev/programme/rosters/wave-r13-groups.json` (finding D15-s3-05); `_commanded_power` reads 0 kW there, so the immersion check and the accuracy forecast miss that interval, as at the base. Carry: #5346

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

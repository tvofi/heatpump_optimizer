When a plan step changed between rooms and hot water, the compressor kept the frequency of the step before. The optimizer writes the pump's operating mode at each such step, and the frequency write then read that mode, as it stood at the last cycle, as a limit of the pump: a hot-water step after a heating step asked for 0 kW, so nothing was sent, and a step with both duties asked for its room share alone.

The frequency write, its published recommendation and its watchdog now read the plan's split from `PumpSignals.plan_split`, which a mode the optimizer wrote does not cut. A mode it did not write (cooling, or any mode while Control is off) still blocks as before.

The learners stay on the mode read, whoever wrote it. A prototype put them on the plan's split too: that moves stored values in all four arms where the mode is the optimizer's or a person's heating, so it is not taken. Their own share of the cause, the zero forecast at a change of duty, is D15-s3-05 (#5346) and stays open.

Closes #5209

**Cause.** `_commanded_split` cut the plan by `signals.mode` and `mode_observed` and never asked `mode_owned`, which was added with the duty arbiter and is read by `space_blocked` and `dhw_blocked` only.
**Since.** v6.6.12, the first release holding the duty arbiter; frequency control is from v4.0.0 and the cut from v5.3.0.
**Process state: (d).** The cut was sound when written, because only a person changed the mode; the arbiter changed that underneath it, and the readers of the mode were not listed again.
**Cost test.** Countermeasure: one check in `tests/features_actuation.py`, under a second per run, that drives the write, the view and the watchdog through six duty changes. The defect sends a compressor the wrong frequency for up to half of a booked hour, and a change of duty comes several times a day, so the check costs less. A general census of readers of the mode is refused here: the remaining readers are the learners', which #5346 owns.

## Head

ba491cec00a9198dcaf08e053ddea48e93f0c973, on `handoff-wip/r13-hotfix-joined` at f7caa76e9c7d18a54eca94e51c6b543a459f64d6.

## Mutation proof

MUTATION_TODO

## Null control

On the unmodified base the new check is red and the other 764 of `tests/features_actuation.py` print the same lines as at the head, the R13-HOTFIX-LIVE-1 rows among them. No plan is touched: `plan_split` has four callers, the three frequency readers and `_commanded_split`.

32 kinds of house (one and two zones, 0 and 500 l buffer tank, valve none, manual, smart_read and smart_write, hot water on and off), two hours each, base against head:

| install | houses that move | what moves |
|---|---|---|
| Control, mode select, frequency control | the 16 with hot water | frequency writes and view: 560 wrong minutes to 0 |
| frequency on observe | the 16 with hot water | the published recommendation only; no write, no stored value |
| no mode select | 0 | |
| no frequency entity | 0 | |
| duty control off | 0 | |

The tree holds no `tests/scenarios.py` and no diagnostics example, so the matrix is built in the harness.

## Figures

- 365 of 1410 wrong minutes at the base, 0 at the head, null 0 at both: `dev/audit/rounds/round13/D16/s2/freq_split.py` of `handoff/audit-r13-find-B11`, sha1 fb6d7a3433355ad08bf1e1daca1b6435ebce2992.
- Mode entity at once, 3 minutes late, never, turned by a person: 210, 210, 270, 210 wrong minutes to 0 each; turned to cooling 540 to 255; stored learner values that move: 0; the learned map is 0.00 Hz off; 6 arms move if the learners read the plan's split: `python3 dev/audit/harnesses/r13_freq_split.py --before <tree at the base>`.
- Structure: `class_excess_loc`, `max_class_loc` and `module_excess_loc` 8 lower, `seam_cut_total` 3 lower, recorded: `python3 tests/structure.py`.
- Production lines: 12 added, 14 removed: `git diff --numstat`.

## Red checks

none

## Forward-carry

- The learners' forecast of 0 kW at a change of duty. Carry: #5346

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: none

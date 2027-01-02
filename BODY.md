When a plan step changed between rooms and hot water, the compressor could keep the frequency of the step before. The optimizer writes the pump's operating mode at each such step, and the frequency write then read that mode, as it stood at the last cycle, as a limit of the pump: a hot-water step after a heating step asked for 0 kW, so nothing was sent, and a step with both duties asked for its room share alone.

The frequency write, its published recommendation and its watchdog now read the plan's split from `PumpSignals.plan_split`, which a mode the optimizer wrote does not cut. A mode it did not write (cooling, or any mode while Control is off) still blocks as before.

The pump is not always in the duty of the plan's step, and the step's frequency would then run a duty it was not planned for. `pump_arbiter.barred` tells the two apart where what the action books is the other duty's alone. The pump's duty is the one it shows (`pump_mode.shown`: the mode entity now, or the last cycle's reading while it cannot be read); where it shows none or both, the one the arbiter's pass would serve. They differ where the arbiter keeps the pump in the other duty (a minimum leg, a held disinfection, a power sweep that stands down for a cold tank), and where the pump refuses the mode it is sent, takes it late, changes over by itself, or has a read-only mode sensor.

While they differ the step's frequency is not sent or shown. The pump is sent the frequency last due for the duty it is in, which `FrequencyWatchdog.due` keeps per duty, under three limits. It is sent only until the second step after the one that booked it ends (`FREQ_KEPT_STEPS`). It is never above what the running step allows: the plan's own limit for the step (`dhw_room_kw`, which holds the silent windows and the fuse guard), or the step's own draw where that is higher. And a restore, as at Off or on a stale plan, lets it go. Past the age nothing new is sent, but a frequency that stands above the running step's limit is still lowered to it.

Two steps, because a pump that goes back and forth during two steps of one duty still needs the other duty's value: with one step all six flip rows are worse, with two none is. Sending nothing at all in the other duty is simpler and keeps the limits too, except for a pump that stays in hot water past the step it was charged in; it leaves the step's frequency on the wrong duty for 30 to 39 of 90 minutes in the flip rows, against 0 to 20. The step's own counts as owed: the minute tick repeats the write, and it goes out in the minute the pump is in the step's duty, or five minutes after the last write. Under frequency control the tick also looks each minute whether the pump has changed duty by itself. In a power sweep it does so with the sweep's action as it is.

The step tick can run ahead of the arbiter's own pass, when the select still shows the step before. `pump_arbiter.lead_kw` therefore runs that pass first where the pump is in, or is to serve, the other duty, so a pump that takes its mode at once gets mode and frequency in the same minute. Where the mode call is already failing it does not call again.

The learners stay on the mode read, whoever wrote it. Putting them on the plan's split too changes what they store, so it is not done. The zero forecast they get at a change of duty is D15-s3-05 (#5346) and stays open.

**For somebody who updates.** With frequency control and a mode select under Control, the compressor gets the frequency planned for a new step as soon as the pump shows that step's duty; before, it could keep the previous step's frequency until the next cycle, half an hour at the default setting. A pump that does not take its mode, or whose mode is only a sensor, gets no frequency of a duty it is not in, and one that changes over by itself gets back the last frequency of the duty it changed to, for up to two steps after the plan left that duty and never above the running step's limit.

Closes #5209

**Cause.** `_commanded_split` cut the plan by `signals.mode` and `mode_observed` and never asked `mode_owned`, which came with the duty arbiter and was read by `space_blocked` and `dhw_blocked` only.
**Since.** v6.6.12, the first release holding the duty arbiter.
**Process state: (d).** The cut was sound while only a person changed the mode; the arbiter changed that, and the readers of the mode were not listed again.
**Cost test.** Countermeasure: seven checks in `tests/features_actuation.py`, a few seconds per run: one drives the write, the view and the watchdog through six duty changes, the others drive kept duties, pumps that do not take their mode or change it by themselves, the limit, age and Off of a kept frequency, their null controls and the edges of the rule. The defect sends the compressor the wrong frequency for up to one cycle, and duty changes come several times a day, so the checks cost less. A census of all mode readers is refused: the remaining readers are the learners', which #5346 owns, and the disinfection switch's guard, which still asks the last cycle's mode: D16-s2-04 (#5210), group R13-SEAM-STEP-PASS.

## Head

22d6a213f683e595dd8dc0ce8a57decf6fd26566, base origin/main 463533c559bff0b71d7bbfaf04ce4f56f1624565.

## Mutation proof

The repair taken apart by hand, 61 mutants (the served and the shown mode each left out or put in the wrong order, every condition of `barred`, each copy it reads on, the pass ahead of the frequency left out, made at every write or repeated while the call fails, each retry left out or always owed, the look each minute left out, made on observe, on an old plan or at every minute of a sweep, the frequency per duty not kept, kept under the wrong duty or not sent, its age, its limit and its end at a restore each left out or moved by one, the last reading left out or always used): each turns at least one of the #5209 checks or their null controls red. With the product of 38e8ece3d670 the check of a pump that does not take its mode is red; with that of 98087544f159 the check `a pump in the other duty is held to the limit of the running step` is red (1 of 778).

The three frequency readers put back on `_commanded_split()`, at 0d53f2b9b139: `tests/features_actuation.py` prints `1 of 765 FEATURE CHECKS (ACTUATION SEAM) FAILED`, the red being the check `#5209: a step that changes duty asks the compressor for the power the plan books`.

The watchdog's notice removed, at 0d53f2b9b139: `tests/features_surface.py` prints `1 of 1479 FEATURE CHECKS (surface) FAILED`, the red being `the frequency watchdog's stand-down raises one persistent notice naming the entity`.

`python3 tests/mutation_table.py --scope changed --base origin/main --pin-killed`: the 24 sites this repair adds or changes are killed by `tests/features_actuation.py` and pinned; `--max 0` passes.

## Null control

Houses the rule must not touch, driven minute by minute through the production coordinator: no mode select, a select with the combined mode only, pump duty on observe or off, no frequency entity, minimum legs of 0, steps long enough for every leg, steps that serve both duties, a heating boost: every frequency write keeps its minute and its value.

120 seeded houses of up to three hours whose pump takes its mode at once, and 120 whose pump raises, is late, ignores the call or has a read-only sensor. Each cell is writes of the step's frequency while the pump is in the other duty / minutes it stands / minutes of the step's own duty at another frequency:

| houses | v12.0.0 | 38e8ece3d670 | head |
|---|---|---|---|
| takes its mode | 19 / 686 / 4097 | 130 / 275 / 179 | 0 / 126 / 171 |
| does not | 23 / 959 / 1699 | 323 / 2734 / 133 | 1 / 225 / 95 |

Six of the 240 houses have a higher figure than at v12.0.0 in one of the three. Four, by 1, 1, 3 and 3 minutes, are inside the five minutes between two frequency writes, after a write that was right when it was sent. One, by 2 minutes, is a pump in a duty the plan left more than half an hour before. One (8 minutes and the single write) is the limit at work: 90 Hz stood after a boost, and the pump's 4 kW limit, 80 Hz, is also the running step's value. Without the age and the limit the head's minutes were 97 and 150: the age costs 104 minutes over 240 houses, in which the pump runs on by itself on the value that stood, as at v12.0.0.

32 kinds of house (one and two zones, 0 and 500 l buffer tank, valve none, manual, smart_read and smart_write, hot water on and off), two hours each, base against head:

| install | houses that move | what moves |
|---|---|---|
| Control, mode select, frequency control | the 16 with hot water | frequency writes and view: 560 wrong minutes to 0 |
| frequency on observe | 0 | |
| no mode select | 0 | |
| no frequency entity | 0 | |
| duty control off | 0 | |

## Figures

- Booked minutes away from the plan's frequency, base to head: mode entity at once 210 to 0, turned by a person 210 to 0, 3 minutes late 210 to 60, never 270 to 270, turned to cooling 540 to 255. Those left are minutes in which the pump is not in the step's duty; stored learner values that move: 0; the learned map is 0.00 Hz off; the house matrix above: `python3 dev/audit/harnesses/r13_freq_split.py --before <tree at the base>`.
- The finder's harness reads 365 of 1410 wrong minutes at the base and 0 at the head, null 0 at both. It rests on the finder's branch `handoff/audit-r13-find-B11` (D16/s2, freq_split.py, sha1 fb6d7a3433355ad08bf1e1daca1b6435ebce2992), not in this tree. It sets both minimum legs to 0, so it cannot see a kept duty.
- The longest wrong stretch at the base is one cycle: 10, 30, 55 and 115 minutes at a cycle of 10, 30, 60 and 120; 0 at the head.
- A pump that does not take its mode, 90 minutes each; writes for the other duty / minutes they stand, v12.0.0, 38e8ece3d670, head: the call refused or ignored for good 0/0, 2/45, 0/0; from minute 20 to 50 0/15, 1/15, 0/0; taken 3 minutes late 0/4, 4/16, 0/0; a read-only sensor 1/10, 3/40, 0/0; taken at once 0/0 at all three.
- A pump in hot water by itself in heating steps capped after a hard charge, minutes above the cap, 98087544f159 to head, silent window (2.4 kW) and fuse guard (1.78 kW) alike: 120 minutes on, for 90 minutes, 90 to 0; 5 minutes into the cap, for 45 minutes, 45 to 0; staying in hot water from the charge on, 90 to 0. v12.0.0 and main: 0. With no cap, 23 hours after the last hot-water step, 60 minutes at the charge's 80 Hz to 0.
- A duty reported 1, 3, 6, 12, 17, 29 minutes late, minutes of the step's own duty at another frequency: 9, 17, 29, 53, 58, 44, the same at 98087544f159; taken that late: 5 in all.
- Structure, against main: `class_excess_loc` and `max_class_loc` 11 lower, `module_excess_loc` 8 lower, `seam_cut_total` 3 lower, recorded: `python3 tests/structure.py`.
- Production lines of this repair: 157 added, 117 removed: `git diff --numstat`.

## Red checks

none. Checks that measure time (`tests/stress.py`, the processor-time rows) were not run on the shared server; GitHub's own run decides them. `tests/entities.py` has one red check there, `a stand-in on PATH wins in a bash -c under a BASH_ENV`, at the base and at the head alike: the server's shell set-up.

## Forward-carry

- The learners' forecast of 0 kW at a change of duty stays with group R13-FIX-FREQ-SPLIT in `dev/programme/rosters/wave-r13-groups.json` (finding D15-s3-05, #5346). It is this repair's own group: #5346 is its second finding, a part this repair leaves out. `_commanded_power` reads 0 kW there, so the immersion check and the accuracy forecast miss that interval, as at the base. Carry: R13-FIX-FREQ-SPLIT

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

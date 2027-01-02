Repairs of the learners' arithmetic (round 13, group R13-LEARNER-LAWS). Ten of its eleven findings are closed; #5399 is met in part, and stays open.

Closes #5118

Closes #5121

Closes #5122

Closes #5134

Closes #5135

Closes #5137

Closes #5473

Closes #5474

Closes #5491

Closes #5505

- **One rule for standby** (#5399 in part, #5118). `draw_range.above_standby_kw` says from which draw the meter reads more than standby. Heat is booked from there. The start counter also asks for half the entered minimum, as before. With no minimum entered the two agree now. Of 200 readings a run is counted without heat in 3 (main 14), all at 0.2 kW under a minimum of 0.3 kW, and heat is booked without a counted start in 24, as on main. Those stay on purpose: with one threshold for both, a pump that ran part of a cycle, or runs under half a minimum entered too high, would book no heat; or a standby not learned yet would count as starts. A frequency reading in standby is no silent ceiling, as a power reading was none already.
- **One floor, with its source** (#5135, #5122). Until runs at the floor have taught it, the floor may sit at up to twice the configured minimum. A measured top in that range may be the floor, so it is booked only once 48 full-power runs, asked for clearly more, drew no more. Once a floor is learned, asks under it no longer say that the pump ignores the plan.
- **One standby decay** (#5134). Both tanks use `fabric_learning.StandbyDecay`. A sensor that reports in steps is timed from fall to fall, against the mean air of those hours, and three falls make one observation.
- **One release of a deferred draw** (#5121). A hot-water draw held back during a charge is taught when it is released, also if the household has left by then.
- **The sun's learner starts at its first sample** (#5137), with plain averages until they hold 50. It compares the entered solar gain with the whole surplus, so a step of its own scale teaches nothing. A constant surplus counts by how far it stands out of the noise. A scale learned before the update stands until 30 new samples have come.
- **A day counted once** (#5491). `drift.opens_day` is the rule for the heat curve, the drift alarm, the hot-water day count and the daily driving score.
- **Drift by promises made ahead** (#5473, #5474). Each closed day is judged alone, by the rooms promised 12 hours ahead. The alarm blames the learned heat loss, so a promise counts only if that loss could show since it was made: dark, the room 6 C over outdoors, and no stove, open window, boost, fault, early cut, or leaving or coming home. Dark is read from the measured sun; where none is measured (the default install), the sun has to be down at home (`fabric_learning.is_dark`, from place and clock, right to 20 minutes at sunrise and sunset against the astral package at six latitudes from 35 S to 66 N). On a day with fewer than six such promises, those made one hour ahead can show the model to be wrong, never that it is right. They alone judge where the integration writes nothing to the pump or its draw ignores the ask. Two weeks without a judged day clear the alarm.
- **The automatic rollback goes by the same evidence** (#5474). It takes only a snapshot that the alarm had judged in band. A snapshot from the released version has no such reading, so in the first weeks there is a notice alone. What the user may restore is as before.
- **The joined tanks' model step leaves the event loop** (#5505).

Elapsed time is read from `drift`, its owner; the copy of the name in `accuracy` is gone.

## Head

`184677f31dbce576b86acf026dfabba5255db63c`

Measured against main at `4989674191b5`; main at `33fe6194ce` (one file under `tools/ci`) is merged in.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant 'custom_components/heatpump_optimizer/curve_learning.py:89 LINE_REVERT' --cmd 'python3 tests/features_model.py'` puts main's day comparison back into the heat curve:

```
PROOF custom_components/heatpump_optimizer/curve_learning.py:89 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

`python3 tests/replay.py --kernel-checks coupling` is the new arm of the event-loop check. With main's production code it fails: 2 `simulate_step` calls on the loop, from `flow_lift.py:coupling_sample`. Here it passes with 0.

## Null control

`dev/audit/harnesses/r13_learner_laws_null.py` runs four days of half-hour cycles in 64 kinds of house: one or two zones; no tank, a buffer, two joined tanks or two separate ones; the four valve modes; hot water on or off. Every sensor moves each interval, so none of the changed rules has anything to say. Of 9228 learned values, 0 differ from main's. Left out are the new drift record and the sun's moments, which are kept in other units; the sun's scale is the same.

With main's code the finders' harnesses give the "main" column below.

Pumps entered as 1 to 5 kW (the block "D2-s4-04" in `tests/features_model.py`): one of fixed speed (2 kW) and a narrow one (1 to 1.8 kW) book the top they measured once 48 full-power runs asked for more, and keep it over a restart. On main they book it at once. A top that the released version has stored stands after the update until two runs draw more.

## Figures

The finders' harnesses, read from `refs/heads/dispatch/judge-r13` (`reports-judge-pass1/`), on main and here:

| finding | harness | reading | main | here |
|---|---|---|---|---|
| D2-s2-77 | `d2_s2_77_quiet_windows_hz_standby.py` | silent ceiling at 5 Hz, kW | 3.6 | none |
| D2-s4-75 | `m5_tank_fall.py` | released draws taught, each of 3 tanks | 0 | 1 |
| D2-s4-79 | `m5_draw_range.py` | still refused 276 samples after the lift | 1 | 0 |
| D2-s4-02 | `standby_quantised.py` | learned over true rate, 0.5 C steps, mean and range | 3.36 (0.97 to 7.66) | 0.97 (0.95 to 0.99) |
| D2-s4-02 | the same | 1 C steps | 5.61 (1.96 to 9.97) | 0.99 (0.97 to 1.01) |
| D2-s4-02 | the same | a sensor without steps | 1.00 | 1.00 |
| D2-s4-04 | `draw_censored.py` | cells of 24 with the top set too low | 6 | 0 |
| D2-s4-04 | the same | a true 3 kW top is still learned | 0.598 | 0.598 |
| D2-s4-73 | `m5_cross_covariate.py` | error of the sun's scale after 30 samples, clean | -42.62 % | 0.00 % |
| D2-s4-73 | the same | with white noise, a 0.1 C sensor, a drifting one | -48.05, -45.87, -45.34 % | -9.78, 3.32, -4.48 % |
| D14-s1-75 | `detect_r13_full2_items.py --perturb` | day counts that run too fast | 3 | 0 |
| D14-s1-72 | `detect_p10_coupling_loop.py` | model steps on the loop | 1 | 0 |

`m8_rules.py` (D7-s3-04) calls `running_kw` without the parameters it now needs, so it stops here; on main it gives 38 of 200 readings judged two ways. `python3 dev/audit/harnesses/r13_learner_laws.py --rules` puts the same 200 readings to both rules: a run without heat 3 times (main 14), heat without a run 24 times (main 24).

`python3 dev/audit/harnesses/r13_learner_laws.py --buffer`: with 0.5 and 1 C steps the buffer learns its rate within 20 % in all 16 cells (intervals of 10 to 60 minutes; a room of 20 C, and outdoor air of 5 C that swings by 5). With each interval read alone 9 are outside (`--perturb`).

A live review ran beside this work and found eleven faults in earlier versions, all repaired. Its probes are on `refs/heads/probe/pre-t-review-r13-learner-laws` and, for the last two, `refs/heads/probe/pre-t-par-c-learner-laws`. Readings of the nine, taken before the repair of the last two, which changes no reading with a measured sun and nobody leaving:

| probe | main | the earlier version | here |
|---|---|---|---|
| `p1_decay.py room`: buffer outdoors, 5 C and a swing of 5, 0.1 C sensor, 30 minutes, learned over true | 0.80 | 2.05 | 0.89 |
| `p1_decay.py dhw`: 0.1 C sensor, 10 minutes, 0.4 C/h | nothing learned | 0.62 | 0.93 |
| `p3_drift.py blinds`: July, half the modelled sun, a right loss | no alarm | alarm on day 5 | no alarm |
| `p3_drift.py airing 9 0.3`: July, windows open at night | no alarm | alarm on day 6 | no alarm |
| `p5_cycling.py 2 2 60 10`: heat booked of a cycling pump | 99 % | 54 % | 99 % |
| `p5_cycling.py 1 0.45 30 9 4 steady` | 100 % | 0 % | 100 % |
| `p6_top.py`: top of a 1.5 to 5 kW pump after a mild week | 1.5 kW | 1.5 kW after 48 h | 5 kW |

`p11_watch.py 2 3 60 10` (twice the loss, March, 59 N) raises the alarm on its ninth day; the earlier version raised none in ten. `p11_watch.py 1 3 30 10` (a right model) raises none. `p10_known_top.py STORE run -5 3` (a 2 kW pump with its top stored by main) stays 0.0 degree hours under the minimum, as on main; the earlier version 9.3 in six days.

The ninth was in the sun's learner: with only the first sample seeded, the scale was right at the 30th sample and ran to its lower stop by the 35th. The check "D2-s4-73" in `tests/features_model.py` now follows houses with 0.6, 0.8, 1 and 1.4 times the entered sun and 1 kW of surplus either way to the 200th sample: the scale is the true one throughout. With a room read in 0.1 C steps the error of 12 houses is under 0.3 at the 30th sample and under 0.2 at the 100th.

The last two were false alarms on a right model:

| house | the earlier version | here |
|---|---|---|
| no sun source, nine clear March days at 59 N: 12-hour error -0.72 to -1.25 C | alarm on day 5 | no day judged, no alarm |
| the same, eight April days at 50 N: -0.64 to -1.23 C | alarm on day 5 | no day judged, no alarm |
| `c3_commuter.py work 1 10 59 o 0.5`: half the heat capacity, away 08 to 17 on workdays, January | -0.59 to -0.67 C from Tuesday, alarm (the reviewer's run) | -0.16 to 0.13 C, no alarm |
| `c3_commuter.py stay 1 10 59 o 0.5`: the same week at home | not run | -0.10 to 0.08 C, no alarm |

Without a sun source a true fault still shows in the same January loop at 59 N: twice the loss alarms on day 6 (1.14 to 1.18 C). 1.5 times the loss does not (0.39 to 0.44 C); with the earlier version it did, on day 5.

`p3_drift.py` calls `settle_room` without the state it now needs, so a copy that hands over its outdoor temperature and sun was used. In the same closed loop a January with the plant's loss at 1.5 and at 0.6 times the model's raises the alarm on day 5 (12-hour error 0.7 to 0.8 and -1.2 to -1.4 C; one hour ahead 0.17 and -0.16). April with half or 1.5 times the sun, January, and January with guests (0.5 kW more, -0.4 C) raise none in nine days.

`python3 dev/audit/harnesses/r13_learner_laws.py --drift`: a house replanned each hour for four days on a forecast that errs by up to 2 K a day on. The daily error against the 0.5 C limit:

| model | 1 hour ahead | 12 hours ahead |
|---|---|---|
| right, largest | 0.00 | 0.09 |
| heat loss 50 % too low, smallest | 0.13 | 0.57 |

The day comparisons of the package, `git grep -nE '(last_day|open_day|_day|\bday) *(!=|==) ' -- custom_components`: the heat curve, the alarm, the hot-water count and the driving score take `opens_day`; `heat_curve.py` only limits a log line by it, and `wood_fuel.py` cuts a plan's list at midnight.

The gate: `GATE_SCOPE=auto GOLDEN_MODE=drift` ran whole at `4c0dd1585a` and was red in two scripts, `doc_claims.py` (three docstring sentences over 40 words) and `typing_ruler.py` (one value read as Any). Both are repaired at this head, which differs from that one by those sentences, one type annotation and its pin. Run again at this head: `doc_claims.py`, `typing_ruler.py`, `entities.py`, `features_model.py`, `features_surface.py`, `guard_pins.py`, `structure.py`, all green. The rest of the gate was not run a second time.

## Architecture score

Architecture score: dS +0.0007 IMPROVES

`coord_footprint` falls by one: `AccuracyTracker.settle_room` closes the interval in one call. No budget is raised; `class_excess_loc` and `max_class_loc` fall. The gain is small because this group changes rules and moves no seam; its plan entry expected 0.

## Red checks

`none`

## Root cause

All eleven reached a released version. Process state (c) for each: the learners had checks, and they passed.

- D2-s4-02, D2-s4-04, D2-s4-73 (learners that take an error for the quantity): the checks fed a sensor without steps, a configured minimum that was right, and a surplus that averaged zero. Countermeasure: the same checks now feed steps, a minimum set too low and a constant surplus. The census of learners in `tests/entities.py` names the one decay.
- D2-s2-77, D2-s4-75, D2-s4-79, D7-s3-04 (one rule in two places): the fix removes the second place, for D7-s3-04 as far as it does no harm. The check over 360 readings in `tests/features_model.py` holds where the two readers of the meter may part.
- D14-s1-75: each count compared days for itself. One function now, and a check with a clock that flaps at midnight for every count.
- D15-s2-04, D15-s2-05: the alarm's checks set the average by hand and never ran a house with a wrong loss. The `--drift` harness does; unit checks hold the rule, since the harness takes over a minute.
- D14-s1-72: the event-loop check had no house with joined tanks. It has one now, for about 4 s in a script the gate already runs.

## Known limits

1. **#5399 is met in part**, as above. What is left needs the minimum itself to be learned. `Carry: R13-SEAM-LEARN-EVIDENCE`
2. A pump whose true top is at or under twice its entered minimum, or near its learned floor, is planned with the entered top until 48 full-power runs have shown it. On main 12 intervals at the ceiling were enough. A top stored before the update is kept. `Carry: R13-SEAM-LEARN-EVIDENCE`
3. The long promises need about 15 dark hours a day, so the alarm sees a wrong loss best from November to February, and later where no sun source is set or the home is empty on workdays (a loss 0.8 C off shows on day 14 instead of 5). Outside those months only a gross error shows, as on main. `Carry: R13-SEAM-LEARN-EVIDENCE`
4. Where the integration does not run the pump, a wrong loss still shows little. `Carry: R13-SEAM-LEARN-EVIDENCE`
5. A stepped reading that falls in every interval never stands still, so it is read interval by interval as on main: up to 31 % low for a buffer that cools by about one step an interval. `Carry: R13-SEAM-LEARN-EVIDENCE`
6. The sun's learner is still up to 10 % off after 30 samples with a noisy room sensor, and in a few houses without any surplus its first reading is a little further off than on main. `Carry: R13-SEAM-LEARN-EVIDENCE`

7. A pump steered by its flow set-point, whose standby is at or over the entered minimum (0.5 kW with none entered), has that standby read as running: 0.35 kW under a minimum of 0.3 (`c4_idle_cap.py` on the second review ref; main reads 0). `Carry: R13-SEAM-LEARN-EVIDENCE`

## Forward-carry

The house loss learner has the gate this change repairs for the alarm: `thermal_learning.py`, `_async_learn_house`, takes an unknown sun as dark, so without a sun source the learned loss of a right house falls to 0.71 to 0.79 of the true one in 8 to 12 clear days (the second reviewer's probe of the unseen sun with the loss learner on; main has the same gate). `fabric_learning.is_dark` is the rule to use there. Carry: R13-SEAM-LEARN-EVIDENCE

The fault of #5491 stands, by reading only, in two places outside this change; `drift.opens_day` shows the rule.

- `tariff.py`, `PeakTracker`: a clock set back over midnight on the 1st closes the new, almost empty month over the old one's billed peaks. Carry: R13-HONEST-SAVING
- `dhw_draws.py`, `DrawStats.fold`: a demand window over midnight is counted again when the clock flaps. Carry: R13-SEAM-LEARN-EVIDENCE

`_stored_leads` and `_stored_pending` in `accuracy.py` are also written by R13-NUMBER-DOOR from the same lines. That group owns how a stored number is read, so at the join its version stands; the check "the stored promises load" here says what both must do with a bad row. Carry: R13-NUMBER-DOOR

The live review found the rule of #5134 in a place outside this change: `room_source.py`, `_fold_tau`, learns a stove's decay time from two readings one cycle apart, so a whole-degree sensor teaches 0.28 to 0.69 of a masonry stove's 10 hours (finding L6 on the review's ref; main does the same). `StandbyDecay` is the rule to use there. Carry: R13-SEAM-LEARN-EVIDENCE

## Friction

`none`

## Unpinned sites

None: `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` counts 0. 140 anchors are pinned to `tests/features_model.py`. Each was measured with this group's section of the script run alone, as the pin says, and not with the whole script. One is marked equivalent: a tie in `StandbyDecay.fold` moves the last bit only (`dev/audit/harnesses/r11_fabric_alpha_tie.py`).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

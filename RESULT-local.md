Fix review: request_changes 37189b668be2f4740db09331922e66b3302cb4f9 class-open

Round 3, local run; the cloud run's file is `RESULT.md` beside this one. Merge base 2c64fe34c4. B3 and B4 are settled. One new fault of this run blocks; here it is called L1, because both files used the number B6.

## Blocking

**L1. A pump whose start hysteresis is read, and which stops nearer its set-point than that, starts up to 8 times an hour for as long as the run lasts.**
`ArbiterState.coarse_gap_k` takes the start hysteresis read as the one the pump stops at. Where the pump stops sooner it stops on a target under the water. `note_low_stop` keeps that stop, but its one-day bar is looked at only when no hysteresis is read, so the next run does the same.
Head's own plant, 4 h, plan 0.5 kW, 90 cells (three steps, ten pairs of start and stop hysteresis, three loads): merge base 0 starts in all 90; head with the hysteresis read more than 2 starts in 25, up to 34; the same pumps not read at most 2; head with the bar applied in both cases ("cure") at most 2.

| step, start, stop hysteresis, load | merge base | head, read | head, not read | cure |
|---|---|---|---|---|
| 0.5 K, 2, 0.5, 4.5 kW | 0 | 30 | 1 | 1 |
| 1 K, 1.5, 0.5, 4.5 kW | 0 | 34 | 1 | 1 |
| 1 K, 2, 1, 3 kW | 0 | 29 | 1 | 1 |
| 2 K, 3, 1, 4.5 kW | 0 | 25 | 0 | 1 |

Where the pump stops at the hysteresis read (2/2, 4/4) there is no start and the cure changes nothing. The cure passes all 56 checks of the new test section, so no test sees this fault. After its one stop a cured pump writes the released rounding for the day, so the cure must be judged together with the cloud run's block on that rounding.
`docs/configuration.md` tells the owner of such a pump to give *Heating start hysteresis* to avoid extra starts; at this head that causes them.
Harness: `harness/asym.py <tree> <head tree>`, `harness/extra.py` cases A.
Carry: #5064

## Points

1. B3, `after_dhw.py`, cells with a stop after hot water, steps 0.5, 1 and 2 K: merge base 0 of 9, last head 9 of 9, now 0 of 9; 0.1 K: 0 of 3 in all. New shape, 30 min of hot water with a restart in it (`extra.py` C, 8 cells): 1 start at both trees, less energy at the head in each.
   B4, `bias.py`, kWh in 3 h on 1.5 planned:

   | step, sensor, offset | merge base | last head | this head |
   |---|---|---|---|
   | 1 K, 1 K, 0.5 K | 7.68 | 2.44 | 1.78 |
   | 1 K, 1 K, 0.8 K | 7.76 | 5.29 | 1.97 |
   | 1 K, 1 K, 1.4 K | 7.91 | 5.44 | 3.30 |
   | 1 K, 0.1 K, 0.5 K | 7.69 | 5.21 | 1.87 |
   | 0.5 K, 1 K, 1.0 K | 7.81 | 7.80 | 5.71 |

   `offset.py`, 0.5 K offset, meter at 0 kW for 6 min: 7.68, 7.66, now 3.00. New shape, a sensor reading under the pump's own by 0.8 or 1.4 K, steps 0.5 and 1 K: at most 1.65 kWh, no start; merge base up to 3.31.
   B5: `doc_claims.py` is green. `features.py` did not finish (see 4).
2. The changed production lines were read; L1 is the next case of the class. `low_stop` is stored with the next write, so a restart within minutes of a stop can lose it; that costs one more stop.
3. Null, `null2.py`, 8640 one-pass cells: 756 differ, all with 0 kW of planned heating (#5079), none higher than the merge base. That grid holds no value of the loop's own run, so it does not reach the coarse-step rule.
4. 23 mutants on the new section: all killed (`mut3.py`). `mutation_table.py --scope changed`: 48 unpinned sites, not counted. `structure.py`, `typing_ruler.py`, `guard_pins.py`, `finite_boundary.py`, `md_tables.mjs`, `features_actuation.py` (760 checks) and the claims check are green. Not done: `features.py` was ended after 1616 checks with none failed, before the repaired null control and the 0.5 K step checks; `harness_headers.py` failed in my reduced checkout for a missing file and its second run was not finished; the other selected scripts were not run.
5. Merge-tree with main 371bff4f1b and buffer-rate 9ab077303b, emitter-jump 51faa806ac, floor-reason 788116a2e0, late-quarter 25537fa70c: clean.
6. `BODY.md` is not there.
7. Issue #3380's house, return set-point, 0.5 K hysteresis, feedback on, four days with hot water, pauses, a daily restart, a one-pass meter zero and, when cold, defrosts (`house3380.py`, `cmp.py`, which list every write). kWh / starts / writes:

   | step, weather, hysteresis | merge base | head | differing writes |
   |---|---|---|---|
   | 0.1 K mild, read or not | 54.80 / 477 / 2146 | the same | 0 |
   | 0.1 K cold, read or not | 126.10 / 125 / 2250 | the same | 0 |
   | 0.5 K mild and cold, read | 65.99 / 193 / 692; 140.32 / 42 / 653 | the same | 0 |
   | 1 K mild and cold, read | 96.45 / 90 / 231; 167.95 / 18 / 227 | the same | 0 |
   | 0.5 K mild, not read | 65.99 / 193 / 692 | 66.57 / 183 / 663 | 464 |
   | 0.5 K cold, not read | 140.32 / 42 / 653 | 139.12 / 49 / 608 | 565 |
   | 1 K mild, not read | 96.45 / 90 / 231 | 93.11 / 92 / 267 | 268 |
   | 1 K cold, not read | 167.95 / 18 / 227 | 162.58 / 24 / 321 | 167 |

   The house as reported (0.1 K) is served unchanged. The first differences: 0.5 K cold, day 0 08:09, 31.5 against 31.0; 1 K mild, day 0 08:09, 26 against 25; 1 K cold, day 0 08:09, 31 against 30; 0.5 K mild, day 2 08:33, 27.0 against 26.5. Each comes from `FeedbackRun.placed` taking the step under the water; it changes the value in 5 to 10 passes of the four days, and the later differences follow from the pump's other course. With heating forced on a 0 kW step there is one more cause, `_unplanned_heat_c`: day 0 13:00, mild, 0.1 K, 32.0 against 29.2.
8. `--grid houses`, a sample of 900 of the 9216 cells with the hysteresis read: none uses more energy, starts more often or goes higher than the merge base. Its pumps start at the lesser of their stop hysteresis and 2 K, so it cannot show L1. `after_dhw.py`, `bias.py`, `offset.py`: point 1.

## Notes

Note: residual-climb: large offsets on a 0.5 K step still climb (sensor 1 K, offset 1.4 K: 7.54 kWh and 54 degrees; merge base 7.91 and 55). No worse than the release.
Carry: #5064

Note: more-starts-unread: this house on a 0.5 or 1 K step with no hysteresis read starts 6 or 7 times more in four cold days. The documentation states the cause.
Carry: #5064

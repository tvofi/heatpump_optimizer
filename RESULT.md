INCOMPLETE
Stopped by the lead at 12:54 UTC with B6 and B7 taken over. No verdict line is given; the two blocks stand.

Round 3, the difference from 366ae4ed only. Head 37189b668be2f4740db09331922e66b3302cb4f9, merge base 2c64fe34c4.

## Blocking

**B6. B2 of round 1 is open again: after one stop on a low target the set-point climbs to 55 (class-open).**
Hysteresis not read, the default. The stop bars the law for a day, and the released rounding then climbs from the restart. In most of these cases the merge base never stops, so it never climbs.

| harness of round 1, cases over 1.1 times the merge base's energy | 366ae4ed | this head |
|---|---|---|
| `variants.py`, 162 cases | 0 | 9, all a 1 K step and a 0.5 K stop: 1.8 to 2.9 times, set-point 49 to 55 against 45, 1 to 3 more starts |
| `bar.py`, 45 cases | 0 | 10: stops of 0.5 to 1 K, and pumps of 2 and 4 K with a 0.4 K offset after one outside stop (4.78 kWh against 2.78) |

Cause (`ablate.py`, kWh in 3 h / starts / highest set-point), start 0.5 K: as is 4.89 / 3 / 55; without the day's bar 2.03 / 5 / 46; merge base 1.67 / 0 / 45.
Carry: #5064

**B7. A pump that stops nearer its set-point than it starts cycles without end when its hysteresis is read (class-open).**
`coarse_gap_k` takes the start hysteresis for the stop's and looks at `low_stop` only where none is read.
`asym.py`, builder's plant, 4 h, plan 0.5 kW, 1 K step, stop 1 K: start 2 K gives 25 and 28 starts (offset 0 and 0.8 K), start 3 K gives 1 and 28; merge base 0 in all four. Stops of 2 K or more, and steps of 0.1 and 0.5 K: no start.
`asym2.py`, my plant, 6 h, whole-degree sensor, stop 1 K: 10, 8 and 5 starts for a start of 2, 3 and 4 K; merge base 0. With a 0.1 K sensor: 0.
The day's bar applied here too ends the cycling (1, 2 and 1 starts) and passes all 56 checks of the new section, so no test sees B7. Alone it brings B6: at a start of 3 K, 8.71 kWh and 55, merge base 3.40 and 46. The two need one cure.
The houses grid never has a stop smaller than the start, so it cannot show B7.
Carry: #5064

## Points

1. Findings of round 2.
   - B3: `after_dhw.py`, steps 0.5 to 2 K: 0 of 9 cases with a stop (366ae4ed 9 of 9, merge base 0). Settled.
   - B4: `bias.py`, 1 K step and sensor, 3 h, last hour's mean kW: offset 0.8 K 5.29 (1.98) to 1.97 (0.58); merge base 7.76 (2.08). Settled up to 1.0 K. See the first note.
   - B5: `doc_claims.py` passes. `features.py` had not finished when I was stopped: NOT verified.
   - B1: `builder_plant.py`, 4 h: 2.73 to 2.81 kWh, highest 46; cold start 2.72 to 4.26; merge base 9.70 and 9.91. Settled.
   - `builder_src.py` and `offset.py` only had an argument renamed (`kill` to `hold`; the new plant has its own `kill`); their ablation of a line that is gone was dropped.
2. Nulls. `null2.py`, 8640 cases: 756 differ, all at 0 kW of planned heating (#5079), none upward.
3. #3380's house (`house3380.py`, mine; return set-point, 0.5 K hysteresis, 3 days, cold and mild; compared by `cmp3380.py`).
   - 0.1 K step, normal running: every write is the same, 864 cold and 1043 mild.
   - 0.1 K step with a restart and a minute of 0 kW: the same. After 20 minutes of an unavailable set-point entity the writes differ from the first one on (day 2 21:40, cold 34.9 and 34.7, mild 30.2 and 30.1), from the line that stops the offset learning then (`rec.ask_k = None` in `_feedback`), as intended. The late hot-water booking I added changed nothing in either tree, so it does not test #5079.
   - 0.5 and 1 K steps, hysteresis not read: different from the first run on. Mild, kWh: 0.5 K 48.4 to 54.9, 1 K 50.6 to 64.9, starts 9 to 13 and 9 to 10. Cold: 96.3 to 97.2 and 108.4 to 108.4. This is B6 on that house.
   - The same steps with 0.5 K read: every write the same (in the first, less heat-demanding version of the house).
4. Tests. 26 mutants of mine (`mut3.py`), two wrong values for most constants: all fail the new section. `mutation_table.py --scope changed --max 0` refuses for 48 unpinned sites in `arbiter_record.py` and `pump_arbiter.py`; they do not count against the head. `structure.py` passes.
5. Gate scripts green: features_actuation (760), doc_claims, structure, arch_score_head, assistant, block_duty, boost_drift_replay, boost_duration, class_ratchet, config_flow_steps. The other selected scripts were not run or not finished.
6. `r13_setpoint_climb.py --grid houses --unread 0`, a sample of 1500 of 9216, its own three rules against the merge base: energy 14 over, starts 133 over, ceiling 2 over (`harness/houses_unread_1500.txt`). The full grid and the one with the hysteresis read were not finished.
7. `git merge-tree` with main 371bff4f1b, buffer-rate 9ab077303b, emitter-jump 51faa806ac, floor-reason 788116a2e0 and late-quarter 25537fa70c: all clean. No `BODY.md`. `VERSION`, manifest, notes heading and goldens are untouched.

## Notes

Note: residual-offset: a sensor 1.4 K over the pump's own, 1 K step: 5.98 kWh in 3 h with the hysteresis read, last hour 1.33 kW; merge base 7.91 and 2.08. Better than the release, not cured in 3 h.
Carry: #5064

Note: no-gain: a 2 K step with a start hysteresis of 2 K read is written as the merge base writes it, and a 2 K step with none read gains little. The documentation says so.
Carry: #5064

Note: option-text: the option's own text says "at most the heating start hysteresis read"; `docs/configuration.md` says that less 0.5 K, or 1 K where none is read.
Carry: #5064

Fix review: merge 7bb1af11c7bee4de57977c09d6748de45ac2b7f6

pending-ci: gate

R12-SEAM-solver-tank-credit, r5, stacked on 00adb22c. A delta review from 3bc41d87: one commit, one line of `optimizer.py` and one check in `tests/features_plan.py`. The block is repaired. What I accepted in r4 stands, as nothing else moved.

## Correction of my last verdict

I wrote that the second descent at 21.3 C was stuck. That was wrong, and the author found the real cause. I printed the value the descent carried and did not score its plan. Scored at 3bc41d87, three results in that cell carry another plan's value: 211.372 for a plan worth 154.676, 146.887 for 146.913, and 183.315 for **124.780**. The good plan was there and was thrown away. After a failed line search L-BFGS-B returns one point and the value of another.

## The repair

`_multi_start_minimize` already scores each end on the objective to choose among them; its result now carries that score. `descend_quietened` is the only place in the integration that reads the field, which I searched for, so no solve without a serving arm's cap round can change.

- **The cell:** 21.3 C at 0.5/1.5 with the 55 C limit goes from 146.37 and 42.73 SEK to 122.93 and 28.57 SEK, with no heat after the last hot-water charge and no miss.
- **The other 19 cells** ship the same plan as at 3bc41d87, by hash, and none of the 20 misses hot water (ev/cells-and-trace.txt).
- **Seven ceilings beside them** (21.25 to 22.5 C) read 28.5 to 28.6 SEK, as before.
- **The new check** needs no particular machine. I ran its stand-in on both trees: at 3bc41d87 it keeps the wrong plan in one of its two cases and carries the wrong value in both, here both cases give the lower plan and its own score.
- **Time:** 1.6 to 7.7 s of CPU per solve here, against 1.7 to 7.4 at 3bc41d87, on a loaded machine. One line of bookkeeping cannot cost time by itself. The body's paired reading in the cloud is still to come.

The body names the cause, the figures and the new head.

## Notes

- Starting the second descent at 0.9 of the quiet plan, which I had proposed as the repair, is not needed for it. It still found a lower objective in all eleven ceilings I tried, by 0.3 to 2.6, and 0.2 to 0.5 SEK of the 28.6. That is an improvement of the search, not this fault. Carry: R12-CLASS-CLOSE-PRODUCT
- The note on the join with batch C in the last verdict stands: `_relaxed_plans` calls `_descend` through an inner function, which has to change with it. Carry: R12-SEAM-solver-tank-credit

## Not run

`tests/features_plan.py` as a script, `tests/features.py`, `tests/entities.py`, `tests/stress.py`, `tests/backtest.py`, `tests/structure.py` and the mutants. Owed by the cloud as well: the author's 20 cells and 31 houses against 00adb22c and 3bc41d87, with the time bar.

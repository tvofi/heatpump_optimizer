INCOMPLETE. One question, below; everything else goes on while you answer. Head `14d7bcdc1287491390092d9e328a165c101d7b21`.

The lines are paid: the choice between the values moved beside its state (`FeedbackRun.placed`). `module_excess_loc` is 16663; the merge base's budget is 16677. 300 cells: no figure moved.

## The question: 14 of the 6912 cells (stops at 2 K or more), full grid, hysteresis not read

The 1000-cell sample was clean at 8 minutes; the full grid is not quite. They are three situations, each repeated over hysteresis or minimum power:

| cells | situation | here | merge base |
|---|---|---|---|
| 6 | step 0.5, sensor 0.1, offset 0.5, plan 1.5, a stop the set-point did not cause | 5.07 kWh, 55 | 3.87 kWh, 53 |
| 6 | step 1, sensor 1, offset -0.5, plan 1.5, meter at 0 kW for 6 minutes | 4.45 kWh, 54 | 3.68 kWh, 54 |
| 2 | step 2, sensor 1, offset -0.5, minimum 1, plan 0 or 0.5, pump stops at exactly 2 K, after a restart | one start, 2.81 kWh | no start, 2.82 kWh |

In the first the safety bit is set by the stop, and the merge base's rounding then settles one step higher than it did there. In the third 1 K of depth, 0.5 K of sensor rounding and 0.5 K of offset make exactly the 2 K.
All 6912 cells together: 27518 kWh against 30570. Without the hold on raises: 0 of 6912 broken, 27538 kWh.

Writes against energy, reporting house (first hour, offset 0 and 0.8), and broken cells in a fixed sample of 745 such cells:

| raise waits | writes an hour | kWh | broken: energy, starts |
|---|---|---|---|
| 0 min | 53, 36 | 0.72, 1.24 | 0, 0 |
| 3 min | 24, 15 | 0.63, 1.23 | 0, 0 |
| 5 min | 16, 12 | 0.62, 1.23 | 3, 0 |
| 7 min | 14, 12 | 0.60, 1.23 | 3, 0 |
| **8 min** | 12, 8 | 0.59, 1.22 | 0, 0 |
| 10 min | 9, 8 | 0.58, 1.22 | 2, 0 |
| 12 min | 9, 8 | 0.58, 1.22 | 0, 0 |

The broken cells come and go with the wait, so they are chance settling at a neighbouring step, not a trend. I recommend keeping 8 minutes and naming the 14 cells in the body. Or 3 minutes: twice the writes, and not measured on the full grid.

Pumps that stop at 0.5 K (2304 cells): 103 start two or more times more, 711 once more, 108 use more energy, 17 reach the ceiling where the merge base does not; 9574 kWh against 10093. You accepted this kind on `41b382a9`.

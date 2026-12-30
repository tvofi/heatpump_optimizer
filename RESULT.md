VERDICT: DONE -- shoulder/1z/space BRANCH, flat/1z/dhw BRANCH, light_new/winter OLDER

# measure-brc-three-limits

Box: Intel Xeon @ 2.30GHz, 4 cores, 1 thread per core (not the 2.60GHz box of the red run). Python 3.14.7, numpy 2.5.5, scipy 1.18.1. BLAS: OpenBLAS (numpy 0.3.31.dev, scipy 0.3.34), kernel Haswell (the environment sets OPENBLAS_CORETYPE=Haswell), 4 threads. Load average about 1: one measuring process at a time.

Trees: head, head2 = two checkouts of 22fe976d3a (the null control); pbase = 820242c65b, the commit 9ce7f4fa63's RESULT says its patch applies to; patched = pbase + that patch.diff; old = 2ac50c3b08; main = 5f85c2f174. 11 interleaved repeats, one process per tree per repeat, a reference solve before every solve, each tree's own stress.py (build_case, Calibration window 7, scenario_budget). Harness in harness/, raw readings in out/.

| scenario | tree | n | times reference: median (min-max) | CPU ms: median (min-max) | evaluations | simulate steps | objective | recorded x3 limit | reps over limit |
|---|---|---|---|---|---|---|---|---|---|
| shoulder/1z/space | head | 11 | 39.4 (26.7-64.3) | 955.6 (871.5-1458.9) | 898 | 4052640 | 5.730762 | 37.1 | 9 |
| shoulder/1z/space | head2 | 11 | 41.2 (27.9-57.3) | 1146.4 (889.5-1348.2) | 898 | 4052640 | 5.730762 | 37.1 | 8 |
| shoulder/1z/space | pbase | 11 | 43.0 (27.2-61.6) | 1029.2 (885.0-1376.0) | 910 | 3940992 | 5.730741 | 37.1 | 9 |
| shoulder/1z/space | patched | 11 | 37.6 (29.2-49.8) | 879.2 (764.6-1128.9) | 910 | 3940992 | 5.730741 | 37.1 | 6 |
| shoulder/1z/space | old | 11 | 18.3 (11.5-26.1) | 487.9 (422.3-833.9) | 536 | 2404704 | 5.730862 | 37.1 | 0 |
| shoulder/1z/space | main | 11 | 19.8 (14.5-27.3) | 521.9 (420.1-670.1) | 536 | 2404704 | 5.730862 | 37.1 | 0 |
| flat/1z/dhw | head | 11 | 54.4 (37.4-65.0) | 1261.0 (1197.3-1502.3) | 1032 | 4640408 | 91.381621 | 49.4 | 9 |
| flat/1z/dhw | head2 | 11 | 52.7 (36.7-68.3) | 1413.4 (1108.8-1708.4) | 1032 | 4640408 | 91.381621 | 49.4 | 7 |
| flat/1z/dhw | pbase | 11 | 60.7 (36.0-72.3) | 1427.6 (1228.8-1619.5) | 1038 | 4640408 | 91.382063 | 49.4 | 9 |
| flat/1z/dhw | patched | 11 | 47.6 (39.2-64.6) | 1140.9 (990.0-1464.7) | 1038 | 4640408 | 91.382063 | 49.4 | 4 |
| flat/1z/dhw | old | 11 | 35.6 (25.4-42.7) | 948.6 (743.3-1456.3) | 850 | 3811448 | 91.392791 | 49.4 | 0 |
| flat/1z/dhw | main | 11 | 36.5 (27.2-43.5) | 892.6 (793.5-1069.5) | 850 | 3811448 | 91.392791 | 49.4 | 0 |
| light_new/winter | head | 11 | 70.8 (43.2-91.0) | 1656.2 (1447.6-2139.9) | 1426 | 6292372 | 32.193687 | 55.0 | 10 |
| light_new/winter | head2 | 11 | 76.5 (48.5-92.7) | 1814.0 (1495.0-2450.8) | 1426 | 6292372 | 32.193687 | 55.0 | 9 |
| light_new/winter | pbase | 11 | 71.3 (47.4-86.3) | 1779.8 (1509.5-1987.6) | 1426 | 6292372 | 32.193687 | 55.0 | 8 |
| light_new/winter | patched | 11 | 65.8 (48.7-82.8) | 1573.2 (1341.7-1890.9) | 1426 | 6292372 | 32.193687 | 55.0 | 10 |
| light_new/winter | old | 11 | 60.0 (48.3-73.9) | 1677.9 (1358.4-2192.9) | 1596 | 7236680 | 32.249281 | 55.0 | 8 |
| light_new/winter | main | 11 | 64.4 (47.3-82.0) | 1662.2 (1378.2-1994.5) | 1596 | 7236680 | 32.249281 | 55.0 | 10 |
| heavy_old/winter | head | 11 | 53.4 (38.5-62.5) | 1260.1 (1014.1-1474.2) | 976 | 4182085 | 175.251642 | 70.2 | 0 |
| heavy_old/winter | head2 | 11 | 46.2 (36.6-62.7) | 1239.9 (1025.6-1483.4) | 976 | 4182085 | 175.251642 | 70.2 | 0 |
| heavy_old/winter | pbase | 11 | 56.5 (34.6-66.2) | 1369.9 (1174.0-1521.5) | 976 | 4182085 | 175.251642 | 70.2 | 0 |
| heavy_old/winter | patched | 11 | 46.4 (26.5-58.7) | 1068.3 (903.9-1378.5) | 976 | 4182085 | 175.251642 | 70.2 | 0 |
| heavy_old/winter | old | 11 | 30.6 (17.7-39.6) | 840.6 (714.5-1079.2) | 776 | 3512072 | 175.230454 | 70.2 | 0 |
| heavy_old/winter | main | 11 | 33.0 (24.7-45.3) | 867.9 (767.1-1083.7) | 776 | 3512072 | 175.230454 | 70.2 | 0 |
| shoulder/cycle | head | 11 | 107.0 (84.7-150.7) | 2663.9 (2115.4-3454.5) | 1626 | 6585313 | 14.533195 | 239.0 | 0 |
| shoulder/cycle | head2 | 11 | 91.3 (66.7-134.1) | 2346.4 (2115.6-3141.3) | 1626 | 6585313 | 14.533195 | 239.0 | 0 |
| shoulder/cycle | pbase | 11 | 105.9 (75.6-131.0) | 2599.4 (2306.4-3173.0) | 1762 | 7013665 | 14.533019 | 239.0 | 0 |
| shoulder/cycle | patched | 11 | 93.7 (72.0-125.5) | 2428.1 (2137.3-2941.4) | 1762 | 7013665 | 14.533019 | 239.0 | 0 |
| shoulder/cycle | old | 11 | 115.6 (59.3-135.3) | 2859.5 (2501.4-3382.9) | 1398 | 5354977 | 14.536555 | 239.0 | 0 |
| shoulder/cycle | main | 11 | 151.1 (124.0-196.2) | 4689.5 (3772.5-5133.6) | 2280 | 9445057 | 14.536555 | 239.0 | 0 |
| typical_slab/winter | head | 11 | 8.1 (6.5-9.5) | 197.0 (160.2-237.8) | 72 | 288680 | 87.433007 | 12.6 | 0 |
| typical_slab/winter | head2 | 11 | 7.4 (5.5-9.6) | 200.9 (160.2-248.0) | 72 | 288680 | 87.433007 | 12.6 | 0 |
| typical_slab/winter | pbase | 11 | 7.2 (5.9-9.0) | 198.8 (160.4-235.1) | 72 | 288680 | 87.433007 | 12.6 | 0 |
| typical_slab/winter | patched | 11 | 6.6 (4.5-8.9) | 177.2 (151.6-224.8) | 72 | 288680 | 87.433007 | 12.6 | 0 |
| typical_slab/winter | old | 11 | 6.2 (4.8-8.8) | 175.8 (143.7-208.8) | 76 | 307304 | 87.447714 | 12.6 | 0 |
| typical_slab/winter | main | 11 | 6.2 (5.4-8.6) | 186.7 (147.4-223.9) | 76 | 307304 | 87.447714 | 12.6 | 0 |

Null control (head2 against head, median of paired CPU ratios): 1.083, 1.048, 1.092 on the three red scenarios, 1.001-1.032 on the controls. Differences under about 10 % are not resolved here. The reference itself ranged 22.3-46.8 ms (median about 23.5), so single ratios swing widely; raw CPU time is steadier.

## Per scenario

- **shoulder/1z/space: BRANCH.** Limit 37.1. Median 39.4 (head2 41.2) against 18.3 at old and 19.8 at main; over the limit in 9 and 8 of 11 readings at head, 0 at old and main. CPU is 1.94x old (paired). The margin over the limit at head is about 6 %, inside the noise, so green or red at head depends on the reading; the near doubling does not.
- **flat/1z/dhw: BRANCH.** Limit 49.4. Median 54.4 (head2 52.7) against 35.6 old, 36.5 main; over in 9 and 7 of 11 at head, 0 at old and main. CPU 1.45x old (paired).
- **light_new/winter: OLDER.** Limit 55.0. It is already over at 2ac50c3b08 (median 60.0, 8 of 11) and 5f85c2f174 (64.4, 10 of 11). Head's median is 70.8 (head2 76.5), but raw CPU is 1.066x old (paired), inside the null band: the higher ratio is not resolved as a real cost. That the red run's box reads it over for old code too is inferred from this box, not measured there.

Question 3: at 2ac50c3b08 and 5f85c2f174 only light_new/winter exceeds its own limit (by median).

Beside the three: heavy_old/winter costs 1.54x old at head, still under its limit. shoulder/cycle at main 5f85c2f174 runs 2280 evaluations against 1398 at old (CPU 1.59x), under its limit. patched against pbase lowers flat/1z/dhw from 60.7 to 47.6 and shoulder/1z/space from 43.0 to 37.6.

## Question 4: more evaluations or dearer ones (head against old)

| scenario | evaluations | CPU ms per evaluation | ns per simulate step |
|---|---|---|---|
| shoulder/1z/space | 898 / 536 = 1.68x | 1.06 / 0.91 = 1.17x | 236 / 203 = 1.16x |
| flat/1z/dhw | 1032 / 850 = 1.21x | 1.22 / 1.12 = 1.09x | 272 / 249 = 1.09x |
| light_new/winter | 1426 / 1596 = 0.89x | 1.16 / 1.05 = 1.10x | 263 / 232 = 1.14x |

(From medians of CPU ms. shoulder is mostly more evaluations; flat is more evaluations plus somewhat dearer ones; light_new runs fewer, dearer ones that about cancel.)

## Question 4: where the time goes at 22fe976d3a (one profiled solve; full top 12 by cumulative and by own time in out/prof-head.txt and prof-old.txt)

The top 12 by cumulative time is the call chain from build_case down to the descent, so the split below is by own time.

| function (own seconds, head) | shoulder/1z/space (of 1.97) | flat/1z/dhw (of 2.57) | light_new/winter (of 2.57) |
|---|---|---|---|
| zone_physics._direct_span | 0.201 | 0.246 | 0.255 |
| zone_physics.step_nodes | 0.153 | 0.185 | 0.184 |
| zone_physics._stood | 0.112 | 0.139 | 0.140 |
| zone_physics._run_span (own) | 0.097 | 0.120 | 0.117 |
| numpy c_einsum | 0.096 | 0.116 | 0.113 |
| valve_store.buffer_loss_kw | 0.092 | 0.112 | 0.114 |
| thermal_model._batch_cop | 0.075 | 0.093 | 0.089 |
| numpy ufunc reduce | 0.065 | 0.079 | 0.077 |
| _run_span, cumulative | 0.986 | 1.201 | 1.247 |
| old's walk, _batch_single_direct, cumulative (of the old solve) | 0.315 of 0.60 | 0.517 of 1.18 | 1.323 of 2.61 |

## Not measured

stress.py was not run end to end, and its 3 re-solve confirmation was not replayed. Nothing was run on the 2.60GHz box, with another BLAS kernel or with one BLAS thread. The profile is one solve per scenario and tree, at head and old only. Cores were not pinned.

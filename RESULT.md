VERDICT: DONE -- no scenario is over its own recorded limit at 948da55b12 by the median of 11: all seven measured are WITHIN, so no value needs raising on this box

# measure-brc-frozen

Box: Intel(R) Xeon(R) Processor @ 2.10GHz, 4 cores. Python 3.14.7, numpy 2.5.5, scipy 1.18.1. BLAS: OpenBLAS, kernel Haswell (the environment sets OPENBLAS_CORETYPE=Haswell). Load average during the 11 repeats 0.8-1.4 (per run in out/drive.log); 2.6 at the end of the whole stress.py run.

Trees: head, head2 = two checkouts of 948da55b12 (null control); before = 22fe976d3a; old = 2ac50c3b08; main = dfbf802919. 11 repeats, one process per tree in turn, a reference solve before every solve. Harness of 0dd01c31eeb9 with only the tree list changed (drive.sh, table.py's name list). summer/1z/space/valve was measured in a second drive right after, by a copy of worker.py with the label list swapped (harness/worker-extra.py).

## Verdict per scenario (head, against recorded x3)

| scenario | verdict | limit | median head (head2) | highest of head's 11 | highest / 3 | recorded now | over, head / head2 |
|---|---|---|---|---|---|---|---|
| shoulder/1z/space | WITHIN | 37.08 | 24.5 (21.6) | 33.98 | 11.33 | 12.36 | 0 / 0 |
| flat/1z/dhw | WITHIN | 49.44 | 29.3 (30.2) | 39.53 | 13.18 | 16.48 | 0 / 0 |
| light_new/winter | WITHIN | 54.96 | 40.1 (41.1) | 55.89 | 18.63 | 18.32 | 1 / 0 |
| heavy_old/winter (control) | WITHIN | 70.17 | 39.3 (35.6) | 41.72 | 13.91 | 23.39 | 0 / 0 |
| shoulder/cycle (control) | WITHIN | 238.95 | 66.8 (65.0) | 78.25 | 26.08 | 79.65 | 0 / 0 |
| typical_slab/winter (in the harness) | WITHIN | 12.60 | 6.4 (6.2) | 7.44 | 2.48 | 4.20 | 0 / 0 |
| summer/1z/space/valve (extra) | WITHIN, margin 2 % | 4.62 | 4.51 (4.55) | 5.90 | 1.97 | 1.54 | 3 / 5 |

"highest / 3" is shown for every row because the brief asks it only for a scenario over its limit, and there is none. light_new/winter's single reading over (55.89, load 1.26) is its highest. summer/1z/space/valve is a 0.13 s solve whose readings cross the limit on every tree (before 5, old 2, main 2 of 11): a single reading of it can go red while the median does not.

## Part 1: tests/stress.py whole, once, at head

It reports NO scenario over its own recorded limit and NONE stale-cheap (its rule is cheaper than recorded by more than 3.5x): "no scenario exceeds its own recorded cost by the budget factor", "no scenario got dramatically cheaper without a re-record". 6 of 140 checks FAIL, rc=1, none a per-scenario time limit: the softplus-threshold evaluation check on shoulder/tariff+pv+cycle (3450 against 3774 hinge, needs <= 0.9x); the whole-solve CPU channel, the production-call, warm production-call and warm solver-work coverage floors and the solver-work floor (all 0 judged: 54 of 54 scenarios re-planned against origin/main dfbf802919). Log: out/stress-head.log.

stress.py prints no per-scenario ratio, so "below a third of its limit" was read from one extra reading of all 54 (harness/all.py, out/all-head.log; single readings, not medians):

Over the limit in that reading: summer/1z/space/valve 5.0/4.6

Below a third of the limit (ratio / limit = share):

- winter/1z/space: 1.3 / 5.1 = 0.258
- winter/1z/dhw: 3.8 / 18.0 = 0.211
- winter/2z/space: 29.6 / 146.5 = 0.202
- winter/2z/dhw: 49.6 / 157.5 = 0.315
- winter_extreme/2z/space: 42.8 / 190.2 = 0.225
- winter_extreme/2z/dhw: 64.2 / 198.6 = 0.323
- winter_mild/2z/space: 47.9 / 162.1 = 0.296
- shoulder/2z/space: 32.8 / 143.1 = 0.229
- shoulder/2z/dhw: 50.3 / 190.0 = 0.265
- summer/2z/space: 1.9 / 7.2 = 0.262
- summer_negative/2z/space: 1.8 / 7.3 = 0.248
- flat/2z/space: 47.6 / 189.8 = 0.251
- flat/2z/dhw: 50.2 / 161.1 = 0.312
- winter/cycle: 74.8 / 253.4 = 0.295
- winter/pv+cycle: 87.3 / 262.4 = 0.333
- winter/tariff+cycle: 122.2 / 687.5 = 0.178
- winter/tariff+pv+cycle: 113.0 / 699.3 = 0.162
- shoulder/cycle: 68.2 / 239.0 = 0.286
- shoulder/pv: 85.3 / 310.3 = 0.275
- shoulder/pv+cycle: 85.3 / 464.5 = 0.184
- shoulder/tariff: 72.7 / 290.7 = 0.250
- shoulder/tariff+cycle: 101.1 / 762.9 = 0.132
- shoulder/tariff+pv: 87.0 / 602.0 = 0.145
- shoulder/tariff+pv+cycle: 152.2 / 728.6 = 0.209
- summer/2z/space/valve-direct-slab: 6.5 / 27.5 = 0.238

## Part 2: the table


| scenario | tree | n | times reference: median (min-max) | CPU ms: median (min-max) | evaluations | simulate steps | objective | recorded x3 limit | reps over limit |
|---|---|---|---|---|---|---|---|---|---|
| shoulder/1z/space | head | 11 | 24.5 (14.5-34.0) | 781.3 (700.9-847.1) | 910 | 3940992 | 5.730741 | 37.1 | 0 |
| shoulder/1z/space | head2 | 11 | 21.6 (14.6-31.6) | 765.5 (707.3-989.6) | 910 | 3940992 | 5.730741 | 37.1 | 0 |
| shoulder/1z/space | before | 11 | 37.6 (24.1-72.5) | 1104.7 (1039.5-1500.5) | 898 | 4052640 | 5.730762 | 37.1 | 6 |
| shoulder/1z/space | old | 11 | 19.7 (18.3-26.4) | 539.2 (510.7-596.6) | 536 | 2404704 | 5.730862 | 37.1 | 0 |
| shoulder/1z/space | main | 11 | 18.9 (9.7-23.5) | 544.1 (510.5-646.9) | 536 | 2404704 | 5.730862 | 37.1 | 0 |
| flat/1z/dhw | head | 11 | 29.3 (19.7-39.5) | 930.5 (815.4-1097.1) | 874 | 3908024 | 91.423346 | 49.4 | 0 |
| flat/1z/dhw | head2 | 11 | 30.2 (19.6-39.2) | 919.9 (854.4-1033.3) | 874 | 3908024 | 91.423346 | 49.4 | 0 |
| flat/1z/dhw | before | 11 | 49.3 (30.2-68.0) | 1511.5 (1359.0-1689.5) | 1032 | 4640408 | 91.381621 | 49.4 | 5 |
| flat/1z/dhw | old | 11 | 37.6 (33.2-49.5) | 978.9 (929.7-1262.1) | 850 | 3811448 | 91.392791 | 49.4 | 1 |
| flat/1z/dhw | main | 11 | 33.7 (17.6-40.1) | 962.0 (880.6-1103.3) | 850 | 3811448 | 91.392791 | 49.4 | 0 |
| light_new/winter | head | 11 | 40.1 (25.3-55.9) | 1278.1 (1132.3-1447.5) | 1208 | 5489672 | 32.557876 | 55.0 | 1 |
| light_new/winter | head2 | 11 | 41.1 (26.6-50.9) | 1206.1 (1141.1-1361.6) | 1208 | 5489672 | 32.557876 | 55.0 | 0 |
| light_new/winter | before | 11 | 65.7 (35.8-97.2) | 1922.3 (1767.0-2434.3) | 1426 | 6292372 | 32.193687 | 55.0 | 9 |
| light_new/winter | old | 11 | 63.9 (53.2-80.1) | 1771.0 (1496.8-1977.4) | 1596 | 7236680 | 32.249281 | 55.0 | 10 |
| light_new/winter | main | 11 | 62.6 (31.3-70.2) | 1755.2 (1617.0-2015.3) | 1596 | 7236680 | 32.249281 | 55.0 | 9 |
| heavy_old/winter | head | 11 | 39.3 (29.4-41.7) | 1152.7 (914.4-1248.6) | 978 | 4457605 | 175.599982 | 70.2 | 0 |
| heavy_old/winter | head2 | 11 | 35.6 (24.7-40.7) | 1030.4 (905.9-1160.5) | 978 | 4457605 | 175.599982 | 70.2 | 0 |
| heavy_old/winter | before | 11 | 46.4 (37.0-55.4) | 1361.5 (1175.0-1643.5) | 976 | 4182085 | 175.251642 | 70.2 | 0 |
| heavy_old/winter | old | 11 | 35.2 (29.3-43.9) | 927.9 (829.4-1143.3) | 776 | 3512072 | 175.230454 | 70.2 | 0 |
| heavy_old/winter | main | 11 | 32.6 (23.7-35.9) | 903.4 (846.6-1015.8) | 776 | 3512072 | 175.230454 | 70.2 | 0 |
| shoulder/cycle | head | 11 | 66.8 (58.7-78.2) | 2017.8 (1839.4-2335.9) | 1626 | 6585409 | 14.533195 | 239.0 | 0 |
| shoulder/cycle | head2 | 11 | 65.0 (49.3-73.3) | 1890.0 (1697.6-2094.2) | 1626 | 6585409 | 14.533195 | 239.0 | 0 |
| shoulder/cycle | before | 11 | 97.1 (62.4-116.1) | 2752.4 (2617.2-3187.0) | 1626 | 6585313 | 14.533195 | 239.0 | 0 |
| shoulder/cycle | old | 11 | 106.5 (97.5-128.6) | 3019.2 (2760.7-3647.3) | 1398 | 5354977 | 14.536555 | 239.0 | 0 |
| shoulder/cycle | main | 11 | 116.3 (103.0-130.5) | 3224.1 (2971.7-3681.5) | 1526 | 5960065 | 14.536555 | 239.0 | 0 |
| typical_slab/winter | head | 11 | 6.4 (5.9-7.4) | 183.0 (165.6-254.3) | 72 | 292328 | 87.833975 | 12.6 | 0 |
| typical_slab/winter | head2 | 11 | 6.2 (5.6-8.2) | 178.6 (156.9-233.5) | 72 | 292328 | 87.833975 | 12.6 | 0 |
| typical_slab/winter | before | 11 | 7.2 (6.8-8.8) | 203.5 (189.0-253.9) | 72 | 288680 | 87.433007 | 12.6 | 0 |
| typical_slab/winter | old | 11 | 6.4 (6.1-10.2) | 185.3 (172.1-290.6) | 76 | 307304 | 87.447714 | 12.6 | 0 |
| typical_slab/winter | main | 11 | 6.9 (6.4-9.9) | 196.7 (177.2-275.2) | 76 | 307304 | 87.447714 | 12.6 | 0 |

reference CPU ms (the unit), median (min-max) per tree:
head 29.0 (20.6-49.4)
head2 28.7 (23.2-49.4)
before 28.1 (20.7-50.3)
old 28.0 (20.7-28.8)
main 27.8 (27.5-55.1)

median of per-repeat paired CPU ratios (tree / old, tree / head):
shoulder/1z/space head /old 1.373  /head 1.000
shoulder/1z/space head2 /old 1.430  /head 0.991
shoulder/1z/space before /old 2.134  /head 1.483
shoulder/1z/space old /old 1.000  /head 0.728
shoulder/1z/space main /old 1.021  /head 0.699
flat/1z/dhw head /old 0.902  /head 1.000
flat/1z/dhw head2 /old 0.912  /head 0.972
flat/1z/dhw before /old 1.489  /head 1.660
flat/1z/dhw old /old 1.000  /head 1.109
flat/1z/dhw main /old 0.989  /head 1.042
light_new/winter head /old 0.732  /head 1.000
light_new/winter head2 /old 0.697  /head 1.000
light_new/winter before /old 1.194  /head 1.589
light_new/winter old /old 1.000  /head 1.366
light_new/winter main /old 0.986  /head 1.373
heavy_old/winter head /old 1.177  /head 1.000
heavy_old/winter head2 /old 1.092  /head 0.948
heavy_old/winter before /old 1.445  /head 1.164
heavy_old/winter old /old 1.000  /head 0.849
heavy_old/winter main /old 0.973  /head 0.794
shoulder/cycle head /old 0.670  /head 1.000
shoulder/cycle head2 /old 0.630  /head 1.000
shoulder/cycle before /old 0.917  /head 1.352
shoulder/cycle old /old 1.000  /head 1.492
shoulder/cycle main /old 1.050  /head 1.628
typical_slab/winter head /old 1.015  /head 1.000
typical_slab/winter head2 /old 0.964  /head 0.967
typical_slab/winter before /old 1.098  /head 1.097
typical_slab/winter old /old 1.000  /head 0.985
typical_slab/winter main /old 1.031  /head 1.043

## summer/1z/space/valve, per tree

```
## summer/1z/space/valve: limit 4.62, recorded 1.54, head median 4.51 -> WITHIN
  head sorted: 3.30 4.38 4.39 4.43 4.51 4.51 4.52 4.60 4.79 4.87 5.90
  head load after each (same order): 1.20 1.08 1.34 1.09 1.31 1.40 1.22 1.24 1.37 1.26 1.10
  head2 sorted: 3.05 4.12 4.39 4.47 4.49 4.55 4.73 5.09 5.30 5.49 5.61
  head2 load after each (same order): 1.37 1.22 1.10 1.31 1.09 1.40 1.28 1.08 1.19 1.24 1.26
  head highest 5.90; /3 = 1.97; over limit: head 3/11, head2 5/11, before 5/11, old 2/11, main 2/11
  head: ratio median 4.51 (3.30-5.90) CPU ms 126.7 (120.1-143.7) evals [30] steps [103968] objective 9124.553009
  head2: ratio median 4.55 (3.05-5.61) CPU ms 135.3 (122.1-155.4) evals [30] steps [103968] objective 9124.553009
  before: ratio median 4.55 (2.57-6.02) CPU ms 132.4 (121.4-170.1) evals [30] steps [103968] objective 9124.553009
  old: ratio median 3.90 (2.13-4.70) CPU ms 95.7 (89.0-129.4) evals [30] steps [103968] objective 9179.347750
  main: ratio median 3.58 (1.84-4.77) CPU ms 95.6 (90.1-175.2) evals [30] steps [103968] objective 9179.347750
```

## Part 3: the 11 readings, sorted, with the load beside each

```
## shoulder/1z/space: limit 37.08, recorded 12.36, head median 24.54 -> WITHIN
  head sorted: 14.46 16.50 16.72 17.91 18.62 24.54 27.95 28.42 30.59 31.96 33.98
  head load after each (same order): 1.05 0.98 1.27 0.96 0.92 1.20 1.07 0.99 0.95 0.93 1.26
  head2 sorted: 14.59 17.22 17.36 18.58 20.71 21.55 26.31 27.06 28.16 31.36 31.64
  head2 load after each (same order): 1.17 0.97 1.23 0.97 0.99 0.81 1.24 0.92 1.06 0.94 0.99
  head highest 33.98; /3 = 11.33; over limit: head 0/11, head2 0/11, before 6/11, old 0/11, main 0/11
## flat/1z/dhw: limit 49.44, recorded 16.48, head median 29.29 -> WITHIN
  head sorted: 19.68 19.69 19.98 22.80 26.72 29.29 31.53 34.95 36.58 37.84 39.53
  head load after each (same order): 1.27 1.05 0.96 0.92 0.98 1.20 0.99 0.93 1.07 0.95 1.26
  head2 sorted: 19.57 20.13 21.32 21.33 22.17 30.16 30.32 31.12 32.07 33.36 39.20
  head2 load after each (same order): 1.17 0.97 1.23 0.97 0.99 0.92 1.24 0.94 0.81 1.06 0.99
  head highest 39.53; /3 = 13.18; over limit: head 0/11, head2 0/11, before 5/11, old 1/11, main 0/11
## light_new/winter: limit 54.96, recorded 18.32, head median 40.07 -> WITHIN
  head sorted: 25.29 28.05 28.26 33.77 34.28 40.07 40.37 45.35 45.81 51.31 55.89
  head load after each (same order): 1.27 0.96 1.05 0.98 0.92 1.07 1.20 0.93 0.99 0.95 1.26
  head2 sorted: 26.63 27.22 27.47 28.48 32.09 41.08 41.15 42.00 42.29 45.73 50.91
  head2 load after each (same order): 1.17 0.99 1.23 0.97 0.97 0.92 0.94 0.81 1.24 1.06 0.99
  head highest 55.89; /3 = 18.63; over limit: head 1/11, head2 0/11, before 9/11, old 10/11, main 9/11
## heavy_old/winter: limit 70.17, recorded 23.39, head median 39.34 -> WITHIN
  head sorted: 29.39 31.99 32.49 34.82 37.11 39.34 39.79 39.94 40.10 40.72 41.72
  head load after each (same order): 0.98 1.05 1.20 1.07 1.26 0.96 0.93 0.95 0.92 0.99 1.27
  head2 sorted: 24.72 25.78 27.28 31.56 33.94 35.64 35.78 36.93 38.56 39.03 40.67
  head2 load after each (same order): 0.97 0.97 0.99 1.23 1.17 1.06 1.24 0.94 0.81 0.92 0.99
  head highest 41.72; /3 = 13.91; over limit: head 0/11, head2 0/11, before 0/11, old 0/11, main 0/11
## shoulder/cycle: limit 238.95, recorded 79.65, head median 66.79 -> WITHIN
  head sorted: 58.70 62.25 62.65 65.35 66.37 66.79 69.04 69.92 72.14 72.92 78.25
  head load after each (same order): 0.98 0.96 0.99 1.20 0.93 1.26 0.92 0.95 1.07 1.27 1.05
  head2 sorted: 49.32 57.71 60.20 62.09 63.65 64.96 65.20 66.15 66.57 71.57 73.32
  head2 load after each (same order): 0.97 0.99 1.23 1.17 0.92 0.97 1.24 0.99 0.94 0.81 1.06
  head highest 78.25; /3 = 26.08; over limit: head 0/11, head2 0/11, before 0/11, old 0/11, main 0/11
## typical_slab/winter: limit 12.60, recorded 4.2, head median 6.39 -> WITHIN
  head sorted: 5.92 5.94 6.05 6.24 6.28 6.39 6.43 6.49 7.32 7.35 7.44
  head load after each (same order): 0.93 0.96 1.07 1.26 0.99 0.98 1.05 1.27 1.20 0.92 0.95
  head2 sorted: 5.57 5.82 5.85 6.01 6.20 6.22 6.27 6.39 6.54 7.71 8.24
  head2 load after each (same order): 1.23 0.99 0.97 1.24 0.99 0.92 0.94 0.97 0.81 1.17 1.06
  head highest 7.44; /3 = 2.48; over limit: head 0/11, head2 0/11, before 0/11, old 0/11, main 0/11
```

## Not measured

No scenario beyond these seven got 11 repeats; the other 47 have the single reading of harness/all.py and stress.py's own pass. Nothing was run on another box (the red run's was a different CPU model), with another BLAS kernel or thread count, and cores were not pinned. stress.py was run once. No profile.

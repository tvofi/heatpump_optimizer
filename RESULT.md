VERDICT: FAILED -- python3 tests/stress.py exited rc=1 in both runs ("5 of 140 STRESS CHECKS FAILED")

Tree: d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc (preview of Batch R + Combi), checked out alone on the cloud seat.
Environment: /opt/hpo/venv-ci python 3.14.7, numpy 2.5.5. venv-ci has no homeassistant by design; the run used PYTHONPATH=tests/hastub, the stub route tests/stress.py:3 documents. A first attempt without it failed at tests/harness.py:38 (ModuleNotFoundError: homeassistant) and is not a result.

Runs (sequential, nothing else on the machine):
- Run A: GOLDEN_REF=dfbf802919299ce411797f86236c64797bddbb83 (main). rc=1. Last line: `5 of 140 STRESS CHECKS FAILED`
- Run B: GOLDEN_REF=2ac50c3b08. rc=1. Last line: `5 of 140 STRESS CHECKS FAILED`

## FAIL lines (verbatim, in full)

Both runs:

```
  FAIL the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01)  [0 of 0 judged]
  FAIL the production-call check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter, light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/valve-direct-slab, summer/2z/space/wood-two-tank, typical_slab/winter, winter/1z/space/pin-off, winter/pv, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
  FAIL the warm production-call check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter, light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/valve-direct-slab, summer/2z/space/wood-two-tank, typical_slab/winter, winter/1z/space/pin-off, winter/pv, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
  FAIL the solver-work check still covers most of the sweep  [only 0 of 54 scenarios are judged, against a floor of 40: 54 were re-planned by this branch and 0 have no baseline solve (each printed above with both objectives). Those are properties of this diff, not of the runner -- the baseline solved the same scenarios on this same machine minutes ago -- so the golden drift gate is where a deliberate one is claimed, and this floor is the statement that so many of them leave the work check covering less than most of the sweep -- a statement about THIS DIFF, the same population tests/env_drift.py already makes a branch claim about. There is no environment variable that reaches this floor any more (#387 ruling, comment 5541519696): a branch that re-plans this much on purpose says so in its PR body -- how many plans moved and why -- the way a moved fixture is claimed, rather than reaching for a variable that no longer exists]
```

Run A only (warm solver-work line, differs from Run B):

```
  FAIL the warm solver-work check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter (objective 175.2516406 here vs 175.2304536 at the baseline; 1046 evaluations vs 776), light_new/shoulder (objective 1119.589722 here vs 1131.655897 at the baseline; 26 evaluations vs 402), shoulder/cycle (objective 14.53319456 here vs 14.5365545 at the baseline; 1742 evaluations vs 1706), summer/1z/dhw (objective 6406.43856 here vs 6437.293437 at the baseline; 48 evaluations vs 58), summer/1z/dhw/fuse-cap (objective 6406.50511 here vs 6437.359986 at the baseline; 48 evaluations vs 58), summer/1z/space (objective 6404.765297 here vs 6435.620174 at the baseline; 30 evaluations vs 34), summer/1z/space/valve (objective 9124.553009 here vs 9179.34775 at the baseline; 30 evaluations vs 30), summer/2z/dhw (objective 10515.53267 here vs 10599.64082 at the baseline; 30 evaluations vs 30), summer/2z/dhw/pin-off (objective 10515.53267 here vs 10599.64082 at the baseline; 30 evaluations vs 30), summer/2z/space (objective 10513.85941 here vs 10597.96756 at the baseline; 26 evaluations vs 26), summer/2z/space/valve-direct-slab (objective 14472.4004 here vs 14583.71873 at the baseline; 54 evaluations vs 40), summer/2z/space/wood-two-tank (objective 22415.12636 here vs 22573.29223 at the baseline; 24 evaluations vs 24), typical_slab/winter (objective 87.43300659 here vs 87.44771391 at the baseline; 72 evaluations vs 76), winter/1z/space/pin-off (objective 60.10049226 here vs 60.10427848 at the baseline; 60 evaluations vs 58), winter/pv (objective 87.69171384 here vs 87.79165426 at the baseline; 1792 evaluations vs 1496), winter/pv+cycle (objective 91.66752705 here vs 91.06301333 at the baseline; 2414 evaluations vs 2230), winter/tariff (objective 154.0752705 here vs 152.8829824 at the baseline; 1956 evaluations vs 2432), winter/tariff+cycle (objective 152.7059747 here vs 152.9022817 at the baseline; 2522 evaluations vs 1994), winter/tariff+pv (objective 154.0752705 here vs 152.8829824 at the baseline; 1956 evaluations vs 2432), winter/tariff+pv+cycle (objective 152.7059747 here vs 152.9022817 at the baseline; 2522 evaluations vs 1994)]
```

Run B only (warm solver-work line, differs from Run A):

```
  FAIL the warm solver-work check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter (objective 175.2516406 here vs 175.2304536 at the baseline; 1046 evaluations vs 776), light_new/shoulder (objective 1119.589722 here vs 1131.655897 at the baseline; 26 evaluations vs 402), shoulder/cycle (objective 14.53319456 here vs 14.5365545 at the baseline; 1742 evaluations vs 1578), summer/1z/dhw (objective 6406.43856 here vs 6437.293437 at the baseline; 48 evaluations vs 58), summer/1z/dhw/fuse-cap (objective 6406.50511 here vs 6437.359986 at the baseline; 48 evaluations vs 58), summer/1z/space (objective 6404.765297 here vs 6435.620174 at the baseline; 30 evaluations vs 34), summer/1z/space/valve (objective 9124.553009 here vs 9179.34775 at the baseline; 30 evaluations vs 30), summer/2z/dhw (objective 10515.53267 here vs 10599.64082 at the baseline; 30 evaluations vs 30), summer/2z/dhw/pin-off (objective 10515.53267 here vs 10599.64082 at the baseline; 30 evaluations vs 30), summer/2z/space (objective 10513.85941 here vs 10597.96756 at the baseline; 26 evaluations vs 26), summer/2z/space/valve-direct-slab (objective 14472.4004 here vs 14579.90138 at the baseline; 54 evaluations vs 40), summer/2z/space/wood-two-tank (objective 22415.12636 here vs 22573.29223 at the baseline; 24 evaluations vs 24), typical_slab/winter (objective 87.43300659 here vs 87.44771391 at the baseline; 72 evaluations vs 76), winter/1z/space/pin-off (objective 60.10049226 here vs 60.10427848 at the baseline; 60 evaluations vs 58), winter/pv (objective 87.69171384 here vs 87.77947308 at the baseline; 1792 evaluations vs 1708), winter/pv+cycle (objective 91.66752705 here vs 91.06301333 at the baseline; 2414 evaluations vs 2298), winter/tariff (objective 154.0752705 here vs 153.952412 at the baseline; 1956 evaluations vs 2298), winter/tariff+cycle (objective 152.7059747 here vs 152.8045086 at the baseline; 2522 evaluations vs 2008), winter/tariff+pv (objective 154.0752705 here vs 153.952412 at the baseline; 1956 evaluations vs 2298), winter/tariff+pv+cycle (objective 152.7059747 here vs 152.8045086 at the baseline; 2522 evaluations vs 2008)]
```

Note: the two extractions read the warm-pass FAIL line differently for the baseline figures; the lines above are verbatim from each log as reported. The "here" figures are the same in both runs.

## Scenario table

Time limit: 387x the reference solve (the log's stated per-scenario budget; 15.1 s for Run A, 10.7 s for Run B). Time ratio is printed per scenario only for the worst case; the rest are n/a. Worst-solve CPU: 4816 ms (Run A), 4334 ms (Run B). No scenario is logged over its limit, so no scenario was run three more times. Judged: all 54 re-planned scenarios are unjudged ("re-planned by this branch"), so the solver-work and whole-solve CPU channels judged 0 scenarios.

Columns: evals here / objective here (branch tree); evals and objective at Run A baseline (dfbf8029, main) and Run B baseline (2ac50c3b08).

| scenario | time ratio | limit | evals here | evals main | evals 2ac | obj here | obj main | obj 2ac | judged |
|---|---|---|---|---|---|---|---|---|---|
| flat/1z/dhw | n/a | 387x | 1038 | 850 | 850 | 91.38206349 | 91.39279067 | 91.39279067 | no |
| flat/1z/space | n/a | 387x | 642 | 700 | 700 | 82.45176208 | 82.46331412 | 82.46331412 | no |
| flat/2z/dhw | n/a | 387x | 1634 | 1602 | 1498 | 108.3098125 | 108.3046705 | 108.4700936 | no |
| flat/2z/space | n/a | 387x | 1288 | 1130 | 1088 | 99.29749279 | 99.60062522 | 100.0822073 | no |
| heavy_old/shoulder | n/a | 387x | 1122 | 1162 | 1162 | 21.60066154 | 21.5933446 | 21.5933446 | no |
| heavy_old/winter | n/a | 387x | 976 | 776 | 776 | 175.2516422 | 175.2304536 | 175.2304536 | no |
| light_new/shoulder | n/a | 387x | 26 | 364 | 364 | 1119.589722 | 1131.655903 | 1131.655903 | no |
| light_new/winter | n/a | 387x | 1426 | 1596 | 1596 | 32.19368687 | 32.24928076 | 32.24928076 | no |
| shoulder/1z/dhw | n/a | 387x | 1102 | 876 | 876 | 9.40248641 | 9.492855037 | 9.492855037 | no |
| shoulder/1z/space | n/a | 387x | 910 | 536 | 536 | 5.730741452 | 5.730861911 | 5.730861911 | no |
| shoulder/2z/dhw | n/a | 387x | 1366 | 1156 | 1166 | 10.68833607 | 10.69901981 | 10.69113467 | no |
| shoulder/2z/space | n/a | 387x | 932 | 1100 | 914 | 6.882319207 | 6.876845366 | 6.879006417 | no |
| shoulder/cycle | n/a | 387x | 1626 | 1526 | 1398 | 14.53319456 | 14.5365545 | 14.5365545 | no |
| shoulder/pv | n/a | 387x | 2526 | 2732 | 2632 | 8.167487936 | 8.151848968 | 8.166175064 | no |
| shoulder/pv+cycle | n/a | 387x | 2268 | 3036 | 2814 | 12.15278883 | 12.21968709 | 12.21968709 | no |
| shoulder/tariff | n/a | 387x | 1738 | 1992 | 1990 | 15.29052464 | 15.33798935 | 15.33798935 | no |
| shoulder/tariff+cycle | n/a | 387x | 2280 | 2534 | 2524 | 18.84547394 | 18.83981291 | 18.80128375 | no |
| shoulder/tariff+pv | n/a | 387x | 2002 | 2068 | 2156 | 13.034002 | 13.0285442 | 13.0285442 | no |
| shoulder/tariff+pv+cycle | 160.6x (A) / 155.1x (B) | 387x | 3686 | 3436 | 3380 | 16.38756007 | 16.40315929 | 16.40315929 | no |
| summer/1z/dhw | n/a | 387x | 48 | 58 | 58 | 6406.43856 | 6437.293437 | 6437.293437 | no |
| summer/1z/dhw/fuse-cap | n/a | 387x | 48 | 58 | 58 | 6406.50511 | 6437.359986 | 6437.359986 | no |
| summer/1z/space | n/a | 387x | 30 | 34 | 34 | 6404.765297 | 6435.620174 | 6435.620174 | no |
| summer/1z/space/valve | n/a | 387x | 30 | 30 | 30 | 9124.553009 | 9179.34775 | 9179.34775 | no |
| summer/2z/dhw | n/a | 387x | 30 | 30 | 30 | 10515.53267 | 10599.64082 | 10599.64082 | no |
| summer/2z/dhw/pin-off | n/a | 387x | 30 | 30 | 30 | 10515.53267 | 10599.64082 | 10599.64082 | no |
| summer/2z/space | n/a | 387x | 24 | 24 | 24 | 10513.85941 | 10597.96756 | 10597.96756 | no |
| summer/2z/space/valve-direct-slab | n/a | 387x | 52 | 38 | 38 | 14472.4004 | 14583.71873 | 14579.90138 | no |
| summer/2z/space/wood-two-tank | n/a | 387x | 22 | 22 | 22 | 22415.12636 | 22573.29223 | 22573.29223 | no |
| summer_negative/1z/dhw | n/a | 387x | 48 | 58 | 58 | 6405.666738 | 6436.521615 | 6436.521615 | no |
| summer_negative/1z/space | n/a | 387x | 30 | 34 | 34 | 6404.765297 | 6435.620174 | 6435.620174 | no |
| summer_negative/2z/dhw | n/a | 387x | 30 | 30 | 30 | 10514.76085 | 10598.869 | 10598.869 | no |
| summer_negative/2z/space | n/a | 387x | 24 | 24 | 24 | 10513.85941 | 10597.96756 | 10597.96756 | no |
| typical_slab/shoulder | n/a | 387x | 1412 | 1588 | 1588 | 11.20443846 | 11.20791917 | 11.20791917 | no |
| typical_slab/winter | n/a | 387x | 72 | 76 | 76 | 87.43300659 | 87.44771391 | 87.44771391 | no |
| winter/1z/dhw | n/a | 387x | 78 | 78 | 78 | 69.47153351 | 69.47964532 | 69.47964532 | no |
| winter/1z/space | n/a | 387x | 60 | 58 | 58 | 60.10049226 | 60.10427848 | 60.10427848 | no |
| winter/1z/space/pin-off | n/a | 387x | 60 | 58 | 58 | 60.10049226 | 60.10427848 | 60.10427848 | no |
| winter/2z/dhw | n/a | 387x | 1742 | 1454 | 1668 | 87.6917199 | 87.79165426 | 87.77947308 | no |
| winter/2z/space | n/a | 387x | 1512 | 1314 | 1326 | 77.36171929 | 77.40337278 | 77.40337278 | no |
| winter/cycle | n/a | 387x | 2356 | 2052 | 2120 | 91.66752705 | 91.06301505 | 91.06301505 | no |
| winter/pv | n/a | 387x | 1742 | 1454 | 1668 | 87.6917199 | 87.79165426 | 87.77947308 | no |
| winter/pv+cycle | n/a | 387x | 2356 | 2052 | 2120 | 91.66752705 | 91.06301505 | 91.06301505 | no |
| winter/tariff | n/a | 387x | 1742 | 2302 | 2128 | 154.0966712 | 153.2377622 | 154.3479646 | no |
| winter/tariff+cycle | n/a | 387x | 2036 | 2004 | 2044 | 152.9413392 | 152.9213958 | 153.0681727 | no |
| winter/tariff+pv | n/a | 387x | 1742 | 2302 | 2128 | 154.0966712 | 153.2377622 | 154.3479646 | no |
| winter/tariff+pv+cycle | n/a | 387x | 2036 | 2004 | 2044 | 152.9413392 | 152.9213958 | 153.0681727 | no |
| winter_extreme/1z/dhw | n/a | 387x | 80 | 80 | 80 | 97.27325819 | 97.29321853 | 97.29321853 | no |
| winter_extreme/1z/space | n/a | 387x | 76 | 76 | 76 | 80.72584872 | 80.74055626 | 80.74055626 | no |
| winter_extreme/2z/dhw | n/a | 387x | 1292 | 1722 | 1624 | 131.8977559 | 131.3572038 | 131.3572038 | no |
| winter_extreme/2z/space | n/a | 387x | 1170 | 1322 | 1760 | 111.3526912 | 111.4928926 | 111.4723675 | no |
| winter_mild/1z/dhw | n/a | 387x | 726 | 1012 | 1012 | 29.91402016 | 29.90087113 | 29.90087113 | no |
| winter_mild/1z/space | n/a | 387x | 900 | 858 | 858 | 23.40572441 | 23.40427101 | 23.40427101 | no |
| winter_mild/2z/dhw | n/a | 387x | 1834 | 1796 | 1510 | 36.26108912 | 36.29053348 | 36.29053348 | no |
| winter_mild/2z/space | n/a | 387x | 1226 | 1360 | 1430 | 29.59471937 | 29.61090112 | 29.60715686 | no |

Scenario-level figures above come from the per-scenario "re-planned by this branch" lines of each log (54 scenarios). Scenarios that were not re-planned are not in this table; the logs were not re-read in full for them, so no figures are given for them here.

## Not done

- No repair, no change of any limit, no change to tests.
- Not verified: whether the stub route changes any figure relative to a real homeassistant install (venv-ha). Not run.
- Time ratio is printed per scenario only for shoulder/tariff+pv+cycle; the rest are n/a.

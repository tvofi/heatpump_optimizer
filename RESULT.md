VERDICT: FAIL
Reason: run 1 (tests/stress.py, GOLDEN_MODE=drift, GOLDEN_REF=2ac50c3b08bd79e181e8e53e4b1c2d8fc2cfd205) ended rc=1 with "6 of 140 STRESS CHECKS FAILED".

# ciproxy-brc-820242c6-stress-before5026

Decision: whether Batch R + Combi is as fast as main was before it, which decides how it may merge.

## Heads and baseline
- head (tested tree): 820242c65bb0f6e8631a0d9b985768e3d2442776 (handoff/r12-batch-r-combi), detached; main not merged.
- BEFORE baseline: 2ac50c3b08bd79e181e8e53e4b1c2d8fc2cfd205 (main just before #5026).
- Baseline selection: tests/stress.py sets WORK_DRIFT_REF = os.environ["GOLDEN_REF"] (line 607). The brief's variable name GOLDEN_MODE is read by golden.py, not stress.py; GOLDEN_REF is the variable stress.py uses. Log line 79 confirms: "solving 54 scenarios from 2ac50c3b08bd79e181e8e53e4b1c2d8fc2cfd205 in a pristine worktree".

## Machine and versions
- CPU: Intel(R) Xeon(R) Processor @ 2.10GHz, 4 cores
- Python 3.14.7, numpy 2.5.5
- Env: PYTHONPATH=tests/hastub; OPENBLAS_CORETYPE=Haswell; thread settings default from stress.py (line 83).

## Commands
| # | command | rc | minutes |
|---|---|---|---|
| 1 | GOLDEN_MODE=drift GOLDEN_REF=2ac50c3b08bd79e181e8e53e4b1c2d8fc2cfd205 PYTHONPATH=tests/hastub python3 tests/stress.py | 1 | 9.8 (590 s) |

Only run 1 was in the brief; there is no second run and no second log.

## FAIL lines (each with the 3 lines after it)
    |   FAIL no scenario exceeds its own recorded cost by the budget factor  [shoulder/1z/space at 42.8x its reference vs its own budget 37.1x (recorded 12.4x x 3); confirmed at median 40.6x over 3 re-solves (min 39.2x, max 41.9x); flat/1z/dhw at 59.0x its reference vs its own budget 49.4x (recorded 16.5x x 3); confirmed at median 59.3x over 3 re-solves (min 55.6x, max 60.3x); light_new/winter at 69.5x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 68.6x over 3 re-solves (min 67.6x, max 74.4x); summer/1z/space/valve at 5.7x its reference vs its own budget 4.6x (recorded 1.5x x 3); confirmed at median 6.6x over 3 re-solves (min 5.7x, max 6.9x)]
    |   ok   no scenario got dramatically cheaper without a re-record
    |   no scenario in the kernel doubt band
    |   ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)

    |   FAIL the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01)  [0 of 0 judged]
    |   ok   the sweep's solves did not get slower per unit of counted work, median over the covered scenarios (R10 D9-s3-01)
    |   ok   production calls were captured on this tree and the baseline
    |   production calls: 0 of 20 family members judged against 2ac50c3b08bd79e181e8e53e4b1c2d8fc2cfd205 (2ac50c3b08bd) in 99 s; re-planned: ['heavy_old/winter', 'light_new/shoulder', 'shoulder/cycle', 'summer/1z/dhw', 'summer/1z/dhw/fuse-cap', 'summer/1z/space', 'summer/1z/space/valve', 'summer/2z/dhw', 'summer/2z/dhw/pin-off', 'summer/2z/space', 'summer/2z/space/valve-direct-slab', 'summer/2z/space/wood-two-tank', 'typical_slab/winter', 'winter/1z/space/pin-off', 'winter/pv', 'winter/pv+cycle', 'winter/tariff', 'winter/tariff+cycle', 'winter/tariff+pv', 'winter/tariff+pv+cycle']; new on this branch: []

    |   FAIL the production-call check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter, light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/valve-direct-slab, summer/2z/space/wood-two-tank, typical_slab/winter, winter/1z/space/pin-off, winter/pv, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
    |   warm production calls: 0 of 20 family members judged; re-planned: ['heavy_old/winter', 'light_new/shoulder', 'shoulder/cycle', 'summer/1z/dhw', 'summer/1z/dhw/fuse-cap', 'summer/1z/space', 'summer/1z/space/valve', 'summer/2z/dhw', 'summer/2z/dhw/pin-off', 'summer/2z/space', 'summer/2z/space/valve-direct-slab', 'summer/2z/space/wood-two-tank', 'typical_slab/winter', 'winter/1z/space/pin-off', 'winter/pv', 'winter/pv+cycle', 'winter/tariff', 'winter/tariff+cycle', 'winter/tariff+pv', 'winter/tariff+pv+cycle']; new on this branch: []
    |   ok   the warm production-call meter counted every scenario on both trees
    |   ok   no warm scenario's production calls grew past what its work counts vouch for

    |   FAIL the warm production-call check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter, light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/valve-direct-slab, summer/2z/space/wood-two-tank, typical_slab/winter, winter/1z/space/pin-off, winter/pv, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
    |   ok   no warm scenario's solver evaluations grew past SCENARIO_WORK_FACTOR
    |   ok   no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR
    |   FAIL the warm solver-work check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter (objective 175.2516406 here vs 175.2304536 at the baseline; 1046 evaluations vs 776), light_new/shoulder (objective 1119.589722 here vs 1131.655897 at the baseline; 26 evaluations vs 402), shoulder/cycle (objective 14.53301892 here vs 14.5365545 at the baseline; 1854 evaluations vs 1578), summer/1z/dhw (objective 6406.43856 here vs 6437.293437 at the baseline; 48 evaluations vs 58), summer/1z/dhw/fuse-cap (objective 6406.50511 here vs 6437.359986 at the baseline; 48 evaluations vs 58), summer/1z/space (objective 6404.765297 here vs 6435.620174 at the baseline; 30 evaluations vs 34), summer/1z/space/valve (objective 9124.553009 here vs 9179.34775 at the baseline; 30 evaluations vs 30), summer/2z/dhw (objective 10515.53267 here vs 10599.64082 at the baseline; 30 evaluations vs 30), summer/2z/dhw/pin-off (objective 10515.53267 here vs 10599.64082 at the baseline; 30 evaluations vs 30), summer/2z/space (objective 10513.85941 here vs 10597.96756 at the baseline; 26 evaluations vs 26), summer/2z/space/valve-direct-slab (objective 14472.4004 here vs 14579.90138 at the baseline; 54 evaluations vs 40), summer/2z/space/wood-two-tank (objective 22415.12636 here vs 22573.29223 at the baseline; 24 evaluations vs 24), typical_slab/winter (objective 87.43300659 here vs 87.44771391 at the baseline; 72 evaluations vs 76), winter/1z/space/pin-off (objective 60.10049226 here vs 60.10427848 at the baseline; 60 evaluations vs 58), winter/pv (objective 87.73089586 here vs 87.77947308 at the baseline; 1724 evaluations vs 1708), winter/pv+cycle (objective 91.66752705 here vs 91.06301333 at the baseline; 2514 evaluations vs 2298), winter/tariff (objective 154.0752705 here vs 153.952412 at the baseline; 2022 evaluations vs 2298), winter/tariff+cycle (objective 152.7059747 here vs 152.8045086 at the baseline; 2608 evaluations vs 2008), winter/tariff+pv (objective 154.0752705 here vs 153.952412 at the baseline; 2022 evaluations vs 2298), winter/tariff+pv+cycle (objective 152.7059747 here vs 152.8045086 at the baseline; 2608 evaluations vs 2008)]

    |   FAIL the solver-work check still covers most of the sweep  [only 0 of 54 scenarios are judged, against a floor of 40: 54 were re-planned by this branch and 0 have no baseline solve (each printed above with both objectives). Those are properties of this diff, not of the runner -- the baseline solved the same scenarios on this same machine minutes ago -- so the golden drift gate is where a deliberate one is claimed, and this floor is the statement that so many of them leave the work check covering less than most of the sweep -- a statement about THIS DIFF, the same population tests/env_drift.py already makes a branch claim about. There is no environment variable that reaches this floor any more (#387 ruling, comment 5541519696): a branch that re-plans this much on purpose says so in its PR body -- how many plans moved and why -- the way a moved fixture is claimed, rather than reaching for a variable that no longer exists]
    |   ok   the solver-work floor is a literal, not an environment override
    |   ok   the room history at 32 rooms by 672 rows stores under 485 KiB at indent 2 and holds under 2.6 MiB
    |   ok   a doubled room history fails both room-history limits

Final line: "6 of 140 STRESS CHECKS FAILED" (log line 287). Six check failures: the per-scenario budget check (line 92), the whole-solve CPU channel with 0 of 0 judged (159), the production-call check with 0 of 20 families judged (165), the warm production-call check (169), the warm solver-work check (172), and the solver-work floor (173).

Scenarios over their own recorded-cost budget (line 92): shoulder/1z/space 42.8x vs 37.1x budget (confirmed median 40.6x); flat/1z/dhw 59.0x vs 49.4x (confirmed median 59.3x); light_new/winter 69.5x vs 55.0x (confirmed median 68.6x); summer/1z/space/valve 5.7x vs 4.6x (confirmed median 6.6x).

## Whole-sweep figures (log line 251)
- whole sweep: 103.8 s of solver CPU against 1.9 s of reference CPU = 53.84x
- same-host sweep CPU: 103.8 s vs baseline 127.2 s = 0.8165x over 54 scenarios; factor 1.414x (reference ratio 53.84x vs fallback 68.54x)
- The same-host sweep check passed (line 252 ok). The whole-solve CPU channel itself judged 0 of 0 scenarios (line 159).

## Re-planned scenarios, run 1 (log lines 97-150): 54 re-planned, 0 judged against the baseline
Each line gives the objective here vs at the baseline, and the evaluation counts here vs at the baseline.
    | (verbatim from the log)
    |     re-planned by this branch: flat/1z/dhw (objective 91.38206349 here vs 91.39279067 at the baseline; 1038 evaluations vs 850)
    |     re-planned by this branch: flat/1z/space (objective 82.45176208 here vs 82.46331412 at the baseline; 642 evaluations vs 700)
    |     re-planned by this branch: flat/2z/dhw (objective 108.3098125 here vs 108.4700936 at the baseline; 1564 evaluations vs 1498)
    |     re-planned by this branch: flat/2z/space (objective 99.20994941 here vs 100.0822073 at the baseline; 1308 evaluations vs 1088)
    |     re-planned by this branch: heavy_old/shoulder (objective 21.60066154 here vs 21.5933446 at the baseline; 1122 evaluations vs 1162)
    |     re-planned by this branch: heavy_old/winter (objective 175.2516422 here vs 175.2304536 at the baseline; 976 evaluations vs 776)
    |     re-planned by this branch: light_new/shoulder (objective 1119.589722 here vs 1131.655903 at the baseline; 26 evaluations vs 364)
    |     re-planned by this branch: light_new/winter (objective 32.19368687 here vs 32.24928076 at the baseline; 1426 evaluations vs 1596)
    |     re-planned by this branch: shoulder/1z/dhw (objective 9.40248641 here vs 9.492855037 at the baseline; 1102 evaluations vs 876)
    |     re-planned by this branch: shoulder/1z/space (objective 5.730741452 here vs 5.730861911 at the baseline; 910 evaluations vs 536)
    |     re-planned by this branch: shoulder/2z/dhw (objective 10.69191077 here vs 10.69113467 at the baseline; 1348 evaluations vs 1166)
    |     re-planned by this branch: shoulder/2z/space (objective 6.882877916 here vs 6.879006417 at the baseline; 1066 evaluations vs 914)
    |     re-planned by this branch: shoulder/cycle (objective 14.53301892 here vs 14.5365545 at the baseline; 1762 evaluations vs 1398)
    |     re-planned by this branch: shoulder/pv (objective 8.171732723 here vs 8.166175064 at the baseline; 2510 evaluations vs 2632)
    |     re-planned by this branch: shoulder/pv+cycle (objective 12.15278883 here vs 12.21968709 at the baseline; 2294 evaluations vs 2814)
    |     re-planned by this branch: shoulder/tariff (objective 15.29052464 here vs 15.33798935 at the baseline; 1596 evaluations vs 1990)
    |     re-planned by this branch: shoulder/tariff+cycle (objective 18.84547394 here vs 18.80128375 at the baseline; 2418 evaluations vs 2524)
    |     re-planned by this branch: shoulder/tariff+pv (objective 13.034002 here vs 13.0285442 at the baseline; 1966 evaluations vs 2156)
    |     re-planned by this branch: shoulder/tariff+pv+cycle (objective 16.38756007 here vs 16.40315929 at the baseline; 3632 evaluations vs 3380)
    |     re-planned by this branch: summer/1z/dhw (objective 6406.43856 here vs 6437.293437 at the baseline; 48 evaluations vs 58)
    |     re-planned by this branch: summer/1z/dhw/fuse-cap (objective 6406.50511 here vs 6437.359986 at the baseline; 48 evaluations vs 58)
    |     re-planned by this branch: summer/1z/space (objective 6404.765297 here vs 6435.620174 at the baseline; 30 evaluations vs 34)
    |     re-planned by this branch: summer/1z/space/valve (objective 9124.553009 here vs 9179.34775 at the baseline; 30 evaluations vs 30)
    |     re-planned by this branch: summer/2z/dhw (objective 10515.53267 here vs 10599.64082 at the baseline; 30 evaluations vs 30)
    |     re-planned by this branch: summer/2z/dhw/pin-off (objective 10515.53267 here vs 10599.64082 at the baseline; 30 evaluations vs 30)
    |     re-planned by this branch: summer/2z/space (objective 10513.85941 here vs 10597.96756 at the baseline; 24 evaluations vs 24)
    |     re-planned by this branch: summer/2z/space/valve-direct-slab (objective 14472.4004 here vs 14579.90138 at the baseline; 52 evaluations vs 38)
    |     re-planned by this branch: summer/2z/space/wood-two-tank (objective 22415.12636 here vs 22573.29223 at the baseline; 22 evaluations vs 22)
    |     re-planned by this branch: summer_negative/1z/dhw (objective 6405.666738 here vs 6436.521615 at the baseline; 48 evaluations vs 58)
    |     re-planned by this branch: summer_negative/1z/space (objective 6404.765297 here vs 6435.620174 at the baseline; 30 evaluations vs 34)
    |     re-planned by this branch: summer_negative/2z/dhw (objective 10514.76085 here vs 10598.869 at the baseline; 30 evaluations vs 30)
    |     re-planned by this branch: summer_negative/2z/space (objective 10513.85941 here vs 10597.96756 at the baseline; 24 evaluations vs 24)
    |     re-planned by this branch: typical_slab/shoulder (objective 11.20443846 here vs 11.20791917 at the baseline; 1412 evaluations vs 1588)
    |     re-planned by this branch: typical_slab/winter (objective 87.43300659 here vs 87.44771391 at the baseline; 72 evaluations vs 76)
    |     re-planned by this branch: winter/1z/dhw (objective 69.47153351 here vs 69.47964532 at the baseline; 78 evaluations vs 78)
    |     re-planned by this branch: winter/1z/space (objective 60.10049226 here vs 60.10427848 at the baseline; 60 evaluations vs 58)
    |     re-planned by this branch: winter/1z/space/pin-off (objective 60.10049226 here vs 60.10427848 at the baseline; 60 evaluations vs 58)
    |     re-planned by this branch: winter/2z/dhw (objective 87.73089587 here vs 87.77947308 at the baseline; 1682 evaluations vs 1668)
    |     re-planned by this branch: winter/2z/space (objective 77.36255818 here vs 77.40337278 at the baseline; 1226 evaluations vs 1326)
    |     re-planned by this branch: winter/cycle (objective 91.66752705 here vs 91.06301505 at the baseline; 2456 evaluations vs 2120)
    |     re-planned by this branch: winter/pv (objective 87.73089587 here vs 87.77947308 at the baseline; 1682 evaluations vs 1668)
    |     re-planned by this branch: winter/pv+cycle (objective 91.66752705 here vs 91.06301505 at the baseline; 2456 evaluations vs 2120)
    |     re-planned by this branch: winter/tariff (objective 154.0966712 here vs 154.3479646 at the baseline; 1808 evaluations vs 2128)
    |     re-planned by this branch: winter/tariff+cycle (objective 152.9413392 here vs 153.0681727 at the baseline; 2122 evaluations vs 2044)
    |     re-planned by this branch: winter/tariff+pv (objective 154.0966712 here vs 154.3479646 at the baseline; 1808 evaluations vs 2128)
    |     re-planned by this branch: winter/tariff+pv+cycle (objective 152.9413392 here vs 153.0681727 at the baseline; 2122 evaluations vs 2044)
    |     re-planned by this branch: winter_extreme/1z/dhw (objective 97.27325819 here vs 97.29321853 at the baseline; 80 evaluations vs 80)
    |     re-planned by this branch: winter_extreme/1z/space (objective 80.72584872 here vs 80.74055626 at the baseline; 76 evaluations vs 76)
    |     re-planned by this branch: winter_extreme/2z/dhw (objective 131.811614 here vs 131.3572038 at the baseline; 1510 evaluations vs 1624)
    |     re-planned by this branch: winter_extreme/2z/space (objective 111.3376821 here vs 111.4723675 at the baseline; 1138 evaluations vs 1760)
    |     re-planned by this branch: winter_mild/1z/dhw (objective 29.91402016 here vs 29.90087113 at the baseline; 726 evaluations vs 1012)
    |     re-planned by this branch: winter_mild/1z/space (objective 23.40572441 here vs 23.40427101 at the baseline; 900 evaluations vs 858)
    |     re-planned by this branch: winter_mild/2z/dhw (objective 36.26408244 here vs 36.29053348 at the baseline; 1852 evaluations vs 1510)
    |     re-planned by this branch: winter_mild/2z/space (objective 29.5743123 here vs 29.60715686 at the baseline; 1232 evaluations vs 1430)

Note from the run (line 173): the solver-work floor of 40 was not met because 54 scenarios were re-planned by this branch. The run states this is a property of the diff, not of the runner.

## Passing
All other checks printed ok, including the memory section, the economics section (winter, winter_extreme, shoulder, flat price, comfort weight, capacity tariff, PV, efficiency, leakage) and the edge conditions (all 17 sound).

## Log
logs/stress_before.log (paths replaced with <home> and <tmp>).

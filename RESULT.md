VERDICT: FAIL
Reason: run 1 (tests/stress.py, head vs baseline) exited rc=1 with 5 of 140 checks failing. The null run is degenerate by construction (see below).

# ciproxy-g2g1-a5b49561-stress-before5026

- head: a5b4956115a9a399e00bf0a157b2f22779569653 (fix(r12-g1): revert #5026 start-candidate doubling ...)
- baseline: GOLDEN_REF=2ac50c3b08bd79e181e8e53e4b1c2d8fc2cfd205 (main just before #5026). Variable name is GOLDEN_REF (stress.py: WORK_DRIFT_REF). Run 1 log confirms the baseline was captured beside the run: "39 of 54 scenarios judged against the baseline captured beside this run".
- CPU: Intel(R) Xeon(R) Processor @ 2.10GHz, 4 cores. Python 3.14.7, numpy 2.5.5, scipy 1.18.1.
- Threads: OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1, PYTHONPATH=tests/hastub, GOLDEN_MODE=drift.

## Commands
| # | command | rc | minutes |
|---|---|---|---|
| 1 | GOLDEN_MODE=drift GOLDEN_REF=2ac50c3b python3 tests/stress.py (head) | 1 | 10.6 (635 s) |
| 2 | null: same command run from a worktree at 2ac50c3b (BEFORE vs BEFORE) | 1 | 6.8 (405 s) |

## Run 1 FAIL lines (in full, with the 3 lines after each)
    | [F1] line 91: FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 62.0x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 59.9x over 3 re-solves (min 57.3x, max 68.8x)]
    |     ok   no scenario got dramatically cheaper without a re-record
    |     no scenario in the kernel doubt band
    |     ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
    | [F2] line 125: FAIL the production-call check covers at least 15 of 20 families  [14 covered; re-planned: summer/2z/space/valve-direct-slab, winter/pv, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
    |     warm production calls: 14 of 20 family members judged; re-planned: [...same six...]; new on this branch: []
    |     ok   the warm production-call meter counted every scenario on both trees
    |     ok   no warm scenario's production calls grew past what its work counts vouch for
    | [F3] line 129: FAIL the warm production-call check covers at least 15 of 20 families  [14 covered; same six re-planned]
    |     ok   no warm scenario's solver evaluations grew past SCENARIO_WORK_FACTOR
    |     ok   no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR
    | [F4] line 132: FAIL the warm solver-work check covers at least 15 of 20 families  [14 covered; re-planned: summer/2z/space/valve-direct-slab (objective 14583.71873 here vs 14579.90138 at the baseline; 40 evaluations vs 40), winter/pv (objective 87.79165426 here vs 87.77947308 at the baseline; 1496 evaluations vs 1708), winter/tariff (objective 152.8829824 here vs 153.952412 at the baseline; 2432 evaluations vs 2298), winter/tariff+cycle (objective 152.9022817 here vs 152.8045086 at the baseline; 1994 evaluations vs 2008), winter/tariff+pv (objective 152.8829824 here vs 153.952412 at the baseline; 2432 evaluations vs 2298), winter/tariff+pv+cycle (objective 152.9022817 here vs 152.8045086 at the baseline; 1994 evaluations vs 2008)]
    |     FAIL the solver-work check still covers most of the sweep  (see F5)
    |     ok   the solver-work floor is a literal, not an environment override
    |     ok   the room history at 32 rooms by 672 rows stores under 485 KiB at indent 2 and holds under 2.6 MiB
    | [F5] line 133: FAIL the solver-work check still covers most of the sweep  [only 39 of 54 scenarios are judged, against a floor of 40: 15 were re-planned by this branch and 0 have no baseline solve]
    |     ok   the solver-work floor is a literal, not an environment override
    |     ok   the room history at 32 rooms by 672 rows stores under 485 KiB at indent 2 and holds under 2.6 MiB
    |     ok   a doubled room history fails both room-history limits

## Re-planned scenarios in run 1 (both objectives)
15 scenarios re-planned by this branch, 0 new, 0 dropped (line 95): flat/2z/dhw (108.3046705 vs 108.4700936); flat/2z/space (99.60062522 vs 100.0822073); shoulder/2z/dhw (10.69901981 vs 10.69113467); shoulder/2z/space (6.876845366 vs 6.879006417); shoulder/pv (8.151848968 vs 8.166175064); shoulder/tariff+cycle (18.83981291 vs 18.80128375); summer/2z/space/valve-direct-slab (14583.71873 vs 14579.90138); winter/2z/dhw (87.79165426 vs 87.77947308); winter/pv (87.79165426 vs 87.77947308); winter/tariff (153.2377622 vs 154.3479646); winter/tariff+cycle (152.9213958 vs 153.0681727); winter/tariff+pv (153.2377622 vs 154.3479646); winter/tariff+pv+cycle (152.9213958 vs 153.0681727); winter_extreme/2z/space (111.4928926 vs 111.4723675); winter_mild/2z/space (29.61090112 vs 29.60715686). Objectives are "here vs at the baseline", as printed.
(Line-level objective and evaluation counts for the six production-call families differ slightly between the production and solver-work lines because each prints its own family table; both are in logs/run1.log.)

## Whole-sweep figures (run 1)
- whole sweep: 108.0 s solver CPU vs 1.6 s reference CPU = 68.19x; same-host sweep CPU 108.0 s vs baseline 105.9 s = 1.0200x over 54 scenarios; factor 1.414x (reference ratio 68.19x vs fallback 68.54x).
- whole-solve CPU: median 1.002x of the baseline over 39 of 39 covered scenarios.
- Speed: this branch's sweep is 2 % slower than the baseline on this box; the revert's solve time is in line with BEFORE in aggregate. The FAIL is coverage and one budget, not a measured sweep slowdown.

## Null run (BEFORE vs BEFORE): not a valid null
The brief's null compares BEFORE with itself under the same baseline. stress.py refuses to make that comparison meaningful: "2ac50c3b IS this commit ... A tree compared against itself reports no drift whatever it did ... run with GOLDEN_REF=HEAD^1." The null therefore captured no baseline: 0 of 54 judged, 0 of 0 whole-solve, production calls not captured. The null did run to completion (rc 1, 9 of 131 failed). Its FAIL lines:
- budget check: light_new/winter at 60.3x vs budget 55.0x (median 58.5x). This is the same scenario that fails in run 1 (62.0x). So the budget overrun on light_new/winter exists on BEFORE too, at a similar ratio.
- kernel doubt band / per-call-cost, production calls, solver-work and simulate-work baseline checks, whole-solve channel, and the empty-probe memory check (None MiB baseline): all "no baseline captured" and are not evidence either way.

Per FAIL of run 1:
- F1 (light_new/winter budget): the null has the same scenario over budget too (60.3x vs 55.0x). Shared with BEFORE; not caused by the revert on this evidence.
- F2-F5 (coverage of 20 production-call families and 54 solver-work scenarios): run 1 only. The null has no baseline, so it cannot show these. They follow from the 15 re-planned scenarios, which are properties of this diff.

## Not verified here
- The null does not give a true before/after control on this box. To get one, the null would need a baseline other than BEFORE (for example GOLDEN_REF=2ac50c3b's parent), which the brief does not name; not run.
- Nothing re-recorded, nothing pushed other than this result ref.

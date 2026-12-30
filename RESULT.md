VERDICT: COMPLETE (3 of 3 stress runs finished; all three exited rc=1)

# m2-stress result

Decision asked: whether the late-repairs merge may land at 960fe257160de808328b51f3c9435e398dc3452e.
This file reports the stress data only. The merge decision is not made here.

## Setup

- Head: 960fe257160de808328b51f3c9435e398dc3452e (refs/heads/handoff-wip/r12-m2-final-complete), clean detached worktree.
- Comparison trees: origin/main dfbf802919 and 2ac50c3b08, each in its own clean worktree.
- Command per run: `PYTHONPATH=tests/hastub GOLDEN_MODE=drift GOLDEN_REF=<ref> /opt/hpo/venv-ci/bin/python tests/stress.py`, rc captured with `$?` directly (no pipe).
- Environment: Intel(R) Xeon(R) Processor @ 2.10GHz, 4 CPUs. Python 3.14.7, numpy 2.5.5. PYTHONDONTWRITEBYTECODE=1, OMP/OPENBLAS/MKL threads = 1. Runs were sequential, no other job from this seat on the box. Load average before each run was 1-4 (uptime lines in the run logs).
- Runs were not timed by the harness; seconds below are wall time from run start/end timestamps, approximate.
- GOLDEN_REF choice: head uses merge-base(origin/main, head) = e6494df9f1ae. The brief fixed this for head only. For the two comparison trees, the first attempt used the tree as its own GOLDEN_REF; that compares a tree with itself and captures no baseline, so it was discarded (see "Discarded runs"). The reruns use each tree's parent commit (dfbf802919^1 = 5f85c2f1743f, 2ac50c3b08^1) as GOLDEN_REF.

## Results

| script | tree | GOLDEN_REF | rc | last line | checks | seconds (approx) |
|---|---|---|---|---|---|---|
| tests/stress.py | head 960fe257 | e6494df9f1ae | 1 | `1 of 140 STRESS CHECKS FAILED` | 140 | ~710 (21:45:37 to 21:57:30 UTC) |
| tests/stress.py | origin/main dfbf802919 | dfbf802919^1 | 1 | `6 of 140 STRESS CHECKS FAILED` | 140 | ~720 (22:13:51 to 22:25:59 UTC) |
| tests/stress.py | 2ac50c3b08 | 2ac50c3b08^1 | 1 | `3 of 140 STRESS CHECKS FAILED` | 140 | ~585 (22:26 to 22:35:45 UTC) |

No run stopped before its closing line. No Traceback appears in any log, so there is no traceback to quote.

Not run as specified: the brief asked for stress against main and 2ac50c3b08 with GOLDEN_REF as set for head. That was run and discarded (see below). Nothing else from the brief was skipped.

## Every FAIL line, in full

### head 960fe257 (1 FAIL)

```
  FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 72.4x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 59.2x over 3 re-solves (min 54.2x, max 60.9x)]
1 of 140 STRESS CHECKS FAILED
```

### origin/main dfbf802919 vs dfbf802919^1 (6 FAIL)

```
  FAIL no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)  [shoulder/cycle: 2348017 production calls against the baseline's 3296265 = 0.712x on work the counts vouch at 0.669x, over the 1.05x allowance (thermal_model.py +81369, runs.py +27237, dhw_planner.py +17846); summer/2z/dhw: 339874 production calls against the baseline's 424073 = 0.801x on work the counts vouch at 0.517x, over the 1.05x allowance (thermal_model.py +94011, cop_law.py +9426, dhw_planner.py +6409); summer/2z/dhw/pin-off: 341288 production calls against the baseline's 425445 = 0.802x on work the counts vouch at 0.517x, over the 1.05x allowance (thermal_model.py +94005, cop_law.py +9426, dhw_planner.py +6409); summer/2z/space/valve-direct-slab: 213077 production calls against the baseline's 436345 = 0.488x on work the counts vouch at 0.432x, over the 1.05x allowance (thermal_model.py +8954, optimizer.py +5640, zone_solver.py +2700); interpreter work outside the named seams -- a per-row loop, an uncached property, a repeated pass -- moves no evaluation or simulate count and sits under the 3.0x CPU factor, so this is the only channel that sees it]
  FAIL the production-call check covers at least 15 of 20 families  [14 covered; re-planned: winter/pv, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
  FAIL no warm scenario's production calls grew past what its work counts vouch for  [shoulder/cycle: 2577811 production calls against the baseline's 3615265 = 0.713x on work the counts vouch at 0.673x, over the 1.05x allowance (thermal_model.py +79981, runs.py +34504, dhw_planner.py +17662); summer/2z/dhw: 338832 production calls against the baseline's 430683 = 0.787x on work the counts vouch at 0.500x, over the 1.05x allowance (thermal_model.py +96414, cop_law.py +9760, dhw_planner.py +6638); summer/2z/dhw/pin-off: 340289 production calls against the baseline's 432095 = 0.788x on work the counts vouch at 0.500x, over the 1.05x allowance (thermal_model.py +96414, cop_law.py +9760, dhw_planner.py +6638); summer/2z/space/valve-direct-slab: 217703 production calls against the baseline's 450783 = 0.483x on work the counts vouch at 0.444x, over the 1.05x allowance (thermal_model.py +5955, optimizer.py +5186, zone_solver.py +2555)]
  FAIL the warm production-call check covers at least 15 of 20 families  [14 covered; re-planned: winter/pv, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
  FAIL the warm solver-work check covers at least 15 of 20 families  [14 covered; re-planned: winter/pv (objective 87.79165426 here vs 87.52317141 at the baseline; 1496 evaluations vs 2734), winter/pv+cycle (objective 91.06301333 here vs 91.29090996 at the baseline; 2230 evaluations vs 4270), winter/tariff (objective 152.8829824 here vs 153.7041061 at the baseline; 2432 evaluations vs 3658), winter/tariff+cycle (objective 152.9022817 here vs 152.646652 at the baseline; 1994 evaluations vs 4806), winter/tariff+pv (objective 152.8829824 here vs 153.7041061 at the baseline; 2432 evaluations vs 3658), winter/tariff+pv+cycle (objective 152.9022817 here vs 152.646652 at the baseline; 1994 evaluations vs 4806)]
  FAIL the solver-work check still covers most of the sweep  [only 36 of 54 scenarios are judged, against a floor of 40: 18 were re-planned by this branch and 0 have no baseline solve (each printed above with both objectives). Those are properties of this diff, not of the runner -- the baseline solved the same scenarios on this same machine minutes ago -- so the golden drift gate is where a deliberate one is claimed, and this floor is the statement that so many of them leave the work check covering less than most of the sweep -- a statement about THIS DIFF, the same population tests/env_drift.py already makes a branch claim about. There is no environment variable that reaches this floor any more (#387 ruling, comment 5541519696): a branch that re-plans this much on purpose says so in its PR body -- how many plans moved and why -- the way a moved fixture is claimed, rather than reaching for a variable that no longer exists]
6 of 140 STRESS CHECKS FAILED
```

Note on the main lines above: the scenarios listed are the "re-planned" ones the harness reports. For origin/main the harness wording says these plans moved relative to the parent baseline, so this is a statement about dfbf802919 against its parent, not a statement about the head.

### 2ac50c3b08 vs 2ac50c3b08^1 (3 FAIL)

```
  FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 56.7x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 58.9x over 3 re-solves (min 57.2x, max 63.9x)]
  FAIL no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)  [heavy_old/winter: 1181103 production calls against the baseline's 1077332 = 1.096x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +97178, valve_store.py +6532, zone_groups.py +54); light_new/shoulder: 571158 production calls against the baseline's 525706 = 1.086x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +42533, valve_store.py +2858, zone_groups.py +54); summer/1z/dhw: 333549 production calls against the baseline's 272167 = 1.226x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +57461, valve_store.py +3860, zone_groups.py +54); summer/1z/dhw/fuse-cap: 354698 production calls against the baseline's 295784 = 1.199x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +55155, valve_store.py +3698, zone_groups.py +54); summer/2z/dhw: 353789 production calls against the baseline's 292359 = 1.210x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +57461, valve_store.py +3860, zone_groups.py +54); summer/2z/dhw/pin-off: 355203 production calls against the baseline's 293773 = 1.209x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +57461, valve_store.py +3860, zone_groups.py +54); typical_slab/winter: 547359 production calls against the baseline's 443588 = 1.234x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +97178, valve_store.py +6532, zone_groups.py +54); interpreter work outside the named seams -- a per-row loop, an uncached property, a repeated pass -- moves no evaluation or simulate count and sits under the 3.0x CPU factor, so this is the only channel that sees it]
  FAIL no warm scenario's production calls grew past what its work counts vouch for  [heavy_old/winter: 1190274 production calls against the baseline's 1086578 = 1.095x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +97164, valve_store.py +6532); light_new/shoulder: 605199 production calls against the baseline's 559822 = 1.081x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +42519, valve_store.py +2858); summer/1z/dhw: 332344 production calls against the baseline's 271037 = 1.226x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +57447, valve_store.py +3860); summer/1z/dhw/fuse-cap: 353747 production calls against the baseline's 294908 = 1.200x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +55141, valve_store.py +3698); summer/2z/dhw: 352747 production calls against the baseline's 291392 = 1.211x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +57447, valve_store.py +3860, zone_solver.py +48); summer/2z/dhw/pin-off: 354204 production calls against the baseline's 292849 = 1.210x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +57447, valve_store.py +3860, zone_solver.py +48); typical_slab/winter: 546095 production calls against the baseline's 442399 = 1.234x on work the counts vouch at 1.000x, over the 1.05x allowance (thermal_model.py +97164, valve_store.py +6532)]
3 of 140 STRESS CHECKS FAILED
```

## Red checks named

- Coverage floor: on origin/main, the solver-work floor (36 of 54 judged, floor 40) and the production-call family floor (14 of 20, floor 15) are red. On 2ac50c3b08 the production-call and warm production-call checks are red. The head run has no coverage-floor red.
- Speed limits: the cost-budget check (light_new/winter, 56.7x to 72.4x against a 55.0x budget) is red on head and on 2ac50c3b08. The sweep-cost ratio check was red (68.93x over 68.54x) only in the discarded self-compare run of 2ac50c3b08; it is not red in the rerun.
- Neither scenario-over-limit nor "judged by neither" appears in any log.

## Per FAIL: present at origin/main too?

- Head cost-budget FAIL (light_new/winter 72.4x): not reproduced at origin/main vs its parent (main's rerun has no cost-budget FAIL). It is present at 2ac50c3b08 at a value just over the budget (56.7x). Head's baseline is e6494df9, not its parent, so the head and main comparisons are not like-for-like.
- Head: confirmed by its 3 re-solves (median 59.2x, min 54.2x, max 60.9x), so it is not a single noisy reading. Whether it is caused by the diff is not established here.
- Main production-call and solver-work coverage FAILs: not present at head (head's run has none of them), but present at 2ac50c3b08 (production calls). Not run at a third reference.

## Discarded runs

First attempts: head run first used the system python3 without the BLAS/bytecode settings, then was restarted with /opt/hpo/venv-ci/bin/python and the NOTE's env. Its result is the one above. The first main and 2ac50c3b08 runs used the tree as its own GOLDEN_REF: `9 of 131 STRESS CHECKS FAILED` and `10 of 131 STRESS CHECKS FAILED`. These are discarded because the harness reports no baseline captured (a tree compared with itself). They are not used in the table. The count of 131 reflects missing baseline checks.

## Not run / open

- Not run: a stress run of head against its own parent, or any run with GOLDEN_REF set to something other than the choices above.
- Not extracted: the harness's note that the baseline solved 54 scenarios and the head tree runs 55; the named scenario difference was not pulled from the log.
- Not run: each red script alone a second time. The head run was alone; the main and 2ac reruns were alone and sequential.
- The seconds column is approximate wall time, not harness-measured.

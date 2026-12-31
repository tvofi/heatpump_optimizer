VERDICT: complete. The head a924c3d does not pass stress on this box; its reds are below, and the decision whether it may merge is the owner's.

Decision: whether the big batch may merge at a924c3d201867e011103d85e1d71e06a612e1f5f.
Head checked out in its own clean worktree. GOLDEN_MODE=drift, GOLDEN_REF=e6494df9f1ae41f006d10eac922fbf4f9bd0d47b (merge-base of origin/main and head).
Interpreter: /opt/hpo/venv-ci/bin/python 3.14.7, numpy 2.5.5, PYTHONPATH=tests/hastub, one BLAS thread. Nothing installed.
CPU: Intel(R) Xeon(R) Processor @ 2.10GHz. Load before each run about 0.9 to 2.5. Runs one after another on the box, nothing beside them.

## Table

| script | ref | exact rc | last line | checks | seconds |
|---|---|---|---|---|---|
| tests/stress.py | origin/main dfbf802919 | 1 | 1 of 140 STRESS CHECKS FAILED | 140 | 640 |
| tests/stress.py | 2ac50c3b08 | 1 | 7 of 140 STRESS CHECKS FAILED | 140 | 574 |
| tests/stress.py | a924c3d (head) | 1 | 5 of 139 STRESS CHECKS FAILED | 139 | 407 |
| rerun: tests/stress.py | origin/main dfbf802919 | 1 | 1 of 140 STRESS CHECKS FAILED | 140 | 591 |
| rerun: tests/stress.py | 2ac50c3b08 | 1 | 7 of 140 STRESS CHECKS FAILED | 140 | 573 |

Rerun is the run alone a second time. The head was run once only (the brief did not order a rerun of it; it is red, so see the note below).

## Every FAIL line, in full

### origin/main dfbf802919 (run 1, and rerun)
  FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 61.5x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 55.7x over 3 re-solves (min 52.9x, max 61.4x)]
  Rerun: FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 59.7x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 59.3x over 3 re-solves (min 58.6x, max 59.9x)]

### 2ac50c3b08 (run 1)
  FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 61.6x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 57.2x over 3 re-solves (min 55.7x, max 59.4x)]
  FAIL no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)  [summer/2z/space: 104294 production calls against the baseline's 90382 = 1.154x on work the counts vouch at 1.001x, over the 1.05x allowance (thermal_model.py +6500, zone_solver.py +2863, optimizer.py +1689); interpreter work outside the named seams -- a per-row loop, an uncached property, a repeated pass -- moves no evaluation or simulate count and sits under the 3.0x CPU factor, so this is the only channel that sees it]
  FAIL the production-call check covers at least 15 of 20 families  [14 covered; re-planned: summer/2z/space/valve-direct-slab, winter/pv, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
  FAIL no warm scenario's production calls grew past what its work counts vouch for  [summer/2z/space: 105374 production calls against the baseline's 91462 = 1.152x on work the counts vouch at 1.001x, over the 1.05x allowance (thermal_model.py +6503, zone_solver.py +2864, optimizer.py +1689)]
  FAIL the warm production-call check covers at least 15 of 20 families  [14 covered; re-planned: the same six families]
  FAIL the warm solver-work check covers at least 15 of 20 families  [14 covered; re-planned: summer/2z/space/valve-direct-slab, winter/pv, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle, each with its objective and evaluation counts in the log]
  FAIL the solver-work check still covers most of the sweep  [only 39 of 54 scenarios are judged, against a floor of 40: 15 were re-planned by this branch and 0 have no baseline solve]

### 2ac50c3b08 (rerun)
  The same seven FAIL lines as run 1, with the budget line at 60.6x (median 59.4x, min 56.8x, max 62.8x) and summer/2z/space at 105374 vs 91462 in the warm check. Same checks, same families.

### a924c3d (head, run 1, one run only)
  FAIL the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01)  [0 of 0 judged]
  FAIL the production-call check covers at least 16 of 21 families  [0 covered; re-planned: heavy_old/winter, light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/valve-direct-slab, summer/2z/space/wood-two-tank, typical_slab/winter, winter/1z/space/pin-off, winter/pv, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
  FAIL the warm production-call check covers at least 16 of 21 families  [0 covered; re-planned: the same 20 families]
  FAIL the warm solver-work check covers at least 16 of 21 families  [0 covered; re-planned: the same 20 families, each with objective and evaluation counts in the log]
  FAIL the solver-work check still covers most of the sweep  [only 0 of 55 scenarios are judged, against a floor of 40: 54 were re-planned by this branch and 1 have no baseline solve]

## Scenarios over their limit, judged by neither, coverage

- origin/main: light_new/winter over its budget (61.5x vs 55.0x; rerun 59.7x vs 55.0x). Judged by neither: none; 54 of 54 judged, 0 re-planned, 0 new, 0 dropped.
- 2ac50c3b08: light_new/winter over its budget (same as main, 60.6x to 61.6x); summer/2z/space over its production-call allowance (1.154x and 1.152x against 1.05x). Judged by neither: 15 of 54 re-planned by the branch and named in the log, 0 new, 0 dropped.
- head a924c3d: 0 of 55 judged against the baseline; 54 re-planned by the branch, 1 with no baseline solve, 1 new here, 0 dropped. The light_new/winter budget line does not appear among the head's FAIL lines.
- Coverage line: not found in the output of any of the runs; not explained here.
- Tracebacks: none in any of the five runs.

## Reading

- Known reds of main: light_new/winter over the per-scenario cost budget (the budget ratio sits at 59.7x to 61.5x against a 55.0x budget on this box). It reproduces on the rerun and is on main, not new with the batch.
- 2ac50c3b08 adds the production-call reds on summer/2z/space; these are not on main.
- The head re-plans 54 of 55 scenarios, so the solver-work and CPU channels judge none of them. The runner says this is a property of the diff, and that a deliberate one must be claimed in the PR body and in the golden claim files. This was not checked here.
- Whether the head may merge: the stress evidence does not show it green. The head has five reds and no judged scenario. This seat does not decide the merge.

## Not run
- The head was run once, not twice; the rerun was ordered for the red refs.
- No golden test, validate.py, or other script of the suite was run. The brief named stress.py only.
- The head's CPU-budget and production-call channels were not checked against a second run.

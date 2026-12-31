INCOMPLETE (checkpoint 2: stress at origin/main dfbf802919 and at 2ac50c3b08 done; head stress and the reruns running)

Decision: whether the big batch may merge at a924c3d201867e011103d85e1d71e06a612e1f5f.
Head checked out in its own clean worktree. GOLDEN_MODE=drift, GOLDEN_REF=e6494df9f1ae41f006d10eac922fbf4f9bd0d47b (merge-base of origin/main and head).
Interpreter: /opt/hpo/venv-ci/bin/python 3.14.7, numpy 2.5.5, PYTHONPATH=tests/hastub, one BLAS thread. Nothing installed.
CPU: Intel(R) Xeon(R) Processor @ 2.10GHz. Runs strictly one after another on the box.

| script | ref | exact rc | last line | checks | seconds |
|---|---|---|---|---|---|
| tests/stress.py | origin/main dfbf802919 | 1 | 1 of 140 STRESS CHECKS FAILED | 140 | 640 |
| tests/stress.py | 2ac50c3b08 | 1 | 7 of 140 STRESS CHECKS FAILED | 140 | 574 |

FAIL lines, main (dfbf802919):
  FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 61.5x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 55.7x over 3 re-solves (min 52.9x, max 61.4x)]

FAIL lines, 2ac (2ac50c3b08):
  FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 61.6x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 57.2x over 3 re-solves (min 55.7x, max 59.4x)]
  FAIL no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)  [summer/2z/space: 104294 production calls against the baseline's 90382 = 1.154x on work the counts vouch at 1.001x, over the 1.05x allowance]
  FAIL the production-call check covers at least 15 of 20 families  [14 covered; re-planned: summer/2z/space/valve-direct-slab, winter/pv, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
  FAIL no warm scenario's production calls grew past what its work counts vouch for  [summer/2z/space: 105374 production calls against the baseline's 91462 = 1.152x on work the counts vouch at 1.001x, over the 1.05x allowance]
  FAIL the warm production-call check covers at least 15 of 20 families  [14 covered; re-planned: same six families]
  FAIL the solver-work check still covers most of the sweep  [only 39 of 54 scenarios judged, against a floor of 40: 15 re-planned by this branch, 0 with no baseline solve]

Scenarios over their limit: main: light_new/winter. 2ac: light_new/winter and summer/2z/space (production calls).
Scenarios judged by neither: main 0 of 54 unjudged. 2ac: 15 of 54 re-planned by the branch (named in the log), 0 new, 0 dropped.
Tracebacks: none.

INCOMPLETE (checkpoint 3: head stress done, rc=1; reruns of the two red refs still running)

Decision: whether the big batch may merge at a924c3d201867e011103d85e1d71e06a612e1f5f.
Head checked out in its own clean worktree. GOLDEN_MODE=drift, GOLDEN_REF=e6494df9f1ae41f006d10eac922fbf4f9bd0d47b (merge-base of origin/main and head).
Interpreter: /opt/hpo/venv-ci/bin/python 3.14.7, numpy 2.5.5, PYTHONPATH=tests/hastub, one BLAS thread. Nothing installed.
CPU: Intel(R) Xeon(R) Processor @ 2.10GHz. Runs one after another on the box.

| script | ref | exact rc | last line | checks | seconds |
|---|---|---|---|---|---|
| tests/stress.py | origin/main dfbf802919 | 1 | 1 of 140 STRESS CHECKS FAILED | 140 | 640 |
| tests/stress.py | 2ac50c3b08 | 1 | 7 of 140 STRESS CHECKS FAILED | 140 | 574 |
| tests/stress.py | a924c3d (head) | 1 | 5 of 139 STRESS CHECKS FAILED | 139 | 407 |

Head (a924c3d) FAIL lines, in full:
  FAIL the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01)  [0 of 0 judged]
  FAIL the production-call check covers at least 16 of 21 families  [0 covered; re-planned: heavy_old/winter, light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/valve-direct-slab, summer/2z/space/wood-two-tank, typical_slab/winter, winter/1z/space/pin-off, winter/pv, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
  FAIL the warm production-call check covers at least 16 of 21 families  [0 covered; re-planned: the same 20 families]
  FAIL the warm solver-work check covers at least 16 of 21 families  [0 covered; re-planned: 20 families, each with objective and evaluation counts printed in the log]
  FAIL the solver-work check still covers most of the sweep  [only 0 of 55 scenarios are judged, against a floor of 40: 54 were re-planned by this branch and 1 have no baseline solve]
Tracebacks: none.
Head solver work: 0 of 55 judged against the baseline beside this run; 54 re-planned by this branch, 1 new here, 0 dropped.

Scenarios over their limit (head): not the cost-budget scenario; the head's checks fail on coverage and on re-planned scenarios, with 0 judged. The light_new/winter budget FAIL seen at main and 2ac is not among the head's FAIL lines.
Scenarios judged by neither (head): 54 of 55 re-planned by the branch (named in the log), 1 with no baseline solve.

Reading the head: the branch re-plans 54 of 55 scenarios, so the work and CPU channels judge none. This is a property of the diff, as the runner itself says; the golden drift gate is where a deliberate one would be claimed.

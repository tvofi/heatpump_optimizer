INCOMPLETE (checkpoint 1: stress at origin/main dfbf802919 done; 2ac50c3b08 running)

Decision: whether the big batch may merge at a924c3d201867e011103d85e1d71e06a612e1f5f.
Head checked out in its own clean worktree. GOLDEN_MODE=drift, GOLDEN_REF=e6494df9f1ae41f006d10eac922fbf4f9bd0d47b (merge-base of origin/main and head).
Interpreter: /opt/hpo/venv-ci/bin/python 3.14.7, numpy 2.5.5, PYTHONPATH=tests/hastub, one BLAS thread. Nothing installed.
CPU: Intel(R) Xeon(R) Processor @ 2.10GHz. Load before run: 0.88 0.60 0.25.

| script | ref | exact rc | last line | checks | seconds |
|---|---|---|---|---|---|
| tests/stress.py | origin/main dfbf802919 | 1 | 1 of 140 STRESS CHECKS FAILED | 140 | 640 |

FAIL lines (every one):
  FAIL no scenario exceeds its own recorded cost by the budget factor  [light_new/winter at 61.5x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 55.7x over 3 re-solves (min 52.9x, max 61.4x)]

Scenarios over their limit: light_new/winter (the one above).
Scenarios judged by neither: none (54 of 54 judged against the baseline beside this run; 0 re-planned, 0 new, 0 dropped).
Solver work: whole-solve CPU median 0.962x of the baseline beside the run; worst shoulder/tariff+pv+cycle at 292.4x its reference, budget 387x.
Production calls: 20 of 20 family members judged against e6494df9f1ae; re-planned none.
Coverage line: not found in the output of this run (not explained here).
Tracebacks: none.

#!/usr/bin/env python3
"""mutation_green.py: the exit status of the pull request's `mutation` lane when its baseline proves nothing.

METRIC: of the red-baseline shapes (a failing check, a timeout with a green recording, a timeout without one, both),
  the count for which tests/mutation_table.py:baseline_refusal exits 0 at the scope the pull-request job passes.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s3/mutation_green.py
INSTRUMENTED: tests/mutation_table.py:baseline_refusal, and the `--scope` word of tests.yml's drive step.
PERTURBATION: --scope full (or baseline_refusal returning 1 for a timeout): the count goes to 0.
NULL CONTROL: a green baseline returns None, the lane goes on to its mutants. EXPECTED: 4 of 4; exact.
"""
import contextlib, io, os, re, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v, '1')
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 6)); os.chdir(R); sys.path[:0] = ['tests', 'tests/hastub']
import inspect
import mutation_table as mt
step = re.search(r'python3 tests/mutation_table\.py \\\n\s+--scope (\w+) --base origin/main', open('.github/workflows/tests.yml').read()).group(1)
scope = sys.argv[sys.argv.index('--scope') + 1] if '--scope' in sys.argv else step
F = inspect.signature(mt.ScriptRun).parameters


def run(rc, timed):
    kw = dict(rc=rc, stdout='' if timed else 'FAIL a check', stderr='TIMED OUT after 600s' if timed else '', seconds=600.0, timed_out=timed)
    kw = {k: v for k, v in kw.items() if k in F}
    for k, p in F.items():
        if k not in kw and p.default is inspect.Parameter.empty: kw[k] = 0
    return mt.ScriptRun(**kw)


T = mt.TIMEOUT_RC; S = 'tests/features.py'
cells = {'failing-check': ({S: run(1, False)}, {}), 'timeout, recorded green': ({S: run(T, True)}, {S: {'seconds': 100.0, 'rc': 0}}),
         'timeout, no recording': ({S: run(T, True)}, {}), 'both': ({S: run(T, True), 'tests/entities.py': run(1, False)}, {S: {'seconds': 100.0, 'rc': 0}})}
n = 0
for k, (b, rec) in cells.items():
    o = io.StringIO()
    with contextlib.redirect_stdout(o): rc = mt.baseline_refusal(b, scope, rec)
    print(f'{k}: scope {scope} -> exit {rc}; says INCONCLUSIVE: {"INCONCLUSIVE" in o.getvalue()}; timed_out read: {b[S].timed_out}'); n += rc == 0
print('null control, green baseline ->', mt.baseline_refusal({S: run(0, False)}, scope, {}))
print(f'RESULT green_without_evaluation={n} count'); print(f'RESULT shapes={len(cells)} count')
print(f'RESULT load1={os.getloadavg()[0]:.2f}'); print('RESULT thread_factor=1.0'); print('RESULT swapins=0')

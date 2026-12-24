"""arms.py <root> <out> <labels> <arms> <seeds a-b> [plans.json]: evals and price per arm; seed 0 = no start jitter (1e-7 kW).
Arms: asis; nopol = no per-start polish; mask = re-solve slots go to distinct run masks."""
import sys, os, json
root, out, labels, arms, seeds = sys.argv[1:6]; other = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else []
for p in ('custom_components', 'tests/hastub', 'tests'): sys.path.insert(0, os.path.join(root, p))
os.chdir(root)
import numpy as np, stress
from heatpump_optimizer import optimizer as om
ms, dr, rs, rr = om._multi_start_minimize, om._Descents.run, om._lbfgsb_restart, om._resolved_runs
SEED, ARM = 0, 'asis'
def mstart(objective, candidates, bounds, *a, **k):
    if SEED:
        g = np.random.default_rng(SEED); hi = np.array([b[1] for b in bounds])
        candidates = [np.clip(c + g.uniform(-1e-7, 1e-7, len(c)), 0, hi) for c in candidates]
    return ms(objective, candidates, bounds, *a, **k)
def drun(self, x0):
    if 'nopol' in ARM: om._lbfgsb_restart = lambda b, *a: b
    try: return dr(self, x0)
    finally: om._lbfgsb_restart = rs
om._multi_start_minimize, om._Descents.run = mstart, drun
from heatpump_optimizer import tariff as t
O, OB, TAU = t._plateau_aware_topk_sum, t._plateau_aware_topk_sum_batch, [None]
t._plateau_aware_topk_sum = lambda x, k: O(x, k) if TAU[0] is None else t._smooth_topk_sum(x, k, TAU[0])
t._plateau_aware_topk_sum_batch = lambda x, k: OB(x, k) if TAU[0] is None else t._smooth_topk_sum_batch(x, k, TAU[0])
def flagged(f):
    def g(m, b, bill, hinge=None):
        TAU[0] = float(ARM.split('@')[1]) if hinge is not None and '@' in ARM else None
        try: return f(m, b, bill, hinge)
        finally: TAU[0] = None
    return g
om.peak_cost_smooth, om.peak_cost_batch = flagged(om.peak_cost_smooth), flagged(om.peak_cost_batch)
got = []; real = om.HeatPumpOptimizer._solve_objectives
def spy(self, h): r = real(self, h); got.append((self, r[1])); return r
om.HeatPumpOptimizer._solve_objectives = spy
a, b = map(int, seeds.split('-')); rows = []; K = os.environ.get('OPENBLAS_CORETYPE', 'def')
for c in stress.sweep_combinations():
    c = dict(c); L = c.pop('label')
    if L not in labels.split(','): continue
    for ARM in arms.split(','):
        for SEED in range(a, b + 1):
            got.clear(); run = stress.build_case(**c); r = run['result']; opt, obj = got[-1]
            row = dict(l=L, arm=ARM, seed=SEED, k=K, e=int(run['solver_evals']), v=float(r.objective_value), s=list(map(float, r.power_schedule)), d=list(map(float, r.dhw_power_schedule or [])))
            for o in other:
                if (o['l'], o['seed'], o['k']) == (L, SEED, K): row['theirs'] = float(obj(np.array(o['s']), np.array(o['d']) if o['d'] else None, None, getattr(opt, '_space_avail', None)))
            rows.append(row)
json.dump(rows, open(out, 'w'))

"""probe.py <root> <out.json> <labels,comma> <arm>: one arm's evaluations and plans, each priced by the tree's own final objective."""
import sys, os, json
root, out, labels, arm = sys.argv[1:5]
other = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {}
for p in ('custom_components', 'tests/hastub', 'tests'): sys.path.insert(0, os.path.join(root, p))
os.chdir(root)
import numpy as np, stress
from heatpump_optimizer import optimizer as om, tariff as t
ORIG = (t._plateau_aware_topk_sum, t._plateau_aware_topk_sum_batch)
S, SB, TAU = t._smooth_topk_sum, t._smooth_topk_sum_batch, t._PEAK_SMOOTH_TAU
def main_s(x, k):
    pk = float(np.max(x))
    if int(np.sum(x >= pk - 1e-3)) > k: return S(x, k, TAU)
    return pk if k == 1 else t._exact_topk_sum(x, k)
def main_b(x, k): return np.array([main_s(r, k) for r in x])
def width(lo, hi):
    def blend(gap, largest=max, smallest=min):
        u = smallest(largest((hi - gap) / (hi - lo), 0.0), 1.0); return u * u * (3 - 2 * u)
    return blend
def always_s(x, k): return S(x, k, TAU)
def always_b(x, k): return SB(x, k, TAU)
def put(s, b): t._plateau_aware_topk_sum, t._plateau_aware_topk_sum_batch = s, b
OB = getattr(t, '_tie_blend', None)
def on(a):
    if a == 'maintie': put(main_s, main_b)
    elif a == 'smooth': put(always_s, always_b)
    elif a.startswith('w'): lo, hi = map(float, a[1:].split('_')); t._tie_blend = width(lo, hi)
def off():
    put(*ORIG)
    if OB: t._tie_blend = OB
got = []; real = om.HeatPumpOptimizer._solve_objectives
def spy(self, h): r = real(self, h); got.append((self, r[1], h)); return r
om.HeatPumpOptimizer._solve_objectives = spy
rows = {}
for c in stress.sweep_combinations():
    c = dict(c); L = c.pop('label')
    if L not in labels.split(','): continue
    got.clear(); on(arm); run = stress.build_case(**c); off(); r = run['result']
    opt, obj, h = got[-1]
    price = lambda s, d: float(obj(np.asarray(s, float), np.asarray(d, float) if d else None, None, getattr(opt, '_space_avail', None)))
    s, d = list(map(float, r.power_schedule)), list(map(float, r.dhw_power_schedule or []))
    row = dict(evals=int(run['solver_evals']), pub=float(r.objective_value), own=price(s, d), s=s, d=d)
    if L in other: o = other[L]; row['theirs'] = price(o['s'], o['d']); row['their_evals'] = o['evals']
    rows[L] = row
    print(arm, L, {a: round(b, 5) if isinstance(b, float) else b for a, b in row.items() if a not in 'sd'}, flush=True)
json.dump(rows, open(out, 'w'))

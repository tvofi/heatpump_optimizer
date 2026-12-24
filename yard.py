"""yard.py <root> <out.json> [plans.json]: solve the named scenarios in <root>'s own code; store the plans; price the plans of
the other tree's file with this tree's final objective. Control: a tree prices its own plan at its own objective_value."""
import sys, os, json
root, out = sys.argv[1], sys.argv[2]; other = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}
for p in ('custom_components', 'tests/hastub', 'tests'): sys.path.insert(0, os.path.join(root, p))
os.chdir(root)
import numpy as np, stress
from heatpump_optimizer import optimizer as om
got = []
real = om.HeatPumpOptimizer._solve_objectives
def spy(self, h):
    r = real(self, h); got.append((self, r[1], h)); return r
om.HeatPumpOptimizer._solve_objectives = spy
WANT = ["winter/tariff+cycle", "winter/tariff", "shoulder/tariff", "shoulder/tariff+cycle"]
rows = {}
for combo in stress.sweep_combinations():
    combo = dict(combo); label = combo.pop('label')
    if label not in WANT: continue
    got.clear(); run = stress.build_case(**combo); r = run['result']
    opt, objective, h = got[-1]
    price = lambda s, d: float(objective(np.asarray(s, float), np.asarray(d, float) if d else None, None, getattr(opt, '_space_avail', None)))
    cap = opt._grid_terms(h.n_steps, h.dt, h.start_time)[0]
    peak = lambda s, d: float(cap(np.asarray(s, float) + (np.asarray(d, float) if d else 0.0), None))
    s, d = list(map(float, r.power_schedule)), list(map(float, r.dhw_power_schedule or []))
    row = {'evals': int(run['solver_evals']), 'published': float(r.objective_value), 'own': price(s, d), 'own_peak': peak(s, d), 's': s, 'd': d}
    if label in other: o = other[label]; row.update(theirs=price(o['s'], o['d']), theirs_peak=peak(o['s'], o['d']))
    rows[label] = row
json.dump(rows, open(out, 'w'))
for k, v in rows.items(): print(k, {a: round(b, 5) if isinstance(b, float) else b for a, b in v.items() if a not in 'sd'})

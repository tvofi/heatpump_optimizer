"""xscore.py OWN OTHER: in this tree (cwd) solve each scenario, then score the other tree's shipped plan (scen.py output) with this tree's own objective."""
import sys, os, json, glob
sys.path[:0] = ['custom_components', 'tests/hastub', 'tests']
import numpy as np, stress as S
from heatpump_optimizer import optimizer as om, dhw_planner as dp
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../out/parts/")
rd = lambda t: {d["l"]: d for f in glob.glob(f"{P}{os.environ.get('PRE', 'scen')}_{t}.?") for d in map(json.loads, (x for x in open(f) if x.startswith("{")))}
own, other = rd(sys.argv[1]), rd(sys.argv[2]); box = {}; real = om._played_plan
def played(opt, h, objective, weather, draws, *a, **k): box["c"] = (opt, h, objective, weather, draws); return real(opt, h, objective, weather, draws, *a, **k)
om._played_plan = played
def score(p, d, raw=False):
    d = d if len(d) else np.zeros(len(p)); opt, h, objective, weather, draws = box["c"]; s2, d2, heat = om._walk_inputs(opt, np.array(p, float), np.array(d, float), float(opt.model.params.max_electrical_power))
    r = real(opt, h, objective, weather, draws, s2, d2, heat); g = np.maximum(0., dp.hot_water_gaps(opt._dhw_requirement, r.walk[4])) if hasattr(dp, "hot_water_gaps") else np.zeros(1)
    if raw: return r.objective_value, float(g.sum()), float(np.max(r.walk[4][1:])), r.dhw_breach_cost
    return f"obj {r.objective_value:.3f} breach {r.dhw_breach_cost:.2f} missed K {g.sum():.2f} in steps {np.flatnonzero(g).tolist()}"
for c in S.sweep_combinations():
    c = dict(c); l = c.pop('label')
    if l not in own: continue
    box.clear(); S.build_case(**c)
    if not len(own[l]['d']): continue  # no hot water: nothing to trade
    q0 = box['c'][0]; print('   floor kW', q0.model.params.min_electrical_power, 'max', q0.model.params.max_electrical_power); print(l, "\n   own plan  :", score(own[l]["p"], own[l]["d"]), "\n   other plan:", score(other[l]["p"], other[l]["d"]), flush=True)
    p, d = np.array(other[l]["p"]), np.array(other[l]["d"]); best = None  # the cheapest one-step charge that ends the other plan's miss
    if len(d) and score(p, d, True)[1] > 0:
        TOP = max(score(own[l]["p"], own[l]["d"], True)[2], score(p, d, True)[2]) + 1e-3  # no warmer than either shipped plan makes the tank
        print("    other plan's space heat under own hot water:", [round(float(x), 3) for x in score(p, own[l]["d"], True)], flush=True)
        for j in range(len(d)):
            for kw in (.6, 1., 1.5, 2.):
                for swap in (0, 1):
                    e = d.copy(); e[j] += kw; q = p.copy(); q[j] = max(q[j] - swap * kw, 0.); o, g, top, _ = score(q, e, True)
                    if g <= .05 and top <= TOP and (best is None or o < best[0]): best = (round(o, 3), j, kw, swap, 'the step held', round(float(d[j]), 2), 'hot', round(float(p[j]), 2), 'space')
        print("    other plan with one charge more and no miss:", best, flush=True)

"""Per combi cell of tests/features_plan.py (tree in cwd): breach, kelvin missed, step, objective, status; "alt" also
scores repaired schedules with the solve's own objective (optimizer._played_plan)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_reds as PR
ALT = "alt" in sys.argv
ns = PR.fresh()
for sub in ("serves the hot water in every cell", "is not heated on to the day"):
    i = PR.find(sub)[0]
    # build the helpers and cell lists without solving the check's own list
    stmts = [j for j in range(i) if PR.stores(PR.TOP[j]) & {"_cbs_solve", "_cbs_tied", "_cbs_cells", "_cbs_late"}]
    for j in stmts:
        PR.closure(j + 1, ns, {n for n in PR.stores(PR.TOP[j])})
om = ns["_dsp_om"]
from heatpump_optimizer import dhw_planner as dp
Opt = ns["_PfOpt"]
box = {}
real_opt = Opt.optimize
def optimize(self, *a, **k):
    box["opt"] = self
    return real_opt(self, *a, **k)
Opt.optimize = optimize
if ALT:
    real_played = om._played_plan
    def played(opt, h, objective, weather, draws, *a, **k):
        box["ctx"] = (h, objective, weather, draws)
        return real_played(opt, h, objective, weather, draws, *a, **k)
    om._played_plan = played

def gaps(req, temps):
    f = getattr(dp, "owed_gaps", None) or dp.hot_water_gaps
    return np.maximum(0.0, f(req, temps))

def line(res):
    opt = box["opt"]
    g = gaps(opt._dhw_requirement, res.dhw_temp_trajectory)
    k = int(np.argmax(g)) if g.max() > 0 else None
    req = np.asarray(opt._dhw_requirement)
    out = (f"breach={res.dhw_breach_cost:.1f} missK_sum={g.sum():.2f} max={g.max():.2f} steps={list(map(int, np.nonzero(g)[0]))}"
           f" req={None if k is None else round(float(req[k]),2)} tank={None if k is None else round(float(res.dhw_temp_trajectory[k+1]),2)}"
           f" obj={res.objective_value:.2f} cost={res.predicted_cost:.2f} status={res.status}")
    d = np.asarray(res.dhw_power_schedule)
    out += " dhw_on=" + str({int(j): round(float(d[j]), 1) for j in np.nonzero(d > 0.05)[0]})
    return out

def alt(res):
    opt = box["opt"]
    h, objective, weather, draws = box["ctx"]
    pmax = float(opt.model.params.max_electrical_power)
    def score(s, d):
        s2, d2, heat = om._walk_inputs(opt, s.copy(), d.copy(), pmax)
        r = om._played_plan(opt, h, objective, weather, draws, s2, d2, heat)
        tank = r.walk[4]
        g = gaps(opt._dhw_requirement, tank)
        return r.objective_value, r.dhw_breach_cost, g, float(np.max(tank[1:])), d2, s2
    def put(s, d, j, kw):
        s, d = s.copy(), d.copy()
        d[j] = min(pmax, d[j] + kw)
        s[j] = min(s[j], pmax - d[j])
        return s, d
    s = np.asarray(res.power_schedule, float); d = np.asarray(res.dhw_power_schedule, float)
    n = len(d)
    def show(tag, v):
        o, b, g, top, d2, s2 = v
        print(f"    {tag}: obj={o:.2f} breach={b:.1f} obj+breach={o+b:.2f} missK={g.sum():.2f} tank_max={top:.2f} kWh_dhw={d2.sum()/4:.2f} kWh_space={s2.sum()/4:.2f} peak_kw={(s2+d2).max():.2f}", flush=True)
    show("shipped re-scored", score(s, d))
    show("full power on hot water, all steps", score(np.zeros(n), np.full(n, pmax)))
    cur = score(s, d)
    for _ in range(80):
        if cur[1] <= 0: break
        k = int(np.nonzero(cur[2])[0][0])
        best = None
        for j in range(k + 1):
            for kw in (0.25, 0.5, 1.0, 2.0, 6.0):
                if d[j] >= pmax - 1e-9: continue
                s1, d1 = put(s, d, j, kw); v = score(s1, d1)
                gain = (cur[0] + cur[1]) - (v[0] + v[1])
                if gain > 1e-9 and (best is None or gain / kw > best[0]): best = (gain / kw, s1, d1, v)
        if best is None: break
        _, s, d, cur = best
    for _ in range(3):
        for j in range(n - 1, -1, -1):
            for leg in (d, s):
                for f in (0.0, 0.5, 0.8):
                    old = leg[j]
                    if old <= 1e-6: break
                    leg[j] = old * f; v = score(s, d)
                    if v[1] <= cur[1] and v[0] + v[1] < cur[0] + cur[1] - 1e-6: cur = v
                    else: leg[j] = old
    show("greedy earlier charge + trim", cur)
    print("      dhw_on=" + str({int(j): round(float(cur[4][j]), 1) for j in np.nonzero(cur[4] > 0.05)[0]}), flush=True)

for cell in ns["_cbs_cells"]:
    res = ns["_cbs_solve"](*cell)[0]
    print("cell", cell, line(res), flush=True)
    if ALT: alt(res)
for name, cells, kw in (("late", [(c, (0.5, 1.5), 55.0) for c in (21.2, 21.3, 21.5, 23.0)], {}), ("1000L", [(23.0, (0.5, 1.5), 55.0)], {"volume": 1000.0})):
    for c in cells:
        for sign in (1, -1):
            res = ns["_cbs_tied"](sign, c, **kw)
            print(name, c, sign, "late_kWh=%.2f" % ns["_cbs_late"](res), line(res), flush=True)
            if ALT and sign == 1 and (name == "1000L" or c[0] == 21.2): alt(res)

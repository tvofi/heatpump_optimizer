"""Tree in cwd: the combi cycle-need numbers, and the 250 L two-dip house with repaired schedules."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = [sys.argv[0]]
import plan_reds as PR
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "plan_reds_cells.py")).read()
helpers = src[src.index("def gaps("):src.index('for cell in ns["_cbs_cells"]')]
ns = PR.fresh()
for sub in ("pays for the hold a combi", "the work is bounded"):
    i = PR.find(sub)[0]
    for j in range(i):
        if PR.stores(PR.TOP[j]) & {"_cbs_cycle_need", "_cbs_worked", "_cbs_dips"}:
            PR.closure(j + 1, ns, PR.stores(PR.TOP[j]))
om = ns["_dsp_om"]
from heatpump_optimizer import dhw_planner as dp
Opt, box = ns["_PfOpt"], {}
real_opt, real_played = Opt.optimize, om._played_plan
def optimize(self, *a, **k):
    box["opt"] = self; box["res"] = real_opt(self, *a, **k); return box["res"]
def played(opt, h, objective, weather, draws, *a, **k):
    box["ctx"] = (h, objective, weather, draws); return real_played(opt, h, objective, weather, draws, *a, **k)
Opt.optimize, om._played_plan = optimize, played
exec(helpers, globals())
for combi in (True, False):
    got = ns["_cbs_cycle_need"](combi)
    opt = box["opt"]; req = opt._dhw_requirement; top = float(opt.model.params.dhw_legionella_temp)
    print("combi", combi, "returned", got, "top", top, "max req", float(np.max(np.asarray(req))), "max owed", float(np.max(getattr(req, "owed", req))),
          "first steps owed>=top", np.nonzero(np.asarray(getattr(req, "owed", req)) >= top - 1e-9)[0][:4].tolist(), "max tank", round(float(np.max(box["res"].dhw_temp_trajectory)), 2), "breach", box["res"].dhw_breach_cost, flush=True)
ns["_cbs_worked"](ns["_cbs_dips"])
print("250L dips", line(box["res"]), flush=True)
alt(box["res"])

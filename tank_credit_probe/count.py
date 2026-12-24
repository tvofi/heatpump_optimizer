"""count.py TREE HOUSES|cells|all|a-b OUT [full]: per row the plan and what it cost to find: hot-water builds, tank steps walked,
searches, objective evaluations. 'full' walks the tank to the end each time and reuses nothing (the proof run)."""
import hashlib, os, sys
tree, pick, outf = sys.argv[1:4]
full = "full" in sys.argv[4:]
sys.argv = ["x", tree, "/dev/null", "none"]
exec(open(os.path.dirname(os.path.abspath(__file__)) + "/houses.py").read())
from heatpump_optimizer import dhw_planner as D
from heatpump_optimizer.thermal_model import ThermalModel as Model
N = dict(builds=0, steps=0, searches=0, evals=0)
PLAN = []
real_opt = O.HeatPumpOptimizer.optimize


def optimize(self, *a, **k):
    r = real_opt(self, *a, **k)
    PLAN[:] = [hashlib.sha1(np.asarray(r.power_schedule, dtype=float).tobytes() + np.asarray(r.dhw_power_schedule, dtype=float).tobytes()).hexdigest()[:12]]
    return r


O.HeatPumpOptimizer.optimize = optimize
bd, st, lb, cf = D.DhwPlanner._build_dhw_requirements, Model.simulate_dhw_step, O._lbfgsb_run, D.DhwPlanner._plan_dhw_cheapest_first


def build(self, *a, **k):
    N["builds"] += 1
    return bd(self, *a, **k)


def step(self, *a, **k):
    N["steps"] += 1
    return st(self, *a, **k)


def run(*a, **k):
    r = lb(*a, **k)
    N["searches"] += 1
    N["evals"] += int(getattr(r, "nfev", 0))
    return r


BUYS = {}


def buys(self, *a, **k):
    """Every purchase plan made, keyed on what it was asked: the proof run must buy the same for the same question."""
    q = hashlib.sha1(repr([(x if not isinstance(x, np.ndarray) else x.tobytes()) for x in list(a)[1:] + [k[n] for n in sorted(k)]]
                          + [a[0].tank_exo_kw.tobytes() if a[0].tank_exo_kw is not None else None, a[0].p_dhw_max]).encode()).hexdigest()
    r = cf(self, *a, **k)
    BUYS[q] = hashlib.sha1(r.tobytes()).hexdigest()
    return r


D.DhwPlanner._build_dhw_requirements, Model.simulate_dhw_step, O._lbfgsb_run, D.DhwPlanner._plan_dhw_cheapest_first = build, step, run, buys
if full and hasattr(D, "_WALK_STEPS"):
    D._WALK_STEPS = 10 ** 9
    import uuid
    D.DhwPlanner.build_key = lambda *a: uuid.uuid4().bytes
    O._run_once = lambda minimize, batch, fun, x0, **k: minimize(fun, x0, **k)
sel = []
if pick in ("cells", "all"):
    sel += [("cell", i, CELLS[i]) for i in range(20)]
if pick != "cells":
    if pick == "all":
        ids = range(31)
    elif "-" in pick:
        ids = range(int(pick.split("-")[0]), int(pick.split("-")[1]) + 1)
    else:
        ids = map(int, pick.split(","))
    sel += [("house", i, HOUSES[i]) for i in ids]
with open(outf, "a") as f:
    for s, i, w in sel:
        N.update(builds=0, steps=0, searches=0, evals=0)
        BUYS.clear()
        row = {"set": s, "i": i, "what": w, **solve(*w), **N, "plan": PLAN[0], "buys": dict(BUYS)}
        print(json.dumps(row), file=f, flush=True)

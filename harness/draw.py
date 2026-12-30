"""Step 1: one draw of sysid_estimator_frontier.py. Run from the root of the tree under test.
usage: draw.py time|count <plant> <sigma> <draws>
time : seconds of _drive per draw, no hooks. count: engine calls per draw, split arm()/step()."""
import os, sys, time, runpy, collections
sys.path.insert(0, os.getcwd())
M = runpy.run_path("dev/audit/rounds/round4/D7/sysid_estimator_frontier.py", run_name="fr")
import heatpump_optimizer.sysid as sy, heatpump_optimizer.thermal_model as tm, heatpump_optimizer.zone_physics as zp
mode, name, sigma, nd = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
p = M["_plant"](name, 100.0)
C = collections.Counter(); where = ["other"]
def hook(owner, attr, key):
    f = getattr(owner, attr)
    def w(*a, **k):
        C[key + "/" + where[0]] += 1
        return f(*a, **k)
    setattr(owner, attr, w)
if mode == "count":
    hook(tm.ThermalModel, "simulate_step", "simulate_step"); hook(sy, "_simulate_slab_path", "rollout")
    hook(sy, "_lm_solve", "lm_solve"); hook(sy, "_held_equilibrium", "held")
    hook(zp, "simulate_nzone", "simulate_nzone")
    for part in ("arm", "step"):
        f = getattr(sy.SystemIdentification, part)
        def w(*a, _f=f, _p=part, **k):
            where[0] = _p
            try: return _f(*a, **k)
            finally: where[0] = "other"
        setattr(sy.SystemIdentification, part, w)
for d in range(nd):
    C.clear(); a, c = time.perf_counter(), time.process_time()
    r, ua = M["_drive"](p, sigma, M["SEED0"] + d)
    w, cpu = time.perf_counter() - a, time.process_time() - c
    x = "" if r.heat_loss_kw_per_c is None else f"{r.heat_loss_kw_per_c/ua:.12f} hw={r.ua_profile_halfwidth}"
    print(f"{name} s={sigma} draw={d} " + (f"wall={w:.3f} cpu={cpu:.3f}" if mode == "time" else str(dict(sorted(C.items())))), "ua/true=" + x, r.reason[:40], flush=True)

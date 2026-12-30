"""CPU of one curated house's coordinator cycles: argv <checkout> <old|new|off|n1|n2|n4> <house id>.

old = the one-shot series_lift law before #4967 patched in; off = the house without its hybrid source.
"""
import json
import sys
import time

root, arm, hid = sys.argv[1:4]
sys.path[:0] = [root + "/tests", root + "/tests/hastub", root + "/custom_components"]
import setup_outcomes as so
from heatpump_optimizer import optimizer as om, valve_store as vs

if arm == "old":
    vs._step_series_lift = lambda c, flow, tank, floor, kw, loss, cb, dt, s, d: vs.series_lift(
        c, flow, tank, lambda x: vs.tank_bounded_draw(x, kw, loss, cb, tank, floor, dt), s, d)
def walk(x):
    if isinstance(x, dict) and "id" in x:
        yield x
    elif isinstance(x, (dict, list, tuple)):
        for y in (x.values() if isinstance(x, dict) else x):
            yield from walk(y)


e = next(dict(h) for h in walk(so.load_curated_fixtures()) if h["id"] == hid)
if arm in ("n1", "n2", "n4"):
    import inspect
    src = inspect.getsource(vs._step_series_lift)
    assert src.count("8, dt_hours / 8") == 1
    exec(src.replace("8, dt_hours / 8", f"{arm[1]}, dt_hours / {arm[1]}"), vs.__dict__)
if arm == "off":
    e["config"] = {k: v for k, v in e["config"].items() if not k.startswith("hybrid_source")}
solves = []
real = om.HeatPumpOptimizer.optimize


def timed(self, *a, **k):
    t = time.process_time()
    try:
        return real(self, *a, **k)
    finally:
        solves.append(round(time.process_time() - t, 2)); print("SOLVE", arm, solves[-1], flush=True)


om.HeatPumpOptimizer.optimize = timed
t = time.process_time()
out = so.run_curated_house(e, do_twin=False)
cpu = time.process_time() - t
errs = so._realistic_failure_reasons(out)
print("RESULT", json.dumps({"house": hid, "arm": arm, "cpu_s": round(cpu, 1), "solves_s": solves, "errs": errs,
      "owner": out.get("owner_one_number"), "plant": out.get("plant_check")}, default=str))

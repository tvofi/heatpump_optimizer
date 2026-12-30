"""Checks A and B of tests/features_surface.py, alone. cwd = tree. [--jitter] adds B re-solved at nearby room temps."""
import json, sys, pathlib
from datetime import datetime, timedelta
ROOT = pathlib.Path.cwd()
for p in ("custom_components", "tests", "tests/hastub"):
    sys.path.insert(0, str(ROOT / p))
import numpy as np

SRC = (ROOT / "tests/features_surface.py").read_text()

def cut(start, end, ns):
    a = SRC.index(start); b = SRC.index(end, a)
    exec(compile("\n" * SRC.count("\n", 0, a) + SRC[a:b], "tests/features_surface.py", "exec"), ns)

# ---- A
ns = {"np": np}
cut("import itertools as _nz_it", "def _nz_groups(", ns)
cut("def _nz_weather(", "# The stiff house", ns)
cut("def _nz_step_apart(", 'R.check("a house stepped is', ns)
a = ns["_nz_apart_k"]
for k, v in a.items():
    print(f"A  {k:32s} {v!r} K")
print("A  PASS" if set(a.values()) == {0.0} else "A  FAIL")

# ---- B
from heatpump_optimizer import slot_drivers as _sd
raw, _orig = [], _sd._missed_floor
def _spy(zone, kept, without, times, dt):
    out = _orig(zone, kept, without, times, dt)
    (w, floor), (wo, _) = kept.held[zone], without.held[zone]
    k = int(np.argmax(floor - wo - np.maximum(floor - w, 0.0)))
    raw.append(dict(zone=zone, step=k, floor=float(floor[k]), with_c=float(w[k]), without_c=float(wo[k]),
                    with_min=float(np.min(w)), without_min=float(np.min(wo)),
                    short_kh_with=float(np.maximum(floor - w, 0).sum() * dt),
                    short_kh_without=float(np.maximum(floor - wo, 0).sum() * dt)))
    return out
_sd._missed_floor = _spy
ns = {"np": np}
cut("from dataclasses import replace as _why_replace", 'R.check("the reported house heats', ns)
T0, far, now, space, floor = (ns[k] for k in ("_WHY_T0", "_why_far", "_why_now", "_why_space", "_why_floor"))
print("B  objective", repr(far.objective_value), " cost", repr(far.predicted_cost))
p = np.asarray(far.power_schedule)
print("B  space kWh", round(float(p.sum() / 4), 4), " mean kW per hour:", [round(float(x), 2) for x in p.reshape(-1, 4).mean(axis=1)])
for name in ("room_temp_trajectory", "upper_temp_trajectory", "lower_temp_trajectory"):
    t = np.asarray(getattr(far, name), float)
    print(f"B  {name:24s} [1]={t[1]:.4f} min={t.min():.4f} at step {int(t.argmin())}")
run = far.run_why["space"].steps
print("B  judged first run: steps", run.start, "to", run.stop - 1)
print("B  price", now["price"], " space_reason", now["space_reason"], "/", space["reason"], space["channel"])
for r in space.get("drivers", []):
    print("B    driver", r["code"], r["zone"] or "-", r["direction"], "weight", r["weight"], "cost", r["cost"])
print("B  floor", floor)
for r in raw[:1]:
    print("B  floor unrounded", r)
conds = {
    "power[0]>0.05": far.power_schedule[0] > 0.05, "price==3.0": now["price"] == 3.0,
    "upper[1]>18.15": far.upper_temp_trajectory[1] > 18.15,
    "reason==later_floor": now["space_reason"] == "later_floor" == space["reason"], "channel==space": space["channel"] == "space",
    "floor.zone==upper": floor.get("zone") == "upper", "limit_c in (17.5,18)": floor.get("limit_c") in (17.5, 18.0),
    "without_c<limit_c": bool(floor) and floor["without_c"] < floor["limit_c"],
    "at>T0+1h": bool(floor) and datetime.fromisoformat(floor["at"]) > T0 + timedelta(hours=1),
}
print("B  false:", [k for k, v in conds.items() if not v])
print("B  PASS" if all(conds.values()) else "B  FAIL")
print("B_JSON", json.dumps(dict(power=[float(x) for x in p])))

if "--jitter" in sys.argv:
    for room in (18.58, 18.59, 18.61, 18.62):
        raw.clear()
        opt, r = ns["_why_solve"](ns["_WHY_DEAR"], -6.0, room, two_zone_enabled=True, buffer_tank_volume=500.0)
        c = opt.get_current_action(r, T0)["why_now"]["channels"][0]
        f = c.get("floor") or {}
        print(f"J  room {room} obj {r.objective_value:.5f} cost {r.predicted_cost:.5f} p0 {r.power_schedule[0]:.3f}"
              f" run 0..{r.run_why["space"].steps.stop - 1} reason {c['reason']} without_c {raw[0]['without_c'] if raw else None} limit {f.get('limit_c')}")

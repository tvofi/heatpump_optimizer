"""m.py <label> <spec.json>: solve the reported kind of house in the tree of the current directory, one JSON line a solve.

Run from a tree with PYTHONPATH=tests/hastub:tests. spec: {"houses": [[outdoor, room], ...], "draws": n, "force": ["free","off","on"], "seed": s}
Draw 0 is the unmoved input. A later draw moves every price by up to one millionth (relative) and the room by up to 0.01 K, both drawn uniformly.
"""
import json, pathlib, sys, time
import numpy as np
import scipy.linalg  # noqa: F401  (loads scipy's own BLAS before it is asked)
import threadpoolctl
from harness import Results  # noqa: F401
HEAD = pathlib.Path(__file__).resolve().parent / "why_defs.py"
exec(compile(HEAD.read_text(), "why_defs", "exec"))
import heatpump_optimizer.optimizer as O
label, spec = sys.argv[1], json.loads(sys.argv[2])
kern = sorted({f"{x['prefix']}:{x['architecture']}:{x['num_threads']}" for x in threadpoolctl.threadpool_info() if x.get("internal_api") == "openblas"})
real_pins = O._apply_pins_to_bounds
FORCE = {"how": "free", "seen": 0}


def forced(bounds, *a, **k):
    out = list(real_pins(bounds, *a, **k))
    if FORCE["how"] != "free" and len(out) >= 96:
        FORCE["seen"] += 1
        lo, hi = out[0]
        out[0] = (0.0, 0.0) if FORCE["how"] == "off" else (min(spec.get("on_kw", 0.3), hi), hi)
    return out


O._apply_pins_to_bounds = forced


def check(opt, r):
    now = opt.get_current_action(r, _WHY_T0)
    if "why_now" not in now:
        return False, False, now.get("space_reason"), {}
    sp = now["why_now"]["channels"][0]
    f, rows = sp.get("floor") or {}, sp.get("drivers") or []
    c1 = bool(r.power_schedule[0] > 0.05 and now["price"] == 3.0 and r.upper_temp_trajectory[1] > 18.15
              and now["space_reason"] == "later_floor" == sp["reason"] and sp["channel"] == "space"
              and f.get("zone") == "upper" and f["limit_c"] in (17.5, 18.0) and f["without_c"] < f["limit_c"]
              and datetime.fromisoformat(f["at"]) > _WHY_T0 + timedelta(hours=1))
    e = next((x for x in rows if x["code"] == "energy"), None)
    c2 = bool(rows and e and (rows[0]["code"], rows[0]["zone"], rows[0]["direction"]) == ("floor", "upper", "run")
              and e["direction"] == "idle" and e["cost"] < 0
              and {(x["code"], x["zone"]) for x in rows} == {("energy", ""), ("grid", ""), ("end_heat", ""), ("comfort", ""), ("ceiling", ""), ("floor", "upper"), ("floor", "lower")}
              and [abs(x["weight"]) for x in rows] == sorted((abs(x["weight"]) for x in rows), reverse=True)
              and abs(sum(abs(x["weight"]) for x in rows) - 100) < 0.5)
    return c1, c2, now["space_reason"], f


for out_c, room, *cap in spec["houses"]:  # a third figure is the pump's largest electrical power
    rng = np.random.default_rng(spec.get("seed", 1))
    for d in range(spec["draws"]):
        eps = rng.uniform(-1, 1, 97)
        prices = _WHY_DEAR if d == 0 else _WHY_DEAR * (1 + 1e-6 * eps[:96])
        rm = room if d == 0 else room + 0.01 * float(eps[96])
        for how in spec.get("force", ["free"]):
            FORCE.update(how=how, seen=0); t = time.time()
            opt, r = _why_solve(prices, out_c, rm, two_zone_enabled=True, buffer_tank_volume=500.0, **({"max_electrical_power": cap[0]} if cap else {})) if not spec.get("cold") else _why_solve(prices, out_c, rm, _WHY_HOME, two_zone_enabled=True)
            real_price = r.prices; r.prices = [round(p, 3) for p in r.prices]  # the check's == 3.0 reads the unmoved price
            c1, c2, why, f = check(opt, r) if how == "free" else (None, None, None, None)
            p = np.asarray(r.power_schedule); on = int(np.argmax(p > 0.05)) if (p > 0.05).any() else -1
            print(json.dumps(dict(run=label, kern=kern, house=[out_c, room, *cap], draw=d, how=how, J=float(r.objective_value), cost=float(r.predicted_cost),
                                  p0=float(p[0]), top=float(p.max()), t1=float(r.upper_temp_trajectory[1]), low=float(min(r.upper_temp_trajectory)), first=on, kwh=float(p.sum() / 4), c1=c1, c2=c2, why=why, floor=f, bounds=FORCE["seen"], s=round(time.time() - t, 2))), flush=True)

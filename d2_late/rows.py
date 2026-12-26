"""python rows.py TREE OUT GROUPS VARIANTS: T the 51 table houses, I combi installs, S the 12 with a circuit piped straight to the store, X every matrix house and each 16th other install; prices moved by a millionth per variant."""
import hashlib
import dataclasses
import json
import sys
import os
D = os.path.dirname(os.path.abspath(__file__)) + "/"
R = D
tree, tag, groups = sys.argv[1], sys.argv[2], sys.argv[3]
variants = int(sys.argv[4]) if len(sys.argv) > 4 else 1
sys.argv = ["solve.py", "run", tree, "x", "x"]
sys.path.insert(0, R)
src = open(R + "solve.py").read()
exec(src[:src.index('\nif what == "rows":')].replace("os.path.dirname(os.path.abspath(__file__))", repr(R)))
warnings.simplefilter("ignore")
seen, real_opt = {}, O.HeatPumpOptimizer.optimize


def kept(self, *a, **k):
    seen["o"] = self
    if "G" in groups:  # a pump that cannot duty-cycle, with a price on each start: the solve plans runs
        self.config = dataclasses.replace(self.config, clamp_planned_levels=True, cycling_cost=1.0)
    return real_opt(self, *a, **k)


O.HeatPumpOptimizer.optimize = kept
real_bands = O.HeatPumpOptimizer._solve_objectives


def bands(self, h):
    seen["floor"] = np.asarray(h.temp_min_bounds) if np.ndim(h.temp_min_bounds) == 1 else np.min(h.temp_min_bounds, axis=0)  # the house's own floor, step by step
    return real_bands(self, h)


O.HeatPumpOptimizer._solve_objectives = bands
INST = "61,125,133,173,177,183,217,223,231,271,287,297,503,621,685,693,901".split(",")
PIPED = "831,833,837,839,841,845,847,849,853,855,857,861".split(",")


def tap(w, d, rooms):
    """The coldest water the tap gives within the house's own hours, and the warmest room, degC."""
    if not isinstance(w, dict) or not len(d["dhw"]) or "dhw_windows" not in w["config"]:
        return {}
    p, t = TM.ThermalParameters.from_config(w["config"]), np.arange(len(d["dhw"]) - 1) / 4.0
    spans = [[int(x[:2]) + int(x[3:]) / 60.0 for x in part.strip().split("-")] for part in w["config"]["dhw_windows"].split(",")]
    asked = np.any([(t >= a) & (t < b) for a, b in spans], axis=0)
    return {"tap": round(float(np.min([p.dhw_store.tap_temp_for_store(x) for x in np.array(d["dhw"][1:])[asked]])), 1), "hot": round(max(float(x.max()) for x in rooms), 1)}


def group(i, kind, name, w):
    if kind == "table":
        return "T"
    key = name.split(" ")[0]
    if kind == "matrix":
        return "X"
    p = TM.ThermalParameters.from_config(w["config"])
    if p.slab_fed_direct and p.two_zone_enabled and not p.combi_tank_active and kind == "install":
        return "O"
    return "I" if key in INST else "S" if key in PIPED else "X" if i % 16 == 0 and not TM.ThermalParameters.from_config(w["config"]).combi_tank_active else ""


with open(D + f"out/{tag}.jsonl", "a") as f:
    for i, (kind, name, w) in enumerate(json.load(open(D + "rows.json"))):
        g = group(i, kind, name, w)
        if not g or g not in groups:
            continue
        key = f"{'h' if name.startswith('house') else 'c'}{name.split(' ')[1]}" if kind == "table" else name if kind == "matrix" else name.split(" ")[0]
        for v in range(variants):
            d = solve(kind, w, v)
            s, hot = np.array(d["space"]), np.array(d["hot"])
            floor = seen.get("floor", d["min"])
            rooms = [np.array(d[k][1:]) for k in ("upper", "lower") if d[k]] or [np.array(d["room"][1:])]
            need, tank = np.array(d["need"] or [0.0]), np.array(d["dhw"][1:] or [99.0])
            m = min(len(need), len(tank))
            r = {"row": g + " " + key, "v": v, "plan": hashlib.md5(np.concatenate([s, hot]).tobytes()).hexdigest()[:10], "cpu": d["cpu"], "evals": getattr(seen["o"], "_evaluations", None),
                 "bill": round(float(np.dot(d["prices"], s + hot)) / 4, 3), "over": round(sum(float(np.maximum(x - d["max"], 0).sum()) for x in rooms) / 4, 3),
                 "under": round(sum(float(np.maximum(floor - x, 0).sum()) for x in rooms) / 4, 3), "missed": round(float(np.maximum(need[:m] - tank[:m], 0).sum()) / 4, 3),
                 **tap(w, d, rooms), "miss": round(d["miss"] or 0.0, 1),
                 "price": round(d["obj"] + (d["miss"] or 0.0), 3)}
            print(json.dumps(r), file=f, flush=True)

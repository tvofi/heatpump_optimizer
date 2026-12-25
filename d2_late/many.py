"""python many.py TREE TAG set:id,... : solve rows, one line each with cpu, the plan's hash and figures, to many_TAG.jsonl."""
import hashlib
import json
import sys
import os
D = os.path.dirname(os.path.abspath(__file__)) + "/"
R = D
tree, tag, want = sys.argv[1], sys.argv[2], set(sys.argv[3].split(","))
variants = int(sys.argv[4]) if len(sys.argv) > 4 else 1
sys.argv = ["solve.py", "run", tree, "x", "x"]
sys.path.insert(0, R)
src = open(R + "solve.py").read()
exec(src[:src.index('\nif what == "rows":')].replace("os.path.dirname(os.path.abspath(__file__))", repr(R)))
warnings.simplefilter("ignore")
seen, real_opt = {}, O.HeatPumpOptimizer.optimize


def kept(self, *a, **k):
    seen["o"] = self
    return real_opt(self, *a, **k)


O.HeatPumpOptimizer.optimize = kept
real_bands = O.HeatPumpOptimizer._solve_objectives


def bands(self, h):
    seen["floor"] = np.asarray(h.temp_min_bounds) if np.ndim(h.temp_min_bounds) == 1 else np.min(h.temp_min_bounds, axis=0)  # the house's own floor, step by step
    return real_bands(self, h)


O.HeatPumpOptimizer._solve_objectives = bands
with open(D + f"out/{tag}.jsonl", "a") as f:
    for kind, name, w in json.load(open(D + "rows.json")):
        key = f"{'h' if name.startswith('house') else 'c'}{name.split(' ')[1]}" if kind == "table" else name.split(" ")[0]
        if kind not in ("table", "install") or want != {"tables"} and key not in want or want == {"tables"} and kind != "table":
            continue
        for v in range(variants):
            d = solve(kind, w, v)
            s, hot = np.array(d["space"]), np.array(d["hot"])
            floor = seen.get("floor", d["min"])
            rooms = [np.array(d[k][1:]) for k in ("upper", "lower") if d[k]] or [np.array(d["room"][1:])]
            need, tank = np.array(d["need"] or [0.0]), np.array(d["dhw"][1:] or [99.0])
            m = min(len(need), len(tank))
            now = "main" not in tag  # main's own price is the old one
            over = [np.maximum(x - d["max"], 0.0) for x in rooms]
            less = sum((1.0 if len(over) == 1 else 0.5) * 5.0 * float((x ** 2).sum()) + O._COMFORT_FLOOR_L1 * float(x.sum()) for x in over) * seen["o"].config.comfort_weight if now else 0.0
            r = {"row": key, "v": v, "cpu": d["cpu"], "evals": getattr(seen["o"], "_evaluations", None), "sha": hashlib.sha256(np.round(np.concatenate([s, hot]), 6).tobytes()).hexdigest()[:10],
                 "kwh": round(float((s + hot).sum()) / 4, 2), "bill": round(float(np.dot(d["prices"], s + hot)) / 4, 3), "over": round(sum(float(np.maximum(x - d["max"], 0).sum()) for x in rooms) / 4, 2),
                 "under": round(sum(float(np.maximum(floor - x, 0).sum()) for x in rooms) / 4, 2), "missed": round(float(np.maximum(need[:m] - tank[:m], 0).sum()) / 4, 2),
                 "obj": d["obj"], "was": round(d["obj"] - less, 2), "miss": d["miss"], "store": round(float(np.mean(d["buffer"] or [0])), 1)}
            print(json.dumps(r), file=f, flush=True)

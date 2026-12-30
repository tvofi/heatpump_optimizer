"""repeats.py <dir>: in the merged tree's traces, starts equal to another start or to a finished run's end, and distinct ends (1e-3 kW) among the descents."""
import glob, json, sys
import numpy as np
T = dict(starts=0, equal_start=0, at_end=0, at_end_evals=0, descents=0, distinct_ends=0, evals=0, restart_evals=0, restart_gain=0, restarts=0)
for f in glob.glob(sys.argv[1] + "/merged--*.json"):
    for l, r in json.load(open(f)).items():
        if not any(k in l for k in ("winter", "shoulder", "flat")) or not any(x["phase"] == "move" for x in r["runs"]): continue
        for c in {x["call"] for x in r["runs"]}:
            rs = [x for x in r["runs"] if x["call"] == c]; seen, ends = set(), []; last = None; done = [tuple(m["x"]) for m in rs if m["phase"] == "move"]
            for x in rs:
                if x["phase"] == "CALL": continue
                T["evals"] += x["nfev"]
                if x["phase"] == "restart": T["restarts"] += 1; T["restart_evals"] += x["nfev"]; T["restart_gain"] += last is not None and (last - x["fun"]) > 2e-5 * abs(last)
                if x["phase"] != "descent": continue
                k = tuple(x["x0"]); T["starts"] += 1; T["equal_start"] += k in seen; seen.add(k); last = x["fun"]
                if k in {tuple(e) for e in ends}: T["at_end"] += 1; T["at_end_evals"] += x["nfev"]
                T["descents"] += 1; T["distinct_ends"] += not any(np.max(np.abs(np.array(e) - x["x"])) < 1e-3 for e in ends); ends.append(x["x"])
print(T)

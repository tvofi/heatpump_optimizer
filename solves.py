"""Solver work per tree from count.py's outputs: solves.py <fixture>"""
import json, sys, os
h = sys.argv[1]; R = {t: json.load(open(f"cnt-{t}-{h}.json")) for t in ("ref", "main", "head")}
def timed(r):  # cycles are updates; the reload adds one update before its cycle
    n = max(s["cycle"] for s in r["solves"]); return n
for t, r in R.items():
    c = r["counts"]; cpu = sum(s["cpu"] for s in r["solves"]); live = [s for s in r["solves"] if not s["asks"]]
    print(t, "solves", len(r["solves"]), "live", len(live), "nfev", c.get("nfev"), "live nfev", sum(s["counts"].get("nfev", 0) for s in live),
          "nit", c.get("nit"), "min calls", c.get("_scoped_minimize"), "batch", c.get("simulate_trajectory_batch"), "traj", c.get("simulate_trajectory"), "dhw_only", c.get("simulate_dhw_only"), "cpu_s", round(cpu, 1), "ms/nfev", round(1000 * cpu / max(1, c.get("nfev", 1)), 3), "updates", len(r["pub"]))
if len(R["ref"]["solves"]) < 60:
    for t, r in R.items():
        print("\n" + t)
        for i, s in enumerate(r["solves"], 1): print(i, "upd", s["cycle"], "nfev", s["counts"].get("nfev"), "cpu", round(s["cpu"], 1), "ms/nfev", round(1000*s["cpu"]/max(1,s["counts"].get("nfev",1)),2), s["asks"][-1:] or "live")

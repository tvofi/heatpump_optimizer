"""Compare two count.py outputs: cmp.py a.json b.json"""
import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:3])
print("cycles", a["cycles"], b["cycles"], "solves", len(a["solves"]), len(b["solves"]))
for k in sorted(set(a["counts"]) | set(b["counts"])): print(f"{k:32} {a['counts'].get(k)} {b['counts'].get(k)}")
for i, (x, y) in enumerate(zip(a["solves"], b["solves"]), 1):
    d = {w: sorted(k for k in set(x[w]) | set(y[w]) if x[w].get(k) != y[w].get(k)) for w in ("in", "out")}
    print(i, "nfev", x["counts"].get("nfev"), y["counts"].get("nfev"), "cpu", x["cpu"], y["cpu"], "in-diff", d["in"][:8], "out-diff", len(d["out"]), "of", len(x["out"]), d["out"][:6])
print("cpu total", sum(s["cpu"] for s in a["solves"]), sum(s["cpu"] for s in b["solves"])); print(a["cost"]); print(b["cost"])

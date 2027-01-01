"""show.py A.json [B.json]: rows, or B less A, per cell, and totals."""
import json, sys
def load(p):
    return json.load(open(p))
A = load(sys.argv[1])
if len(sys.argv) == 2:
    for k, r in A.items():
        r.pop("sched")
        print(k, {a: round(b, 3) if isinstance(b, float) else b for a, b in r.items()})
    print("cpu", sum(r["cpu"] for r in A.values()), "max", max((r["cpu"], k) for k, r in A.items()))
    sys.exit()
B = load(sys.argv[2])
only = sys.argv[3] if len(sys.argv) > 3 else ""
tot, worse, better, n = {}, [], [], 0
for k in A:
    if k not in B or only not in k:
        continue
    a, b = A[k], B[k]
    n += 1
    money = "settled" if "settled" in a else "obj"
    d = {m: (b.get(m) or 0) - (a.get(m) or 0) for m in (money, "cost", "deferred", "under", "over", "miss", "fuel")}
    for m, v in d.items():
        tot[m] = tot.get(m, 0) + v
    tot["cpu0"] = tot.get("cpu0", 0) + a["cpu"]; tot["cpu1"] = tot.get("cpu1", 0) + b["cpu"]
    tot["sp0"] = tot.get("sp0", 0) + a["spent"]; tot["sp1"] = tot.get("sp1", 0) + b["spent"]
    if a["sched"] != b["sched"] or abs(d[money]) > 1e-9:
        (worse if d[money] > 1e-6 else better).append((d[money], k, d, a[money], b["cpu"] / max(a["cpu"], 1e-9)))
print(f"n={n} changed={len(worse) + len(better)} better={len(better)} worse={len(worse)}", {k: round(v, 3) for k, v in tot.items()})
for name, rows in (("WORSE", sorted(worse, reverse=True)[:14]), ("BETTER", sorted(better)[:14])):
    print(name)
    for v, k, d, base, cpu in rows:
        print(f"  {k:36s} {v:+.3f} of {base:.1f}  cpu x{cpu:.2f} ", {m: round(x, 3) for m, x in d.items() if abs(x) > 5e-4})

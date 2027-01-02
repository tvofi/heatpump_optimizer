"""The rule for a sure answer, tried on every ask: A the plan did not move, B its ends disagree, C the room asked for is not reached by either floor"""
import json, glob
rows = {}
for d in ("b", "g"):
    for f in sorted(glob.glob(d + "/*.jsonl")):
        for l in open(f):
            r = json.loads(l); rows[(r["house"], r["ask"], "best" if r["how"] in ("cont+best",) else r["how"])] = {**rows.get((r["house"], r["ask"], r["how"]), {}), **r}
n = {}
for (h, a, k), r in rows.items():
    if k != "best" or (h, a, "whole") not in rows or not r.get("ends"): continue
    w, t = rows[(h, a, "whole")], rows[(h, "same", "today")]
    A = abs(r["kwh"] - t["kwh"]) < 0.02 * t["kwh"] and abs(r["coldest"] - t["coldest"]) < 0.1
    lo = min(e[0] for e in r["ends"])
    near = [e[1] for e in r["ends"] if e[0] <= lo + 0.03 * min(abs(lo), 150)]
    B = max(near) - min(near) > 0.05 * max(near)
    key = "settled" if "settled" in w and "settled" in r else "cost"
    err = r[key] - w[key]
    bad = abs(err) > 0.05 * w["cost"] or abs(r["coldest"] - w["coldest"]) > 0.3
    flag = "A"*A + "B"*B
    n[(bool(flag), bool(bad))] = n.get((bool(flag), bool(bad)), 0) + 1
    print(f"{h[:34]:34s} {a[:6]:6s} {r['pi']:6.1f}/{w['pi']:6.1f} dO {r['obj']-w['obj']:+6.2f} {key[:4]} err {err:+6.2f} of {w['cost']:5.1f} room {r['coldest']-w['coldest']:+5.2f} {'BAD' if bad else '   '} {flag:3s} gaps {max(near)-min(near):.1f} {'MISSED' if bad and not flag else ''}")
print("(flagged, off by over 5 % of the day or 0.3 K): count", n)

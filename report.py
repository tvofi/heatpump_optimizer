"""All tables of the result from the counting outputs that exist."""
import json, os
H = os.path.expanduser("~/"); L = lambda n: json.load(open(H + n + ".json")) if os.path.exists(H + n + ".json") else None
R = {n: L(n) for n in ("cnt-base", "cnt-head", "cnt-minus", "cnt-plus", "cnt-cure", "tag-base", "tag-head")}
print("have", [k for k, v in R.items() if v])
for n, r in R.items():
    if r: print(n, {k: r["counts"][k] for k in ("nfev", "nit", "_scoped_minimize", "_multi_start_minimize", "simulate_trajectory_batch", "simulate_trajectory", "compute_cop")}, "solves", len(r["solves"]), "cpu", round(sum(s["cpu"] for s in r["solves"]), 1), r["cost"]["cpu_ratio"])
def same(a, b):
    x, y = R[a], R[b]
    if x and y: print("same", a, b, "solves in", sum(p["in"] == q["in"] for p, q in zip(x["solves"], y["solves"])), "out", sum(p["out"] == q["out"] for p, q in zip(x["solves"], y["solves"])), "nfev", sum(p["counts"]["nfev"] == q["counts"]["nfev"] for p, q in zip(x["solves"], y["solves"])), "of", len(x["solves"]), len(y["solves"]))
for p in (("cnt-base", "cnt-minus"), ("cnt-head", "cnt-plus"), ("cnt-head", "tag-head"), ("cnt-base", "tag-base")): same(*p)
c, h, b = R["cnt-cure"], R["tag-head"], R["tag-base"]
if c and "pub" in c:
    # each cured solve in order against the uncured ones: which are missing, are the rest equal
    hs = R["cnt-head"]["solves"]; i = 0; gone = []
    for s in c["solves"]:
        while i < len(hs) and (hs[i]["in"] != s["in"] or hs[i]["out"] != s["out"]): gone.append(i + 1); i += 1
        i += 1
    print("cure: solves of head not made", gone, "walk ended at", i, "of", len(hs))
def pubdiff(x, y, n):
    if x and y and x.get("pub") and y.get("pub"):
        for k, (p, q) in enumerate(zip(x["pub"], y["pub"]), 1):
            d = [z for z in sorted(set(p) | set(q)) if p.get(z) != q.get(z)]
            if d: print(n, "cycle", k, len(d), "of", len(p), [(z, p.get(z), q.get(z)) for z in d[:5]])
        print(n, "cycles", len(x["pub"]), len(y["pub"]))
pubdiff(h, c, "published head/cure"); pubdiff(b, h, "published base/head")
if h and b:
    for w, t in ((h, "head"), (b, "base")):
        by = {}
        for s in w["solves"]: by[s["cycle"]] = by.get(s["cycle"], 0) + s["counts"]["nfev"]
        print(t, "nfev by cycle", by, "timed", sum(v for k, v in by.items() if k > 1 and k % 2))
    for i, (p, q) in enumerate(zip(b["solves"], h["solves"]), 1): print(i, "cycle", q["cycle"], p["counts"]["nfev"], q["counts"]["nfev"], q["asks"][-1:] or "live plan", "" if p["in"] == q["in"] else "MOVED")
    cb = {}
    for s in c["solves"]: cb[s["cycle"]] = cb.get(s["cycle"], 0) + s["counts"]["nfev"]
    print("cure timed", sum(v for k, v in cb.items() if k > 1 and k % 2))

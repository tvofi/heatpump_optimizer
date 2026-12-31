import json, sys, os, numpy as np
O = sys.argv[1]
print("lowest room C, base -> head (paired difference, 2 se) | degree hours under the floor, base -> head | kW")
for m in ("none", "live"):
    a, b = (json.load(open(f"{O}/rooms-{m}-{t}.json")) for t in ("base", "head"))
    for k in a:
        g = lambda q, f: np.array([c[f] for c in q[k]]); d = g(b, "low") - g(a, "low"); u = g(b, "under") - g(a, "under"); n = len(d)
        print(f"{k:36s} {g(a,'low').mean():6.2f} -> {g(b,'low').mean():6.2f} ({d.mean():+.2f} +-{2*d.std()/n**.5:.2f}) worst {g(a,'low').min():.2f} -> {g(b,'low').min():.2f} | {g(a,'under').mean():5.2f} -> {g(b,'under').mean():5.2f} ({u.mean():+.2f} +-{2*u.std()/n**.5:.2f}) | {g(a,'kw').mean():.3f} -> {g(b,'kw').mean():.3f}")

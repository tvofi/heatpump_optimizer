"""rv_table.py <base.json> <head.json>...: mean error, lean and worst-6-h shortfall (%), base -> head, and the paired difference of the error with 2 standard errors."""
import json, sys, numpy as np
for a, b in zip(sys.argv[1::2], sys.argv[2::2]):
    a, b = json.load(open(a)), json.load(open(b))
    for k in a:
        x, y = (np.array(d[k]["err"]) * 100 for d in (a, b)); d = abs(y) - abs(x); se = 2 * d.std() / len(d) ** .5
        s = [np.mean(q[k]["short"]) * 100 for q in (a, b)]
        print(f"{k:72s} err {abs(x).mean():5.1f} -> {abs(y).mean():5.1f} ({d.mean():+5.1f} +-{se:3.1f}) lean {x.mean():+5.1f} -> {y.mean():+5.1f} short {s[0]:4.1f} -> {s[1]:4.1f}", "WORSE" if d.mean() > se else "better" if d.mean() < -se else "")

import json, sys, numpy as np
for m in ("none", "live"):
    a, b = (json.load(open(f"{sys.argv[1]}/low-{m}-{t}.json")) for t in ("base", "head"))
    for s in sorted({k.split(" |")[0] for k in a}):
        for q, name in (("err", "demand error"), ("short", "worst 6 h short")):
            x, y = (np.concatenate([np.abs(np.array(d[k][q])) * 100 for k in d if k.startswith(s)]) for d in (a, b)); d = y - x
            print(f"{s:24s} {m:4s} {name:15s} mean over the 5 ages {x.mean():5.2f} -> {y.mean():5.2f} % ({d.mean():+.2f} +-{2*d.std()/len(d)**.5:.2f})")

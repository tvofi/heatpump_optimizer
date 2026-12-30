import json, sys, statistics as st
from collections import defaultdict
D = {}
for t, fn in (a.split("=") for a in sys.argv[1:]):
    d = defaultdict(list)
    for l in open(fn):
        r = json.loads(l); d[r["label"]].append(r)
    D[t] = d
m = lambda rs, f: st.median(f(r) for r in rs)
labels = [l for l in next(iter(D.values()))]
print("| scenario | tree | n | CPU ms | ratio to reference | evals | batches | rows | ms/batch | batch ms | rest ms |\n|---|---|---|---|---|---|---|---|---|---|---|")
for l in labels:
    for t, d in D.items():
        if l not in d: continue
        r = d[l]
        print(f"| {l} | {t} | {len(r)} | {m(r,lambda x:x['cpu']):.0f} | {m(r,lambda x:x['cpu']/x['unit']):.1f} | {r[0]['evals']} | {r[0]['batches']} | {r[0]['rows']} | {m(r,lambda x:x['batch_ms']/max(1,x['batches'])):.3f} | {m(r,lambda x:x['batch_ms']):.0f} | {m(r,lambda x:x['cpu']-x['batch_ms']):.0f} |")

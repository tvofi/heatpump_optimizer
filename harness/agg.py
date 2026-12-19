# Aggregates cells.jsonl from m1_card.mjs: per metric, per element key, which
# cells (state/lang/view/theme/mode) carry it.
import json, sys, collections
f = sys.argv[1]
rows = [json.loads(l) for l in open(f)]
print("cells", len(rows), "driveErr", sum(1 for r in rows if r.get("driveError")), "harnessErr", sum(1 for r in rows if r.get("harnessError")))
def key(r): return (r["state"], r["lang"], r["view"], r["theme"], r["mode"])
for metric, kf in [("p1", lambda x: f"{x['a']} | {x['b']}"), ("p1o", lambda x: f"{x['kind']} {x['el']}"),
                   ("p2", lambda x: f"{x['el']} need {x['need']}"), ("f1", lambda x: x["el"]),
                   ("unreached", lambda x: x), ("noRing", lambda x: x), ("outOfOrder", lambda x: x.split('@')[0] + ' -> ' + x.split('-> ')[1].split('@')[0]),
                   ("p4", lambda x: x[:90]), ("hs", lambda x: x["target"] + " moves " + ",".join(x["moved"]))]:
    C = collections.defaultdict(set); worst = {}
    for r in rows:
        for x in r.get(metric) or []:
            k = kf(x); C[k].add(key(r))
            if metric == "p2": worst[k] = min(worst.get(k, 99), x["ratio"])
    print(f"== {metric}: {sum(len(v) for v in C.values())} (key,cell) pairs")
    for k, v in sorted(C.items(), key=lambda kv: -len(kv[1]))[:25]:
        dims = [sorted(set(c[i] for c in v)) for i in range(5)]
        print(f"  {len(v):5d} {k}  {('worst ' + str(worst[k])) if k in worst else ''}  states={dims[0][:6]}{'..' if len(dims[0])>6 else ''}({len(dims[0])}) langs={dims[1]} views={dims[2]} themes={dims[3]} modes={dims[4]}")

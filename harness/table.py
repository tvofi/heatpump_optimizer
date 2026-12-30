import glob, json, os, statistics as st
B = os.path.expanduser("~/brc")
names = ["head", "head2", "pbase", "patched", "old", "main"]
data = {n: [json.loads(next(l for l in open(f"{B}/run-{n}-{i}.log") if l.startswith("JSON "))[5:]) for i in range(1, 12)] for n in names}
med = st.median
def f(v): return f"{med(v):.1f} ({min(v):.1f}-{max(v):.1f})"
print("arch:", {d["arch"] for n in names for d in data[n]})
print("| scenario | tree | n | times reference: median (min-max) | CPU ms: median (min-max) | evaluations | simulate steps | objective | recorded x3 limit | reps over limit |\n|---|---|---|---|---|---|---|---|---|---|")
for s in data["head"][0]["scen"]:
    for n in names:
        r = [d["scen"][s] for d in data[n]]
        u = lambda k: "/".join(str(x) for x in sorted({y[k] for y in r}))
        print(f"| {s} | {n} | {len(r)} | {f([x['ratio'] for x in r])} | {f([x['cpu_ms'] for x in r])} | {u('evals')} | {u('steps')} | {med([x['objective'] for x in r]):.6f} | {r[0]['limit']:.1f} | {sum(x['ratio']>x['limit'] for x in r)} |")
print("\nreference CPU ms (the unit), median (min-max) per tree:")
for n in names:
    v = [x["unit_ms"] for d in data[n] for x in d["scen"].values()]
    print(n, f(v))
print("\nmedian of per-repeat paired CPU ratios (tree / old, tree / head):")
for s in data["head"][0]["scen"]:
    for n in names:
        print(s, n, "/old %.3f  /head %.3f" % tuple(med([data[n][i]["scen"][s]["cpu_ms"] / data[b][i]["scen"][s]["cpu_ms"] for i in range(11)]) for b in ("old", "head")))

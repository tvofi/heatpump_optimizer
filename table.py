import json, numpy as np
eq = json.load(open("equal-old.json"))
figs = {r["row"]: r for r in map(json.loads, open("pair-old/out/figures.jsonl"))}
ids = {l.split(" | ")[1]: l.split(" | ")[0] for l in open("rows.txt")}
med = lambda r, s, k: float(np.median([f[k] for f in r[s]]))
spread = lambda r, k: max(f[k] for f in r["main"]) - min(f[k] for f in r["main"])
out = ["| # | row | plans | number v11.3.5 -> now (null) | money (null) | hot water missed K*h (null) | rooms under min K*h (null) | class |", "|---|---|---|---|---|---|---|---|"]
for name, i in sorted(ids.items(), key=lambda x: int(x[1])):
    e = eq[name]
    if not e["differs_in"]:
        out.append(f"| {i} | {name[6:80]} | equal bit for bit | | | | | |"); continue
    r = figs[name]
    cell = lambda k: f"{med(r,'main',k):.2f} -> {med(r,'head',k):.2f} ({spread(r,k):.2f})"
    out.append(f"| {i} | {name[6:80]} | differ | {cell('number')} | {cell('money')} | {cell('water')} | {cell('cold')} | {r['class']} |")
open("table-old.md", "w").write("\n".join(out) + "\n")

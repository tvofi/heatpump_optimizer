import collections, glob, json, os

W = "@ROOT@/work/"
S = json.load(open(W + "sites.json"))
rows = [json.loads(l) for l in open(W + "rows.jsonl")]
killed = {r["site"] for r in rows if r["status"] == "killed"}
early = json.load(open(W + "early.json"))
killed |= {e["site"] for e in early}
done = {(r["site"], r["script"]) for r in rows}
op = [s for s in S if s["id"] not in killed]
print("sites", len(S), "killed or adopted", len(S) - len(op), "open", len(op))
todo = [s for s in op if (s["id"], s["kb"]) not in done]
c = collections.Counter(s["kb"] or "-none-" for s in todo)
print("open, ledger script not yet driven:", sum(c.values()), c.most_common(14))

T = {}
for f in sorted(glob.glob(W + "trace/*.json")):
    d = json.load(open(f))
    name = "tests/" + os.path.basename(f)[:-5] + ".py"
    t = d["times"]
    cum = [0]
    for x in t:
        cum.append(cum[-1] + x)
    T[name] = (d["reach"], cum)
    print(name, "rc", d["rc"], "fails", d["fails"][:5], "failed", d["failed"], "units", len(t), "secs", round(cum[-1]),
          "nsites", d["nsites"], "reached", len(d["reach"]), "slowest unit", round(max(t)))

# upper bound per forked mutant: from its first reaching unit to the end of the script
for name, (reach, cum) in T.items():
    mine = [s for s in todo if s["kb"] == name]
    if not mine:
        continue
    rem = [cum[-1] - cum[reach[s["id"]][0]] for s in mine if reach.get(s["id"])]
    only = [sum(cum[u + 1] - cum[u] for u in reach[s["id"]]) for s in mine if reach.get(s["id"])]
    print(name, "open", len(mine), "reached", len(rem), "core-h to script end", round(sum(rem) / 3600, 1),
          "core-h reaching units only", round(sum(only) / 3600, 1))

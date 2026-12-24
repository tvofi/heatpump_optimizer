"""compare.py DIR: DIR/<tree>.<run>.jsonl of trees base, before, head; per row the least processor time and the three plans' figures."""
import collections, glob, json, os, sys
got = collections.defaultdict(dict)
for p in sorted(glob.glob(sys.argv[1] + "/*.jsonl")):
    tree = os.path.basename(p).split(".")[0]
    for line in open(p):
        d = json.loads(line)
        k = (d["set"], d["i"])
        kept = got[k].get(tree)
        got[k][tree] = d if kept is None or d["cpu"] < kept["cpu"] else kept
worse, slow, missed = [], [], []
for k, t in sorted(got.items()):
    if len(t) < 3:
        print(k, "incomplete", sorted(t))
        continue
    b, o, h = t["base"], t["before"], t["head"]
    bar = max(2 * b["cpu"], 5.0)
    print(*k, h["what"], f"cpu {b['cpu']} {o['cpu']} {h['cpu']} bar {bar:.1f} | obj {o['obj']} -> {h['obj']} | cost {o['cost']} -> {h['cost']} | late {o['late']} -> {h['late']} | miss {b['miss']} {o['miss']} {h['miss']}")
    if h["obj"] > o["obj"] + 1e-3:
        worse.append((k, round(h["obj"] - o["obj"], 3)))
    if h["cpu"] > bar:
        slow.append((k, h["cpu"], round(bar, 1)))
    if h["miss"] > 0:
        missed.append((k, h["miss"]))
print("ROWS", len(got), "HIGHER OBJECTIVE", worse, "OVER THE TIME BAR", slow, "MISSED HOT WATER", missed)
for name in ("cell", "house"):
    rows = [t for k, t in got.items() if k[0] == name and len(t) == 3]
    print(name, len(rows), {tree: (round(sum(t[tree]["obj"] for t in rows), 2), round(sum(t[tree]["cost"] for t in rows), 2), round(sum(t[tree]["cpu"] for t in rows), 1)) for tree in ("base", "before", "head")})

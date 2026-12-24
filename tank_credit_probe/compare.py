"""compare.py DIR: DIR/<tree>.<run>.jsonl of trees base, before, head, proof. Per row the least processor time, the plans' figures
and the work; then what breaks a condition: dearer, missed hot water, over the time bar, a cell's plan moved, a proof that differs."""
import collections, glob, json, os, sys
got = collections.defaultdict(dict)
for p in sorted(glob.glob(sys.argv[1] + "/*.jsonl")):
    tree = os.path.basename(p).split(".")[0]
    for line in open(p):
        d = json.loads(line)
        k = (d["set"], d["i"])
        kept = got[k].get(tree)
        got[k][tree] = d if kept is None or d["cpu"] < kept["cpu"] else kept
bad = collections.defaultdict(list)
asked = 0
for k, t in sorted(got.items()):
    if len(t) < 4:
        bad["INCOMPLETE"].append((k, sorted(t)))
        continue
    b, o, h, f = t["base"], t["before"], t["head"], t["proof"]
    bar = max(2 * b["cpu"], 5.0)
    print(*k, h["what"], f"cpu {b['cpu']} {o['cpu']} {h['cpu']} proof {f['cpu']} bar {bar:.1f} | obj {b['obj']} {o['obj']} {h['obj']} | miss {b['miss']} {o['miss']} {h['miss']}"
          f" | late {b['late']} {o['late']} {h['late']} | builds {o['builds']} {h['builds']} | steps {o['steps']} {h['steps']} | evals {b['evals']} {o['evals']} {h['evals']}")
    if h["obj"] > b["obj"] + 1e-3:
        bad["DEARER THAN BASE"].append((k, round(h["obj"] - b["obj"], 3), "base misses", b["miss"]))
    if h["obj"] + h["miss"] > b["obj"] + b["miss"] + 1e-3:
        bad["WORSE THAN BASE WITH THE MISS"].append(k)
    if h["obj"] + h["miss"] > o["obj"] + o["miss"] + 1e-3:
        bad["WORSE THAN BEFORE WITH THE MISS"].append((k, round(h["obj"] + h["miss"] - o["obj"] - o["miss"], 3)))
    if h["miss"] > 0:
        bad["MISSED HOT WATER"].append((k, b["miss"], h["miss"]))
    if h["cpu"] > bar:
        bad["OVER THE TIME BAR"].append((k, h["cpu"], round(bar, 1)))
    if k[0] == "cell" and h["plan"] != o["plan"]:
        bad["CELL PLAN MOVED"].append((k, o["obj"], h["obj"]))
    asked += len(h["buys"])
    if h["plan"] != f["plan"] or h["evals"] != f["evals"] or h["buys"] != f["buys"]:
        bad["PROOF DIFFERS"].append(k)
print("ROWS", len(got), "greedy passes compared", asked)
for name in ("INCOMPLETE", "DEARER THAN BASE", "WORSE THAN BASE WITH THE MISS", "WORSE THAN BEFORE WITH THE MISS", "MISSED HOT WATER",
             "OVER THE TIME BAR", "CELL PLAN MOVED", "PROOF DIFFERS"):
    print(name, len(bad[name]), bad[name])
for name in ("cell", "house"):
    rows = [t for k, t in got.items() if k[0] == name and len(t) == 4]
    print(name, len(rows), {tree: {n: round(sum(t[tree][n] for t in rows), 1) for n in ("cpu", "obj", "miss", "builds", "steps", "evals")} for tree in ("base", "before", "head", "proof")})
sys.exit(1 if any(bad[n] for n in ("INCOMPLETE", "WORSE THAN BASE WITH THE MISS", "CELL PLAN MOVED", "PROOF DIFFERS")) else 0)

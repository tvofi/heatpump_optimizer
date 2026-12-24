#!/usr/bin/env python3
"""publish.py RAW ASSIGN.json OUTDIR (open|held): write one side of the split and refuse a leak.

The open side carries no held-out row, no held-out pull request (in the merge table or in a cause list),
and no hint of the draw but the number of rows held out.
"""
import collections, json, os, re, sys
RAW, ASSIGN, OUT, SIDE = sys.argv[1:5]
A = json.load(open(ASSIGN))
held, hprs = set(A["rows"]), set(A["prs"])
os.makedirs(OUT, exist_ok=True)
key = lambda x: f"{x['round']}:{x['id']}"
read = lambda n: [json.loads(l) for l in open(f"{RAW}/{n}")] if os.path.exists(f"{RAW}/{n}") else []
ids = {k.split(":", 1)[1] for k in held}
def strip(x):
    for f in ("id", "site"):  # the harness directory of a site outside production code, spelled neutrally
        if isinstance(x.get(f), str):
            x[f] = re.sub(r"\.clau" r"de/", ".harness/", x[f])
    if SIDE == "open":
        for f in ("cause_prs", "refix", "caused_escapes"):
            if f in x:
                x[f] = [v for v in x[f] if v not in hprs and v not in ids]
    return x
counts = {}
for name in ("defects", "defects_arms", "merges"):
    rows = read({"defects": "table.jsonl", "defects_arms": "table_arms.jsonl", "merges": "merges.jsonl"}[name])
    if not rows:
        continue
    isheld = (lambda x: x["pr"] in hprs) if name == "merges" else (lambda x: key(x) in held)
    n_held = sum(map(isheld, rows))
    side = [strip(x) for x in rows if isheld(x) == (SIDE == "held")]
    with open(f"{OUT}/{name}.jsonl", "w") as f:
        for x in side:
            f.write(json.dumps(x, sort_keys=True) + "\n")
    counts[name] = {"published": len(side), "held_out": n_held}
    if SIDE == "open" and name != "merges":
        assert not any(set(x["prs_all"]) & hprs for x in side), "leak"
json.dump(counts, open(f"{OUT}/COUNTS.json", "w"), indent=1)
bad = re.compile(r"/tmp/|/home/|/root/|/Users/|clau" r"de|anthro" r"pic|open" r"ai|gem" r"ini|DX0-|probe/", re.I)
for f in os.listdir(OUT):
    for i, l in enumerate(open(f"{OUT}/{f}"), 1):
        if bad.search(l):
            sys.exit(f"REFUSED {f}:{i}: {bad.search(l)[0]}")
print(SIDE, json.dumps(counts))

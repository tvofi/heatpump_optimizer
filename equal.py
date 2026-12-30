"""equal.py A B OUT: per row, are two trees' plans bit for bit equal (every field of solve.py's line but cpu, four price variants)?"""
import glob, json, sys
def load(t):
    got = {}
    for p in glob.glob(f"out/{t}.*.jsonl"):
        for l in open(p):
            d = json.loads(l); d.pop("cpu", None)
            got[(d["set"] + " " + d["row"], d["variant"])] = d
    return got
a, b = load(sys.argv[1]), load(sys.argv[2])
rows = [f"{r[0]} {r[1]}" for r in json.load(open("rows.json"))]
res = {}
for n in rows:
    keys = [(n, v) for v in range(4)]
    missing = [k for k in keys if k not in a or k not in b]
    diff = sorted({f for k in keys if k not in missing for f in set(a[k]) | set(b[k]) if json.dumps(a[k].get(f)) != json.dumps(b[k].get(f))})
    err = sorted({x[k]["error"] for x in (a, b) for k in keys if k in x and "error" in x[k]})
    res[n] = {"missing": len(missing), "differs_in": diff, "errors": err}
json.dump(res, open(sys.argv[3], "w"), indent=1)
print(sys.argv[1], sys.argv[2], "rows", len(rows), "equal", sum(not (r["missing"] or r["differs_in"]) for r in res.values()), "differ", sum(bool(r["differs_in"]) for r in res.values()), "incomplete", sum(bool(r["missing"]) for r in res.values()), "with errors", sum(bool(r["errors"]) for r in res.values()))

import json, collections
W = "@ROOT@/work/"
rows = [json.loads(l) for l in open(W + "rows.jsonl")]
for st in ("error", "skip_error"):
    e = [r for r in rows if r["status"] == st]
    print(st, dict(collections.Counter(r["script"][6:-3] for r in e)))
    for (s, c), n in collections.Counter((r["script"][6:-3], r["check"][:150]) for r in e).most_common(12):
        print("  ", n, s, c)
heavy = ("tests/features.py", "tests/features_plan.py", "tests/features_model.py", "tests/features_actuation.py", "tests/entities.py")
for s in heavy:
    h = [r for r in rows if r["script"] == s]
    t = sorted(r.get("secs", 0) for r in h if r["status"] == "killed")
    print(s, dict(collections.Counter(r["status"] for r in h)), "killed secs median", t[len(t) // 2] if t else None, "sum", round(sum(t)))
rp = [json.loads(l) for l in open(W + "reprove.jsonl")]
for m in dict.fromkeys(x["id"] for x in rp):
    gs = [x for x in rp if x["id"] == m]
    print(m, len(gs), "of", gs[0]["of"], [(x["script"][6:-3], x["status"], x["check"][:70]) for x in gs if x["status"] != "survived"])
s = json.load(open(W + "status.json"))
print(s["nice"], s["others"], s["load"], s["sites_killed"], s["running"], s["base"])

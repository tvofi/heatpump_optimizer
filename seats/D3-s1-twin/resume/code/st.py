import json, collections
W = "@ROOT@/work/"


def rows(n):
    try:
        return [json.loads(l) for l in open(W + n)]
    except OSError:
        return []


r = rows("rows.jsonl")
print(len(r), dict(collections.Counter((x["method"], x["status"]) for x in r)))
print(collections.Counter(x["script"][6:-3] for x in r).most_common(12))
heavy = ("tests/features.py", "tests/features_plan.py", "tests/features_model.py", "tests/features_actuation.py", "tests/entities.py")
h = [x for x in r if x["script"] in heavy]
print("heavy rows", len(h), dict(collections.Counter((x["script"][6:-3], x["status"]) for x in h)),
      "median secs", sorted(x["secs"] for x in h)[len(h) // 2] if h else None)
rp = rows("reprove.jsonl")
for m in dict.fromkeys(x["id"] for x in rp):
    gs = [x for x in rp if x["id"] == m]
    print(m, len(gs), "of", gs[0]["of"], [(x["script"][6:-3], x["status"], x["check"][:90]) for x in gs if x["status"] != "survived"])
for n in ("verify.jsonl", "check.jsonl"):
    print(n, dict(collections.Counter(x["status"] for x in rows(n))))
print([(x["script"][6:-3], x["rc"], x["failed"], x["fails"][:4]) for x in rows("base.jsonl") if x["script"] in ("tests/entities.py", "tests/env_drift.py")])
s = json.load(open(W + "status.json"))
print(s["nice"], s["others"], s["load"], s["sites_killed"], s["running"])

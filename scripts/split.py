#!/usr/bin/env python3
"""split.py TABLE.jsonl ASSIGN.json SEEDFILE SHARE: the held-out part, drawn once and frozen.

Rows that share a fixing pull request, a roster group or a site are ONE cluster and fall on one side, so no
held-out defect has a sibling in the open part. Clusters are drawn per round by sha256(seed, cluster).
ASSIGN.json (row -> held) and the seed are kept off this branch.
"""
import collections, hashlib, json, os, sys
TABLE, ASSIGN, SEED, SHARE = sys.argv[1:5]
if os.path.exists(ASSIGN):
    sys.exit("the assignment exists: it is drawn once")
seed = open(SEED).read().strip()
rows = [json.loads(l) for l in open(TABLE)]
up = {}
def find(a):
    while up.setdefault(a, a) != a:
        up[a] = up[up[a]]
        a = up[a]
    return a
for x in rows:
    me = f"row:{x['round']}:{x['id']}"
    for k in [f"pr:{n}" for n in x["prs_all"]] + [f"group:{x['round']}:{g}" for g in x["groups"]] + ([f"site:{x['site']}"] if x["site"] else []):
        a, b = sorted((find(me), find(k)))
        up[b] = a
cl = collections.defaultdict(list)
for x in rows:
    cl[find(f"row:{x['round']}:{x['id']}")].append(x)
strata = collections.defaultdict(list)
for k, v in cl.items():  # by round, and whether the cluster holds a production fix, so both sides have both
    strata[(max(x["round"] for x in v), any(x["fixed"] for x in v), v[0]["kind"] == "sweep-site")].append((hashlib.sha256(f"{seed}|{k}".encode()).hexdigest(), k, len(v)))
held = set()
for s in strata.values():
    want, got = float(SHARE) * sum(n for *_, n in s), 0
    for _h, k, n in sorted(s):
        if got + n / 2 <= want:
            held.add(k)
            got += n
prs = sorted({n for k in held for x in cl[k] for n in x["prs_all"]})
json.dump({"rows": sorted(f"{x['round']}:{x['id']}" for k in held for x in cl[k]), "prs": prs}, open(ASSIGN, "w"))
sizes = sorted((len(v) for v in cl.values()), reverse=True)
print("clusters", len(cl), "largest", sizes[:6], "rows", len(rows), "held", sum(len(cl[k]) for k in held), "of them fixed", sum(x["fixed"] for k in held for x in cl[k]))

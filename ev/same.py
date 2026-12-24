import json
r, n = json.load(open("rcells.json")), json.load(open("ncells.json"))
for c in n:
    a, b = r[c], n[c]
    ok = all(a[k] == b[k] for k in ("s", "d", "published", "evals", "starts", "sims"))
    print(c, "same plan, price, evaluations, starts, rows" if ok else ("DIFFERS", a["published"], b["published"], a["evals"], b["evals"], a["sims"], b["sims"]))

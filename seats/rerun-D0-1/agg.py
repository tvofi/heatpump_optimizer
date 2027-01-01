import glob, json, os, collections
G = os.path.expanduser("~/work/grid")
def load(d):
    return [json.loads(l) for f in sorted(glob.glob(f"{G}/{d}/*.jsonl")) for l in open(f)]
for name in ("dp", "strict", "race"):
    r = load(name)
    if not r:
        continue
    print(name, len(r), "keys", sorted(r[0])[:40], "errors", sum(1 for x in r if x.get("error")))

def h24(r): return [x for x in r if x["cell"].endswith("/24h")]
def stats(v):
    m = max(v)
    rest = sorted(v); rest.remove(m)
    return dict(n=len(v), mean=round(sum(v)/len(v), 4), min=round(min(v), 4), max=round(m, 4), drop_best_mean=round(sum(rest)/len(rest), 4))
dp, st = load("dp"), load("strict")
d = h24(dp)
print("dp24 all", stats([x["gain"] for x in d]))
print("dp24 ok", stats([x["gain"] for x in d if x["ok"]]), "not ok", sum(not x["ok"] for x in d))
print("sample gaps", dp[0]["gaps"], st[0]["gaps"], st[0]["ok"], st[0]["gain"])
print("dp1200 short", sum(x["gaps"] > 0 for x in dp), "dp1200 short>1e-9", sum(x["gaps"] > 1e-9 for x in dp))
print("strict", len(st), "ok", sum(bool(x["ok"]) for x in st), "breach_dp==0", sum(x["breach"][1] <= 1e-9 for x in st),
      "cheaper", sum(x["gain"] > 0 for x in st), "ok&cheaper", sum(x["gain"] > 0 and bool(x["ok"]) for x in st), "gain", stats([x["gain"] for x in st]))
rc = load("race")
print("race n", len(rc), "starts keys", sorted(rc[0]["starts"]))
g = [(x["starts"]["gap"], x["cell"], x["starts"].get("parity_ok", x["starts"].get("ok"))) for x in rc]
for label, v in (("all", [a for a, c, o in g]), ("parity", [a for a, c, o in g if o])):
    print("race", label, stats(v), "over0.1", sum(a > 0.1 for a in v), "flat cells", sum(c.startswith("flat/") for a, c, o in g if label == "all" or o), "flat over0.1", sum(a > 0.1 for a, c, o in g if c.startswith("flat/") and (label == "all" or o)))
print("race top", max((a, c) for a, c, o in g if o))

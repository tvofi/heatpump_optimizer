# leave-one-out over the raw per-cell rows, each figure computed as findings.mjs computes it
import json, os, re
W = os.environ["HOME"] + "/work/"
load = lambda n: [json.loads(l) for l in open(W + n)]
sav, loc, tip = load("sav.jsonl"), load("loc.jsonl"), load("tipE.jsonl")
S = [r for r in sav if r["st"] == "savings_page"]
t = [x for x in tip[0]["p"]["tips"] if x[2] and x[1] > 0]
err = [(abs(float(re.match(r"[0-9.]+", x[2].replace(",", "."))[0]) - x[1]) / x[1], x[1]) for x in t]
worst = max(err)[1]
print("01 drop worst price level", worst, "-> max %", round(100 * max(e for e, p in err if p != worst), 1))
d = {}
for r in loc:
    if r["lang"] in ("sv", "de", "nb"):
        d[r["lang"]] = d.get(r["lang"], 0) + sum(len(re.findall(r"\d\.\d", x["t"])) for x in r["m"]["texts"])
print("02 by lang", d, "total", sum(d.values()), "drop largest", sum(d.values()) - max(d.values()))
g = sorted(max(r["p"]["legend"]) for r in S)
print("03 cells", len(g), "max", g[-1], "next cell", g[-2])
s = sorted(max(x[0] for x in r["p"]["tracks"]) - min(x[0] for x in r["p"]["tracks"]) for r in S)
print("04 cells", len(s), "max", s[-1], "next cell", s[-2])

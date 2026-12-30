"""origin.py <dir>: which raw start (rank on the raw objective) the two kept eased starts came from, in the merged tree's traces."""
import glob, json, sys
from collections import Counter
best = Counter(); second = Counter()
for f in sorted(glob.glob(sys.argv[1] + "/merged--*.json")):
    for l, r in json.load(open(f)).items():
        rs = [x for x in r["runs"] if x["call"] == min(y["call"] for y in r["runs"])]
        mv = [x for x in rs if x["phase"] == "move"]
        if len(mv) < 3: continue
        rank, order, kept = 0, {}, []
        for x in rs:
            if x["phase"] != "descent": continue
            src = [m for m in mv if m["x"] == x["x0"] and m["x0"] != x["x0"]]
            if src: kept.append([tuple(m["x0"]) for m in src])
            else: rank += 1; order[tuple(x["x0"])] = rank
        if not any(k in l for k in ("winter", "shoulder", "flat")): continue
        got = [[order.get(o) for o in k] for k in kept]; print("%-26s eased from raw rank %s of %d; evaluations of the eased runs by rank %s" % (l, got, rank, [next((m["nfev"] for m in mv if tuple(m["x0"]) == s), 0) for s in order]))
        if got: best[str(got[0])] += 1
print(best)

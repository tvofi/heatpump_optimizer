"""report.py <dir>: per row, each variant's evaluations over the old tree's and its plan's change (%, objective + breach; below 0 is cheaper)."""
import json, glob, os, sys
d = {}
for f in glob.glob(sys.argv[1] + "/*--*.json"):
    v = os.path.basename(f).split("--")[0]
    for l, r in json.load(open(f)).items(): d.setdefault(l, {})[v] = r
vs = [v for v in ("old", "merged", "raw", "late1", "early1", "early2", "early1late1", "early1inplacelate1") if any(v in r for r in d.values())]
print("row | old evals, obj | " + " | ".join(vs[1:]))
tot = {v: [0, 0, 0.0, 0.0] for v in vs}
for l, r in sorted(d.items()):
    if "old" not in r: continue
    b = r["old"]; j = b["objective"] + b["breach"]; cells = []
    if "-all" not in sys.argv and all(abs(r[v]["evals"] - b["evals"]) < 1 and abs(r[v]["objective"] - b["objective"]) < 1e-6 for v in vs if v in r): continue
    for v in vs[1:]:
        if v not in r: cells.append("-"); continue
        q = r[v]; dj = q["objective"] + q["breach"] - j; e = q["evals"] / b["evals"]
        tot[v][0] += 1; tot[v][1] = max(tot[v][1], e); tot[v][2] += dj; tot[v][3] = max(tot[v][3], 100 * dj / max(abs(b["objective"]), 1))
        cells.append("%.2fx %+.3f%%" % (e, 100 * dj / max(abs(b["objective"]), 1)))
    print(l, "| %d, %.4f |" % (b["evals"], b["objective"]), " | ".join(cells))
for v in vs[1:]: print(v, "rows %d worst evals %.2fx sum of change %+.4f worst change %+.4f%%" % tuple(tot[v]))

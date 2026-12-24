"""compare_json.py RERUN.json PUBLISHED.json..: every vector or game measured again against the published value; the published files are merged, later wins."""
import json, sys
n = json.load(open(sys.argv[1])); o = {}
for f in sys.argv[2:]:
    j = json.load(open(f)); o.update(j["vectors"] if "vectors" in j else j)
n = n.get("vectors", n); bad = 0
for k in sorted(set(n) | set(o)):
    if k not in n or k not in o: print("only", "published" if k in o else "re-run", k); continue
    a, b = ({q: x.get(q) for q in ("moved", "dS", "verdict")} if "moved" in x else x for x in (n[k], o[k]))
    if a != b: bad += 1; print("DIFFERS", k, {q: (a.get(q), b.get(q)) for q in set(a) | set(b) if a.get(q) != b.get(q)})
print("measured again", len(n), "| differ", bad)

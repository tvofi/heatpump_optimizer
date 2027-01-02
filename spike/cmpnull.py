"""cmpnull.py BASE.json NEW.json: every value of two runs of null.py that differs, the solve's own milliseconds apart."""
import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:3]); D = {}; n = 0
def walk(x, y, p, cell):
    if isinstance(x, dict) and isinstance(y, dict):
        for k in set(x) | set(y): walk(x.get(k, "<none>"), y.get(k, "<none>"), f"{p}/{k}", cell)
    elif isinstance(x, list) and isinstance(y, list) and not len(x) - len(y):
        for i, (m, q) in enumerate(zip(x, y)): walk(m, q, f"{p}[{i}]", cell)
    elif x != y and "_ms" not in p: D.setdefault(p, []).append((cell, str(x)[:50], str(y)[:50]))
for c in a:
    n += 1; walk(a[c], b.get(c), "", c)
print("RESULT cells", n, "raised", [c for c in a if isinstance(a[c], str)][:4], "paths that differ", len(D))
for p, r in sorted(D.items(), key=lambda q: -len(q[1]))[:40]: print("  ", p, len(r), r[:2], sorted({c.split("/")[1] for c, *_ in r})[:12])

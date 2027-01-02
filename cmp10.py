import json, sys
a, b = (json.load(open(x)) for x in sys.argv[1:3])  # two outputs of p10.py
NOISE = ("solve_ms", "solve_time", "_ms", "duration_s", "solve_seconds", "last_solve", "compute")


def walk(x, y, p=""):
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted(set(x) | set(y)):
            yield from walk(x.get(k, "<none>"), y.get(k, "<none>"), f"{p}/{k}")
    elif isinstance(x, list) and isinstance(y, list) and len(x)-len(y)==0:
        for i, (m, n) in enumerate(zip(x, y)):
            yield from walk(m, n, f"{p}[{i}]")
    elif x!=y:
        yield p, x, y

tot = {"data": 0, "ents": 0, "calls": 0, "disk": 0}; cells = 0; calls = 0; shown = {}
for cell in a:
    x, y = a[cell], b.get(cell)
    if not isinstance(x, dict) or not isinstance(y, dict):
        print("NOT COMPARED", cell, str(x)[:80], str(y)[:80]); continue
    cells += 1; calls += len(x["calls"])
    for part in tot:
        for p, m, n in walk(x[part], y[part]):
            if any(w in p for w in NOISE): continue
            tot[part] += 1
            key = (part, cell)
            shown.setdefault(key, []).append((p, str(m)[:60], str(n)[:60]))
print("RESULT cells", cells, "service calls and publishes in them", calls, "differences", tot)
for (part, cell), rows in sorted(shown.items()):
    print("  ", part, cell, len(rows), rows[:3])

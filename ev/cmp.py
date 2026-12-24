import json, sys, collections
a, b = (json.load(open(p)) for p in sys.argv[1:3])
def d(x, y, p=""):
    if type(x) != type(y): yield p, x, y
    elif isinstance(x, dict):
        for k in sorted(set(x)|set(y)):
            if k == "_bytes": continue
            yield from d(x.get(k, "<absent>"), y.get(k, "<absent>"), p+"/"+k)
    elif isinstance(x, list):
        if len(x) != len(y): yield p+"#len", len(x), len(y)
        for i, (m, n) in enumerate(zip(x, y)): yield from d(m, n, p+f"/{i}")
    elif x != y: yield p, x, y
for s in a:
    if s == "fuzz": continue
    ds = list(d(a[s], b[s])); print(s, "DIFFS", len(ds), "bytes", a[s]["_bytes"], b[s]["_bytes"], [(p, str(x)[:80], str(y)[:80]) for p, x, y in ds[:4]])
c = collections.Counter(); ex = {}
for i, (u, v) in enumerate(zip(a["fuzz"], b["fuzz"])):
    assert u[:2] == v[:2]
    ds = list(d(u[2], v[2]))
    k = "equal" if not ds else f"base {u[2]}" if isinstance(u[2], str) else f"head {v[2]}" if isinstance(v[2], str) else "differs"
    if ds and isinstance(u[2], str): k = u[2] + " only at base"
    c[k] += 1
    if ds: ex.setdefault(k, []).append((u[1], [(p, str(x)[:60], str(y)[:60]) for p, x, y in ds[:3]]))
print("FUZZ", dict(c), "both raise", sum(isinstance(u[2], str) and u[2] == v[2] for u, v in zip(a["fuzz"], b["fuzz"])))
for k, v in ex.items():
    print("==", k)
    for e in v[:12]: print("  ", e)

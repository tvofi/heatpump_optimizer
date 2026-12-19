"""A correct per-scenario claim merge: stamp from main, claims per key."""
def _m(t):
    d = {}
    for l in t.splitlines():
        b = l.split("#", 1)[0].strip()
        if b:
            d.setdefault(b.split()[0], []).append(l)
    return d
def run_merge_driver(o, a, b, size="7", path=""):
    base, ours, theirs = (open(p).read() for p in (o, a, b))
    B, O, T = _m(base), _m(ours), _m(theirs)
    keep = []
    for k in list(T) + [k for k in O if k not in T]:
        if O.get(k) == T.get(k) or O.get(k) == B.get(k):
            keep += T.get(k, [])
        elif T.get(k) == B.get(k):
            keep += O.get(k, [])
        else:
            return 1
    head = [l for l in theirs.splitlines() if l.startswith("#") or not l.strip()]
    extra = [l for l in ours.splitlines() if l.startswith("# may-drift:") and l not in head]
    open(a, "w").write("\n".join(head + extra + keep) + "\n")
    return 0

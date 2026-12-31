"""cmp.py <a-prefix> <b-prefix>: two sets of plans.py pickles, field by field, to the bit."""
import sys, glob, pickle, collections
def load(p):
    d = {}
    for f in sorted(glob.glob(p + "*.pkl")):
        d.update(pickle.load(open(f, "rb")))
    return d
a, b = load(sys.argv[1]), load(sys.argv[2])
assert a.keys() == b.keys() and a, (len(a), len(b))
METER = {"work_spent"}  # counted work: meant to fall
err = [i for i in a if "error" in a[i] or "error" in b[i]]
print("houses", len(a), "errors", len(err))
for m, k in collections.Counter(a[i].get("error", "only in b") for i in err).most_common(5): print("  ", k, m)
ok = [i for i in a if i not in err]
moved = {i: [k for k in a[i]["got"] if a[i]["got"][k] != b[i]["got"][k] and k not in METER] for i in ok}
moved = {i: v for i, v in moved.items() if v}
print("compared", len(ok), "fields each", len(a[ok[0]]["got"]) - 1, "houses that moved", len(moved), dict(list(moved.items())[:12]))
print("hot water planned in", sum(a[i]["dhw"] > 0 for i in ok))
for side, d in (("a", a), ("b", b)):
    print(side, {k: sum(d[i]["reach"][k] for i in ok) for k in ("holds", "searches", "moved", "placed", "steps")},
          "houses searched", sum(d[i]["reach"]["searches"] > 0 for i in ok), "houses with room made", sum(d[i]["reach"]["moved"] > 0 for i in ok))
print("dropped work", sum(a[i]["got"]["work_dropped"] not in ("{}", {}) for i in ok), sum(b[i]["got"]["work_dropped"] not in ("{}", {}) for i in ok))
for key in ("store", "zones", "two", "groups", "one_store", "coil", "humid", "outlet", "partload", "off", "ext", "minutes", "shape"):
    c = collections.defaultdict(lambda: [0, 0, 0])
    for i in ok:
        t = c[a[i]["tag"][key]]; t[0] += 1; t[1] += a[i]["reach"]["searches"] > 0; t[2] += a[i]["reach"]["moved"] > 0
    print(key, "houses/searched/room made", {str(k): tuple(v) for k, v in sorted(c.items(), key=str)})

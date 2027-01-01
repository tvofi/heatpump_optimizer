"""cmp3.py base.json head.json [-v]: each difference beside the floor that explains it."""
import json, sys, collections
(a, fa), (b, fb) = (json.load(open(f)) for f in sys.argv[1:3]); assert a.keys() == b.keys()
W = ("guard", "pump", "pin", "block", "resume"); d = collections.defaultdict(list)
OFF = (False, "None")
for k in a:
    conf, st, z, t = k.split("|")
    for w, x, y in zip(W, a[k], b[k]):
        if x != y: d[conf, st, int(z), w, x, y].append(float(t))
print("readings", 5 * len(a), "differ", sum(map(len, d.values())))
lost = collections.Counter()
for (conf, st, z, w, x, y), v in d.items():
    f0, f1 = fa[f"{conf}|{st}"][0][z], fb[f"{conf}|{st}"][0][z]; lo, hi = sorted((f0, f1)); m = .3 if w == "pump" else 0.
    if w in W[:3]: ok = f0 != f1 and all(lo + m - .01 <= t < hi + m + .01 for t in v) and x == (f0 > f1)
    else:
        line = max(15., min(f1, max(15., f1 - 1.5)))
        ok = z == 0 and x == "None" and max(v) <= line + .3 + .5 and min(v) > 15.25
    if "-v" in sys.argv or not ok: print("explained" if ok else "UNEXPLAINED", "|", conf, "|", st, "| zone", z, w, f"{x}->{y}", f"{min(v)}..{max(v)} n={len(v)} floor {f0}->{f1}")
    if x not in OFF and y in OFF: lost[w, conf] += len(v)
print("configs with a difference:", sorted({(k[0], k[3]) for k in d}))
print("let heat at base, not at head:", dict(lost))
for k in fa:
    if fa[k][0] != fb[k][0]: print("FLOOR", k, fa[k][0], "->", fb[k][0], "plan", fb[k][1])
for k in fb:
    if fb[k][0] != fb[k][1]: print("HEAD READ != PLAN", k, fb[k], "base read", fa[k][0])

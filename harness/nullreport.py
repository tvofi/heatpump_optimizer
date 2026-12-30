"""The null (each price up one part in a million) beside the change itself; percent of the objective, breach included."""
import glob, json, os, re, sys
R = sys.argv[1]
def load(d, v):
    out = {}
    for f in glob.glob(f"{R}/{d}/{v}--*.json"):
        for l, r in json.load(open(f)).items(): out[l] = (r["objective"] + r["breach"], r["objective"])
    return out
def grp(f, v): return {m[2]: (float(m[3]) + float(m[4]), float(m[3])) for m in (re.match(r"(\w+) (k=.*?) obj (\S+) breach (\S+)", l) for l in open(f"{R}/{f}")) if m and m[1] == v}
sets = [("stress", load("sw1", "old"), load("null", "old"), load("sw1", "patch"), load("null", "patch")), ("groups", grp("groups.txt", "old"), grp("gnull.txt", "old"), grp("groups.txt", "patch"), grp("gnull.txt", "patch"))]
print("row | old null | patch null | patch - old | patch - old, prices moved")
for name, o, on, p, pn in sets:
    for l in sorted(o):
        if not all(l in x for x in (on, p, pn)): print(l, "MISSING"); continue
        s = max(abs(o[l][1]), 1); f = lambda a, b: 100 * (a[l][0] - b[l][0]) / s
        v = (f(on, o), f(pn, p), f(p, o), f(pn, on))
        if max(map(abs, v)) >= 0.005: print(l, "| " + " | ".join("%+.3f%%" % x for x in v))

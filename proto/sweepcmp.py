"""sweepcmp.py <dir>: every sweep scenario where head or latch-all leaves main's steps or plan, then the totals."""
import glob, json, sys
def L(v): return {r["label"]: r for f in glob.glob(f"{sys.argv[1]}/{v}.?.part") for r in (json.loads(x) for x in open(f) if x[0] == "{")}
m, h, l = L("main"), L("head"), L("latch-all")
def gap(a, b, k): return max(abs(x - y) for x, y in zip(a[k]["space"] + a[k]["dhw"], b[k]["space"] + b[k]["dhw"]))
print(len(m), len(h), len(l), "scenarios")
for k in m:
    if any((v[k]["steps"], v[k]["evals"], v[k]["objective"]) != (m[k]["steps"], m[k]["evals"], m[k]["objective"]) or gap(v, m, k) for v in (h, l)):
        print(k, *(f'{n} {v[k]["steps"]} ev {v[k]["evals"]} obj {v[k]["objective"]-m[k]["objective"]:+.6f} plan {gap(v, m, k):.4f}' for n, v in (("main", m), ("head", h), ("latch-all", l))), l[k]["note"], sep=" | ")
for n, v in (("main", m), ("head", h), ("latch-all", l)): print(n, sum(r["steps"] for r in v.values()), "steps", round(sum(r["cpu"] for r in v.values()), 1), "s CPU")

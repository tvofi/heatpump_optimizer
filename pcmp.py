"""Function-level calls x cost of the loop, three trees: pcmp.py <suffix> [n]. Per timed cycle, under the profiler (so inflated)."""
import pstats, sys, os
sfx = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 45; cyc = int(sys.argv[3]) if len(sys.argv) > 3 else 23
R = {}
for t in ("ref", "main", "head"):
    d = {}
    for (f, l, n), (cc, nc, tt, ct, _) in pstats.Stats(f"p-{t}-{sfx}.pst").stats.items():
        k = (os.path.basename(f), n); o = d.get(k, (0, 0, 0)); d[k] = (o[0] + nc, o[1] + tt, o[2] + ct)
    R[t] = d
for t, d in R.items(): print(t, "total tottime ms/cycle", round(sum(v[1] for v in d.values()) * 1000 / cyc, 2), "calls/cycle", round(sum(v[0] for v in d.values()) / cyc))
def g(t, k, i): return R[t].get(k, (0, 0, 0))[i]
for title, i in (("cumulative", 2), ("own", 1)):
    print(f"\nby |{title}| change head-ref, ms/cycle: ref main head | calls ref main head")
    ks = sorted(set(R["ref"]) | set(R["head"]) | set(R["main"]), key=lambda k: -max(abs(g("head", k, i) - g("ref", k, i)), abs(g("main", k, i) - g("ref", k, i))))[:N]
    for k in ks: print(f"{k[0]:24.24} {k[1][:44]:44}", *(f"{g(t,k,i)*1000/cyc:7.2f}" for t in R), "|", *(f"{g(t,k,0)/cyc:8.1f}" for t in R))

"""Follow-up tables. Run:  python3 report2.py OUTDIR   (no product imports)"""
import json, os, sys
import numpy as np

d0 = sys.argv[1]
M, SEEDS = ("scale", "gains", "rmse"), (1, 2, 3)


def load(path):
    return {(r["scale_true"], r["gains"], r["noise"], r["interval"], r["seed"]): r for r in json.load(open(path))["rows"]}


def tables(R, arms, groups, reads):
    val = lambda a, k, d, m: R[a][k]["reads"][str(d)][m]
    for gname, pick in groups:
        keys = [k for k in R[arms[0]] if pick(k)]
        cells = sorted({k[:4] for k in keys}, key=str)
        cell = lambda a, c, d, m: np.array([val(a, c + (s,), d, m) for s in SEEDS])
        print(f"\n## {gname} ({len(cells)} cells): scale/gains/rmse at " + " ".join(f"d{d}" for d in reads))
        for a in arms:
            print(a, " | ".join("/".join(f"{np.mean([val(a, k, d, m) for k in keys]):.4f}" for m in M) for d in reads))
            print(a, "null (mean seed max-min)", " | ".join("/".join(f"{np.mean([np.ptp(cell(a, c, d, m)) for c in cells]):.4f}" for m in M) for d in reads))
        for a in arms[1:]:
            for d in reads:
                out = []
                for m in M:
                    x = [cell("A", c, d, m) - cell(a, c, d, m) for c in cells]
                    out.append(f"{m} A-{a}={np.mean([v.mean() for v in x]):+.4f} A_worse={sum((v > 0).all() and v.mean() > 1e-3 for v in x)} "
                               f"A_better={sum((v < 0).all() and -v.mean() > 1e-3 for v in x)}")
                print(f"  paired A-{a} d{d}: " + "; ".join(out))


which = sys.argv[2]
if which == "fg":
    R = {a: load(os.path.join(d0, a + ".json")) for a in "AFG"}
    groups = [("eve all noise", lambda k: k[1] == "eve"), ("constant all noise", lambda k: k[1] != "eve")]
    groups += [(f"{g} noise {n}", lambda k, g=g, n=n: (k[1] == "eve") == (g == "eve") and k[2] == n)
               for g in ("eve", "constant") for n in (0.0, 0.02, 0.05)]
    tables(R, "AFG", groups, (3, 7, 21, 60))
    print("\n## profile hours 9-14 at day 60, run (1.0, eve, 0.0, 15, 1); true 0.2")
    for a in "AFG":
        r = R[a][(1.0, "eve", 0.0, 15, 1)]["reads"]["60"]
        print(a, r["profile"][9:15], "all 24:", r["profile"])
else:
    R = {a: load(os.path.join(d0, "noise2", a + ".json")) for a in "AD"}
    groups = []
    for n in (0.1, "q0.1"):
        groups.append((f"noise {n}", lambda k, n=n: k[2] == n))
        groups += [(f"noise {n} {i}min", lambda k, n=n, i=i: k[2] == n and k[3] == i) for i in (15, 60)]
    tables(R, "AD", groups, (7, 21, 60))

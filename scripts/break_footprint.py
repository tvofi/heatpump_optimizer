"""break_footprint.py EVIDENCE S1_DIR OUT.json: attacks on the one positive result (coord_footprint says where defects arise).
b = log rate ratio per doubling of (value+1), S1's unit, outcome and controls, with controls S1 did not run. 95 % by pull request, 200 draws."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
import numpy as np
EV, S1, OUT = sys.argv[1:4]; sys.path.insert(0, S1 + "/scripts")
from s1lib import *
p = Panel(EV, S1 + "/data/churn.json"); j = ARMS.index("coord_footprint"); a = p.A[:, [j]]; pres = (p.raw[:, [j]] > 0).astype(float)
D = rows(f"{EV}/data/defects.jsonl")
def touch(keep):
    out = {}
    for d in D:
        if d["fixed"] and keep(d):
            t = out.setdefault((d["round"], min(d["prs"])), {})
            for f, n in d["functions"].items(): t[f] = max(n, t.get(f, 0))
    return {k: v for k, v in out.items() if v}
def dec(col, n=10):
    q = np.unique(np.quantile(col, np.linspace(0, 1, n + 1)[1:-1])); g = np.searchsorted(q, col); return (g[:, None] == np.arange(1, g.max() + 1)[None]).astype(float)
flex = np.hstack([p.base] + [dec(p.S[:, i]) for i in (0, 1, 2, 3, 4)])
ALL = prs_of(EV); Y = p.Y(ALL)
dim = lambda d: "".join(c for c in d["id"].split("-")[0] if c.isalnum())
CASES = {"S1 as published": (p.base, a, Y, None), "size and change in tenths": (flex, a, Y, None), "present or not, tenths": (flex, pres, Y, None)}
nc = p.file != "coordinator.py"; CASES["outside coordinator.py, tenths"] = (flex, a, Y, nc)
inn = ~nc; CASES["inside coordinator.py, tenths"] = (flex, a, Y, inn)
some = np.isin(p.file, np.unique(p.file[p.raw[:, j] > 0])); CASES["only files holding a coupled function"] = (flex, a, Y, some)
CASES["amount, coupled functions only"] = (p.base, a, Y, p.raw[:, j] > 0)
rep = p.Y(touch(lambda d: d["kind"] == "report"));
if len(rep): CASES["reported from use, not by an auditor"] = (p.base, a, rep, None)
for r in ROUNDS: CASES[f"without round {r}"] = (flex, a, p.Y({k: v for k, v in ALL.items() if k[0] != r}), p.rd != r)
dims = sorted({dim(d) for d in D if d["fixed"]})
def run(n):
    X, Z, Yy, k = CASES[n]
    if k is not None:
        X, Z, Yy = X[k], Z[k], Yy[:, k]; Yy = Yy[Yy.any(1)]
    X = X[:, X.any(0)]; Q = np.hstack([X, Z]); P = np.r_[np.full(X.shape[1], 1e-2), .05]; b = poisson(Q, Yy.sum(0), pen=P); rng = np.random.default_rng(3)
    bs = [poisson(Q, rng.multinomial(len(Yy), np.full(len(Yy), 1 / len(Yy))) @ Yy, pen=P, b=b)[-1] for _ in range(200)]
    return n, [round(float(v), 3) for v in (b[-1], *np.percentile(bs, [2.5, 97.5]))], len(Yy), int(Yy.sum())
if __name__ == "__main__":
    with ProcessPoolExecutor(4, multiprocessing.get_context("fork")) as ex: res = list(ex.map(run, CASES))
    for r in res: print(f"{r[0]:42} b {r[1][0]:6.3f} ({r[1][1]:.3f}, {r[1][2]:.3f})  fixing PRs {r[2]} touches {r[3]}")
    # influence: the slope without each pull request in turn, by one Newton step from the full fit
    X = np.hstack([p.base, a]); P = np.r_[np.full(p.base.shape[1], 1e-3), .05]; b = poisson(X, Y.sum(0), pen=P); mu = np.exp(X @ b); H = np.linalg.inv((X * mu[:, None]).T @ X + np.diag(P))
    ks = [k for k, v in sorted(ALL.items()) if any((k[0], f) in p.at for f in v)]; d = -(H @ X.T @ Y.T)[-1] + (H @ X.T @ mu)[-1] / len(Y); o = np.argsort(d)
    print("one pull request out, largest pulls on b:", [(ks[i], round(float(d[i]), 3)) for i in (*o[:3], *o[-3:])]); print("finding prefixes among fixed rows:", dims[:40])
    json.dump(res, open(OUT, "w"), indent=1)

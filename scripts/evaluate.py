#!/usr/bin/env python3
"""evaluate.py EVIDENCE CHURN.json OUT.json [--test DIR]: does a ranking learnt elsewhere find the defects of a set it never saw?
Default: each round in turn is left out. --test DIR: DIR/data/defects.jsonl holds other rows (the held-out ones), the fit uses all
open rows. Read per model: per cent of deviance explained beyond round means, and the share of touches lying in the functions
ranked first until a fifth of all statements is spent. `today` and `proposed` are one column each: the dS a function would give
if its share of every arm went, by that weights table."""
import json, sys
from pathlib import Path
import numpy as np
from s1lib import *
EV, CH, OUT = sys.argv[1:4]; TEST = sys.argv[5] if len(sys.argv) > 5 else None
p = Panel(EV, CH); tab = json.loads((Path(__file__).parent / "../proposed_weights.json").read_text())["arms"]
def local(which):
    g = np.zeros(len(p.names))
    for r in ROUNDS:
        k = p.rd == r; T = p.raw[k].sum(0)
        for j, a in enumerate(ARMS): g[k] += tab[a][which] * (np.log2(T[j] + 1) - np.log2(np.maximum(T[j] - p.raw[k][:, j], 0) + 1))
    return L(1000 * g)[:, None]
two = [ARMS.index(a) for a in ("coord_footprint", "coordinator_multiassigned_attrs")]
size, churn, both = p.S[:, [0, 1, 2, 5]], p.S[:, [3, 4, 5]], p.S
M = {"size": size, "changes": churn, "size+changes": both, "+all arms": np.hstack([both, p.A]), "+footprint, multiassigned": np.hstack([both, p.A[:, two]]),
     "+today's weights": np.hstack([both, local("today")]), "+proposed weights": np.hstack([both, local("proposed")]),
     "today's weights alone": local("today"), "proposed weights alone": local("proposed")}
rng = np.random.default_rng(11); st = 2 ** p.S[:, 1] - 1
touch = prs_of(EV); Yall = p.Y(touch); Ytest = p.Y(prs_of(TEST)) if TEST else None
def folds():
    if TEST: yield "held-out", np.ones(len(p.names), bool), Yall, np.ones(len(p.names), bool), Ytest; return
    for r in ROUNDS:
        t = p.rd == r; own = Yall[:, t].any(1); yield r, ~t, Yall[~own], t, Yall[own]
def shuffled(X):   # the arm columns moved among functions of one round and one size fifth
    X = X.copy(); s = np.searchsorted(np.quantile(p.S[:, 1], [.2, .4, .6, .8]), p.S[:, 1])
    for r in ROUNDS:
        for h in range(5): i = np.flatnonzero((p.rd == r) & (s == h)); X[i, both.shape[1]:] = X[rng.permutation(i), both.shape[1]:]
    return X
M["+all arms, shuffled"] = shuffled(M["+all arms"]); res = {}; pool = []
for name, tr, Ytr, te, Yte in folds():
    y = Yte[:, te].sum(0); res[name] = {"prs": len(Yte), "touches": int(y.sum())}; keep = {}
    for m, X in M.items():
        Z = np.hstack([np.ones((len(X), 1)), X]); b = poisson(Z[tr], Ytr[:, tr].sum(0), pen=np.r_[1e-3, np.full(X.shape[1], 25. if "arm" in m else 1.)])
        e = np.exp(np.clip(Z[te] @ b, -20, 6)); rate = e / np.maximum(st[te], 1); o = np.argsort(-rate); cum = np.cumsum(st[te][o]); top = o[cum <= .2 * cum[-1]]
        lam = e * y.sum() / e.sum(); rr = p.rd[te]; keep[m] = (lam, top)
        res[name][m] = {"deviance_pct": round(float(100) * (1 - dev(y, lam) / dev(y, np.full(len(y), y.mean()))), 2), "top_fifth_pct": round(float(100 * y[top].sum() / y.sum()), 1)}
    pool.append((keep, Yte[:, te]))
    # paired interval against size+changes, resampling the test pull requests
    for m in M:
        d = []
        for _ in range(300):
            w = rng.multinomial(len(Yte), np.full(len(Yte), 1 / len(Yte))) @ Yte[:, te]
            f = lambda q: float(np.sum(w * np.log(np.maximum(keep[q][0], 1e-9) / keep[q][0].sum()))) / max(w.sum(), 1)
            d.append(f(m) - f("size+changes"))
        res[name][m]["log_lik_per_touch_vs_size_changes"] = [round(v, 4) for v in (float(np.mean(d)), *np.percentile(d, [2.5, 97.5]).tolist())]
if len(pool) > 1:
    n = [len(q[1]) for q in pool]; tot = {}
    for m in M:   # all left-out rounds together: every pull request scored by a fit that never saw its round
        ll = np.concatenate([Yt @ (np.log(np.maximum(kp[m][0], 1e-9) / kp[m][0].sum()) - np.log(np.maximum(kp["size+changes"][0], 1e-9) / kp["size+changes"][0].sum())) for kp, Yt in pool]); t = np.concatenate([Yt.sum(1) for _, Yt in pool])
        b = [ll[i].sum() / t[i].sum() for i in (rng.integers(0, len(ll), len(ll)) for _ in range(2000))]
        tot[m] = [round(float(v), 4) for v in (ll.sum() / t.sum(), *np.percentile(b, [2.5, 97.5]))]
    res["all left-out rounds"] = tot
json.dump(res, open(OUT, "w"), indent=1)
for n, v in res.items():
    if "prs" not in v: print(n); [print(f"   {m:28s}", x) for m, x in v.items()]; continue
    print(n, v["prs"], v["touches"])
    for m in M: print(f"   {m:28s}", v[m])

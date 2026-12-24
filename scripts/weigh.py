#!/usr/bin/env python3
"""weigh.py EVIDENCE CHURN.json OUT.json [boot=300]: what halving each arm's stock is worth at the PIN, in per cent of a round's
defects avoided IF the association were causal (an upper reading: it is not shown to be). All arms are fitted together with size and
changes; a normal prior of sd 0.2 per doubling holds an arm with little evidence near zero. Two outcomes: all fixes, and fixes that
close no architecture finding (else an arm is rewarded for the findings that quote it). Shuffled null as in predict.py."""
import json, multiprocessing, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from s1lib import *
EV, CH, OUT = sys.argv[1:4]; B = int(sys.argv[4]) if len(sys.argv) > 4 else 300
TAU = 0.2; G = {}
def fit(X, A, y, b=None):
    k = X.shape[1]; return poisson(np.hstack([X, A]), y, pen=np.r_[np.full(k, 1e-3), np.full(A.shape[1], TAU ** -2)], b=b)
def worth(beta, pin):
    """per cent of the predicted touches at the PIN that go when every function's value of the arm is halved"""
    k = pin["X"].shape[1]; mu = np.exp(pin["X"] @ beta[:k] + pin["A"] @ beta[k:]); half = pin["A"] - L(pin["raw"] / 2)
    return 100 * np.array([(mu * (1 - np.exp(-beta[k + j] * half[:, j]))).sum() for j in range(half.shape[1])]) / mu.sum()
def job(a):
    name, seed, n = a; X, Y, A, pin = G[name]; rng = np.random.default_rng(seed); b0 = fit(X, A, Y.sum(0)); out = []
    for _ in range(n):
        b = fit(X, A, rng.multinomial(len(Y), np.full(len(Y), 1 / len(Y))) @ Y, b0); out.append((b[X.shape[1]:], worth(b, pin)))
    return name, "boot", out
def null(a):
    name, seed, n = a; X, Y, A, pin = G[name]; p = G["panel"]; rng = np.random.default_rng(seed); y = Y.sum(0); b0 = fit(X, A, y); out = []
    s, c = p.S[:, 1], p.S[:, 3]
    st = [f"{r}/{np.searchsorted(np.quantile(s, [.2, .4, .6, .8]), v)}/{np.searchsorted(np.quantile(c, [1/3, 2/3]), w)}" for r, v, w in zip(p.rd, s, c)]
    st = np.unique(st, return_inverse=True)[1]; gs = [np.flatnonzero(st == g) for g in range(st.max() + 1)]
    for _ in range(n):
        q = np.arange(len(y))
        for g in gs: q[g] = rng.permutation(g)
        b = fit(X, A[q], y, b0); out.append((b[X.shape[1]:], worth(b, pin)))
    return name, "null", out
if __name__ == "__main__":
    p = Panel(EV, CH); q = Panel(EV, CH, rounds=("pin",)); X12 = np.hstack([np.tile([0, 0, 0, 1.], (len(q.names), 1)), q.S])
    pin = {"X": X12, "A": q.A, "raw": q.raw}
    D7 = {(d["round"], x) for d in rows(f"{EV}/data/defects.jsonl") if d["id"].startswith(("D7", "ARCH")) for x in d["prs"]}
    G.update(panel=p, all=(p.base, p.Y(prs_of(EV)), p.A, pin), behaviour=(p.base, p.Y({k: v for k, v in prs_of(EV).items() if k not in D7}), p.A, pin))
    with ProcessPoolExecutor(4, multiprocessing.get_context("fork")) as ex:
        fs = [ex.submit(f, (n, 50 * i + w, -(-B // 4))) for i, n in enumerate(("all", "behaviour")) for f in (job, null) for w in range(4)]
        got = {}
        for f in fs: n, k, o = f.result(); got.setdefault((n, k), []).extend(o)
    out = {"tau": TAU, "pin_stock": dict(zip(ARMS, q.raw.sum(0).tolist())), "fixing_prs": {k: len(G[k][1]) for k in ("all", "behaviour")}}
    for n in ("all", "behaviour"):
        X, Y, A, _ = G[n]; b = fit(X, A, Y.sum(0)); w = worth(b, pin); k = X.shape[1]
        bb = np.array([x[0] for x in got[n, "boot"]]); bw = np.array([x[1] for x in got[n, "boot"]]); nb = np.array([x[0] for x in got[n, "null"]]); nw = np.array([x[1] for x in got[n, "null"]])
        pc = lambda v: [round(float(z), 3) for z in np.percentile(v, [2.5, 97.5])]
        out[n] = {a: {"b": round(float(b[k + j]), 3), "b_ci": pc(bb[:, j]), "null_b": pc(nb[:, j]), "halving_pct": round(float(w[j]), 2), "halving_ci": pc(bw[:, j]),
                      "null_halving": pc(nw[:, j]), "p": round(float((1 + (np.abs(nb[:, j]) >= abs(b[k + j])).sum()) / (1 + len(nb))), 4)} for j, a in enumerate(ARMS)}
        print(n)
        for a, v in out[n].items(): print("  ", a, out["pin_stock"][a], v)
    json.dump(out, open(OUT, "w"), indent=1)

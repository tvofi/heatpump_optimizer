#!/usr/bin/env python3
"""predict.py EVIDENCE CHURN.json OUT.json [boot=300]: does an arm say where the round's defects arise, beyond size and changes?
Each arm alone is added to size, branches, past changes, recent changes, module body and round. b is the log rate ratio per
doubling of (value + 1). Intervals resample whole pull requests. Null: the arm values shuffled among functions of one round,
one size fifth and one change third (all arms together, so their overlap is kept)."""
import json, multiprocessing, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from s1lib import *
EV, CH, OUT = sys.argv[1:4]; B = int(sys.argv[4]) if len(sys.argv) > 4 else 300
G = {}

def onestep(X, y, mu, A):
    """score estimate of each column of A added alone to the fitted base: slope, information"""
    XW = X * mu[:, None]; H = np.linalg.inv(XW.T @ X + 1e-3 * np.eye(X.shape[1]))
    R = A - X @ (H @ (XW.T @ A)); info = (R * R * mu[:, None]).sum(0)
    return R.T @ (y - mu) / np.maximum(info, 1e-9), info, R

def full(X, y, A):
    b0 = poisson(X, y); out = []
    for j in range(A.shape[1]):
        if not A[:, j].any() or not (y @ A[:, j]): out.append(np.nan); continue
        out.append(poisson(np.hstack([X, A[:, [j]]]), y, pen=np.r_[np.full(X.shape[1], 1e-3), 0.05], b=np.r_[b0, 0])[-1])
    return np.array(out)

def job(a):
    name, seed, n = a; X, Y, A = G[name]; rng = np.random.default_rng(seed); out = []
    for _ in range(n):
        out.append(full(X, rng.multinomial(len(Y), np.full(len(Y), 1 / len(Y))) @ Y, A))
    return name, np.array(out)

def nulls(a):
    name, seed, n = a; X, Y, A = G[name]; p = G["panel"]; rng = np.random.default_rng(seed); y = Y.sum(0); mu = np.exp(X @ poisson(X, y)); z = []
    s = p.S[:, 1]; c = p.S[:, 3]
    st = np.array([f"{r}/{np.searchsorted(np.quantile(s, [.2, .4, .6, .8]), v)}/{np.searchsorted(np.quantile(c, [1/3, 2/3]), w)}" for r, v, w in zip(p.rd, s, c)])
    gs = [np.flatnonzero(st == g) for g in np.unique(st)]
    for _ in range(n):
        q = np.arange(len(st))
        for g in gs: q[g] = rng.permutation(g)
        b, info, _ = onestep(X, y, mu, A[q]); z.append(b * np.sqrt(info))
    return np.array(z)

def summary(b, bs):
    lo, hi = np.nanpercentile(bs, [2.5, 97.5], axis=0)
    return [None if not np.isfinite(b[j]) else [round(float(v), 3) for v in (b[j], lo[j], hi[j])] for j in range(len(b))]

if __name__ == "__main__":
    p = Panel(EV, CH); m = Panel(EV, CH, level="file")
    Yd = p.Y(prs_of(EV)); lost = p.lost
    G["panel"] = p
    G["raw"] = (np.hstack([p.base[:, :4], p.S[:, 5:]]), Yd, p.A)          # round only: the naive reading
    G["size"] = (p.size, Yd, p.A); G["base"] = (p.base, Yd, p.A)
    keep, F = files_fe(p, Yd); G["within_file"] = (np.hstack([p.base, np.zeros((len(p.A), 0))])[keep], Yd[:, keep], p.A[keep])
    G["within_file"] = (np.hstack([p.base[keep], F]), Yd[:, keep], p.A[keep])
    G["narrow_fix"] = (p.base, p.Y(prs_of(EV, maxf=30)), p.A)
    G["no_group_link"] = (p.base, p.Y(prs_of(EV, links={"escape", "body", "body-only"})), p.A)
    D7 = {(d["round"], q) for d in rows(f"{EV}/data/defects.jsonl") if d["id"].startswith(("D7", "ARCH")) for q in d["prs"]}
    G["behaviour_only"] = (p.base, p.Y({k: v for k, v in prs_of(EV).items() if k not in D7}), p.A)   # no pull request that closes an architecture finding
    nm = p.S[:, 5] == 0; Yn = Yd[:, nm]; G["no_module_body"] = (p.base[nm][:, :-1], Yn[Yn.any(1)], p.A[nm])
    nc = p.file != "coordinator.py"; Yc = Yd[:, nc]; G["not_coordinator"] = (p.base[nc], Yc[Yc.any(1)], p.A[nc])
    p3 = Panel(EV, CH, rounds=(10, 11, 12)); other = ("unlabelled", "feature", "owner-request")
    G["other_changes"] = (p3.base, p3.Y(merges_of(EV, other)), p3.A); G["defects_r10_12"] = (p3.base, p3.Y(prs_of(EV)), p3.A)
    G["module"] = (m.base, m.Y(prs_of(EV)), m.A)
    for r in ROUNDS:
        k = p.rd == r; Yr = p.Y({a: b for a, b in prs_of(EV).items() if a[0] == r})[:, k]
        X = p.base[k]; G[f"round_{r}"] = (X[:, X.any(0)], Yr, p.A[k])
    n = {k: (B if k in ("base", "module", "other_changes", "defects_r10_12") else B // 3) for k in G if k != "panel"}; n["within_file"] = B // 5
    jobs = [(k, 100 * i + w, -(-c // 4)) for i, (k, c) in enumerate(n.items()) for w in range(4)]
    with ProcessPoolExecutor(4, multiprocessing.get_context("fork")) as ex:
        nz = ex.map(nulls, [("base", 7 + w, 125) for w in range(4)]); bs = {}
        for k, b in ex.map(job, jobs): bs.setdefault(k, []).append(b)
        nz = np.vstack(list(nz))
    res = {"rows": len(p.names), "fixing_prs": {k: len(G[k][1]) for k in n}, "touches_not_in_opening_tree": lost, "models": {}}
    for k in n:
        arms = m.arms if k == "module" else ARMS
        res["models"][k] = dict(zip(arms, summary(full(*[G[k][0], G[k][1].sum(0), G[k][2]]), np.vstack(bs[k]))))
    d = np.vstack(bs["defects_r10_12"]) - np.vstack(bs["other_changes"])
    f = lambda k: full(G[k][0], G[k][1].sum(0), G[k][2])
    res["models"]["defects_minus_other"] = dict(zip(ARMS, summary(f("defects_r10_12") - f("other_changes"), d)))
    X, Y, A = G["base"]; y = Y.sum(0); mu = np.exp(X @ poisson(X, y)); b, info, _ = onestep(X, y, mu, A); z = b * np.sqrt(info)
    big = np.nanmax(np.abs(np.where(info > 1e-6, nz, 0)), 1)
    res["null"] = {a: {"z": round(float(z[j]), 2), "null_sd": round(float(nz[:, j].std()), 2), "p": round(float((1 + (np.abs(nz[:, j]) >= abs(z[j])).sum()) / (1 + len(nz))), 4),
                       "p_all_arms": round(float((1 + (big >= abs(z[j])).sum()) / (1 + len(nz))), 4)} for j, a in enumerate(ARMS)}
    res["support"] = {a: {"functions": int((p.raw[:, j] > 0).sum()), "touches": int(Y[:, p.raw[:, j] > 0].sum()), "fixing_prs": int(Y[:, p.raw[:, j] > 0].any(1).sum())} for j, a in enumerate(ARMS)}
    json.dump(res, open(OUT, "w"), indent=1)
    print(res["rows"], res["fixing_prs"], "lost", lost)
    for k, v in res["models"].items(): print(k, {a: x for a, x in v.items() if x})
    print("null", res["null"]); print("support", res["support"])

"""heldout.py EVIDENCE HELD_DIR S1_DIR OUT.json: the three proposals on rows they never saw. HELD_DIR/data/{defects,merges}.jsonl in the published format.
Rules fixed before the rows were read:
 R1 (S1, S2) the footprint's slope on held-out fixes alone is above 0: holds if the 95 % interval clears 0 AND the slope beats 95 % of shuffles
    (arm values moved within round, size fifth, change third); refuted if the slope is at or below 0 (S1's words) or the ratio at or below 1.06 (S2's); else in part.
 R2 (S1) duplication_copies does not clear its shuffled null among held-out fixes that close no architecture finding.
 R3 (S1, S2) with every fitted number taken from the open rows, the table's gain per touch over today's table on held-out fixes has an interval above 0.
 R4 leakage: no pull request and no id in both sets.
Unit, controls and fit are S1's; one observation per fixing pull request; intervals resample pull requests."""
import json, sys
import numpy as np
EV, HD, S1, OUT = sys.argv[1:5]; sys.path.insert(0, S1 + "/scripts")
from s1lib import *
p = Panel(EV, S1 + "/data/churn.json"); rng = np.random.default_rng(21); J = ARMS.index
def d7(d): return {(x["round"], q) for x in rows(f"{d}/data/defects.jsonl") if x["id"].startswith(("D7", "ARCH")) for q in x["prs"]}
O, H = prs_of(EV), prs_of(HD); io, ih = ({(r["round"], r["id"], tuple(sorted(r["functions"]))) for r in rows(f"{d}/data/defects.jsonl")} for d in (EV, HD))
po, ph = ({q for r in rows(f"{d}/data/defects.jsonl") for q in r["prs"]} for d in (EV, HD))
res = {"R4 ids in both": len(io & ih), "R4 pull requests in both": len(po & ph), "held-out fixing pull requests": len(H), "by round": {r: sum(k[0] == r for k in H) for r in ROUNDS}}
st = np.unique([f"{r}/{np.searchsorted(np.quantile(p.S[:,1],[.2,.4,.6,.8]),v)}/{np.searchsorted(np.quantile(p.S[:,3],[1/3,2/3]),w)}" for r, v, w in zip(p.rd, p.S[:,1], p.S[:,3])], return_inverse=True)[1]
gs = [np.flatnonzero(st == g) for g in range(st.max() + 1)]
def slope(Y, a, null=200, boot=200):
    X = p.base[:, p.base.any(0)]; keep = np.ones(len(X), bool)
    for r in ROUNDS:
        if not Y[:, p.rd == r].any(): keep &= p.rd != r
    X = X[keep]; X = X[:, X.any(0)]; Y = Y[:, keep]; z = p.A[keep][:, [J(a)]]; P = np.r_[np.full(X.shape[1], 1e-2), .05]; Q = np.hstack([X, z]); b = poisson(Q, Y.sum(0), pen=P)
    B = [poisson(Q, rng.multinomial(len(Y), np.full(len(Y), 1/len(Y))) @ Y, pen=P, b=b)[-1] for _ in range(boot)]
    y = Y.sum(0); b0 = poisson(X, y, pen=P[:-1]); mu = np.exp(X @ b0); HH = np.linalg.inv((X*mu[:,None]).T @ X + np.diag(P[:-1]))
    def one(v): R = v - X @ (HH @ ((X*mu[:,None]).T @ v)); return R @ (y - mu) / np.sqrt(max((R*R*mu).sum(), 1e-9))
    N = []
    for _ in range(null):
        q = np.arange(len(p.A))
        for g in gs: q[g] = rng.permutation(g)
        N.append(one(p.A[q][keep][:, J(a)]))
    return {"b": round(float(b[-1]), 3), "ci": [round(float(v), 3) for v in np.percentile(B, [2.5, 97.5])], "ratio per doubling": round(float(np.exp(b[-1])), 2),
            "p against shuffles": round((1 + sum(abs(n) >= abs(one(z[:, 0])) for n in N)) / (1 + null), 3), "fixing prs": len(Y), "on the arm": int((Y[:, z[:, 0] > 0].any(1)).sum())}
Yh = p.Y(H); dh = d7(HD); Yb = p.Y({k: v for k, v in H.items() if k not in dh})
res["R1 footprint, held out"] = slope(Yh, "coord_footprint"); res["R1 footprint, held out, at most 25 functions"] = slope(p.Y(prs_of(HD, maxf=25)), "coord_footprint")
res["R1 footprint, open rows"] = slope(p.Y(O), "coord_footprint")
for r in ROUNDS:
    y = p.Y({k: v for k, v in H.items() if k[0] == r})
    if len(y) >= 5: res[f"R1 footprint, held out, round {r}"] = slope(y, "coord_footprint", 50, 100)
res["R2 duplication, held out, behaviour fixes"] = slope(Yb, "duplication_copies"); res["multi-assigned, held out"] = slope(Yh, "coordinator_multiassigned_attrs")
# R3: one column per table, the dS a function would give if its share of every arm went
tab = json.load(open(S1 + "/proposed_weights.json"))["arms"]; today = {a: tab[a]["today"] for a in ARMS}
def col(w, lin=0., k0=1):
    g = np.zeros(len(p.names))
    for r in ROUNDS:
        k = p.rd == r; T = p.raw[k].sum(0)
        for j, a in enumerate(ARMS): g[k] += w[a] * (np.log2(T[j]+k0) - np.log2(np.maximum(T[j] - p.raw[k][:, j], 0) + k0)) if not (lin and a == "coord_footprint") else lin * p.raw[k][:, j]
    return L(1000 * g)[:, None]
C = {"today": col(today), "S1": col({a: tab[a]["proposed"] for a in ARMS}), "S2": col({**today, "coordinator_multiassigned_attrs": 0.}, .1), "S3": col({**today, "public_unused": 0.}, k0=10),
     "footprint present or not": (p.raw[:, [J("coord_footprint")]] > 0).astype(float), "size and changes only": np.zeros((len(p.names), 0))}
Yo = p.Y(O); S = np.hstack([np.ones((len(p.names), 1)), p.S]); LL = {}
for n, c in C.items():
    X = np.hstack([S, c]); b = poisson(X, Yo.sum(0), pen=np.r_[1e-3, np.full(X.shape[1]-1, 1.)]); e = X @ b; lp = np.zeros(len(e))
    for r in ROUNDS: k = p.rd == r; lp[k] = e[k] - np.log(np.exp(e[k]).sum())
    LL[n] = Yh @ lp
t = Yh.sum(1); idx = [rng.integers(0, len(t), len(t)) for _ in range(2000)]
for ref in ("today", "size and changes only"):
    for n in C:
        if n != ref: d = LL[n] - LL[ref]; res[f"R3 {n} minus {ref}, log-likelihood per touch"] = [round(float(v), 4) for v in (d.sum()/t.sum(), *np.percentile([d[i].sum()/t[i].sum() for i in idx], [2.5, 97.5]))]
json.dump(res, open(OUT, "w"), indent=1, default=str)
for k, v in res.items(): print(f"{k}: {v}")

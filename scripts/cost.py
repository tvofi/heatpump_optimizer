#!/usr/bin/env python3
"""cost.py EVIDENCE CHURN.json OUT.json [boot=1000]: does an arm in the touched code make a change dearer?
Two sets: the fixing pull requests (hours open, wall clock), and every published production merge of rounds 10 to 12 (review
heads, red runs, conflicted merges, lines). Predictor: log2(1 + the arm's sum over the touched functions) at the round's opening.
Controls: size, count and past changes of the touched functions, module bodies, round, change class. OLS on log2(1 + cost); b is
the slope per doubling. Null: the arm column shuffled within round and touched-size third. BH q over the arms of one outcome."""
import json, sys
import numpy as np
from s1lib import *
EV, CH, OUT = sys.argv[1:4]; B = int(sys.argv[4]) if len(sys.argv) > 4 else 1000
p = Panel(EV, CH); raw_size = 2 ** p.S[:, 1] - 1; raw_ch = 2 ** p.S[:, 3] - 1
def table(touch):
    out = {}
    for k, fs in touch.items():
        ix = [p.at[(k[0], f)] for f in fs if (k[0], f) in p.at]
        if ix: out[k] = [L(p.raw[ix].sum(0)), [L(raw_size[ix].sum()), L(len(ix)), L(raw_ch[ix].sum()), p.S[ix, 5].any()]]
    return out
def ols(X, y): return np.linalg.lstsq(X, y, rcond=None)[0]
def run(name, keys, T, y, extra):
    rng = np.random.default_rng(3); y = np.log2(1 + np.array(y, float)); rd = np.array([k[0] for k in keys])
    C = np.array([T[k][1] for k in keys], float); A = np.array([T[k][0] for k in keys])
    X = np.hstack([np.array([[r == q for q in np.unique(rd)] for r in rd], float), C] + ([np.array(extra, float)] if extra else []))
    third = np.searchsorted(np.quantile(C[:, 0], [1/3, 2/3]), C[:, 0]); st = rd * 10 + third
    b0 = ols(X, y); r2 = 1 - ((y - X @ b0) ** 2).sum() / ((y - y.mean()) ** 2).sum(); res = {}
    H = lambda Z: Z - X @ np.linalg.lstsq(X, Z, rcond=None)[0]; ry = H(y)
    P = np.array([np.concatenate([[0]]) for _ in range(1)])
    nullA = []
    for _ in range(B):
        q = np.arange(len(y))
        for g in np.unique(st): i = np.flatnonzero(st == g); q[i] = rng.permutation(i)
        nullA.append(q)
    for j, a in enumerate(ARMS):
        n = int((A[:, j] > 0).sum())
        if n < 8 or n > len(y) - 3 and A[:, j].std() < .1: continue
        rx = H(A[:, j]); b = rx @ ry / (rx @ rx)
        bs = []
        for _ in range(B // 2):
            i = rng.integers(0, len(y), len(y)); c = ols(np.hstack([X[i], A[i][:, [j]]]), y[i]); bs.append(c[-1])
        N = H(np.array([A[q, j] for q in nullA]).T); bn = (N.T @ ry) / np.maximum((N * N).sum(0), 1e-9)
        t = lambda b, s: b * np.sqrt(s)
        pv = (1 + (np.abs(t(bn, (N * N).sum(0))) >= abs(t(b, rx @ rx))).sum()) / (1 + B)
        res[a] = {"b": round(b, 3), "ci": [round(float(v), 3) for v in np.percentile(bs, [2.5, 97.5])], "n_with": n, "p": round(float(pv), 4)}
    m = sorted(res, key=lambda a: res[a]["p"]); q = 1
    for i in range(len(m), 0, -1): q = min(q, res[m[i-1]]["p"] * len(m) / i); res[m[i-1]]["q"] = round(q, 3)
    return {"n": len(y), "r2_controls": round(r2, 3), "slope_size_functions_changes_module": [round(float(v), 3) for v in b0[len(np.unique(rd)):][:4]], "arms": res}
out = {}
D = {}
for d in rows(f"{EV}/data/defects.jsonl"):
    if d["fixed"] and d["cost"]["work_h"] is not None: D[(d["round"], min(d["prs"]))] = d["cost"]
t = table(prs_of(EV)); k = [x for x in sorted(t) if x in D]
out["fix_work_h"] = run("fix", k, t, [D[x]["work_h"] for x in k], None); out["fix_open_h"] = run("fix", k, t, [D[x]["open_h"] or 0 for x in k], None)
M = {(m["round"], m["pr"]): m for m in rows(f"{EV}/data/merges.jsonl") if m["functions"]}
t = table({k: m["functions"] for k, m in M.items()}); k = sorted(t); kinds = ("defect", "feature", "owner-request", "structure")
ex = [[M[x]["change"] == c for c in kinds] for x in k]
for nm, f in {"reviewed_heads": lambda m: m["review_ci"]["reviewed_heads"] or 0, "red_runs": lambda m: m["review_ci"]["red_runs"] or 0,
              "conflicted_merges": lambda m: m["conflicts"]["conflicted_merges"] or 0, "lines": lambda m: sum(m["lines"])}.items():
    out["merge_" + nm] = run(nm, k, t, [f(M[x]) for x in k], ex)
json.dump(out, open(OUT, "w"), indent=1)
for o, v in out.items():
    print(o, v["n"], v["r2_controls"], v["slope_size_functions_changes_module"]); print("  ", {a: (x["b"], x["ci"], x["p"], x["q"]) for a, x in v["arms"].items()})

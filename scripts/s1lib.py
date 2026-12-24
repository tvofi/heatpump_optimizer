"""s1lib.py: the study's data model and its fits. Unit: one Python function in one round, measured at the round's OPENING tree
(before any of the round's fixes). Outcome: how many of the round's defect-fixing pull requests touched it."""
import collections, json, sys
import numpy as np
ARMS = ["coord_footprint", "coordinator_multiassigned_attrs", "coordinator_private_reach", "params_over_10", "duplication_copies",
        "shape_copies", "literal_clone_copies", "private_cross_module", "dead_members", "public_unused", "hub_solve_writes",
        "shared_inplace_writes", "reflective_writes", "computed_attr_access"]
FILE_ARMS = ARMS + ["layer_violations", "unused_boundary_imports"]
ROUNDS = (9, 10, 11, 12)
L = lambda v: np.log2(1 + np.asarray(v, float))
rows = lambda p: [json.loads(l) for l in open(p)]

def prs_of(ev, links=None, maxf=None):
    """{(round, pull request): functions it touched}: one observation per fixing pull request, however many rows it closed."""
    out = {}
    for d in rows(f"{ev}/data/defects.jsonl"):
        if not d["fixed"] or (links and d["link_production"] not in links):
            continue
        key = (d["round"], min(d["prs"]))   # a row fixed by several pull requests carries their union
        out.setdefault(key, {})
        for f, n in d["functions"].items():
            out[key][f] = max(n, out[key].get(f, 0))
    return {k: v for k, v in out.items() if v and (maxf is None or len(v) <= maxf)}

def merges_of(ev, kinds):
    return {(m["round"], m["pr"]): m["functions"] for m in rows(f"{ev}/data/merges.jsonl") if m["change"] in kinds and m["functions"]}

class Panel:
    def __init__(s, ev, churn, rounds=ROUNDS, level="function"):
        ch = json.load(open(churn))
        s.level, s.names, s.rd, X, A = level, [], [], [], []
        arms = s.arms = ARMS if level == "function" else FILE_ARMS
        for r in rounds:
            for p in rows(f"{ev}/data/panel-{r}.jsonl"):
                f = p["function"]
                if (("::" in f) != (level == "function")) or ".py" not in f:
                    continue
                c = ch[str(r)].get(f, [0, 0])
                s.names.append(f); s.rd.append(r)
                X.append([*L(p["size"]), *L(c), f.endswith("::<module>")])
                A.append([p["arms"].get(a, 0) for a in arms])
        s.rd = np.array(s.rd, object); s.raw = np.array(A, float); s.A = L(s.raw); s.S = np.array(X, float)
        s.at = {(r, f): i for i, (r, f) in enumerate(zip(s.rd, s.names))}
        s.file = np.array([f.split("::")[0] for f in s.names])
        D = np.array([[r == q for q in rounds] for r in s.rd], float)
        s.size = np.hstack([D, s.S[:, [0, 1, 2, 5]]]); s.churn = np.hstack([D, s.S[:, [3, 4, 5]]]); s.base = np.hstack([D, s.S])
        if level == "file":
            s.size, s.churn, s.base = (Z[:, :-1] for Z in (s.size, s.churn, s.base))
    def Y(s, touch, share=False):
        """pull request x row incidence (dense): 1, or with share each pull request's lines spread to sum to 1."""
        M, lost, seen = [], 0, 0
        for (r, _), fs in sorted(touch.items()):
            if r not in s.rd:
                continue
            v = np.zeros(len(s.names), np.float32)
            if s.level == "file":
                g = collections.Counter()
                for f, n in fs.items(): g[f.split("::")[0]] += n
                fs = g
            for f, n in fs.items():
                if ".py" not in f: continue
                i = s.at.get((r, f)); seen += 1
                if i is None: lost += 1
                else: v[i] = n if share else 1
            if v.any(): M.append(v / v.sum() if share else v)
        s.lost = (lost, seen)
        return np.array(M)

def poisson(X, y, ridge=1e-3, pen=None, b=None, it=60):
    """penalised Poisson fit: Newton with step halving from a flat start (the round dummies span the constant); warns if not converged"""
    k = X.shape[1]; P = np.full(k, ridge) if pen is None else np.asarray(pen, float)
    if b is None: b = np.linalg.lstsq(X[::7], np.full(len(X[::7]), np.log(y.mean() + 1e-9)), rcond=None)[0]
    obj = lambda c: float((np.exp(np.minimum(X @ c, 30)) - y * (X @ c)).sum() + (P * c * c).sum() / 2)
    o = obj(b)
    for _ in range(it):
        mu = np.exp(np.minimum(X @ b, 30)); g = X.T @ (y - mu) - P * b
        d = np.linalg.solve((X * mu[:, None]).T @ X + np.diag(P + 1e-9), g); s = 1.
        while s > 1e-6 and obj(b + s * d) > o + 1e-9: s /= 2
        b = b + s * d; n = obj(b)
        if o - n < 1e-6: return b
        o = n
    print("poisson: not converged", file=sys.stderr); return b

def dev(y, mu):
    mu = np.maximum(mu, 1e-9)
    return 2 * float(np.sum(np.where(y > 0, y * np.log(np.where(y > 0, y, 1) / mu), 0) - (y - mu)))

def files_fe(p, Y):
    """dummies of the files with at least one touch; the others say nothing about a within-file contrast"""
    y = Y.sum(0); keep = np.isin(p.file, np.unique(p.file[y > 0])); u = np.unique(p.file[keep])
    return keep, (p.file[keep][:, None] == u[1:][None]).astype(float)

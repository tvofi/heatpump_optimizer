"""Does an arm in a function at a round's opening tree predict a defect fix there DURING that round, beyond size and earlier change?
Poisson rate per function; controls: log(1+statements), log(1+branches), touched by a merge of the round before (rounds 11, 12), round.
beta is per log2(1+arm). Interval: 200 resamples of FIXING PULL REQUESTS. Null: 200 shuffles of the arm among functions of the same
round and size decile."""
from common import *
from concurrent.futures import ProcessPoolExecutor
P = panels(); M = load("merges.jsonl")
ARMS = sorted({a for p in P.values() for r in p.values() for a in r["arms"]})
def churn(r):
    s = collections.Counter()
    for m in M:
        if m["round"] == int(r) - 1:
            for f in m["functions"]: s[f] += 1
    return s
def frame(maxf, links):
    fx = fixes_by_function(maxf, links); rows = []
    for r in ROUNDS:
        ch = churn(r)
        for f, x in P[r].items():
            if "::" not in f or f.endswith("<module>") or ".js::" in f: continue
            rows.append((r, f, x["size"], x["arms"], ch[f], sorted(fx[r].get(f, ()))))
    return rows
def fit_all(rows, arms, seed=None, mode=None):
    rng = np.random.default_rng(seed)
    r = np.array([ROUNDS.index(x[0]) for x in rows]); st = np.log1p([x[2][1] for x in rows]); br = np.log1p([x[2][2] for x in rows])
    C = np.column_stack([np.ones(len(rows))] + [r == i for i in (1, 2, 3)] + [st, br, np.log1p([x[4] for x in rows])]).astype(float)
    if mode == "boot":
        prs = sorted({(x[0], p) for x in rows for p in x[5]})
        cnt = collections.Counter(tuple(prs[i]) for i in rng.integers(0, len(prs), len(prs)))
        y = np.array([sum(cnt[(x[0], p)] for p in x[5]) for x in rows], float)
    else: y = np.array([len(x[5]) for x in rows], float)
    out = {}
    for a in arms:
        v = np.log2(1 + np.array([x[3].get(a, 0) for x in rows], float))
        if mode == "shuffle":
            q = np.minimum(9, (np.argsort(np.argsort(st)) * 10 // len(st))); v = v.copy()
            for k in set(zip(r, q)):
                i = np.where((r == k[0]) & (q == k[1]))[0]; v[i] = v[rng.permutation(i)]
        out[a] = poisson(np.column_stack([C, v]), y, ridge=0.05)[-1]
    if mode is None: out["_y"] = float(y.sum())
    return out
def job(a): return fit_all(*a)
if __name__ == "__main__":
    res = {}
    for tag, maxf, links in (("main: PRs of 25 functions or fewer", 25, None), ("all PRs", None, None), ("no group links", 25, ("body", "escape", "body-only", "issue"))):
        rows = frame(maxf, links); arms = [a for a in ARMS if sum(1 for x in rows if x[3].get(a)) >= 10]
        n = 200 if tag.startswith("main") else 60
        with ProcessPoolExecutor(4) as ex:
            base = fit_all(rows, arms)
            bo = list(ex.map(job, [(rows, arms, SEED + i, "boot") for i in range(n)], chunksize=5))
            nu = list(ex.map(job, [(rows, arms, SEED + 999 + i, "shuffle") for i in range(n)], chunksize=5)) if n == 200 else []
        print(f"\n## {tag}: {len(rows)} function-rounds, {base['_y']:.0f} function-fixes")
        print(f"{'arm':32}{'funcs':>6}{'fixed':>6}  RR per doubling [2.5, 97.5]   null 97.5  verdict")
        for a in arms:
            nf = sum(1 for x in rows if x[3].get(a)); hit = sum(1 for x in rows if x[3].get(a) and x[5])
            lo, hi = np.exp(np.percentile([b[a] for b in bo], [2.5, 97.5])); e = math.exp(base[a])
            nh = math.exp(np.percentile([b[a] for b in nu], 97.5)) if nu else float("nan")
            v = "beyond size" if lo > 1 and not e <= nh else "fewer" if hi < 1 else "no more than size"
            print(f"{a:32}{nf:6}{hit:6}  {e:5.2f} [{lo:5.2f},{hi:5.2f}]{nh:14.2f}  {v}")
            res.setdefault(tag, {})[a] = dict(funcs=nf, hit=hit, rr=round(e, 3), lo=round(lo, 3), hi=round(hi, 3), null_hi=None if nh != nh else round(nh, 3), verdict=v)
    json.dump(res, open("out/predict.json", "w"), indent=1)

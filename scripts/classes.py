"""(1) Does an arm predict fixes OF THE CLASS its weight is charged with? Same fit as predict.py with only that class's fixes as outcome.
(2) Does it move lead time? log(work_h) of a fixing PR (wall clock, waiting included) on the arm exposure of the functions it changed,
with lines and functions held. Intervals: 200 resamples of pull requests. (3) What each table pays at the PIN for the prototypes that apply."""
from common import *
import predict as pr
P = panels(); D = [d for d in load("defects.jsonl") if d["fixed"]]; A = pr.frame(25, None); rng = np.random.default_rng(SEED)
CL = {"P2, P3, N-duplicated-rule (copies)": {"P2", "P3", "N-duplicated-rule"}, "N-shared-config": {"N-shared-config"}, "state and order (I1, I5, P1, N-restore-race)": {"I1", "I5", "P1", "N-restore-race"}, "everything": None}
C = np.column_stack([np.ones(len(A))] + [[x[0] == q for x in A] for q in ROUNDS[1:]] + [np.log1p([x[2][1] for x in A]), np.log1p([x[2][2] for x in A]), np.log1p([x[4] for x in A])]).astype(float)
print(f"## 1. rate ratio per doubling, by class of the fix\n{'class':46}{'PRs':>4}" + "".join(f"{a:>26}" for a in ("duplication_copies", "literal_clone_copies", "coord_footprint", "shared_inplace_writes")))
for n, c in CL.items():
    ok = {(str(d["round"]), d["prs"][0]) for d in D if c is None or c & set(d["class"])}; Y = [[p for p in x[5] if (x[0], p) in ok] for x in A]; prs = sorted({(x[0], p) for x, s in zip(A, Y) for p in s}); s = ""
    for a in ("duplication_copies", "literal_clone_copies", "coord_footprint", "shared_inplace_writes"):
        X = np.column_stack([C, np.log2([1 + x[3].get(a, 0) for x in A])]); b = []
        for i in range(101):
            w = collections.Counter(prs[j] for j in rng.integers(0, len(prs), len(prs))) if i else None
            b.append(poisson(X, np.array([len(q) if w is None else sum(w[(x[0], p)] for p in q) for x, q in zip(A, Y)], float), ridge=.05, it=25)[-1])
        s += f"{math.exp(b[0]):10.2f} [{math.exp(np.percentile(b[1:], 2.5)):4.2f},{math.exp(np.percentile(b[1:], 97.5)):6.2f}]"
    print(f"{n:46}{len(prs):4}" + s)
seen = {}
for d in D:
    if d["cost"]["work_h"]: seen[d["prs"][0]] = d
R = []
for d in seen.values():
    fs = [f for f in d["functions"] if f in P[str(d["round"])]]
    if fs: R.append((d, fs))
print(f"\n## 2. lead time: factor on hours per sd of exposure, {len(R)} fixing pull requests")
for a in ("coord_footprint", "coordinator_multiassigned_attrs", "duplication_copies", "literal_clone_copies", "shared_inplace_writes"):
    v = np.array([sum(math.log2(1 + P[str(d["round"])][f]["arms"].get(a, 0)) for f in fs) for d, fs in R])
    X = np.column_stack([np.ones(len(R))] + [[d["round"] == q for d, _ in R] for q in (10, 11, 12)] + [np.log1p([d["cost"]["lines"] for d, _ in R]), np.log1p([len(fs) for _, fs in R]), v / v.std()]).astype(float); y = np.log([d["cost"]["work_h"] for d, _ in R])
    f = lambda i: np.linalg.lstsq(X[i], y[i], rcond=None)[0][-1]; b = [f(rng.integers(0, len(R), len(R))) for _ in range(200)]
    print(f"{a:32}{math.exp(f(np.arange(len(R)))):6.2f} [{math.exp(np.percentile(b, 2.5)):.2f}, {math.exp(np.percentile(b, 97.5)):.2f}]")
score, _ = scorer(); W = score.weights(); v = lambda n: json.load(open(f"out/vector_{n}.json")); p = v("pin")
print(f"\n## 3. prototypes at the PIN\n{'move':44}{'today':>8}{'proposed':>10}")
for n, l in (("m2", "M2 solve pipeline, parts P1 and P3"), ("m3", "M3 duplication, patches P2 and P4")):
    c = v(n); d = score.delta(p, c, W); t2 = sum(x * math.log2((p[a] + 1) / (c[a] + 1)) for a, x in W.items() if a not in ("coord_footprint", "coordinator_multiassigned_attrs")) + .1 * (p["coord_footprint"] - c["coord_footprint"])
    print(f"{l:44}{d['dS']:8.2f}{t2:10.2f}   {d['verdict']}  " + ", ".join(f"{a} {p[a]} to {c[a]}" for a in p if p[a] != c[a]))

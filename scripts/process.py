"""Do merges that touch an arm cost more process? Exposure = summed log2(1+arm) over the functions a merge changed, read at the round's
opening tree. Outcomes per merge: red runs, conflicted main merges, largest stated review round, and FOLLOW-ON = fixing PRs that hit a
function this merge changed within 21 days after it (a stand-in for `injected`: the record names only four causes).
Controls: log lines, log functions touched, round; plus total statements touched. Poisson, one arm at a time. Interval: 200 resamples of
merges. Null: 200 shuffles of exposure within round."""
from common import *
from datetime import datetime
from concurrent.futures import ProcessPoolExecutor
P = panels(); M = load("merges.jsonl"); D = [d for d in load("defects.jsonl") if d["fixed"] and d["merged_at"] and len(d["functions"]) <= 25]
t = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
fixed = collections.defaultdict(dict)
for d in D:
    for f in d["functions"]: fixed[f][d["prs"][0]] = t(d["merged_at"])
ARMS = sorted({a for p in P.values() for r in p.values() for a in r["arms"] if not a.startswith("card")})
rows = []
for m in M:
    p = P[str(m["round"])]; fs = [f for f in m["functions"] if f in p and not f.endswith("<module>")]
    if not fs: continue
    e = {a: sum(math.log2(1 + p[f]["arms"].get(a, 0)) for f in fs) for a in ARMS}
    t0 = t(m["merged_at"]); fo = {q for f in fs for q, u in fixed[f].items() if q != m["pr"] and 0 < u - t0 < 21 * 86400}
    rc = m["review_ci"]
    rows.append(dict(e=e, r=m["round"], l=sum(m["lines"]), n=len(fs), s=sum(stm(p[f]) for f in fs), red=rc["red_runs"], conf=m["conflicts"]["conflicted_merges"], rev=rc["stated_round_max"], follow=len(fo)))
def betas(y, a, seed=None, shuffle=False):
    R = [x for x in rows if x[y] is not None]; rng = np.random.default_rng(seed)
    v = np.array([x["e"][a] for x in R]); r = np.array([x["r"] for x in R])
    X = np.column_stack([np.ones(len(R)), r == 11, r == 12, np.log1p([x["l"] for x in R]), np.log1p([x["n"] for x in R]), np.log1p([x["s"] for x in R])]).astype(float)
    Y = np.array([x[y] for x in R], float); i = np.arange(len(R))
    if shuffle:
        v = v.copy()
        for k in (10, 11, 12): j = np.where(r == k)[0]; v[j] = v[rng.permutation(j)]
    elif seed is not None: i = rng.integers(0, len(R), len(R))
    sd = v.std() or 1
    return poisson(np.column_stack([X, v / sd])[i], Y[i], ridge=0.3)[-1]
def job(q):
    y, a = q; b = [betas(y, a, i) for i in range(200)]; n = [betas(y, a, i, True) for i in range(200)]
    return y, a, math.exp(betas(y, a)), *np.exp(np.percentile(b, [2.5, 97.5])), math.exp(np.percentile(n, 97.5))
if __name__ == "__main__":
    print(len(rows), "merges with a touched function in the opening tree;", "stated review round known in", sum(x["rev"] is not None for x in rows))
    use = [a for a in ARMS if sum(x["e"][a] > 0 for x in rows) >= 12]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(job, [(y, a) for y in ("red", "conf", "rev", "follow") for a in use]))
    out = {}
    print(f"{'arm':32}" + "".join(f"{n:>30}" for n in ("red runs", "conflicts", "review rounds", "follow-on fixes")) + "   (rate ratio per sd of exposure)")
    for a in use:
        c = {y: (e, lo, hi, nh) for y, b, e, lo, hi, nh in R if b == a}; out[a] = {y: [round(float(k), 3) for k in v] for y, v in c.items()}
        print(f"{a:32}" + "".join(f"{e:12.2f} [{lo:4.2f},{hi:5.2f}]{'*' if lo > 1 and e > nh else '-' if hi < 1 else ' ':>4}" for e, lo, hi, nh in (c[y] for y in ("red", "conf", "rev", "follow"))))
    print("* above 1 by the interval and above the shuffled null; - below 1")
    json.dump(out, open("out/process.json", "w"), indent=1)

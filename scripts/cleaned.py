"""Did cleaning an arm lower LATER defects? Places that carry the arm at round r's opening AND were changed by a merge of round r, split by
whether the arm fell by the next opening. Places nobody changed are left out: a place is cleaned because someone is fixing it, so against
untouched places every cleaning looks good (regression to the mean). Poisson: fixing PRs in later rounds ~ log statements + fixes in
round r + log2(1+arm at start) + rounds left + CLEANED. Interval: 300 resamples of pull requests. Null: 300 shuffles of CLEANED."""
from common import *
P = panels(); FX = fixes_by_function(25); M = load("merges.jsonl")
ARMS = sorted({a for p in P.values() for r in p.values() for a in r["arms"] if not a.startswith("card")})
touched = {r: collections.Counter(f for m in M if m["round"] == int(r) for f in m["functions"]) for r in ROUNDS}
for r, fs in fixes_by_function(None).items():        # round 9 has no merge table: its fixes stand for its changes
    if r == "9": touched[r].update({f: len(s) for f, s in fs.items()})
prs = [(r, p) for r in ROUNDS for p in sorted({p for s in FX[r].values() for p in s})]
rng = np.random.default_rng(SEED)
draws = [collections.Counter(prs[i] for i in rng.integers(0, len(prs), len(prs))) for _ in range(300)]
def units(a, filelevel):
    U = []
    for i, r in enumerate(ROUNDS[:-1]):
        A, B, later = P[r], P[ROUNDS[i + 1]], ROUNDS[i + 1:]
        if filelevel:
            key = lambda f: f.split("::")[0]; T = {key(f) for f in touched[r]}
        else: key = lambda f: f if "::" in f and not f.endswith("<module>") else None; T = set(touched[r])
        va, vb, z, there = collections.Counter(), collections.Counter(), collections.Counter(), set()
        for f, x in A.items():
            if key(f) and ".js" not in f: va[key(f)] += x["arms"].get(a, 0); z[key(f)] += stm(x)
        for f, x in B.items():
            if key(f): vb[key(f)] += x["arms"].get(a, 0); there.add(key(f))
        fx = {q: collections.defaultdict(set) for q in ROUNDS}
        for q in (r, *later):
            for f, s in FX[q].items():
                if key(f): fx[q][key(f)] |= s
        for f, v in va.items():
            if v and f in T and f in there: U.append((vb[f] < v, z[f], v, len(later), [(r, p) for p in fx[r][f]], [(q, p) for q in later for p in fx[q][f]]))
    return U
def fit(U, c, w=None):
    n = lambda s: sum(1 if w is None else w[k] for k in s)
    X = np.column_stack([np.ones(len(U)), np.log1p([u[1] for u in U]), np.log1p([n(u[4]) for u in U]), np.log2([1 + u[2] for u in U]), np.log([u[3] for u in U]), c]).astype(float)
    return poisson(X, np.array([n(u[5]) for u in U], float), ridge=0.3)[-1]
out = {}
for lvl in ("function", "file"):
    print(f"\n## {lvl} level\n{'arm':32}{'cleaned':>8}{'changed, not cleaned':>22}  later fixes c/n   RR cleaned [95%]     null [95%]    verdict")
    for a in ARMS:
        U = units(a, lvl == "file"); c = np.array([u[0] for u in U], float)
        if c.sum() < 5 or len(U) - c.sum() < 5: continue
        e = math.exp(fit(U, c)); lo, hi = np.exp(np.percentile([fit(U, c, w) for w in draws], [2.5, 97.5]))
        nl, nh = np.exp(np.percentile([fit(U, rng.permutation(c)) for _ in range(300)], [2.5, 97.5]))
        v = "fewer after" if hi < 1 and e < nl else "more after" if lo > 1 and e > nh else "not separated"
        L = [sum(len(u[5]) for u in U if u[0] == k) for k in (True, False)]
        print(f"{a:32}{int(c.sum()):8}{int(len(U) - c.sum()):22}  {L[0]:6}/{L[1]:<6}   {e:5.2f} [{lo:5.2f},{hi:6.2f}]  [{nl:4.2f},{nh:5.2f}]  {v}")
        out[f"{lvl}:{a}"] = dict(cleaned=int(c.sum()), other=int(len(U) - c.sum()), rr=round(e, 3), lo=round(float(lo), 3), hi=round(float(hi), 3), verdict=v)
json.dump(out, open("out/cleaned.json", "w"), indent=1)

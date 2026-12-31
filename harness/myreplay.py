"""myreplay.py REPO V1_HARNESS V2_HARNESS: the pull-request median recomputed from rows.json by a program of the reviewer's own (no line taken from
replay*.py). A job's start = latest new end of the needs it really waited for + the wait it had. Median = middle value (mean of two)."""
import json, sys, os, re, glob, random, statistics as st, collections, datetime
repo, v1, v2 = sys.argv[1:4]
rows = json.load(open(f"{v1}/rows.json")); G = json.load(open(f"{v1}/graph.json")); T = {int(k): v for k, v in json.load(open(f"{v1}/tableonly.json")).items()}
ED = json.load(open(f"{v2}/heads-tests.json")); CUT = json.load(open(f"{v2}/cuts.json"))
S = {}
for f in glob.glob(f"{repo}/tests/closures_recorded/**/*.json", recursive=True):
    S[os.path.relpath(f, f"{repo}/tests/closures_recorded")[:-5]] = float(json.load(open(f)).get("seconds") or 0)
S = {k: v for k, v in S.items() if v > 0}
base = lambda n: re.sub(r" \(.*\)$", "", n)
def pack(ws, n):
    b = [0.0] * n
    for w in sorted(ws, reverse=True): b[b.index(min(b))] += w
    return max(b)
class Run:
    def __init__(s, x):
        s.x = x; s.J = {n: (j[0] / 60, (j[0] + j[1]) / 60, j[4][0] / 60) for n, j in x["jobs"].items()}
        g = collections.defaultdict(list)
        for n in s.J: g[base(n)].append(n)
        s.g = g; s.need = {n: s.up(base(n)) for n in s.J}
        s.held = {n: [m for m in s.need[n] if s.J[m][1] <= s.J[n][0] + .1] for n in s.J}
        s.wait = {n: max(0, s.J[n][0] - max([s.J[m][1] for m in s.held[n]], default=0)) for n in s.J}
        ws = [w for n, w in s.wait.items() if s.need[n] and n not in ("gate", "prelude", "sweep-self", "cancel-superseded")]; s.ws = ws or [0]
    def up(s, k):
        out, todo, seen = set(), list(G.get(k, [])), set()
        while todo:
            m = todo.pop()
            if m in seen: continue
            seen.add(m)
            if m in s.g: out |= set(s.g[m])
            else: todo += G.get(m, [])
        return out
    def end(s, D, H):
        new = {}
        def e(n):
            if n not in new:
                h = s.held[n]
                if H and base(n) == "tests / graders-head-copy": h = [m for m in s.J if m == "prelude"]
                new[n] = 0; new[n] = max([e(m) for m in h], default=0) + s.wait[n] + D[n]
            return new[n]
        r = e("gate"); s.new = new; return r
def replay(r, parts, a):
    D = {n: j[1] - j[0] for n, j in r.J.items()}; x = r.x; push = x["event"] == "push"
    sel = [t for t in (S if x["scope"] == "full" else x["sel"][:-1]) if t in S]; tab = T.get(x["id"]) if "1a" in parts else None
    if tab is not None:
        f = sum(S.get(t, 0) for t in tab) / sum(S.values())
        for n in D:
            if n.startswith(("tests / closures", "tests / coverage", "tests / fast", "tests / arch-instrument", "tests / replay")) and D[n] > 3: D[n] = 2 + (D[n] - 2) * min(1, f)
    elif "2" in parts and sel:
        ws = []
        for t in sel:
            c = CUT.get(t) if "3" in parts else ({"lanes": [1.0]})
            c = c or {"lanes": [1.0]}
            if t in a["extra"] and "3" in parts: c = {"lanes": a["extra"][t]}
            ed = t in ED.get(x["head"], ())
            if "3" in parts and ed and a["edited_whole"]: c = {"lanes": [1.0]}
            ws += [S[t] * y * (a["lane_over"] if len(c["lanes"]) > 1 else 1) for y in c["lanes"]]
        for n in ("tests / closures", "tests / coverage"):
            if n in D and r.J[n][2] > 5:
                rate = r.J[n][2] / pack([S[t] for t in sel], 3); w = sorted(r.ws)
                # the later of two shards: mean of the larger of two draws of this run's waits, less their mean; then a closing job and its queue
                late = st.mean(max(p, q) for p in w for q in w) - st.mean(w)
                D[n] = a["setup"] + pack(ws, 6) * rate + .7 + a["close"] + late + sorted(w)[(len(w) - 1) // 2] * a["closeq"]
    if "1d" in parts and D.get("governance / instrument-self-tests", 0) > 5:
        w = D["governance / instrument-self-tests"] - 1.3; D["governance / instrument-self-tests"] = 1.3 + max(w * (738 / 4850 if push else 343 / 2109), w / (4 if push else 2) * 1.08)
    if "1b" in parts:
        for n in D:
            if n.startswith(("prelude", "gate", "pr-contract", "tests / graders", "tests / mutation", "governance", "tests / closures", "tests / coverage")): D[n] = max(.2, D[n] - a["checkout"])
    if "5" in parts:
        for n in D:
            if n.startswith("tests / mutation") and "autofix" not in n and "pins" not in n and random.Random(x["head"]).random() < a["pin_share"]: D[n] = min(D[n], 1.5 + max(0, D[n] - 1.5) * a["pin"])
    return r.end(D, "1c" in parts)
A0 = dict(extra={}, edited_whole=False, lane_over=1, setup=2.0, close=1.6, closeq=1, checkout=.8, pin=.71, pin_share=1.0)
P = {"1a-1c": ("1a", "1b", "1c")}; P["+1d"] = P["1a-1c"] + ("1d",); P["+2"] = P["+1d"] + ("2",); P["+3"] = P["+2"] + ("3",); P["+5"] = P["+3"] + ("5",)
med = st.median; sv = lambda t, b: 100 * (1 - med(t) / med(b))
for ev in ("pull_request", "push"):
    R = [Run(x) for x in rows if x["event"] == ev]; b = [replay(r, (), A0) for r in R]
    print(f"\n{ev}: {len(R)} runs, {len({r.x['head'] for r in R})} heads, {min(r.x['day'] for r in R)}..{max(r.x['day'] for r in R)}; replay of today equals the seen end within {max(abs(p - r.x['total'] / 60) for p, r in zip(b, R)):.2f} min; median {med(b):.1f}")
    for n, p in P.items(): t = [replay(r, p, A0) for r in R]; print(f"  {n:<8} {med(t):6.1f} min, saving {sv(t, b):5.1f} %")
    LAST = ev == "push"
    print("  one part left out, all others in (min, saving; heads later than today by over half a minute):")
    for n in ("1a", "1b", "1c", "1d", "2+3", "3", "5", "nothing"):
        p = tuple(k for k in P["+5"] if k not in n.split("+")); t = [replay(r, p, A0) for r in R]; print(f"    without {n:<8} {med(t):6.1f} min {sv(t, b):5.1f} %   later {100 * sum(u > v + .5 for u, v in zip(t, b)) / len(R):.0f} %")
    if LAST: continue
    print("  one assumption changed at a time, all parts in:")
    F4 = [.26] * 4
    for n, c in (("as the design", {}), ("pins save half as much (0.85)", dict(pin=.855)), ("pins save nothing", dict(pin=1)), ("pins help only a random half of the heads", dict(pin_share=.5)), ("checkout saves 0.4", dict(checkout=.4)), ("checkout saves nothing", dict(checkout=0)),
                 ("lanes cost 10 % more", dict(lane_over=1.1)), ("lanes cost 25 % more (recording's price)", dict(lane_over=1.25)), ("shard set-up 3 min", dict(setup=3.0)), ("closing job waits twice", dict(closeq=2)), ("edited script whole", dict(edited_whole=True)),
                 ("pins x0.85, checkout 0.4, lanes +10 %", dict(pin=.855, checkout=.4, lane_over=1.1)), ("features.py cut too", dict(extra={"tests/features.py": F4})), ("features.py cut too, no pins", dict(extra={"tests/features.py": F4}, pin=1)),
                 ("features.py cut, pins x0.85, checkout 0.4, lanes +10 %", dict(extra={"tests/features.py": F4}, pin=.855, checkout=.4, lane_over=1.1))):
        t = [replay(r, P["+5"], {**A0, **c}) for r in R]; print(f"    {n:<56} {med(t):6.1f} min {sv(t, b):5.1f} %")
        if n in ("as the design", "features.py cut too"):
            rng = random.Random(7); I = range(len(R)); z = sorted(sv([t[i] for i in k], [b[i] for i in k]) for k in ([rng.choice(I) for _ in I] for _ in range(1000)))
            by = collections.defaultdict(list); [by[r.x["day"]].append(i) for i, r in enumerate(R)]; days = sorted(by)
            zd = sorted(sv([t[i] for i in k], [b[i] for i in k]) for k in ([i for d in (rng.choice(days) for _ in days) for i in by[d]] for _ in range(1000)))
            print(f"      heads resampled: 90 % in {z[50]:.0f}..{z[949]:.0f}, below 30 in {sum(v < 30 for v in z) / 10:.0f} %; whole days resampled ({len(days)} days): {zd[50]:.0f}..{zd[949]:.0f}, below 30 in {sum(v < 30 for v in zd) / 10:.0f} %")
            for lab, f in [(f"{days[k * len(days) // 4]}..{days[(k + 1) * len(days) // 4 - 1]}", (lambda r, a=days[k * len(days) // 4], z=days[(k + 1) * len(days) // 4 - 1]: a <= r.x["day"] <= z)) for k in range(4)] + [("scoped", lambda r: r.x["scope"] == "scoped"), ("full", lambda r: r.x["scope"] == "full"), ("green", lambda r: r.x["concl"] == "success"), ("red", lambda r: r.x["concl"] != "success")]:
                k = [i for i, r in enumerate(R) if f(r)]
                if len(k) > 5: print(f"      {lab:<24} n={len(k):<4} today {med(b[i] for i in k):6.1f}, saving {sv([t[i] for i in k], [b[i] for i in k]):5.1f} %")

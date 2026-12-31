"""The table of section 3, honest arms: the review's replay (its replay_v.py, unchanged) driven with
closing job + queue + two separate passes + entities.py's long section whole + 2 shards, and a head that edits a cut script runs it whole.

    python3 replay2.py REVIEW_HARNESS V1_HARNESS REPO PIN_FACTOR
"""
import os, sys, statistics as st, collections
H0 = os.path.dirname(os.path.abspath(__file__))
rv, v1, repo, pin = sys.argv[1:5]
src = open(rv + "/replay_v.py").read().split('for lab, S in (("pull request"')[0]
sys.argv = ["x", "--repo", repo, "--data", v1, "--only-tried", "--blocks", "blocks-proven.json"]
src = src.replace('n.startswith(("tests / mutation-pins", "tests / mutation")) and "autofix" not in n', 'n.startswith("tests / mutation") and "autofix" not in n and "pins" not in n')  # the pins job drives new sites: nothing measured
exec(src)
import json; HF = json.load(open(os.path.join(H0, "heads-tests.json")))  # {head: test scripts it edits}, from git
PIN = float(pin); CUR = {}; _b = blocks; EDIT = True
# cuts.json: {script: {"lanes": [share of the script each of its lanes runs, brought-in statements counted in every lane], "edited": [the same for a head that edits it]}}
CUTS = json.load(open(os.path.join(H0, "cuts.json"))); MODE = "carried"   # an edited cut script: carried = cut by main's links, whole = not cut
def blocks(sel, cut, whole=False):
    out = []
    for s in sel:
        c = CUTS.get(s) if cut and not whole else None; e = s in CUR["files"]
        out += [sec.get(s, 0) * x for x in ([1.0] if not c or (e and MODE == "whole") else c["edited"][int(CUR["h"][:6], 16) % len(c["edited"])] if e else c["lanes"])]
    return out
def run(X, mv, hard):
    out = []
    V.clear(); V.update(("notcut", "close", "queue") if hard else ())
    for x in X: CUR["h"] = x["head"]; CUR["files"] = set(HF.get(x["head"], ())); out.append(end_of(x, mv, 2))
    return out
A1 = ("checkout", "headcopy", "table"); D1 = A1 + ("selftests",); M = D1 + ("measure",)
ARMS = [("today", ()), ("1a-1c", A1), ("+ 1d self-tests sharded", D1), ("+ 2 two shards, whole scripts", M + ("whole",)), ("+ 3 two scripts cut", M + ("cut",)), (f"+ 5 pins (x{PIN})", M + ("cut", "pins")), ("5 without 3", M + ("whole", "pins")), ("1a-1c + 5", A1 + ("pins",)), ("1a-1d + 5", D1 + ("pins",))]
for e in ("pull_request", "push"):
    X = [x for x in rows if x["event"] == e]; b = run(X, (), True)
    ed = sum(any(s in HF.get(x["head"], ()) for s in CUTS) for x in X); print(f"\n{e}: {len(X)} heads; {ed} edit a cut script ({[(s.split('/')[-1], sum(s in HF.get(x['head'], ()) for x in X)) for s in CUTS]})")
    for n, mv in ARMS:
        t = run(X, mv, True); r = sorted(100 * (1 - p / z) for p, z in zip(t, b))
        DEC = collections.Counter(); run(X, mv, True); d = " ".join(f"{k.split(' / ')[-1]}={v}" for k, v in DEC.most_common(4)); DEC = None
        print(f"  {n:<32} p50 {q(t,.5):6.1f} ({100*(1-q(t,.5)/q(b,.5)):3.0f} %)  p80 {q(t,.8):6.1f} ({100*(1-q(t,.8)/q(b,.8)):3.0f} %)  one head: median {st.median(r):3.0f} %, >=30 %: {100*sum(v>=30 for v in r)/len(r):3.0f} %, later than today: {100*sum(v<-.5 for v in r)/len(r):3.0f} %  | {d}")
    MODE = "whole"; t = run(X, M + ("cut",), True); t5 = run(X, M + ("cut", "pins"), True); MODE = "carried"
    print(f"  if an edited script had to run whole: after 3 p50 {q(t,.5):.1f} ({100*(1-q(t,.5)/q(b,.5)):.0f} %), after 5 {q(t5,.5):.1f} ({100*(1-q(t5,.5)/q(b,.5)):.0f} %)")
    t = run(X, A1 + ("measure", "cut"), True); print(f"  1a-1c, 2, 3 without 1d: p50 {q(t,.5):.1f} ({100*(1-q(t,.5)/q(b,.5)):.0f} %)")
    t = run(X, A1 + ("pins",), True); print(f"  1a-1c and 5 alone: p50 {q(t,.5):.1f} ({100*(1-q(t,.5)/q(b,.5)):.0f} %)")
    if e == "pull_request":  # how sure is the median itself: resample heads
        import random; rng = random.Random(1); mv = M + ("cut",); t = run(X, mv, True); t5 = run(X, M + ("cut", "pins"), True); I = range(len(X)); z = []; z5 = []
        for _ in range(1000):
            J = [rng.choice(I) for _ in I]; m0 = st.median(b[i] for i in J); z.append(100 * (1 - st.median(t[i] for i in J) / m0)); z5.append(100 * (1 - st.median(t5[i] for i in J) / m0))
        for n, y in (("after 3", z), ("after 5", z5)): y.sort(); print(f"  saving of the median {n}: 90 % of resamples in {y[50]:.0f}..{y[949]:.0f} %; below 30 % in {100*sum(v<30 for v in y)/1000:.0f} %")

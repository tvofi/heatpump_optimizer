"""analyse.py MERGES.jsonl MOVES.json GAMES.json SCORER_TREE [SEED]: marginal values, arms that never move, overlap with a
shuffled null, weights at 0.5x and 2x, and four forms of the term. Prints tables; draws nothing from the held-out rows."""
import json, math, random, sys
from collections import Counter
sys.path.insert(0, sys.argv[4] + "/tools/audit")
from archscore import score, vector
M = [json.loads(l) for l in open(sys.argv[1])]; MV = json.load(open(sys.argv[2])); GA = {k: v for f in sys.argv[3].split(",") for k, v in json.load(open(f)).items()}; rnd = random.Random(int(sys.argv[5]) if len(sys.argv) > 5 else 12)
W = score.weights(); ARMS = [*vector.SCORE_METRICS, *vector.GATE_ONLY]; PIN = GA["null_none"]["vector"]
D = [{a: (r["vector_after"].get(a) or 0) - (r["vector_before"].get(a) or 0) for a in ARMS} for r in M]
print(f"== 1. one instance less at PIN, and what the arm did in {len(M)} merges")
print(f"{'arm':34}{'weight':>7}{'PIN':>6}{'worth of -1':>12}{'to zero':>9}{'up':>5}{'down':>5}{'blocks alone':>13}")
for a in ARMS:
    w, c = W.get(a, 0), PIN[a]; up = [d for d in D if d[a] > 0]
    alone = sum(1 for d in up if sum(x > 0 for x in d.values()) == 1)
    print(f"{a:34}{w:7.2f}{c:6}{score.term(w, c, c-1) if c else 0:12.4f}{score.term(w, c, 0):9.2f}{len(up):5}{sum(d[a] < 0 for d in D):5}{alone:13}")
rise = [d for d in D if any(v > 0 for v in d.values())]
print("merges with a rise", len(rise), "with coord_footprint the only rise", sum(1 for d in rise if [a for a in ARMS if d[a] > 0] == ["coord_footprint"]))
ds = [score.delta(r["vector_before"], r["vector_after"])["dS"] for r in M]; tot = sum(abs(x) for x in ds)
T = Counter()
for r in M:
    for a, v in score.delta(r["vector_before"], r["vector_after"])["terms"].items(): T[a] += abs(v)
print("share of all |term| by arm:", ", ".join(f"{a} {v/sum(T.values()):.1%}" for a, v in T.most_common()))
print("== 2. overlap: pairs of arms that rise in the same merge, against 2000 column shuffles")
S = {a: [d[a] > 0 for d in D] for a in ARMS}; F = {a: [d[a] < 0 for d in D] for a in ARMS}
def pairs(X, lab):
    act = [a for a in ARMS if sum(X[a]) >= 3]; obs = {(a, b): sum(x and y for x, y in zip(X[a], X[b])) for i, a in enumerate(act) for b in act[i+1:]}
    hit, mx = Counter(), []
    for _ in range(2000):
        P = {a: rnd.sample(X[a], len(X[a])) for a in act}; best = 0
        for k, o in obs.items():
            e = sum(x and y for x, y in zip(P[k[0]], P[k[1]])); hit[k] += e >= o
    for k, o in sorted(obs.items(), key=lambda kv: hit[kv[0]]):
        p = (hit[k]+1)/2001
        if p * len(obs) < .05 and o >= 3: print(f"  {lab} {k[0]} & {k[1]}: together {o} of {sum(X[k[0]])}/{sum(X[k[1]])}, p {p:.4f} (x{len(obs)} pairs)")
    P = {a: rnd.sample(X[a], len(X[a])) for a in act}; print(f"  {lab} null: pairs together >=3 in one shuffled table", sum(sum(x and y for x, y in zip(P[a], P[b])) >= 3 for a, b in obs), "of", len(obs), "| real", sum(o >= 3 for o in obs.values()))
pairs(S, "rise"); pairs(F, "fall")
print("== 3. the moves: rank under each weight halved and doubled")
V = MV["vectors"]; mv = [(n, V[a], V[b]) for n, a, b in MV["pairs"] if "_error" not in V[a] and "_error" not in V[b]]
aim = lambda **k: {**PIN, **k}
mv = [x for x in mv if not (x[0].startswith("M3 ") and x[0] != "M3 together") and x[0] not in ("M2 P1+P5", "M2 P1+P5+P4", "M2 P1")]  # each change once
mv += [("M4 aim (literal -10)", PIN, aim(literal_clone_copies=PIN["literal_clone_copies"]-10)), ("M5 aim (card 100->60)", PIN, aim(card_clone_copies=60))]
def rank(w, form=None):
    f = form or (lambda w, b, c, a: score.term(w, b, c)); d = {n: sum(f(w[a], b[a], c[a], a) for a in w if b.get(a) is not None and c.get(a) is not None) for n, b, c in mv}
    return sorted(d, key=lambda n: -d[n]), d
def tau(x, y):  # pairs today's score cannot tell apart are left out
    p = [(a, b) for i, a in enumerate(x) for b in x[i+1:] if abs(d0[a] - d0[b]) > .001]; q = {n: i for i, n in enumerate(y)}; return sum(1 if q[a] < q[b] else -1 for a, b in p) / len(p)
d0 = {}; r0, d0 = rank(W); print("  today:", ", ".join(f"{n} {d0[n]:+.2f}" for n in r0))
for a in W:
    t = [tau(r0, rank({**W, a: W[a]*f})[0]) for f in (.5, 2)]
    sg = [sum((d0[n] > 0) != (rank({**W, a: W[a]*f})[1][n] > 0) for n in r0) for f in (.5, 2)]
    if min(t) < 1 or any(sg): print(f"  {a}: tau {t[0]:.3f} / {t[1]:.3f}, sign changes {sg}")
sh = []
for _ in range(500):
    v = list(W.values()); rnd.shuffle(v); sh.append(tau(r0, rank(dict(zip(W, v)))[0]))
sh.sort(); print(f"  weights shuffled among arms: tau median {sh[250]:.3f}, 5% {sh[25]:.3f}")
print("  all weights 1: tau", round(tau(r0, rank({a: 1 for a in W})[0]), 3))
print("== 4. forms, same moves. share = the largest arm's part of all |term| over the moves")
REF = PIN
forms = {"log2 (today)": lambda w, b, c, a: score.term(w, b, c), "log2, +10": lambda w, b, c, a: w*math.log2((b+10)/(c+10)),
         "linear per instance": lambda w, b, c, a: w*(b-c)/10, "square root": lambda w, b, c, a: w*(math.sqrt(b)-math.sqrt(c))}
for n, f in forms.items():
    r, d = rank(W, f); c = Counter()
    for _, b, x in mv:
        for a in W: c[a] += abs(f(W[a], b[a], x[a], a)) if b.get(a) is not None and x.get(a) is not None else 0
    top = c.most_common(2); g = {k: sum(f(W[a], PIN[a], x["moved"][a][1], a) for a in W if a in x["moved"]) for k, x in GA.items() if x.get("kind") == "PAY"}
    print(f"  {n:20} tau {tau(r0, r):.3f} share {top[0][0]} {top[0][1]/sum(c.values()):.0%} | one dup copy at PIN {f(W['duplication_copies'],6,5,''):.2f} | one footprint statement {f(1,2509,2508,''):.4f} | games " + ", ".join(f"{k} {v:+.2f}" for k, v in g.items()))
print("== 5. the footprint gate over rounds 10 to 12, by the size of rise it lets through")
fp = [d["coord_footprint"] for d in D]; print("  net of all merges read", sum(fp), "| rises", sum(x > 0 for x in fp), "| all of them together", sum(x for x in fp if x > 0))
for t in (0, 3, 5, 10): print(f"  tolerance {t}: merges stopped by any arm {sum(1 for d in D if any(v > (t if a == 'coord_footprint' else 0) for a, v in d.items()))}, statements let through {sum(x for x in fp if 0 < x <= t)}")
print("  no footprint gate: merges stopped", sum(1 for d in D if any(v > 0 for a, v in d.items() if a != "coord_footprint")))

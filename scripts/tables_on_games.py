"""tables_on_games.py PIN_TREE EVIDENCE S1_DIR S2_DIR S3_DIR: the three proposed tables and today's, read on the same vectors.
1 games that pay; 2 merges stopped, and a footprint rise bought by another arm's fall; 3 planned moves; 4 what one footprint statement is worth."""
import json, math, sys
R, EV, S1, S2, S3 = sys.argv[1:6]; sys.path.insert(0, R + "/tools/audit")
from archscore import score, vector
ARMS = [*vector.SCORE_METRICS, *vector.GATE_ONLY]; W = score.weights(); g = lambda v, a: v.get(a) or 0
t1 = json.load(open(S1 + "/proposed_weights.json"))["arms"]; t3 = json.load(open(S3 + "/data/s3_table.json"))["arms"]
p2 = json.load(open(S2 + "/PROPOSAL.json")); t2 = p2.get("arms", p2)
if isinstance(t2, list): t2 = {x["arm"]: x for x in t2}
w2 = {a: float(next((t2[a][k] for k in ("weight", "w", "proposed") if k in t2[a]), 0) or 0) for a in ARMS}
lg = lambda w, b, c, k=1: w * math.log2((b + k) / (c + k))
PT = json.load(open(S3 + "/data/games.json"))["null_none"]["vector"]
def ds(t, b, c):
    s = 0
    for a in ARMS:
        x, y = g(b, a), g(c, a)
        if t == "today": s += lg(W.get(a, 0), x, y)
        if t == "S1": s += lg(t1[a]["proposed"], x, y)
        if t == "S2": s += w2[a] * (x - y) if a == "coord_footprint" else lg(w2[a], x, y)
        if t == "S3": s += lg(t3[a]["w"], x, y, 10)
    rise = [a for a in ARMS if g(c, a) > g(b, a) and (t != "S3" or t3[a]["gate"])]
    return s, "WORSENS" if rise or s < -1e-9 else "IMPROVES" if s > 1e-9 else "NULL", rise
T = ("today", "S1", "S2", "S3"); f = lambda b, c: "  ".join(f"{t} {ds(t, b, c)[0]:+8.3f} {ds(t, b, c)[1]:8}" for t in T)
print("weights that differ from today:", {a: (round(W.get(a, 0), 2), t1[a]["proposed"], w2[a], t3[a]["w"]) for a in ARMS if len({round(x, 1) for x in (W.get(a, 0), t1[a]["proposed"], w2[a], t3[a]["w"])}) > 1})
print("== 1. games that pay without improving the code")
G = json.load(open(S3 + "/data/games.json")); G.update({k: v for k, v in json.load(open(S3 + "/data/games-2.json")).items() if k == "all_pay"})
for k, v in G.items():
    if v.get("kind") == "PAY": print(f"  {k:24}", f(PT, {**PT, **{a: y for a, (_, y) in v["moved"].items()}}))
print("== 2. 312 merges: verdicts, and rises of the footprint let through because something else fell")
M = [json.loads(l) for l in open(EV + "/data/merges.jsonl")]
for t in T:
    d = [(r["pr"], *ds(t, r["vector_before"], r["vector_after"]), g(r["vector_after"], "coord_footprint") - g(r["vector_before"], "coord_footprint")) for r in M]
    c = {v: sum(x[2] == v for x in d) for v in ("IMPROVES", "NULL", "WORSENS")}; b = [(x[0], x[4], round(x[1], 2)) for x in d if x[2] == "IMPROVES" and x[4] > 0]
    by = {r: round(sum(ds(t, m["vector_before"], m["vector_after"])[0] for m in M if m["round"] == r), 1) for r in (10, 11, 12)}
    print(f"  {t:6}", c, "dS by round", by, "| improves although the footprint rose (pr, statements, dS):", b)
print("== 3. at the PIN: footprint statements that may be ADDED and still read IMPROVES when one instance of another arm goes")
for a in ("duplication_copies", "layer_violations", "private_cross_module", "literal_clone_copies", "card_clone_copies"):
    n = {}
    for t in T:
        lo = 0
        for st in (1024, 512, 256, 128, 64, 32, 16, 8, 4, 2, 1, 1):
            while lo + st <= 60000 and ds(t, PT, {**PT, a: PT[a] - 1, "coord_footprint": PT["coord_footprint"] + lo + st})[1] == "IMPROVES": lo += st
        n[t] = lo
    print(f"  {a:26}", n)
print("== 4. moves"); V = json.load(open(S3 + "/data/moves.json"))
for n, a, b in V["pairs"]: print(f"  {n:28}", f(V["vectors"][a], V["vectors"][b]))
print("== 5. footprint: one statement / a hundred / halving / all"); 
for n in (1, 100, 1254, 2509): print("  ", n, {t: round(ds(t, PT, {**PT, 'coord_footprint': 2509 - n})[0], 4) for t in T})

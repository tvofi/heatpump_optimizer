"""heldout_merges.py PIN_TREE HELD_DIR S1_DIR S2_DIR S3_DIR: the merges a table never saw, read by all four tables. Fixed before the rows were read.
What is looked for: verdicts that differ from today's, a footprint rise that reads IMPROVES, and the rank of the merges against today's."""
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

M = [json.loads(l) for l in open(EV + "/data/merges.jsonl")]; print("merges", len(M), {r: sum(m["round"] == r for m in M) for r in (10, 11, 12)})
R = {t: [ds(t, m["vector_before"], m["vector_after"]) for m in M] for t in ("today", "S1", "S2", "S3")}; fp = [g(m["vector_after"], "coord_footprint") - g(m["vector_before"], "coord_footprint") for m in M]
def tau(x, y):
    q = [(i, j) for i in range(len(x)) for j in range(i) if abs(x[i]-x[j]) > 1e-3]; return sum((1 if (x[i]-x[j])*(y[i]-y[j]) > 0 else -1 if (x[i]-x[j])*(y[i]-y[j]) < 0 else 0) for i, j in q) / max(len(q), 1)
for t, r in R.items():
    print(f"{t:6}", {v: sum(x[1] == v for x in r) for v in ("IMPROVES", "NULL", "WORSENS")}, f"sum dS {sum(x[0] for x in r):+.2f}", f"tau to today {tau([x[0] for x in R['today']], [x[0] for x in r]):.3f}",
          "| improves although the footprint rose:", [(d, round(x[0], 2)) for x, d in zip(r, fp) if x[1] == "IMPROVES" and d > 0], "| verdicts changed:", [(a[1], x[1], round(a[0], 2), round(x[0], 2)) for a, x in zip(R["today"], r) if a[1] != x[1]])
print("footprint: rises", sum(d > 0 for d in fp), "falls", sum(d < 0 for d in fp), "net", sum(fp))

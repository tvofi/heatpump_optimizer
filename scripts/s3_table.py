"""s3_table.py SCORER_TREE MERGES MOVES GAMES[,GAMES] TABLE: this seat's table against today's on the corpus, merges, moves and games.
The corpus is the scorer's own 45 labelled commits (stored vectors). The table must not lose a label today's keeps."""
import csv, json, math, random, sys
from collections import Counter
from pathlib import Path
R = Path(sys.argv[1]) / "tools/audit"; sys.path.insert(0, str(R)); from archscore import score, vector
T = json.load(open(sys.argv[5]))["arms"]; ARMS = [*vector.SCORE_METRICS, *vector.GATE_ONLY]; assert set(T) == set(ARMS), set(T) ^ set(ARMS)
W = score.weights(); g = lambda v, a: v.get(a) or 0
def read(b, c, t=True, w=None):
    k = 10 if t else 1; w = w or ({a: T[a]["w"] for a in ARMS} if t else W)
    d = sum(w.get(a, 0) * math.log2((g(b, a)+k)/(g(c, a)+k)) for a in ARMS); rise = [a for a in ARMS if g(c, a) > g(b, a) and (not t or T[a]["gate"])]
    return d, rise, "WORSENS" if rise or d < -1e-9 else "IMPROVES" if d > 1e-9 else "NULL"
C = json.loads((R / "archscore/calibration/corpus_vectors.json").read_text()); rows = list(csv.DictReader(open(R / "archscore/calibration/corpus.tsv"), delimiter="\t"))
ok = lambda t, lab=None: sum(score.expected_ok(l, read(C[r["parent"]], C[r["sha"]], t)[2]) for r, l in zip(rows, lab or [r["label"] for r in rows]))
print(f"corpus: today {ok(False)}/{len(rows)} as labelled, this table {ok(True)}/{len(rows)}")
rnd = random.Random(12); n = []; m = []
for _ in range(1000):
    l = [r["label"] for r in rows]; rnd.shuffle(l); n.append(ok(True, l)); m.append(ok(False, l))
print(f"  null, labels shuffled 1000 times: this table median {sorted(n)[500]}, 95% {sorted(n)[950]}; today's median {sorted(m)[500]}, 95% {sorted(m)[950]}")
for r in rows:
    a, b = (read(C[r["parent"]], C[r["sha"]], t) for t in (False, True))
    if a[2] != b[2]: print("  moved", r["sha"], r["label"], a[2], "->", b[2], f"dS {a[0]:+.3f} -> {b[0]:+.3f}")
M = [json.loads(l) for l in open(sys.argv[2])]
for t in (False, True): print("merges", "this table" if t else "today", dict(Counter(read(r["vector_before"], r["vector_after"], t)[2] for r in M)), "stopped by a rise", sum(bool(read(r["vector_before"], r["vector_after"], t)[1]) for r in M))
V = json.load(open(sys.argv[3])); vec = V["vectors"]; print("moves, today -> this table:")
for k, a, b in V["pairs"]: x, y = read(vec[a], vec[b], False), read(vec[a], vec[b]); print(f"  {k:30} {x[0]:+7.3f} {x[2]:9} -> {y[0]:+7.3f} {y[2]}")
GA = {k: v for f in sys.argv[4].split(",") for k, v in json.load(open(f)).items()}; P = GA["null_none"]["vector"]; print("games, today -> this table:")
for k, v in GA.items():
    if v.get("kind") == "PAY": c = {**P, **{a: y for a, (_, y) in v["moved"].items()}}; x, y = read(P, c, False), read(P, c); print(f"  {k:30} {x[0]:+7.3f} {x[2]:9} -> {y[0]:+7.3f} {y[2]}")

"""Candidate tables, scored by the strict replay of replay.py. (1) attributable fixes per round and per instance, with intervals over pull
requests; (2) every form with today's weights; (3) a sweep of the coordinator price, so no single value is picked by hand; (4) what each
table pays at the PIN for moves with a measured vector."""
from common import *
import predict as pr, replay as rp
score, _ = scorer(); W = score.weights(); pin = json.load(open("out/vector_pin.json")); REF = rp.M[0]["vector_before"]
rows = pr.frame(25, None); y0 = [x[5] for x in rows]; prs = sorted({(x[0], p) for x in rows for p in x[5]}); rng = np.random.default_rng(SEED)
C = np.column_stack([np.ones(len(rows))] + [[x[0] == q for x in rows] for q in ROUNDS[1:]] + [np.log1p([x[2][1] for x in rows]), np.log1p([x[2][2] for x in rows]), np.log1p([x[4] for x in rows])]).astype(float)
print("## 1. attributable fixes per round (the excess of a function that carries the arm), and per 100 instances")
for a in ("coord_footprint", "coordinator_multiassigned_attrs", "duplication_copies", "literal_clone_copies", "hub_solve_writes", "shared_inplace_writes", "reflective_writes", "computed_attr_access", "params_over_10", "shape_copies"):
    v = np.log2([1 + x[3].get(a, 0) for x in rows]); tot = sum(x[3].get(a, 0) for x in rows); r = []
    for i in range(121):
        c = collections.Counter(prs[j] for j in rng.integers(0, len(prs), len(prs))) if i else None
        y = np.array([len(s) if c is None else sum(c[(x[0], p)] for p in s) for x, s in zip(rows, y0)], float); b = poisson(np.column_stack([C, v]), y, ridge=.05, it=25)[-1]
        r.append((y * (1 - np.exp(-b * v))).sum())
    lo, hi = np.percentile(r[1:], [2.5, 97.5]); print(f"{a:32}{r[0] / 4:7.1f} [{lo / 4:6.1f},{hi / 4:6.1f}] of {sum(map(len, y0)) / 4:.0f}    per 100: {100 * r[0] / tot:6.2f} [{100 * lo / tot:6.2f},{100 * hi / tot:6.2f}]")
F, A = "coord_footprint", "coordinator_multiassigned_attrs"
lg = lambda w, s=1: lambda b, c: sum(x * math.log2((b[a] + s) / (c[a] + s)) for a, x in w.items())
sh = lambda w: lambda b, c: sum(x * (b[a] - c[a]) / max(REF[a], 1) for a, x in w.items())
ex = lambda w, d: {**w, **d}
T = {"today": lg(W), "today, +10 in place of +1": lg(W, 10), "today, share of round 10's count": sh(W), "log2, footprint x10": lg(ex(W, {F: 10})), "log2, footprint x174": lg(ex(W, {F: 174}))}
for k in (30, 100, 300, 1000): T[f"share, footprint {k}, others today"] = sh(ex(W, {F: k}))
for k in (.01, .03, .1, .3, 1): T[f"today, footprint {k} a statement"] = lambda b, c, k=k: lg({a: x for a, x in W.items() if a != F})(b, c) + k * (b[F] - c[F])
T["footprint alone"] = lambda b, c: b[F] - c[F]; T["today without footprint, multi"] = lg({a: x for a, x in W.items() if a not in (F, A)}); T["today, multi 0"] = lg(ex(W, {A: 0})); T["share, footprint 100, multi 0, others today"] = sh(ex(W, {F: 100, A: 0}))
print(f"\n## 2 and 3. strict replay per line; {len(T)} tables tried, so a single narrow win is not evidence")
R = {}
for name, rs in (("10-12", ROUNDS[1:]), ("10", ("10",)), ("11", ("11",))):
    mv = rp.moves(rs); t0, t1 = min(m["at"] for m in mv), max(m["at"] for m in mv); qs = sorted({q for m in mv for q, _ in m["all"]}); rg = np.random.default_rng(SEED)
    bs = [None] + [collections.Counter(qs[i] for i in rg.integers(0, len(qs), len(qs))) for _ in range(100)]
    den = [sum(1 if b is None else b[q] for m in mv for q, _ in m["all"]) or 1 for b in bs]
    for k, f in T.items(): v = [f(m["b"], m["c"]) / m["lines"] for m in mv]; R[k, name] = np.array([rp.strict(mv, v, t0, t1, b) / d for b, d in zip(bs, den)])
print(f"{'table':46}" + "".join(f"{'rounds ' + n:>32}" for n in ("10-12", "10", "11")))
for k in T:
    s = ""
    for n in ("10-12", "10", "11"): d = R[k, n][1:] - R["today", n][1:]; s += f"{R[k, n][0]:10.3f} [{np.percentile(d, 2.5):+.3f}, {np.percentile(d, 97.5):+.3f}]"
    print(f"{k:46}" + s)
print("brackets: difference to today, 100 resamples of fixes")
print("\n## 4. rounds 10 to 12, first ten moves per line (fixes ahead of the slot / fixes on its functions)")
mv = rp.moves(ROUNDS[1:]); t0, t1 = min(m["at"] for m in mv), max(m["at"] for m in mv)
P_ = lambda b, c: lg({a: x for a, x in W.items() if a not in (F, A)})(b, c) + .1 * (b[F] - c[F])
for k, f in (("today", T["today"]), ("proposed", P_)):
    v = [f(m["b"], m["c"]) / m["lines"] for m in mv]; o = sorted(range(len(mv)), key=lambda i: (-v[i], mv[i]["pr"])); n = sum(m["lines"] for m in mv); c = 0; s = []
    for i in o:
        a = sum(u > t0 + (t1 - t0) * c / n for _, u in mv[i]["all"]); c += mv[i]["lines"]; s.append(f"#{mv[i]['pr']} {mv[i]['group'] or ''} {a}/{len(mv[i]['all'])}")
    print(f"{k}: {rp.strict(mv, v, t0, t1)} of {sum(len(m['all']) for m in mv)} pairs ahead\n   " + "; ".join(s[:10]))
d = [rp.strict(mv, [P_(m["b"], m["c"]) / m["lines"] for m in mv], t0, t1, b) / max(1, sum(b[q] for m in mv for q, _ in m["all"])) - rp.strict(mv, [T["today"](m["b"], m["c"]) / m["lines"] for m in mv], t0, t1, b) / max(1, sum(b[q] for m in mv for q, _ in m["all"])) for b in (collections.Counter(rng.choice(sorted({q for m in mv for q, _ in m["all"]}), len({q for m in mv for q, _ in m["all"]})).tolist()) for _ in range(200))]
print(f"proposed minus today: median {np.median(d):+.3f} [{np.percentile(d, 2.5):+.3f}, {np.percentile(d, 97.5):+.3f}]")
z = [rp.strict(mv, [P_(mv[j]["b"], mv[j]["c"]) / m["lines"] for m, j in zip(mv, rng.permutation(len(mv)))], t0, t1) / sum(len(m["all"]) for m in mv) for _ in range(300)]
print(f"null, the vectors shuffled among the moves: {np.mean(z):.3f} [{np.percentile(z, 2.5):.3f}, {np.percentile(z, 97.5):.3f}]")

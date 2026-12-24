"""Do S2's replay differences (table minus today, strict reading) survive resampling the moves, not only the fixes?
Usage: python3 s2_move_bootstrap.py EVIDENCE_DIR PIN_TREE S2_DIR

common.py and replay.py are imported from S2_DIR (moves, strict, W, SEED; no bytecode is written). tables.py runs its work at
import, so its lg() and section-4 P_ (the proposed table) are copied here. Nothing is written but stdout."""
import sys, math, collections
sys.dont_write_bytecode = True
import numpy as np

s2 = sys.argv[3]; sys.path.insert(0, s2 + "/scripts")
import replay as rp                       # reads EVIDENCE_DIR and PIN_TREE from sys.argv[1:3]
from common import ROUNDS, SEED, load

N = 1000
W = rp.W
F, A = "coord_footprint", "coordinator_multiassigned_attrs"
lg = lambda w: lambda b, c: sum(x * math.log2((b[a] + 1) / (c[a] + 1)) for a, x in w.items())   # copied: tables.py lg, s=1
P_ = lambda b, c: lg({a: x for a, x in W.items() if a not in (F, A)})(b, c) + .1 * (b[F] - c[F])  # copied: tables.py P_
KEYS = {"today": lambda m: lg(W)(m["b"], m["c"]) / m["lines"],
        "proposed": lambda m: P_(m["b"], m["c"]) / m["lines"],
        "footprint alone": lambda m: (m["b"][F] - m["c"][F]) / m["lines"],
        "smallest first": lambda m: -m["lines"],
        "best possible": lambda m: len(m["all"]) / m["lines"]}
CMP = ("proposed", "footprint alone", "smallest first")
ROUND_OF = {m["pr"]: str(m["round"]) for m in load("merges.jsonl")}

def setup(rs):
    mv = rp.moves(rs); t0, t1 = min(m["at"] for m in mv), max(m["at"] for m in mv)
    qs = sorted({q for m in mv for q, _ in m["all"]}); col = {q: j for j, q in enumerate(qs)}
    pairs = np.zeros((len(mv), len(qs)))
    for i, m in enumerate(mv):
        for q, _ in m["all"]: pairs[i, col[q]] += 1
    ahead = {}
    for k, f in KEYS.items():
        key = [f(m) for m in mv]
        o = sorted(range(len(mv)), key=lambda i: (-key[i], mv[i]["pr"]))     # same order and slots as rp.strict
        c = np.concatenate([[0], np.cumsum([mv[i]["lines"] for i in o])]) / sum(m["lines"] for m in mv)
        M = np.zeros_like(pairs)
        for s, i in enumerate(o):
            for q, u in mv[i]["all"]:
                if u > t0 + (t1 - t0) * c[s]: M[i, col[q]] += 1
        assert M.sum() == rp.strict(mv, key, t0, t1), k
        ahead[k] = M
    return mv, qs, pairs, ahead

def shares(M, pairs, mw, fw):
    """mw: resamples x moves, fw: resamples x fixes -> share ahead per resample"""
    num = np.einsum("bi,ij,bj->b", mw, M, fw); den = np.einsum("bi,ij,bj->b", mw, pairs, fw)
    return num / np.where(den == 0, 1, den)

def point(pairs, ahead, k): return (ahead[k].sum() - ahead["today"].sum()) / pairs.sum()

def ci(d): lo, hi = np.percentile(d, [2.5, 97.5]); return f"[{lo:+.3f}, {hi:+.3f}]"

def counts(rng, size, n): return np.bincount(rng.integers(0, n, size), minlength=n)

mv, qs, pairs, ahead = setup(ROUNDS[1:])
n, nq = len(mv), len(qs)
rnd = np.array([ROUND_OF[m["pr"]] for m in mv])

print("## 1. point estimates, rounds 10 to 12, strict reading")
print(f"moves {n} ({', '.join(f'round {r}: {(rnd == r).sum()}' for r in ROUNDS[1:])}); distinct fixing PRs {nq}; moves with no pair {int((pairs.sum(1) == 0).sum())}")
print(f"{'table':20}{'pairs':>7}{'ahead':>7}{'share':>8}{'minus today':>13}")
for k in KEYS:
    print(f"{k:20}{int(pairs.sum()):7}{int(ahead[k].sum()):7}{ahead[k].sum() / pairs.sum():8.4f}{point(pairs, ahead, k):+13.4f}")
alt = [(lg({a: x for a, x in W.items() if a != F})(m["b"], m["c"]) + .1 * (m["b"][F] - m["c"][F])) / m["lines"] for m in mv]
t0, t1 = min(m["at"] for m in mv), max(m["at"] for m in mv)
print(f"check: tables.py row 'today, footprint 0.1 a statement' (keeps the multi-assigned arm): {rp.strict(mv, alt, t0, t1)} ahead")

def seq(rng, draws):
    return [collections.Counter(qs[i] for i in rng.integers(0, nq, nq)) for _ in range(draws)]
def s2_diff(k, bs):
    fw = np.array([[b[q] for q in qs] for b in bs], float); one = np.ones((len(bs), n))
    return shares(ahead[k], pairs, one, fw) - shares(ahead["today"], pairs, one, fw)

print("\n## 2. S2's own intervals, its random-number sequences replayed")
g = np.random.default_rng(SEED)                                   # tables.py section 4
nprs = len({(x[0], p) for x in rp.pr.frame(25, None) for p in x[5]})
for _ in range(10 * 120): g.integers(0, nprs, nprs)
d = s2_diff("proposed", [collections.Counter(g.choice(qs, nq).tolist()) for _ in range(200)])
print(f"proposed minus today (tables.py s.4, 200 draws): median {np.median(d):+.3f} {ci(d)}; point {point(pairs, ahead, 'proposed'):+.3f}")
g = np.random.default_rng(SEED)                                   # replay.py main, first block
for _ in range(3000): g.random(n)
d = s2_diff("smallest first", seq(g, 300))
print(f"smallest first minus today (replay.py, 300 draws): median {np.median(d):+.3f} {ci(d)}; point {point(pairs, ahead, 'smallest first'):+.3f}")
bs = seq(np.random.default_rng(SEED), 100)                        # tables.py sections 2 and 3
for k in ("footprint alone", "proposed"):
    print(f"{k} minus today (tables.py s.2 method, 100 draws): {ci(s2_diff(k, bs))}")

rf, rm = (np.random.default_rng(s) for s in np.random.SeedSequence(SEED).spawn(2))
fw = np.array([counts(rf, nq, nq) for _ in range(N)], float)
mw = np.zeros((N, n))
for r in ROUNDS[1:]:
    i = np.where(rnd == r)[0]
    mw[:, i] = [counts(rm, len(i), len(i)) for _ in range(N)]
onef, onem = np.ones((N, nq)), np.ones((N, n))
MODES = (("(a) fixes", onem, fw), ("(b) moves within round", mw, onef), ("(c) both", mw, fw))

print(f"\n## 3. minus today: point difference and 95% percentile interval, {N} resamples, seed {SEED}")
print(f"{'table':18}{'point':>8}  " + "".join(f"{name:28}" for name, _, _ in MODES))
for k in CMP:
    s = ""
    for _, m_, f_ in MODES:
        d = shares(ahead[k], pairs, m_, f_) - shares(ahead["today"], pairs, m_, f_)
        s += f"{ci(d) + f' P(<=0)={(d <= 0).mean():.3f}':28}"
    print(f"{k:18}{point(pairs, ahead, k):+8.3f}  {s}")

print("\n## 4. one round left out")
print("4a. replay redone on the remaining rounds' moves (new order, slots and time span; S2's moves() on those rounds)")
print(f"{'left out':10}{'moves':>6}{'pairs':>7}{'today':>8}" + "".join(f"{k:>18}" for k in CMP))
for r in ROUNDS[1:]:
    m2, _, p2, a2 = setup(tuple(x for x in ROUNDS[1:] if x != r))
    print(f"{r:10}{len(m2):6}{int(p2.sum()):7}{a2['today'].sum() / p2.sum():8.3f}" + "".join(f"{point(p2, a2, k):+18.3f}" for k in CMP))
print("4b. slots held as in the full data; the left-out round's moves and their pairs dropped from the count")
print(f"{'left out':10}{'moves':>6}{'pairs':>7}{'today':>8}" + "".join(f"{k:>18}" for k in CMP))
for r in ROUNDS[1:]:
    i = rnd != r; p2 = pairs[i]; a2 = {k: v[i] for k, v in ahead.items()}
    print(f"{r:10}{int(i.sum()):6}{int(p2.sum()):7}{a2['today'].sum() / p2.sum():8.3f}" + "".join(f"{point(p2, a2, k):+18.3f}" for k in CMP))
print("by round alone, slots held as in the full data (pairs; ahead minus today's ahead)")
for r in ROUNDS[1:]:
    i = rnd == r
    print(f"  round {r}: {int(pairs[i].sum())} pairs; " + "; ".join(f"{k} {int(ahead[k][i].sum() - ahead['today'][i].sum()):+d}" for k in CMP))

print("\n## 5. what 'smallest first' sorts by")
print("key = -lines, lines = production lines added plus deleted by the whole merge (merges.jsonl 'lines'); ties by lower PR number.")
print("No score or vector enters. The same 'lines' is also each move's slot length, and the divisor of every other table's points.")

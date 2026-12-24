"""replay_own.py EVIDENCE PIN_TREE S1_DIR S2_DIR S3_DIR: a replay written without S2's code. Within a round the merges in which some arm fell are put
in the order a table ranks them, into the round's own merge times. Score: share of (move, later-or-earlier fix on a function the move changed)
pairs whose fix merges AFTER the move. 0.5 is not the null: shuffled orders are. Intervals resample MOVES (S2 resampled fixes only)."""
import collections, json, sys
import numpy as np
EV = sys.argv[1]; sys.argv = [sys.argv[0], sys.argv[2], *sys.argv[1:2], *sys.argv[3:]]
import io, contextlib, pathlib
with contextlib.redirect_stdout(io.StringIO()): exec(open(pathlib.Path(__file__).parent / "tables_on_games.py").read().split('print("== 1.')[0])
M = [json.loads(l) for l in open(EV + "/data/merges.jsonl")]; D = [json.loads(l) for l in open(EV + "/data/defects.jsonl")]
when = {m["pr"]: m["merged_at"] for m in M}; fix = {}
for d in D:
    if d["fixed"]:
        for q in d["prs"]:
            if q in when: fix.setdefault((d["round"], q), set()).update(d["functions"])
cnt = collections.Counter(f for v in fix.values() if len(v) <= 25 for f in v); rng = np.random.default_rng(4)
def build(cap, busy, wide):
    R = {}
    for r in (10, 11, 12):
        mv = sorted((m for m in M if m["round"] == r and any((m["vector_after"].get(a) or 0) < (m["vector_before"].get(a) or 0) for a in ARMS)), key=lambda m: m["merged_at"])
        fx = [(q, when[q], v) for (rr, q), v in fix.items() if rr == r and len(v) <= cap]
        T = [m["merged_at"] for m in mv]; H = np.zeros((len(mv), len(mv))); n = np.zeros(len(mv))
        for i, m in enumerate(mv):
            fs = {f for f in m["functions"] if "::" in f and not f.endswith("<module>") and ".js" not in f and cnt[f] <= busy}
            for q, t, v in fx:
                if q != m["pr"] and fs & v: n[i] += 1; H[i] += [t > s for s in T]
        R[r] = (mv, H, n)
    return R
def order(vals): return np.argsort(np.argsort(-np.asarray(vals, float), kind="stable"), kind="stable")
def score_(R, key, w=None):
    a = b = 0
    for r, (mv, H, n) in R.items():
        o = key(mv, r); x = np.ones(len(mv)) if w is None else w[r]; a += (x * H[np.arange(len(mv)), o]).sum(); b += (x * n).sum()
    return a / b
fall = lambda m: m["vector_before"]["coord_footprint"] - m["vector_after"]["coord_footprint"]
K = {t: (lambda mv, r, t=t: order([ds(t, m["vector_before"], m["vector_after"])[0] for m in mv])) for t in T}
K.update({"fewest functions first": lambda mv, r: order([-len(m["functions"]) for m in mv]), "fewest lines first": lambda mv, r: order([-sum(m["lines"]) for m in mv]),
          "footprint fall alone": lambda mv, r: order([fall(m) for m in mv]), "as merged": lambda mv, r: np.arange(len(mv))})
for lab, cap, busy in (("S2's cuts: fixes of at most 25 functions, busy functions out", 25, 10), ("all fixes, all functions", 10**6, 10**6)):
    R = build(cap, busy, 0); base = score_(R, K["today"]); print(f"== {lab}: moves {[len(v[0]) for v in R.values()]} pairs {[int(v[2].sum()) for v in R.values()]}")
    P = {r: [rng.permutation(len(v[0])) for _ in range(1000)] for r, v in R.items()}; nl = [score_(R, lambda mv, r: P[r][i]) for i in range(1000)]
    print(f"  random order: median {np.median(nl):.3f}, 2.5 to 97.5 % {np.percentile(nl, 2.5):.3f} to {np.percentile(nl, 97.5):.3f}")
    B = [{r: rng.multinomial(len(v[0]), np.full(len(v[0]), 1 / len(v[0]))) for r, v in R.items()} for _ in range(1000)]
    for k, f in K.items():
        O = {r: f(v[0], r) for r, v in R.items()}; g_ = lambda mv, r: O[r]; T0 = {r: K["today"](v[0], r) for r, v in R.items()}
        d = [score_(R, g_, w) - score_(R, lambda mv, r: T0[r], w) for w in B]
        per = [round(score_({r: R[r]}, g_), 3) if R[r][2].sum() else None for r in R]
        print(f"  {k:24} {score_(R, g_):.3f}  minus today {score_(R, g_) - base:+.3f} ({np.percentile(d, 2.5):+.3f}, {np.percentile(d, 97.5):+.3f})  by round {per}")

"""Replay of rounds 10 to 12. A MOVE is a merge whose vector fell somewhere. Each score orders the same moves (highest first); move k of n lands
at slot k of n across the replayed time. Scored: of the recorded fixes that hit a function the move changed AND that carried a falling arm
at the round's opening, how many still lay AHEAD of the slot (each could at most have been pre-empted; none is claimed to be). Shares are of
the total such fixes. Bands: 2000 random orders. `oracle`: ordered by the count itself. `size`: by lines changed. The attributable prices
are fitted on the OTHER rounds (never on the round replayed).Second reading (`strict`): every function the move changed counts, whether it carried a falling arm or not, except places hit by more than 10
fixing PRs (constructors), and a slot is as long as the move's lines, so an order pays for size. Scores there are value per line."""
from common import *
import predict as pr
from datetime import datetime
score, _ = scorer(); W = score.weights(); M = load("merges.jsonl"); P = panels(); FX = fixes_by_function(25)
t = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
when = {}
for d in load("defects.jsonl"):
    if d["fixed"]: when[d["prs"][0]] = t(d["merged_at"])
WA = list(W); T2 = ("coord_footprint", "coordinator_multiassigned_attrs")
def price(train):
    """attributable fixes per instance and round, only for arms that pass beyond size on the training rounds; else 0"""
    rows = [x for x in pr.frame(25, None) if x[0] in train]; out = {}
    for a in pr.ARMS:
        if sum(1 for x in rows if x[3].get(a)) < 10: continue
        X = np.column_stack([np.ones(len(rows)), *[[x[0] == q for x in rows] for q in train[1:]], np.log1p([x[2][1] for x in rows]), np.log1p([x[2][2] for x in rows]), np.log1p([x[4] for x in rows]), np.log2([1 + x[3].get(a, 0) for x in rows])]).astype(float)
        y = np.array([len(x[5]) for x in rows], float); b = poisson(X, y, ridge=0.05)[-1]
        att = sum(len(x[5]) * (1 - math.exp(-b * math.log2(1 + x[3].get(a, 0)))) for x in rows)
        out[a] = att / sum(x[3].get(a, 0) for x in rows)
    return out
def moves(rs):
    mv = []
    for m in M:
        if str(m["round"]) not in rs: continue
        b, c = m["vector_before"], m["vector_after"]; fell = [a for a in b if not a.startswith("_") and c[a] < b[a]]
        if not fell: continue
        p = P[str(m["round"])]; fs = [f for f in m["functions"] if f in p and any(p[f]["arms"].get(a) for a in fell)]
        hit = {q for f in fs for r in ROUNDS[1:] for q in FX[r].get(f, ()) if q != m["pr"]}
        every = {q for f in m["functions"] if f not in BUSY and not f.endswith("<module>") for r in ROUNDS[1:] for q in FX[r].get(f, ()) if q != m["pr"]}
        mv.append(dict(all=[(q, when[q]) for q in sorted(every)], b=b, c=c, hit=sorted(when[q] for q in hit), lines=sum(m["lines"]), pr=m["pr"], group=m["group"], at=t(m["merged_at"]), fell=fell))
    return mv
BUSY = {f for f in {f for r in ROUNDS for f in FX[r]} if sum(len(FX[r].get(f, ())) for r in ROUNDS) > 10}
def strict(mv, key, t0, t1, sub=None):
    o = sorted(range(len(mv)), key=lambda i: (-key[i], mv[i]["pr"])); L = [mv[i]["lines"] for i in o]; c = np.concatenate([[0], np.cumsum(L)]) / sum(L)
    return sum(sum((1 if sub is None else sub[q]) for q, u in mv[i]["all"] if u > t0 + (t1 - t0) * c[k]) for k, i in enumerate(o))
def ahead(mv, key, t0, t1):
    o = sorted(range(len(mv)), key=lambda i: (-key[i], mv[i]["pr"])); n = len(o)
    return sum(sum(u > t0 + (t1 - t0) * k / n for u in mv[i]["hit"]) for k, i in enumerate(o))
lin = lambda m, p: sum(p.get(a, 0) * (m["b"][a] - m["c"][a]) for a in p)
lg = lambda m, w: sum(x * math.log2((m["b"][a] + 1) / (m["c"][a] + 1)) for a, x in w.items())
def main():
    rng = np.random.default_rng(SEED); res = {}
    for name, rs in (("rounds 10 to 12", ("10", "11", "12")), ("round 10", ("10",)), ("round 11", ("11",))):
        mv = moves(rs); tot = sum(len(m["hit"]) for m in mv); t0 = min(m["at"] for m in mv); t1 = max(m["at"] for m in mv)
        trn = [r for r in ROUNDS if r not in rs] if len(rs) == 1 else ["9"]
        pc = price(trn); pc2 = {a: max(0, pc.get(a, 0)) for a in T2}
        K = {"as merged": [-m["at"] for m in mv], "today's table": [lg(m, W) for m in mv], "log2, all weights 1": [lg(m, {a: 1 for a in WA}) for m in mv],
             "log2, coordinator arms only": [lg(m, {a: 1 for a in T2}) for m in mv], "linear, all fitted prices": [lin(m, pc) for m in mv], "linear, coordinator prices": [lin(m, pc2) for m in mv],
             "today + linear coordinator": [lg(m, {a: x for a, x in W.items() if a not in T2}) + 0.1 * (m["b"]["coord_footprint"] - m["c"]["coord_footprint"]) for m in mv],
             "size (lines)": [m["lines"] for m in mv], "oracle": [len(m["hit"]) for m in mv]}
        rnd = np.array([ahead(mv, rng.random(len(mv)), t0, t1) for _ in range(2000)]) / tot
        print(f"\n## {name}: {len(mv)} moves, {tot} (move, fix) pairs; prices fitted on round(s) {', '.join(trn)}; random orders {rnd.mean():.2f} [{np.percentile(rnd, 2.5):.2f}, {np.percentile(rnd, 97.5):.2f}]")
        for k, v in K.items():
            s = ahead(mv, v, t0, t1) / tot; res.setdefault(name, {})[k] = round(s, 3)
            print(f"  {k:32}{s:6.2f}   random orders at or above: {(rnd >= s).mean():.3f}")
        tt = sum(len(m["all"]) for m in mv); per = {k: [x / m["lines"] for x, m in zip(v, mv)] if k not in ("as merged", "size (lines)") else v for k, v in K.items()}
        per["oracle"] = [len(m["all"]) / m["lines"] for m in mv]; per["smallest first"] = [-m["lines"] for m in mv]
        rs_ = np.array([strict(mv, rng.random(len(mv)), t0, t1) for _ in range(1000)]) / tt; qs = sorted({q for m in mv for q, _ in m["all"]})
        bs = [collections.Counter(qs[i] for i in rng.integers(0, len(qs), len(qs))) for _ in range(300)]
        ref = np.array([strict(mv, per["today's table"], t0, t1, b) / max(1, sum(b[q] for m in mv for q, _ in m["all"])) for b in bs])
        print(f"  strict reading: {tt} pairs, random {rs_.mean():.2f} [{np.percentile(rs_, 2.5):.2f}, {np.percentile(rs_, 97.5):.2f}]; difference to today's table over 300 resamples of fixes")
        for k, v in per.items():
            e = strict(mv, v, t0, t1) / tt; d = np.array([strict(mv, v, t0, t1, b) / max(1, sum(b[q] for m in mv for q, _ in m["all"])) for b in bs]) - ref
            res.setdefault(name + " strict", {})[k] = round(e, 3); print(f"  {k:32}{e:6.2f}   minus today {np.median(d):+.3f} [{np.percentile(d, 2.5):+.3f}, {np.percentile(d, 97.5):+.3f}]")
        if len(rs) == 3:
            for k in ("today's table", "linear, coordinator prices", "oracle"):
                o = sorted(range(len(mv)), key=lambda i: -K[k][i])[:8]; print(f"  first by {k}: " + "; ".join(f"#{mv[i]['pr']} {mv[i]['group']} ({len(mv[i]['hit'])})" for i in o))
    json.dump(res, open("out/replay.json", "w"), indent=1)
if __name__ == "__main__": main()

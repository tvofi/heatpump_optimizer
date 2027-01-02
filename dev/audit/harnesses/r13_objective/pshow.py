"""plans.jsonl: each arm against base, one plan each; the null is the base's own move at a start 0.005 K warmer."""
import json, sys
R = {}
for line in open(sys.argv[1]):
    r = json.loads(line)
    R[r["label"], r["house"], r["day"], r["nudge"]] = r
nul = {k[1:3]: R[k]["score"] - R[("base", *k[1:3], 0)]["score"] for k in R if k[0] == "base" and k[3] == 1 and ("base", *k[1:3], 0) in R}
if nul:
    v = sorted(abs(x) for x in nul.values())
    print(f"null: {len(v)} cells, |move| median {v[len(v) // 2]:.3f}, 90 % {v[int(.9 * len(v))]:.3f}, max {v[-1]:.3f}")
for lab in sorted({k[0] for k in R} - {"base"}):
    rows = [(R[k]["score"] - R[("base", *k[1:])]["score"], k, R[("base", *k[1:])], R[k]) for k in R if k[0] == lab and ("base", *k[1:]) in R]
    rows.sort(key=lambda t: t[0])

    def s(m):
        return sum(r[3][m] - r[2][m] for r in rows)
    print(f"\n{lab}: {len(rows)} plans, {sum(r[2]['hash'] == r[3]['hash'] for r in rows)} the same to the bit, score {s('score'):+.2f}, better {sum(r[0] < -.01 for r in rows)}, "
          f"worse {sum(r[0] > .01 for r in rows)}; evaluations x{sum(r[3]['spent'] for r in rows) / max(1e-9, sum(r[2]['spent'] for r in rows)):.2f}; cold {s('under'):+.3f} miss {s('miss'):+.3f} over {s('over'):+.3f}")
    for d, k, x, y in rows[:int(sys.argv[2])] + [r for r in rows[int(sys.argv[2]):] if r[0] > .01][-int(sys.argv[2]):]:
        print(f"   {d:+.3f} of {x['score']:.1f}  {k[1]}|{k[2]}|{k[3]}  null {nul.get(k[1:3], float('nan')):+.3f}  work {x['spent']:.0f}->{y['spent']:.0f}  saving {x['saving']:.2f}->{y['saving']:.2f}")

"""Aggregate of mpc.py's rows (round 13, D0-s2): one re-plan masking and the realised closed loops. No solver.
COMMAND: python3 dev/audit/rounds/round13/D0/s2/m6_agg.py      (export root; reads results/m6_*.jsonl, results/loop_dhw_r*.jsonl)
METRIC as mpc.py's masked_gap and realised_gap, SEK; a gap counts as left open above 0.05 SEK and as reversed below -0.05.
"""
import collections, json, os  # noqa: E401
import numpy as np
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def load(n):
    p = os.path.join(H, n)
    return [json.loads(x) for x in open(p)] if os.path.exists(p) else []


M = load("m6_mask.jsonl"); ok = [r for r in M if "masked_gap" in r]
if ok:
    g, g0 = np.array([r["masked_gap"] for r in ok]), np.array([r["gap0"] for r in ok])
    print(f"RESULT mask_cells={len(ok)} cells errors={len(M) - len(ok)}\nRESULT mask_step0_differs={sum(r['step0_differs'] for r in ok)} cells")
    print(f"RESULT mask_gap0_mean={g0.mean():.3f} SEK median={np.median(g0):.3f}\nRESULT mask_left_mean={g.mean():.3f} SEK median={np.median(g):.3f}")
    print(f"RESULT mask_open={int((g > 0.05).sum())} cells reversed={int((g < -0.05).sum())} closed={int((abs(g) <= 0.05).sum())}")
    for r in sorted(ok, key=lambda r: -abs(r["masked_gap"]))[:12]:
        print(f"  {r['cell']:78s} gap0={r['gap0']:.3f} left={r['masked_gap']:.3f} step0={r['step0_differs']} V1={r['prod']['V1']:.1f}/{r['chal']['V1']:.1f}")
L = load("m6_loop.jsonl") + load("loop_dhw_r8.jsonl") + load("loop_dhw_r2.jsonl")
by = collections.defaultdict(list)
for r in L:
    if "error" in r:
        print("  ERROR", r["cell"], r["error"]); continue
    by[(r["arm"], r["replan"], r["days"], r["plant_error"], "flat" if r["cell"].startswith("flat") else "winter")].append(r)
for k, v in sorted(by.items(), key=str):
    x = np.sort([r["realised_gap"] for r in v])
    print(f"RESULT loop[arm={k[0]},replan={k[1]},days={k[2]:g},plant={k[3]},{k[4]}]={x.mean():.4f} SEK n={x.size} min={x[0]:.3f} max={x[-1]:.3f}"
          f" drop_best={x[:-1].mean() if x.size > 1 else float('nan'):.4f} pct_mean={np.mean([r['realised_pct'] for r in v]):.4f}")
    for r in v:
        if r["arm"] == "hop":
            a, b = r["prod"], r["chal"]
            print(f"    {r['cell']:72s} {r['realised_gap']:+.3f} money={a['money']:.2f}/{b['money']:.2f} togo={a['togo']:.2f}/{b['togo']:.2f} "
                  f"breach={a.get('togo_breach', 0):.0f}/{b.get('togo_breach', 0):.0f} below={a['below']:.2f}/{b['below']:.2f} starts={a['starts']}/{b['starts']}")

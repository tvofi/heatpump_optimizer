"""Aggregate of dhwmove.py's rows (round 13, D0-s2): gap per cell, per axis, and the flat null. No solver.
COMMAND: python3 dev/audit/rounds/round13/D0/s2/dhw_agg.py   (export root; reads results/dhw_*.jsonl, results/dhwflat_*.jsonl)
METRIC as dhwmove.py's gap_sek; a gap cell: gap_sek > 0.05 SEK and > 0.25 % of the cell's energy bill.
"""
import collections, glob, json, os  # noqa: E401
import numpy as np
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def load(p):
    return [json.loads(x) for f in sorted(glob.glob(os.path.join(H, p))) for x in open(f)]


def gapped(r):
    return r["gap_sek"] > 0.05 and r["gap_sek"] > 0.0025 * r["energy"]


for nm, pat in (("winter", "dhw_[0-9].jsonl"), ("flat", "dhwflat_*.jsonl")):
    A = load(pat); R = [r for r in A if "gap_sek" in r]
    g = np.sort([r["gap_sek"] for r in R]); pc = [100 * r["gap_sek"] / max(r["energy"], 0.5) for r in R]
    print(f"RESULT dhw_{nm}_rows={len(A)} cells raced={len(R)} skipped={sum('skipped' in r for r in A)} errors={sum('error' in r for r in A)}")
    print(f"RESULT dhw_{nm}_gap_cells={sum(map(gapped, R))} cells mean={g.mean():.4f} SEK max={g.max():.4f} mean_drop_best={g[:-1].mean():.4f} "
          f"bill_mean={np.mean(pc):.3f} pct step0_differs={sum(r['step0'] for r in R if gapped(r))}")
    m = [r for r in R if r["dE"] > 0.05 and r["dE"] > 0.0025 * r["energy"]]  # the energy money alone, without the breach price
    if m:
        e = np.sort([r["dE"] for r in m])
        print(f"RESULT dhw_{nm}_money_cells={len(m)} cells mean={e.mean():.3f} SEK median={np.median(e):.3f} max={e[-1]:.3f}")
    if nm == "winter":
        for i, ax in enumerate(("price", "weather", "zones", "dhw", "plant", "horizon")):
            by = collections.defaultdict(list)
            for r in R:
                by[r["cell"].split("/")[i]].append(r)
            for k, v in sorted(by.items()):
                print(f"  {ax:8s}{k:28s} n={len(v):3d} gap_cells={sum(map(gapped, v)):3d} mean={np.mean([r['gap_sek'] for r in v]):.3f} max={max(r['gap_sek'] for r in v):.3f}")
        for r in sorted(R, key=lambda r: -r["gap_sek"])[:8]:
            print(f"  TOP {r['cell']:70s} {r['gap_sek']:.3f} SEK of {r['energy']:.1f} step0={r['step0']}")
    for k, v in collections.Counter(r.get("skipped") or r.get("error") for r in A if "gap_sek" not in r).items():
        print("  NOT RACED", v, k)

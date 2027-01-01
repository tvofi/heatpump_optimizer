"""Aggregate of race.py's rows (round 13, D0-s2): D0.M4 gap per cell, D0.M5 flat null per cell, D0.M6 step 0. No solver.

METRIC gap_sek = V_prod - min V over the arms no worse on feasibility (hot-water breach, degree-hours below and above
  the band, each within 1e-3 / 0.02 / 0.02 of production's); gap_pct = 100*gap_sek/|V_prod|; bill_pct = 100*gap_sek/energy.
  A gap cell: gap_sek > 0.05 SEK and bill_pct > 0.25 %. The feasible arm's own V decides, never energy alone.
COMMAND: python3 dev/audit/rounds/round13/D0/s2/analyse.py [--top N]     (export root; reads results/race_*.jsonl)
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import argparse, collections, glob, json, os  # noqa: E401
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SEK, PCT = 0.05, 0.25


def rows(pattern="race_*.jsonl"):
    out = {}
    for f in sorted(glob.glob(os.path.join(HERE, "results", pattern))):
        for x in open(f):
            if x.endswith("\n"):
                r = json.loads(x)
                out[r["cell"]] = r
    return out


def gap(r):
    p = r["arms"]["prod"]
    ok = {n: a for n, a in r["arms"].items() if a["breach"] <= p["breach"] + 1e-3
          and a["below"] <= p["below"] + 0.02 and a["above"] <= p["above"] + 0.02}
    n = min(ok, key=lambda k: ok[k]["V"])
    g = p["V"] - ok[n]["V"]
    return dict(arm=n, sek=g, pct=100 * g / max(abs(p["V"]), 1e-9), bill=100 * g / max(p["energy"], 0.5), E=p["energy"],
                dE=p["energy"] - ok[n]["energy"], breach=p["breach"], breach_drop=p["breach"] - min(a["breach"] for a in r["arms"].values()),
                s0=abs(p["s"][0] - ok[n]["s"][0]) + abs(p["d"][0] - ok[n]["d"][0]) > 0.05)


def is_gap(g):
    return g["sek"] > SEK and g["bill"] > PCT


def flat_of(c):
    q = c.split("/")
    return f"coord/{q[1]}/flat" if q[0] == "coord" else "flat/" + "/".join(q[1:])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--top", type=int, default=25); ap.add_argument("--gap-cells")
    a = ap.parse_args()
    R = rows()
    G = {c: gap(r) for c, r in R.items() if "arms" in r}
    print(f"RESULT rows={len(R)} cells"); print(f"RESULT errors={sum('error' in r for r in R.values())} cells")
    W = {c: g for c, g in G.items() if not c.startswith("flat/") and not c.endswith("/flat")}
    F = {c: g for c, g in G.items() if c not in W}
    grid = {c: g for c, g in W.items() if not c.startswith("coord/")}
    for nm, S in (("m4_winter_grid", grid), ("m4_coord", {c: g for c, g in W.items() if c not in grid}), ("m5_flat", F)):
        if not S:
            continue
        v = np.array([g["sek"] for g in S.values()]); b = np.array([g["bill"] for g in S.values()])
        k = {c for c, g in S.items() if is_gap(g)}
        print(f"RESULT {nm}_examined={len(S)} cells\nRESULT {nm}_gap_cells={len(k)} cells")
        print(f"RESULT {nm}_gap_mean={v.mean():.4f} SEK max={v.max():.4f} mean_drop_best={np.sort(v)[:-1].mean() if v.size > 1 else 0:.4f} bill_mean={b.mean():.4f} pct")
    k = [c for c, g in W.items() if is_gap(g)]
    surv = [c for c in k if flat_of(c) in F and is_gap(F[flat_of(c)])]
    print(f"RESULT m5_gap_cells_with_null={sum(flat_of(c) in F for c in k)} cells\nRESULT m5_gap_cells_surviving_flat={len(surv)} cells")
    print(f"RESULT m6_gap_cells_step0_differs={sum(W[c]['s0'] for c in k)} of {len(k)} cells")
    if a.gap_cells:
        open(a.gap_cells, "w").write("\n".join(k) + "\n")
    for i, ax in enumerate(("price", "weather", "zones", "dhw", "plant", "horizon")):
        by = collections.defaultdict(list)
        for c, g in {**grid, **{c: g for c, g in F.items() if c.startswith("flat/")}}.items():
            if i and c.startswith("flat/"):
                continue
            by[c.split("/")[i]].append(g)
        for q, v in sorted(by.items()):
            print(f"  {ax:8s}{q:28s} n={len(v):4d} gap_cells={sum(map(is_gap, v)):4d} mean={np.mean([g['sek'] for g in v]):.4f} SEK "
                  f"max={max(g['sek'] for g in v):.3f} breach_cells={sum(g['breach'] > 0 for g in v)} breach_avoidable={sum(g['breach_drop'] > 100 for g in v)}")
    for c in sorted(W, key=lambda c: -W[c]["sek"])[:a.top]:
        g, f = W[c], F.get(flat_of(c))
        print(f"  TOP {c:78s} {g['arm']:5s} gap={g['sek']:.3f} SEK ({g['pct']:.2f}% V, {g['bill']:.2f}% bill of {g['E']:.1f}) dE={g['dE']:.2f} "
              f"flat={'-' if f is None else round(f['sek'], 3)} s0={g['s0']}")


if __name__ == "__main__":
    main()

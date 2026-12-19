"""D0-s2 round 12 analysis: joins results/race_*.jsonl (winter cells) with results/flat_*.jsonl (M5 null).

Metric: per cell gap_pct (race.py); per axis level the mean, max, count>0.01 pct, the range across cells and
the mean with the single most favourable (largest-gap) cell dropped (leave-one-out).
Command: python3 dev/audit/rounds/round12/D0/s2/analyse.py
"""
import glob, json, os, statistics as st, collections
HERE = os.path.dirname(os.path.abspath(__file__))
def load(pat):
    out = {}
    for f in sorted(glob.glob(os.path.join(HERE, "results", pat))):
        for l in open(f):
            r = json.loads(l); out[r["cell"]] = r
    return out
race = load("race_*.jsonl"); flat = load("flat_*.jsonl")
cells = [l.strip() for l in open(os.path.join(HERE, "cells_s2.txt"))]
done = [c for c in cells if c in race and "error" not in race[c]]
err = [c for c in cells if c in race and "error" in race[c]]
print(f"RESULT universe={len(cells)} examined={len(done)} errors={len(err)} not_reached={len(cells)-len(done)-len(err)}")
for c in err: print("ERROR", c, race[c]["error"][:160])
def key(c): return "/".join(c.split("/")[1:])
def flatgap(c):
    f = flat.get("flat/" + key(c)); return None if not f or "error" in f else f["gap_pct"]
def summ(name, cs):
    g = sorted((race[c]["gap_pct"] for c in cs), reverse=True)
    if not g: return
    loo = st.mean(g[1:]) if len(g) > 1 else float("nan")
    fl = [x for x in (flatgap(c) for c in cs) if x is not None]
    print(f"{name:40s} n={len(g):4d} mean={st.mean(g):.4f} max={g[0]:.4f} min={g[-1]:.4f} n>0.01={sum(x>0.01 for x in g):4d} "
          f"loo_mean={loo:.4f} | flat n={len(fl)} mean={st.mean(fl) if fl else float('nan'):.4f} max={max(fl) if fl else float('nan'):.4f}")
summ("ALL", done)
for ax, i in (("price", 0), ("weather", 1), ("topo", 2), ("dhw", 3), ("plant", 4), ("h", 5)):
    for lv in sorted({c.split("/")[i] for c in done}):
        summ(f"{ax}={lv}", [c for c in done if c.split("/")[i] == lv])
print("TOP 25 by gap_pct (cell gap best energy_gap_sek step0_differs flat_gap J_prod)")
for c in sorted(done, key=lambda c: -race[c]["gap_pct"])[:25]:
    r = race[c]; print(f"{c:70s} {r['gap_pct']:.4f} {r['best_arm']} {r['energy_gap_sek']:+.3f} {r['step0_differs']} {flatgap(c)} {r['arms']['prod']['J']:.2f}")
# M6 screen: a "material gap" cell is gap_pct >= 0.25 and gap_abs >= 0.1 objective units (pre-registered before
# the closed loop ran). Its step-0 action differs or not (race.py step0_differs); a same-step-0 cell re-plans from
# the same executed action, so its gap is not realised by D0.md step 6; a differing one goes to mpc.py.
mat = [c for c in done if race[c]["gap_pct"] >= 0.25 and race[c]["gap_abs"] >= 0.1]
s0 = [c for c in mat if race[c]["step0_differs"]]
print(f"RESULT material_gap_cells={len(mat)} step0_differs={len(s0)} step0_same={len(mat)-len(s0)}")
uniq = {}
for c in s0:
    p, w, t, d, pl, h = c.split("/"); uniq.setdefault((p, w, t, d, h, round(race[c]["arms"]["prod"]["J"], 6)), []).append(c)
print(f"RESULT step0_differs_distinct_plans={len(uniq)}")
m6 = load("m6_cell.jsonl"); m6f = load("m6_flat.jsonl")
for k, cs in sorted(uniq.items()):
    hit = next((m6[c] for c in cs if c in m6 and "error" not in m6[c]), None)
    fh = next((m6f[c] for c in cs if c in m6f and "error" not in m6f[c]), None)
    print("M6", cs[0], f"one_shot={race[cs[0]]['gap_pct']:.3f}", "realised=" + (f"{hit['realised_gap_pct']:.3f}" if hit else "not_run"),
          "energy_gap_sek=" + (f"{hit['realised_energy_gap_sek']:+.3f}" if hit else "-"),
          "room_def_delta=" + (f"{hit['deficit_delta']:+.3g}" if hit else "-"), "dhw_def_delta=" + (f"{hit['dhw_deficit_delta']:+.3g}" if hit else "-"),
          "flat_realised=" + (f"{fh['realised_gap_pct']:.3f}" if fh else "not_run"), "aliases=" + str(len(cs) - 1))
rz = []
for k, cs in uniq.items():
    hit = next((m6[c] for c in cs if c in m6 and "error" not in m6[c]), None)
    if hit and hit["deficit_delta"] <= 0.01 and hit["dhw_deficit_delta"] <= 0.01: rz.append(hit["realised_gap_pct"])
if rz:
    rz.sort(reverse=True)
    print(f"RESULT m6_parity_held={len(rz)} of {len(uniq)} realised_range={rz[-1]:.3f}..{rz[0]:.3f} mean={st.mean(rz):.3f} "
          f"loo_mean={(st.mean(rz[1:]) if len(rz) > 1 else float('nan')):.3f} pct")

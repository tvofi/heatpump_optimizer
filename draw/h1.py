"""Harness 1: ceiling_contradicted and at_running_floor. argv: <repo root> <out dir>. Run-time patches only."""
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path[:0] = [str(ROOT / "custom_components"), str(ROOT / "tests" / "hastub")]
import numpy as np
from heatpump_optimizer import draw_range as dr

PS, FACTORS, QS = (3.0, 5.0, 8.0), (1.0, 1.3, 1.6), (0.0, 0.2, 0.4, 0.6, 0.8)
NS = (dr.CEILING_MIN_SAMPLES, 18, 24, 36, dr.CEILING_WINDOW)
SEEDS, NOISE, T0 = 200, 0.02, 1.7e9
CAP = SimpleNamespace(plan_writes_power=lambda: False)
PROD = dr.ceiling_contradicted
ARMS = {"prod": PROD, "takeout": lambda d: False}


def draws(seed, p, q, n):
    # seeded by (seed, q, n) only: common random numbers across P, cfg factor and arm
    rng = np.random.default_rng([seed, int(round(q * 10)), n])
    limited = rng.random(n) < q
    true = np.where(limited, rng.uniform(0.45, 0.9, n), 1.0) * p
    return true * (1.0 + NOISE * rng.standard_normal(n))


cells = {}  # (arm, P, f, q, n) -> per-seed array [learned, low10, high10, signed_err, abs_err]
for arm, fn in ARMS.items():
    dr.ceiling_contradicted = fn
    for p in PS:
        for q in QS:
            for n in NS:
                stores = []
                for seed in range(SEEDS):
                    d = dr.DrawRange()
                    vals = draws(seed, p, q, n)
                    for k, v in enumerate(vals):
                        d.observe_ceiling(float(v), T0 + 1800.0 * k)
                    assert len(d.ceiling) == n
                    stores.append(d)
                now = T0 + 1800.0 * n
                for f in FACTORS:
                    params = SimpleNamespace(min_electrical_power=0.3 * p, max_electrical_power=f * p)
                    rows = []
                    for d in stores:
                        top = d.learned_max_kw(now)
                        band = dr.solve_band(d, params, CAP, now)
                        err = (band.max_kw - p) / p
                        rows.append((top is not None, top is not None and top < 0.9 * p,
                                     top is not None and top > 1.1 * p, err, abs(err)))
                    cells[arm, p, f, q, n] = np.array(rows, dtype=float)
dr.ceiling_contradicted = PROD

names = ("learned", "low>10%", "high>10%", "band_err", "band_abs_err")
with open(OUT / "h1a_cells.csv", "w") as fh:
    fh.write("arm,P,cfg_factor,q,n," + ",".join(names) + "," + ",".join("halfdiff_" + x for x in names) + "\n")
    for k, v in cells.items():
        h = np.abs(v[:100].mean(0) - v[100:].mean(0))
        fh.write(",".join(map(str, k)) + "," + ",".join(f"{x:.4f}" for x in (*v.mean(0), *h)) + "\n")

inv = max(np.abs(cells[a, p, f, q, n].mean(0) - cells[a, PS[0], f, q, n].mean(0)).max() for (a, p, f, q, n) in cells)
print("P-invariance, max abs difference of any metric vs P=3:", inv)
print("low>10% and learned-top shares do not depend on cfg factor; percentages; hd = |half A - half B|, points")
print("\nTable A1: learned top (all P identical; shown P=3)")
print("q    n  | prod learned low>10 high>10 (hd l/lo/hi) | takeout learned low>10 high>10 (hd l/lo/hi)")
for q in QS:
    for n in NS:
        out = f"{q:<4} {n:<3}|"
        for arm in ARMS:
            v = cells[arm, 3.0, 1.0, q, n]
            m, h = v.mean(0) * 100, np.abs(v[:100].mean(0) - v[100:].mean(0)) * 100
            out += f" {m[0]:5.1f} {m[1]:5.1f} {m[2]:4.1f} ({h[0]:.0f}/{h[1]:.0f}/{h[2]:.0f}) |"
        print(out)
print("\nTable A2: solve_band max error vs true P, % of P: signed/abs (halfdiff abs)")
print("q    n  | " + " | ".join(f"{a} cfg={f}P" for a in ARMS for f in FACTORS))
for q in QS:
    for n in NS:
        out = f"{q:<4} {n:<3}|"
        for arm in ARMS:
            for f in FACTORS:
                v = cells[arm, 3.0, f, q, n]
                m, h = v.mean(0) * 100, np.abs(v[:100].mean(0) - v[100:].mean(0)) * 100
                out += f" {m[3]:+5.1f}/{m[4]:4.1f} ({h[4]:.1f}) |"
        print(out)
allh = np.array([np.abs(v[:100].mean(0) - v[100:].mean(0)) for v in cells.values()]) * 100
print("\nnull spread over all cells, points, max:", dict(zip(names, allh.max(0).round(1))), "mean:", dict(zip(names, allh.mean(0).round(2))))
print("\nTable A3: pooled over P, q, n")
for arm in ARMS:
    for f in FACTORS:
        v = np.concatenate([x for k, x in cells.items() if k[0] == arm and k[2] == f])
        m = v.mean(0) * 100
        print(f"{arm:8} cfg={f}P learned {m[0]:.1f} low {m[1]:.1f} high {m[2]:.1f} err {m[3]:+.2f} abs {m[4]:.2f}")

# ---- b) at_running_floor
prod_floor = dr.at_running_floor


def takeout_floor(draw, drawn_kw, cfg_min_kw):
    floor = dr.floor_in_force_kw(draw)
    return drawn_kw is not None and floor > 0.0 and drawn_kw <= (1.0 + dr.AGREE_TOLERANCE) * floor


LIVE, MAX = 1.0, 6.0


def state(win_min, learned, win_max=MAX):
    d = dr.DrawRange()
    if win_min is not None:
        d.observe(3.0, 3.0, win_min, win_max)
    if learned is not None:
        d.floor_kw = learned
    return d


print("\nTable B: at_running_floor, live configured min", LIVE)
print("state | window_min learned | ref floor | drawn (x ref) | prod takeout | differ")
for label, wm, lf, wx in (("no window", None, None, MAX), ("no window + learned (set by hand)", None, 1.5, MAX),
                          ("keyed live min", LIVE, None, MAX), ("keyed live min + learned", LIVE, 1.5, MAX),
                          ("keyed live min, other max", LIVE, None, 4.0),
                          ("other min higher", 2.0, None, MAX), ("other min higher + learned", 2.0, 3.0, MAX),
                          ("other min lower", 0.5, None, MAX), ("other min lower + learned", 0.5, 0.75, MAX)):
    # reference floor: the learned one only where its window is keyed to the live min, else the live min
    ref = lf if (lf is not None and wm == LIVE) else LIVE
    for mult in (1.0, 1.05, 1.5):
        d = state(wm, lf, wx)
        a, b = prod_floor(d, mult * ref, LIVE), takeout_floor(d, mult * ref, LIVE)
        print(f"{label} | {wm} {d.floor_kw} | {ref} | {mult * ref:.3f} ({mult}) | {a} {b} | {'DIFF' if a != b else ''}")

# reachability: stored record with a learned floor and no config, and a reconfiguration on observe
r = dr.DrawRange.from_dict({"floor_kw": 1.5, "floor_since": 0, "samples": []})
print("from_dict without config keeps floor:", r.floor_kw)
d = state(LIVE, 1.5)
d.observe(3.0, 3.0, 2.0, MAX)
print("after observe under a new min, floor_kw:", d.floor_kw, "config:", d.config)

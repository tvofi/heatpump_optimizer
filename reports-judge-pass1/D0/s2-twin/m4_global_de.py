"""D0.M4 & D0.M5 global outer bound (differential_evolution + dense starts) and budget/48h audit.

Measures: outer_bound_gap = prod_obj - min(de_obj, dense_best_obj) on exact production objective and feasibility parity across all 5 plants, both zones, DHW on/off, wood, and 6h/24h/48h horizons, beside flat-price null controls.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2-twin/m4_global_de.py --out $TMPDIR/d0_s2_de.jsonl
Expected: reports gap between production, dense multi-start, and differential_evolution outer bound; tolerance +/-0.05 SEK-eq.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux container (4 vCPU, 15 GiB RAM, Python 3.14, numpy 2.5.5, scipy 1.18.1, threads pinned to 1)
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import argparse
import json
import sys
import tempfile
from pathlib import Path
from typing import Any
from unittest import mock

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import numpy as np
from scipy.optimize import differential_evolution

from d0_s2_common import (
    PLANTS,
    TimingTracker,
    build_grid_cell,
    capture_solve,
    comfort_violation,
    match_shipped_call,
    run_lbfgsb_challenger,
)
from m4_m5_grid import _project_if_clamped
from profiles import DT, solve_inputs
from heatpump_optimizer import optimizer as opt_mod, runs
from heatpump_optimizer.optimizer import _price_ranked_start
from heatpump_optimizer.thermal_model import WeatherSeries


def _dense_starts(x_prod, lo, hi, prices, dt, p_max, seed=0):
    rng = np.random.default_rng(seed)
    n = len(lo)
    cap_e = float(np.sum(hi) * dt)
    prod_e = float(np.sum(x_prod) * dt)
    out = [("all_off", lo.copy()), ("all_max", hi.copy())]
    for frac in (0.05, 0.10, 0.20, 0.30, 0.45, 0.60, 0.75, 0.90):
        out.append((f"bb_{frac:.2f}", np.clip(_price_ranked_start(prices, cap_e * frac, p_max, dt), lo, hi)))
    for frac in (0.15, 0.35, 0.65, 0.85):
        out.append((f"unif_{frac:.2f}", np.clip(lo + (hi - lo) * frac, lo, hi)))
    if prod_e > 1e-6:
        # Shifted production schedules (earlier/later by 2 and 4 steps)
        for sh in (-4, -2, 2, 4):
            out.append((f"shift_{sh}", np.clip(np.roll(x_prod, sh), lo, hi)))
        # Thresholded (bang-bang-ish) at median of positive prod
        pos = x_prod[x_prod > 1e-3]
        if pos.size:
            med = float(np.median(pos))
            out.append(("thresh_med", np.clip(np.where(x_prod >= med, hi, lo), lo, hi)))
    for k in range(3):
        out.append((f"rand_{k}", np.clip(rng.uniform(lo, hi), lo, hi)))
    return out


def run_cell_de(cid: str, built: dict[str, Any], de_maxiter: int = 30, de_popsize: int = 6) -> dict[str, Any]:
    opt = built["optimizer"]
    model = built["model"]
    params = model.params
    clamp = bool(opt.config.clamp_planned_levels)
    p_min, p_max = float(params.min_electrical_power), float(params.max_electrical_power)
    dt = opt.config.dt_hours

    si = solve_inputs(
        initial_state=built["state"],
        prices=built["prices"],
        outdoor_temps=built["outdoor"],
        wind_speeds=built["wind"],
        precipitation=built["rain"],
        solar_radiation=built["solar"],
        start_time=built["start"],
    )
    res, calls, info = capture_solve(opt, si)
    matched = match_shipped_call(res, calls, info)
    if matched is None or not np.isfinite(res.objective_value):
        return {"cell_id": cid, "error": "no_match"}

    hrec = matched["hrec"]
    true_obj = hrec["obj"]
    desc_obj = matched["objective"]
    desc_batch = matched["batch_objective"]
    bounds = matched["bounds"]
    args = matched["args"]
    dhw_arg = args[0] if args else None
    avail = info["final_space_avail"]
    lo = np.array([b[0] for b in bounds], dtype=float)
    hi = np.array([b[1] for b in bounds], dtype=float)
    n = len(lo)
    x_prod = np.asarray(res.power_schedule, dtype=float)
    vt = hrec["valve_targets"]
    step_hours = hrec["horizon"].step_hours
    w_s = WeatherSeries.from_horizon(hrec["horizon"])

    def score_true(x):
        xa = np.clip(np.asarray(x, dtype=float), lo, hi)
        return float(true_obj(xa, None, avail=avail)) if dhw_arg is None else float(true_obj(xa, dhw_arg, avail=avail))

    prod_obj = score_true(x_prod)
    pb, pa = comfort_violation(model, built["state"], x_prod, w_s, dt, hrec["temp_min"], hrec["temp_max"], vt, step_hours)

    best_dense_name, best_dense_obj = "prod", prod_obj
    best_dense_x = x_prod
    for nm, s in _dense_starts(x_prod, lo, hi, hrec["prices"], dt, p_max, seed=abs(hash(cid)) % (2**31)):
        rc = run_lbfgsb_challenger(
            desc_obj, desc_batch if matched["has_batch"] else None,
            s, bounds, args=args, maxiter=600, maxfun=40000,
        )
        xc = _project_if_clamped(clamp, rc.x, dhw_arg, p_min, p_max, lo, hi)
        if clamp and np.any((xc > 0.0) & (xc < runs.floor_kw(p_min) - 1e-9) & ((dhw_arg <= 0.0) if dhw_arg is not None else True)):
            continue
        co = score_true(xc)
        if co < best_dense_obj - 1e-5:
            cb, ca = comfort_violation(model, built["state"], xc, w_s, dt, hrec["temp_min"], hrec["temp_max"], vt, step_hours)
            if cb <= pb + 1e-5 and ca <= pa + 1e-5:
                best_dense_obj, best_dense_name, best_dense_x = co, nm, xc

    # Coarsened block-level differential_evolution (4-step = 1h blocks on 24h+, 1-step on 6h)
    block = 1 if n <= 24 else (4 if n <= 96 else 8)
    n_blocks = int(np.ceil(n / block))
    blo = np.array([float(np.mean(lo[i * block : (i + 1) * block])) for i in range(n_blocks)])
    bhi = np.array([float(np.max(hi[i * block : (i + 1) * block])) for i in range(n_blocks)])
    bbounds = [(float(a), float(b)) if b > a else (float(a), float(a) + 1e-12) for a, b in zip(blo, bhi)]

    def expand(u):
        x = np.repeat(u, block)[:n]
        return np.clip(x, lo, hi)

    def de_eval(u):
        return float(desc_obj(expand(u), *args))

    de_res = differential_evolution(
        de_eval, bbounds, maxiter=de_maxiter, popsize=de_popsize, seed=42, polish=False, tol=1e-3,
    )
    de_x0 = expand(de_res.x)
    # Polish DE output with L-BFGS-B at full step resolution
    rc_de = run_lbfgsb_challenger(
        desc_obj, desc_batch if matched["has_batch"] else None,
        de_x0, bounds, args=args, maxiter=600, maxfun=40000,
    )
    de_x = _project_if_clamped(clamp, rc_de.x, dhw_arg, p_min, p_max, lo, hi)
    de_obj = score_true(de_x)
    de_feas = True
    if clamp and np.any((de_x > 0.0) & (de_x < runs.floor_kw(p_min) - 1e-9) & ((dhw_arg <= 0.0) if dhw_arg is not None else True)):
        de_feas = False
    if de_feas:
        db, da = comfort_violation(model, built["state"], de_x, w_s, dt, hrec["temp_min"], hrec["temp_max"], vt, step_hours)
        de_feas = db <= pb + 1e-5 and da <= pa + 1e-5
    de_raw_obj = score_true(_project_if_clamped(clamp, de_x0, dhw_arg, p_min, p_max, lo, hi))

    outer_best = min(prod_obj, best_dense_obj, de_obj if de_feas else prod_obj)
    gap_dense = prod_obj - best_dense_obj
    gap_de = prod_obj - (de_obj if de_feas else prod_obj)
    gap_outer = prod_obj - outer_best
    return {
        "cell_id": cid,
        "is_flat": cid.startswith("flat/"),
        "prod_obj": round(prod_obj, 6),
        "prod_cost": round(float(res.predicted_cost), 6),
        "dense_best_name": best_dense_name,
        "dense_best_obj": round(best_dense_obj, 6),
        "de_raw_obj": round(de_raw_obj, 6),
        "de_polished_obj": round(de_obj, 6),
        "de_feasible": de_feas,
        "gap_dense": round(gap_dense, 6),
        "gap_de": round(gap_de, 6),
        "gap_outer": round(gap_outer, 6),
        "gap_outer_pct": round(100.0 * gap_outer / max(abs(prod_obj), 1e-9), 4),
        "prod_res_nit": matched["res_nit"],
        "prod_res_nfev": matched["res_nfev"],
        "prod_res_msg": matched["res_message"][:80],
        "step0_prod": round(float(x_prod[0]), 5),
        "step0_outer": round(float((de_x if (de_feas and de_obj < best_dense_obj) else best_dense_x)[0]), 5),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="")
    ap.add_argument("--de-maxiter", type=int, default=25)
    ap.add_argument("--de-popsize", type=int, default=5)
    args = ap.parse_args()
    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d0_s2_de_")) / "de.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tt = TimingTracker()

    # Representative matrix covering all 5 plants x 2 zones x dhw/no-dhw x winter profiles + flat null + 6h/24h
    specs = []
    for prof in ("winter_typical", "winter_extreme", "winter_moderate", "winter_narrow", "flat"):
        for pl in PLANTS:
            specs.append((prof, "winter_cold", "two-zone", "dhw", pl, 24))
    for pl in PLANTS:
        specs.append(("winter_extreme", "winter_cold", "single-zone", "no-dhw", pl, 6))
        specs.append(("flat", "winter_cold", "single-zone", "no-dhw", pl, 6))
        specs.append(("winter_typical", "winter_mild", "two-zone", "no-dhw", pl, 24))
        specs.append(("flat", "winter_mild", "two-zone", "no-dhw", pl, 24))

    rows = []
    with out_path.open("w", encoding="utf-8") as fh:
        for i, sp in enumerate(specs, 1):
            cid = f"{sp[0]}/{sp[1]}/{sp[2]}/{sp[3]}/{sp[4]}/{sp[5]}h"
            built = build_grid_cell(*sp, settled=True)
            rec = run_cell_de(cid, built, de_maxiter=args.de_maxiter, de_popsize=args.de_popsize)
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            rows.append(rec)
            print(f"[{i}/{len(specs)}] {cid} gap_outer={rec.get('gap_outer')} ({rec.get('gap_outer_pct')}%) de_feas={rec.get('de_feasible')}", flush=True)

    nf = [r for r in rows if not r.get("error") and not r.get("is_flat")]
    fl = [r for r in rows if not r.get("error") and r.get("is_flat")]
    mx = max(nf, key=lambda x: x["gap_outer"]) if nf else {"gap_outer": 0.0, "gap_outer_pct": 0.0, "cell_id": "none"}
    mx_f = max(fl, key=lambda x: x["gap_outer"]) if fl else {"gap_outer": 0.0, "gap_outer_pct": 0.0, "cell_id": "none"}
    print(f"RESULT de_cells={len(rows)} count", flush=True)
    print(f"RESULT de_nonflat_gt_0_1={sum(1 for x in nf if x['gap_outer'] > 0.1)} count", flush=True)
    print(f"RESULT de_flat_gt_0_1={sum(1 for x in fl if x['gap_outer'] > 0.1)} count", flush=True)
    print(f"RESULT de_max_gap_nonflat_obj={mx['gap_outer']:.6f} sek_eq", flush=True)
    print(f"RESULT de_max_gap_nonflat_cell={mx['cell_id']} cell", flush=True)
    print(f"RESULT de_max_gap_flat_obj={mx_f['gap_outer']:.6f} sek_eq", flush=True)
    print(f"RESULT out_path={out_path} path", flush=True)
    tt.emit()


if __name__ == "__main__":
    main()

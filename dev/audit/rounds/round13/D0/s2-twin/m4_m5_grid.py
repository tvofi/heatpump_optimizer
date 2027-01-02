"""D0.M4 & D0.M5 grid + coordinator capture race for seat D0-s2-twin.

Measures: gap_obj = prod_obj - best_feasible_challenger_obj (SEK-eq, >0 means challenger strictly cheaper on identical production objective, bounds, and feasibility) and gap_pct = 100 * gap_obj / max(abs(prod_obj), 1e-9).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2-twin/m4_m5_grid.py --mode grid --out $TMPDIR/d0_s2_m4.jsonl
Expected: baseline census across all 1200 winter d0-grid cells, 300 flat null cells, 24 winter coordinator cells, and 6 flat coordinator cells. Exact counts depend on --mode and --shard; per-cell gap tolerance +/-0.01 SEK-eq on this BLAS.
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
import math
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import numpy as np

import d0_s2_common as cm
from d0_s2_common import (
    ALL_WEATHERS,
    BASELINE_SHA,
    DHW_MODES,
    HORIZONS,
    PLANTS,
    TOPOLOGIES,
    WINTER_PROFILES,
    TimingTracker,
    build_coordinator_cell,
    build_grid_cell,
    capture_solve,
    comfort_violation,
    coordinator_configs,
    match_shipped_call,
    run_lbfgsb_challenger,
)
from profiles import DT, solve_inputs
from heatpump_optimizer import runs
from heatpump_optimizer.optimizer import _price_ranked_start
from heatpump_optimizer.thermal_model import WeatherSeries, project_planned_levels, project_space_against


def _project_if_clamped(clamp: bool, x: np.ndarray, dhw: np.ndarray | None, p_min: float, p_max: float, lo: np.ndarray, hi: np.ndarray) -> np.ndarray:
    x = np.clip(np.asarray(x, dtype=float), lo, hi)
    if not clamp:
        return x
    if dhw is None:
        return np.clip(project_planned_levels(x, p_min, p_max), lo, hi)
    tank = project_planned_levels(dhw, p_min, p_max)
    return np.clip(project_space_against(x, tank, p_min, p_max), lo, hi)


def _dhw_violation(model, state, space_kw, dhw_kw, weather_series, dt, step_hours, dhw_req):
    if dhw_kw is None or dhw_req is None:
        return 0.0
    walk = model.simulate_trajectory_with_dhw(
        initial_state=state,
        space_power_schedule=space_kw,
        dhw_power_schedule=dhw_kw,
        weather=weather_series,
        step_hours=step_hours,
        dt_hours=dt,
    )
    dhw_t = np.asarray(walk.dhw[1:], dtype=float)
    n = min(len(dhw_t), len(dhw_req))
    return float(np.sum(np.maximum(0.0, dhw_req[:n] - dhw_t[:n])) * dt)


def _candidate_seeds(x_prod, lo, hi, prices, dt, p_max, seed_rng):
    n = len(lo)
    cap_e = float(np.sum(hi) * dt)
    prod_e = float(np.sum(x_prod) * dt)
    seeds = [("all_off", lo.copy())]
    seeds.append(("all_max", hi.copy()))
    for frac in (0.15, 0.35, 0.60, 0.85):
        s = np.clip(_price_ranked_start(prices, cap_e * frac, p_max, dt), lo, hi)
        seeds.append((f"bb_cap_{frac:.2f}", s))
    for frac in (0.20, 0.50, 0.80):
        s = np.clip(lo + (hi - lo) * frac, lo, hi)
        seeds.append((f"unif_{frac:.2f}", s))
    if prod_e > 1e-6:
        for frac in (0.20, 0.50, 0.95):
            s = np.clip(_price_ranked_start(prices, prod_e * frac, p_max, dt), lo, hi)
            seeds.append((f"bb_prod_{frac:.2f}", s))
    # One seeded random kick from prod
    kick = np.clip(x_prod + seed_rng.normal(0.0, 0.25 * max(p_max, 0.1), n), lo, hi)
    seeds.append(("rand_kick_0", kick))
    # Deduplicate exact duplicates
    seen = set()
    uniq = []
    for name, arr in seeds:
        k = arr.tobytes()
        if k not in seen:
            seen.add(k)
            uniq.append((name, arr))
    return uniq


def eval_cell(cell_id: str, built: dict[str, Any], maxiter: int = 400, maxfun: int = 25000, quick: bool = False) -> dict[str, Any]:
    opt = built["optimizer"]
    model = built["model"]
    params = model.params
    opt_cfg = opt.config
    state = built["state"]
    pr = built["prices"]
    ot, wi, ra, so = built["outdoor"], built["wind"], built["rain"], built["solar"]
    n = len(pr)
    dt = opt_cfg.dt_hours

    si_kw = dict(
        initial_state=state,
        prices=pr,
        outdoor_temps=ot,
        wind_speeds=wi,
        precipitation=ra,
        solar_radiation=so,
        start_time=built["start"],
    )
    if "price_known" in built:
        si_kw["price_known"] = built["price_known"]
    if "pv_surplus" in built:
        si_kw["pv_surplus"] = built["pv_surplus"]

    t0 = time.monotonic()
    res, calls, info = capture_solve(opt, solve_inputs(**si_kw))
    solve_ms = (time.monotonic() - t0) * 1000.0

    matched = match_shipped_call(res, calls, info)
    x_prod = np.asarray(res.power_schedule, dtype=float)
    dpw = np.asarray(res.dhw_power_schedule, dtype=float) if res.dhw_power_schedule else None
    p_min = float(params.min_electrical_power)
    p_max = float(params.max_electrical_power)
    clamp = bool(opt_cfg.clamp_planned_levels)
    engaged = bool(opt_cfg.start_price > 0 or clamp)

    rec: dict[str, Any] = {
        "cell_id": cell_id,
        "plant": built["plant"],
        "topology": "two-zone" if built["two_zone"] else "single-zone",
        "dhw": built["dhw"],
        "horizon_h": built["horizon_h"],
        "n_steps": n,
        "status": res.status,
        "solve_ms": round(solve_ms, 2),
        "n_ms_calls": len(calls),
        "prod_cost_sek": round(float(res.predicted_cost), 6),
        "prod_obj_reported": round(float(res.objective_value), 6),
        "prod_starts": int(res.compressor_starts),
        "prod_energy_kwh": round(float(np.sum(x_prod) * dt), 6),
        "prod_p_min": round(float(np.min(x_prod)) if x_prod.size else 0.0, 6),
        "prod_p_max": round(float(np.max(x_prod)) if x_prod.size else 0.0, 6),
        "valve_hold_adopted": bool(len(res.valve_target_schedule) > 0),
        "clamp": clamp,
        "engaged": engaged,
        "start_price": float(opt_cfg.start_price),
        "buffer_is_store": bool(params.buffer_is_store),
        "two_tank": bool(params.two_tank_modelled),
        "error": None,
    }

    if matched is None or not np.isfinite(res.objective_value):
        rec["error"] = "no_call_or_nonfinite_obj"
        return rec

    hrec = matched["hrec"]
    true_obj = hrec["obj"]
    true_batch = hrec["obj_batch"]
    desc_obj = matched["objective"]
    desc_batch = matched["batch_objective"]
    bounds = matched["bounds"]
    args = matched["args"]
    dhw_arg = args[0] if args else None
    avail = info["final_space_avail"]
    lo = np.array([b[0] for b in bounds], dtype=float)
    hi = np.array([b[1] for b in bounds], dtype=float)
    vt = hrec["valve_targets"]
    step_hours = hrec["horizon"].step_hours
    w_series = WeatherSeries.from_horizon(hrec["horizon"])

    def score_true(x):
        x_a = np.asarray(x, dtype=float)
        if dhw_arg is None:
            return float(true_obj(x_a, None, avail=avail))
        return float(true_obj(x_a, dhw_arg, avail=avail))

    # Sanity-check our captured objective against reported objective_value
    prod_obj_check = score_true(x_prod)
    rec["prod_obj_check"] = round(prod_obj_check, 6)
    rec["obj_match_err"] = round(abs(prod_obj_check - float(res.objective_value)), 6)

    prod_below, prod_above = comfort_violation(
        model, state, x_prod, w_series, dt, hrec["temp_min"], hrec["temp_max"],
        valve_targets=vt, step_hours=step_hours,
    )
    rec["prod_below_kh"] = round(prod_below, 6)
    rec["prod_above_kh"] = round(prod_above, 6)

    # Check whether production hit maxiter / maxfun
    rec["prod_res_nit"] = matched["res_nit"]
    rec["prod_res_nfev"] = matched["res_nfev"]
    rec["prod_res_msg"] = matched["res_message"][:80]
    rec["prod_n_starts"] = len(matched["starts"])
    rec["has_batch"] = matched["has_batch"]

    # Build challengers
    rng = np.random.default_rng(abs(hash(cell_id)) % (2**31))
    seeds = _candidate_seeds(x_prod, lo, hi, hrec["prices"], dt, p_max, rng)
    if quick:
        # Fast screen: always keep all_off, bb_cap_0.35, unif_0.50, and rand_kick_0
        # plus best-scoring unseen seed from vectorized batch eval
        keep = {"all_off", "bb_cap_0.35", "unif_0.50", "rand_kick_0"}
        if matched["has_batch"] and desc_batch is not None:
            mat = np.array([s for _, s in seeds], dtype=float)
            vals = np.asarray(desc_batch(mat, *args), dtype=float)
            best_idx = int(np.argmin(vals))
            keep.add(seeds[best_idx][0])
        seeds = [(nm, s) for nm, s in seeds if nm in keep]

    cands: list[tuple[str, np.ndarray]] = [("all_off_raw", lo.copy())]
    # Also run polish from x_prod (more_iter)
    for nm, s in [("polish_prod", x_prod)] + seeds:
        try:
            r_c = run_lbfgsb_challenger(
                desc_obj, desc_batch if matched["has_batch"] else None,
                s, bounds, args=args, maxiter=maxiter, maxfun=maxfun, eps=1e-8, ftol=1e-6,
            )
            xc = np.clip(np.asarray(r_c.x, dtype=float), lo, hi)
            if clamp:
                xc_proj = _project_if_clamped(True, xc, dhw_arg, p_min, p_max, lo, hi)
                cands.append((nm + "_proj", xc_proj))
                # Also try thresholding sub-floor steps to 0
                floor = runs.floor_kw(p_min)
                xc_zero = np.where(xc < floor, 0.0, xc)
                cands.append((nm + "_zero", np.clip(xc_zero, lo, hi)))
            else:
                cands.append((nm, xc))
        except Exception as exc:
            rec.setdefault("challenger_errors", []).append(f"{nm}:{exc}")

    # Evaluate every candidate on exact true objective and feasibility parity
    best_name = "prod"
    best_obj = prod_obj_check
    best_x = x_prod
    best_below, best_above = prod_below, prod_above
    best_infeasible_cheaper = None

    off_obj = score_true(lo)
    rec["all_off_obj"] = round(off_obj, 6)
    rec["all_off_beats_prod"] = bool(off_obj < prod_obj_check - 1e-4)

    for nm, xc in cands:
        if not np.all(np.isfinite(xc)):
            continue
        if clamp and not runs.realizable(xc if dhw_arg is None else xc + dhw_arg, p_min):
            # Verify space itself against floor when dhw is 0
            bad = (xc > 0.0) & (xc < runs.floor_kw(p_min) - 1e-9) & ((dhw_arg <= 0.0) if dhw_arg is not None else True)
            if np.any(bad):
                continue
        c_obj = score_true(xc)
        if not math.isfinite(c_obj):
            continue
        if c_obj < best_obj - 1e-5:
            cb, ca = comfort_violation(
                model, state, xc, w_series, dt, hrec["temp_min"], hrec["temp_max"],
                valve_targets=vt, step_hours=step_hours,
            )
            if cb <= prod_below + 1e-5 and ca <= prod_above + 1e-5:
                best_obj = c_obj
                best_name = nm
                best_x = xc
                best_below, best_above = cb, ca
            elif best_infeasible_cheaper is None or c_obj < best_infeasible_cheaper[1]:
                best_infeasible_cheaper = (nm, round(c_obj, 6), round(cb, 5), round(ca, 5))

    gap_obj = prod_obj_check - best_obj
    denom = max(abs(prod_obj_check), 1e-9)
    rec["best_challenger"] = best_name
    rec["best_obj"] = round(best_obj, 6)
    rec["gap_obj"] = round(gap_obj, 6)
    rec["gap_pct"] = round(100.0 * gap_obj / denom, 4)
    rec["best_below_kh"] = round(best_below, 6)
    rec["best_above_kh"] = round(best_above, 6)
    rec["best_energy_kwh"] = round(float(np.sum(best_x) * dt), 6)
    rec["best_cost_sek"] = round(float(hrec["paid"](best_x if dhw_arg is None else best_x + dhw_arg)), 6)
    rec["step0_prod"] = round(float(x_prod[0]), 6)
    rec["step0_best"] = round(float(best_x[0]), 6)
    rec["step0_diff_kw"] = round(float(best_x[0] - x_prod[0]), 6)
    if best_infeasible_cheaper is not None:
        rec["infeasible_cheaper"] = best_infeasible_cheaper
    return rec


def grid_specs(include_flat: bool) -> list[tuple[str, tuple]]:
    profs = list(WINTER_PROFILES) + (["flat"] if include_flat else [])
    specs = []
    for p in profs:
        for w in ALL_WEATHERS:
            for t in TOPOLOGIES:
                for d in DHW_MODES:
                    for pl in PLANTS:
                        for h in HORIZONS:
                            cid = f"{p}/{w}/{t}/{d}/{pl}/{h}h"
                            specs.append((cid, (p, w, t, d, pl, h)))
    return sorted(specs, key=lambda x: x[0])


def coord_specs(include_flat: bool) -> list[tuple[str, tuple[str, str]]]:
    profs = list(WINTER_PROFILES) + (["flat"] if include_flat else [])
    names = sorted(coordinator_configs().keys())
    return [(f"coord/{nm}/{p}", (nm, p)) for nm in names for p in profs]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("grid", "flat", "coord", "coord-flat", "all"), default="grid")
    ap.add_argument("--shard", default="0/1", help="i/k zero-indexed shard")
    ap.add_argument("--out", default="")
    ap.add_argument("--quick-48h", action="store_true")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--horizons", default="", help="comma-separated horizons e.g. 6,24")
    ap.add_argument("--maxiter", type=int, default=400)
    ap.add_argument("--maxfun", type=int, default=25000)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--skip-from", default="", help="jsonl of already-measured cells to skip (resume)")
    args = ap.parse_args()

    si, sk = (int(x) for x in args.shard.split("/"))
    h_filter = {int(x) for x in args.horizons.split(",") if x.strip()} if args.horizons else None
    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d0_s2_m4_")) / "results.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    tasks: list[tuple[str, str, Any]] = []
    if args.mode in ("grid", "all"):
        for cid, sp in grid_specs(include_flat=False):
            if h_filter is None or sp[5] in h_filter:
                tasks.append(("grid", cid, sp))
    if args.mode in ("flat", "all"):
        for p in ("flat",):
            for w in ALL_WEATHERS:
                for t in TOPOLOGIES:
                    for d in DHW_MODES:
                        for pl in PLANTS:
                            for h in HORIZONS:
                                if h_filter is None or h in h_filter:
                                    cid = f"{p}/{w}/{t}/{d}/{pl}/{h}h"
                                    tasks.append(("grid", cid, (p, w, t, d, pl, h)))
    if args.mode in ("coord", "all"):
        for cid, sp in coord_specs(include_flat=False):
            tasks.append(("coord", cid, sp))
    if args.mode in ("coord-flat", "all"):
        for nm in sorted(coordinator_configs().keys()):
            cid = f"coord/{nm}/flat"
            tasks.append(("coord", cid, (nm, "flat")))

    # Shard deterministically
    tasks = [t for idx, t in enumerate(tasks) if idx % sk == si]
    if args.skip_from:
        seen = set()
        for pth in args.skip_from.split(","):
            for ln in Path(pth).read_text(encoding="utf-8").splitlines():
                try:
                    seen.add(json.loads(ln)["cell_id"])
                except Exception:
                    pass
        tasks = [t for t in tasks if t[1] not in seen]
    if args.limit > 0:
        tasks = tasks[: args.limit]

    tt = TimingTracker()
    done = 0
    gaps_gt_05 = 0
    gaps_gt_1pct = 0
    max_gap_obj = 0.0
    max_gap_pct = 0.0
    max_gap_cell = "none"
    errors = 0

    with out_path.open("w", encoding="utf-8") as fh:
        for kind, cid, sp in tasks:
            try:
                if kind == "grid":
                    built = build_grid_cell(*sp, settled=True)
                    is_quick = bool(args.quick or (args.quick_48h and sp[5] == 48))
                else:
                    built = build_coordinator_cell(*sp)
                    is_quick = bool(args.quick)
                rec = eval_cell(cid, built, maxiter=args.maxiter, maxfun=args.maxfun, quick=is_quick)
            except Exception as exc:
                rec = {"cell_id": cid, "error": f"exception:{exc}"}
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            done += 1
            if rec.get("error"):
                errors += 1
            else:
                go = float(rec.get("gap_obj", 0.0))
                gp = float(rec.get("gap_pct", 0.0))
                if go > 0.05:
                    gaps_gt_05 += 1
                if gp > 1.0:
                    gaps_gt_1pct += 1
                if go > max_gap_obj:
                    max_gap_obj = go
                    max_gap_pct = gp
                    max_gap_cell = cid
            if done % 25 == 0 or done == len(tasks):
                print(
                    f"[{done}/{len(tasks)}] max_gap_obj={max_gap_obj:.4f} ({max_gap_pct:.2f}%) "
                    f"at {max_gap_cell} errors={errors}",
                    flush=True,
                )

    print(f"RESULT mode={args.mode} count")
    print(f"RESULT shard={args.shard} count")
    print(f"RESULT out_path={out_path} path")
    print(f"RESULT cells_done={done} count")
    print(f"RESULT cells_errors={errors} count")
    print(f"RESULT gaps_gt_0_05_obj={gaps_gt_05} count")
    print(f"RESULT gaps_gt_1pct={gaps_gt_1pct} count")
    print(f"RESULT max_gap_obj={max_gap_obj:.6f} sek_eq")
    print(f"RESULT max_gap_pct={max_gap_pct:.4f} pct")
    print(f"RESULT max_gap_cell={max_gap_cell} cell")
    tt.emit()


if __name__ == "__main__":
    main()

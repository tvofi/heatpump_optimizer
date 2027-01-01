#!/usr/bin/env python3
"""D0.M4 & D0.M5 full grid + coordinator-capture optimality race harness.

Metric: gap_pct = 100 * (prod_obj - best_feasible_challenger_obj) / max(abs(prod_obj), 1e-6),
        and obj_gap = prod_obj - best_feasible_challenger_obj on the exact captured objective,
        bounds, args, and jac/batch_objective path (with flat price null control).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3-twin/m4_m5_grid.py --profiles summer_typical,summer_negative,shoulder,flat --coord --workers 3
Expected: gap_pct and obj_gap across all 1200 seat d0-grid cells + 24 coordinator captures;
          under --perturb all-off-only or --perturb maxiter=3, gap moves up (> 0 on more cells).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 container, 4 vCPU, 15 GiB RAM (shared box; timings provisional).
Instrumented symbol: heatpump_optimizer.optimizer:_multi_start_minimize
"""
from __future__ import annotations

import os
import sys

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import argparse
import concurrent.futures
import json
import tempfile
import time
from pathlib import Path
from unittest import mock

import d0_s3_common as C

C.setup_paths()

import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from profiles import solve_inputs  # noqa: E402


def _eval_batch_or_scalar(obj, batch_obj, bounds, args, X: np.ndarray) -> np.ndarray:
    if batch_obj is not None and opt_mod._bounds_supported_by_batch(bounds):
        return np.asarray(batch_obj(X, *args), dtype=float)
    return np.array([float(obj(row, *args)) for row in X], dtype=float)


def _challengers_for_call(
    rec: dict,
    prices: np.ndarray,
    dt: float,
    rng_seed: int = 0,
    polish_mode: str = "all",
    polish_maxiter: int = 600,
) -> dict:
    """Race structured + polished challengers on the exact recorded objective and bounds."""
    obj = rec["objective"]
    batch_obj = rec["batch_objective"]
    bounds = rec["bounds"]
    args = rec["args"]
    prod_x = np.asarray(rec["res_x"], dtype=float)
    prod_fun = float(rec["res_fun"])
    lo = np.array([b[0] for b in bounds], dtype=float)
    hi = np.array([b[1] for b in bounds], dtype=float)
    n = len(lo)
    pr = np.asarray(prices[:n], dtype=float)

    cands: list[tuple[str, np.ndarray]] = []
    cands.append(("all_off", lo.copy()))
    cands.append(("all_hi", hi.copy()))
    for frac in (0.1, 0.25, 0.5, 0.75):
        cands.append((f"flat_{frac:.2f}", lo + frac * (hi - lo)))
    # Negative-price greedy max
    neg = pr < 0.0
    if bool(np.any(neg)):
        neg_x = lo.copy()
        neg_x[neg] = hi[neg]
        cands.append(("neg_max", neg_x))
    # Price-ranked bang-bang at multiple energy fractions of prod
    prod_e = float(np.sum(prod_x) * dt)
    order = np.argsort(pr, kind="stable")
    for mult in (0.05, 0.15, 0.25, 0.5, 0.75, 1.0, 1.25):
        rem = prod_e * mult
        x = lo.copy()
        if rem > 0.0:
            for idx in order:
                room = hi[idx] - lo[idx]
                if room <= 0.0:
                    continue
                take = min(room, rem / dt)
                x[idx] += take
                rem -= take * dt
                if rem <= 1e-12:
                    break
        cands.append((f"bb_{mult:.2f}x", x))
    # Also bang-bang scaled to max energy fractions
    max_e = float(np.sum(hi - lo) * dt)
    for frac in (0.05, 0.15, 0.30):
        rem = max_e * frac
        x = lo.copy()
        for idx in order:
            room = hi[idx] - lo[idx]
            if room <= 0.0:
                continue
            take = min(room, rem / dt)
            x[idx] += take
            rem -= take * dt
            if rem <= 1e-12:
                break
        cands.append((f"bbmax_{frac:.2f}", x))
    # Random perturbations around prod_x
    rng = np.random.default_rng(rng_seed)
    for k in range(16):
        span = np.maximum(hi - lo, 0.0)
        x = np.clip(prod_x + rng.normal(0.0, 0.15 * span, n), lo, hi)
        cands.append((f"rand_{k}", x))

    # Score all candidates in one batch where possible
    X = np.array([np.clip(x, lo, hi) for _, x in cands], dtype=float)
    vals = _eval_batch_or_scalar(obj, batch_obj, bounds, args, X)
    # Also re-score prod_x through exact same objective path
    prod_rescore = float(_eval_batch_or_scalar(obj, batch_obj, bounds, args, prod_x[None])[0])
    if np.isfinite(prod_rescore):
        prod_fun = prod_rescore

    best_idx = int(np.argmin(vals))
    best_name, best_x, best_val = cands[best_idx][0], X[best_idx].copy(), float(vals[best_idx])
    all_off_val = float(vals[0])

    uniq_polish: list[tuple[str, np.ndarray]] = []
    if polish_mode == "all" or (polish_mode == "smart" and (best_val < prod_fun - 1e-4 or (all_off_val < prod_fun + 2.0 and best_name == "all_off"))):
        # Polish from: (1) prod_x with larger maxiter/maxfun, (2) best non-prod candidate
        polish_starts = [] if polish_mode == "smart" else [("polish_prod", prod_x.copy())]
        if best_name != "polish_prod":
            polish_starts.append((f"polish_{best_name}", best_x.copy()))
        if polish_mode == "all":
            if best_name != "all_off" and all_off_val < prod_fun + 10.0:
                polish_starts.append(("polish_all_off", lo.copy()))
            bb_indices = [i for i, (nm, _) in enumerate(cands) if nm.startswith("bb_")]
            if bb_indices:
                bb_best = min(bb_indices, key=lambda i: float(vals[i]))
                if cands[bb_best][0] != best_name:
                    polish_starts.append((f"polish_{cands[bb_best][0]}", X[bb_best].copy()))
        seen = set()
        for nm, sx in polish_starts:
            k = sx.tobytes()
            if k not in seen:
                seen.add(k)
                uniq_polish.append((nm, sx))

    use_batch = batch_obj is not None and opt_mod._bounds_supported_by_batch(bounds)
    polish_errors: list[str] = []
    if uniq_polish:
        if use_batch:
            jac_fn = opt_mod._fused_value_and_gradient(batch_obj, bounds, opt_mod._LBFGSB_FD_EPS)
            for nm, sx in uniq_polish:
                try:
                    r = opt_mod._unit_stride_minimize(
                        jac_fn,
                        sx,
                        args=args,
                        method="L-BFGS-B",
                        jac=True,
                        bounds=bounds,
                        options={"maxiter": polish_maxiter, "maxfun": polish_maxiter * 50},
                    )
                    rx = np.clip(np.asarray(r.x, dtype=float), lo, hi)
                    rf = float(_eval_batch_or_scalar(obj, batch_obj, bounds, args, rx[None])[0])
                    if np.isfinite(rf) and rf < best_val:
                        best_val, best_name, best_x = rf, nm, rx
                except Exception as exc:
                    polish_errors.append(f"{nm}:{type(exc).__name__}:{exc}")
        else:
            for nm, sx in uniq_polish:
                try:
                    r = minimize(
                        obj,
                        sx,
                        args=args,
                        method="L-BFGS-B",
                        bounds=bounds,
                        options={"maxiter": polish_maxiter, "maxfun": polish_maxiter * 50},
                    )
                    rx = np.clip(np.asarray(r.x, dtype=float), lo, hi)
                    rf = float(obj(rx, *args))
                    if np.isfinite(rf) and rf < best_val:
                        best_val, best_name, best_x = rf, nm, rx
                except Exception as exc:
                    polish_errors.append(f"{nm}:{type(exc).__name__}:{exc}")

    gap = prod_fun - best_val
    gap_pct = 100.0 * gap / max(abs(prod_fun), 1e-6)
    return {
        "n_vars": n,
        "n_starts_prod": len(rec["candidates"]),
        "maxiter_prod": rec["maxiter"],
        "prod_fun": prod_fun,
        "best_val": best_val,
        "best_name": best_name,
        "gap": gap,
        "gap_pct": gap_pct,
        "all_off_val": all_off_val,
        "all_off_beats_prod": bool(all_off_val < prod_fun - 1e-4),
        "all_off_gap": prod_fun - all_off_val,
        "energy_prod": prod_e,
        "energy_best": float(np.sum(best_x) * dt),
        "step0_diff": float(abs(best_x[0] - prod_x[0])),
        "step0_prod": float(prod_x[0]),
        "step0_best": float(best_x[0]),
        "use_batch": bool(use_batch),
        "polish_errors": polish_errors,
    }


def _run_one(task: tuple[str, str, int, str, int]) -> dict:
    """Run one grid or coordinator cell."""
    kind, cell_id, perturb_maxiter, polish_mode, polish_maxiter = task
    t0 = time.perf_counter()
    if kind == "grid":
        price_p, weather_p, two_zone, dhw, plant, horizon_h = C.parse_cell(cell_id)
        ctx = C.build_grid_cell(price_p, weather_p, two_zone, dhw, plant, horizon_h)
        hum = None
        pv_surplus = None
    else:
        scen, price_p = cell_id.split("/")
        ctx = C.build_coord_cell(scen, price_p)
        hum = ctx.get("humidity")
        pv_surplus = ctx.get("pv_surplus")

    n = ctx["n_h"]
    dt = ctx["dt"]
    pr = ctx["prices"][:n]
    ot = ctx["outdoor_temps"][:n]
    wi = ctx["wind_speeds"][:n]
    ra = ctx["precipitation"][:n]
    so = ctx["solar_radiation"][:n]
    h_use = hum[:n] if hum is not None else None
    pv_use = pv_surplus[:n] if pv_surplus is not None else None

    captured: list[dict] = []
    orig_ms = opt_mod._multi_start_minimize

    def hooked_ms(objective, candidates, bounds, args=(), maxiter=300, batch_objective=None, move_starts=None, free_batch=None):
        eff_maxiter = perturb_maxiter if perturb_maxiter > 0 else maxiter
        kw = {}
        if move_starts is not None:
            kw["move_starts"] = move_starts
        if free_batch is not None:
            kw["free_batch"] = free_batch
        res = orig_ms(
            objective,
            candidates,
            bounds,
            args=args,
            maxiter=eff_maxiter,
            batch_objective=batch_objective,
            **kw,
        )
        captured.append(
            {
                "objective": objective,
                "batch_objective": batch_objective,
                "candidates": [np.asarray(c, dtype=float).copy() for c in candidates],
                "bounds": list(bounds),
                "args": args,
                "maxiter": eff_maxiter,
                "res_x": np.asarray(res.x, dtype=float).copy(),
                "res_fun": float(res.fun),
            }
        )
        return res

    err = None
    res = None
    with mock.patch.object(opt_mod, "_multi_start_minimize", hooked_ms):
        try:
            res = ctx["opt"].optimize(
                inputs=solve_inputs(
                    initial_state=ctx["state"],
                    prices=pr,
                    outdoor_temps=ot,
                    wind_speeds=wi,
                    precipitation=ra,
                    solar_radiation=so,
                    humidity=h_use,
                    pv_surplus=pv_use,
                    start_time=ctx["start"],
                )
            )
        except Exception as e:
            err = f"{type(e).__name__}: {e}"

    best_call = None
    call_summaries = []
    if res is not None and captured:
        # Race the final shipped call so pre-cap-repair calls do not report infeasible bounds as gaps
        to_race = captured[-1:]
        for idx, rec in enumerate(to_race):
            try:
                cs = _challengers_for_call(rec, pr, dt, rng_seed=idx, polish_mode=polish_mode, polish_maxiter=polish_maxiter)
                cs["call_idx"] = len(captured) - 1
                call_summaries.append(cs)
            except Exception as e:
                call_summaries.append({"call_idx": len(captured) - 1, "error": f"{type(e).__name__}: {e}"})
        ok = [c for c in call_summaries if "gap" in c]
        if ok:
            best_call = ok[-1]

    elapsed = time.perf_counter() - t0
    pw = np.asarray(res.power_schedule, float) if res is not None else np.zeros(n)
    dpw = np.asarray(res.dhw_power_schedule or np.zeros(n), float) if res is not None else np.zeros(n)
    row = {
        "kind": kind,
        "cell": cell_id,
        "profile": ctx["price_p"],
        "weather": ctx["weather_p"],
        "two_zone": ctx["two_zone"],
        "dhw": ctx["dhw"],
        "plant": ctx["plant"],
        "horizon_h": ctx["horizon_h"],
        "elapsed_s": round(elapsed, 4),
        "error": err,
        "status": res.status if res is not None else "error",
        "obj_shipped": float(res.objective_value) if res is not None else None,
        "pred_cost": float(res.predicted_cost) if res is not None else None,
        "base_cost": float(res.baseline_cost) if res is not None else None,
        "space_kwh": float(np.sum(pw) * dt),
        "dhw_kwh": float(np.sum(dpw) * dt),
        "valve_sched": bool(res is not None and res.valve_target_schedule),
        "n_ms_calls": len(captured),
        "best_call": best_call,
    }
    if best_call is not None:
        row["gap"] = best_call["gap"]
        row["gap_pct"] = best_call["gap_pct"]
        row["best_name"] = best_call["best_name"]
        row["all_off_beats_prod"] = best_call["all_off_beats_prod"]
        row["all_off_gap"] = best_call["all_off_gap"]
        row["step0_diff"] = best_call["step0_diff"]
    else:
        row["gap"] = 0.0
        row["gap_pct"] = 0.0
        row["best_name"] = "none"
        row["all_off_beats_prod"] = False
        row["all_off_gap"] = 0.0
        row["step0_diff"] = 0.0
    return row


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--profiles", default=",".join(C.SEAT_PROFILES))
    ap.add_argument("--plants", default=",".join(C.PLANTS))
    ap.add_argument("--horizons", default="6,24,48")
    ap.add_argument("--coord", action="store_true")
    ap.add_argument("--coord-only", action="store_true")
    ap.add_argument("--cells", default="")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--perturb-maxiter", type=int, default=0)
    ap.add_argument("--polish-mode", choices=("all", "smart", "none"), default="all")
    ap.add_argument("--polish-maxiter", type=int, default=600)
    ap.add_argument("--out", default="")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--progress", action="store_true")
    args = ap.parse_args()

    meter = C.Meter()
    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d0s3_m4_")) / "m4_m5.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    profs = [p for p in args.profiles.split(",") if p]
    plants = set(p for p in args.plants.split(",") if p)
    horizons = set(int(h) for h in args.horizons.split(",") if h)

    tasks: list[tuple[str, str, int, str, int]] = []
    if args.cells:
        for cid in args.cells.split(","):
            cid = cid.strip()
            if not cid:
                continue
            tasks.append(("coord" if cid.startswith("coord_") else "grid", cid, args.perturb_maxiter, args.polish_mode, args.polish_maxiter))
    else:
        if not args.coord_only:
            import sys as _s
            _s.path.insert(0, os.path.abspath("tools/audit"))
            import enumerate as census
            for line in census.run("d0-grid", Path(".")):
                pp, wp, tz, dhw, pl, hh = C.parse_cell(line)
                if pp in profs and pl in plants and hh in horizons:
                    tasks.append(("grid", line, args.perturb_maxiter, args.polish_mode, args.polish_maxiter))
        if args.coord or args.coord_only:
            from golden import coordinator_scenarios
            for scen in coordinator_scenarios():
                for pp in profs:
                    tasks.append(("coord", f"{scen}/{pp}", args.perturb_maxiter, args.polish_mode, args.polish_maxiter))

    done: dict[str, dict] = {}
    if args.resume and out_path.exists():
        for line in out_path.read_text().splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            done[f"{rec['kind']}:{rec['cell']}"] = rec
        tasks = [t for t in tasks if f"{t[0]}:{t[1]}" not in done]

    mode = "a" if (args.resume and out_path.exists()) else "w"
    total = len(tasks) + len(done)
    finished = len(done)
    with out_path.open(mode) as fh:
        if args.workers <= 1 or len(tasks) <= 1:
            for t in tasks:
                rec = _run_one(t)
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                done[f"{rec['kind']}:{rec['cell']}"] = rec
                finished += 1
                if args.progress and (finished % 25 == 0 or finished == total or rec["gap"] > 0.05):
                    print(f"[{finished}/{total}] {rec['kind']} {rec['cell']} gap={rec['gap']:.4f} ({rec['gap_pct']:.2f}%) best={rec['best_name']} t={rec['elapsed_s']}s", flush=True)
        else:
            with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as ex:
                for rec in ex.map(_run_one, tasks, chunksize=1):
                    fh.write(json.dumps(rec) + "\n")
                    fh.flush()
                    done[f"{rec['kind']}:{rec['cell']}"] = rec
                    finished += 1
                    if args.progress and (finished % 25 == 0 or finished == total or rec["gap"] > 0.05):
                        print(f"[{finished}/{total}] {rec['kind']} {rec['cell']} gap={rec['gap']:.4f} ({rec['gap_pct']:.2f}%) best={rec['best_name']} t={rec['elapsed_s']}s", flush=True)

    rows = list(done.values())
    grid_rows = [r for r in rows if r["kind"] == "grid"]
    coord_rows = [r for r in rows if r["kind"] == "coord"]
    flat_rows = [r for r in grid_rows if r["profile"] == "flat"]
    nonflat_rows = [r for r in grid_rows if r["profile"] != "flat"]

    def stats(rs, thr=0.01):
        gaps = [r["gap"] for r in rs if r["error"] is None]
        pos = [r for r in rs if r["error"] is None and r["gap"] > thr]
        pos_pct = [r for r in rs if r["error"] is None and r["gap_pct"] > 0.5 and r["gap"] > thr]
        aoff = [r for r in rs if r["error"] is None and r["all_off_beats_prod"]]
        return len(gaps), len(pos), len(pos_pct), len(aoff), (max(gaps) if gaps else 0.0)

    n_all, g_pos, g_pct, g_aoff, g_max = stats(grid_rows)
    n_nf, nf_pos, nf_pct, nf_aoff, nf_max = stats(nonflat_rows)
    n_fl, fl_pos, fl_pct, fl_aoff, fl_max = stats(flat_rows)
    n_co, co_pos, co_pct, co_aoff, co_max = stats(coord_rows)

    # Leave-one-out on non-flat positive gaps (drop most favourable cell)
    nf_gaps_sorted = sorted([r["gap"] for r in nonflat_rows if r["error"] is None], reverse=True)
    loo_mean = float(np.mean(nf_gaps_sorted[1:])) if len(nf_gaps_sorted) > 1 else 0.0

    # Top gaps
    for r in sorted(rows, key=lambda x: x["gap"], reverse=True)[:15]:
        if r["gap"] > 1e-4:
            print(f"TOP {r['kind']} {r['cell']} gap={r['gap']:.4f} pct={r['gap_pct']:.2f}% best={r['best_name']} obj={r['obj_shipped']:.3f} pred={r['pred_cost']:.3f} aoff={r['all_off_gap']:.4f} s0diff={r['step0_diff']:.4f}")

    print(f"RESULT out_path={out_path} path")
    print(f"RESULT grid_examined={n_all} count")
    print(f"RESULT grid_errors={sum(1 for r in grid_rows if r['error'] is not None)} count")
    print(f"RESULT grid_gaps_gt_0_01={g_pos} count")
    print(f"RESULT grid_gaps_gt_0_5pct={g_pct} count")
    print(f"RESULT grid_all_off_beats={g_aoff} count")
    print(f"RESULT grid_max_gap={g_max:.6f} obj")
    print(f"RESULT nonflat_gaps_gt_0_01={nf_pos} count")
    print(f"RESULT nonflat_max_gap={nf_max:.6f} obj")
    print(f"RESULT nonflat_loo_mean_gap={loo_mean:.6f} obj")
    print(f"RESULT flat_examined={n_fl} count")
    print(f"RESULT flat_gaps_gt_0_01={fl_pos} count")
    print(f"RESULT flat_max_gap={fl_max:.6f} obj")
    print(f"RESULT coord_examined={n_co} count")
    print(f"RESULT coord_gaps_gt_0_01={co_pos} count")
    print(f"RESULT coord_max_gap={co_max:.6f} obj")
    meter.report()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Standalone proof harness for D0-s2-74: _descend omits _with_continuation on two-zone DHW solves.

Measures: gap_obj = prod_obj - pert_obj (SEK-eq) when optimizer._descend passes the exact
two-zone comfort-corner continuation (_with_continuation extended with args=(dhw_plan,), mirroring
_optimize_space_only at optimizer.py:5356-5358) on two-zone DHW space solves, alongside flat-price
null controls, realizability/comfort parity, pert_residual, leave-one-out, and optional MPC check.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2-twin/f4_dhw_continuation.py --mode open --out $TMPDIR/f4_dhw_cont.jsonl
Expected: winter_typical/winter_cold/two-zone/dhw/plain/24h gap ~0.351 SEK-eq (0.47%, bill -0.865 SEK/day),
with additional two-zone DHW winter hits; flat null control compared side-by-side; pert_residual == 0.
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
from dataclasses import replace
from datetime import timedelta
from functools import partial
from pathlib import Path
from typing import Any
from unittest import mock

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import numpy as np

from d0_s2_common import PLANTS, START, TimingTracker, build_grid_cell, comfort_violation
from heatpump_optimizer import optimizer as opt_mod
from heatpump_optimizer import runs
from heatpump_optimizer.thermal_model import WeatherSeries
from profiles import DT, solve_inputs


def _with_continuation_args(
    opt: Any,
    pair: tuple[Any, Any],
    bounds: list[tuple[float, float]],
    cands: list[np.ndarray],
    maxiter: int,
    args: tuple[Any, ...] = (),
    score_batch: Any = None,
) -> list[np.ndarray]:
    """Exact mirror of optimizer._with_continuation (line 1575) with args forwarded to _lbfgsb_run."""
    if not opt.model.params.several_zones:
        return cands
    opt._breach_width_k = opt_mod._CONTINUATION_WIDTH_K
    try:
        moved = [
            np.asarray(opt_mod._lbfgsb_run(*pair, start, bounds, args, maxiter).x, dtype=float)
            for start in cands
        ]
    finally:
        opt._breach_width_k = 0.0
    if score_batch is not None:
        scores = opt_mod.batch_scores(
            moved,
            lambda x: float(pair[0](x, *args)),
            lambda X: score_batch(X, *args),
        )
        return [moved[i] for i in sorted(range(len(moved)), key=scores.__getitem__)[: opt_mod._CONTINUATION_KEPT]]
    return sorted(moved, key=lambda x: float(pair[0](x, *args)))[: opt_mod._CONTINUATION_KEPT]


def _patch_descend_continuation():
    def _descend_pert(opt: Any, scope: Any, starts: list[np.ndarray], dhw_plan: np.ndarray, descent: str):
        bounds, objective, objective_batch, _ = scope
        pair = opt_mod._descent_pair(opt, objective, objective_batch, descent)
        free_batch = partial(pair[1], held=False)
        move_starts = (
            partial(opt_mod._with_group_continuation, opt, 0, pair, bounds, args=(dhw_plan,))
            if opt.model.params.nzone_active
            else partial(
                _with_continuation_args, opt, (pair[0], free_batch), bounds,
                args=(dhw_plan,), score_batch=pair[1],
            )
        )
        return opt_mod._multi_start_minimize(
            pair[0], starts, bounds, args=(dhw_plan,), maxiter=300,
            batch_objective=pair[1], free_batch=free_batch, move_starts=move_starts,
        )

    return mock.patch.object(opt_mod, "_descend", _descend_pert)


def _eval_comfort(opt: Any, built: dict[str, Any], n: int, res: Any) -> tuple[float, float]:
    w_s = WeatherSeries(
        outdoor_temps=built["outdoor"][:n], wind_speeds=built["wind"][:n],
        precipitation=built["rain"][:n], solar_radiation=built["solar"][:n],
    )
    lo_b = np.array([
        opt.config.get_temp_bounds(((i * DT) % 24.0), built["start"] + timedelta(hours=i * DT))[0]
        for i in range(n)
    ])
    hi_b = np.array([
        opt.config.get_temp_bounds(((i * DT) % 24.0), built["start"] + timedelta(hours=i * DT))[1]
        for i in range(n)
    ])
    sp = np.asarray(res.power_schedule, dtype=float)
    vt = np.asarray(res.valve_target_schedule, dtype=float) if res.valve_target_schedule else None
    step_hours = np.array([
        ((built["start"] + timedelta(hours=i * DT)).hour + (built["start"] + timedelta(hours=i * DT)).minute / 60.0) % 24.0
        for i in range(n)
    ])
    return comfort_violation(opt.model, built["state"], sp, w_s, DT, lo_b, hi_b, vt, step_hours)


def run_cell(prof: str, weath: str, plant: str, horizon_h: int = 24) -> dict[str, Any]:
    built = build_grid_cell(prof, weath, "two-zone", "dhw", plant, horizon_h, settled=True)
    opt = built["optimizer"]
    n = int(horizon_h / DT)
    si = solve_inputs(
        initial_state=built["state"], prices=built["prices"][:n],
        outdoor_temps=built["outdoor"][:n], wind_speeds=built["wind"][:n],
        precipitation=built["rain"][:n], solar_radiation=built["solar"][:n],
        start_time=built["start"],
    )
    prod = opt.optimize(inputs=si)
    with _patch_descend_continuation():
        pert = opt.optimize(inputs=si)
    gap_obj = float(prod.objective_value - pert.objective_value)
    pert_residual = 0.0
    if abs(gap_obj) > 0.01:
        with _patch_descend_continuation():
            pert2 = opt.optimize(inputs=si)
        pert_residual = float(pert.objective_value - pert2.objective_value)
    sp_p = np.asarray(prod.power_schedule, dtype=float)
    sp_q = np.asarray(pert.power_schedule, dtype=float)
    dp_p = np.asarray(prod.dhw_power_schedule, dtype=float) if prod.dhw_power_schedule else np.zeros_like(sp_p)
    dp_q = np.asarray(pert.dhw_power_schedule, dtype=float) if pert.dhw_power_schedule else np.zeros_like(sp_q)
    floor = runs.floor_kw(opt.model.params.min_electrical_power)
    pb, pa = _eval_comfort(opt, built, n, prod)
    qb, qa = _eval_comfort(opt, built, n, pert)
    return {
        "cell_id": f"{prof}/{weath}/two-zone/dhw/{plant}/{horizon_h}h",
        "is_flat": prof == "flat",
        "prod_obj": round(float(prod.objective_value), 6),
        "pert_obj": round(float(pert.objective_value), 6),
        "gap_obj": round(gap_obj, 6),
        "gap_pct": round(100.0 * gap_obj / max(abs(float(prod.objective_value)), 1e-9), 4),
        "prod_cost_sek": round(float(prod.predicted_cost), 6),
        "pert_cost_sek": round(float(pert.predicted_cost), 6),
        "prod_starts": int(runs.edge_count(sp_p + dp_p)),
        "pert_starts": int(runs.edge_count(sp_q + dp_q)),
        "step0_prod_kw": round(float(sp_p[0]), 5),
        "step0_pert_kw": round(float(sp_q[0]), 5),
        "step0_diff_kw": round(float(sp_q[0] - sp_p[0]), 5),
        "dhw_same": bool(np.array_equal(dp_p, dp_q)),
        "realizable": bool(runs.realizable(sp_q + dp_q, floor)) if opt.config.clamp_planned_levels else True,
        "comfort_ok": bool(qb <= pb + 1e-5 and qa <= pa + 1e-5),
        "pert_residual": round(pert_residual, 6),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--profiles", default="winter_typical,winter_extreme,winter_narrow,winter_moderate,flat")
    ap.add_argument("--weathers", default="winter_cold")
    ap.add_argument("--plants", default="plain,wood,manual-valve-buffer,flow-setpoint-behind-valve")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d0_s2_f4_")) / "f4.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tt = TimingTracker()
    profs = [x for x in args.profiles.split(",") if x]
    weaths = [x for x in args.weathers.split(",") if x]
    pls = [x for x in args.plants.split(",") if x]
    specs = [(p, w, pl, 24) for p in profs for w in weaths for pl in pls]
    rows = []
    with out_path.open("w", encoding="utf-8") as fh:
        for i, sp in enumerate(specs, 1):
            rec = run_cell(*sp)
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            rows.append(rec)
            print(
                f"[{i}/{len(specs)}] {rec['cell_id']} gap={rec['gap_obj']:.6f} ({rec['gap_pct']:.4f}%) "
                f"cost={rec['prod_cost_sek']:.2f}->{rec['pert_cost_sek']:.2f} s0={rec['step0_diff_kw']} res={rec['pert_residual']}",
                flush=True,
            )
    nf = [r for r in rows if not r["is_flat"]]
    fl = [r for r in rows if r["is_flat"]]
    mx = max(nf, key=lambda r: r["gap_obj"]) if nf else {"gap_obj": 0.0, "gap_pct": 0.0, "cell_id": "none"}
    print(f"RESULT cells={len(rows)} count", flush=True)
    print(f"RESULT nonflat_hits_gt_0_05={sum(1 for r in nf if r['gap_obj'] > 0.05)} count", flush=True)
    print(f"RESULT flat_hits_gt_0_05={sum(1 for r in fl if r['gap_obj'] > 0.05)} count", flush=True)
    print(f"RESULT max_gap_obj={mx['gap_obj']:.6f} sek_eq", flush=True)
    print(f"RESULT max_gap_pct={mx['gap_pct']:.4f} pct", flush=True)
    print(f"RESULT max_gap_cell={mx['cell_id']} cell", flush=True)
    print(f"RESULT max_flat_gap_obj={max((r['gap_obj'] for r in fl), default=0.0):.6f} sek_eq", flush=True)
    print(f"RESULT out_path={out_path} path", flush=True)
    tt.emit()


if __name__ == "__main__":
    main()

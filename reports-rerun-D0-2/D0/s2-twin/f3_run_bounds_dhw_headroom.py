"""Standalone proof harness for D0-s2-73: _run_bounds ignores concurrent DHW draw inside _resolved_runs.

Measures: gap_obj = prod_obj - pert_obj (SEK-eq) when _resolved_runs frees space[i] across
[lo[i], hi[i]] on steps where DHW (other[i] > 0) already runs the compressor above the floor
(so varying space[i] in [0, p_max - other[i]] creates zero starts and violates no floor).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2-twin/f3_run_bounds_dhw_headroom.py --out $TMPDIR/f3_dhw_rb.jsonl
Expected: winter_narrow/winter_cold/single-zone/dhw/flow-setpoint-behind-valve/24h gap ~0.085 SEK-eq
with step-0 space power moving from 0.0 kW to ~1.541 kW alongside 4.459 kW DHW; flat null control
checked alongside; pert_residual == 0 under the _resolved_runs hook.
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
from pathlib import Path
from typing import Any
from unittest import mock

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import numpy as np

from d0_s2_common import TimingTracker, build_grid_cell, comfort_violation
from heatpump_optimizer import optimizer as opt_mod
from heatpump_optimizer import runs
from heatpump_optimizer.thermal_model import WeatherSeries
from profiles import DT, solve_inputs


def _run_bounds_with_dhw(
    plan: np.ndarray,
    lo: np.ndarray,
    hi: np.ndarray,
    other: np.ndarray,
    floor: float,
) -> list[tuple[float, float]]:
    """Like optimizer._run_bounds, but leaves steps with other >= floor - 1e-9 free across [lo, hi]."""
    base = opt_mod._run_bounds(plan, lo, hi, floor)
    out = []
    for i, b in enumerate(base):
        if other[i] >= floor - 1e-9 and hi[i] > lo[i]:
            out.append((float(lo[i]), float(hi[i])))
        else:
            out.append(b)
    return out


def _eval_comfort(opt: Any, built: dict[str, Any], n: int, res: Any) -> tuple[float, float]:
    w_s = WeatherSeries(
        outdoor_temps=built["outdoor"][:n],
        wind_speeds=built["wind"][:n],
        precipitation=built["rain"][:n],
        solar_radiation=built["solar"][:n],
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
    step_hours = np.array([((built["start"] + timedelta(hours=i * DT)).hour + (built["start"] + timedelta(hours=i * DT)).minute / 60.0) % 24.0 for i in range(n)])
    return comfort_violation(opt.model, built["state"], sp, w_s, DT, lo_b, hi_b, vt, step_hours)


def _patch_resolved_runs():
    orig_rr = opt_mod._resolved_runs

    def _pert_rr(opt: Any, dhw: np.ndarray | None, maxiter: int, scoped: list[tuple[np.ndarray, Any]]):
        if dhw is None:
            return orig_rr(opt, dhw, maxiter, scoped)
        floor = runs.floor_kw(opt.model.params.min_electrical_power)
        args = (dhw,)
        found = []
        for plan, scope in scoped:
            lo, hi, other, _ = opt_mod._stage_box(opt, scope[0], dhw)
            box = _run_bounds_with_dhw(plan, lo, hi, other, floor)
            memo = dict[bytes, Any]()
            if not any(b[0] < b[1] for b in box):
                continue
            run = opt_mod._lbfgsb_run(scope[1], scope[2], plan, box, args, maxiter, memo)
            found.append((float(scope[1](np.asarray(run.x, dtype=float), *args)), run, box, scope, memo))
        if not found:
            return None
        _, run, box, scope, memo = min(found, key=lambda c: c[0])
        x = np.asarray(opt_mod._lbfgsb_restart(run, scope[1], box, args, maxiter, scope[2], memo).x, dtype=float)
        return float(scope[1](x, *args)), x, scope

    return mock.patch.object(opt_mod, "_resolved_runs", _pert_rr)


def run_cell(prof: str, weath: str, topo: str, plant: str, horizon_h: int, cc: float | None = None) -> dict[str, Any]:
    built = build_grid_cell(prof, weath, topo, "dhw", plant, horizon_h, settled=True)
    opt = built["optimizer"]
    if cc is not None:
        opt.config = replace(opt.config, cycling_cost=float(cc))
    n = int(horizon_h / DT)
    si = solve_inputs(
        initial_state=built["state"], prices=built["prices"][:n],
        outdoor_temps=built["outdoor"][:n], wind_speeds=built["wind"][:n],
        precipitation=built["rain"][:n], solar_radiation=built["solar"][:n],
        start_time=built["start"],
    )
    prod = opt.optimize(inputs=si)
    with _patch_resolved_runs():
        pert = opt.optimize(inputs=si)
    gap_obj = float(prod.objective_value - pert.objective_value)
    pert_residual = 0.0
    if gap_obj > 0.01:
        with _patch_resolved_runs():
            pert2 = opt.optimize(inputs=si)
        pert_residual = float(pert.objective_value - pert2.objective_value)
    sp_p = np.asarray(prod.power_schedule, dtype=float)
    sp_q = np.asarray(pert.power_schedule, dtype=float)
    dp_p = np.asarray(prod.dhw_power_schedule, dtype=float) if prod.dhw_power_schedule else np.zeros_like(sp_p)
    dp_q = np.asarray(pert.dhw_power_schedule, dtype=float) if pert.dhw_power_schedule else np.zeros_like(sp_q)
    floor = runs.floor_kw(opt.model.params.min_electrical_power)
    pb, pa = _eval_comfort(opt, built, n, prod)
    qb, qa = _eval_comfort(opt, built, n, pert)
    tag = f":cc{cc}" if cc is not None else ""
    return {
        "cell_id": f"{prof}/{weath}/{topo}/dhw/{plant}/{horizon_h}h{tag}",
        "is_flat": prof == "flat",
        "engaged": bool(opt_mod._engaged(opt)),
        "prod_obj": round(float(prod.objective_value), 6),
        "pert_obj": round(float(pert.objective_value), 6),
        "gap_obj": round(gap_obj, 6),
        "gap_pct": round(100.0 * gap_obj / max(abs(float(prod.objective_value)), 1e-9), 4),
        "prod_starts": int(runs.edge_count(sp_p + dp_p)),
        "pert_starts": int(runs.edge_count(sp_q + dp_q)),
        "step0_prod_kw": round(float(sp_p[0]), 5),
        "step0_pert_kw": round(float(sp_q[0]), 5),
        "step0_diff_kw": round(float(sp_q[0] - sp_p[0]), 5),
        "dhw_steps": int(np.sum(dp_p > 0.0)),
        "dhw_same": bool(np.array_equal(dp_p, dp_q)),
        "realizable": bool(runs.realizable(sp_q + dp_q, floor)),
        "comfort_ok": bool(qb <= pb + 1e-5 and qa <= pa + 1e-5),
        "pert_residual": round(pert_residual, 6),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="")
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d0_s2_f3_")) / "f3.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tt = TimingTracker()
    if args.quick:
        specs = [
            ("winter_narrow", "winter_cold", "single-zone", "flow-setpoint-behind-valve", 24, None),
            ("flat", "winter_cold", "single-zone", "flow-setpoint-behind-valve", 24, None),
        ]
    else:
        specs = []
        for prof in ("winter_typical", "winter_extreme", "winter_narrow", "winter_moderate", "flat"):
            for weath in ("winter_cold", "winter_mild", "shoulder"):
                for topo in ("single-zone", "two-zone"):
                    specs.append((prof, weath, topo, "flow-setpoint-behind-valve", 24, None))
    rows = []
    with out_path.open("w", encoding="utf-8") as fh:
        for i, sp in enumerate(specs, 1):
            rec = run_cell(*sp)
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            rows.append(rec)
            if rec["gap_obj"] > 0.005 or rec["is_flat"] or i % 10 == 0 or i == len(specs):
                print(
                    f"[{i}/{len(specs)}] {rec['cell_id']} gap={rec['gap_obj']:.6f} ({rec['gap_pct']:.4f}%) "
                    f"s0={rec['step0_diff_kw']} starts={rec['prod_starts']}->{rec['pert_starts']} res={rec['pert_residual']}",
                    flush=True,
                )
    nf = [r for r in rows if not r["is_flat"]]
    fl = [r for r in rows if r["is_flat"]]
    mx = max(nf, key=lambda r: r["gap_obj"]) if nf else {"gap_obj": 0.0, "gap_pct": 0.0, "cell_id": "none"}
    print(f"RESULT cells={len(rows)} count", flush=True)
    print(f"RESULT nonflat_hits_gt_0_01={sum(1 for r in nf if r['gap_obj'] > 0.01)} count", flush=True)
    print(f"RESULT flat_hits_gt_0_01={sum(1 for r in fl if r['gap_obj'] > 0.01)} count", flush=True)
    print(f"RESULT max_gap_obj={mx['gap_obj']:.6f} sek_eq", flush=True)
    print(f"RESULT max_gap_pct={mx['gap_pct']:.4f} pct", flush=True)
    print(f"RESULT max_gap_cell={mx['cell_id']} cell", flush=True)
    print(f"RESULT max_flat_gap_obj={max((r['gap_obj'] for r in fl), default=0.0):.6f} sek_eq", flush=True)
    print(f"RESULT out_path={out_path} path", flush=True)
    tt.emit()


if __name__ == "__main__":
    main()

"""Closed-loop 24h MPC harness for D0-s2-74: _descend omits _with_continuation on two-zone DHW solves.

Measures: gap_jr = prod_jr - pert_jr (SEK-eq on the realised 24h production objective with executed
space, DHW, and valve_targets attributed) when optimizer._descend forwards args=(dhw_plan,) through
_with_continuation on two-zone DHW solves, alongside flat-price null controls.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2-twin/f4_dhw_cont_mpc.py --out $TMPDIR/f4_mpc.jsonl
Expected: non-flat winter_cold two-zone DHW cells run alongside flat/winter_cold null controls at 120m (or 30m) cadence; tolerance +/-0.05 SEK-eq.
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

from d0_s2_common import START, TimingTracker, build_grid_cell
from f4_dhw_continuation import _patch_descend_continuation
from heatpump_optimizer import optimizer as opt_mod, runs
from m6_mpc_masking import _step_plant
from profiles import DT, solve_inputs


def run_mpc_case(
    prof: str,
    weath: str,
    plant: str,
    horizon_h: int = 24,
    replan_steps: int = 8,
    days: int = 1,
) -> dict[str, Any]:
    """Run 24h closed-loop MPC (prod vs _descend continuation perturbation) with DHW & valve_targets."""
    total_steps = int(days * 24 / DT)
    horizon_steps = int(horizon_h / DT)
    built = build_grid_cell(prof, weath, "two-zone", "dhw", plant, horizon_h, settled=True, extra_steps=total_steps + 4)
    opt_cfg = built["opt_cfg"]
    model = built["model"]
    pr, ot, wi, ra, so = built["prices"], built["outdoor"], built["wind"], built["rain"], built["solar"]

    def run_arm(use_pert: bool) -> dict[str, Any]:
        opt = opt_mod.HeatPumpOptimizer(model, opt_cfg)
        state = built["state"]
        start_state = state
        exec_sp = np.zeros(total_steps)
        exec_dw = np.zeros(total_steps)
        exec_vt = np.full(total_steps, np.nan)
        replans = 0
        below_kh = 0.0
        above_kh = 0.0
        active_sp = active_dw = active_vt = None
        for step in range(total_steps):
            now = START + timedelta(hours=step * DT)
            if step % replan_steps == 0:
                replans += 1
                si = solve_inputs(
                    initial_state=state,
                    prices=pr[step : step + horizon_steps],
                    outdoor_temps=ot[step : step + horizon_steps],
                    wind_speeds=wi[step : step + horizon_steps],
                    precipitation=ra[step : step + horizon_steps],
                    solar_radiation=so[step : step + horizon_steps],
                    start_time=now,
                )
                if use_pert:
                    with _patch_descend_continuation():
                        plan = opt.optimize(inputs=si)
                else:
                    plan = opt.optimize(inputs=si)
                active_sp = np.asarray(plan.power_schedule, dtype=float)
                active_dw = np.asarray(plan.dhw_power_schedule, dtype=float) if plan.dhw_power_schedule else np.zeros(horizon_steps)
                active_vt = np.asarray(plan.valve_target_schedule, dtype=float) if plan.valve_target_schedule else None
                opt._prev_shipped_plan = active_sp.copy()
            off = step % replan_steps
            sp_k = float(active_sp[off])
            dw_k = float(active_dw[off]) if off < len(active_dw) else 0.0
            vt_k = float(active_vt[off]) if (active_vt is not None and off < len(active_vt)) else None
            exec_sp[step] = sp_k
            exec_dw[step] = dw_k
            if vt_k is not None:
                exec_vt[step] = vt_k
            hour = (now.hour + now.minute / 60.0) % 24.0
            state = _step_plant(model, state, sp_k, dw_k, float(ot[step]), float(wi[step]), float(ra[step]), float(so[step]), DT, vt_k, hour)
            room = min(state.upper_floor_temperature, state.lower_floor_temperature) if model.params.two_zone_enabled else state.room_temperature
            warm = max(state.upper_floor_temperature, state.lower_floor_temperature) if model.params.two_zone_enabled else state.room_temperature
            lo_t, hi_t = opt.config.get_temp_bounds(hour, now)
            below_kh += max(0.0, lo_t - room) * DT
            above_kh += max(0.0, warm - hi_t) * DT

        cost = float(np.sum(pr[:total_steps] * (exec_sp + exec_dw) * DT))
        energy = float(np.sum(exec_sp + exec_dw) * DT)
        starts = runs.edge_count(exec_sp + exec_dw)
        default_vt = float(model.params.mixing_valve_target or model.params.comfort_ceiling)
        vt_filled = np.where(np.isfinite(exec_vt), exec_vt, default_vt) if np.any(np.isfinite(exec_vt)) else None
        score_opt = opt_mod.HeatPumpOptimizer(model, replace(opt_cfg, horizon_hours=float(days * 24)))

        class _Stop(Exception):
            pass

        box: dict[str, Any] = {}
        orig_objs = score_opt._solve_objectives

        def grab(h: Any) -> Any:
            box["h"] = h
            return orig_objs(h)

        with mock.patch.object(score_opt, "_solve_objectives", grab), mock.patch.object(
            opt_mod, "_multi_start_minimize", mock.Mock(side_effect=_Stop())
        ):
            try:
                score_opt.optimize(
                    inputs=solve_inputs(
                        initial_state=start_state,
                        prices=pr[:total_steps],
                        outdoor_temps=ot[:total_steps],
                        wind_speeds=wi[:total_steps],
                        precipitation=ra[:total_steps],
                        solar_radiation=so[:total_steps],
                        start_time=START,
                    )
                )
            except _Stop:
                pass
        h_vt = replace(box["h"], valve_targets=vt_filled)
        _, obj_vt, _, _ = orig_objs(h_vt)
        jr = float(obj_vt(exec_sp, exec_dw if model.params.dhw_enabled else None))
        return {
            "cost": cost,
            "energy": energy,
            "starts": int(starts),
            "jr": jr,
            "below_kh": below_kh,
            "above_kh": above_kh,
            "replans": replans,
            "step0": float(exec_sp[0]),
            "vt_steps": int(np.sum(np.isfinite(exec_vt))),
        }

    a_prod = run_arm(False)
    a_pert = run_arm(True)
    return {
        "cell_id": f"{prof}/{weath}/two-zone/dhw/{plant}/{horizon_h}h",
        "replan_min": int(replan_steps * DT * 60),
        "days": days,
        "is_flat": prof == "flat",
        "prod_jr": round(a_prod["jr"], 4),
        "pert_jr": round(a_pert["jr"], 4),
        "gap_jr": round(a_prod["jr"] - a_pert["jr"], 4),
        "gap_jr_pct": round(100.0 * (a_prod["jr"] - a_pert["jr"]) / max(abs(a_prod["jr"]), 1e-9), 3),
        "prod_cost": round(a_prod["cost"], 4),
        "pert_cost": round(a_pert["cost"], 4),
        "prod_starts": a_prod["starts"],
        "pert_starts": a_pert["starts"],
        "prod_below_kh": round(a_prod["below_kh"], 5),
        "pert_below_kh": round(a_pert["below_kh"], 5),
        "prod_step0_kw": round(a_prod["step0"], 4),
        "pert_step0_kw": round(a_pert["step0"], 4),
        "prod_vt_steps": a_prod["vt_steps"],
        "pert_vt_steps": a_pert["vt_steps"],
        "replans": a_prod["replans"],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--cases",
        default=(
            "winter_narrow/winter_cold/wood,"
            "winter_moderate/winter_cold/wood,"
            "winter_typical/winter_cold/valve-storage,"
            "winter_typical/winter_cold/plain,"
            "flat/winter_cold/wood,"
            "flat/winter_cold/valve-storage,"
            "flat/winter_cold/plain"
        ),
    )
    ap.add_argument("--cadences", default="8")
    ap.add_argument("--horizon-h", type=int, default=24)
    ap.add_argument("--days", type=int, default=1)
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d0s2_f4_mpc_")) / "f4_mpc.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tt = TimingTracker()

    cases = [tuple(tok.split("/")) for tok in args.cases.split(",") if tok.strip()]
    cads = [int(c) for c in args.cadences.split(",") if c.strip()]
    rows = []
    with out_path.open("w", encoding="utf-8") as fh:
        for prof, weath, plant in cases:
            for cad in cads:
                rec = run_mpc_case(prof, weath, plant, horizon_h=args.horizon_h, replan_steps=cad, days=args.days)
                rows.append(rec)
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                print(
                    f"  [F4-MPC] {rec['cell_id']} cad={rec['replan_min']}m gap_jr={rec['gap_jr']:.4f} "
                    f"({rec['gap_jr_pct']:.2f}%) cost={rec['prod_cost']:.2f}->{rec['pert_cost']:.2f} "
                    f"starts={rec['prod_starts']}->{rec['pert_starts']} s0={rec['prod_step0_kw']}->{rec['pert_step0_kw']}",
                    flush=True,
                )
    nf = [r for r in rows if not r["is_flat"]]
    fl = [r for r in rows if r["is_flat"]]
    print(f"RESULT f4_mpc_runs={len(rows)} count", flush=True)
    print(f"RESULT f4_mpc_max_gap_jr={max((r['gap_jr'] for r in nf), default=0.0):.4f} sek_eq", flush=True)
    print(f"RESULT f4_mpc_flat_max_gap_jr={max((r['gap_jr'] for r in fl), default=0.0):.4f} sek_eq", flush=True)
    print(f"RESULT out_path={out_path} path", flush=True)
    tt.emit()


if __name__ == "__main__":
    main()

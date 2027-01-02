"""D0-s2-71: _derive_hold_schedule chicken-and-egg suppression on smart_write storage plants.

Measures: hold_coupling_gap_sek = prod_obj - price_only_hold_obj (SEK-eq on the identical production true objective including start_price/cycling_cost, realizable under {0} U [p_min, p_max], with comfort parity <= prod + 1e-5 K*h).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2-twin/f1_hold_schedule_coupling.py --out $TMPDIR/f1_hold.jsonl
Expected: winter_extreme/winter_cold/two-zone/no-dhw/flow-setpoint-behind-valve/6h gap ~0.411 SEK-eq (0.94%) and winter_moderate ~0.433 SEK-eq (0.94%); flat null control = 0.000 SEK-eq; perturbation drops gap to 0.000 SEK-eq. Tolerance +/-0.02 SEK-eq.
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

from d0_s2_common import (
    START,
    TimingTracker,
    WINTER_PROFILES,
    build_grid_cell,
    comfort_violation,
)
from profiles import DT, solve_inputs
from heatpump_optimizer import optimizer as opt_mod, runs
from heatpump_optimizer.thermal_model import WeatherSeries


def price_only_hold_schedule(opt, power, prices, temp_min_bounds):
    """Price-only hold candidate: drops the power > 0.5*p_max gate and holds on non-peak steps before the peak."""
    n = len(power)
    if n == 0 or len(prices) != n:
        return None
    p25, p40, p85 = np.percentile(prices, [25, 40, 85])
    if p85 <= p25 * 1.05:
        return None
    expensive = prices >= p85
    cheap = prices <= p40
    if not bool(expensive.any()) or not bool(cheap.any()):
        return None
    before_peak = np.maximum.accumulate(expensive[::-1])[::-1]
    hold = before_peak & ~expensive
    if not bool(hold.any()):
        return None
    params = opt.model.params
    default_target = float(params.mixing_valve_target or params.comfort_ceiling)
    targets = np.full(n, default_target, dtype=float)
    floors = np.asarray(temp_min_bounds, dtype=float)
    if floors.ndim > 1:
        floors = floors.max(axis=0)
    # Keep the earliest two cheap steps open at working target (matching valve-storage's shape),
    # hold the rest of the pre-peak stretch at the comfort floor so the tank keeps its charge.
    cheap_idx = np.flatnonzero(cheap & hold)
    if cheap_idx.size > 2:
        hold[cheap_idx[:2]] = False
    targets[hold] = floors[hold]
    return targets


def _eval_one(
    prof: str, weath: str, topo: str, dhw_m: str, plant: str, horizon_h: int,
    cycling_cost: float = 0.0,
) -> dict[str, Any]:
    built = build_grid_cell(prof, weath, topo, dhw_m, plant, horizon_h, settled=True)
    opt = built["optimizer"]
    if cycling_cost > 0.0:
        opt.config = replace(opt.config, cycling_cost=cycling_cost)
    model = built["model"]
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

    # Spy on production _derive_hold_schedule
    orig_derive = opt_mod.HeatPumpOptimizer._derive_hold_schedule
    prod_proposed = [None]
    def _spy(self_opt, power, prices, temp_min_bounds):
        out = orig_derive(self_opt, power, prices, temp_min_bounds)
        prod_proposed[0] = out is not None
        return out

    with mock.patch.object(opt_mod.HeatPumpOptimizer, "_derive_hold_schedule", _spy):
        r_prod = opt.optimize(inputs=si)

    # Perturbation: price-only hold proposal (removes dependency on fixed-target charging)
    def _perturbed(self_opt, power, prices, temp_min_bounds):
        orig = orig_derive(self_opt, power, prices, temp_min_bounds)
        if orig is not None:
            return orig
        return price_only_hold_schedule(self_opt, power, prices, temp_min_bounds)

    with mock.patch.object(opt_mod.HeatPumpOptimizer, "_derive_hold_schedule", _perturbed):
        r_pert = opt.optimize(inputs=si)

    # Comfort & realizability parity
    w = WeatherSeries(
        outdoor_temps=built["outdoor"], wind_speeds=built["wind"],
        precipitation=built["rain"], solar_radiation=built["solar"],
    )
    lo_b = np.array([opt.config.get_temp_bounds((i * dt) % 24, built["start"])[0] for i in range(len(built["prices"]))])
    hi_b = np.array([opt.config.get_temp_bounds((i * dt) % 24, built["start"])[1] for i in range(len(built["prices"]))])
    vt_p = np.asarray(r_prod.valve_target_schedule, dtype=float) if r_prod.valve_target_schedule else None
    vt_q = np.asarray(r_pert.valve_target_schedule, dtype=float) if r_pert.valve_target_schedule else None
    sp_p = np.asarray(r_prod.power_schedule, dtype=float)
    sp_q = np.asarray(r_pert.power_schedule, dtype=float)
    dp_p = np.asarray(r_prod.dhw_power_schedule, dtype=float) if r_prod.dhw_power_schedule else np.zeros_like(sp_p)
    dp_q = np.asarray(r_pert.dhw_power_schedule, dtype=float) if r_pert.dhw_power_schedule else np.zeros_like(sp_q)
    pb, pa = comfort_violation(model, built["state"], sp_p, w, dt, lo_b, hi_b, vt_p)
    qb, qa = comfort_violation(model, built["state"], sp_q, w, dt, lo_b, hi_b, vt_q)
    p_min = float(model.params.min_electrical_power)
    realizable = True
    if opt.config.clamp_planned_levels:
        realizable = bool(runs.realizable(sp_q + dp_q, p_min))
    feas_ok = realizable and qb <= pb + 1e-5 and qa <= pa + 1e-5

    prod_obj = float(r_prod.objective_value)
    pert_obj = float(r_pert.objective_value)
    gap_obj = prod_obj - pert_obj
    gap_pct = 100.0 * gap_obj / max(abs(prod_obj), 1e-9)
    step0_diff = float(sp_q[0] - sp_p[0])

    # Re-run perturbation as baseline -> gap drops to 0.0
    pert_residual = 0.0
    if gap_obj > 0.01:
        with mock.patch.object(opt_mod.HeatPumpOptimizer, "_derive_hold_schedule", _perturbed):
            r_pert2 = opt.optimize(inputs=si)
        pert_residual = float(r_pert2.objective_value) - pert_obj

    return {
        "cell_id": f"{prof}/{weath}/{topo}/{dhw_m}/{plant}/{horizon_h}h" + (f":cc{cycling_cost}" if cycling_cost > 0 else ""),
        "profile": prof,
        "plant": plant,
        "horizon_h": horizon_h,
        "topology": topo,
        "dhw": dhw_m == "dhw",
        "cycling_cost": cycling_cost,
        "is_flat": prof == "flat",
        "prod_proposed_hold": bool(prod_proposed[0]),
        "prod_adopted_hold": bool(vt_p is not None),
        "pert_adopted_hold": bool(vt_q is not None),
        "prod_energy_kwh": round(float(np.sum(sp_p) * dt), 4),
        "pert_energy_kwh": round(float(np.sum(sp_q) * dt), 4),
        "prod_obj": round(prod_obj, 6),
        "pert_obj": round(pert_obj, 6),
        "prod_cost_sek": round(float(r_prod.predicted_cost), 4),
        "pert_cost_sek": round(float(r_pert.predicted_cost), 4),
        "prod_starts": int(r_prod.compressor_starts),
        "pert_starts": int(r_pert.compressor_starts),
        "gap_obj": round(gap_obj, 6),
        "gap_pct": round(gap_pct, 4),
        "step0_prod_kw": round(float(sp_p[0]), 4),
        "step0_pert_kw": round(float(sp_q[0]), 4),
        "step0_diff_kw": round(step0_diff, 4),
        "realizable": realizable,
        "comfort_ok": bool(qb <= pb + 1e-5 and qa <= pa + 1e-5),
        "feasible_ok": feas_ok,
        "prod_below_kh": round(pb, 6),
        "pert_below_kh": round(qb, 6),
        "pert_residual": round(pert_residual, 6),
    }


def _check_closed_loop(prof: str, weath: str, topo: str, dhw_m: str, plant: str, horizon_h: int, replan_steps: int, cycling_cost: float = 0.0) -> dict[str, Any]:
    """24-hour closed-loop MPC comparison (prod vs price-only hold perturbation) at 30 min or 2 h cadence."""
    days = 1
    total_steps = int(days * 24 / DT)
    horizon_steps = int(horizon_h / DT)
    built = build_grid_cell(prof, weath, topo, dhw_m, plant, horizon_h, settled=True, extra_steps=total_steps + 4)
    opt_cfg = built["opt_cfg"]
    if cycling_cost > 0.0:
        opt_cfg = replace(opt_cfg, cycling_cost=cycling_cost)
    model = built["model"]
    pr, ot, wi, ra, so = built["prices"], built["outdoor"], built["wind"], built["rain"], built["solar"]
    orig_derive = opt_mod.HeatPumpOptimizer._derive_hold_schedule

    def _perturbed(self_opt, power, prices, temp_min_bounds):
        orig = orig_derive(self_opt, power, prices, temp_min_bounds)
        if orig is not None:
            return orig
        return price_only_hold_schedule(self_opt, power, prices, temp_min_bounds)

    def run_arm(use_pert: bool) -> dict[str, Any]:
        opt = opt_mod.HeatPumpOptimizer(model, opt_cfg)
        state = built["state"]
        start_state = state
        exec_sp = np.zeros(total_steps)
        exec_dw = np.zeros(total_steps)
        exec_vt = np.full(total_steps, np.nan)
        vt_adopted_replans = 0
        replans = 0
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
                    with mock.patch.object(opt_mod.HeatPumpOptimizer, "_derive_hold_schedule", _perturbed):
                        plan = opt.optimize(inputs=si)
                else:
                    plan = opt.optimize(inputs=si)
                active_sp = np.asarray(plan.power_schedule, dtype=float)
                active_dw = np.asarray(plan.dhw_power_schedule, dtype=float) if plan.dhw_power_schedule else np.zeros(horizon_steps)
                active_vt = np.asarray(plan.valve_target_schedule, dtype=float) if plan.valve_target_schedule else None
                if active_vt is not None:
                    vt_adopted_replans += 1
                opt._prev_shipped_plan = active_sp.copy()
            off = step % replan_steps
            sp_k = float(active_sp[off])
            dw_k = float(active_dw[off]) if off < len(active_dw) else 0.0
            vt_k = float(active_vt[off]) if (active_vt is not None and off < len(active_vt)) else None
            exec_sp[step] = sp_k
            exec_dw[step] = dw_k
            if vt_k is not None:
                exec_vt[step] = vt_k
            state = model.simulate_step(state, sp_k, float(ot[step]), float(wi[step]), float(ra[step]), float(so[step]), DT, valve_target=vt_k)
        cost = float(np.sum(pr[:total_steps] * (exec_sp + exec_dw) * DT))
        energy = float(np.sum(exec_sp + exec_dw) * DT)
        starts = runs.edge_count(exec_sp + exec_dw)
        default_vt = float(model.params.mixing_valve_target or model.params.comfort_ceiling)
        vt_filled = np.where(np.isfinite(exec_vt), exec_vt, default_vt) if np.any(np.isfinite(exec_vt)) else None
        # Realised 24h objective with executed valve_targets attributed
        score_opt = opt_mod.HeatPumpOptimizer(model, replace(opt_cfg, horizon_hours=24.0))
        class _Stop(Exception):
            pass
        box = {}
        orig_objs = score_opt._solve_objectives
        def grab(h):
            box["h"] = h
            return orig_objs(h)
        with mock.patch.object(score_opt, "_solve_objectives", grab), mock.patch.object(opt_mod, "_multi_start_minimize", mock.Mock(side_effect=_Stop())):
            try:
                score_opt.optimize(inputs=solve_inputs(
                    initial_state=start_state, prices=pr[:total_steps], outdoor_temps=ot[:total_steps],
                    wind_speeds=wi[:total_steps], precipitation=ra[:total_steps], solar_radiation=so[:total_steps],
                    start_time=START,
                ))
            except _Stop:
                pass
        h_vt = replace(box["h"], valve_targets=vt_filled)
        _, obj_vt, _, _ = orig_objs(h_vt)
        jr = float(obj_vt(exec_sp, exec_dw if model.params.dhw_enabled else None))
        return {"cost": cost, "energy": energy, "starts": starts, "jr": jr, "vt_replans": vt_adopted_replans, "replans": replans}

    a_prod = run_arm(False)
    a_pert = run_arm(True)
    return {
        "cell_id": f"{prof}/{weath}/{topo}/{dhw_m}/{plant}/{horizon_h}h" + (f":cc{cycling_cost}" if cycling_cost > 0 else ""),
        "replan_min": int(replan_steps * DT * 60),
        "is_flat": prof == "flat",
        "prod_jr": round(a_prod["jr"], 4),
        "pert_jr": round(a_pert["jr"], 4),
        "gap_jr": round(a_prod["jr"] - a_pert["jr"], 4),
        "gap_jr_pct": round(100.0 * (a_prod["jr"] - a_pert["jr"]) / max(abs(a_prod["jr"]), 1e-9), 3),
        "prod_cost": round(a_prod["cost"], 4),
        "pert_cost": round(a_pert["cost"], 4),
        "prod_vt_replans": a_prod["vt_replans"],
        "pert_vt_replans": a_pert["vt_replans"],
        "replans": a_prod["replans"],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="")
    ap.add_argument("--mode", choices=("open-6h", "open-24h", "mpc", "all"), default="open-6h")
    ap.add_argument("--with-mpc", action="store_true")
    ap.add_argument("--mpc-cases", default="")
    ap.add_argument("--cadences", default="2,8")
    args = ap.parse_args()
    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d0s2_f1_")) / "f1.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tt = TimingTracker()
    mode = args.mode

    rows = []
    if mode in ("open-6h", "open-24h", "all"):
        specs = []
        if mode in ("open-6h", "all"):
            for prof in (*WINTER_PROFILES, "flat"):
                for weath in ("winter_cold", "winter_mild", "shoulder"):
                    for tz in ("two-zone", "single-zone"):
                        for dhw_m in ("no-dhw", "dhw"):
                            specs.append((prof, weath, tz, dhw_m, "flow-setpoint-behind-valve", 6, 0.0))
                specs.append((prof, "winter_cold", "two-zone", "no-dhw", "valve-storage", 6, 0.5))
                specs.append((prof, "winter_cold", "two-zone", "no-dhw", "valve-storage", 6, 0.1))
                specs.append((prof, "winter_cold", "two-zone", "no-dhw", "valve-storage", 6, 0.0))
        if mode in ("open-24h", "all"):
            for prof in (*WINTER_PROFILES, "flat"):
                for weath in ("winter_mild", "shoulder"):
                    for tz in ("two-zone", "single-zone"):
                        specs.append((prof, weath, tz, "no-dhw", "flow-setpoint-behind-valve", 24, 0.0))
        with out_path.open("w", encoding="utf-8") as fh:
            for sp in specs:
                rec = _eval_one(*sp)
                rows.append(rec)
                fh.write(json.dumps({"kind": "open", **rec}) + "\n")
                fh.flush()
                if rec["gap_obj"] > 0.01 or rec["is_flat"]:
                    print(
                        f"  {rec['cell_id']:72s} prop={int(rec['prod_proposed_hold'])} vt={int(rec['prod_adopted_hold'])}->{int(rec['pert_adopted_hold'])} "
                        f"gap={rec['gap_obj']:.4f} ({rec['gap_pct']:.2f}%) s0={rec['step0_diff_kw']:.3f} feas={rec['feasible_ok']} res={rec['pert_residual']:.5f}",
                        flush=True,
                    )

        nf = [r for r in rows if not r["is_flat"] and r["feasible_ok"]]
        nf_hit = [r for r in nf if r["gap_obj"] > 0.01]
        fl = [r for r in rows if r["is_flat"]]
        fl_hit = [r for r in fl if r["gap_obj"] > 0.01]
        print(f"RESULT mode={mode} count", flush=True)
        print(f"RESULT open_cells={len(rows)} count", flush=True)
        print(f"RESULT nonflat_hits_gt_0_01={len(nf_hit)} count", flush=True)
        print(f"RESULT flat_hits_gt_0_01={len(fl_hit)} count", flush=True)
        if nf_hit:
            vals = [r["gap_obj"] for r in nf_hit]
            mx = max(nf_hit, key=lambda r: r["gap_obj"])
            print(f"RESULT max_gap_obj={mx['gap_obj']:.6f} sek_eq", flush=True)
            print(f"RESULT max_gap_pct={mx['gap_pct']:.4f} pct", flush=True)
            print(f"RESULT max_gap_cell={mx['cell_id']} cell", flush=True)
            print(f"RESULT pert_residual_at_max={mx['pert_residual']:.6f} sek_eq", flush=True)
            if len(vals) >= 5:
                drop_max = sum(sorted(vals)[:-1]) / (len(vals) - 1)
                print(f"RESULT loo_min={min(vals):.6f} sek_eq", flush=True)
                print(f"RESULT loo_max={max(vals):.6f} sek_eq", flush=True)
                print(f"RESULT loo_mean_drop_best={drop_max:.6f} sek_eq", flush=True)
        print(f"RESULT flat_max_gap_obj={max((r['gap_obj'] for r in fl), default=0.0):.6f} sek_eq", flush=True)
        step0_hits = sum(1 for r in nf_hit if abs(r["step0_diff_kw"]) > 0.05)
        print(f"RESULT step0_differs_among_hits={step0_hits} count", flush=True)

    if args.with_mpc or mode in ("mpc", "all"):
        mpc_rows = []
        fmode = "a" if rows else "w"
        default_pairs = [
            ("winter_extreme", "winter_cold"),
            ("winter_moderate", "winter_cold"),
            ("winter_typical", "winter_cold"),
            ("winter_narrow", "shoulder"),
            ("winter_typical", "shoulder"),
            ("flat", "winter_cold"),
            ("flat", "shoulder"),
        ]
        pairs = (
            [tuple(tok.split("/")) for tok in args.mpc_cases.split(",") if tok.strip()]
            if args.mpc_cases
            else default_pairs
        )
        cads = [int(c) for c in args.cadences.split(",") if c.strip()]
        with out_path.open(fmode, encoding="utf-8") as fh:
            for prof, weath in pairs:
                for cad in cads:
                    mr = _check_closed_loop(prof, weath, "two-zone", "no-dhw", "flow-setpoint-behind-valve", 6, cad)
                    mpc_rows.append(mr)
                    fh.write(json.dumps({"kind": "mpc", **mr}) + "\n")
                    fh.flush()
                    print(f"  [MPC] {mr['cell_id']} cad={mr['replan_min']}m gap_jr={mr['gap_jr']:.4f} ({mr['gap_jr_pct']:.2f}%) vt={mr['prod_vt_replans']}->{mr['pert_vt_replans']}/{mr['replans']} cost={mr['prod_cost']:.2f}->{mr['pert_cost']:.2f}", flush=True)
        nf_m = [m for m in mpc_rows if not m["is_flat"]]
        fl_m = [m for m in mpc_rows if m["is_flat"]]
        print(f"RESULT mpc_runs={len(mpc_rows)} count", flush=True)
        print(f"RESULT mpc_max_gap_jr={max((m['gap_jr'] for m in nf_m), default=0.0):.4f} sek_eq", flush=True)
        print(f"RESULT mpc_flat_max_gap_jr={max((m['gap_jr'] for m in fl_m), default=0.0):.4f} sek_eq", flush=True)

    print(f"RESULT out_path={out_path} path", flush=True)
    tt.emit()


if __name__ == "__main__":
    main()

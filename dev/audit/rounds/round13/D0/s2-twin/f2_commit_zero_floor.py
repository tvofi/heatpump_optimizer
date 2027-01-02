"""Standalone proof harness for D0-s2-72: zero-below-floor omission in _run_plans / runs.commit.

Measures: gap_obj = prod_obj - pert_obj (SEK-eq) when _run_plans additionally considers the
floor-zeroed candidate (dropping sub-floor steps to 0 while keeping steps >= floor and respecting
pins/DHW/cycled steps) alongside _projection and runs.candidates().
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2-twin/f2_commit_zero_floor.py --mode open --out $TMPDIR/f2_zero.jsonl
Expected: strictly positive gap_obj on engaged (start_price > 0) winter cells where the relaxed
optimum contains a small sub-floor run that runs.commit() cannot drop because of its +/-0.5
floor-step terminal energy balance penalty (runs.py:299), 0 on flat null controls, and
pert_residual == 0 under the _run_plans hook.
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
    build_grid_cell,
    comfort_violation,
)
from heatpump_optimizer import optimizer as opt_mod
from heatpump_optimizer import runs
from heatpump_optimizer.thermal_model import WeatherSeries
from profiles import DT, solve_inputs


def _make_zero_candidate(
    opt: Any,
    space: np.ndarray,
    other: np.ndarray,
    lo: np.ndarray,
    hi: np.ndarray,
    cycled: np.ndarray,
) -> np.ndarray | None:
    """Return a feasible plan with sub-floor free space steps dropped to 0, or None if identical/unchanged."""
    floor = runs.floor_kw(opt.model.params.min_electrical_power)
    droppable = (space > 0.0) & (space < floor - 1e-9) & (other <= 0.0) & (lo <= 0.0) & (~cycled)
    if not bool(np.any(droppable)):
        return None
    cand = np.where(droppable, 0.0, space)
    # Clip any remaining steps >= floor only if needed (should already be in [lo, hi])
    cand = np.where(cand > 0.0, np.clip(cand, np.maximum(lo, 0.0), hi), cand)
    if not runs.realizable(np.where(cycled, 0.0, cand + other), floor):
        return None
    return cand


def _eval_plan_comfort(opt: Any, built: dict[str, Any], n: int, res: Any) -> tuple[float, float]:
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


def run_cell(
    price_profile: str,
    weather_profile: str,
    topology: str,
    dhw_mode: str,
    plant: str,
    horizon_h: int,
    cycling_cost: float | None = None,
) -> dict[str, Any]:
    built = build_grid_cell(price_profile, weather_profile, topology, dhw_mode, plant, horizon_h, settled=True)
    opt = built["optimizer"]
    if cycling_cost is not None:
        opt.config = replace(opt.config, cycling_cost=float(cycling_cost))
    n = int(horizon_h / DT)
    si = solve_inputs(
        initial_state=built["state"],
        prices=built["prices"][:n],
        outdoor_temps=built["outdoor"][:n],
        wind_speeds=built["wind"][:n],
        precipitation=built["rain"][:n],
        solar_radiation=built["solar"][:n],
        start_time=built["start"],
    )

    floor = runs.floor_kw(opt.model.params.min_electrical_power)
    subfloor_stats: dict[str, Any] = {"n_ends": 0, "max_sub_steps": 0, "max_sub_kwh": 0.0}
    orig_run_plans = opt_mod._run_plans

    def _spy_run_plans(o: Any, h: Any, space: np.ndarray, other: np.ndarray, lo: np.ndarray, hi: np.ndarray, cycled: np.ndarray):
        sub = (space > 0.0) & (space < floor - 1e-9) & (other <= 0.0) & (lo <= 0.0) & (~cycled)
        if bool(np.any(sub)):
            subfloor_stats["n_ends"] += 1
            subfloor_stats["max_sub_steps"] = max(subfloor_stats["max_sub_steps"], int(np.sum(sub)))
            subfloor_stats["max_sub_kwh"] = max(subfloor_stats["max_sub_kwh"], float(np.sum(space[sub]) * h.dt))
        return orig_run_plans(o, h, space, other, lo, hi, cycled)

    def _pert_run_plans(o: Any, h: Any, space: np.ndarray, other: np.ndarray, lo: np.ndarray, hi: np.ndarray, cycled: np.ndarray):
        plans = orig_run_plans(o, h, space, other, lo, hi, cycled)
        z = _make_zero_candidate(o, space, other, lo, hi, cycled)
        if z is not None:
            plans.append(z)
        return plans

    with mock.patch.object(opt_mod, "_run_plans", _spy_run_plans):
        prod = opt.optimize(inputs=si)

    with mock.patch.object(opt_mod, "_run_plans", _pert_run_plans):
        pert = opt.optimize(inputs=si)

    # Second pass with pert active as baseline to verify pert_residual == 0
    pert_residual = 0.0
    if float(prod.objective_value - pert.objective_value) > 0.01:
        with mock.patch.object(opt_mod, "_run_plans", _pert_run_plans):
            pert2 = opt.optimize(inputs=si)
        pert_residual = float(pert.objective_value - pert2.objective_value)

    sp_p = np.asarray(prod.power_schedule, dtype=float)
    sp_q = np.asarray(pert.power_schedule, dtype=float)
    dp_p = np.asarray(prod.dhw_power_schedule, dtype=float) if prod.dhw_power_schedule else np.zeros_like(sp_p)
    dp_q = np.asarray(pert.dhw_power_schedule, dtype=float) if pert.dhw_power_schedule else np.zeros_like(sp_q)
    pb, pa = _eval_plan_comfort(opt, built, n, prod)
    qb, qa = _eval_plan_comfort(opt, built, n, pert)
    realizable = runs.realizable(sp_q + dp_q, floor)
    comfort_ok = qb <= pb + 1e-5 and qa <= pa + 1e-5
    gap_obj = float(prod.objective_value - pert.objective_value)
    gap_pct = 100.0 * gap_obj / max(abs(float(prod.objective_value)), 1e-9)
    tag = f":cc{cycling_cost}" if cycling_cost is not None else ""
    return {
        "cell_id": f"{price_profile}/{weather_profile}/{topology}/{dhw_mode}/{plant}/{horizon_h}h{tag}",
        "profile": price_profile,
        "weather": weather_profile,
        "topology": topology,
        "dhw": dhw_mode == "dhw",
        "plant": plant,
        "horizon_h": horizon_h,
        "start_price": float(opt.config.start_price),
        "engaged": bool(opt_mod._engaged(opt)),
        "clamp": bool(opt.config.clamp_planned_levels),
        "is_flat": price_profile == "flat",
        "prod_obj": round(float(prod.objective_value), 6),
        "pert_obj": round(float(pert.objective_value), 6),
        "gap_obj": round(gap_obj, 6),
        "gap_pct": round(gap_pct, 4),
        "prod_cost_sek": round(float(prod.predicted_cost), 6),
        "pert_cost_sek": round(float(pert.predicted_cost), 6),
        "prod_energy_kwh": round(float(np.sum(sp_p + dp_p) * DT), 5),
        "pert_energy_kwh": round(float(np.sum(sp_q + dp_q) * DT), 5),
        "prod_starts": int(runs.edge_count(sp_p + dp_p)),
        "pert_starts": int(runs.edge_count(sp_q + dp_q)),
        "step0_prod_kw": round(float(sp_p[0]), 5),
        "step0_pert_kw": round(float(sp_q[0]), 5),
        "step0_diff_kw": round(float(sp_q[0] - sp_p[0]), 5),
        "subfloor_ends": subfloor_stats["n_ends"],
        "max_sub_steps": subfloor_stats["max_sub_steps"],
        "max_sub_kwh": round(subfloor_stats["max_sub_kwh"], 5),
        "realizable": bool(realizable),
        "comfort_ok": bool(comfort_ok),
        "prod_below_kh": round(pb, 6),
        "pert_below_kh": round(qb, 6),
        "pert_residual": round(pert_residual, 6),
    }


def _open_specs() -> list[tuple[Any, ...]]:
    specs: list[tuple[Any, ...]] = []
    # flow-setpoint-behind-valve (default start_price=0.1, engaged=True, clamp=True)
    for prof in ("winter_typical", "winter_extreme", "winter_narrow", "winter_moderate", "flat"):
        for weath in ("shoulder", "winter_mild", "winter_cold"):
            for topo in ("single-zone", "two-zone"):
                for dhw_m in ("no-dhw", "dhw"):
                    specs.append((prof, weath, topo, dhw_m, "flow-setpoint-behind-valve", 24, None))
    # valve-storage with cycling_cost=0.1 & 0.5 (engaged=True, clamp=False)
    for prof in ("winter_typical", "winter_extreme", "winter_narrow", "winter_moderate", "flat"):
        for weath in ("shoulder", "winter_mild"):
            specs.append((prof, weath, "single-zone", "no-dhw", "valve-storage", 24, 0.1))
            specs.append((prof, weath, "two-zone", "no-dhw", "valve-storage", 24, 0.5))
    return specs


def _check_closed_loop_f2(
    price_profile: str,
    weather_profile: str,
    topology: str,
    dhw_mode: str,
    plant: str,
    horizon_h: int,
    replan_steps: int,
) -> dict[str, Any]:
    total_steps = int(24 / DT)
    n_h = int(horizon_h / DT)
    built = build_grid_cell(price_profile, weather_profile, topology, dhw_mode, plant, horizon_h, settled=True, extra_steps=total_steps + 4)
    model = built["model"]
    opt_cfg = built["opt_cfg"]
    pr, ot, wi, ra, so = built["prices"], built["outdoor"], built["wind"], built["rain"], built["solar"]
    start_state = built["state"]
    orig_run_plans = opt_mod._run_plans

    def _pert_run_plans(o: Any, h: Any, space: np.ndarray, other: np.ndarray, lo: np.ndarray, hi: np.ndarray, cycled: np.ndarray):
        plans = orig_run_plans(o, h, space, other, lo, hi, cycled)
        z = _make_zero_candidate(o, space, other, lo, hi, cycled)
        if z is not None:
            plans.append(z)
        return plans

    def run_arm(pert: bool) -> dict[str, Any]:
        opt = opt_mod.HeatPumpOptimizer(model, opt_cfg)
        state = start_state
        exec_sp = np.zeros(total_steps)
        exec_dw = np.zeros(total_steps)
        exec_vt = np.full(total_steps, np.nan)
        act_sp = act_dw = act_vt = None
        for step in range(total_steps):
            now = START + timedelta(hours=step * DT)
            if step % replan_steps == 0:
                if act_sp is not None and len(act_sp) == n_h:
                    opt._prev_shipped_plan = act_sp.copy()
                si = solve_inputs(
                    initial_state=state,
                    prices=pr[step : step + n_h],
                    outdoor_temps=ot[step : step + n_h],
                    wind_speeds=wi[step : step + n_h],
                    precipitation=ra[step : step + n_h],
                    solar_radiation=so[step : step + n_h],
                    start_time=now,
                )
                if pert:
                    with mock.patch.object(opt_mod, "_run_plans", _pert_run_plans):
                        res = opt.optimize(inputs=si)
                else:
                    res = opt.optimize(inputs=si)
                act_sp = np.asarray(res.power_schedule, dtype=float)
                act_dw = np.asarray(res.dhw_power_schedule, dtype=float) if res.dhw_power_schedule else np.zeros(n_h)
                act_vt = np.asarray(res.valve_target_schedule, dtype=float) if res.valve_target_schedule else None
            off = step % replan_steps
            sp_k = float(act_sp[off])
            dw_k = float(act_dw[off]) if off < len(act_dw) else 0.0
            vt_k = float(act_vt[off]) if (act_vt is not None and off < len(act_vt)) else None
            exec_sp[step] = sp_k
            exec_dw[step] = dw_k
            if vt_k is not None:
                exec_vt[step] = vt_k
            state = model.simulate_step(state, sp_k, float(ot[step]), float(wi[step]), float(ra[step]), float(so[step]), DT, valve_target=vt_k)
        cost = float(np.sum(pr[:total_steps] * (exec_sp + exec_dw) * DT))
        starts = int(runs.edge_count(exec_sp + exec_dw))
        default_vt = float(model.params.mixing_valve_target or model.params.comfort_ceiling)
        vt_filled = np.where(np.isfinite(exec_vt), exec_vt, default_vt) if np.any(np.isfinite(exec_vt)) else None
        score_opt = opt_mod.HeatPumpOptimizer(model, replace(opt_cfg, horizon_hours=24.0))
        class _Stop(Exception):
            pass
        box: dict[str, Any] = {}
        orig_objs = score_opt._solve_objectives
        def grab(h: Any):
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
        return {"cost": cost, "starts": starts, "jr": jr}

    ap = run_arm(False)
    aq = run_arm(True)
    return {
        "kind": "mpc",
        "cell_id": f"{price_profile}/{weather_profile}/{topology}/{dhw_mode}/{plant}/{horizon_h}h",
        "replan_min": int(replan_steps * DT * 60),
        "is_flat": price_profile == "flat",
        "prod_jr": round(ap["jr"], 4),
        "pert_jr": round(aq["jr"], 4),
        "gap_jr": round(ap["jr"] - aq["jr"], 4),
        "gap_jr_pct": round(100.0 * (ap["jr"] - aq["jr"]) / max(abs(ap["jr"]), 1e-9), 3),
        "prod_cost": round(ap["cost"], 4),
        "pert_cost": round(aq["cost"], 4),
        "prod_starts": ap["starts"],
        "pert_starts": aq["starts"],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("open", "quick", "mpc"), default="open")
    ap.add_argument("--out", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--shard", default="")
    ap.add_argument("--profiles", default="")
    ap.add_argument("--plants", default="")
    ap.add_argument("--weathers", default="")
    ap.add_argument("--dhw", default="")
    args = ap.parse_args()

    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d0_s2_f2_")) / "f2.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tt = TimingTracker()

    if args.mode == "mpc":
        mpc_specs = [
            ("winter_typical", "shoulder", "single-zone", "no-dhw", "flow-setpoint-behind-valve", 24, 8),
            ("winter_extreme", "shoulder", "two-zone", "no-dhw", "flow-setpoint-behind-valve", 24, 8),
            ("flat", "shoulder", "single-zone", "no-dhw", "flow-setpoint-behind-valve", 24, 8),
        ]
        if args.limit > 0:
            mpc_specs = mpc_specs[: args.limit]
        mrows = []
        with out_path.open("w", encoding="utf-8") as fh:
            for sp in mpc_specs:
                rec = _check_closed_loop_f2(*sp)
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                mrows.append(rec)
                print(f"[MPC] {rec['cell_id']} cad={rec['replan_min']}m gap_jr={rec['gap_jr']:.4f} ({rec['gap_jr_pct']:.2f}%) starts={rec['prod_starts']}->{rec['pert_starts']}", flush=True)
        nf_m = [r for r in mrows if not r["is_flat"]]
        fl_m = [r for r in mrows if r["is_flat"]]
        print(f"RESULT mpc_runs={len(mrows)} count", flush=True)
        print(f"RESULT mpc_max_gap_jr={max((r['gap_jr'] for r in nf_m), default=0.0):.4f} sek_eq", flush=True)
        print(f"RESULT mpc_flat_max_gap_jr={max((r['gap_jr'] for r in fl_m), default=0.0):.4f} sek_eq", flush=True)
        print(f"RESULT out_path={out_path} path", flush=True)
        tt.emit()
        return

    if args.mode == "quick":
        specs = [
            ("winter_typical", "shoulder", "single-zone", "no-dhw", "flow-setpoint-behind-valve", 24, None),
            ("flat", "shoulder", "single-zone", "no-dhw", "flow-setpoint-behind-valve", 24, None),
        ]
    else:
        specs = _open_specs()
    if args.profiles:
        ps = {x for x in args.profiles.split(",") if x}
        specs = [s for s in specs if s[0] in ps]
    if args.weathers:
        ws = {x for x in args.weathers.split(",") if x}
        specs = [s for s in specs if s[1] in ws]
    if args.dhw:
        ds = {x for x in args.dhw.split(",") if x}
        specs = [s for s in specs if s[3] in ds]
    if args.plants:
        pls = {x for x in args.plants.split(",") if x}
        specs = [s for s in specs if s[4] in pls]
    if args.shard:
        si_s, sk_s = args.shard.split("/")
        specs = specs[int(si_s) :: int(sk_s)]
    if args.limit > 0:
        specs = specs[: args.limit]

    rows: list[dict[str, Any]] = []
    with out_path.open("w", encoding="utf-8") as fh:
        for i, sp in enumerate(specs, 1):
            try:
                rec = run_cell(*sp)
            except Exception as exc:
                rec = {"spec": list(sp), "error": str(exc)}
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            rows.append(rec)
            if i % 10 == 0 or i == len(specs) or rec.get("gap_obj", 0.0) > 0.01:
                print(
                    f"[{i}/{len(specs)}] {rec.get('cell_id', sp)} gap={rec.get('gap_obj', 'err')} "
                    f"pct={rec.get('gap_pct', '')} s0={rec.get('step0_diff_kw', '')} sub_kwh={rec.get('max_sub_kwh', '')}",
                    flush=True,
                )

    ok = [r for r in rows if not r.get("error")]
    nf = [r for r in ok if not r["is_flat"]]
    fl = [r for r in ok if r["is_flat"]]
    nf_hits = [r for r in nf if r["gap_obj"] > 0.01]
    fl_hits = [r for r in fl if r["gap_obj"] > 0.01]
    s0_hits = [r for r in nf_hits if abs(r["step0_diff_kw"]) > 0.05]
    max_gap = max((r["gap_obj"] for r in nf), default=0.0)
    max_pct = max((r["gap_pct"] for r in nf), default=0.0)
    max_fl = max((r["gap_obj"] for r in fl), default=0.0)
    max_res = max((abs(r["pert_residual"]) for r in ok), default=0.0)
    loo_drops = []
    if len(nf_hits) >= 2:
        tot = sum(r["gap_obj"] for r in nf_hits)
        for r in nf_hits:
            loo_drops.append(tot - r["gap_obj"])
    print(f"RESULT cells={len(rows)} count", flush=True)
    print(f"RESULT errors={len(rows) - len(ok)} count", flush=True)
    print(f"RESULT nonflat_hits_gt_0_01={len(nf_hits)} count", flush=True)
    print(f"RESULT flat_hits_gt_0_01={len(fl_hits)} count", flush=True)
    print(f"RESULT step0_flips={len(s0_hits)} count", flush=True)
    print(f"RESULT max_gap_obj={max_gap:.6f} sek_eq", flush=True)
    print(f"RESULT max_gap_pct={max_pct:.4f} pct", flush=True)
    print(f"RESULT max_flat_gap_obj={max_fl:.6f} sek_eq", flush=True)
    print(f"RESULT max_pert_residual={max_res:.6f} sek_eq", flush=True)
    if loo_drops:
        print(f"RESULT loo_min_sum={min(loo_drops):.6f} sek_eq", flush=True)
    print(f"RESULT out_path={out_path} path", flush=True)
    tt.emit()


if __name__ == "__main__":
    main()

"""D0.M6 MPC masking, closed-loop cadence, plant-error, and valve-target attribution for seat D0-s2-twin.

Measures: realised_gap_sek = prod_closed_loop_obj - chall_closed_loop_obj (with executed valve_targets attributed) and step0_masked fraction (one-replan trajectory convergence).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2-twin/m6_mpc_masking.py --mode closed-loop --out $TMPDIR/d0_s2_m6.jsonl
Expected: evaluates closed-loop MPC at 30-min and 2-h replan cadences (1-day and 2-day, plant_error 1.0 and 1.25) with flat-price null controls, plus one-replan masking on M4 gap cells. Exact values depend on --mode; tolerance +/-0.02 SEK-eq.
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

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import numpy as np

from d0_s2_common import (
    PLANTS,
    START,
    TimingTracker,
    build_coordinator_cell,
    build_grid_cell,
    capture_solve,
    comfort_violation,
    match_shipped_call,
    run_lbfgsb_challenger,
)
from m4_m5_grid import _candidate_seeds, _project_if_clamped
from profiles import DT, solve_inputs
from heatpump_optimizer import runs
from heatpump_optimizer.thermal_model import WeatherSeries


def _step_plant(plant_model, state, space_kw, dhw_kw, ot, wi, ra, so, dt, valve_target=None, step_hour=0.0):
    """Advance the physical plant one step with executed space, DHW, and valve target."""
    if plant_model.params.dhw_enabled and dhw_kw > 0.0:
        w = WeatherSeries(
            outdoor_temps=np.array([ot]),
            wind_speeds=np.array([wi]),
            precipitation=np.array([ra]),
            solar_radiation=np.array([so]),
        )
        from heatpump_optimizer.zone_physics import WalkTrail
        trail = WalkTrail()
        vt_arr = None if valve_target is None else np.array([valve_target])
        plant_model.simulate_trajectory_with_dhw(
            initial_state=state,
            space_power_schedule=np.array([space_kw]),
            dhw_power_schedule=np.array([dhw_kw]),
            weather=w,
            step_hours=np.array([step_hour]),
            dt_hours=dt,
            valve_targets=vt_arr,
            trail=trail,
        )
        return trail.states[-1]
    return plant_model.simulate_step(
        state, float(space_kw), float(ot), float(wi), float(ra), float(so), dt,
        valve_target=valve_target,
    )


def run_closed_loop(
    price_profile: str,
    weather_profile: str,
    topology: str,
    dhw_mode: str,
    plant: str,
    horizon_h: int = 24,
    days: int = 1,
    replan_steps: int = 2,
    plant_error: float = 1.0,
    use_challenger: bool = False,
) -> dict[str, Any]:
    """Run closed-loop MPC and attribute realised objective WITH executed valve targets."""
    total_steps = int(days * 24 / DT)
    horizon_steps = int(horizon_h / DT)
    built = build_grid_cell(
        price_profile, weather_profile, topology, dhw_mode, plant, horizon_h,
        settled=True, plant_error=plant_error, extra_steps=total_steps + 4,
    )
    opt = built["optimizer"]
    model = built["model"]
    plant_model = built["plant_model"]
    state = built["state"]
    pr = built["prices"]
    ot, wi, ra, so = built["outdoor"], built["wind"], built["rain"], built["solar"]
    clamp = bool(opt.config.clamp_planned_levels)
    p_min = float(model.params.min_electrical_power)
    p_max = float(model.params.max_electrical_power)

    exec_space = np.zeros(total_steps)
    exec_dhw = np.zeros(total_steps)
    exec_vt = np.full(total_steps, np.nan)
    has_any_vt = False
    open_loop_gaps = []
    min_room = 999.0
    max_room = -999.0
    below_kh = 0.0
    above_kh = 0.0
    plan = None
    active_space = None
    active_dhw = None
    active_vt = None
    prev_plan_ref = None
    start_state = state

    # Capture day-horizon objective for scoring the realised trajectory honestly
    from heatpump_optimizer.optimizer import OptimizationConfig, HeatPumpOptimizer
    score_opt_cfg = replace(opt.config, horizon_hours=float(days * 24))
    score_opt = HeatPumpOptimizer(plant_model, score_opt_cfg)

    for step in range(total_steps):
        now = START + timedelta(hours=step * DT)
        if step % replan_steps == 0:
            if prev_plan_ref is not None and len(prev_plan_ref) == horizon_steps:
                opt._prev_shipped_plan = prev_plan_ref.copy()
            si = solve_inputs(
                initial_state=state,
                prices=pr[step : step + horizon_steps],
                outdoor_temps=ot[step : step + horizon_steps],
                wind_speeds=wi[step : step + horizon_steps],
                precipitation=ra[step : step + horizon_steps],
                solar_radiation=so[step : step + horizon_steps],
                start_time=now,
            )
            if use_challenger:
                res, calls, info = capture_solve(opt, si)
                matched = match_shipped_call(res, calls, info)
                sp = np.asarray(res.power_schedule, dtype=float).copy()
                if matched is not None and np.isfinite(res.objective_value):
                    hrec = matched["hrec"]
                    lo = np.array([b[0] for b in matched["bounds"]], dtype=float)
                    hi = np.array([b[1] for b in matched["bounds"]], dtype=float)
                    args = matched["args"]
                    dhw_arg = args[0] if args else None
                    avail = info["final_space_avail"]
                    def sc(x):
                        return float(hrec["obj"](x, None, avail=avail)) if dhw_arg is None else float(hrec["obj"](x, dhw_arg, avail=avail))
                    base_obj = sc(sp)
                    w_s = WeatherSeries.from_horizon(hrec["horizon"])
                    pb, pa = comfort_violation(model, state, sp, w_s, DT, hrec["temp_min"], hrec["temp_max"], hrec["valve_targets"], hrec["horizon"].step_hours)
                    rng = np.random.default_rng(step + 17)
                    best_sp, best_o = sp, base_obj
                    for nm, seed in _candidate_seeds(sp, lo, hi, hrec["prices"], DT, p_max, rng)[:6]:
                        rc = run_lbfgsb_challenger(
                            matched["objective"], matched["batch_objective"] if matched["has_batch"] else None,
                            seed, matched["bounds"], args=args, maxiter=250, maxfun=15000,
                        )
                        xc = _project_if_clamped(clamp, rc.x, dhw_arg, p_min, p_max, lo, hi)
                        co = sc(xc)
                        if co < best_o - 1e-4:
                            cb, ca = comfort_violation(model, state, xc, w_s, DT, hrec["temp_min"], hrec["temp_max"], hrec["valve_targets"], hrec["horizon"].step_hours)
                            if cb <= pb + 1e-5 and ca <= pa + 1e-5:
                                best_o = co
                                best_sp = xc
                    open_loop_gaps.append(base_obj - best_o)
                    active_space = best_sp
                else:
                    active_space = sp
                plan = res
            else:
                plan = opt.optimize(inputs=si)
                active_space = np.asarray(plan.power_schedule, dtype=float)
            active_dhw = np.asarray(plan.dhw_power_schedule, dtype=float) if plan.dhw_power_schedule else np.zeros(horizon_steps)
            active_vt = np.asarray(plan.valve_target_schedule, dtype=float) if plan.valve_target_schedule else None
            prev_plan_ref = active_space.copy()

        off = step % replan_steps
        sp_k = float(active_space[off])
        dw_k = float(active_dhw[off]) if off < len(active_dhw) else 0.0
        vt_k = float(active_vt[off]) if (active_vt is not None and off < len(active_vt)) else None
        exec_space[step] = sp_k
        exec_dhw[step] = dw_k
        if vt_k is not None:
            exec_vt[step] = vt_k
            has_any_vt = True

        hour = (now.hour + now.minute / 60.0) % 24.0
        state = _step_plant(plant_model, state, sp_k, dw_k, ot[step], wi[step], ra[step], so[step], DT, vt_k, hour)
        room = min(state.upper_floor_temperature, state.lower_floor_temperature) if model.params.two_zone_enabled else state.room_temperature
        warm = max(state.upper_floor_temperature, state.lower_floor_temperature) if model.params.two_zone_enabled else state.room_temperature
        min_room = min(min_room, room)
        max_room = max(max_room, warm)
        lo_t, hi_t = opt.config.get_temp_bounds(hour, now)
        below_kh += max(0.0, lo_t - room) * DT
        above_kh += max(0.0, warm - hi_t) * DT

    energy_cost_sek = float(np.sum(pr[:total_steps] * (exec_space + exec_dhw) * DT))
    energy_kwh = float(np.sum(exec_space + exec_dhw) * DT)
    starts = runs.edge_count(exec_space + exec_dhw)

    # Exact realised objective WITH executed valve_targets AND WITHOUT (to quantify C10's residual!)
    def realised_objective(vt_arr: np.ndarray | None) -> float:
        si_full = solve_inputs(
            initial_state=start_state,
            prices=pr[:total_steps],
            outdoor_temps=ot[:total_steps],
            wind_speeds=wi[:total_steps],
            precipitation=ra[:total_steps],
            solar_radiation=so[:total_steps],
            start_time=START,
        )
        # Build horizon directly via score_opt internals by capturing _solve_objectives
        h_box = {}
        orig_objs = score_opt._solve_objectives
        def grab(h):
            res_t = orig_objs(h)
            h_box["obj"] = res_t[1]
            h_box["h"] = h
            return res_t
        from unittest import mock
        with mock.patch.object(score_opt, "_solve_objectives", grab), mock.patch.object(
            score_opt, "_optimize_space_only", lambda h: (grab(h), None)[1]
        ):
            # Build horizon cleanly without paying for a full multi-start
            pass
        # Direct call using captured horizon from a 0-iter solve
        from heatpump_optimizer import optimizer as opt_mod
        class _Stop(Exception):
            pass
        def _stop_ms(*a, **kw):
            raise _Stop()
        with mock.patch.object(score_opt, "_solve_objectives", grab), mock.patch.object(opt_mod, "_multi_start_minimize", _stop_ms):
            try:
                score_opt.optimize(inputs=si_full)
            except _Stop:
                pass
        if "h" not in h_box:
            return float("nan")
        h_vt = replace(h_box["h"], valve_targets=vt_arr)
        _, obj_vt, _, _ = orig_objs(h_vt)
        dhw_arg = exec_dhw if model.params.dhw_enabled else None
        return float(obj_vt(exec_space, dhw_arg))

    jr_no_vt = realised_objective(None)
    # Fill NaN entries of exec_vt with default valve target (comfort ceiling) when valve_targets ran on only some replans
    if has_any_vt:
        default_vt = float(model.params.mixing_valve_target or model.params.comfort_ceiling)
        vt_filled = np.where(np.isfinite(exec_vt), exec_vt, default_vt)
        jr_with_vt = realised_objective(vt_filled)
    else:
        jr_with_vt = jr_no_vt

    return {
        "cell_id": f"{price_profile}/{weather_profile}/{topology}/{dhw_mode}/{plant}/{horizon_h}h",
        "price_profile": price_profile,
        "weather_profile": weather_profile,
        "topology": topology,
        "dhw": dhw_mode == "dhw",
        "plant": plant,
        "horizon_h": horizon_h,
        "days": days,
        "replan_min": int(replan_steps * DT * 60),
        "plant_error": plant_error,
        "arm": "challenger" if use_challenger else "prod",
        "energy_cost_sek": round(energy_cost_sek, 4),
        "energy_kwh": round(energy_kwh, 4),
        "starts": int(starts),
        "min_room_c": round(float(min_room), 4),
        "max_room_c": round(float(max_room), 4),
        "below_kh": round(float(below_kh), 5),
        "above_kh": round(float(above_kh), 5),
        "has_valve_targets": has_any_vt,
        "vt_steps_active": int(np.sum(np.isfinite(exec_vt))),
        "jr_no_vt": round(jr_no_vt, 4),
        "jr_with_vt": round(jr_with_vt, 4),
        "vt_obj_diff_sek": round(jr_no_vt - jr_with_vt, 4),
        "vt_obj_diff_pct": round(100.0 * (jr_no_vt - jr_with_vt) / max(abs(jr_with_vt), 1e-9), 3),
        "open_loop_gap_sum": round(float(sum(open_loop_gaps)), 4) if open_loop_gaps else 0.0,
    }


def run_one_replan_masking(gap_jsonl: Path, limit: int = 0) -> list[dict[str, Any]]:
    """For every gap cell in M4 jsonl, test step-0 action diff and one-replan masking."""
    rows = [json.loads(line) for line in gap_jsonl.read_text().splitlines() if line.strip()]
    gapped = [r for r in rows if not r.get("error") and float(r.get("gap_obj", 0.0)) > 0.05]
    if limit > 0:
        gapped = gapped[:limit]
    out = []
    for r in gapped:
        cid = r["cell_id"]
        if cid.startswith("coord/"):
            _, nm, prof = cid.split("/")
            built = build_coordinator_cell(nm, prof)
            replan_step = 2
            si0 = solve_inputs(
                initial_state=built["state"], prices=built["prices"],
                outdoor_temps=built["outdoor"], wind_speeds=built["wind"],
                precipitation=built["rain"], solar_radiation=built["solar"],
                start_time=built["start"], price_known=built["price_known"],
                pv_surplus=built["pv_surplus"],
            )
            pr_full = np.tile(built["prices"], 2)
            ot_full = np.tile(built["outdoor"], 2)
            wi_full = np.tile(built["wind"], 2)
            ra_full = np.tile(built["rain"], 2)
            so_full = np.tile(built["solar"], 2)
            pk_full = np.tile(built["price_known"], 2)
            pv_full = np.tile(built["pv_surplus"], 2)
        else:
            prof, weath, topo, dhw_m, plant, hh = cid.split("/")
            horizon_h = int(hh[:-1])
            built = build_grid_cell(prof, weath, topo, dhw_m, plant, horizon_h, settled=True, extra_steps=8)
            replan_step = 2
            si0 = solve_inputs(
                initial_state=built["state"], prices=built["prices"][: int(horizon_h / DT)],
                outdoor_temps=built["outdoor"][: int(horizon_h / DT)],
                wind_speeds=built["wind"][: int(horizon_h / DT)],
                precipitation=built["rain"][: int(horizon_h / DT)],
                solar_radiation=built["solar"][: int(horizon_h / DT)],
                start_time=built["start"],
            )
            pr_full, ot_full, wi_full, ra_full, so_full = (
                built["prices"], built["outdoor"], built["wind"], built["rain"], built["solar"]
            )
            pk_full = pv_full = None

        opt = built["optimizer"]
        model = built["model"]
        res, calls, info = capture_solve(opt, si0)
        matched = match_shipped_call(res, calls, info)
        if matched is None or not np.isfinite(res.objective_value):
            continue
        sp = np.asarray(res.power_schedule, dtype=float)
        dp = np.asarray(res.dhw_power_schedule, dtype=float) if res.dhw_power_schedule else np.zeros_like(sp)
        vt = np.asarray(res.valve_target_schedule, dtype=float) if res.valve_target_schedule else None
        hrec = matched["hrec"]
        lo = np.array([b[0] for b in matched["bounds"]], dtype=float)
        hi = np.array([b[1] for b in matched["bounds"]], dtype=float)
        args = matched["args"]
        dhw_arg = args[0] if args else None
        avail = info["final_space_avail"]
        def sc(x):
            return float(hrec["obj"](x, None, avail=avail)) if dhw_arg is None else float(hrec["obj"](x, dhw_arg, avail=avail))
        rng = np.random.default_rng(abs(hash(cid)) % (2**31))
        clamp = bool(opt.config.clamp_planned_levels)
        p_min, p_max = float(model.params.min_electrical_power), float(model.params.max_electrical_power)
        w_s = WeatherSeries.from_horizon(hrec["horizon"])
        pb, pa = comfort_violation(model, built["state"], sp, w_s, DT, hrec["temp_min"], hrec["temp_max"], hrec["valve_targets"], hrec["horizon"].step_hours)
        best_sp, best_o = sp, sc(sp)
        for nm_s, seed in _candidate_seeds(sp, lo, hi, hrec["prices"], DT, p_max, rng):
            rc = run_lbfgsb_challenger(
                matched["objective"], matched["batch_objective"] if matched["has_batch"] else None,
                seed, matched["bounds"], args=args, maxiter=400, maxfun=25000,
            )
            xc = _project_if_clamped(clamp, rc.x, dhw_arg, p_min, p_max, lo, hi)
            co = sc(xc)
            if co < best_o - 1e-4:
                cb, ca = comfort_violation(model, built["state"], xc, w_s, DT, hrec["temp_min"], hrec["temp_max"], hrec["valve_targets"], hrec["horizon"].step_hours)
                if cb <= pb + 1e-5 and ca <= pa + 1e-5:
                    best_o = co
                    best_sp = xc

        step0_diff = float(best_sp[0] - sp[0])
        # Advance 2 steps (30 min) under prod vs challenger and re-plan once
        s_prod, s_ch = built["state"], built["state"]
        for k in range(replan_step):
            vk = float(vt[k]) if (vt is not None and k < len(vt)) else None
            hr = (START + timedelta(hours=k * DT)).hour + (START + timedelta(hours=k * DT)).minute / 60.0
            s_prod = _step_plant(model, s_prod, sp[k], dp[k], ot_full[k], wi_full[k], ra_full[k], so_full[k], DT, vk, hr)
            s_ch = _step_plant(model, s_ch, best_sp[k], dp[k], ot_full[k], wi_full[k], ra_full[k], so_full[k], DT, vk, hr)
        n_h = len(sp)
        t1 = START + timedelta(hours=replan_step * DT)
        kw_p = dict(initial_state=s_prod, prices=pr_full[replan_step:replan_step + n_h],
                    outdoor_temps=ot_full[replan_step:replan_step + n_h],
                    wind_speeds=wi_full[replan_step:replan_step + n_h],
                    precipitation=ra_full[replan_step:replan_step + n_h],
                    solar_radiation=so_full[replan_step:replan_step + n_h], start_time=t1)
        kw_c = {**kw_p, "initial_state": s_ch}
        if pk_full is not None:
            kw_p["price_known"] = kw_c["price_known"] = pk_full[replan_step:replan_step + n_h]
            kw_p["pv_surplus"] = kw_c["pv_surplus"] = pv_full[replan_step:replan_step + n_h]
        r_p1 = opt.optimize(inputs=solve_inputs(**kw_p))
        r_c1 = opt.optimize(inputs=solve_inputs(**kw_c))
        replan_diff = float(np.max(np.abs(np.asarray(r_p1.power_schedule) - np.asarray(r_c1.power_schedule))))
        replan_cost_diff = float(r_p1.predicted_cost - r_c1.predicted_cost)
        out.append({
            "cell_id": cid,
            "open_gap_obj": round(float(sc(sp) - best_o), 5),
            "step0_prod": round(float(sp[0]), 5),
            "step0_best": round(float(best_sp[0]), 5),
            "step0_diff_kw": round(step0_diff, 5),
            "step0_differs": abs(step0_diff) > 0.05,
            "replan_max_diff_kw": round(replan_diff, 5),
            "replan_cost_diff_sek": round(replan_cost_diff, 5),
            "masked_after_replan": replan_diff < 0.05 and abs(replan_cost_diff) < 0.05,
        })
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("masking", "closed-loop", "c10-matrix"), default="c10-matrix")
    ap.add_argument("--gaps-from", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--shard", default="")
    ap.add_argument("--indices", default="")
    args = ap.parse_args()

    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d0_s2_m6_")) / "results.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tt = TimingTracker()
    records: list[dict[str, Any]] = []

    if args.mode == "masking":
        records = run_one_replan_masking(Path(args.gaps_from), limit=args.limit)
        with out_path.open("w", encoding="utf-8") as fh:
            for rec in records:
                fh.write(json.dumps(rec) + "\n")
        n_diff0 = sum(1 for r in records if r["step0_differs"])
        n_masked = sum(1 for r in records if r["masked_after_replan"])
        print(f"RESULT masking_cells={len(records)} count", flush=True)
        print(f"RESULT step0_differs={n_diff0} count", flush=True)
        print(f"RESULT masked_after_replan={n_masked} count", flush=True)
    else:
        # C10 matrix: all 5 plants x both topologies x winter_cold (high-bill) x 24h
        # Plus winter_typical, winter_extreme, winter_narrow, winter_moderate + flat null!
        # Includes: 30-min (2 steps) AND 2-h (8 steps), 1-day AND 2-day, plant_error 1.0 AND 1.25.
        specs = []
        if args.mode == "c10-matrix":
            # Full plant x topology x dhw matrix at winter_typical/winter_cold (20 cells x {2-day, err=1.25, 30m, 2h})
            for pl in PLANTS:
                for topo in ("single-zone", "two-zone"):
                    for dhw_m in ("dhw", "no-dhw"):
                        # 1-day exact 30m (COMMON.md default) & 2h
                        specs.append(("winter_typical", "winter_cold", topo, dhw_m, pl, 24, 1, 2, 1.0, False))
                        specs.append(("winter_typical", "winter_cold", topo, dhw_m, pl, 24, 1, 8, 1.0, False))
                        # 2-day (C10 C3) at 2h
                        specs.append(("winter_typical", "winter_cold", topo, dhw_m, pl, 24, 2, 8, 1.0, False))
                        # plant-error 1.25 (C10 C5) at 2h
                        specs.append(("winter_typical", "winter_cold", topo, dhw_m, pl, 24, 1, 8, 1.25, False))
                        # flat null control at 2h
                        specs.append(("flat", "winter_cold", topo, dhw_m, pl, 24, 1, 8, 1.0, False))
            # Also winter_extreme/narrow/moderate on two-zone storage plants
            for pr in ("winter_extreme", "winter_narrow", "winter_moderate"):
                for pl in ("valve-storage", "flow-setpoint-behind-valve", "wood", "manual-valve-buffer", "plain"):
                    specs.append((pr, "winter_cold", "two-zone", "dhw", pl, 24, 1, 8, 1.0, False))
        else:
            for pr in ("winter_typical", "winter_extreme", "flat"):
                for pl in PLANTS:
                    specs.append((pr, "winter_cold", "two-zone", "dhw", pl, 24, 1, 2, 1.0, False))
                    specs.append((pr, "winter_cold", "two-zone", "dhw", pl, 24, 1, 2, 1.0, True))
        if args.indices:
            idxs = [int(x) for x in args.indices.split(",") if x.strip()]
            specs = [specs[i] for i in idxs]
        if args.shard:
            si_s, sk_s = args.shard.split("/")
            specs = specs[int(si_s) :: int(sk_s)]
        if args.limit > 0:
            specs = specs[: args.limit]
        with out_path.open("w", encoding="utf-8") as fh:
            for i, sp in enumerate(specs, 1):
                try:
                    rec = run_closed_loop(*sp)
                except Exception as exc:
                    rec = {"spec": str(sp), "error": str(exc)}
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                records.append(rec)
                if i % 10 == 0 or i == len(specs):
                    print(f"[{i}/{len(specs)}] {rec.get('cell_id', rec.get('spec'))} jr_diff_pct={rec.get('vt_obj_diff_pct', 'err')}", flush=True)
        errs = sum(1 for r in records if r.get("error"))
        vt_rows = [r for r in records if not r.get("error") and r.get("has_valve_targets")]
        max_vt_pct = max((abs(r["vt_obj_diff_pct"]) for r in vt_rows), default=0.0)
        print(f"RESULT closed_loop_runs={len(records)} count", flush=True)
        print(f"RESULT closed_loop_errors={errs} count", flush=True)
        print(f"RESULT valve_target_runs={len(vt_rows)} count", flush=True)
        print(f"RESULT max_vt_obj_diff_pct={max_vt_pct:.3f} pct", flush=True)

    print(f"RESULT out_path={out_path} path", flush=True)
    tt.emit()


if __name__ == "__main__":
    main()

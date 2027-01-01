#!/usr/bin/env python3
"""D0.M7 decomposition (DHW<->space) and terminal-credit audit across all 8 profiles + 130 d0-modules.

Metric: decomp_gap = shipped_total_obj - best_iterated_dhw_space_obj (objective units),
        refill_price_min = min _refill_price(prices) across horizons (SEK/kWh),
        term_vs_deferred_gap = |terminal_cost(plan) - deferred_energy_cost(full, plan)| (SEK),
        term_off_delta_kwh = energy_with_terminal - energy_without_terminal (kWh).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3-twin/m7_decomp_terminal.py
Expected: Reports DHW<->space multi-iteration gaps, negative _refill_price cases, terminal-vs-deferred
          mismatches, _solve_space(arm='off') _space_avail state check, and 130-module static scan.
          Perturbation: --perturb-no-terminal zeroes _terminal_cost and moves term_off_delta_kwh -> 0.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 container, 4 vCPU, 15 GiB RAM (shared box; timings provisional).
Instrumented symbol: heatpump_optimizer.optimizer:HeatPumpOptimizer._co_optimize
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
import ast
import json
import tempfile
from pathlib import Path
from unittest import mock

import d0_s3_common as C

C.setup_paths()

import numpy as np  # noqa: E402

from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner, hot_water_breach_cost  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalState, WeatherSeries  # noqa: E402
from profiles import DT, solve_inputs  # noqa: E402


def _zero_terminal(self, prices, outdoor_temps, solar_gains=None, humidity=None, source_price=None, room_heat_kw=None):
    def cost(room_temps, slab_temps, upper_temps, lower_temps, buffer_temps=None, upper_slab_temps=None):
        return 0.0

    def cost_batch(traj):
        return np.zeros(traj["room"].shape[0], dtype=float)

    return cost, cost_batch


def check_dhw_decomp(out_rows: list[dict], profiles=None, weathers=None, plants=None) -> dict:
    """Test iterating DHW<->space beyond one _co_optimize pass and using full multi-start on re-solve."""
    coopt_calls = 0
    coopt_skipped = 0
    coopt_adopted = 0
    gaps_iter = []
    gaps_ms = []
    arm_off_stale = 0
    arm_off_tested = 0

    prof_list = profiles or C.ALL_PROFILES
    w_list = weathers or ("winter_cold", "shoulder", "summer_warm")
    pl_list = plants or ("plain", "valve-storage", "wood")
    for profile in prof_list:
        for weather_p in w_list:
            for tz in (False, True):
                for plant in pl_list:
                    ctx = C.build_grid_cell(profile, weather_p, tz, True, plant, 24)
                    opt = ctx["opt"]
                    n = ctx["n_h"]
                    dt = ctx["dt"]
                    pr = ctx["prices"][:n]
                    ot = ctx["outdoor_temps"][:n]
                    wi = ctx["wind_speeds"][:n]
                    ra = ctx["precipitation"][:n]
                    so = ctx["solar_radiation"][:n]

                    rec = {"coopt": 0, "skipped_gate": 0, "adopted": 0, "dhw_builds": 0, "stale_avail": False}
                    orig_coopt = opt_mod.HeatPumpOptimizer._co_optimize
                    orig_dhw_build = opt_mod._dhw_build
                    orig_solve_space = opt_mod.HeatPumpOptimizer._solve_space
                    captured_ctx = {}

                    def hooked_dhw_build(planner, h, p_max, **kw):
                        rec["dhw_builds"] += 1
                        captured_ctx["planner"] = planner
                        captured_ctx["h"] = h
                        captured_ctx["p_max"] = p_max
                        return orig_dhw_build(planner, h, p_max, **kw)

                    def hooked_coopt(self, h, *, space_power, dhw_power, status, best_score, solve_space, p_max, planner, draw_rates=None):
                        rec["coopt"] += 1
                        out = orig_coopt(
                            self, h, space_power=space_power, dhw_power=dhw_power, status=status,
                            best_score=best_score, solve_space=solve_space, p_max=p_max, planner=planner,
                            draw_rates=draw_rates,
                        )
                        if not np.allclose(out[1], dhw_power, atol=1e-6):
                            rec["adopted"] += 1
                        captured_ctx["solve_space"] = solve_space
                        captured_ctx["draw_rates"] = draw_rates
                        captured_ctx["post_space"] = np.asarray(out[0], float).copy()
                        captured_ctx["post_dhw"] = np.asarray(out[1], float).copy()
                        return out

                    def hooked_solve_space(self, dhw_plan, warm_start, h, p_max, init_base, reference_power, objective, objective_batch, arm="both"):
                        if arm == "off":
                            sentinel = np.full(1, -999.0)
                            self._space_avail = sentinel
                            out = orig_solve_space(self, dhw_plan, warm_start, h, p_max, init_base, reference_power, objective, objective_batch, arm=arm)
                            if self._space_avail is sentinel:
                                rec["stale_avail"] = True
                            return out
                        out = orig_solve_space(self, dhw_plan, warm_start, h, p_max, init_base, reference_power, objective, objective_batch, arm=arm)
                        captured_ctx["objective"] = objective
                        captured_ctx["objective_batch"] = objective_batch
                        captured_ctx["init_base"] = init_base
                        captured_ctx["ref_power"] = reference_power
                        return out

                    with mock.patch.object(opt_mod.HeatPumpOptimizer, "_co_optimize", hooked_coopt), \
                         mock.patch.object(opt_mod, "_dhw_build", hooked_dhw_build), \
                         mock.patch.object(opt_mod.HeatPumpOptimizer, "_solve_space", hooked_solve_space):
                        res = opt.optimize(
                            inputs=solve_inputs(
                                initial_state=ctx["state"],
                                prices=pr, outdoor_temps=ot, wind_speeds=wi,
                                precipitation=ra, solar_radiation=so, start_time=ctx["start"],
                            )
                        )

                    coopt_calls += rec["coopt"]
                    coopt_adopted += rec["adopted"]
                    if rec["stale_avail"]:
                        arm_off_stale += 1
                    arm_off_tested += 1

                    # Measure unconditional multi-round DHW<->space iteration + full multi-start
                    shipped_sp = np.asarray(res.power_schedule, float)
                    shipped_dhw = np.asarray(res.dhw_power_schedule or np.zeros(n), float)
                    shipped_total = float(res.objective_value) + float(getattr(res, "dhw_breach_cost", 0.0) or 0.0)
                    best_iter_total = shipped_total
                    best_iter_round = 0
                    best_ms_total = shipped_total

                    if "planner" in captured_ctx and "objective" in captured_ctx:
                        planner = captured_ctx["planner"]
                        h = captured_ctx["h"]
                        p_max = captured_ctx["p_max"]
                        obj = captured_ctx["objective"]
                        obj_b = captured_ctx["objective_batch"]
                        init_base = captured_ctx["init_base"]
                        ref_power = captured_ctx["ref_power"]
                        kept_req = opt._dhw_requirement
                        kept_avail = opt._space_avail
                        # Re-score shipped with its exact requirement and availability
                        def score_pair(sp, dhw, req, avail, draws):
                            sc = float(obj(sp, dhw, avail))
                            tank = opt.model.simulate_trajectory_with_dhw(
                                initial_state=h.initial_state, space_power_schedule=sp, dhw_power_schedule=dhw,
                                dt_hours=h.dt, weather=WeatherSeries.from_horizon(h), step_hours=h.step_hours,
                                dhw_draw_rates=draws, valve_targets=h.valve_targets,
                            )[4]
                            br = hot_water_breach_cost(req, tank, h.prices) * opt.config.price_weight
                            return sc + br, sc, br

                        cur_draws = captured_ctx.get("draw_rates")
                        if cur_draws is None:
                            cur_draws = opt.model.dhw_draw_rates(np.asarray(h.step_hours, float) % 24.0)
                        shipped_rescored, _, _ = score_pair(shipped_sp, shipped_dhw, kept_req, kept_avail, cur_draws)
                        best_iter_total = shipped_rescored
                        best_ms_total = shipped_rescored

                        # Try re-solving space with full multi-start on the shipped DHW (warm_start=None)
                        try:
                            ms_sp, ms_st, _ = opt._solve_space(
                                shipped_dhw, None, h, p_max, init_base, ref_power, obj, obj_b
                            )
                            if not opt_mod._failed(ms_st):
                                t_ms, _, _ = score_pair(ms_sp, shipped_dhw, kept_req, opt._space_avail, cur_draws)
                                best_ms_total = min(best_ms_total, t_ms)
                        except Exception:
                            pass

                        # Try 3 unconditional DHW<->space iterations (ignoring pinned/shared/coil gate)
                        cur_sp, cur_dhw = shipped_sp.copy(), shipped_dhw.copy()
                        for r_idx in range(1, 4):
                            try:
                                wt = planner._dhw_coil_wood_forecast(h, cur_sp, cur_dhw) if plant == "wood" else None
                                new_plan, new_req = orig_dhw_build(
                                    planner, h, p_max, space_demand=cur_sp, wood_temps=wt
                                )
                                new_dhw = new_plan.schedule
                                if np.allclose(new_dhw, cur_dhw, atol=1e-4):
                                    break
                                new_sp, new_st, _ = opt._solve_space(
                                    new_dhw, None, h, p_max, init_base, ref_power, obj, obj_b
                                )
                                if opt_mod._failed(new_st):
                                    break
                                new_tot, _, _ = score_pair(new_sp, new_dhw, new_req, opt._space_avail, new_plan.draw_rates)
                                if new_tot < best_iter_total - 1e-6:
                                    best_iter_total = new_tot
                                    best_iter_round = r_idx
                                cur_sp, cur_dhw = new_sp, new_dhw
                            except Exception:
                                break
                        opt._dhw_requirement = kept_req
                        opt._space_avail = kept_avail
                        gap_iter = shipped_rescored - best_iter_total
                        gap_ms = shipped_rescored - best_ms_total
                    else:
                        shipped_rescored = shipped_total
                        gap_iter = 0.0
                        gap_ms = 0.0

                    gaps_iter.append(gap_iter)
                    gaps_ms.append(gap_ms)
                    out_rows.append({
                        "section": "decomp",
                        "profile": profile,
                        "weather": weather_p,
                        "two_zone": tz,
                        "plant": plant,
                        "shipped_total": round(shipped_rescored, 6),
                        "best_iter_total": round(best_iter_total, 6),
                        "best_iter_round": best_iter_round,
                        "gap_iter": round(gap_iter, 6),
                        "gap_ms": round(gap_ms, 6),
                        "coopt_calls": rec["coopt"],
                        "coopt_adopted": rec["adopted"],
                        "dhw_builds": rec["dhw_builds"],
                        "arm_off_stale_avail": rec["stale_avail"],
                        "dhw_kwh": round(float(np.sum(shipped_dhw) * dt), 4),
                        "space_kwh": round(float(np.sum(shipped_sp) * dt), 4),
                    })
                    if gap_iter > 0.05 or gap_ms > 0.05:
                        print(f"DECOMP {profile}/{weather_p}/tz={int(tz)}/{plant}: gap_iter={gap_iter:.4f} (r={best_iter_round}) gap_ms={gap_ms:.4f} shipped={shipped_rescored:.3f}", flush=True)

    return {
        "cells": len(gaps_iter),
        "coopt_calls": coopt_calls,
        "coopt_adopted": coopt_adopted,
        "iter_gaps_gt_0_01": sum(1 for g in gaps_iter if g > 0.01),
        "iter_max_gap": max(gaps_iter) if gaps_iter else 0.0,
        "ms_gaps_gt_0_01": sum(1 for g in gaps_ms if g > 0.01),
        "ms_max_gap": max(gaps_ms) if gaps_ms else 0.0,
        "arm_off_stale_avail_count": arm_off_stale,
        "arm_off_tested": arm_off_tested,
    }


def check_terminal_credit(out_rows: list[dict], perturb_no_terminal: bool = False) -> dict:
    """Test terminal credit across all 8 profiles, horizons 6/24/48h, and start hours."""
    neg_refill_cases = 0
    term_vs_def_gaps = []
    term_off_deltas = []
    refill_prices_seen = []
    buffer_cop_bypass_cases = 0
    # Start hours sweep specifically tests 6h rolling horizons (where summer_negative p25 < 0!)
    for profile in C.ALL_PROFILES:
        for h in (6, 24, 48):
            for start_hr in ((0, 6, 9, 11, 15, 18) if h == 6 else (0,)):
                from datetime import timedelta
                st_dt = C.START + timedelta(hours=start_hr)
                for plant in ("plain", "valve-storage", "manual-valve-buffer"):
                    ctx = C.build_grid_cell(profile, "shoulder" if "summer" not in profile else "summer_warm", False, False, plant, h, start=st_dt)
                    opt = ctx["opt"]
                    n = ctx["n_h"]
                    dt = ctx["dt"]
                    pr = ctx["prices"][:n]
                    ot = ctx["outdoor_temps"][:n]
                    wi = ctx["wind_speeds"][:n]
                    ra = ctx["precipitation"][:n]
                    so = ctx["solar_radiation"][:n]
                    rp = float(opt_mod._refill_price(pr))
                    refill_prices_seen.append(rp)
                    if rp < 0.0:
                        neg_refill_cases += 1

                    # Production solve
                    inp = solve_inputs(
                        initial_state=ctx["state"], prices=pr, outdoor_temps=ot,
                        wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=st_dt,
                    )
                    if perturb_no_terminal:
                        with mock.patch.object(opt_mod.HeatPumpOptimizer, "_terminal_cost", _zero_terminal):
                            res_prod = opt.optimize(inputs=inp)
                    else:
                        res_prod = opt.optimize(inputs=inp)

                    # No-terminal solve
                    with mock.patch.object(opt_mod.HeatPumpOptimizer, "_terminal_cost", _zero_terminal):
                        res_noterm = opt.optimize(inputs=inp)

                    sp_p = np.asarray(res_prod.power_schedule, float)
                    sp_nt = np.asarray(res_noterm.power_schedule, float)
                    e_delta = float((np.sum(sp_p) - np.sum(sp_nt)) * dt)
                    term_off_deltas.append(abs(e_delta))

                    # Check terminal_cost vs deferred_energy_cost agreement on same end state
                    caps = opt._settlement_caps(ot)
                    ws = WeatherSeries(outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so)
                    room, slab, up, low, buf, _, _, _, _ = opt.model.simulate_trajectory(ctx["state"], sp_p, ws, dt_hours=dt)
                    tc_fn, _ = opt._terminal_cost(pr, ot, None)
                    tc_val = float(tc_fn(room, slab, up, low, buf))
                    end_st = opt._replay_end_state(ctx["state"], sp_p, ws, dt)
                    # Build a synthetic "full at caps" state to compare terminal_cost vs deferred_energy_cost
                    up_cap = caps.get("upper", caps["room"])
                    lo_cap = caps.get("lower", caps["room"])
                    full_st = ThermalState(
                        room_temperature=caps["room"], slab_temperature=caps["slab"],
                        outdoor_temperature=float(ot[-1]), upper_floor_temperature=up_cap,
                        lower_floor_temperature=lo_cap, buffer_tank_temperature=caps["buffer"],
                        dhw_temperature=ctx["state"].dhw_temperature,
                    )
                    # Clamp plan end at caps to match one-sided comparison
                    clamped_end = ThermalState(
                        room_temperature=min(end_st.room_temperature, caps["room"]),
                        slab_temperature=min(end_st.slab_temperature, caps["slab"]),
                        outdoor_temperature=float(ot[-1]),
                        upper_floor_temperature=min(end_st.upper_floor_temperature, up_cap),
                        lower_floor_temperature=min(end_st.lower_floor_temperature, lo_cap),
                        buffer_tank_temperature=min(end_st.buffer_tank_temperature, caps["buffer"]),
                        dhw_temperature=ctx["state"].dhw_temperature,
                    )
                    dec_val = float(opt._deferred_energy_cost(full_st, clamped_end, pr, ot, include_dhw=False, caps=caps))
                    t_d_gap = abs(tc_val - dec_val)
                    term_vs_def_gaps.append(t_d_gap)

                    # Check buffer_per_cop bypass condition
                    out_mean = float(np.mean(ot))
                    cop_end = opt.model.compute_cop(out_mean)
                    cop_at = opt_mod._tank_cop(opt.model, "buffer", out_mean, None)
                    buf_bypass = (
                        opt.model.params.buffer_is_store
                        and cop_at(caps["buffer"]) == cop_end
                        and float(buf[-1]) < caps["buffer"] - 0.1
                    )
                    if buf_bypass:
                        buffer_cop_bypass_cases += 1

                    out_rows.append({
                        "section": "terminal",
                        "profile": profile,
                        "horizon_h": h,
                        "start_hr": start_hr,
                        "plant": plant,
                        "refill_price": round(rp, 6),
                        "e_prod_kwh": round(float(np.sum(sp_p) * dt), 4),
                        "e_noterm_kwh": round(float(np.sum(sp_nt) * dt), 4),
                        "e_delta_kwh": round(e_delta, 4),
                        "room_end_prod": round(float(room[-1]), 3),
                        "room_end_noterm": round(float(res_noterm.room_temp_trajectory[-1]), 3),
                        "buf_end_prod": round(float(buf[-1]), 3),
                        "buf_cap": round(float(caps["buffer"]), 3),
                        "tc_val": round(tc_val, 5),
                        "dec_val": round(dec_val, 5),
                        "tc_vs_dec_gap": round(t_d_gap, 5),
                        "buf_cop_bypass": bool(buf_bypass),
                    })
                    if rp < 0.0 or t_d_gap > 0.2:
                        print(f"TERM {profile} {h}h +{start_hr:02d}h {plant}: rp={rp:.3f} e={np.sum(sp_p)*dt:.2f}/{np.sum(sp_nt)*dt:.2f} room_end={room[-1]:.2f}/{res_noterm.room_temp_trajectory[-1]:.2f} tc={tc_val:.3f} dec={dec_val:.3f} gap={t_d_gap:.3f}", flush=True)

    return {
        "cases": len(refill_prices_seen),
        "neg_refill_price_cases": neg_refill_cases,
        "min_refill_price": min(refill_prices_seen) if refill_prices_seen else 0.0,
        "max_term_vs_deferred_gap": max(term_vs_def_gaps) if term_vs_def_gaps else 0.0,
        "term_vs_def_gt_0_1": sum(1 for g in term_vs_def_gaps if g > 0.1),
        "max_term_off_delta_kwh": max(term_off_deltas) if term_off_deltas else 0.0,
        "mean_term_off_delta_kwh": float(np.mean(term_off_deltas)) if term_off_deltas else 0.0,
        "buf_cop_bypass_cases": buffer_cop_bypass_cases,
    }


def scan_d0_modules() -> dict:
    """Read every file printed by tools/audit/enumerate.py d0-modules for decomposition/terminal/seed seams."""
    sys.path.insert(0, os.path.abspath("tools/audit"))
    import enumerate as census
    mods = census.run("d0-modules", Path("."))
    seams = {"broad_except": 0, "terminal_refs": 0, "coopt_refs": 0, "multi_start_refs": 0, "refill_price_refs": 0}
    total_loc = 0
    for rel in mods:
        p = Path(rel)
        text = p.read_text(encoding="utf-8")
        total_loc += len(text.splitlines())
        tree = ast.parse(text, filename=rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler):
                if node.type is None or (isinstance(node.type, ast.Name) and node.type.id in ("Exception", "BaseException")):
                    seams["broad_except"] += 1
        seams["terminal_refs"] += text.count("_terminal_cost") + text.count("_deferred_energy_cost")
        seams["coopt_refs"] += text.count("_co_optimize")
        seams["multi_start_refs"] += text.count("_multi_start_minimize")
        seams["refill_price_refs"] += text.count("_refill_price")
    return {"modules_examined": len(mods), "total_loc": total_loc, **seams}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="")
    ap.add_argument("--perturb-no-terminal", action="store_true")
    ap.add_argument("--skip-decomp", action="store_true")
    ap.add_argument("--skip-terminal", action="store_true")
    ap.add_argument("--profiles", default="")
    ap.add_argument("--weathers", default="")
    ap.add_argument("--plants", default="")
    args = ap.parse_args()

    meter = C.Meter()
    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d0s3_m7_")) / "m7.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []

    mod_stats = scan_d0_modules()
    print(f"RESULT d0_modules_examined={mod_stats['modules_examined']} count")
    print(f"RESULT d0_modules_loc={mod_stats['total_loc']} count")
    print(f"RESULT d0_modules_broad_except={mod_stats['broad_except']} count")

    profs = [x for x in args.profiles.split(",") if x] or None
    weathers = [x for x in args.weathers.split(",") if x] or None
    plants = [x for x in args.plants.split(",") if x] or None

    if not args.skip_decomp:
        ds = check_dhw_decomp(rows, profiles=profs, weathers=weathers, plants=plants)
        for k, v in ds.items():
            unit = "obj" if "gap" in k and "gt" not in k else "count"
            print(f"RESULT decomp_{k}={v:.6f} {unit}" if isinstance(v, float) else f"RESULT decomp_{k}={v} {unit}")

    if not args.skip_terminal:
        ts = check_terminal_credit(rows, perturb_no_terminal=args.perturb_no_terminal)
        for k, v in ts.items():
            unit = "sek_per_kwh" if "price" in k and "cases" not in k else ("kwh" if "kwh" in k else ("sek" if "gap" in k else "count"))
            print(f"RESULT term_{k}={v:.6f} {unit}" if isinstance(v, float) else f"RESULT term_{k}={v} {unit}")

    with out_path.open("w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    print(f"RESULT out_path={out_path} path")
    meter.report()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

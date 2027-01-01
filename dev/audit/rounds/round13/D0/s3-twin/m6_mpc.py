#!/usr/bin/env python3
"""D0.M6 MPC masking, one-replan test (C11), coordinator loops (C1..C9), and Jr valve-target attribution (C10).

Metric: masked_diff_sek = realised_bill_prod - realised_bill_challenger (SEK/window),
        jr_vt_diff_pct = 100 * (jr_no_vt - jr_with_vt) / max(abs(jr_with_vt), 1e-6).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3-twin/m6_mpc.py --workers 2
Expected: Reports step-0 action diffs, one-replan masking on C1..C9 and 24 coord cells,
          30-min vs 2-h closed-loop runs (1-day, 2-day, plant_error=1.25), and exact Jr attribution
          with vs without executed valve_targets on valve-storage and flow-setpoint-behind-valve.
          Perturbation: --plant-error 1.25 shifts realised bill and model gap upward.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 container, 4 vCPU, 15 GiB RAM (shared box; timings provisional).
Instrumented symbol: heatpump_optimizer.optimizer:HeatPumpOptimizer.optimize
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
from datetime import timedelta
from pathlib import Path
from unittest import mock

import d0_s3_common as C

C.setup_paths()

import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries  # noqa: E402
from profiles import DT, solve_inputs  # noqa: E402

REDISPATCH_COORD = (
    "coord_two_zone/summer_negative",  # C1
    "coord_minimal/shoulder",          # C2
    "coord_dhw/shoulder",              # C3
    "coord_minimal/summer_negative",   # C4
    "coord_dhw/summer_negative",       # C5
    "coord_all_features/summer_typical",   # C6
    "coord_all_features/summer_negative",  # C7
    "coord_dhw/flat",                  # C8
    "coord_all_features/flat",         # C9
)


def _best_challenger_for_step(opt, ctx, st, pr, ot, wi, ra, so, hum, pv_use, start_dt):
    """Run optimize() capturing _multi_start_minimize and return (prod_res, best_x, best_gap, step0_diff)."""
    captured = []
    orig_ms = opt_mod._multi_start_minimize

    def hooked(objective, candidates, bounds, args=(), maxiter=300, batch_objective=None, move_starts=None, free_batch=None):
        kw = {}
        if move_starts is not None:
            kw["move_starts"] = move_starts
        if free_batch is not None:
            kw["free_batch"] = free_batch
        res = orig_ms(objective, candidates, bounds, args=args, maxiter=maxiter, batch_objective=batch_objective, **kw)
        captured.append((objective, batch_objective, list(bounds), args, np.asarray(res.x, float).copy(), float(res.fun)))
        return res

    with mock.patch.object(opt_mod, "_multi_start_minimize", hooked):
        res = opt.optimize(
            inputs=solve_inputs(
                initial_state=st, prices=pr, outdoor_temps=ot, wind_speeds=wi,
                precipitation=ra, solar_radiation=so, humidity=hum, pv_surplus=pv_use,
                start_time=start_dt,
            )
        )
    best_gap = 0.0
    best_x = np.asarray(res.power_schedule, float).copy()
    best_name = "prod"
    if captured:
        obj, batch_obj, bounds, args, prod_x, prod_fun = captured[-1]
        lo = np.array([b[0] for b in bounds], float)
        hi = np.array([b[1] for b in bounds], float)
        n = len(lo)
        order = np.argsort(pr[:n], kind="stable")
        prod_e = float(np.sum(prod_x) * DT)
        cands = [("all_off", lo.copy()), ("all_hi", hi.copy())]
        neg = pr[:n] < 0.0
        if bool(np.any(neg)):
            nx = lo.copy()
            nx[neg] = hi[neg]
            cands.append(("neg_max", nx))
        for m in (0.25, 0.5, 0.75, 1.0, 1.25):
            rem = prod_e * m
            x = lo.copy()
            for idx in order:
                room = hi[idx] - lo[idx]
                if room <= 0:
                    continue
                take = min(room, rem / DT)
                x[idx] += take
                rem -= take * DT
                if rem <= 1e-12:
                    break
            cands.append((f"bb_{m:.2f}", x))
        X = np.array([np.clip(x, lo, hi) for _, x in cands], float)
        use_batch = batch_obj is not None and opt_mod._bounds_supported_by_batch(bounds)
        if use_batch:
            vals = np.asarray(batch_obj(X, *args), float)
            prod_r = float(batch_obj(prod_x[None], *args)[0])
        else:
            vals = np.array([float(obj(r, *args)) for r in X], float)
            prod_r = float(obj(prod_x, *args))
        if np.isfinite(prod_r):
            prod_fun = prod_r
        bi = int(np.argmin(vals))
        cand_x, cand_v, cand_nm = X[bi].copy(), float(vals[bi]), cands[bi][0]
        # Polish both prod_x and best candidate
        for nm, sx in (("polish_prod", prod_x), (f"polish_{cand_nm}", cand_x)):
            try:
                if use_batch:
                    jf = opt_mod._fused_value_and_gradient(batch_obj, bounds, opt_mod._LBFGSB_FD_EPS)
                    r = opt_mod._unit_stride_minimize(jf, sx, args=args, method="L-BFGS-B", jac=True, bounds=bounds, options={"maxiter": 600, "maxfun": 30000})
                    rx = np.clip(np.asarray(r.x, float), lo, hi)
                    rf = float(batch_obj(rx[None], *args)[0])
                else:
                    r = minimize(obj, sx, args=args, method="L-BFGS-B", bounds=bounds, options={"maxiter": 600, "maxfun": 30000})
                    rx = np.clip(np.asarray(r.x, float), lo, hi)
                    rf = float(obj(rx, *args))
                if np.isfinite(rf) and rf < cand_v:
                    cand_v, cand_x, cand_nm = rf, rx, nm
            except Exception:
                pass
        if cand_v < prod_fun - 1e-6:
            best_gap = prod_fun - cand_v
            best_x = cand_x
            best_name = cand_nm
    return res, best_x, best_gap, best_name


def _step_plant(model, st, sp, dp, ot, wi, ra, so, hum, sh, vt=None):
    ws = WeatherSeries(
        outdoor_temps=np.array([ot], float),
        wind_speeds=np.array([wi], float),
        precipitation=np.array([ra], float),
        solar_radiation=np.array([so], float),
        humidity=None if hum is None else np.array([hum], float),
    )
    vt_a = None if vt is None else np.array([vt], float)
    if model.params.dhw_enabled:
        r, sl, u, lw, tk, buf, wd, _, _ = model.simulate_trajectory_with_dhw(
            initial_state=st,
            space_power_schedule=np.array([sp], float),
            dhw_power_schedule=np.array([dp], float),
            weather=ws,
            step_hours=np.array([sh], float),
            dt_hours=DT,
            valve_targets=vt_a,
        )
    else:
        r, sl, u, lw, buf, _, wd, _, _ = model.simulate_trajectory(
            initial_state=st,
            power_schedule=np.array([sp], float),
            weather=ws,
            dt_hours=DT,
            valve_targets=vt_a,
        )
        tk = [st.dhw_temperature, st.dhw_temperature]
    return ThermalState(
        room_temperature=float(r[-1]),
        slab_temperature=float(sl[-1]),
        outdoor_temperature=float(ot),
        upper_floor_temperature=float(u[-1]),
        lower_floor_temperature=float(lw[-1]),
        dhw_temperature=float(tk[-1]),
        buffer_tank_temperature=float(buf[-1]),
        wood_tank_temperature=float(wd[-1]) if wd is not None else st.wood_tank_temperature,
        dhw_hours_since_legionella=(0.0 if float(tk[-1]) >= model.params.dhw_legionella_temp - 1.0 else (st.dhw_hours_since_legionella or 0.0) + DT),
    )


def run_coord_replan(task: tuple[str, float]) -> dict:
    """C1..C9 + all 24 coord cells: step-0 diff and one-replan masking test."""
    cell, replan_h = task
    scen, price_p = cell.split("/")
    ctx = C.build_coord_cell(scen, price_p, days=2)
    n = ctx["n_h"]
    pr, ot, wi, ra, so = ctx["prices"], ctx["outdoor_temps"], ctx["wind_speeds"], ctx["precipitation"], ctx["solar_radiation"]
    hum = ctx.get("humidity")
    pv = ctx.get("pv_surplus")
    opt = ctx["opt"]
    model = ctx["model"]

    res0, best_x0, gap0, bname = _best_challenger_for_step(
        opt, ctx, ctx["state"], pr[:n], ot[:n], wi[:n], ra[:n], so[:n],
        None if hum is None else hum[:n], None if pv is None else pv[:n], ctx["start"],
    )
    sp0_prod = float(res0.power_schedule[0])
    sp0_best = float(best_x0[0])
    dp0 = float(res0.dhw_power_schedule[0]) if res0.dhw_power_schedule else 0.0
    vt0 = float(res0.valve_target_schedule[0]) if res0.valve_target_schedule else None
    step0_diff = abs(sp0_prod - sp0_best)

    # One-replan masking test: advance 1 step (and 1 replan block) from prod vs challenger, then re-plan
    replan_steps = max(1, int(round(replan_h / DT)))
    st_p = ctx["state"]
    st_c = ctx["state"]
    cost_p = 0.0
    cost_c = 0.0
    for k in range(replan_steps):
        sp_p = float(res0.power_schedule[k])
        sp_c = float(best_x0[k]) if k < len(best_x0) else sp_p
        dp_k = float(res0.dhw_power_schedule[k]) if res0.dhw_power_schedule else 0.0
        vt_k = float(res0.valve_target_schedule[k]) if res0.valve_target_schedule else None
        sh = (ctx["start"] + timedelta(hours=k * DT)).hour + (ctx["start"] + timedelta(hours=k * DT)).minute / 60.0
        h_k = None if hum is None else float(hum[k])
        st_p = _step_plant(model, st_p, sp_p, dp_k, ot[k], wi[k], ra[k], so[k], h_k, sh, vt_k)
        st_c = _step_plant(model, st_c, sp_c, dp_k, ot[k], wi[k], ra[k], so[k], h_k, sh, vt_k)
        cost_p += (sp_p + dp_k) * float(pr[k]) * DT
        cost_c += (sp_c + dp_k) * float(pr[k]) * DT

    # Re-plan at k = replan_steps from both resulting states
    k = replan_steps
    s = slice(k, k + n)
    t_k = ctx["start"] + timedelta(hours=k * DT)
    rp_p = opt.optimize(inputs=solve_inputs(
        initial_state=st_p, prices=pr[s], outdoor_temps=ot[s], wind_speeds=wi[s],
        precipitation=ra[s], solar_radiation=so[s],
        humidity=None if hum is None else hum[s], pv_surplus=None if pv is None else pv[s], start_time=t_k,
    ))
    rp_c = opt.optimize(inputs=solve_inputs(
        initial_state=st_c, prices=pr[s], outdoor_temps=ot[s], wind_speeds=wi[s],
        precipitation=ra[s], solar_radiation=so[s],
        humidity=None if hum is None else hum[s], pv_surplus=None if pv is None else pv[s], start_time=t_k,
    ))
    replan_s0_diff = abs(float(rp_p.power_schedule[0]) - float(rp_c.power_schedule[0]))
    replan_room_diff = abs(st_p.room_temperature - st_c.room_temperature)
    return {
        "section": "coord_replan",
        "cell": cell,
        "replan_h": replan_h,
        "obj_gap0": round(gap0, 6),
        "best_name": bname,
        "step0_prod": round(sp0_prod, 5),
        "step0_best": round(sp0_best, 5),
        "step0_diff": round(step0_diff, 5),
        "cost_first_block_prod": round(cost_p, 5),
        "cost_first_block_chal": round(cost_c, 5),
        "replan_s0_diff": round(replan_s0_diff, 5),
        "replan_room_diff": round(replan_room_diff, 5),
        "masked_at_step0": bool(step0_diff <= 1e-3),
    }


def run_closed_loop_jr(task: tuple[str, int, float, float]) -> dict:
    """Closed-loop MPC run (1d/2d, plant_error 1.0/1.25, replan 0.5h/2.0h) + Jr valve-target attribution."""
    cell, days, plant_error, replan_h = task
    pp, wp, tz, dhw, plant, hh = C.parse_cell(cell)
    ctx = C.build_grid_cell(pp, wp, tz, dhw, plant, hh, days=days)
    T = int(days * 24 / DT)
    H = ctx["n_h"]
    every = max(1, int(round(replan_h / DT)))
    cfg = ctx["cfg"]
    pr, ot, wi, ra, so = ctx["prices"], ctx["outdoor_temps"], ctx["wind_speeds"], ctx["precipitation"], ctx["solar_radiation"]

    def make_params(scale):
        p = ThermalParameters.from_config(cfg)
        p.dhw_enabled = dhw
        p.heat_loss_coefficient *= scale
        p.upper_floor_heat_loss *= scale
        p.lower_floor_heat_loss *= scale
        return p

    plant_model = ThermalModel(make_params(plant_error))
    opt = HeatPumpOptimizer(ThermalModel(make_params(1.0)), ctx["opt_cfg"])

    st = ctx["state"]
    plan = None
    sp_exec, dp_exec, vt_exec = [], [], []
    vt_any = False
    for k in range(T):
        if k % every == 0:
            s = slice(k, k + H)
            plan = opt.optimize(inputs=solve_inputs(
                initial_state=st, prices=pr[s], outdoor_temps=ot[s], wind_speeds=wi[s],
                precipitation=ra[s], solar_radiation=so[s], start_time=C.START + timedelta(hours=k * DT),
            ))
        o = k % every
        sp = float(plan.power_schedule[o])
        dp = float(plan.dhw_power_schedule[o]) if plan.dhw_power_schedule else 0.0
        vt = float(plan.valve_target_schedule[o]) if plan.valve_target_schedule else None
        if vt is not None:
            vt_any = True
        sh = (C.START + timedelta(hours=k * DT)).hour + (C.START + timedelta(hours=k * DT)).minute / 60.0
        st = _step_plant(plant_model, st, sp, dp, ot[k], wi[k], ra[k], so[k], None, sh, vt)
        sp_exec.append(sp)
        dp_exec.append(dp)
        vt_exec.append(vt)

    sp_arr = np.array(sp_exec, float)
    dp_arr = np.array(dp_exec, float)
    default_vt = float(plant_model.params.mixing_valve_target or plant_model.params.comfort_ceiling)
    vt_arr = np.array([default_vt if v is None else v for v in vt_exec], float) if vt_any else None

    # Score realised schedule on a full-window optimizer objective WITH and WITHOUT executed valve_targets
    eval_cfg = type(ctx["opt_cfg"])(
        horizon_hours=days * 24, time_step_minutes=15,
        target_temp=cfg["target_temperature"], min_temp=cfg["min_temperature"], max_temp=cfg["max_temperature"],
    )
    eval_opt = HeatPumpOptimizer(plant_model, eval_cfg)
    captured_objs = []
    orig_so = opt_mod.HeatPumpOptimizer._solve_objectives

    def cap_so(self, h):
        out = orig_so(self, h)
        captured_objs.append((h, out[1]))
        return out

    def score_with_vt(vt_use):
        from dataclasses import replace as dc_replace
        captured_objs.clear()
        inp_eval = solve_inputs(
            initial_state=ctx["state"], prices=pr[:T], outdoor_temps=ot[:T],
            wind_speeds=wi[:T], precipitation=ra[:T], solar_radiation=so[:T],
            start_time=C.START,
        )
        # Capture without solving full multi-start by raising after capturing objective
        class _GotObj(Exception):
            pass
        def grab_so(self_opt, h):
            h2 = dc_replace(h, valve_targets=vt_use)
            out = orig_so(self_opt, h2)
            captured_objs.append((h2, out[1]))
            raise _GotObj()
        with mock.patch.object(opt_mod.HeatPumpOptimizer, "_solve_objectives", grab_so):
            try:
                eval_opt.optimize(inputs=inp_eval)
            except _GotObj:
                pass
        h, obj_fn = captured_objs[-1]
        return float(obj_fn(sp_arr, dp_arr if dhw else None))

    jr_no_vt = score_with_vt(None)
    jr_with_vt = score_with_vt(vt_arr) if vt_any else jr_no_vt
    jr_vt_diff = jr_no_vt - jr_with_vt
    jr_vt_diff_pct = 100.0 * jr_vt_diff / max(abs(jr_with_vt), 1e-6)
    bill_sek = float(np.sum((sp_arr + dp_arr) * pr[:T] * DT))
    # Count starts (> 0.05 kW transition)
    tot_p = sp_arr + dp_arr
    starts = int(np.sum((tot_p[1:] > 0.05) & (tot_p[:-1] <= 0.05)))
    return {
        "section": "closed_loop_jr",
        "cell": cell,
        "plant": plant,
        "profile": pp,
        "two_zone": tz,
        "days": days,
        "plant_error": plant_error,
        "replan_h": replan_h,
        "bill_sek": round(bill_sek, 4),
        "space_kwh": round(float(np.sum(sp_arr) * DT), 4),
        "dhw_kwh": round(float(np.sum(dp_arr) * DT), 4),
        "starts": starts,
        "has_valve_targets": bool(vt_any),
        "jr_no_vt": round(jr_no_vt, 4),
        "jr_with_vt": round(jr_with_vt, 4),
        "jr_vt_diff": round(jr_vt_diff, 4),
        "jr_vt_diff_pct": round(jr_vt_diff_pct, 3),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--plant-error", type=float, default=1.0)
    ap.add_argument("--out", default="")
    ap.add_argument("--skip-coord", action="store_true")
    ap.add_argument("--skip-loops", action="store_true")
    ap.add_argument("--fast-loops", action="store_true")
    args = ap.parse_args()

    meter = C.Meter()
    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d0s3_m6_")) / "m6.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rows = []

    if not args.skip_coord:
        from golden import coordinator_scenarios
        coord_tasks = []
        for scen in coordinator_scenarios():
            for pp in C.SEAT_PROFILES:
                coord_tasks.append((f"{scen}/{pp}", 2.0))
        # Also run 30-min cadence on all 9 redispatched cells C1..C9
        for cid in REDISPATCH_COORD:
            coord_tasks.append((cid, 0.5))
        with concurrent.futures.ProcessPoolExecutor(max_workers=max(1, args.workers)) as ex:
            for r in ex.map(run_coord_replan, coord_tasks, chunksize=1):
                rows.append(r)
                if r["obj_gap0"] > 0.01 or r["step0_diff"] > 1e-3:
                    print(f"COORD {r['cell']} rp={r['replan_h']}h gap0={r['obj_gap0']:.4f} s0diff={r['step0_diff']:.4f} rp_s0diff={r['replan_s0_diff']:.4f}", flush=True)

    if not args.skip_loops:
        # High-bill + valve-storage/flow-setpoint two-zone cells + 2-day & plant_error=1.25 loops (C10)
        loop_tasks = []
        high_cells = [
            "shoulder/shoulder/two-zone/dhw/valve-storage/24h",
            "shoulder/shoulder/two-zone/dhw/flow-setpoint-behind-valve/24h",
            "shoulder/shoulder/two-zone/dhw/manual-valve-buffer/24h",
            "shoulder/shoulder/two-zone/dhw/plain/24h",
            "shoulder/winter_cold/two-zone/dhw/valve-storage/24h",
            "shoulder/winter_cold/two-zone/dhw/flow-setpoint-behind-valve/24h",
            "summer_negative/shoulder/two-zone/dhw/valve-storage/24h",
            "summer_negative/shoulder/two-zone/dhw/flow-setpoint-behind-valve/24h",
            "summer_typical/shoulder/two-zone/dhw/valve-storage/24h",
            "flat/shoulder/two-zone/dhw/valve-storage/24h",
            "flat/shoulder/two-zone/dhw/flow-setpoint-behind-valve/24h",
            "shoulder/winter_cold/single-zone/dhw/wood/24h",
            "shoulder/winter_cold/two-zone/dhw/wood/24h",
        ]
        if args.fast_loops:
            # Core C10 coverage: valve-storage/flow-setpoint two-zone Jr attribution, 2-day, pe=1.25, 0.5h vs 2h, flat null
            for c in (
                "shoulder/winter_cold/two-zone/dhw/valve-storage/24h",
                "shoulder/winter_cold/two-zone/dhw/flow-setpoint-behind-valve/24h",
                "shoulder/shoulder/two-zone/dhw/valve-storage/24h",
                "shoulder/shoulder/two-zone/dhw/flow-setpoint-behind-valve/24h",
                "flat/shoulder/two-zone/dhw/valve-storage/24h",
                "summer_negative/shoulder/two-zone/dhw/valve-storage/24h",
                "shoulder/shoulder/two-zone/dhw/plain/24h",
                "shoulder/winter_cold/single-zone/dhw/wood/24h",
            ):
                loop_tasks.append((c, 1, args.plant_error, 2.0))
            for c in (
                "shoulder/shoulder/two-zone/dhw/valve-storage/24h",
                "shoulder/shoulder/two-zone/dhw/flow-setpoint-behind-valve/24h",
            ):
                loop_tasks.append((c, 2, 1.0, 2.0))
                loop_tasks.append((c, 1, 1.25, 2.0))
            loop_tasks.append(("shoulder/shoulder/two-zone/dhw/valve-storage/24h", 1, 1.0, 0.5))
        else:
            for c in high_cells[:6]:
                loop_tasks.append((c, 1, args.plant_error, 0.5))
                loop_tasks.append((c, 1, args.plant_error, 2.0))
            for c in high_cells[6:]:
                loop_tasks.append((c, 1, args.plant_error, 2.0))
            for c in high_cells[:4]:
                loop_tasks.append((c, 2, 1.0, 2.0))
                loop_tasks.append((c, 1, 1.25, 2.0))
            loop_tasks.append((high_cells[0], 2, 1.0, 0.5))

        with concurrent.futures.ProcessPoolExecutor(max_workers=max(1, args.workers)) as ex:
            for r in ex.map(run_closed_loop_jr, loop_tasks, chunksize=1):
                rows.append(r)
                if r["has_valve_targets"] or abs(r["jr_vt_diff"]) > 0.01:
                    print(f"JR_VT {r['cell']} d={r['days']} pe={r['plant_error']} rp={r['replan_h']}h vt={r['has_valve_targets']} no_vt={r['jr_no_vt']:.3f} with_vt={r['jr_with_vt']:.3f} diff={r['jr_vt_diff_pct']:.2f}% bill={r['bill_sek']:.3f}", flush=True)

    with out_path.open("w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")

    cr = [r for r in rows if r["section"] == "coord_replan"]
    lr = [r for r in rows if r["section"] == "closed_loop_jr"]
    vt_rows = [r for r in lr if r["has_valve_targets"]]
    print(f"RESULT out_path={out_path} path")
    print(f"RESULT coord_replan_examined={len(cr)} count")
    print(f"RESULT coord_gap0_gt_0={sum(1 for r in cr if r['obj_gap0'] > 0.01)} count")
    print(f"RESULT coord_step0_diff_gt_0={sum(1 for r in cr if r['step0_diff'] > 1e-3)} count")
    print(f"RESULT closed_loops_examined={len(lr)} count")
    print(f"RESULT loops_with_valve_targets={len(vt_rows)} count")
    print(f"RESULT max_jr_vt_diff_pct={max((abs(r['jr_vt_diff_pct']) for r in vt_rows), default=0.0):.4f} pct")
    print(f"RESULT max_bill_sek={max((r['bill_sek'] for r in lr), default=0.0):.4f} sek")
    meter.report()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

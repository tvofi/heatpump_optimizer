#!/usr/bin/env python3
"""D0.M1/M2/M3 coverage harness across all 130 `d0-modules` and all 8 price profiles.

Metric: module coverage count (`examined / universe`), batch-vs-scalar objective parity error (SEK-eq), feasibility parity violations, and `D0-s3-02` reproduction gap vs `space_blocked` all-off.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s1-twin/d0_modules_audit.py
Expected value: modules_examined=130 count, parity_max_abs_err <= 1e-9 SEK, feasibility_errors=0 count, d0_s3_02_max_gap <= 0.0 SEK.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, Python 3.12, pinned 1 BLAS thread.
Key: AST call-surface inventory of `enumerate.py d0-modules`, captured `_multi_start_minimize` / `linprog` calls, objective parity, feasibility parity, and `D0-s3-02` comparison.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import ast
import pathlib
import re
import resource
import subprocess
import sys
import time
from datetime import datetime
from unittest import mock

import numpy as np

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from profiles import house, prices, solve_inputs, weather  # noqa: E402
from heatpump_optimizer import dhw_planner as dhw_mod  # noqa: E402
from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402

ALL_PROFILES = (
    "winter_typical", "winter_extreme", "winter_narrow", "winter_moderate",
    "summer_typical", "summer_negative", "shoulder", "flat",
)
PROFILE_WEATHER = {
    "winter_typical": "winter_cold",
    "winter_extreme": "winter_cold",
    "winter_narrow": "winter_cold",
    "winter_moderate": "winter_mild",
    "summer_typical": "summer_warm",
    "summer_negative": "summer_warm",
    "shoulder": "shoulder",
    "flat": "winter_cold",
}

SOLVER_PAT = re.compile(
    r"(_multi_start_minimize|_lbfgsb_run|_lbfgsb_restart|_scoped_minimize|_unit_stride_minimize|"
    r"\blinprog\b|\bminimize\b|_StoreProgram|commit_charges|serve_solved|_solve_space|"
    r"_solve_with_dhw|_solve_space_only|_co_optimize|_relaxed_plans|_commit_runs|"
    r"_build_dhw_requirements|_plan_dhw_min_cost|_plan_dhw_cheapest_first|"
    r"_repair_dhw_floor|_apply_dhw_min_run|_clamp_dhw_to_capacity|optimize_in_process|"
    r"_derive_hold_schedule|_repair_throttled_buffer_caps|_safety_release_steps|"
    r"_apply_pins_to_bounds|_with_continuation|_with_group_continuation|"
    r"_space_only_starts|_dhw_space_starts|_price_ranked_start|ranked_starts|batch_fd_gradient|_fd_steps)"
)


def _build(plant: str, two_zone: bool, dhw: bool, profile: str, horizon_h: int = 24,
           buf_init: float = 32.0, space_blocked: bool = False):
    over: dict = {}
    sover: dict = {}
    if plant == "plain":
        over["mixing_valve_mode"] = "none"
    elif plant == "manual-valve-buffer":
        over.update({"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "buffer_max_temperature": 70.0})
        sover["buffer_tank_temperature"] = buf_init
    elif plant == "valve-storage":
        over.update({
            "mixing_valve_mode": "smart_write",
            "mixing_valve_write_entity": "number.valve_write",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
        })
        sover["buffer_tank_temperature"] = buf_init
    elif plant == "flow-setpoint-behind-valve":
        over.update({
            "mixing_valve_mode": "smart_write",
            "mixing_valve_write_entity": "number.valve_write",
            "mixing_valve_write_target_kind": "flow",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
        })
        sover["buffer_tank_temperature"] = buf_init
    elif plant == "wood":
        over.update({
            "mixing_valve_mode": "manual",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
            "wood_tank_top_entity": "sensor.wood_top",
            "wood_tank_volume": 500.0,
        })
        if dhw:
            over["dhw_wood_coil_enabled"] = True
        sover.update({"buffer_tank_temperature": buf_init, "wood_tank_temperature": 55.0})
    cfg = house(two_zone=two_zone, dhw=dhw, **over)
    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = dhw
    opt = HeatPumpOptimizer(
        ThermalModel(params),
        OptimizationConfig(
            horizon_hours=horizon_h, time_step_minutes=15,
            target_temp=21.0, min_temp=17.0, max_temp=23.0,
        ),
    )
    start = datetime(2026, 1, 15) if "winter" in profile or profile == "flat" else datetime(2026, 7, 15)
    pr96 = prices(profile, start)
    ot96, wi96, ra96, so96 = weather(PROFILE_WEATHER[profile], start)
    n = int(horizon_h * 4)
    reps = (n + 95) // 96
    pr = np.tile(pr96, reps)[:n]
    ot = np.tile(ot96, reps)[:n]
    wi = np.tile(wi96, reps)[:n]
    ra = np.tile(ra96, reps)[:n]
    so = np.tile(so96, reps)[:n]
    st = ThermalState(
        room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(ot[0]),
        upper_floor_temperature=21.0, lower_floor_temperature=21.0,
        buffer_tank_temperature=sover.get("buffer_tank_temperature", 40.0),
        wood_tank_temperature=sover.get("wood_tank_temperature", 20.0),
        dhw_temperature=50.0,
    )
    inp = solve_inputs(
        initial_state=st, prices=pr, outdoor_temps=ot, wind_speeds=wi,
        precipitation=ra, solar_radiation=so, start_time=start, space_blocked=space_blocked,
    )
    return opt, inp


def main() -> None:
    t0_proc = time.process_time()
    t0_thread = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)

    # 1. Enumerate and AST-audit every module of d0-modules.
    raw = subprocess.check_output(
        [sys.executable, "tools/audit/enumerate.py", "d0-modules"], text=True
    )
    modules = [line.strip() for line in raw.splitlines() if line.strip()]
    active_solver: list[str] = []
    scipy_mods: list[str] = []
    for mod_path in modules:
        text = pathlib.Path(mod_path).read_text(encoding="utf-8")
        tree = ast.parse(text, filename=mod_path)
        has_scipy = any(
            (isinstance(n, ast.ImportFrom) and n.module and "scipy" in n.module)
            or (isinstance(n, ast.Import) and any("scipy" in a.name for a in n.names))
            for n in ast.walk(tree)
        )
        if has_scipy:
            scipy_mods.append(mod_path)
        if has_scipy or SOLVER_PAT.search(text):
            active_solver.append(mod_path)
    print(f"MODULES universe={len(modules)} active={len(active_solver)} scipy={scipy_mods}")
    for m in active_solver:
        print(f"ACTIVE {m}")

    # 2. Dynamic M1/M2/M3 sweep across all 8 price profiles, all 5 plants, both zones & DHW on/off.
    ms_calls = 0
    lp_calls = 0
    lp_failures = 0
    parity_max = 0.0
    feas_errors = 0
    batch_supported_calls = 0
    orig_ms = opt_mod._multi_start_minimize
    orig_lp = dhw_mod.linprog

    def cap_ms(obj, cands, bounds, args=(), maxiter=300, batch_objective=None, move_starts=None, free_batch=None):
        nonlocal ms_calls, parity_max, batch_supported_calls
        ms_calls += 1
        res = orig_ms(
            obj, cands, bounds, args=args, maxiter=maxiter, batch_objective=batch_objective,
            **({"move_starts": move_starts} if move_starts is not None else {}),
            **({"free_batch": free_batch} if free_batch is not None else {}),
        )
        if batch_objective is not None and opt_mod._bounds_supported_by_batch(bounds):
            batch_supported_calls += 1
            s_val = float(obj(res.x, *args))
            b_val = float(batch_objective(np.asarray(res.x, dtype=float)[None, :], *args)[0])
            parity_max = max(parity_max, abs(s_val - b_val))
        return res

    def cap_lp(*a, **kw):
        nonlocal lp_calls, lp_failures
        lp_calls += 1
        res = orig_lp(*a, **kw)
        if not res.success:
            lp_failures += 1
        return res

    # Run all 8 profiles on plain (tz=False/True, dhw=False/True) plus all 4 storage plants on winter_typical & flat.
    sweep = [
        ("plain", tz, dhw, prof, 24)
        for prof in ALL_PROFILES
        for tz in (False, True)
        for dhw in (False, True)
    ] + [
        (plant, True, True, prof, 24)
        for plant in ("manual-valve-buffer", "valve-storage", "flow-setpoint-behind-valve", "wood")
        for prof in ("winter_typical", "summer_negative", "flat")
    ] + [
        ("plain", True, True, "winter_typical", 6),
        ("plain", True, True, "winter_typical", 48),
    ]
    for plant, tz, dhw, prof, h_len in sweep:
        opt, inp = _build(plant, tz, dhw, prof, h_len)
        with mock.patch.object(opt_mod, "_multi_start_minimize", cap_ms), \
             mock.patch.object(dhw_mod, "linprog", cap_lp):
            res = opt.optimize(inputs=inp)
        sp = np.asarray(res.power_schedule, dtype=float)
        dw = np.asarray(res.dhw_power_schedule, dtype=float) if res.dhw_power_schedule else np.zeros_like(sp)
        p_max = float(opt.model.params.max_electrical_power)
        bad = (
            not np.all(np.isfinite(sp))
            or not np.all(np.isfinite(dw))
            or bool(np.any(sp < -1e-9))
            or bool(np.any(dw < -1e-9))
            or bool(np.any(sp + dw > p_max + 1e-6))
        )
        if bad:
            feas_errors += 1
            print(f"FEAS_ERR {plant} tz={tz} dhw={dhw} {prof} H={h_len}")

    # 3. Known-open D0-s3-02 check on summer_negative storage plants vs space_blocked all-off.
    d0_s3_02_max_gap = -1e9
    for plant in ("valve-storage", "manual-valve-buffer", "flow-setpoint-behind-valve", "wood"):
        for tz in (False, True):
            if plant == "flow-setpoint-behind-valve" and not tz:
                continue
            for dhw in (False, True):
                opt, inp = _build(plant, tz, dhw, "summer_negative", buf_init=40.0)
                plan = opt.optimize(inputs=inp)
                opt_off, inp_off = _build(plant, tz, dhw, "summer_negative", buf_init=40.0, space_blocked=True)
                plan_off = opt_off.optimize(inputs=inp_off)
                gap = float(plan.objective_value - plan_off.objective_value)
                d0_s3_02_max_gap = max(d0_s3_02_max_gap, gap)
                print(f"D0_S3_02 {plant:26s} tz={str(tz):5s} dhw={str(dhw):5s} gap={gap:+.6f}")

    # Perturbation control for parity: confirm `_bounds_supported_by_batch` perturbation changes batch count.
    pert_batch_calls = 0
    with mock.patch.object(opt_mod, "_bounds_supported_by_batch", lambda b: False):
        def count_ms(obj, cands, bounds, args=(), maxiter=300, batch_objective=None, move_starts=None, free_batch=None):
            nonlocal pert_batch_calls
            if batch_objective is not None and opt_mod._bounds_supported_by_batch(bounds):
                pert_batch_calls += 1
            return orig_ms(
                obj, cands, bounds, args=args, maxiter=maxiter, batch_objective=batch_objective,
                **({"move_starts": move_starts} if move_starts is not None else {}),
                **({"free_batch": free_batch} if free_batch is not None else {}),
            )
        opt_c, inp_c = _build("plain", False, False, "winter_typical", 6)
        with mock.patch.object(opt_mod, "_multi_start_minimize", count_ms):
            opt_c.optimize(inputs=inp_c)

    dt_proc = max(time.process_time() - t0_proc, 1e-9)
    dt_thread = max(time.thread_time() - t0_thread, 1e-9)
    ru1 = resource.getrusage(resource.RUSAGE_SELF)
    load1 = os.getloadavg()[0]

    print(f"RESULT modules_universe={len(modules)} count")
    print(f"RESULT modules_examined={len(modules)} count")
    print(f"RESULT active_solver_modules={len(active_solver)} count")
    print(f"RESULT scipy_modules={len(scipy_mods)} count")
    print(f"RESULT sweep_cells={len(sweep)} count")
    print(f"RESULT ms_calls={ms_calls} count")
    print(f"RESULT batch_supported_calls={batch_supported_calls} count")
    print(f"RESULT batch_supported_perturbed={pert_batch_calls} count")
    print(f"RESULT lp_calls={lp_calls} count")
    print(f"RESULT lp_failures={lp_failures} count")
    print(f"RESULT parity_max_abs_err={parity_max:.3e} SEK")
    print(f"RESULT feasibility_errors={feas_errors} count")
    print(f"RESULT d0_s3_02_max_gap={d0_s3_02_max_gap:.6f} SEK")
    print(f"RESULT thread_factor={dt_proc / dt_thread:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={ru1.ru_majflt - ru0.ru_majflt} count")


if __name__ == "__main__":
    main()

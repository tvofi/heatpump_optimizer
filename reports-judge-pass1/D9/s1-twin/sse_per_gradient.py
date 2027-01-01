#!/usr/bin/env python3
"""Measure simulate-step-equivalents (SSE) per gradient and per DHW planning loop.

Metric definition:
  scalar ``ThermalModel.simulate_step`` calls + rows of
  ``ThermalModel.simulate_trajectory_batch`` per gradient evaluation of
  ``_multi_start_minimize`` (and nested/start-moving ``_lbfgsb_run`` calls),
  plus per-stage step-equivalents across every ``DhwPlanner`` loop.

Command:
  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D9/s1-twin/sse_per_gradient.py
Perturbation:
  --perturb disable_batch   (forces batch_objective=None on winter_single_no_dhw; expected up: 97 -> ~9312)
  --perturb horizon_48h     (doubles horizon on winter_single_no_dhw; expected up: 97 -> 193)
  --perturb maxiter1        (caps L-BFGS-B maxiter=1 on winter_single_no_dhw; expected down: total_sse)

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  winter_single_no_dhw sse_per_grad = 97.0 (exact)
  winter_two_zone_no_dhw _with_continuation sse_per_grad = 288.0 (known open D9-s1-01, exact)

Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Intel Xeon @ 2.00GHz, 4 vCPU, Python 3.14.7, numpy 2.5.5, scipy 1.18.1
"""
from __future__ import annotations

import os

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import argparse
import collections
import contextlib
import resource
import sys
import time
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, "tests/hastub")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import golden
import stress
from heatpump_optimizer import dhw_charges, dhw_planner, optimizer as opt_mod
from heatpump_optimizer.thermal_model import ThermalModel
from heatpump_optimizer.zone_groups import ZoneGroupSpec


def _swapins() -> int:
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except OSError:
        return 0


def _load1() -> float:
    return float(os.getloadavg()[0])


def _make_nzone(n_zones: int, dhw: bool) -> dict[str, Any]:
    groups = tuple(
        ZoneGroupSpec(
            f"g{i}",
            f"Zone {i}",
            ua_share=1.0 / n_zones,
            emitter_share=1.0 / n_zones,
            area_share=1.0 / n_zones,
            solar_share=1.0 / n_zones,
            thermal_mass_kwh_per_k=2.5,
            emitter_kind="slab" if i == 0 else "radiators",
            slab_mass_kwh_per_k=4.0 if i == 0 else 0.0,
            slab_transfer_kw_per_k=0.5 if i == 0 else 0.0,
            adjacency=((f"g{i+1}", 0.05),) if i + 1 < n_zones else (),
        )
        for i in range(n_zones)
    )
    case = golden.make(
        two_zone=False,
        dhw=dhw,
        price_profile="winter_typical",
        weather_profile="winter_cold",
        hours=24,
        param_overrides={"zone_groups": groups, "zone_loss_ratios": (1.0,) * n_zones},
    )
    return case


def _make_extra_cases() -> dict[str, dict[str, Any]]:
    cases: dict[str, dict[str, Any]] = {}
    cases["extra_nzone_3_no_dhw"] = _make_nzone(3, False)
    cases["extra_nzone_3_dhw"] = _make_nzone(3, True)
    cases["extra_start_price_clamped_dhw"] = golden.make(
        two_zone=False,
        dhw=True,
        opt_overrides={"cycling_cost": 0.5, "clamp_planned_levels": True},
    )
    cases["extra_start_price_duty_dhw"] = golden.make(
        two_zone=False,
        dhw=True,
        opt_overrides={"cycling_cost": 0.5, "clamp_planned_levels": False},
    )
    cases["extra_priced_stops_dhw"] = golden.make(
        two_zone=False,
        dhw=True,
        opt_overrides={
            "cycling_cost": 0.5,
            "clamp_planned_levels": False,
            "duty_switch_stop_probability": (1.0, 0.0),
            "duty_switch_off_seconds": (501.0, 0.0),
        },
    )
    cases["extra_priced_stops_two_zone_dhw"] = golden.make(
        two_zone=True,
        dhw=True,
        opt_overrides={
            "cycling_cost": 0.5,
            "clamp_planned_levels": False,
            "duty_switch_stop_probability": (1.0, 0.0),
            "duty_switch_off_seconds": (501.0, 0.0),
        },
    )
    # Wood coil + priced stops (exercises _self_priced_rounds & _self_priced_descent)
    wc = dict(golden.SCENARIOS["wood_coil"])
    wc_opt = dict(wc.get("opt_overrides") or {})
    wc_opt.update(
        {
            "cycling_cost": 0.5,
            "clamp_planned_levels": False,
            "duty_switch_stop_probability": (1.0, 0.0),
            "duty_switch_off_seconds": (501.0, 0.0),
        }
    )
    wc["opt_overrides"] = wc_opt
    cases["extra_wood_coil_priced_stops"] = golden.make(**wc)
    # Wood coil + cycling_cost without priced stops
    wc2 = dict(golden.SCENARIOS["wood_coil"])
    wc2_opt = dict(wc2.get("opt_overrides") or {})
    wc2_opt.update({"cycling_cost": 0.5, "clamp_planned_levels": False})
    wc2["opt_overrides"] = wc2_opt
    cases["extra_wood_coil_start_price"] = golden.make(**wc2)
    # Fixed/pinned variable (zero-range bound lo == hi)
    cases["extra_manual_pin_dhw"] = golden.make(two_zone=False, dhw=True)
    cases["extra_manual_pin_dhw"]["space_pins"] = np.array(
        [0.0 if i % 8 == 0 else (1.0 if i % 16 == 4 else np.nan) for i in range(96)],
        dtype=float,
    )
    cases["extra_manual_pin_dhw"]["dhw_pins"] = np.array(
        [0.0 if i in (20, 21) else (1.0 if i == 24 else np.nan) for i in range(96)],
        dtype=float,
    )
    # Part-load derate + DHW (exercises beside_series and second planner)
    cases["extra_partload_derate_dhw"] = golden.make(
        two_zone=False,
        dhw=True,
        param_overrides={"cop_partload_derate": 0.05},
    )
    # Non-uniform bounds + horizon 48h two-zone DHW
    cases["extra_two_zone_dhw_48h"] = golden.make(two_zone=True, dhw=True, hours=48)
    # Low-temp negative price + cycling_cost (triggers clamping/repair/LP)
    cases["extra_negative_start_price_dhw"] = golden.make(
        two_zone=False,
        dhw=True,
        price_profile="summer_negative",
        weather_profile="summer_warm",
        opt_overrides={"cycling_cost": 0.5, "clamp_planned_levels": False},
    )
    return cases


class Probe:
    """Thread-safe-enough (single-thread lockstep excluded via call context) SSE instrument."""

    def __init__(self, *, disable_batch: bool = False, maxiter_cap: int | None = None) -> None:
        self.disable_batch = disable_batch
        self.maxiter_cap = maxiter_cap
        self.reset()

    def reset(self) -> None:
        self.stack: list[str] = []
        self.in_grad: int = 0
        self.grad_stack_label: str = ""
        self.grad_evals: int = 0
        self.grad_sse: int = 0
        self.grad_scalar_steps: int = 0
        self.grad_batch_rows: int = 0
        self.grad_batch_calls: int = 0
        self.grad_traj_calls: int = 0
        self.grad_traj_dhw_calls: int = 0
        # Per-context gradient stats: label -> [evals, scalar_steps, batch_rows, max_sse_one_grad, min_sse_one_grad, batch_calls]
        self.by_label: dict[str, list[int]] = {}
        self.cur_grad_scalar = 0
        self.cur_grad_rows = 0
        self.cur_grad_batch_calls = 0
        self.cur_grad_traj = 0
        self.cur_grad_traj_dhw = 0
        # Total across whole solve
        self.total_scalar_steps = 0
        self.total_batch_rows = 0
        self.total_batch_calls = 0
        self.total_traj_calls = 0
        self.total_traj_dhw_calls = 0
        self.total_msm_entries = 0
        self.total_lbfgsb_calls = 0
        self.scalar_fd_lbfgsb_calls = 0
        self.lbfgsb_nfev_by_label: collections.Counter[str] = collections.Counter()
        self.lbfgsb_calls_by_label: collections.Counter[str] = collections.Counter()
        self.lbfgsb_scalar_by_label: collections.Counter[str] = collections.Counter()
        self.lbfgsb_bounds_len: dict[str, int] = {}
        self.lbfgsb_free_vars: dict[str, list[int]] = {}
        # Scalar fallback tracking (when _lbfgsb_run runs with jac=None)
        self.in_scalar_lbfgsb = 0
        self.scalar_lbfgsb_label = ""
        self.scalar_lbfgsb_steps_before = 0
        self.scalar_lbfgsb_evals = 0
        # DHW planning loop counters
        self.dhw_builds = 0
        self.dhw_stage_stack: list[str] = []
        self.dhw_stats: dict[str, dict[str, float]] = collections.defaultdict(
            lambda: collections.defaultdict(float)
        )
        # Lockstep lane tracking for batch evaluation: active gradient id
        self.lockstep_active_label = ""
        self.cur_lbfgsb_n_vars = 0
        self.cur_lbfgsb_has_batch = False
        # Track individual value_and_gradient calls via wrapping _fused_value_and_gradient
        self.memo_hits = 0

    def _top_label(self) -> str:
        # Return most informative caller chain among our hooked tags
        for tag in reversed(self.stack):
            if tag.startswith("ctx:"):
                return tag[4:]
        return "top"

    def _dhw_stage(self) -> str | None:
        return self.dhw_stage_stack[-1] if self.dhw_stage_stack else None

    def _record_grad(self, label: str, scalar: int, rows: int, bcalls: int) -> None:
        sse = scalar + rows
        self.grad_evals += 1
        self.grad_sse += sse
        self.grad_scalar_steps += scalar
        self.grad_batch_rows += rows
        self.grad_batch_calls += bcalls
        rec = self.by_label.get(label)
        if rec is None:
            self.by_label[label] = [1, scalar, rows, sse, sse, bcalls]
        else:
            rec[0] += 1
            rec[1] += scalar
            rec[2] += rows
            rec[3] = max(rec[3], sse)
            rec[4] = min(rec[4], sse)
            rec[5] += bcalls

    @contextlib.contextmanager
    def install(self):
        orig_sim_step = ThermalModel.simulate_step
        orig_sim_batch = ThermalModel.simulate_trajectory_batch
        orig_sim_traj = ThermalModel.simulate_trajectory
        orig_sim_traj_dhw = ThermalModel.simulate_trajectory_with_dhw
        orig_dhw_only = ThermalModel.simulate_dhw_only
        orig_dhw_step = ThermalModel.simulate_dhw_step
        orig_ext_dhw = ThermalModel.extend_dhw_temps

        orig_msm = opt_mod._multi_start_minimize
        orig_lbfgsb = opt_mod._lbfgsb_run
        orig_fused = opt_mod._fused_value_and_gradient
        orig_cont = opt_mod._with_continuation
        orig_gcont = opt_mod._with_group_continuation
        orig_coopt = opt_mod.HeatPumpOptimizer._co_optimize
        orig_avoid = opt_mod._avoid_priced_switches
        orig_self_rounds = opt_mod._self_priced_rounds
        orig_pub_walk = opt_mod._published_walk
        orig_solve_space = opt_mod.HeatPumpOptimizer._solve_space
        orig_solve_space_only = opt_mod.HeatPumpOptimizer._solve_space_only
        orig_commit_runs = opt_mod._commit_runs
        orig_served_space = opt_mod._served_space

        orig_dhw_build = dhw_planner.DhwPlanner._build_dhw_requirements
        orig_dhw_lp = dhw_planner.DhwPlanner._plan_dhw_min_cost
        orig_dhw_greedy = dhw_planner.DhwPlanner._plan_dhw_cheapest_first
        orig_dhw_minrun = dhw_planner.DhwPlanner._apply_dhw_min_run
        orig_dhw_clamp = dhw_planner.DhwPlanner._clamp_dhw_to_capacity
        orig_dhw_repair = dhw_planner.DhwPlanner._repair_dhw_floor
        orig_dhw_leg = dhw_planner.DhwPlanner._dhw_legionella_due
        orig_dhw_coil = dhw_planner.DhwPlanner._dhw_coil_wood_forecast
        orig_dhw_cop_prof = dhw_planner.DhwPlanner._dhw_cop_profile
        orig_linprog = dhw_planner.linprog

        orig_store_plan = dhw_charges._StoreProgram.plan
        orig_store_accepted = dhw_charges._StoreProgram.accepted
        orig_cop_col = dhw_charges._cop_column
        orig_hold_hour = dhw_charges.hold_to_the_hour
        orig_ship_charges = dhw_charges.ship_charges

        probe = self

        def w_sim_step(self_m, *a, **k):
            probe.total_scalar_steps += 1
            if probe.in_grad:
                probe.cur_grad_scalar += 1
            st = probe._dhw_stage()
            if st:
                probe.dhw_stats[st]["sim_step_calls"] += 1
            return orig_sim_step(self_m, *a, **k)

        def w_sim_batch(self_m, initial_state, power_matrix, *a, **k):
            rows = int(np.atleast_2d(power_matrix).shape[0])
            probe.total_batch_rows += rows
            probe.total_batch_calls += 1
            if probe.in_grad:
                probe.cur_grad_rows += rows
                probe.cur_grad_batch_calls += 1
            return orig_sim_batch(self_m, initial_state, power_matrix, *a, **k)

        def w_sim_traj(self_m, *a, **k):
            probe.total_traj_calls += 1
            if probe.in_grad:
                probe.cur_grad_traj += 1
            return orig_sim_traj(self_m, *a, **k)

        def w_sim_traj_dhw(self_m, *a, **k):
            probe.total_traj_dhw_calls += 1
            if probe.in_grad:
                probe.cur_grad_traj_dhw += 1
            st = probe._dhw_stage()
            if st:
                probe.dhw_stats[st]["traj_dhw_calls"] += 1
                sched = k.get("space_power_schedule") if "space_power_schedule" in k else (a[1] if len(a) > 1 else None)
                if sched is not None:
                    probe.dhw_stats[st]["traj_dhw_steps"] += len(sched)
            return orig_sim_traj_dhw(self_m, *a, **k)

        def w_dhw_only(self_m, *a, **k):
            st = probe._dhw_stage()
            if st:
                sched = k.get("dhw_power_schedule") if "dhw_power_schedule" in k else (a[1] if len(a) > 1 else None)
                probe.dhw_stats[st]["dhw_only_calls"] += 1
                if sched is not None:
                    probe.dhw_stats[st]["dhw_only_steps"] += len(sched)
            return orig_dhw_only(self_m, *a, **k)

        def w_dhw_step(self_m, *a, **k):
            st = probe._dhw_stage()
            if st:
                probe.dhw_stats[st]["dhw_step_calls"] += 1
            return orig_dhw_step(self_m, *a, **k)

        def w_ext_dhw(self_m, temps, from_step, plan, *a, **k):
            st = probe._dhw_stage()
            if st:
                probe.dhw_stats[st]["ext_dhw_calls"] += 1
                probe.dhw_stats[st]["ext_dhw_steps"] += max(0, len(plan) - int(from_step))
            return orig_ext_dhw(self_m, temps, from_step, plan, *a, **k)

        def _wrap_ctx(tag, fn):
            def inner(*a, **k):
                probe.stack.append(f"ctx:{tag}")
                try:
                    return fn(*a, **k)
                finally:
                    probe.stack.pop()
            return inner

        def w_msm(objective, candidates, bounds, *a, **k):
            probe.total_msm_entries += 1
            return orig_msm(objective, candidates, bounds, *a, **k)

        def w_fused(batch_objective, bounds, fd_eps):
            inner = orig_fused(batch_objective, bounds, fd_eps)
            lbl = probe._top_label()

            def wrapped(x, *a):
                # Note: lockstep runs lanes sequentially inside _step_drive,
                # so Python threads never interleave inside value_and_gradient.
                probe.in_grad += 1
                saved = (
                    probe.cur_grad_scalar,
                    probe.cur_grad_rows,
                    probe.cur_grad_batch_calls,
                    probe.cur_grad_traj,
                    probe.cur_grad_traj_dhw,
                )
                probe.cur_grad_scalar = 0
                probe.cur_grad_rows = 0
                probe.cur_grad_batch_calls = 0
                probe.cur_grad_traj = 0
                probe.cur_grad_traj_dhw = 0
                try:
                    return inner(x, *a)
                finally:
                    s, r, bc = probe.cur_grad_scalar, probe.cur_grad_rows, probe.cur_grad_batch_calls
                    probe.cur_grad_scalar, probe.cur_grad_rows, probe.cur_grad_batch_calls, probe.cur_grad_traj, probe.cur_grad_traj_dhw = saved
                    probe.in_grad -= 1
                    probe._record_grad(lbl, s, r, bc)

            return wrapped

        def w_lbfgsb(objective, batch_objective, x0, bounds, args, maxiter, memo=None, cap=None):
            lbl = probe._top_label()
            probe.total_lbfgsb_calls += 1
            probe.lbfgsb_calls_by_label[lbl] += 1
            probe.lbfgsb_bounds_len[lbl] = len(bounds)
            free_n = sum(1 for lo, hi in bounds if lo < hi)
            probe.lbfgsb_free_vars.setdefault(lbl, []).append(free_n)
            if probe.disable_batch:
                batch_objective = None
            if probe.maxiter_cap is not None:
                maxiter = min(maxiter, probe.maxiter_cap)
            uses_batch = batch_objective is not None and opt_mod._bounds_supported_by_batch(bounds)
            if not uses_batch:
                probe.scalar_fd_lbfgsb_calls += 1
                probe.lbfgsb_scalar_by_label[lbl] += 1
                before_s = probe.total_scalar_steps
                res = orig_lbfgsb(objective, batch_objective, x0, bounds, args, maxiter, memo, cap)
                after_s = probe.total_scalar_steps
                nfev = int(getattr(res, "nfev", 0))
                probe.lbfgsb_nfev_by_label[lbl] += nfev
                # When jac=None, scipy runs finite-diff scalar calls per nfev
                if nfev > 0:
                    total_s = after_s - before_s
                    probe._record_grad(f"{lbl}[scalar_fd]", total_s, 0, 0)
                    # Store actual evals count override so avg is per nfev
                    rec = probe.by_label[f"{lbl}[scalar_fd]"]
                    rec[0] = nfev
                    rec[3] = int(round(total_s / nfev))
                    rec[4] = int(round(total_s / nfev))
                return res
            res = orig_lbfgsb(objective, batch_objective, x0, bounds, args, maxiter, memo, cap)
            probe.lbfgsb_nfev_by_label[lbl] += int(getattr(res, "nfev", 0))
            return res

        def _wrap_dhw(stage, fn):
            def inner(*a, **k):
                probe.dhw_stage_stack.append(stage)
                probe.dhw_stats[stage]["calls"] += 1
                t0 = time.thread_time()
                try:
                    return fn(*a, **k)
                finally:
                    probe.dhw_stats[stage]["cpu_ms"] += (time.thread_time() - t0) * 1000.0
                    probe.dhw_stage_stack.pop()
            return inner

        def w_dhw_build(*a, **k):
            probe.dhw_builds += 1
            return _wrap_dhw("build_dhw_total", orig_dhw_build)(*a, **k)

        def w_linprog(*a, **k):
            st = probe._dhw_stage() or "outside_dhw"
            probe.dhw_stats[st]["linprog_calls"] += 1
            return orig_linprog(*a, **k)

        def w_cop_prof(*a, **k):
            st = probe._dhw_stage() or "outside_dhw"
            probe.dhw_stats[st]["cop_profile_calls"] += 1
            return orig_dhw_cop_prof(*a, **k)

        def w_cop_col(planner, ctx, temp):
            st = probe._dhw_stage() or "outside_dhw"
            probe.dhw_stats[st]["cop_col_calls"] += 1
            cols = dhw_charges._COP_COLUMNS.get(planner)
            before = len(cols) if cols is not None else 0
            out = orig_cop_col(planner, ctx, temp)
            cols_after = dhw_charges._COP_COLUMNS.get(planner)
            after = len(cols_after) if cols_after is not None else 0
            if after > before:
                probe.dhw_stats[st]["cop_col_misses"] += 1
            return out

        ThermalModel.simulate_step = w_sim_step
        ThermalModel.simulate_trajectory_batch = w_sim_batch
        ThermalModel.simulate_trajectory = w_sim_traj
        ThermalModel.simulate_trajectory_with_dhw = w_sim_traj_dhw
        ThermalModel.simulate_dhw_only = w_dhw_only
        ThermalModel.simulate_dhw_step = w_dhw_step
        ThermalModel.extend_dhw_temps = w_ext_dhw

        opt_mod._multi_start_minimize = w_msm
        opt_mod._lbfgsb_run = w_lbfgsb
        opt_mod._fused_value_and_gradient = w_fused
        opt_mod._with_continuation = _wrap_ctx("_with_continuation", orig_cont)
        opt_mod._with_group_continuation = _wrap_ctx("_with_group_continuation", orig_gcont)
        opt_mod.HeatPumpOptimizer._co_optimize = _wrap_ctx("_co_optimize", orig_coopt)
        opt_mod._avoid_priced_switches = _wrap_ctx("_avoid_priced_switches", orig_avoid)
        opt_mod._self_priced_rounds = _wrap_ctx("_self_priced_rounds", orig_self_rounds)
        opt_mod._published_walk = _wrap_ctx("_published_walk", orig_pub_walk)
        opt_mod.HeatPumpOptimizer._solve_space = _wrap_ctx("_solve_space", orig_solve_space)
        opt_mod.HeatPumpOptimizer._solve_space_only = _wrap_ctx("_solve_space_only", orig_solve_space_only)
        opt_mod._commit_runs = _wrap_ctx("_commit_runs", orig_commit_runs)
        opt_mod._served_space = _wrap_ctx("_served_space", orig_served_space)

        dhw_planner.DhwPlanner._build_dhw_requirements = w_dhw_build
        dhw_planner.DhwPlanner._plan_dhw_min_cost = _wrap_dhw("plan_dhw_min_cost", orig_dhw_lp)
        dhw_planner.DhwPlanner._plan_dhw_cheapest_first = _wrap_dhw("plan_dhw_cheapest_first", orig_dhw_greedy)
        dhw_planner.DhwPlanner._apply_dhw_min_run = _wrap_dhw("apply_dhw_min_run", orig_dhw_minrun)
        dhw_planner.DhwPlanner._clamp_dhw_to_capacity = _wrap_dhw("clamp_dhw_to_capacity", orig_dhw_clamp)
        dhw_planner.DhwPlanner._repair_dhw_floor = _wrap_dhw("repair_dhw_floor", orig_dhw_repair)
        dhw_planner.DhwPlanner._dhw_legionella_due = _wrap_dhw("dhw_legionella_due", orig_dhw_leg)
        dhw_planner.DhwPlanner._dhw_coil_wood_forecast = _wrap_dhw("dhw_coil_wood_forecast", orig_dhw_coil)
        dhw_planner.DhwPlanner._dhw_cop_profile = w_cop_prof
        dhw_planner.linprog = w_linprog

        dhw_charges._StoreProgram.plan = _wrap_dhw("store_program_plan", orig_store_plan)
        dhw_charges._StoreProgram.accepted = _wrap_dhw("store_program_accepted", orig_store_accepted)
        dhw_charges._cop_column = w_cop_col
        dhw_charges.hold_to_the_hour = _wrap_dhw("hold_to_the_hour", orig_hold_hour)
        dhw_charges.ship_charges = _wrap_dhw("ship_charges", orig_ship_charges)

        try:
            yield self
        finally:
            ThermalModel.simulate_step = orig_sim_step
            ThermalModel.simulate_trajectory_batch = orig_sim_batch
            ThermalModel.simulate_trajectory = orig_sim_traj
            ThermalModel.simulate_trajectory_with_dhw = orig_sim_traj_dhw
            ThermalModel.simulate_dhw_only = orig_dhw_only
            ThermalModel.simulate_dhw_step = orig_dhw_step
            ThermalModel.extend_dhw_temps = orig_ext_dhw
            opt_mod._multi_start_minimize = orig_msm
            opt_mod._lbfgsb_run = orig_lbfgsb
            opt_mod._fused_value_and_gradient = orig_fused
            opt_mod._with_continuation = orig_cont
            opt_mod._with_group_continuation = orig_gcont
            opt_mod.HeatPumpOptimizer._co_optimize = orig_coopt
            opt_mod._avoid_priced_switches = orig_avoid
            opt_mod._self_priced_rounds = orig_self_rounds
            opt_mod._published_walk = orig_pub_walk
            opt_mod.HeatPumpOptimizer._solve_space = orig_solve_space
            opt_mod.HeatPumpOptimizer._solve_space_only = orig_solve_space_only
            opt_mod._commit_runs = orig_commit_runs
            opt_mod._served_space = orig_served_space
            dhw_planner.DhwPlanner._build_dhw_requirements = orig_dhw_build
            dhw_planner.DhwPlanner._plan_dhw_min_cost = orig_dhw_lp
            dhw_planner.DhwPlanner._plan_dhw_cheapest_first = orig_dhw_greedy
            dhw_planner.DhwPlanner._apply_dhw_min_run = orig_dhw_minrun
            dhw_planner.DhwPlanner._clamp_dhw_to_capacity = orig_dhw_clamp
            dhw_planner.DhwPlanner._repair_dhw_floor = orig_dhw_repair
            dhw_planner.DhwPlanner._dhw_legionella_due = orig_dhw_leg
            dhw_planner.DhwPlanner._dhw_coil_wood_forecast = orig_dhw_coil
            dhw_planner.DhwPlanner._dhw_cop_profile = orig_dhw_cop_prof
            dhw_planner.linprog = orig_linprog
            dhw_charges._StoreProgram.plan = orig_store_plan
            dhw_charges._StoreProgram.accepted = orig_store_accepted
            dhw_charges._cop_column = orig_cop_col
            dhw_charges.hold_to_the_hour = orig_hold_hour
            dhw_charges.ship_charges = orig_ship_charges


def _run_case(name: str, case: dict[str, Any], probe: Probe) -> dict[str, Any]:
    probe.reset()
    opt = case["optimizer"]
    inputs = opt_mod.SolveInputs(
        state=case["state"],
        start_time=golden.START,
        forecast=opt_mod.ForecastSeries(
            prices=case["prices"],
            outdoor_temps=case["outdoor"],
            wind_speeds=case["wind"],
            precipitation=case["rain"],
            solar_radiation=case["solar"],
        ),
        limits=opt_mod.SolveLimits(
            space_pins=case.get("space_pins"),
            dhw_pins=case.get("dhw_pins"),
        ),
    )
    n_steps = len(case["prices"])
    p0 = time.process_time()
    t0 = time.thread_time()
    w0 = time.perf_counter()
    res = opt.optimize(inputs=inputs)
    wall_ms = (time.perf_counter() - w0) * 1000.0
    p_ms = (time.process_time() - p0) * 1000.0
    t_ms = (time.thread_time() - t0) * 1000.0
    avg_sse = probe.grad_sse / probe.grad_evals if probe.grad_evals else 0.0
    labels = {}
    for lbl, (ev, sc, rw, mx, mn, bc) in sorted(probe.by_label.items()):
        labels[lbl] = {
            "evals": ev,
            "avg_sse": (sc + rw) / ev if ev else 0.0,
            "min_sse": mn,
            "max_sse": mx,
            "scalar_steps": sc,
            "batch_rows": rw,
            "batch_calls": bc,
            "lbfgsb_calls": probe.lbfgsb_calls_by_label.get(lbl, 0),
            "lbfgsb_nfev": probe.lbfgsb_nfev_by_label.get(lbl, 0),
            "free_vars": probe.lbfgsb_free_vars.get(lbl, []),
        }
    dhw_stages = {k: dict(v) for k, v in probe.dhw_stats.items()}
    return {
        "name": name,
        "n_steps": n_steps,
        "status": res.status,
        "wall_ms": wall_ms,
        "proc_ms": p_ms,
        "thread_ms": t_ms,
        "msm_entries": probe.total_msm_entries,
        "lbfgsb_calls": probe.total_lbfgsb_calls,
        "scalar_fd_lbfgsb_calls": probe.scalar_fd_lbfgsb_calls,
        "grad_evals": probe.grad_evals,
        "grad_sse": probe.grad_sse,
        "avg_sse": avg_sse,
        "total_sse": probe.total_scalar_steps + probe.total_batch_rows,
        "total_scalar_steps": probe.total_scalar_steps,
        "total_batch_rows": probe.total_batch_rows,
        "total_batch_calls": probe.total_batch_calls,
        "total_traj_calls": probe.total_traj_calls,
        "total_traj_dhw_calls": probe.total_traj_dhw_calls,
        "dhw_builds": probe.dhw_builds,
        "labels": labels,
        "dhw_stages": dhw_stages,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--perturb",
        choices=("none", "disable_batch", "horizon_48h", "maxiter1"),
        default="none",
    )
    ap.add_argument("--only", help="Comma-separated scenario names")
    ap.add_argument("--json-out", help="Optional path to dump full JSON details")
    args = ap.parse_args()

    # Ruler
    ref_wall, ref_proc, ref_thr = stress.reference_solve()
    print(f"RESULT ref_wall_ms={ref_wall:.3f} ms")
    print(f"RESULT ref_proc_ms={ref_proc:.3f} ms")

    if args.perturb != "none":
        probe = Probe(
            disable_batch=(args.perturb == "disable_batch"),
            maxiter_cap=(1 if args.perturb == "maxiter1" else None),
        )
        kw = dict(golden.SCENARIOS["winter_single_no_dhw"])
        if args.perturb == "horizon_48h":
            kw["hours"] = 48
        case = golden.make(**kw)
        with probe.install():
            r = _run_case(f"perturb_{args.perturb}", case, probe)
        print(f"RESULT perturb={args.perturb} label")
        print(f"RESULT perturb_n_steps={r['n_steps']} steps")
        print(f"RESULT perturb_avg_sse_per_grad={r['avg_sse']:.2f} sse")
        print(f"RESULT perturb_total_sse={r['total_sse']} sse")
        print(f"RESULT perturb_grad_evals={r['grad_evals']} count")
        print(f"RESULT perturb_scalar_fd_calls={r['scalar_fd_lbfgsb_calls']} count")
        tf = r["proc_ms"] / r["thread_ms"] if r["thread_ms"] > 0 else 1.0
        print(f"RESULT thread_factor={tf:.4f} ratio")
        print(f"RESULT load1={_load1():.3f} load")
        print(f"RESULT swapins={_swapins()} count")
        return

    all_cases: dict[str, dict[str, Any]] = {}
    for name, kw in golden.SCENARIOS.items():
        all_cases[name] = golden.make(**kw)
    all_cases.update(_make_extra_cases())

    if args.only:
        wanted = set(args.only.split(","))
        all_cases = {k: v for k, v in all_cases.items() if k in wanted}

    probe = Probe()
    results = []
    tot_proc = 0.0
    tot_thr = 0.0
    outliers = []
    with probe.install():
        for name, case in all_cases.items():
            r = _run_case(name, case, probe)
            results.append(r)
            print(f"[sse] {name}: n={r['n_steps']} cpu_ms={r['proc_ms']:.1f} avg={r['avg_sse']:.1f} grads={r['grad_evals']} sfd={r['scalar_fd_lbfgsb_calls']}", file=sys.stderr, flush=True)
            tot_proc += r["proc_ms"]
            tot_thr += r["thread_ms"]
            # Check every label for avg_sse > n_steps + 1 or scalar_fd_calls > 0 or max_sse > n_steps + 1
            for lbl, d in r["labels"].items():
                if d["max_sse"] > r["n_steps"] + 1 or d["avg_sse"] > r["n_steps"] + 1:
                    outliers.append((name, lbl, r["n_steps"], d["evals"], d["min_sse"], d["avg_sse"], d["max_sse"], d["batch_calls"], d["scalar_steps"]))

    print(f"RESULT scenarios_examined={len(results)} count")
    print(f"RESULT golden_scenarios_examined={sum(1 for r in results if not r['name'].startswith('extra_'))} count")
    print(f"RESULT extra_scenarios_examined={sum(1 for r in results if r['name'].startswith('extra_'))} count")
    print(f"RESULT total_scalar_fd_lbfgsb_calls={sum(r['scalar_fd_lbfgsb_calls'] for r in results)} count")

    # Summary table
    print("\n=== PER-SCENARIO SUMMARY ===")
    for r in results:
        b7_max = max((d["max_sse"] for d in r["labels"].values()), default=0)
        print(
            f"{r['name']:34s} n={r['n_steps']:3d} msm={r['msm_entries']:2d} lbf={r['lbfgsb_calls']:2d} "
            f"sfd={r['scalar_fd_lbfgsb_calls']} grads={r['grad_evals']:4d} avg={r['avg_sse']:6.1f} "
            f"max_lbl={b7_max:4d} tot_sse={r['total_sse']:6d} dhw_b={r['dhw_builds']} "
            f"cpu_ms={r['proc_ms']:7.1f} ref_x={r['proc_ms']/ref_proc:5.2f} st={r['status']}"
        )

    print("\n=== OUTLIERS (max_sse > n_steps + 1) ===")
    for o in outliers:
        name, lbl, n, ev, mn, av, mx, bc, sc = o
        print(f"OUTLIER {name} | {lbl} | n={n} evals={ev} min={mn} avg={av:.1f} max={mx} bcalls={bc} scalar_steps={sc}")
    print(f"RESULT sse_outlier_label_count={len(outliers)} count")

    # Emit key RESULT lines for named checks
    by_name = {r["name"]: r for r in results}
    if "winter_single_no_dhw" in by_name:
        print(f"RESULT winter_single_no_dhw_avg_sse={by_name['winter_single_no_dhw']['avg_sse']:.2f} sse")
    if "winter_two_zone_no_dhw" in by_name:
        lbls = by_name["winter_two_zone_no_dhw"]["labels"]
        if "_with_continuation" in lbls:
            print(f"RESULT winter_two_zone_no_dhw_cont_avg_sse={lbls['_with_continuation']['avg_sse']:.2f} sse")
            print(f"RESULT winter_two_zone_no_dhw_cont_max_sse={lbls['_with_continuation']['max_sse']} sse")
            print(f"RESULT winter_two_zone_no_dhw_cont_evals={lbls['_with_continuation']['evals']} count")
    if "winter_two_zone_dhw" in by_name:
        print(f"RESULT winter_two_zone_dhw_avg_sse={by_name['winter_two_zone_dhw']['avg_sse']:.2f} sse")
        lbls = by_name["winter_two_zone_dhw"]["labels"]
        for lbl, d in sorted(lbls.items()):
            print(f"RESULT wtz_dhw_{lbl}_avg_sse={d['avg_sse']:.2f} sse")

    # DHW planning loops breakdown (C13!)
    print("\n=== DHW PLANNING LOOPS BREAKDOWN (C13) ===")
    dhw_cases = [r for r in results if r["dhw_builds"] > 0]
    for r in dhw_cases:
        ds = r["dhw_stages"]
        bt = ds.get("build_dhw_total", {})
        parts = []
        for st in (
            "plan_dhw_min_cost",
            "plan_dhw_cheapest_first",
            "apply_dhw_min_run",
            "clamp_dhw_to_capacity",
            "repair_dhw_floor",
            "dhw_legionella_due",
            "dhw_coil_wood_forecast",
            "store_program_accepted",
            "store_program_plan",
            "ship_charges",
            "hold_to_the_hour",
        ):
            d = ds.get(st)
            if not d:
                continue
            eq = (
                d.get("dhw_only_steps", 0)
                + d.get("ext_dhw_steps", 0)
                + d.get("dhw_step_calls", 0)
                + d.get("traj_dhw_steps", 0)
            )
            parts.append(
                f"{st}(c={int(d.get('calls',0))},eq={int(eq)},lp={int(d.get('linprog_calls',0))},cop={int(d.get('cop_profile_calls',0))},cmiss={int(d.get('cop_col_misses',0))},ms={d.get('cpu_ms',0):.1f})"
            )
        print(f"DHW {r['name']:34s} builds={r['dhw_builds']} tot_ms={bt.get('cpu_ms',0):6.1f} | " + "; ".join(parts))

    # Also aggregate max DHW stage eq across cases
    max_dhw_build_ms = max((r["dhw_stages"].get("build_dhw_total", {}).get("cpu_ms", 0.0) for r in dhw_cases), default=0.0)
    print(f"RESULT dhw_scenarios_examined={len(dhw_cases)} count")
    print(f"RESULT max_dhw_build_total_cpu_ms={max_dhw_build_ms:.2f} ms")
    print(f"RESULT max_dhw_build_share_of_solve_pct={max((r['dhw_stages'].get('build_dhw_total',{}).get('cpu_ms',0)/max(r['proc_ms'],1e-6)*100 for r in dhw_cases), default=0.0):.2f} pct")
    print(f"RESULT max_solve_cpu_ms={max(r['proc_ms'] for r in results):.2f} ms")
    print(f"RESULT max_solve_pi_s={max(r['proc_ms'] for r in results)*5/1000.0:.3f} s")

    # Show all per-label details for scenarios with outliers or extra scenarios
    print("\n=== ALL EXTRA & TWO-ZONE LABEL DETAILS ===")
    for r in results:
        if r["name"].startswith("extra_") or "two_zone" in r["name"] or r["name"] in ("everything_on", "wood_coil", "wood_two_tank", "valve_storage", "horizon_48h"):
            print(f"  [{r['name']}] n={r['n_steps']} cpu_ms={r['proc_ms']:.1f} total_sse={r['total_sse']} traj={r['total_traj_calls']} traj_dhw={r['total_traj_dhw_calls']}")
            for lbl, d in sorted(r["labels"].items()):
                fv = f"{min(d['free_vars'])}..{max(d['free_vars'])}" if d["free_vars"] else "-"
                print(
                    f"    {lbl:28s} ev={d['evals']:4d} min={d['min_sse']:4d} avg={d['avg_sse']:6.1f} max={d['max_sse']:4d} "
                    f"lbf={d['lbfgsb_calls']:2d} nfev={d['lbfgsb_nfev']:4d} bcalls={d['batch_calls']:4d} free={fv}"
                )

    if args.json_out:
        import json
        Path(args.json_out).write_text(json.dumps({"ref_proc_ms": ref_proc, "results": results, "outliers": outliers}, indent=2))

    tf = tot_proc / tot_thr if tot_thr > 0 else 1.0
    print(f"\nRESULT total_proc_ms={tot_proc:.2f} ms")
    print(f"RESULT total_thread_ms={tot_thr:.2f} ms")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.3f} load")
    print(f"RESULT swapins={_swapins()} count")


if __name__ == "__main__":
    main()

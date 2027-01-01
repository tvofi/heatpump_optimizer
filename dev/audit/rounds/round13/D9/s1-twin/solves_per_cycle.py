#!/usr/bin/env python3
"""Measure full solves per coordinator cycle, split by path (incl. shadow/what-if & diagnose).

Metric definition:
  Entries into ``optimizer._multi_start_minimize`` (and ``optimize`` / ``_lbfgsb_run`` /
  ``whatif.reference_cost`` / ``whatif.reference_days`` / ``diagnosis.diagnose_record``)
  during one coordinator cycle across topologies, shadow/what-if paths, price tiles,
  fuse advisor, diagnose, wood coil, priced stops, and zone groups.

Command:
  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D9/s1-twin/solves_per_cycle.py
Perturbation:
  --perturb disable_steady   (passes steady=False to async_simulate; expected down: solves drop by steady_pair)
  --perturb no_price_tiles   (sets price_tiles_enabled=False; expected down: shadow solves -> 0)

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  coord_minimal cycle_optimize_calls = 1 (exact)
  async_simulate steady=True power_cap_kw (cold cache) optimize_calls = 3 (exact: 1 sim + 2 steady_pair)
  async_diagnose_interval optimize_calls = 0 (exact: simulate_step swaps only)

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
import asyncio
import collections
import contextlib
import json
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, "tests/hastub")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import golden
import harness
import stress
from homeassistant.util import dt as dt_util
from heatpump_optimizer import (
    coordinator as coord_mod,
    diagnosis,
    optimizer as opt_mod,
    price_tiles,
    whatif,
)
from heatpump_optimizer.thermal_model import ThermalModel
from heatpump_optimizer.zone_groups import ZoneGroupSpec


def _swapins() -> int:
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except OSError:
        return 0


def _load1() -> float:
    return float(os.getloadavg()[0])


def _build_coord(config: dict[str, Any], *, now: datetime | None = None) -> Any:
    t0 = now or golden.START.replace(tzinfo=golden.SCENARIO_ZONE)
    hass = harness.FakeHass()
    for eid in config.get("pv_forecast_entities") or ():
        hass.states.set(
            eid,
            harness.FakeState(
                "0",
                attributes={
                    "detailedForecast": [
                        {
                            "period_start": (t0 + timedelta(minutes=30 * i)).isoformat(),
                            "pv_estimate": round(max(0.0, 5.0 * np.sin(np.pi * (i - 12) / 24.0)), 3)
                            if 12 <= i <= 36 else 0.0,
                        }
                        for i in range(48)
                    ]
                },
                last_updated=t0,
            ),
        )
    # Minimal indoor/outdoor/dhw sensor states if configured
    for key, val, unit in (
        ("indoor_temp_entity", "20.5", "°C"),
        ("outdoor_temp_entity", "-4.0", "°C"),
        ("dhw_temp_entity", "49.0", "°C"),
        ("house_power_entity", "3.2", "kW"),
        ("heat_pump_power_entity", "1.5", "kW"),
    ):
        eid = config.get(key)
        if eid:
            hass.states.set(
                eid,
                harness.FakeState(val, attributes={"unit_of_measurement": unit}, last_updated=t0),
            )
    entry = harness.FakeEntry(data=config)
    coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry)
    coord._prices = [
        {
            "total": round(0.6 + 0.8 * ((h % 12) / 12.0), 4),
            "starts_at": (t0 + timedelta(hours=h)).isoformat(),
            "level": "NORMAL",
        }
        for h in range(48)
    ]
    coord._weather_forecast = [
        {
            "datetime": (t0 + timedelta(hours=h)).isoformat(),
            "temperature": -5.0 + 3.0 * (h % 24) / 24.0,
            "wind_speed": 3.0,
            "precipitation": 0.0,
            "humidity": 85.0,
        }
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [
        max(0.0, 200.0 * (1.0 - abs(12 - (h % 24)) / 12.0)) for h in range(48)
    ]
    return coord


class SolveProbe:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.counts: collections.Counter[str] = collections.Counter()
        self.msm_by_caller: collections.Counter[str] = collections.Counter()
        self.opt_by_caller: collections.Counter[str] = collections.Counter()
        self.stack: list[str] = []
        self.cpu_ms_by_fn: collections.Counter[str] = collections.Counter()

    def _caller(self) -> str:
        return self.stack[-1] if self.stack else "root"

    @contextlib.contextmanager
    def install(self):
        probe = self
        orig_await_proc = coord_mod._await_process
        orig_opt_in_proc = opt_mod.optimize_in_process
        orig_optimize = opt_mod.HeatPumpOptimizer.optimize
        orig_msm = opt_mod._multi_start_minimize
        orig_lbfgsb = opt_mod._lbfgsb_run
        orig_cont = opt_mod._with_continuation
        orig_gcont = opt_mod._with_group_continuation
        orig_coopt = opt_mod.HeatPumpOptimizer._co_optimize
        orig_avoid = opt_mod._avoid_priced_switches
        orig_self_r = opt_mod._self_priced_rounds
        orig_pub_w = opt_mod._published_walk
        orig_solve_space = opt_mod.HeatPumpOptimizer._solve_space
        orig_solve_space_only = opt_mod.HeatPumpOptimizer._solve_space_only
        orig_relaxed = opt_mod._relaxed_plans
        orig_commit = opt_mod._commit_runs
        orig_served = opt_mod._served_space
        orig_ref_cost = whatif.reference_cost
        orig_ref_days = whatif.reference_days
        orig_steady_pair = whatif.steady_pair
        orig_diagnose = diagnosis.diagnose_record
        orig_sim_step = ThermalModel.simulate_step
        orig_async_sim = coord_mod.HeatPumpOptimizerCoordinator.async_simulate
        orig_tile = coord_mod.HeatPumpOptimizerCoordinator._maybe_refresh_price_tile
        orig_fuse = coord_mod.HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor
        orig_run_opt = coord_mod.HeatPumpOptimizerCoordinator.async_run_optimization
        orig_diag_int = coord_mod.HeatPumpOptimizerCoordinator.async_diagnose_interval
        orig_opt_coord_ref = coord_mod.optimize_in_process

        # Run worker calls inline so our monkeypatches observe every entry.
        async def inline_await_process(hass, fn, *args):
            probe.counts[f"await_process:{getattr(fn, '__qualname__', str(fn))}"] += 1
            t0 = time.thread_time()
            try:
                return fn(*args)
            finally:
                probe.cpu_ms_by_fn[f"await_process:{getattr(fn, '__qualname__', str(fn))}"] += (time.thread_time() - t0) * 1000.0

        def wrap_sync(tag, fn):
            def inner(*a, **k):
                probe.counts[tag] += 1
                probe.stack.append(tag)
                try:
                    return fn(*a, **k)
                finally:
                    probe.stack.pop()
            return inner

        def wrap_async(tag, fn):
            async def inner(*a, **k):
                probe.counts[tag] += 1
                probe.stack.append(tag)
                try:
                    return await fn(*a, **k)
                finally:
                    probe.stack.pop()
            return inner

        def w_optimize(self_o, *a, **k):
            probe.counts["optimize"] += 1
            probe.opt_by_caller[probe._caller()] += 1
            probe.stack.append("optimize")
            try:
                return orig_optimize(self_o, *a, **k)
            finally:
                probe.stack.pop()

        def w_msm(*a, **k):
            probe.counts["_multi_start_minimize"] += 1
            # Record nearest semantic ancestor (excluding generic optimize)
            chain = [s for s in probe.stack if s != "optimize"]
            probe.msm_by_caller[chain[-1] if chain else "top"] += 1
            probe.stack.append("_multi_start_minimize")
            try:
                return orig_msm(*a, **k)
            finally:
                probe.stack.pop()

        def w_sim_step(*a, **k):
            probe.counts["simulate_step"] += 1
            return orig_sim_step(*a, **k)

        coord_mod._await_process = inline_await_process
        coord_mod.optimize_in_process = wrap_sync("optimize_in_process", orig_opt_in_proc)
        opt_mod.optimize_in_process = coord_mod.optimize_in_process
        opt_mod.HeatPumpOptimizer.optimize = w_optimize
        opt_mod._multi_start_minimize = w_msm
        opt_mod._lbfgsb_run = wrap_sync("_lbfgsb_run", orig_lbfgsb)
        opt_mod._with_continuation = wrap_sync("_with_continuation", orig_cont)
        opt_mod._with_group_continuation = wrap_sync("_with_group_continuation", orig_gcont)
        opt_mod.HeatPumpOptimizer._co_optimize = wrap_sync("_co_optimize", orig_coopt)
        opt_mod._avoid_priced_switches = wrap_sync("_avoid_priced_switches", orig_avoid)
        opt_mod._self_priced_rounds = wrap_sync("_self_priced_rounds", orig_self_r)
        opt_mod._published_walk = wrap_sync("_published_walk", orig_pub_w)
        opt_mod.HeatPumpOptimizer._solve_space = wrap_sync("_solve_space", orig_solve_space)
        opt_mod.HeatPumpOptimizer._solve_space_only = wrap_sync("_solve_space_only", orig_solve_space_only)
        opt_mod._relaxed_plans = wrap_sync("_relaxed_plans", orig_relaxed)
        opt_mod._commit_runs = wrap_sync("_commit_runs", orig_commit)
        opt_mod._served_space = wrap_sync("_served_space", orig_served)
        whatif.reference_cost = wrap_sync("whatif.reference_cost", orig_ref_cost)
        whatif.reference_days = wrap_sync("whatif.reference_days", orig_ref_days)
        whatif.steady_pair = wrap_async("whatif.steady_pair", orig_steady_pair)
        diagnosis.diagnose_record = wrap_sync("diagnosis.diagnose_record", orig_diagnose)
        ThermalModel.simulate_step = w_sim_step
        coord_mod.HeatPumpOptimizerCoordinator.async_simulate = wrap_async("async_simulate", orig_async_sim)
        coord_mod.HeatPumpOptimizerCoordinator._maybe_refresh_price_tile = wrap_async("_maybe_refresh_price_tile", orig_tile)
        coord_mod.HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor = wrap_async("_maybe_run_fuse_advisor", orig_fuse)
        coord_mod.HeatPumpOptimizerCoordinator.async_run_optimization = wrap_async("async_run_optimization", orig_run_opt)
        coord_mod.HeatPumpOptimizerCoordinator.async_diagnose_interval = wrap_async("async_diagnose_interval", orig_diag_int)

        try:
            yield self
        finally:
            coord_mod._await_process = orig_await_proc
            coord_mod.optimize_in_process = orig_opt_coord_ref
            opt_mod.optimize_in_process = orig_opt_in_proc
            opt_mod.HeatPumpOptimizer.optimize = orig_optimize
            opt_mod._multi_start_minimize = orig_msm
            opt_mod._lbfgsb_run = orig_lbfgsb
            opt_mod._with_continuation = orig_cont
            opt_mod._with_group_continuation = orig_gcont
            opt_mod.HeatPumpOptimizer._co_optimize = orig_coopt
            opt_mod._avoid_priced_switches = orig_avoid
            opt_mod._self_priced_rounds = orig_self_r
            opt_mod._published_walk = orig_pub_w
            opt_mod.HeatPumpOptimizer._solve_space = orig_solve_space
            opt_mod.HeatPumpOptimizer._solve_space_only = orig_solve_space_only
            opt_mod._relaxed_plans = orig_relaxed
            opt_mod._commit_runs = orig_commit
            opt_mod._served_space = orig_served
            whatif.reference_cost = orig_ref_cost
            whatif.reference_days = orig_ref_days
            whatif.steady_pair = orig_steady_pair
            diagnosis.diagnose_record = orig_diagnose
            ThermalModel.simulate_step = orig_sim_step
            coord_mod.HeatPumpOptimizerCoordinator.async_simulate = orig_async_sim
            coord_mod.HeatPumpOptimizerCoordinator._maybe_refresh_price_tile = orig_tile
            coord_mod.HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor = orig_fuse
            coord_mod.HeatPumpOptimizerCoordinator.async_run_optimization = orig_run_opt
            coord_mod.HeatPumpOptimizerCoordinator.async_diagnose_interval = orig_diag_int


def _snapshot(label: str, probe: SolveProbe, cpu_ms: float, ref_proc_ms: float, extra: str = "") -> dict[str, Any]:
    return {
        "label": label,
        "optimize": probe.counts["optimize"],
        "msm": probe.counts["_multi_start_minimize"],
        "lbfgsb": probe.counts["_lbfgsb_run"],
        "ref_cost": probe.counts["whatif.reference_cost"],
        "ref_days": probe.counts["whatif.reference_days"],
        "diagnose": probe.counts["diagnosis.diagnose_record"],
        "sim_step": probe.counts["simulate_step"],
        "cpu_ms": round(cpu_ms, 2),
        "pi_s": round(cpu_ms * 5.0 / 1000.0, 3),
        "ref_x": round(cpu_ms / max(ref_proc_ms, 1e-6), 2),
        "msm_by_caller": dict(probe.msm_by_caller),
        "opt_by_caller": dict(probe.opt_by_caller),
        "extra": extra,
    }


async def _run_all(probe: SolveProbe, ref_proc_ms: float, perturb: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    # 1. All 6 coordinator_scenarios(), running async_run_optimization + extras
    for name, cfg in golden.coordinator_scenarios().items():
        coord = _build_coord(dict(cfg))
        probe.reset()
        t0 = time.process_time()
        await coord.async_run_optimization()
        # Drain any queued extras via _run_what_if (same as _async_update_data)
        gate = coord_mod.solve_gate.gate_for(coord)
        if gate.extras:
            await coord_mod._run_what_if(gate, gate.extras, 15.0, coord.hass)
        cpu = (time.process_time() - t0) * 1000.0
        rows.append(_snapshot(f"coord:{name}", probe, cpu, ref_proc_ms))

    # 2. Shadow / what-if paths (C12!) on coord_dhw with price_tiles_enabled + main_fuse_amperes
    cfg_wf = {
        **golden.coordinator_scenarios()["coord_dhw"],
        "price_tiles_enabled": (perturb != "no_price_tiles"),
        "main_fuse_amperes": 20,
        "house_power_entity": "sensor.house_power",
    }
    coord = _build_coord(cfg_wf)
    # Main solve first so coord._optimization_result & record exist
    probe.reset()
    t0 = time.process_time()
    await coord.async_run_optimization()
    record = coord._solve_record(coord_mod.plan_step_start(golden.START.replace(tzinfo=golden.SCENARIO_ZONE)), coord._forecast_arrays())
    cpu = (time.process_time() - t0) * 1000.0
    rows.append(_snapshot("wf_setup:main_solve", probe, cpu, ref_proc_ms))

    # 2a. Price tile turns 0, 1, 2 (degree_minus_1, degree_plus_1, power_cap_75 first turn starts clock)
    for turn_i in range(4):
        coord_mod.solve_gate.gate_for(coord).background_taken = False
        probe.reset()
        t0 = time.process_time()
        if turn_i == 3:
            # Advance rotation steady_taken past STEADY_REFRESH_HOURS (6 h) to force cap tile solve!
            rot = price_tiles.rotation(coord)
            if rot.steady_taken is not None:
                rot.steady_taken = rot.steady_taken - timedelta(hours=7)
            rot.cursor = 2
        await coord._maybe_refresh_price_tile(record)
        cpu = (time.process_time() - t0) * 1000.0
        rows.append(_snapshot(f"price_tile:turn_{turn_i}", probe, cpu, ref_proc_ms))

    # 2b. Direct async_simulate: schedule override (target_temp) with steady=True (uses reference_days)
    probe.reset()
    t0 = time.process_time()
    ans_sched = await coord.async_simulate({"target_temp": 20.0}, limited=False, steady=(perturb != "disable_steady"))
    cpu = (time.process_time() - t0) * 1000.0
    rows.append(_snapshot("async_simulate:schedule_steady", probe, cpu, ref_proc_ms, extra=f"keys={sorted(ans_sched.keys())}"))

    # 2b2. Direct async_simulate: comfort_temp_day override with steady=True (moves schedule -> skips steady_pair)
    probe.reset()
    t0 = time.process_time()
    ans_cday = await coord.async_simulate({"comfort_temp_day": 21.0}, limited=False, steady=(perturb != "disable_steady"))
    cpu = (time.process_time() - t0) * 1000.0
    rows.append(_snapshot("async_simulate:comfort_day_steady", probe, cpu, ref_proc_ms, extra=f"keys={sorted(ans_cday.keys())}"))

    # 2c. Direct async_simulate: power_cap_kw override with steady=True (cold live_steady cache)
    whatif.state_for(coord).live_steady = None
    probe.reset()
    t0 = time.process_time()
    ans_cap_cold = await coord.async_simulate({"power_cap_kw": 3.0}, limited=False, steady=(perturb != "disable_steady"))
    cpu = (time.process_time() - t0) * 1000.0
    rows.append(_snapshot("async_simulate:cap_steady_cold", probe, cpu, ref_proc_ms, extra=f"err={ans_cap_cold.get('error')}"))

    # 2d. Direct async_simulate: power_cap_kw override with steady=True (warm live_steady cache)
    probe.reset()
    t0 = time.process_time()
    ans_cap_warm = await coord.async_simulate({"power_cap_kw": 2.5}, limited=False, steady=(perturb != "disable_steady"))
    cpu = (time.process_time() - t0) * 1000.0
    rows.append(_snapshot("async_simulate:cap_steady_warm", probe, cpu, ref_proc_ms, extra=f"err={ans_cap_warm.get('error')}"))

    # 2e. Direct async_simulate: base=record with binding cap & non-binding cap
    probe.reset()
    t0 = time.process_time()
    await coord.async_simulate({"power_cap_kw": 99.0}, limited=False, base=record, steady=(perturb != "disable_steady"))
    cpu = (time.process_time() - t0) * 1000.0
    rows.append(_snapshot("async_simulate:base_nonbinding_cap", probe, cpu, ref_proc_ms))

    # 2f. Degree tile via base=record, steady=False (paced -> reference_cost only)
    probe.reset()
    t0 = time.process_time()
    # Mark a Turn paced via price_tiles.begin or direct reference_cost call
    scratch, inputs, _ = coord._whatif_solve({"target_temp": 20.0}, record.config, record.params, record.inputs.state, coord._forecast_arrays(), record.inputs.start_time, False, coord_mod._capture_whatif(coord, coord._forecast_arrays(), record))
    rc_val = whatif.reference_cost(scratch, inputs)
    cpu = (time.process_time() - t0) * 1000.0
    rows.append(_snapshot("whatif:reference_cost", probe, cpu, ref_proc_ms, extra=f"val={rc_val:.2f}"))

    # 2g. Fuse advisor triggered (calls async_simulate with power_cap_kw, steady=True!)
    coord._fuse.due = None
    coord_mod.solve_gate.gate_for(coord).background_taken = False
    whatif.state_for(coord).live_steady = None
    probe.reset()
    t0 = time.process_time()
    await coord._maybe_run_fuse_advisor(record)
    cpu = (time.process_time() - t0) * 1000.0
    rows.append(_snapshot("fuse_advisor:cold", probe, cpu, ref_proc_ms, extra=f"fuse_kw={coord._fuse_kw()} fuse_due={coord._fuse.due} bg={coord_mod.solve_gate.gate_for(coord).background_taken}"))

    # 2h. Full combined cycle: main solve + price tile (cap due!) + fuse advisor due!
    coord_comb = _build_coord(cfg_wf)
    probe.reset()
    t0 = time.process_time()
    await coord_comb.async_run_optimization()
    # Make cap tile due immediately (simulate 6h later)
    rot_c = price_tiles.rotation(coord_comb)
    rot_c.cursor = 2
    rot_c.steady_taken = golden.START.replace(tzinfo=golden.SCENARIO_ZONE) - timedelta(hours=7)
    gate_c = coord_mod.solve_gate.gate_for(coord_comb)
    n_ext = len(gate_c.extras)
    if gate_c.extras:
        await coord_mod._run_what_if(gate_c, gate_c.extras, 15.0, coord_comb.hass)
    cpu = (time.process_time() - t0) * 1000.0
    rows.append(_snapshot("combined_cycle:main+fuse+cap_tile", probe, cpu, ref_proc_ms, extra=f"extras={n_ext} bg={gate_c.background_taken} fuse_kw={coord_comb._fuse_kw()} fuse_due={coord_comb._fuse.due} cursor={rot_c.cursor}"))

    # 3. async_diagnose_interval (C12!) with a REAL settled interval record
    coord_d = _build_coord(dict(golden.coordinator_scenarios()["coord_two_zone"]))
    coord_d._last_interval_record = {
        "when": golden.START.replace(tzinfo=golden.SCENARIO_ZONE).isoformat(),
        "dt_hours": 0.25,
        "state": coord_d._thermal_state if hasattr(coord_d, "_thermal_state") else coord_d._ctx._current_state,
        "actual": 20.6,
        "planned": {
            "electrical_power": 1.2,
            "outdoor_temp": -4.0,
            "wind_speed": 3.0,
            "precipitation": 0.0,
            "solar_radiation": 50.0,
            "external_heat_kw": 0.0,
            "humidity": 80.0,
            "hour_of_day": 10.0,
        },
        "realised": {
            "electrical_power": 1.5,
            "outdoor_temp": -5.5,
            "wind_speed": 5.0,
            "solar_radiation": 20.0,
            "external_heat_kw": 0.4,
        },
    }
    probe.reset()
    t0 = time.process_time()
    diag_rep = await coord_d.async_diagnose_interval()
    cpu = (time.process_time() - t0) * 1000.0
    rows.append(_snapshot("diagnose:settled_two_zone", probe, cpu, ref_proc_ms, extra=f"report={'ok' if diag_rep else 'None'}"))

    # Also test diagnose with None record
    coord_d._last_interval_record = None
    probe.reset()
    t0 = time.process_time()
    diag_none = await coord_d.async_diagnose_interval()
    cpu = (time.process_time() - t0) * 1000.0
    rows.append(_snapshot("diagnose:no_record", probe, cpu, ref_proc_ms, extra=f"report={'ok' if diag_none else 'None'}"))

    # 4. Heavy single-solve internal fan-out: wood coil + priced stops + branch_descents, cycling_cost, nzone_3
    heavy_specs = {
        "opt:wood_coil": dict(golden.SCENARIOS["wood_coil"]),
        "opt:everything_on": dict(golden.SCENARIOS["everything_on"]),
        "opt:cycling_cost_dhw": {"two_zone": False, "dhw": True, "opt_overrides": {"cycling_cost": 0.5, "clamp_planned_levels": False}},
        "opt:priced_stops_dhw": {"two_zone": False, "dhw": True, "opt_overrides": {"cycling_cost": 0.5, "clamp_planned_levels": False, "duty_switch_stop_probability": (1.0, 0.0), "duty_switch_off_seconds": (501.0, 0.0)}},
        "opt:priced_stops_wood_coil": {
            **golden.SCENARIOS["wood_coil"],
            "opt_overrides": {
                **(golden.SCENARIOS["wood_coil"].get("opt_overrides") or {}),
                "cycling_cost": 0.5,
                "clamp_planned_levels": False,
                "duty_switch_stop_probability": (1.0, 0.0),
                "duty_switch_off_seconds": (501.0, 0.0),
            },
        },
        "opt:nzone_3_dhw": {
            "two_zone": False,
            "dhw": True,
            "param_overrides": {
                "zone_groups": tuple(
                    ZoneGroupSpec(f"g{i}", f"Z{i}", ua_share=1/3, emitter_share=1/3, area_share=1/3, solar_share=1/3,
                                  thermal_mass_kwh_per_k=2.5, emitter_kind="slab" if i == 0 else "radiators",
                                  slab_mass_kwh_per_k=4.0 if i == 0 else 0.0, slab_transfer_kw_per_k=0.5 if i == 0 else 0.0)
                    for i in range(3)
                ),
                "zone_loss_ratios": (1.0, 1.0, 1.0),
            },
        },
    }
    for label, kw in heavy_specs.items():
        case = golden.make(**kw)
        inputs = opt_mod.SolveInputs(
            state=case["state"],
            start_time=golden.START,
            forecast=opt_mod.ForecastSeries(
                prices=case["prices"], outdoor_temps=case["outdoor"],
                wind_speeds=case["wind"], precipitation=case["rain"], solar_radiation=case["solar"],
            ),
        )
        probe.reset()
        t0 = time.process_time()
        res = case["optimizer"].optimize(inputs=inputs)
        cpu = (time.process_time() - t0) * 1000.0
        rows.append(_snapshot(label, probe, cpu, ref_proc_ms, extra=f"st={res.status}"))

    # 5. Also measure one cycle with priced stops + branch_descents=True (first solve of cycle with no pins/repairs)
    wc_b = dict(heavy_specs["opt:priced_stops_wood_coil"])
    case_b = golden.make(**wc_b)
    inputs_b = opt_mod.SolveInputs(
        state=case_b["state"],
        start_time=golden.START,
        forecast=opt_mod.ForecastSeries(
            prices=case_b["prices"], outdoor_temps=case_b["outdoor"],
            wind_speeds=case_b["wind"], precipitation=case_b["rain"], solar_radiation=case_b["solar"],
        ),
    )
    # Also test plain DHW + priced stops + branch_descents=True via hooking _optimize_with_dhw
    orig_owd = opt_mod.HeatPumpOptimizer._optimize_with_dhw
    for lbl_b, base_kw in (
        ("opt:priced_stops_dhw_branch", heavy_specs["opt:priced_stops_dhw"]),
        ("opt:priced_stops_wood_coil_branch", heavy_specs["opt:priced_stops_wood_coil"]),
    ):
        cs = golden.make(**base_kw)
        inp = opt_mod.SolveInputs(
            state=cs["state"], start_time=golden.START,
            forecast=opt_mod.ForecastSeries(
                prices=cs["prices"], outdoor_temps=cs["outdoor"],
                wind_speeds=cs["wind"], precipitation=cs["rain"], solar_radiation=cs["solar"],
            ),
        )
        def force_branch(self_o, h, planner, _orig=orig_owd):
            from dataclasses import replace as _rep
            return _orig(self_o, _rep(h, branch_descents=True), planner)
        opt_mod.HeatPumpOptimizer._optimize_with_dhw = force_branch
        try:
            probe.reset()
            t0 = time.process_time()
            res = cs["optimizer"].optimize(inputs=inp)
            cpu = (time.process_time() - t0) * 1000.0
        finally:
            opt_mod.HeatPumpOptimizer._optimize_with_dhw = orig_owd
        rows.append(_snapshot(lbl_b, probe, cpu, ref_proc_ms, extra=f"st={res.status}"))

    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=("none", "disable_steady", "no_price_tiles"), default="none")
    ap.add_argument("--json-out")
    args = ap.parse_args()

    ref_wall, ref_proc, ref_thr = stress.reference_solve()
    print(f"RESULT ref_proc_ms={ref_proc:.3f} ms")

    probe = SolveProbe()
    p0 = time.process_time()
    t0 = time.thread_time()
    dt_util.freeze(golden.START.replace(tzinfo=golden.SCENARIO_ZONE))
    try:
        with probe.install():
            rows = asyncio.run(_run_all(probe, ref_proc, args.perturb))
    finally:
        dt_util.freeze(None)
    tot_p = (time.process_time() - p0) * 1000.0
    tot_t = (time.thread_time() - t0) * 1000.0

    print("\n=== SOLVES PER CYCLE TABLE ===")
    for r in rows:
        print(
            f"{r['label']:36s} opt={r['optimize']:2d} msm={r['msm']:2d} lbf={r['lbfgsb']:3d} "
            f"rc={r['ref_cost']} rd={r['ref_days']} diag={r['diagnose']} sstep={r['sim_step']:3d} "
            f"cpu={r['cpu_ms']:7.1f}ms pi={r['pi_s']:6.2f}s ref_x={r['ref_x']:5.1f} {r['extra']}"
        )
        if r["msm_by_caller"]:
            print(f"    msm_by_caller={r['msm_by_caller']}")

    by_lbl = {r["label"]: r for r in rows}
    if "async_simulate:cap_steady_cold" in by_lbl:
        print(f"RESULT cap_steady_cold_optimize={by_lbl['async_simulate:cap_steady_cold']['optimize']} count")
        print(f"RESULT cap_steady_cold_msm={by_lbl['async_simulate:cap_steady_cold']['msm']} count")
        print(f"RESULT cap_steady_cold_pi_s={by_lbl['async_simulate:cap_steady_cold']['pi_s']:.3f} s")
    if "async_simulate:cap_steady_warm" in by_lbl:
        print(f"RESULT cap_steady_warm_optimize={by_lbl['async_simulate:cap_steady_warm']['optimize']} count")
    if "combined_cycle:main+fuse+cap_tile" in by_lbl:
        print(f"RESULT combined_cycle_optimize={by_lbl['combined_cycle:main+fuse+cap_tile']['optimize']} count")
        print(f"RESULT combined_cycle_msm={by_lbl['combined_cycle:main+fuse+cap_tile']['msm']} count")
        print(f"RESULT combined_cycle_pi_s={by_lbl['combined_cycle:main+fuse+cap_tile']['pi_s']:.3f} s")
    if "diagnose:settled_two_zone" in by_lbl:
        print(f"RESULT diagnose_settled_optimize={by_lbl['diagnose:settled_two_zone']['optimize']} count")
        print(f"RESULT diagnose_settled_sim_step={by_lbl['diagnose:settled_two_zone']['sim_step']} count")
    print(f"RESULT max_row_msm={max(r['msm'] for r in rows)} count")
    print(f"RESULT max_row_pi_s={max(r['pi_s'] for r in rows):.3f} s")
    print(f"RESULT over_b1_60s_count={sum(1 for r in rows if r['pi_s'] > 60.0)} count")

    if args.json_out:
        Path(args.json_out).write_text(json.dumps({"ref_proc_ms": ref_proc, "rows": rows}, indent=2))

    tf = tot_p / tot_t if tot_t > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.3f} load")
    print(f"RESULT swapins={_swapins()} count")


if __name__ == "__main__":
    main()

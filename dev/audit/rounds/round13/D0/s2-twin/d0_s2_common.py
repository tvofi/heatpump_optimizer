"""Shared builders, capture hooks, feasibility checks, and RESULT helpers for D0-s2-twin.

Measures: helper module imported by the standalone D0-s2-twin M4/M5/M6 harnesses.
Command: imported from repo root with PYTHONPATH=tests/hastub.
Expected: helper module (no standalone RESULT).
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

import asyncio
import math
import resource
import sys
import threading
import time
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from unittest import mock

_REPO = Path(__file__).resolve().parents[6]
for _p in (_REPO / "tests", _REPO / "custom_components"):
    _s = str(_p)
    if _s not in sys.path:
        sys.path.insert(0, _s)

import numpy as np
from scipy.optimize import minimize

from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from profiles import DT, house, prices, solve_inputs, weather

from heatpump_optimizer import mixing_valve, optimizer as opt_mod, runs
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.fd_gradient import batch_fd_gradient
from heatpump_optimizer.optimizer import (
    HeatPumpOptimizer,
    OptimizationConfig,
    _bounds_supported_by_batch,
    _commit_runs,
    _descent_pair,
    _held_reference,
    _lower_bound_start,
    _lbfgsb_run,
    _price_ranked_start,
    _shipped_and_received,
)
from heatpump_optimizer.thermal_model import (
    ThermalModel,
    ThermalParameters,
    ThermalState,
    WeatherSeries,
    project_planned_levels,
    project_space_against,
)

BASELINE_SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
START = datetime(2026, 1, 15, 0, 0)
SCENARIO_ZONE = timezone.utc

WINTER_PROFILES = (
    "winter_typical",
    "winter_extreme",
    "winter_narrow",
    "winter_moderate",
)
ALL_WEATHERS = ("shoulder", "summer_cool", "summer_warm", "winter_cold", "winter_mild")
TOPOLOGIES = ("single-zone", "two-zone")
DHW_MODES = ("dhw", "no-dhw")
PLANTS = (
    "plain",
    "valve-storage",
    "wood",
    "manual-valve-buffer",
    "flow-setpoint-behind-valve",
)
HORIZONS = (6, 24, 48)


class TimingTracker:
    """Tracks process CPU, thread CPU, load1, and swapins per README contract."""

    def __init__(self) -> None:
        self._p0 = time.process_time()
        self._t0 = time.thread_time()
        self._w0 = time.monotonic()
        self._r0 = resource.getrusage(resource.RUSAGE_SELF)

    def emit(self, prefix: str = "") -> tuple[float, float, int]:
        p = max(time.process_time() - self._p0, 1e-9)
        t = max(time.thread_time() - self._t0, 1e-9)
        tf = p / t
        load1 = 0.0
        try:
            load1 = float(Path("/proc/loadavg").read_text().split()[0])
        except Exception:
            pass
        r1 = resource.getrusage(resource.RUSAGE_SELF)
        swapins = int(max(0, r1.ru_majflt - self._r0.ru_majflt))
        print(f"RESULT {prefix}wall_s={time.monotonic() - self._w0:.3f} s", flush=True)
        print(f"RESULT {prefix}cpu_s={p:.3f} s", flush=True)
        print(f"RESULT thread_factor={tf:.4f} ratio", flush=True)
        print(f"RESULT load1={load1:.2f} load", flush=True)
        print(f"RESULT swapins={swapins} count", flush=True)
        return tf, load1, swapins


def fit_len(arr: np.ndarray, need: int) -> np.ndarray:
    arr = np.asarray(arr, dtype=float)
    if len(arr) >= need:
        return arr[:need].copy()
    reps = int(math.ceil(need / len(arr)))
    return np.tile(arr, reps)[:need].copy()


def plant_config(plant: str, two_zone: bool, dhw: bool) -> dict[str, Any]:
    """Program's own config dict for each of the five d0-grid plants."""
    cfg = house(two_zone=two_zone, dhw=dhw)
    if plant == "plain":
        pass
    elif plant == "valve-storage":
        cfg.update(
            {
                "mixing_valve_mode": "smart_write",
                "mixing_valve_write_entity": "number.valve_write",
                "buffer_tank_volume": 750.0,
                "buffer_max_temperature": 70.0,
            }
        )
    elif plant == "manual-valve-buffer":
        cfg.update(
            {
                "mixing_valve_mode": "manual",
                "buffer_tank_volume": 750.0,
                "buffer_max_temperature": 70.0,
            }
        )
    elif plant == "wood":
        cfg.update(
            {
                "mixing_valve_mode": "manual",
                "buffer_tank_volume": 750.0,
                "buffer_max_temperature": 70.0,
                "wood_tank_top_entity": "sensor.wood_top",
                "wood_tank_volume": 500.0,
                "wood_furnace_enabled": True,
            }
        )
    elif plant == "flow-setpoint-behind-valve":
        cfg.update(
            {
                "mixing_valve_mode": "smart_write",
                "mixing_valve_write_entity": "number.valve_write",
                "mixing_valve_write_target_kind": "flow" if two_zone else "indoor",
                "buffer_tank_volume": 750.0,
                "buffer_max_temperature": 70.0,
                "heat_pump_switch_entity": "switch.hp",
                "space_setpoint_entity": "number.flow_sp",
                "space_setpoint_unit": "flow",
                "pump_duty_mode": "control",
                "power_entity": "sensor.hp_power",
            }
        )
    else:
        raise ValueError(f"unknown plant: {plant}")
    return cfg


def build_grid_cell(
    price_profile: str,
    weather_profile: str,
    topology: str,
    dhw_mode: str,
    plant: str,
    horizon_h: int,
    *,
    settled: bool = True,
    plant_error: float = 1.0,
    start: datetime = START,
    extra_steps: int = 0,
) -> dict[str, Any]:
    """Build optimizer, model, plant model, weather, prices, and settled start."""
    two_zone = topology == "two-zone"
    dhw = dhw_mode == "dhw"
    cfg = plant_config(plant, two_zone, dhw)
    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = dhw
    model = ThermalModel(params)

    opt_cfg = OptimizationConfig.from_mapping(cfg)
    opt_cfg.horizon_hours = float(horizon_h)
    opt_cfg.time_step_minutes = 15.0
    opt = HeatPumpOptimizer(model, opt_cfg)

    plant_params = ThermalParameters.from_config(cfg)
    plant_params.dhw_enabled = dhw
    if plant_error != 1.0:
        plant_params.heat_loss_coefficient *= plant_error
        plant_params.upper_floor_heat_loss *= plant_error
        plant_params.lower_floor_heat_loss *= plant_error
    plant_model = ThermalModel(plant_params)

    need = int(horizon_h / DT) + extra_steps
    pr = fit_len(prices(price_profile, start), need)
    ot, wi, ra, so = (fit_len(a, need) for a in weather(weather_profile, start))
    raw_state = ThermalState(
        room_temperature=21.0,
        slab_temperature=22.0,
        outdoor_temperature=float(ot[0]),
        upper_floor_temperature=21.0,
        lower_floor_temperature=21.0,
        dhw_temperature=50.0,
        dhw_hours_since_legionella=20.0,
        buffer_tank_temperature=35.0,
        wood_tank_temperature=55.0 if plant == "wood" else None,
    )
    if settled:
        w0 = WeatherSeries(
            outdoor_temps=ot[: int(horizon_h / DT)],
            wind_speeds=wi[: int(horizon_h / DT)],
            precipitation=ra[: int(horizon_h / DT)],
            solar_radiation=so[: int(horizon_h / DT)],
        )
        state = _held_reference(model, raw_state, w0, None, opt.target, DT)
        # Keep buffer tank initialized reasonably when not a store / wood
        if plant == "wood":
            state = replace(state, wood_tank_temperature=55.0)
        if plant in ("valve-storage", "manual-valve-buffer", "flow-setpoint-behind-valve", "wood"):
            if state.buffer_tank_temperature is None or state.buffer_tank_temperature < 25.0:
                state = replace(state, buffer_tank_temperature=35.0)
    else:
        state = raw_state

    return {
        "cfg": cfg,
        "params": params,
        "opt_cfg": opt_cfg,
        "model": model,
        "plant_model": plant_model,
        "optimizer": opt,
        "state": state,
        "prices": pr,
        "outdoor": ot,
        "wind": wi,
        "rain": ra,
        "solar": so,
        "start": start,
        "two_zone": two_zone,
        "dhw": dhw,
        "plant": plant,
        "horizon_h": horizon_h,
    }


def coordinator_configs() -> dict[str, dict[str, Any]]:
    """The 6 coordinator scenarios matching tests/golden.py:coordinator_scenarios."""
    base = {
        "tibber_token": "x",
        "weather_entity": "weather.home",
        "target_temperature": 21.0,
        "min_temperature": 17.0,
        "max_temperature": 23.0,
    }
    return {
        "coord_minimal": base,
        "coord_dhw": {
            **base,
            "dhw_tank_volume": 200.0,
            "dhw_setpoint": 55.0,
            "dhw_min_temperature": 45.0,
            "dhw_windows": "06:00-08:30, 17:00-22:00",
        },
        "coord_two_zone": {
            **base,
            "upper_floor_thermal_mass": 3.0,
            "lower_floor_thermal_mass": 8.0,
            "upper_floor_heat_loss": 0.08,
            "lower_floor_heat_loss": 0.07,
        },
        "coord_grid_fee": {
            **base,
            "grid_fee_mode": "rules",
            "grid_fee_rules": "Mon-Fri 06:00-22:00 = 0.25",
            "grid_fee_fixed": 0.05,
            "contract_fixed_price": 1.2,
        },
        "coord_all_features": {
            **base,
            "dhw_tank_volume": 200.0,
            "peak_tariff_enabled": True,
            "peak_tariff_price_per_kw": 45.0,
            "pv_enabled": True,
            "pv_peak_kw": 8.0,
            "pv_export_price": 0.3,
            "away_enabled": True,
            "external_heat_detection_enabled": True,
            "comfort_learning_enabled": True,
            "system_identification_enabled": True,
            "compressor_cycling_cost": 0.5,
        },
        "coord_pv_forecast_sensor": {
            **base,
            "pv_enabled": True,
            "pv_peak_kw": 8.0,
            "pv_export_price": 0.3,
            "pv_forecast_entities": ["sensor.pv_forecast"],
        },
    }


def build_coordinator_cell(
    name: str, price_profile: str, start: datetime = START
) -> dict[str, Any]:
    """Build a coordinator scenario through HeatPumpOptimizerCoordinator's own wiring."""
    cfg = coordinator_configs()[name]
    saved_zone = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = SCENARIO_ZONE
    dt_util.freeze(start)
    try:
        hass = FakeHass()
        for eid in cfg.get("pv_forecast_entities") or ():
            t0 = start.replace(tzinfo=SCENARIO_ZONE)
            hass.states.set(
                eid,
                FakeState(
                    "0",
                    attributes={
                        "detailedForecast": [
                            {
                                "period_start": (t0 + timedelta(minutes=30 * i)).isoformat(),
                                "pv_estimate": round(max(0.0, 5.0 * math.sin(math.pi * (i - 12) / 24.0)), 3)
                                if 12 <= i <= 36
                                else 0.0,
                            }
                            for i in range(48)
                        ]
                    },
                    last_updated=t0,
                ),
            )
        entry = FakeEntry(data=cfg)
        coord = HeatPumpOptimizerCoordinator(hass, entry)
        pr_15m = fit_len(prices(price_profile, start), 96)
        pr_48h = np.tile(pr_15m, 2)
        coord._prices = [
            {
                "total": float(pr_48h[4 * h]),
                "starts_at": (start + timedelta(hours=h)).isoformat(),
                "level": "NORMAL",
            }
            for h in range(48)
        ]
        coord._weather_forecast = [
            {
                "datetime": (start + timedelta(hours=h)).isoformat(),
                "temperature": -5.0 + 3.0 * (h % 24) / 24.0,
                "wind_speed": 3.0,
                "precipitation": 0.0,
                "humidity": 85.0,
            }
            for h in range(48)
        ]
        coord._solar_radiation_forecast = [
            max(0.0, 200.0 * (1 - abs(12 - (h % 24)) / 12.0)) for h in range(48)
        ]
        arrays = coord._forecast_arrays()
        p_arr = np.asarray(arrays[0], dtype=float)
        ot_arr = np.asarray(arrays[1], dtype=float)
        wi_arr = np.asarray(arrays[2], dtype=float)
        ra_arr = np.asarray(arrays[3], dtype=float)
        so_arr = np.asarray(arrays[4], dtype=float)
        pk_arr = np.asarray(arrays[5], dtype=bool)
        pv_arr = np.asarray(arrays[6], dtype=float)

        opt_cfg, params, _ = coord._solve_hubs(len(p_arr), banded=True)
        opt = HeatPumpOptimizer(ThermalModel(params), opt_cfg)
        n = min(len(p_arr), opt.config.n_steps)
        raw_state = ThermalState(
            room_temperature=21.0,
            slab_temperature=22.0,
            outdoor_temperature=float(ot_arr[0]),
            upper_floor_temperature=21.0,
            lower_floor_temperature=21.0,
            dhw_temperature=50.0,
            dhw_hours_since_legionella=20.0,
            buffer_tank_temperature=40.0,
        )
        w0 = WeatherSeries(
            outdoor_temps=ot_arr[:n],
            wind_speeds=wi_arr[:n],
            precipitation=ra_arr[:n],
            solar_radiation=so_arr[:n],
        )
        state = _held_reference(opt.model, raw_state, w0, None, opt.target, opt.config.dt_hours)
        return {
            "coord": coord,
            "cfg": cfg,
            "params": opt.model.params,
            "opt_cfg": opt.config,
            "model": opt.model,
            "optimizer": opt,
            "state": state,
            "prices": p_arr[:n],
            "outdoor": ot_arr[:n],
            "wind": wi_arr[:n],
            "rain": ra_arr[:n],
            "solar": so_arr[:n],
            "price_known": pk_arr[:n],
            "pv_surplus": pv_arr[:n],
            "start": start,
            "two_zone": bool(opt.model.params.two_zone_enabled),
            "dhw": bool(opt.model.params.dhw_enabled),
            "plant": name,
            "horizon_h": opt.config.horizon_hours,
        }
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_zone


def capture_solve(opt: HeatPumpOptimizer, inputs: Any) -> tuple[Any, list[dict[str, Any]], dict[str, Any]]:
    """Run opt.optimize while recording every _multi_start_minimize call and shipped objective."""
    calls: list[dict[str, Any]] = []
    shipped_info: dict[str, Any] = {"horizons": []}
    orig_ms = opt_mod._multi_start_minimize
    orig_objs = opt._solve_objectives

    def wrapped_objs(h):
        traj, obj, obj_batch, paid = orig_objs(h)
        shipped_info["horizons"].append(
            {
                "n_steps": h.n_steps,
                "dt": h.dt,
                "prices": np.asarray(h.prices, dtype=float).copy(),
                "temp_min": np.asarray(h.temp_min_bounds, dtype=float).copy(),
                "temp_max": np.asarray(h.temp_max_bounds, dtype=float).copy(),
                "valve_targets": None if h.valve_targets is None else np.asarray(h.valve_targets, dtype=float).copy(),
                "obj": obj,
                "obj_batch": obj_batch,
                "paid": paid,
                "dhw_req": None if opt._dhw_requirement is None else np.asarray(opt._dhw_requirement, dtype=float).copy(),
                "horizon": h,
            }
        )
        return traj, obj, obj_batch, paid

    def wrapped_ms(objective, starts, bounds, args=(), maxiter=300, batch_objective=None, move_starts=None, free_batch=None):
        kw = {}
        if move_starts is not None:
            kw["move_starts"] = move_starts
        if free_batch is not None:
            kw["free_batch"] = free_batch
        res = orig_ms(
            objective, starts, bounds, args=args, maxiter=maxiter,
            batch_objective=batch_objective, **kw,
        )
        calls.append(
            {
                "objective": objective,
                "batch_objective": batch_objective,
                "free_batch": free_batch,
                "bounds": list(bounds),
                "args": args,
                "maxiter": maxiter,
                "starts": [np.asarray(s, dtype=float).copy() for s in starts],
                "res_x": np.asarray(res.x, dtype=float).copy(),
                "res_fun": float(res.fun),
                "res_nit": int(getattr(res, "nit", -1)),
                "res_nfev": int(getattr(res, "nfev", -1)),
                "res_message": str(getattr(res, "message", "")),
                "ends": np.asarray(getattr(res, "ends", res.x[None, :]), dtype=float).copy(),
                "has_batch": batch_objective is not None and _bounds_supported_by_batch(list(bounds)),
                "horizon_idx": len(shipped_info["horizons"]) - 1,
                "valve_targets": (
                    shipped_info["horizons"][-1]["valve_targets"]
                    if shipped_info["horizons"]
                    else None
                ),
            }
        )
        return res

    with mock.patch.object(opt_mod, "_multi_start_minimize", wrapped_ms), mock.patch.object(
        opt, "_solve_objectives", wrapped_objs
    ):
        result = opt.optimize(inputs=inputs)
    shipped_info["final_dhw_req"] = (
        None if opt._dhw_requirement is None else np.asarray(opt._dhw_requirement, dtype=float).copy()
    )
    shipped_info["final_space_avail"] = (
        None if getattr(opt, "_space_avail", None) is None else np.asarray(opt._space_avail, dtype=float).copy()
    )
    return result, calls, shipped_info


def make_batch_jac(batch_obj, bounds, args=(), eps=1e-8):
    """Exact same forward-difference jac path as production via batch_fd_gradient."""
    def fun_and_jac(x):
        x_arr = np.asarray(x, dtype=float)
        f0 = float(np.asarray(batch_obj(x_arr[None, :], *args), dtype=float)[0])
        grad = batch_fd_gradient(batch_obj, args, x_arr, f0, eps, bounds)
        return f0, grad

    return fun_and_jac


def match_shipped_call(result: Any, calls: list[dict[str, Any]], shipped_info: dict[str, Any]) -> dict[str, Any] | None:
    """Return the _multi_start_minimize call whose horizon/valve_targets/dhw match the shipped result."""
    if not calls:
        return None
    vt_res = np.asarray(result.valve_target_schedule, dtype=float) if result.valve_target_schedule else None
    dpw = np.asarray(result.dhw_power_schedule, dtype=float) if result.dhw_power_schedule else None
    spw = np.asarray(result.power_schedule, dtype=float)
    # Search from the last call backwards for exact valve_targets + dhw match
    for c in reversed(calls):
        vt_c = c["valve_targets"]
        if (vt_res is None) != (vt_c is None):
            continue
        if vt_res is not None and (vt_res.shape != vt_c.shape or not np.allclose(vt_res, vt_c, atol=1e-6)):
            continue
        if c["args"]:
            dhw_c = np.asarray(c["args"][0], dtype=float)
            if dpw is not None and (dhw_c.shape != dpw.shape or not np.allclose(dhw_c, dpw, atol=1e-6)):
                continue
        hrec = shipped_info["horizons"][c["horizon_idx"]]
        if spw.shape[0] != len(c["bounds"]):
            continue
        return {**c, "hrec": hrec}
    return {**calls[-1], "hrec": shipped_info["horizons"][calls[-1]["horizon_idx"]]}


def run_lbfgsb_challenger(
    obj,
    batch_obj,
    x0,
    bounds,
    args=(),
    maxiter=600,
    maxfun=40000,
    eps=1e-8,
    ftol=1e-6,
):
    """Run L-BFGS-B on the exact same objective and jac path as production."""
    lo = np.array([b[0] for b in bounds], dtype=float)
    hi = np.array([b[1] for b in bounds], dtype=float)
    x_init = np.clip(np.asarray(x0, dtype=float), lo, hi)
    opts = {"maxiter": maxiter, "maxfun": maxfun, "ftol": ftol, "eps": eps}
    if batch_obj is not None and _bounds_supported_by_batch(bounds):
        fj = make_batch_jac(batch_obj, bounds, args=args, eps=eps)
        return minimize(fj, x_init, method="L-BFGS-B", jac=True, bounds=bounds, options=opts)
    return minimize(obj, x_init, args=args, method="L-BFGS-B", bounds=bounds, options=opts)


def comfort_violation(model, state, space_kw, weather_series, dt, temp_min, temp_max, valve_targets=None, step_hours=None):
    """Return (below_floor_kh, above_ceil_kh) for a space schedule."""
    room, slab, upper, lower, *_ = model.simulate_trajectory(
        initial_state=state,
        power_schedule=space_kw,
        weather=weather_series,
        dt_hours=dt,
        valve_targets=valve_targets,
        step_hours=step_hours,
    )
    if model.params.two_zone_enabled:
        cold = np.minimum(upper[1:], lower[1:])
        warm = np.maximum(upper[1:], lower[1:])
    else:
        cold = room[1:]
        warm = room[1:]
    below = float(np.sum(np.maximum(0.0, temp_min - cold)) * dt)
    above = float(np.sum(np.maximum(0.0, warm - temp_max)) * dt)
    return below, above


def load_or_empty(x: float | None) -> float:
    return 0.0 if x is None or not math.isfinite(x) else float(x)


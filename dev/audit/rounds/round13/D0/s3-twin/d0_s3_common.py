"""Shared builders and harness utilities for audit round 13, D0-s3-twin.

Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Provides:
- Thread pinning before numpy/scipy import (call pin_threads() first).
- Resource/contention metrics (thread_factor, load1, swapins).
- Program-config-path builders for all 5 d0-grid plants and 6 coordinator scenarios.
"""
from __future__ import annotations

import os
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path


def pin_threads() -> None:
    """Pin BLAS/OpenMP threads to 1 before importing numpy or scipy."""
    for var in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
    ):
        os.environ.setdefault(var, "1")


def setup_paths() -> None:
    """Ensure repo-root relative imports work under PYTHONPATH=tests/hastub."""
    for p in ("tests/hastub", "tests", "custom_components"):
        ap = os.path.abspath(p)
        if ap not in sys.path:
            sys.path.insert(0, ap)


def read_swapins() -> int:
    try:
        for line in Path("/proc/self/status").read_text().splitlines():
            if line.startswith("VmSwap:"):
                return int(line.split()[1])
    except OSError:
        pass
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_nswap)
    except Exception:
        return 0


def read_load1() -> float:
    try:
        return float(os.getloadavg()[0])
    except OSError:
        return -1.0


class Meter:
    def __init__(self) -> None:
        self.p0 = time.process_time()
        self.t0 = time.thread_time()
        self.w0 = time.perf_counter()

    def report(self) -> tuple[float, float, int]:
        dp = time.process_time() - self.p0
        dt = time.thread_time() - self.t0
        tf = (dp / dt) if dt > 1e-6 else 1.0
        l1 = read_load1()
        sw = read_swapins()
        print(f"RESULT thread_factor={tf:.4f} ratio")
        print(f"RESULT load1={l1:.3f} load")
        print(f"RESULT swapins={sw} count")
        return tf, l1, sw


START = datetime(2026, 1, 15)
START_UTC = datetime(2026, 1, 15, tzinfo=timezone.utc)
SEAT_PROFILES = ("summer_typical", "summer_negative", "shoulder", "flat")
ALL_PROFILES = (
    "winter_typical",
    "winter_extreme",
    "winter_narrow",
    "winter_moderate",
    "summer_typical",
    "summer_negative",
    "shoulder",
    "flat",
)
PLANTS = ("plain", "valve-storage", "wood", "manual-valve-buffer", "flow-setpoint-behind-valve")


def plant_overrides(plant: str, dhw: bool) -> dict:
    """Real config-key overrides for the 5 d0-grid plant levels."""
    if plant == "plain":
        return {}
    if plant == "valve-storage":
        return {
            "mixing_valve_mode": "smart_write",
            "mixing_valve_write_entity": "number.valve",
            "buffer_tank_volume": 500.0,
            "mixing_valve_target": 21.0,
        }
    if plant == "manual-valve-buffer":
        return {
            "mixing_valve_mode": "manual",
            "buffer_tank_volume": 500.0,
            "mixing_valve_target": 21.0,
        }
    if plant == "wood":
        return {
            "wood_furnace_enabled": True,
            "wood_tank_volume": 500.0,
            "wood_tank_top_entity": "sensor.wood_tank_top",
            "mixing_valve_mode": "manual",
            "buffer_tank_volume": 500.0,
            "mixing_valve_target": 21.0,
            "dhw_wood_coil_enabled": bool(dhw),
        }
    if plant == "flow-setpoint-behind-valve":
        return {
            "mixing_valve_mode": "smart_write",
            "mixing_valve_write_entity": "number.valve",
            "buffer_tank_volume": 500.0,
            "mixing_valve_target": 21.0,
            "pump_duty_mode": "control",
            "space_setpoint_unit": "flow",
            "space_setpoint_entity": "number.flow_sp",
            "flow_heat_c": 45.0,
        }
    raise ValueError(f"unknown plant: {plant}")


def build_grid_cell(
    price_p: str,
    weather_p: str,
    two_zone: bool,
    dhw: bool,
    plant: str,
    horizon_h: int,
    *,
    start: datetime = START,
    config_extra: dict | None = None,
    days: int = 1,
):
    """Build optimizer, model, initial state, and tiled series for one d0-grid cell."""
    import numpy as np
    from profiles import DT, house, prices, weather
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

    over = plant_overrides(plant, dhw)
    if config_extra:
        over.update(config_extra)
    cfg = house(two_zone=two_zone, dhw=dhw, **over)
    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = bool(dhw)
    model = ThermalModel(params)
    opt_cfg = OptimizationConfig(
        horizon_hours=horizon_h,
        time_step_minutes=15,
        target_temp=cfg["target_temperature"],
        min_temp=cfg["min_temperature"],
        max_temp=cfg["max_temperature"],
    )
    opt = HeatPumpOptimizer(model, opt_cfg)
    n_h = int(horizon_h / DT)
    span = int(days * 24 / DT) + n_h + 4

    def tile(arr):
        a = np.asarray(arr, dtype=float)
        reps = int(np.ceil(span / len(a)))
        return np.tile(a, reps)[:span]

    pr = tile(prices(price_p, start))
    ot, wi, ra, so = (tile(a) for a in weather(weather_p, start))
    t0 = cfg["target_temperature"]
    state = ThermalState(
        room_temperature=t0,
        slab_temperature=t0 + 1.0,
        outdoor_temperature=float(ot[0]),
        upper_floor_temperature=t0,
        lower_floor_temperature=t0,
        dhw_temperature=52.0,
        dhw_hours_since_legionella=20.0,
        buffer_tank_temperature=40.0,
        wood_tank_temperature=60.0 if plant == "wood" else None,
    )
    return {
        "cfg": cfg,
        "params": params,
        "model": model,
        "opt_cfg": opt_cfg,
        "opt": opt,
        "state": state,
        "prices": pr,
        "outdoor_temps": ot,
        "wind_speeds": wi,
        "precipitation": ra,
        "solar_radiation": so,
        "n_h": n_h,
        "dt": DT,
        "start": start,
        "two_zone": two_zone,
        "dhw": dhw,
        "plant": plant,
        "horizon_h": horizon_h,
        "price_p": price_p,
        "weather_p": weather_p,
    }


def parse_cell(cell: str) -> tuple[str, str, bool, bool, str, int]:
    parts = cell.split("/")
    if len(parts) != 6 or not parts[5].endswith("h"):
        raise ValueError(f"bad cell: {cell}")
    return (
        parts[0],
        parts[1],
        parts[2] == "two-zone",
        parts[3] == "dhw",
        parts[4],
        int(parts[5][:-1]),
    )


def build_coord_cell(scenario_name: str, price_p: str, *, days: int = 1, horizon_h: int = 24):
    """Build optimizer/model/state/inputs for a tests/golden.py coordinator_scenarios() entry."""
    import numpy as np
    from golden import coordinator_scenarios
    from harness import FakeEntry, FakeHass, FakeState
    from homeassistant.util import dt as dt_util
    from profiles import DT, prices, weather
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

    scenarios = coordinator_scenarios()
    if scenario_name not in scenarios:
        raise ValueError(f"unknown coordinator scenario: {scenario_name}")
    cfg = dict(scenarios[scenario_name])
    saved_zone = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(START)
    try:
        hass = FakeHass()
        for eid in cfg.get("pv_forecast_entities") or ():
            t0 = START.replace(tzinfo=timezone.utc)
            hass.states.set(
                eid,
                FakeState(
                    "0",
                    attributes={
                        "detailedForecast": [
                            {
                                "period_start": (t0 + timedelta(minutes=30 * i)).isoformat(),
                                "pv_estimate": round(max(0.0, 5.0 * np.sin(np.pi * (i - 12) / 24.0)), 3)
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
        from heatpump_optimizer.coordinator import _ctx_of
        params = coord._thermal_model.params
        model = ThermalModel(params)
        opt_cfg = _ctx_of(coord)._opt_config
        opt = HeatPumpOptimizer(model, opt_cfg)
        h_hours = opt_cfg.horizon_hours
        n_h = int(h_hours / DT)
        span = int(days * 24 / DT) + n_h + 4

        def tile(arr):
            a = np.asarray(arr, dtype=float)
            reps = int(np.ceil(span / len(a)))
            return np.tile(a, reps)[:span]

        pr = tile(prices(price_p, START))
        coord._prices = [
            {
                "total": float(pr[i * 4]),
                "starts_at": (START + timedelta(hours=i)).isoformat(),
                "level": "NORMAL",
            }
            for i in range(int(np.ceil(span / 4)))
        ]
        coord._weather_forecast = [
            {
                "datetime": (START + timedelta(hours=i)).isoformat(),
                "temperature": -5.0 + 3.0 * (i % 24) / 24.0,
                "wind_speed": 3.0,
                "precipitation": 0.0,
                "humidity": 85.0,
            }
            for i in range(int(np.ceil(span / 4)))
        ]
        coord._solar_radiation_forecast = [
            max(0.0, 200.0 * (1.0 - abs(12.0 - (i % 24)) / 12.0))
            for i in range(int(np.ceil(span / 4)))
        ]
        arrays = coord._forecast_arrays()
        ot = tile(arrays[1]) if len(arrays[1]) else tile([-5.0] * 96)
        wi = tile(arrays[2]) if len(arrays[2]) else tile([3.0] * 96)
        ra = tile(arrays[3]) if len(arrays[3]) else tile([0.0] * 96)
        so = tile(arrays[4]) if len(arrays[4]) else tile([0.0] * 96)
        # Keep profile prices directly unless grid_fee_mode is configured; apply grid fee on top if so
        pr_eff = tile(arrays[0]) if cfg.get("grid_fee_mode") else pr
        hum = tile([85.0] * 96)
        pv_surplus = tile(arrays[6]) if (len(arrays) > 6 and arrays[6] is not None and len(arrays[6]) and cfg.get("pv_enabled")) else None
        if pv_surplus is None and cfg.get("pv_enabled"):
            pv_day = np.maximum(0.0, float(cfg.get("pv_peak_kw", 0.0)) * 0.6 * np.sin(np.pi * (np.arange(96) * DT - 6.0) / 12.0))
            pv_day[(np.arange(96) * DT < 6.0) | (np.arange(96) * DT > 18.0)] = 0.0
            pv_surplus = tile(pv_day)
        # Match coordinator default initial state
        t_tgt = float(cfg.get("target_temperature", 21.0))
        state = ThermalState(
            room_temperature=t_tgt,
            slab_temperature=t_tgt + 1.0,
            outdoor_temperature=float(ot[0]),
            upper_floor_temperature=t_tgt,
            lower_floor_temperature=t_tgt,
            dhw_temperature=52.0 if params.dhw_enabled else 50.0,
            dhw_hours_since_legionella=20.0,
            buffer_tank_temperature=40.0,
        )
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_zone
    return {
        "scenario": scenario_name,
        "cfg": cfg,
        "params": params,
        "model": model,
        "opt_cfg": opt_cfg,
        "opt": opt,
        "state": state,
        "prices": pr_eff,
        "outdoor_temps": ot,
        "wind_speeds": wi,
        "precipitation": ra,
        "solar_radiation": so,
        "humidity": hum,
        "pv_surplus": pv_surplus,
        "n_h": n_h,
        "dt": DT,
        "start": START,
        "two_zone": bool(params.several_zones),
        "dhw": bool(params.dhw_enabled),
        "plant": scenario_name,
        "horizon_h": h_hours,
        "price_p": price_p,
        "weather_p": "golden_coord",
    }

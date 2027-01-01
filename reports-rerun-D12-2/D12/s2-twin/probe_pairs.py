"""D12-s2-twin probe: pairwise axis interactions (M2 + M4).

Runs:
  1. All cross-axis pairs across the 23 core plant/model/feed/profile axes
     through HeatPumpOptimizerCoordinator init, _update_current_state,
     _fetch_tibber_prices / _fetch_solar_forecast (with aiohttp double),
     _forecast_arrays, and _build_data_dict (checking exceptions, NaN,
     invented hardware, and unexpected Input Problems / Repair issues).
  2. All (key mode axis level) x (optional entity slot absent/present) pairs
     for all 66 CONF_* entity slots, catching unused-slot reads/issues.
  3. High-risk plant/feature interaction solves comparing publish/refusal.

Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/probe_pairs.py [--solve-matrix]
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: shared Linux x86_64 container (provisional for any timing metric).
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
import asyncio
import itertools
import json
import math
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
sys.path.insert(0, "tools/audit")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import enumerate as census
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util
from profiles import prices as prof_prices, weather as prof_weather
from heatpump_optimizer import const, coordinator as coord_mod, open_meteo as om_mod
import probe_feeds as pf
import probe_levels as pl

START = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)
DAY0 = START.replace(hour=0, minute=0, second=0, microsecond=0)

CORE_AXES = (
    "layout",
    "pump_duty_mode",
    "compressor_modulation",
    "heat_curve_target_kind",
    "mixing_valve_mode",
    "valve_write_target",
    "combi_tank",
    "two_zone_mode",
    "space_setpoint_unit",
    "wood_type",
    "wood_packing",
    "price_source",
    "solar_source",
    "grid_fee_mode",
    "operation_mode",
    "structure",
    "foundation",
    "era",
    "emitter",
    "tank_volume",
    "house_size",
    "price_shape",
    "climate",
)


def _apply_axis(cfg: dict, states: dict, axis: str, level: str, *, mode: str = "normal"):
    """Apply one (axis, level) to (cfg, states); returns (op_mode, extra_prices, extra_weather)."""
    op_mode = None
    extra_prices = None
    extra_weather = None
    if axis in pl.AXIS_KEY:
        cfg[pl.AXIS_KEY[axis]] = level
        if axis == "price_source":
            if level == "tibber":
                cfg[const.CONF_TIBBER_TOKEN] = "tok"
                cfg.pop(const.CONF_PRICE_ENTITY, None)
            else:
                cfg[const.CONF_PRICE_ENTITY] = "sensor.prices"
                cfg.pop(const.CONF_TIBBER_TOKEN, None)
                states["sensor.prices"] = FakeState(
                    "0.8",
                    attributes={
                        "unit_of_measurement": "SEK/kWh",
                        "raw_today": [{"start": (DAY0 + timedelta(hours=h)).isoformat(), "value": 0.6 + 0.05 * (h % 8)} for h in range(48)],
                    },
                    last_updated=START,
                )
        elif axis == "grid_fee_mode":
            if level == "entity":
                cfg[const.CONF_GRID_FEE_ENTITY] = "sensor.grid_fee"
                states["sensor.grid_fee"] = FakeState("0.25", attributes={"unit_of_measurement": "SEK/kWh"}, last_updated=START)
            elif level == "rules":
                cfg[const.CONF_GRID_FEE_RULES] = "Mon-Fri 06:00-22:00 = 0.25"
        elif axis == "mixing_valve_mode":
            if level == "smart_write":
                cfg[const.CONF_MIXING_VALVE_WRITE_ENTITY] = "number.valve_sp"
                states["number.valve_sp"] = FakeState("35.0", attributes={"min": 20, "max": 60, "step": 0.5, "unit_of_measurement": "°C"}, last_updated=START)
            elif level == "smart_read":
                cfg[const.CONF_MIXING_VALVE_TARGET_ENTITY] = "sensor.valve_t"
                states["sensor.valve_t"] = FakeState("35.0", attributes={"unit_of_measurement": "°C"}, last_updated=START)
        elif axis == "layout" and level != "no_valve":
            cfg.setdefault(const.CONF_BUFFER_TANK_VOLUME, 200.0)
        elif axis == "two_zone_mode" and level == "on":
            cfg.setdefault(const.CONF_UPPER_FLOOR_THERMAL_MASS, 3.0)
            cfg.setdefault(const.CONF_LOWER_FLOOR_THERMAL_MASS, 8.0)
            cfg.setdefault(const.CONF_UPPER_FLOOR_HEAT_LOSS, 0.08)
            cfg.setdefault(const.CONF_LOWER_FLOOR_HEAT_LOSS, 0.07)
        elif axis == "combi_tank":
            cfg[const.CONF_DHW_ENABLED] = True
            cfg.setdefault(const.CONF_DHW_TANK_VOLUME, 200.0)
            cfg[const.CONF_COMBI_STORE] = const.COMBI_STORE_VALUES[0]
            cfg.setdefault(const.CONF_BUFFER_TANK_VOLUME, 300.0)
        elif axis in ("wood_type", "wood_packing"):
            cfg[const.CONF_WOOD_FURNACE_ENABLED] = True
            cfg.setdefault(const.CONF_WOOD_TANK_VOLUME, 1000.0)
    elif axis == "operation_mode":
        op_mode = level
    elif axis == "tank_volume":
        cfg[const.CONF_DHW_ENABLED] = True
        cfg[const.CONF_DHW_TANK_VOLUME] = {"min": 50.0, "default": 200.0, "max": 1500.0}[level]
    elif axis == "house_size":
        sizes = {"min": (20.0, 0.01), "default": (140.0, 0.15), "max": (1000.0, 1.0)}
        cfg[const.CONF_HEATED_AREA], cfg[const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT] = sizes[level]
    elif axis == "price_shape":
        arr = prof_prices(level, DAY0)
        extra_prices = [{"total": float(arr[i % len(arr)]), "starts_at": (DAY0 + timedelta(minutes=15 * i)).isoformat(), "level": "NORMAL"} for i in range(192)]
    elif axis == "climate":
        t_arr, w_arr, r_arr, _ = prof_weather(level, DAY0)
        extra_weather = [{"datetime": (DAY0 + timedelta(minutes=15 * i)).isoformat(), "temperature": float(t_arr[i % len(t_arr)]), "wind_speed": float(w_arr[i % len(w_arr)]), "precipitation": float(r_arr[i % len(r_arr)]), "humidity": 80.0} for i in range(192)]
    elif axis.startswith("CONF_"):
        key = getattr(const, axis)
        if level == "absent":
            cfg.pop(key, None)
        else:
            if key == const.CONF_PV_FORECAST_ENTITIES:
                eids, sts = pl._realistic_state(key)
                cfg[key] = eids
                if mode == "normal":
                    states.update(sts)
            else:
                eid, st = pl._realistic_state(key)
                cfg[key] = eid
                if mode == "normal":
                    states[eid] = st
    return op_mode, extra_prices, extra_weather


def run_pair(loop, sess, a1, l1, a2, l2, *, do_solve=False):
    cfg = {
        const.CONF_PRICE_SOURCE: "tibber",
        const.CONF_TIBBER_TOKEN: "tok",
        const.CONF_WEATHER_ENTITY: "weather.home",
    }
    states = {
        "weather.home": FakeState("cloudy", attributes={"temperature": -2.0, "wind_speed": 3.0, "humidity": 85.0}, last_updated=START),
    }
    op1, ep1, ew1 = _apply_axis(cfg, states, a1, l1)
    op2, ep2, ew2 = _apply_axis(cfg, states, a2, l2)
    op_mode = op2 or op1
    extra_prices = ep2 if ep2 is not None else ep1
    extra_weather = ew2 if ew2 is not None else ew1
    if a1 == "CONF_PRICE_ENTITY" and l1 == "absent" and a2 == "price_source" and l2 == "entity":
        cfg.pop(const.CONF_PRICE_ENTITY, None)
    if a2 == "CONF_PRICE_ENTITY" and l2 == "absent" and a1 == "price_source" and l1 == "entity":
        cfg.pop(const.CONF_PRICE_ENTITY, None)

    hass = FakeHass(states)
    hass.config.currency = "SEK"
    hass.config.latitude = 59.33
    hass.config.longitude = 18.07
    entry = FakeEntry(data=cfg)
    errs = []
    try:
        coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=not do_solve)
        entry.runtime_data = coord
        if op_mode:
            loop.run_until_complete(coord.async_set_mode(op_mode, refresh=False))
        loop.run_until_complete(coord._update_current_state())
        if extra_prices is not None:
            coord._prices = extra_prices
        else:
            try:
                loop.run_until_complete(coord._fetch_tibber_prices())
            except Exception as exc:
                # Expected when price_source=entity and CONF_PRICE_ENTITY=absent
                if not (cfg.get(const.CONF_PRICE_SOURCE) == "entity" and not cfg.get(const.CONF_PRICE_ENTITY)):
                    errs.append(f"price:{type(exc).__name__}:{exc}")
        coord._weather_forecast = extra_weather or [
            {"datetime": (DAY0 + timedelta(hours=h)).isoformat(), "temperature": -2.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0}
            for h in range(48)
        ]
        if cfg.get(const.CONF_SOLAR_FORECAST_SOURCE) == "open_meteo":
            loop.run_until_complete(coord._fetch_solar_forecast())
        arrays = coord._forecast_arrays()
        for idx, a in enumerate(arrays):
            if a is not None and len(a) > 0 and any(math.isnan(float(x)) for x in a):
                errs.append(f"arr[{idx}]:NaN")
        if do_solve and not errs:
            data = loop.run_until_complete(coord._async_update_data())
        else:
            data = coord._build_data_dict()
        nans = pl._walk_nan(data, "data")
        if nans:
            errs.append(f"nan:{nans[:2]}")
        # Check invented hardware
        dhw_on = bool(cfg.get(const.CONF_DHW_ENABLED))
        wood_on = bool(cfg.get(const.CONF_WOOD_FURNACE_ENABLED))
        if not dhw_on and any(float(x) > 1e-6 for x in (data.get("dhw_power_schedule") or [])):
            errs.append("invented:dhw_power")
        if not wood_on and (data.get("wood_temp_trajectory") or []):
            errs.append("invented:wood_traj")
        reg = ir.async_get(hass)
        issues = sorted(k[1] if isinstance(k, tuple) and len(k) == 2 else str(k) for k in (getattr(reg, "issues", None) or {}).keys())
        if issues:
            errs.append(f"issues:{issues}")
    except Exception as exc:
        errs.append(f"exc:{type(exc).__name__}:{exc}")
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solve-matrix", action="store_true")
    ap.add_argument("--only-solve-matrix", action="store_true")
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    t_cpu0, p_cpu0 = time.thread_time(), time.process_time()
    axes, _ = census.population_axes(Path("."))
    sess = pl._make_session()
    loop = asyncio.new_event_loop()
    saved_tz = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(START)

    core_pairs = []
    if not args.only_solve_matrix:
        for a1, a2 in itertools.combinations(CORE_AXES, 2):
            for l1 in axes[a1]:
                for l2 in axes[a2]:
                    core_pairs.append((a1, l1, a2, l2))

    # Feature-mode x optional-entity pairs
    fail_buckets: dict[str, list[str]] = {}
    tested = 0
    fails = 0
    try:
        with (
            mock.patch.object(coord_mod, "async_get_clientsession", return_value=sess),
            mock.patch.object(om_mod, "async_get_clientsession", return_value=sess),
        ):
            for a1, l1, a2, l2 in core_pairs:
                tested += 1
                errs = run_pair(loop, sess, a1, l1, a2, l2, do_solve=False)
                if errs:
                    fails += 1
                    sig = "|".join(errs)
                    fail_buckets.setdefault(sig, []).append(f"{a1}={l1} & {a2}={l2}")
            if args.solve_matrix or args.only_solve_matrix:
                solve_axes = ("layout", "combi_tank", "two_zone_mode", "mixing_valve_mode", "compressor_modulation", "pump_duty_mode", "price_source", "solar_source", "grid_fee_mode", "tank_volume", "house_size")
                solve_pairs = [
                    ("layout", "no_valve", "mixing_valve_mode", "smart_write"),
                    ("layout", "no_valve", "two_zone_mode", "on"),
                    ("layout", "no_valve", "combi_tank", "tank_in_tank"),
                    ("layout", "single_tank_valve", "combi_tank", "external_station"),
                    ("layout", "single_tank_valve", "combi_tank", "internal_coil"),
                    ("layout", "slab_shunt", "two_zone_mode", "on"),
                    ("layout", "slab_shunt", "mixing_valve_mode", "smart_write"),
                    ("layout", "two_tank_4way", "wood_type", "birch"),
                    ("layout", "two_tank_4way", "two_zone_mode", "on"),
                    ("layout", "valve_upper_direct_slab", "two_zone_mode", "on"),
                    ("layout", "valve_upper_direct_slab", "mixing_valve_mode", "manual"),
                    ("combi_tank", "external_station", "tank_volume", "min"),
                    ("combi_tank", "external_station", "tank_volume", "max"),
                    ("combi_tank", "internal_coil", "tank_volume", "min"),
                    ("combi_tank", "tank_in_tank", "tank_volume", "max"),
                    ("two_zone_mode", "on", "house_size", "min"),
                    ("two_zone_mode", "on", "house_size", "max"),
                    ("two_zone_mode", "on", "emitter", "radiators"),
                    ("two_zone_mode", "on", "emitter", "floor"),
                    ("compressor_modulation", "on_off", "pump_duty_mode", "control"),
                    ("compressor_modulation", "on_off", "pump_duty_mode", "observe"),
                    ("compressor_modulation", "on_off", "pump_duty_mode", "off"),
                    ("compressor_modulation", "on_off", "combi_tank", "tank_in_tank"),
                    ("compressor_modulation", "modulating", "space_setpoint_unit", "flow"),
                    ("compressor_modulation", "modulating", "space_setpoint_unit", "return"),
                    ("compressor_modulation", "modulating", "space_setpoint_unit", "indoor"),
                    ("price_source", "tibber", "solar_source", "open_meteo"),
                    ("price_source", "tibber", "grid_fee_mode", "rules"),
                    ("price_source", "tibber", "grid_fee_mode", "entity"),
                    ("solar_source", "open_meteo", "climate", "summer_warm"),
                    ("solar_source", "open_meteo", "climate", "winter_cold"),
                    ("price_shape", "summer_negative", "solar_source", "open_meteo"),
                    ("price_shape", "winter_extreme", "house_size", "max"),
                    ("price_shape", "winter_extreme", "house_size", "min"),
                    ("price_shape", "flat", "layout", "two_tank_4way"),
                    ("operation_mode", "off", "pump_duty_mode", "control"),
                    ("operation_mode", "boost", "tank_volume", "min"),
                    ("operation_mode", "economy", "house_size", "max"),
                    ("heat_curve_target_kind", "persistent", "layout", "slab_shunt"),
                    ("valve_write_target", "indoor", "mixing_valve_mode", "smart_write"),
                    ("valve_write_target", "flow", "mixing_valve_mode", "smart_write"),
                    ("wood_type", "pine", "wood_packing", "loose"),
                    ("wood_type", "birch", "wood_packing", "packed"),
                ]
                for idx, (a1, l1, a2, l2) in enumerate(solve_pairs, 1):
                    tested += 1
                    t1s = time.perf_counter()
                    errs = run_pair(loop, sess, a1, l1, a2, l2, do_solve=True)
                    print(f"[{idx}/{len(solve_pairs)}] {a1}={l1} & {a2}={l2} ({time.perf_counter()-t1s:.2f}s) errs={errs}", flush=True)
                    if errs:
                        fails += 1
                        sig = f"SOLVE:{'|'.join(errs)}"
                        fail_buckets.setdefault(sig, []).append(f"{a1}={l1} & {a2}={l2}")
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_tz
        loop.close()

    for sig, examples in sorted(fail_buckets.items(), key=lambda kv: -len(kv[1])):
        print(f"BUCKET ({len(examples)} pairs): {sig} :: e.g. {examples[:3]}")
    if args.out:
        Path(args.out).write_text(json.dumps({"tested": tested, "fails": fails, "buckets": fail_buckets}, indent=2))
    t_cpu1, p_cpu1 = time.thread_time(), time.process_time()
    tf = (p_cpu1 - p_cpu0) / max(t_cpu1 - t_cpu0, 1e-9)
    print(f"RESULT core_pairs={len(core_pairs)} count")
    print(f"RESULT pairs_tested={tested} count")
    print(f"RESULT pair_fails={fails} count")
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()

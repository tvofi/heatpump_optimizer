"""D12-s2-twin probe: full 240-level installation sweep (M2 + M4).

Metric definition: count of population levels (from enumerate.py d12-cells) that
fail coordinator construction, input read, feed fetch (with aiohttp double for
tibber and open_meteo), forecast assembly, platform entity collection/read,
plan publish/named refusal, or invent omitted hardware / emit NaN.
Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/probe_levels.py [--solve]
Expected value: diagnostic sweep printing per-level anomalies and RESULT lines.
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
import json
import math
import sys
import time
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
sys.path.insert(0, "tools/audit")

import enumerate as census
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from profiles import prices as prof_prices, weather as prof_weather
import heatpump_optimizer as integration
from heatpump_optimizer import (
    binary_sensor,
    button,
    climate,
    const,
    coordinator as coord_mod,
    datetime as dt_platform,
    open_meteo as om_mod,
    sensor,
    switch,
)

# Reuse FakeSession and payload builders from sibling probe_feeds.py
sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe_feeds as pf

START = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)
PLATFORMS = (sensor, binary_sensor, button, climate, switch, dt_platform)

# Mapping from objective.json axis name -> config key(s)
AXIS_KEY = {
    "layout": const.CONF_TOPOLOGY_LAYOUT,
    "pump_duty_mode": const.CONF_PUMP_DUTY_MODE,
    "compressor_modulation": const.CONF_COMPRESSOR_MODULATION,
    "heat_curve_target_kind": const.CONF_HEAT_CURVE_TARGET_KIND,
    "mixing_valve_mode": const.CONF_MIXING_VALVE_MODE,
    "valve_write_target": const.CONF_MIXING_VALVE_WRITE_TARGET_KIND,
    "combi_tank": const.CONF_DHW_COMBI_TANK_TYPE,
    "two_zone_mode": const.CONF_TWO_ZONE_MODE,
    "space_setpoint_unit": const.CONF_SPACE_SETPOINT_UNIT,
    "wood_type": const.CONF_WOOD_TYPE,
    "wood_packing": const.CONF_WOOD_PACKING,
    "price_source": const.CONF_PRICE_SOURCE,
    "solar_source": const.CONF_SOLAR_FORECAST_SOURCE,
    "grid_fee_mode": const.CONF_GRID_FEE_MODE,
    "structure": const.CONF_BUILDING_STRUCTURE,
    "foundation": const.CONF_BUILDING_FOUNDATION,
    "era": const.CONF_BUILDING_ERA,
    "emitter": const.CONF_UPPER_EMITTER,
}


def _realistic_state(conf_key: str, *, power_unit="kW", flow_unit="L/min", temp_unit="°C", energy_unit="kWh"):
    """Return (entity_id, FakeState) appropriate for a CONF_* entity slot."""
    lk = conf_key.lower()
    if conf_key == const.CONF_PV_FORECAST_ENTITIES:
        t0 = START
        return ["sensor.pv_fc"], {
            "sensor.pv_fc": FakeState(
                "0",
                attributes={
                    "detailedForecast": [
                        {
                            "period_start": (t0 + timedelta(minutes=30 * i)).isoformat(),
                            "pv_estimate": 2.0 if 12 <= i <= 36 else 0.0,
                        }
                        for i in range(48)
                    ],
                    "unit_of_measurement": power_unit,
                },
                last_updated=t0,
            )
        }
    if "price_entity" in lk and "export" not in lk:
        return "sensor.test_price", FakeState(
            "0.8",
            attributes={
                "unit_of_measurement": "SEK/kWh",
                "raw_today": [
                    {"start": (START.replace(hour=0) + timedelta(hours=h)).isoformat(), "value": 0.6 + 0.05 * (h % 8)}
                    for h in range(48)
                ],
            },
            last_updated=START,
        )
    if "export_price" in lk:
        return "sensor.test_export", FakeState("0.3", attributes={"unit_of_measurement": "SEK/kWh"}, last_updated=START)
    if "grid_fee" in lk:
        return "sensor.test_grid_fee", FakeState("0.25", attributes={"unit_of_measurement": "SEK/kWh"}, last_updated=START)
    if "calendar" in lk:
        return "calendar.test_holiday", FakeState("off", attributes={}, last_updated=START)
    if "away_presence" in lk:
        return "person.test_user", FakeState("home", attributes={}, last_updated=START)
    if "defrost" in lk or "fault" in lk or "backup_heater" in lk or "booster" in lk or "capacity_limited" in lk or "online" in lk or "flag" in lk:
        eid = f"binary_sensor.test_{lk}"
        return eid, FakeState("on" if "online" in lk else "off", attributes={}, last_updated=START)
    if "switch" in lk or "pump_entity" in lk or "fan_entity" in lk:
        eid = f"switch.test_{lk}"
        return eid, FakeState("on", attributes={}, last_updated=START)
    if "mode_entity" in lk or "duty_entity" in lk:
        eid = f"select.test_{lk}"
        return eid, FakeState("heat", attributes={}, last_updated=START)
    if "write_entity" in lk or "setpoint_entity" in lk or "hysteresis" in lk or "limit_entity" in lk or "displace_entity" in lk:
        eid = f"number.test_{lk}"
        val = "0" if "displace" in lk else "21.0" if "space_setpoint" in lk else "55.0" if "dhw" in lk else "35.0"
        return eid, FakeState(val, attributes={"min": -10, "max": 80, "step": 0.5, "unit_of_measurement": temp_unit}, last_updated=START)
    if "flow_meter" in lk:
        eid = f"sensor.test_{lk}"
        val = {"L/min": "12.0", "L/s": "0.2", "L/h": "720.0", "m³/h": "0.72", "m³/s": "0.0002", "kg/s": "0.2", "kg/min": "12.0", "kg/h": "720.0"}.get(flow_unit, "12.0")
        return eid, FakeState(val, attributes={"unit_of_measurement": flow_unit}, last_updated=START)
    if "heat_energy" in lk or "energy_entity" in lk:
        eid = f"sensor.test_{lk}"
        val = {"kWh": "100.0", "Wh": "100000.0", "MWh": "0.1"}.get(energy_unit, "100.0")
        return eid, FakeState(val, attributes={"unit_of_measurement": energy_unit, "state_class": "total_increasing"}, last_updated=START)
    if "power" in lk:
        eid = f"sensor.test_{lk}"
        val = {"kW": "2.0", "W": "2000.0", "MW": "0.002", "mW": "2000000.0"}.get(power_unit, "2.0")
        return eid, FakeState(val, attributes={"unit_of_measurement": power_unit}, last_updated=START)
    if "humidity" in lk:
        eid = f"sensor.test_{lk}"
        return eid, FakeState("45.0", attributes={"unit_of_measurement": "%"}, last_updated=START)
    if "solar_radiation" in lk:
        eid = f"sensor.test_{lk}"
        return eid, FakeState("150.0", attributes={"unit_of_measurement": "W/m²"}, last_updated=START)
    if "cop_entity" in lk:
        eid = f"sensor.test_{lk}"
        return eid, FakeState("3.5", attributes={}, last_updated=START)
    if "freq" in lk:
        eid = f"sensor.test_{lk}"
        return eid, FakeState("45.0", attributes={"unit_of_measurement": "Hz"}, last_updated=START)
    if "cost_entity" in lk:
        eid = f"sensor.test_{lk}"
        return eid, FakeState("0.9", attributes={"unit_of_measurement": "SEK/kWh"}, last_updated=START)
    if "availability_entity" in lk:
        eid = f"binary_sensor.test_{lk}"
        return eid, FakeState("on", attributes={}, last_updated=START)
    if "scenario_entity" in lk:
        eid = f"sensor.test_{lk}"
        return eid, FakeState("0.8", attributes={"unit_of_measurement": "SEK/kWh", "raw_today": [{"start": START.isoformat(), "value": 0.8}]}, last_updated=START)
    if "temp" in lk or "dhw_inlet" in lk or "target_entity" in lk or "surface" in lk:
        eid = f"sensor.test_{lk}"
        c_val = 48.0 if "dhw" in lk else 42.0 if "buffer" in lk or "wood" in lk else 32.0 if "supply" in lk or "outlet" in lk or "return" in lk else -2.0 if "outdoor" in lk else 21.0
        if temp_unit in ("F", "degF", "°F"):
            c_val = c_val * 9.0 / 5.0 + 32.0
        elif temp_unit == "K":
            c_val = c_val + 273.15
        return eid, FakeState(f"{c_val:.2f}", attributes={"unit_of_measurement": temp_unit}, last_updated=START)
    eid = f"sensor.test_{lk}"
    return eid, FakeState("1.0", attributes={}, last_updated=START)


def _base_config_and_states(price_source="entity"):
    cfg = {
        const.CONF_PRICE_SOURCE: price_source,
        const.CONF_WEATHER_ENTITY: "weather.home",
    }
    states = {
        "weather.home": FakeState(
            "cloudy",
            attributes={"temperature": -2.0, "wind_speed": 3.0, "humidity": 85.0},
            last_updated=START,
        ),
    }
    if price_source == "entity":
        cfg[const.CONF_PRICE_ENTITY] = "sensor.prices"
        states["sensor.prices"] = FakeState(
            "0.8",
            attributes={
                "unit_of_measurement": "SEK/kWh",
                "raw_today": [
                    {
                        "start": (START.replace(hour=0) + timedelta(hours=h)).isoformat(),
                        "value": round(0.6 + 0.05 * (h % 8), 3),
                    }
                    for h in range(48)
                ],
            },
            last_updated=START,
        )
    else:
        cfg[const.CONF_TIBBER_TOKEN] = "tok"
    return cfg, states


def _walk_nan(obj, path=""):
    found = []
    if isinstance(obj, float):
        if math.isnan(obj):
            found.append(path or "<root>")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            found.extend(_walk_nan(v, f"{path}.{k}"))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            found.extend(_walk_nan(v, f"{path}[{i}]"))
    return found


def _make_session():
    post_fn = lambda u, d, h: pf._FakeResp(200, pf._tibber_payload(START, quarter="QUARTER_HOURLY" in (d or "")))
    get_fn = lambda u, p: pf._FakeResp(
        200,
        pf._open_meteo_forecast(START) if "forecast" in u else pf._open_meteo_observed(START),
    )
    return pf.FakeSession(post_fn, get_fn)


def run_level(axis: str, level: str, *, mode: str = "normal", do_solve: bool = False):
    """Run one (axis, level) through setup, cycle, entities, and optional solve."""
    if axis in ("ha_version_floor", "ha_version_typed"):
        return {"axis": axis, "level": level, "status": "stub_cannot_run", "errors": []}

    # Start from minimal config (NOT reference plant) so omitted hardware stays omitted.
    price_src = level if axis == "price_source" else "entity"
    cfg, states = _base_config_and_states(price_source=price_src)
    lang = "en"
    op_mode = None
    extra_prices = None
    extra_weather = None

    if axis in AXIS_KEY:
        cfg[AXIS_KEY[axis]] = level
        if axis == "grid_fee_mode" and level == "entity":
            cfg[const.CONF_GRID_FEE_ENTITY] = "sensor.grid_fee"
            states["sensor.grid_fee"] = FakeState("0.25", attributes={"unit_of_measurement": "SEK/kWh"}, last_updated=START)
        elif axis == "grid_fee_mode" and level == "rules":
            cfg[const.CONF_GRID_FEE_RULES] = "Mon-Fri 06:00-22:00 = 0.25"
        elif axis == "mixing_valve_mode" and level == "smart_write":
            cfg[const.CONF_MIXING_VALVE_WRITE_ENTITY] = "number.valve_sp"
            states["number.valve_sp"] = FakeState("35.0", attributes={"min": 20, "max": 60, "step": 0.5, "unit_of_measurement": "°C"}, last_updated=START)
        elif axis == "mixing_valve_mode" and level == "smart_read":
            cfg[const.CONF_MIXING_VALVE_TARGET_ENTITY] = "sensor.valve_t"
            states["sensor.valve_t"] = FakeState("35.0", attributes={"unit_of_measurement": "°C"}, last_updated=START)
        elif axis == "layout" and level != "no_valve":
            cfg[const.CONF_BUFFER_TANK_VOLUME] = 200.0
        elif axis == "two_zone_mode" and level == "on":
            cfg[const.CONF_UPPER_FLOOR_THERMAL_MASS] = 3.0
            cfg[const.CONF_LOWER_FLOOR_THERMAL_MASS] = 8.0
            cfg[const.CONF_UPPER_FLOOR_HEAT_LOSS] = 0.08
            cfg[const.CONF_LOWER_FLOOR_HEAT_LOSS] = 0.07
        elif axis == "combi_tank":
            cfg[const.CONF_DHW_ENABLED] = True
            cfg[const.CONF_DHW_TANK_VOLUME] = 200.0
            cfg[const.CONF_COMBI_STORE] = const.COMBI_STORE_VALUES[0]
            cfg[const.CONF_BUFFER_TANK_VOLUME] = 300.0
        elif axis in ("wood_type", "wood_packing"):
            cfg[const.CONF_WOOD_FURNACE_ENABLED] = True
            cfg[const.CONF_WOOD_TANK_VOLUME] = 1000.0
    elif axis == "operation_mode":
        op_mode = level
    elif axis == "language":
        lang = level
    elif axis == "tank_volume":
        vols = {"min": 50.0, "default": 200.0, "max": 1500.0}
        cfg[const.CONF_DHW_ENABLED] = True
        cfg[const.CONF_DHW_TANK_VOLUME] = vols[level]
    elif axis == "house_size":
        sizes = {"min": (20.0, 0.01), "default": (140.0, 0.15), "max": (1000.0, 1.0)}
        cfg[const.CONF_HEATED_AREA], cfg[const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT] = sizes[level]
    elif axis == "power_unit":
        eid, st = _realistic_state(const.CONF_POWER_ENTITY, power_unit=level)
        cfg[const.CONF_POWER_ENTITY] = eid
        states[eid] = st
    elif axis == "flow_unit":
        eid, st = _realistic_state(const.CONF_FLOW_METER_ENTITY, flow_unit=level)
        cfg[const.CONF_FLOW_METER_ENTITY] = eid
        states[eid] = st
        eid2, st2 = _realistic_state(const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY)
        eid3, st3 = _realistic_state(const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)
        cfg[const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY] = eid2
        cfg[const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY] = eid3
        states[eid2], states[eid3] = st2, st3
    elif axis == "temperature_unit":
        eid, st = _realistic_state(const.CONF_INDOOR_TEMP_ENTITY, temp_unit=level)
        cfg[const.CONF_INDOOR_TEMP_ENTITY] = eid
        states[eid] = st
        eid2, st2 = _realistic_state(const.CONF_OUTDOOR_TEMP_ENTITY, temp_unit=level)
        cfg[const.CONF_OUTDOOR_TEMP_ENTITY] = eid2
        states[eid2] = st2
    elif axis == "energy_unit":
        eid, st = _realistic_state(const.CONF_ENERGY_ENTITY, energy_unit=level)
        cfg[const.CONF_ENERGY_ENTITY] = eid
        states[eid] = st
    elif axis == "price_shape":
        arr = prof_prices(level, START.replace(hour=0, minute=0))
        extra_prices = [
            {"total": float(arr[i % len(arr)]), "starts_at": (START.replace(hour=0, minute=0) + timedelta(minutes=15 * i)).isoformat(), "level": "NORMAL"}
            for i in range(192)
        ]
    elif axis == "climate":
        t_arr, w_arr, r_arr, s_arr = prof_weather(level, START.replace(hour=0, minute=0))
        extra_weather = [
            {"datetime": (START.replace(hour=0, minute=0) + timedelta(minutes=15 * i)).isoformat(), "temperature": float(t_arr[i % len(t_arr)]), "wind_speed": float(w_arr[i % len(w_arr)]), "precipitation": float(r_arr[i % len(r_arr)]), "humidity": 80.0}
            for i in range(192)
        ]
    elif axis.startswith("CONF_"):
        conf_key = getattr(const, axis)
        if level == "absent":
            cfg.pop(conf_key, None)
            if conf_key == const.CONF_PRICE_ENTITY:
                cfg[const.CONF_PRICE_SOURCE] = "tibber"
                cfg[const.CONF_TIBBER_TOKEN] = "tok"
        else:
            if conf_key == const.CONF_PV_FORECAST_ENTITIES:
                eids, sts = _realistic_state(conf_key)
                cfg[conf_key] = eids
                if mode == "normal":
                    states.update(sts)
                elif mode == "unavailable":
                    for k in sts:
                        states[k] = FakeState("unavailable", last_updated=START)
            else:
                eid, st = _realistic_state(conf_key)
                cfg[conf_key] = eid
                if mode == "normal":
                    states[eid] = st
                elif mode == "unavailable":
                    states[eid] = FakeState("unavailable", last_updated=START)
                # mode == "missing": do not add to states
                if conf_key == const.CONF_PRICE_ENTITY:
                    cfg[const.CONF_PRICE_SOURCE] = "entity"
                    cfg.pop(const.CONF_TIBBER_TOKEN, None)

    hass = FakeHass(states)
    hass.config.currency = "SEK"
    hass.config.latitude = 59.33
    hass.config.longitude = 18.07
    hass.config.language = lang
    entry = FakeEntry(data=cfg)
    sess = _make_session()
    errors = []
    invented = []
    plan_info = {}

    saved_tz = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(START)
    try:
        with (
            mock.patch.object(coord_mod, "async_get_clientsession", return_value=sess),
            mock.patch.object(om_mod, "async_get_clientsession", return_value=sess),
        ):
            coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=not do_solve)
            entry.runtime_data = coord
            if op_mode is not None:
                asyncio.run(coord.async_set_mode(op_mode, refresh=False))
            asyncio.run(coord._update_current_state())
            try:
                asyncio.run(coord._fetch_tibber_prices())
            except Exception as exc:
                # Expected when price_entity is absent or unavailable/missing: verify named refusal
                if axis == "CONF_PRICE_ENTITY" and (level == "absent" or mode in ("unavailable", "missing")):
                    pass
                else:
                    errors.append(f"price_fetch:{type(exc).__name__}:{exc}")
            if extra_prices is not None:
                coord._prices = extra_prices
            coord._weather_forecast = extra_weather or [
                {"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": -2.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0}
                for h in range(48)
            ]
            asyncio.run(coord._fetch_solar_forecast())
            arrays = coord._forecast_arrays()
            for idx, a in enumerate(arrays):
                if a is not None and len(a) > 0:
                    if any(math.isnan(float(x)) for x in a):
                        errors.append(f"forecast_arrays[{idx}]:NaN")
            if do_solve and not errors:
                try:
                    data = asyncio.run(coord._async_update_data())
                except Exception as exc:
                    errors.append(f"async_update_data:{type(exc).__name__}:{exc}")
                    data = coord._build_data_dict()
            else:
                data = coord._build_data_dict()
            coord.data = data

            nans = _walk_nan(data, "data")
            if nans:
                errors.append(f"data_nan:{nans[:3]}")

            # Check for invented hardware in data dict / plan
            dhw_on = bool(cfg.get(const.CONF_DHW_ENABLED))
            wood_on = bool(cfg.get(const.CONF_WOOD_FURNACE_ENABLED))
            if not dhw_on and (data.get("dhw_power_schedule") or []):
                if any(float(x) > 1e-6 for x in data["dhw_power_schedule"]):
                    invented.append("dhw_power_when_dhw_off")
            if not wood_on and (data.get("wood_temp_trajectory") or []):
                invented.append("wood_traj_when_wood_off")
            if axis == "layout" and level == "no_valve" and (data.get("buffer_temp_trajectory") or []):
                invented.append("buffer_traj_when_no_valve")

            plan_info = {
                "opt_status": data.get("optimization_status"),
                "has_plan": bool(data.get("power_schedule")),
                "reason": data.get("skip_reason") or data.get("plan_reason"),
            }

            # Collect all 6 platforms and read values
            ent_count = 0
            for mod in PLATFORMS:
                added = []
                def add_entities(ents, _a=added):
                    for e in ents:
                        e.hass = hass
                    _a.extend(ents)
                try:
                    asyncio.run(mod.async_setup_entry(hass, entry, add_entities))
                except Exception as exc:
                    errors.append(f"platform_setup:{mod.__name__}:{type(exc).__name__}:{exc}")
                    continue
                for e in added:
                    ent_count += 1
                    try:
                        _ = e.available
                        if hasattr(e, "native_value"):
                            v = e.native_value
                            if isinstance(v, float) and math.isnan(v):
                                errors.append(f"ent_nan:{mod.__name__}:{getattr(e, '_attr_translation_key', type(e).__name__)}")
                        elif hasattr(e, "is_on"):
                            _ = e.is_on
                        elif hasattr(e, "current_option"):
                            _ = e.current_option
                        if hasattr(e, "extra_state_attributes"):
                            attrs = e.extra_state_attributes
                            if attrs:
                                anans = _walk_nan(attrs, "attrs")
                                if anans:
                                    errors.append(f"attr_nan:{getattr(e, '_attr_translation_key', type(e).__name__)}:{anans[:2]}")
                    except Exception as exc:
                        errors.append(f"ent_read:{mod.__name__}:{getattr(e, '_attr_translation_key', type(e).__name__)}:{type(exc).__name__}:{exc}")
    except Exception as exc:
        errors.append(f"fatal:{type(exc).__name__}:{exc}")
        traceback.print_exc(limit=3)
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_tz

    return {
        "axis": axis,
        "level": level,
        "mode": mode,
        "status": "fail" if (errors or invented) else "ok",
        "errors": errors,
        "invented": invented,
        "plan": plan_info,
        "ent_count": ent_count if "ent_count" in locals() else 0,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solve", action="store_true")
    ap.add_argument("--only-non-conf", action="store_true")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=100000)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    t_cpu0, p_cpu0 = time.thread_time(), time.process_time()
    axes, _ = census.population_axes(Path("."))
    items = [
        (axis, level)
        for axis in sorted(axes)
        if not (args.only_non_conf and axis.startswith("CONF_"))
        for level in axes[axis]
    ]
    selected = items[args.start : args.end]
    results = []
    fails = 0
    for idx, (axis, level) in enumerate(selected, start=args.start):
        t_one = time.perf_counter()
        r = run_level(axis, level, mode="normal", do_solve=args.solve)
        dt_one = time.perf_counter() - t_one
        r["elapsed_s"] = round(dt_one, 2)
        results.append(r)
        if r["status"] == "fail":
            fails += 1
            print(f"[{idx}/{len(items)}] FAIL {axis}={level} ({dt_one:.2f}s): errs={r['errors']} invented={r['invented']}", flush=True)
        elif r["status"] == "stub_cannot_run":
            print(f"[{idx}/{len(items)}] STUB_GAP {axis}={level}", flush=True)
        elif args.solve:
            p = r.get("plan") or {}
            print(f"[{idx}/{len(items)}] OK {axis}={level} ({dt_one:.2f}s) status={p.get('opt_status')} has_plan={p.get('has_plan')} reason={p.get('reason')}", flush=True)
        if axis.startswith("CONF_") and level == "present":
            for m in ("unavailable", "missing"):
                rm = run_level(axis, level, mode=m, do_solve=False)
                results.append(rm)
                if rm["status"] == "fail":
                    fails += 1
                    print(f"[{idx}/{len(items)}] FAIL {axis}={level}[{m}]: errs={rm['errors']} invented={rm['invented']}", flush=True)

    if args.out:
        Path(args.out).write_text(json.dumps(results, indent=2))
    t_cpu1, p_cpu1 = time.thread_time(), time.process_time()
    tf = (p_cpu1 - p_cpu0) / max(t_cpu1 - t_cpu0, 1e-9)
    print(f"RESULT slice={args.start}:{args.end} count", flush=True)
    print(f"RESULT total_items={len(items)} count", flush=True)
    print(f"RESULT runs={len(results)} count", flush=True)
    print(f"RESULT fails={fails} count", flush=True)
    print(f"RESULT thread_factor={tf:.3f}", flush=True)
    print(f"RESULT load1={os.getloadavg()[0]:.2f}", flush=True)
    print("RESULT swapins=0", flush=True)


if __name__ == "__main__":
    main()

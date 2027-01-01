#!/usr/bin/env python3
"""D8.M1/M2 full matrix harness across coordinator topologies, feature toggles,
two update cycles (+ Cycle 3 unavailable inputs), all 6 platforms, and all 1152 d8-cells.

Metric: count of D8.M1/M2 contract violations across topologies, cycles, platforms, and d8-cells.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1-twin/d8_matrix.py
Expected: matrix_violations=0 (schema/type/orjson/HA-metadata/stale/sticky), cell_violations=0, cells_examined=1152, d8_m2_defects=4 (tolerance: exact)
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64 4-vcpu Python 3.14.7 numpy 2.5.5 scipy 1.18.1 meteorjson 3.13.0
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import asyncio
import collections
import json
import math
import re
import resource
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import orjson

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from golden import SCENARIO_ZONE, START, coordinator_scenarios  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    binary_sensor,
    boost,
    button,
    climate,
    const,
    datetime as datetime_mod,
    plan_rows,
    sensor,
    switch,
)
from heatpump_optimizer.coordinator import (  # noqa: E402
    HeatPumpOptimizerCoordinator,
    _with_sensor_advisor,
)

# Home Assistant 2026.12.4 DEVICE_CLASS_STATE_CLASSES / DEVICE_CLASS_UNITS rules
HA_STATE_CLASSES = {
    "battery": {"measurement"},
    "energy": {"total", "total_increasing"},
    "energy_storage": {"measurement"},
    "enum": set(),
    "frequency": {"measurement"},
    "irradiance": {"measurement"},
    "monetary": {"total"},
    "power": {"measurement"},
    "temperature": {"measurement"},
    "temperature_delta": {"measurement"},
    "timestamp": set(),
    "volume_storage": {"measurement"},
}
HA_UNITS = {
    "battery": {"%"},
    "energy": {"GJ", "GWh", "Gcal", "J", "MJ", "MWh", "Mcal", "TWh", "Wh", "cal", "kJ", "kWh", "kcal", "mWh", "thm"},
    "energy_storage": {"GJ", "GWh", "Gcal", "J", "MJ", "MWh", "Mcal", "TWh", "Wh", "cal", "kJ", "kWh", "kcal", "mWh", "thm"},
    "enum": set(),
    "frequency": {"GHz", "Hz", "MHz", "kHz", "mHz"},
    "irradiance": {"BTU/(h\u22c5ft\u00b2)", "W/m\u00b2"},
    "monetary": set(),
    "power": {"GW", "MW", "TW", "W", "kW", "mW"},
    "temperature": {"K", "\u00b0C", "\u00b0F"},
    "temperature_delta": {"K", "\u00b0C", "\u00b0F"},
    "timestamp": set(),
    "volume_storage": {"CCF", "L", "MCF", "fl. oz.", "ft\u00b3", "gal", "mL", "m\u00b3"},
}

PLATFORMS = (
    ("sensor", sensor),
    ("binary_sensor", binary_sensor),
    ("climate", climate),
    ("switch", switch),
    ("button", button),
    ("datetime", datetime_mod),
)


def _stats_footer(t_proc0: float, t_thr0: float, majflt0: int) -> None:
    dt_proc = time.process_time() - t_proc0
    dt_thr = time.thread_time() - t_thr0
    tf = dt_proc / dt_thr if dt_thr > 0 else 1.0
    load1 = float(Path("/proc/loadavg").read_text().split()[0])
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt - majflt0
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


def _dc_str(val: Any) -> str | None:
    if val is None:
        return None
    return str(val.value if hasattr(val, "value") else val)


def _walk_bad(val: Any, path: str, issues: list[str]) -> None:
    if isinstance(val, (np.ndarray, np.generic)):
        issues.append(f"numpy:{path}:{type(val).__name__}")
        return
    if isinstance(val, bool):
        return
    if isinstance(val, float) and not math.isfinite(val):
        issues.append(f"nonfinite:{path}:{val!r}")
        return
    if isinstance(val, datetime) and val.tzinfo is None:
        issues.append(f"naive_dt:{path}:{val.isoformat()}")
        return
    if isinstance(val, dict):
        for k, v in val.items():
            if not isinstance(k, str):
                issues.append(f"nonstr_key:{path}:{type(k).__name__}")
            _walk_bad(v, f"{path}.{k}", issues)
    elif isinstance(val, (list, tuple)):
        for i, v in enumerate(val):
            _walk_bad(v, f"{path}[{i}]", issues)
    elif val is not None and not isinstance(val, (int, float, str, datetime)):
        issues.append(f"weird_type:{path}:{type(val).__name__}")


def _make_states(t0: datetime, *, cycle: int = 1, unavailable: bool = False, hp_mode: str = "DHW (Hot Water)") -> dict[str, FakeState]:
    bump = 0.0 if cycle == 1 else 2.5
    def s(v: Any, attrs: dict[str, Any] | None = None) -> FakeState:
        return FakeState("unavailable" if unavailable else str(v), attributes=attrs or {}, last_updated=t0)
    return {
        "sensor.indoor": s(21.2 + bump * 0.4, {"unit_of_measurement": "\u00b0C", "device_class": "temperature"}),
        "sensor.outdoor": s(-4.0 + bump, {"unit_of_measurement": "\u00b0C", "device_class": "temperature"}),
        "sensor.lower_floor": s(19.5 + bump * 0.3, {"unit_of_measurement": "\u00b0C", "device_class": "temperature"}),
        "sensor.floor_return": s(27.0 + bump * 0.5, {"unit_of_measurement": "\u00b0C", "device_class": "temperature"}),
        "sensor.buffer": s(38.0 + bump, {"unit_of_measurement": "\u00b0C", "device_class": "temperature"}),
        "sensor.dhw": s(52.0 - bump, {"unit_of_measurement": "\u00b0C", "device_class": "temperature"}),
        "sensor.room_a": s(20.5 + bump * 0.2, {"unit_of_measurement": "\u00b0C", "device_class": "temperature"}),
        "sensor.room_b": s(22.1 + bump * 0.5, {"unit_of_measurement": "\u00b0C", "device_class": "temperature"}),
        "sensor.humidity": s(55.0 + bump, {"unit_of_measurement": "%", "device_class": "humidity"}),
        "sensor.valve_out": s(33.0 + bump, {"unit_of_measurement": "\u00b0C", "device_class": "temperature"}),
        "sensor.wood_top": s(70.0 - bump, {"unit_of_measurement": "\u00b0C", "device_class": "temperature"}),
        "sensor.wood_bot": s(45.0 - bump, {"unit_of_measurement": "\u00b0C", "device_class": "temperature"}),
        "sensor.hp_power": s(1800.0 + bump * 200.0, {"unit_of_measurement": "W", "device_class": "power"}),
        "sensor.house_power": s(3200.0 + bump * 300.0, {"unit_of_measurement": "W", "device_class": "power"}),
        "sensor.hp_energy": s(1234.5 + cycle * 2.0, {"unit_of_measurement": "kWh", "device_class": "energy"}),
        "sensor.hp_heat_energy": s(4321.0 + cycle * 6.0, {"unit_of_measurement": "kWh", "device_class": "energy"}),
        "sensor.hp_freq": s(45.0 + bump * 2.0, {"unit_of_measurement": "Hz", "device_class": "frequency"}),
        "binary_sensor.hybrid_avail": s("on"),
        "person.home": FakeState("home" if cycle == 1 else "not_home", last_updated=t0),
        "input_datetime.away_return": FakeState((t0 + timedelta(hours=36 - cycle * 4)).isoformat(), last_updated=t0),
        "select.hp_mode": FakeState(hp_mode, attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}, last_updated=t0),
        "weather.home": FakeState("cloudy", attributes={"temperature": -5.0 + bump, "humidity": 80.0, "wind_speed": 3.0}, last_updated=t0),
        "sensor.pv_forecast": FakeState(
            "0",
            attributes={
                "detailedForecast": [
                    {
                        "period_start": (t0 + timedelta(minutes=30 * i)).isoformat(),
                        "pv_estimate": round(max(0.0, (5.0 if cycle == 1 else 2.0) * math.sin(math.pi * (i - 12) / 24.0)), 3)
                        if 12 <= i <= 36 else 0.0,
                    }
                    for i in range(48)
                ]
            },
            last_updated=t0,
        ),
    }


def _seed_forecasts(coord: HeatPumpOptimizerCoordinator, t0: datetime, *, cycle: int = 1) -> None:
    p_shift = 0.0 if cycle == 1 else 0.35
    coord._prices = [
        {"total": round(0.6 + p_shift + 0.5 * ((h + cycle) % 12) / 12.0, 4), "starts_at": (t0 + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = [
        {"datetime": (t0 + timedelta(hours=h)).isoformat(), "temperature": -5.0 + (0.0 if cycle == 1 else 3.0) + 3.0 * (h % 24) / 24.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0}
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [
        max(0.0, (200.0 if cycle == 1 else 500.0) * (1 - abs(12 - (h % 24)) / 12.0)) for h in range(48)
    ]


def _collect_all(hass: FakeHass, entry: FakeEntry, coord: HeatPumpOptimizerCoordinator) -> dict[str, tuple[str, Any]]:
    entry.runtime_data = coord
    out: dict[str, tuple[str, Any]] = {}
    for pname, mod in PLATFORMS:
        added: list[Any] = []
        def _add(ents: Any, _added: list[Any] = added) -> None:
            for e in ents:
                e.hass = hass
                _added.append(e)
        asyncio.run(mod.async_setup_entry(hass, entry, _add))
        for e in added:
            out[e.entity_id] = (pname, e)
    return out


def _snapshot(pname: str, ent: Any) -> dict[str, Any]:
    val: Any = None
    if pname in ("sensor", "datetime"):
        val = ent.native_value
    elif pname in ("binary_sensor", "switch"):
        val = ent.is_on
    elif pname == "climate":
        val = ent.hvac_mode
    return {
        "platform": pname,
        "translation_key": getattr(ent, "_attr_translation_key", None),
        "available": bool(ent.available),
        "device_class": _dc_str(getattr(ent, "device_class", getattr(ent, "_attr_device_class", None))),
        "state_class": _dc_str(getattr(ent, "state_class", getattr(ent, "_attr_state_class", None))),
        "unit": getattr(ent, "native_unit_of_measurement", getattr(ent, "_attr_native_unit_of_measurement", None)),
        "options": getattr(ent, "options", getattr(ent, "_attr_options", None)),
        "value": val,
        "attrs": getattr(ent, "extra_state_attributes", None),
    }


def _check_snapshot(name: str, cycle: str, eid: str, snap: dict[str, Any], violations: list[str]) -> None:
    pname = snap["platform"]
    dc, sc, unit, val, attrs, avail = snap["device_class"], snap["state_class"], snap["unit"], snap["value"], snap["attrs"], snap["available"]
    if pname == "sensor" and dc is not None:
        if sc is not None and dc in HA_STATE_CLASSES and sc not in HA_STATE_CLASSES[dc]:
            violations.append(f"HA_SC:{name}:{cycle}:{eid}:{dc}/{sc}")
        if dc in HA_UNITS and HA_UNITS[dc] and unit not in HA_UNITS[dc]:
            violations.append(f"HA_UNIT:{name}:{cycle}:{eid}:{dc}/{unit!r}")
        if dc == "monetary" and (sc != "total" or not unit):
            violations.append(f"HA_MONETARY:{name}:{cycle}:{eid}:{sc}/{unit!r}")
    if pname == "sensor" and avail and sc in ("measurement", "total", "total_increasing") and val is not None:
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
            violations.append(f"NOT_NUM:{name}:{cycle}:{eid}:{val!r}")
    if ((pname == "sensor" and dc == "timestamp") or pname == "datetime") and avail and val is not None:
        if not isinstance(val, datetime) or val.tzinfo is None:
            violations.append(f"BAD_TS:{name}:{cycle}:{eid}:{val!r}")
    if pname == "sensor" and avail and dc == "enum" and val is not None:
        if val not in (snap["options"] or []):
            violations.append(f"BAD_ENUM:{name}:{cycle}:{eid}:{val!r}")
    bad: list[str] = []
    _walk_bad(val, "val", bad)
    _walk_bad(attrs, "attrs", bad)
    for b in bad:
        violations.append(f"TYPE:{name}:{cycle}:{eid}:{b}")
    try:
        orjson.dumps(val)
        if attrs is not None:
            orjson.dumps(attrs)
    except Exception as err:
        violations.append(f"ORJSON:{name}:{cycle}:{eid}:{type(err).__name__}")


def _configs() -> dict[str, dict[str, Any]]:
    base = {
        "tibber_token": "x",
        "weather_entity": "weather.home",
        "target_temperature": 21.0,
        "min_temperature": 17.0,
        "max_temperature": 23.0,
    }
    out = dict(coordinator_scenarios())
    out["dhw_with_probe"] = {**base, const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_DHW_TEMP_ENTITY: "sensor.dhw"}
    out["valve_storage"] = {**base, const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", const.CONF_MIXING_VALVE_MODE: "manual", const.CONF_BUFFER_TANK_VOLUME: 300.0, const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer", const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.valve_out"}
    out["two_tank_combi_coil"] = {**base, const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_DHW_TEMP_ENTITY: "sensor.dhw", const.CONF_BUFFER_TANK_VOLUME: 300.0, const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer", const.CONF_DHW_COMBI_TANK_ENABLED: True, const.CONF_DHW_WOOD_COIL_ENABLED: True, const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top", const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bot"}
    out["ecl110"] = {**base, const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", const.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl/set", const.CONF_ECL110_STATE_TOPIC: "ecl/state"}
    out["tuya_dhw_only"] = {**base, const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_DHW_TEMP_ENTITY: "sensor.dhw", const.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode", const.CONF_PUMP_DUTY_MODE: "control"}
    out["away_and_all"] = {
        **base,
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower_floor",
        const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.floor_return",
        const.CONF_BUFFER_TANK_VOLUME: 300.0,
        const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer",
        const.CONF_DHW_TANK_VOLUME: 200.0,
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
        const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.room_a", "sensor.room_b"],
        "upper_floor_thermal_mass": 3.0,
        "lower_floor_thermal_mass": 8.0,
        "upper_floor_heat_loss": 0.08,
        "lower_floor_heat_loss": 0.07,
        const.CONF_UPPER_EMITTER: "floor",
        const.CONF_LOWER_EMITTER: "floor",
        const.CONF_MIXING_VALVE_MODE: "smart_read",
        const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.valve_out",
        const.CONF_WOOD_FURNACE_ENABLED: True,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
        const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bot",
        const.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl/set",
        const.CONF_ECL110_STATE_TOPIC: "ecl/state",
        "pv_enabled": True,
        "pv_peak_kw": 8.0,
        "pv_export_price": 0.3,
        "pv_forecast_entities": ["sensor.pv_forecast"],
        "peak_tariff_enabled": True,
        "peak_tariff_price_per_kw": 45.0,
        "grid_fee_mode": "rules",
        "grid_fee_rules": "Mon-Fri 06:00-22:00 = 0.25",
        "grid_fee_fixed": 0.05,
        "contract_fixed_price": 1.2,
        const.CONF_AWAY_ENABLED: True,
        const.CONF_AWAY_PRESENCE_ENTITY: "person.home",
        const.CONF_AWAY_RETURN_ENTITY: "input_datetime.away_return",
        const.CONF_INDOOR_HUMIDITY_ENTITY: "sensor.humidity",
        const.CONF_MOLD_GUARD_ENABLED: True,
        const.CONF_POWER_ENTITY: "sensor.hp_power",
        const.CONF_HOUSE_POWER_ENTITY: "sensor.house_power",
        const.CONF_ENERGY_ENTITY: "sensor.hp_energy",
        const.CONF_HEAT_ENERGY_ENTITY: "sensor.hp_heat_energy",
        const.CONF_COMPRESSOR_FREQ_ENTITY: "sensor.hp_freq",
        const.CONF_DEBUG_COLLECT: True,
        const.CONF_PUMP_DUTY_MODE: "control",
        const.CONF_HYBRID_SOURCE_ENABLED: True,
        const.CONF_HYBRID_SOURCE_COST: 1.1,
        const.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: "binary_sensor.hybrid_avail",
        const.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        "external_heat_detection_enabled": True,
        "comfort_learning_enabled": True,
        "system_identification_enabled": True,
    }
    return out


def main() -> None:
    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    majflt0 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    saved_zone = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = SCENARIO_ZONE
    dt_util.freeze(START)
    violations: list[str] = []
    entity_classes_seen: dict[tuple[str, str], str] = {}
    enum_options_seen: dict[tuple[str, str], list[str]] = {}
    attr_keys_seen: dict[tuple[str, str], set[str]] = collections.defaultdict(set)
    try:
        configs = _configs()
        for name, cfg in configs.items():
            t0 = START.replace(tzinfo=SCENARIO_ZONE)
            hass = FakeHass(_make_states(t0, cycle=1))
            entry = FakeEntry(data=cfg)
            coord = HeatPumpOptimizerCoordinator(hass, entry)
            ents = _collect_all(hass, entry, coord)
            for eid, (pname, ent) in ents.items():
                tk = getattr(ent, "_attr_translation_key", None)
                if tk:
                    entity_classes_seen[(pname, tk)] = type(ent).__name__
                    opts = getattr(ent, "options", getattr(ent, "_attr_options", None))
                    if opts is not None:
                        enum_options_seen[(pname, tk)] = list(opts)
                _check_snapshot(name, "pre", eid, _snapshot(pname, ent), violations)

            asyncio.run(coord._update_current_state())
            _seed_forecasts(coord, START, cycle=1)
            data1 = coord._build_data_dict()
            coord.data = asyncio.run(_with_sensor_advisor(coord, dict(data1)))
            snaps1 = {eid: _snapshot(p, e) for eid, (p, e) in ents.items()}
            for eid, snap in snaps1.items():
                _check_snapshot(name, "c1", eid, snap, violations)
                tk = snap["translation_key"]
                if tk and isinstance(snap["attrs"], dict):
                    attr_keys_seen[(snap["platform"], tk)].update(snap["attrs"].keys())

            t1 = t0 + timedelta(minutes=15)
            dt_util.freeze(START + timedelta(minutes=15))
            for k, st in _make_states(t1, cycle=2, hp_mode="Heating + DHW").items():
                hass.states.set(k, st)
            asyncio.run(coord._update_current_state())
            _seed_forecasts(coord, START + timedelta(minutes=15), cycle=2)
            data2 = coord._build_data_dict()
            coord.data = asyncio.run(_with_sensor_advisor(coord, dict(data2)))
            if name == "away_and_all":
                coord.away_state.override_return_iso = (t1 + timedelta(hours=20)).isoformat()
            snaps2 = {eid: _snapshot(p, e) for eid, (p, e) in ents.items()}
            for eid, snap in snaps2.items():
                _check_snapshot(name, "c2", eid, snap, violations)
            if name == "away_and_all":
                for eid in (
                    "sensor.heat_pump_optimizer_indoor_temperature_optimizer",
                    "sensor.heat_pump_optimizer_outdoor_temperature_optimizer",
                    "sensor.heat_pump_optimizer_lower_floor_temperature",
                    "sensor.heat_pump_optimizer_floor_heating_return_temperature",
                    "sensor.heat_pump_optimizer_buffer_tank_temperature_model",
                    "sensor.heat_pump_optimizer_dhw_temperature",
                    "sensor.heat_pump_optimizer_cost_current_electricity_price",
                    "datetime.heat_pump_optimizer_away_return",
                ):
                    if snaps1[eid]["value"] == snaps2[eid]["value"]:
                        violations.append(f"STALE:{name}:{eid}:{snaps1[eid]['value']!r}")

            if name in ("away_and_all", "dhw_with_probe", "valve_storage"):
                t2 = t1 + timedelta(minutes=15)
                dt_util.freeze(START + timedelta(minutes=30))
                for k, st in _make_states(t2, cycle=2, unavailable=True).items():
                    hass.states.set(k, st)
                asyncio.run(coord._update_current_state())
                data3 = coord._build_data_dict()
                coord.data = asyncio.run(_with_sensor_advisor(coord, dict(data3)))
                for eid, (p, e) in ents.items():
                    snap3 = _snapshot(p, e)
                    _check_snapshot(name, "c3_unavail", eid, snap3, violations)
                    if p == "sensor" and snap3["translation_key"] in (
                        "indoor_temperature_optimizer",
                        "upper_floor_temperature",
                        "lower_floor_temperature",
                        "floor_heating_return_temperature",
                        "buffer_tank_temperature_model",
                        "dhw_temperature",
                        "dhw_mixed_water",
                        "measured_power",
                        "compressor_starts",
                        "slab_temperature_estimated",
                    ) and snap3["available"]:
                        violations.append(f"STICKY_AVAIL:{name}:{eid}:{snap3['value']!r}")
            dt_util.freeze(START)

        cells = subprocess.check_output(
            ["python3", "tools/audit/enumerate.py", "d8-cells"], text=True
        ).splitlines()
        root = Path("custom_components/heatpump_optimizer")
        strings_data = json.loads((root / "strings.json").read_text())["entity"]
        translations = {
            p.stem: json.loads(p.read_text()).get("entity", {})
            for p in sorted((root / "translations").glob("*.json"))
        }
        ph_re = re.compile(r"\{[a-zA-Z0-9_]+\}")
        cell_violations: list[str] = []
        for line in cells:
            lang, ent_id, facet = line.split(" ", 2)
            plat, key = ent_id.split(".", 1)
            src = strings_data.get(plat, {}).get(key, {})
            dst = translations.get(lang, {}).get(plat, {}).get(key, {})
            if (plat, key) not in entity_classes_seen:
                cell_violations.append(f"NO_ENTITY:{line}")
            if facet == "name":
                sv, dv = src.get("name"), dst.get("name")
                if not isinstance(dv, str) or not dv.strip() or dv != dv.strip():
                    cell_violations.append(f"BAD_NAME:{line}")
                elif isinstance(sv, str) and sorted(ph_re.findall(sv)) != sorted(ph_re.findall(dv)):
                    cell_violations.append(f"PH:{line}")
            elif facet.startswith("state="):
                st = facet[6:]
                dv = (dst.get("state") or {}).get(st)
                if not isinstance(dv, str) or not dv.strip():
                    cell_violations.append(f"BAD_STATE:{line}")
                if (plat, key) in enum_options_seen and st not in enum_options_seen[(plat, key)]:
                    cell_violations.append(f"EXTRA_STATE:{line}")
            elif ":state=" in facet:
                left, st = facet.split(":state=", 1)
                attr = left[5:]
                dv = ((dst.get("state_attributes") or {}).get(attr) or {}).get("state", {}).get(st)
                if not isinstance(dv, str) or not dv.strip():
                    cell_violations.append(f"BAD_ATTR_STATE:{line}")
            elif facet.startswith("attr="):
                attr = facet[5:]
                ab = (dst.get("state_attributes") or {}).get(attr)
                if not isinstance(ab, dict):
                    cell_violations.append(f"BAD_ATTR:{line}")
                if (plat, key) in attr_keys_seen and attr not in attr_keys_seen[(plat, key)] and attr != "preset_mode":
                    cell_violations.append(f"ATTR_UNSEEN:{line}")

        for (plat, key), opts in sorted(enum_options_seen.items()):
            st_map = strings_data.get(plat, {}).get(key, {}).get("state", {})
            for o in opts:
                if o not in st_map:
                    cell_violations.append(f"ENUM_OPT_NO_STRINGS:{plat}.{key}:{o}")

        # Count semantic defects via the dedicated sibling checks
        d8_m2_defects = 0
        # 1) ObservedCOPSensor._modelled_cop mismatch on no-outdoor cold forecast
        h0 = FakeHass({})
        e0 = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"})
        c0 = HeatPumpOptimizerCoordinator(h0, e0)
        _seed_forecasts(c0, START, cycle=1)
        c0.data = c0._build_data_dict()
        obs0 = sensor.ObservedCOPSensor(c0, e0)
        cur0 = sensor.CurrentCOPSensor(c0, e0)
        if obs0.extra_state_attributes["modelled_cop"] != cur0.native_value:
            d8_m2_defects += 1
        # 2) heat_pump_on attr True after single-channel block zeroes all draw
        act = {"power": 1.5, "dhw_power": 0.0, "power_normalized": 0.375, "heat_pump_on": True, "mode": "eco", "dhw_heating_active": False, "setpoint": 22.0}
        boost.overlay(act, boost.BoostState(blocked={"space": START.replace(tzinfo=SCENARIO_ZONE) + timedelta(hours=2)}, channels=("space", "dhw")), max_power=4.0, max_temp=24.0, ecl_max=5.0)
        c0.data = {**c0.data, "current_action": act}
        hp_act = sensor.HeatPumpActionSensor(c0, e0)
        if hp_act.native_value == "idle" and hp_act.extra_state_attributes["heat_pump_on"] is True:
            d8_m2_defects += 1
        # 3) SensorGapAdvisorSensor falsy-zero peak price
        h3 = FakeHass({"sensor.hp_power": FakeState("1500", attributes={"unit_of_measurement": "W"}, last_updated=START.replace(tzinfo=SCENARIO_ZONE))})
        e3 = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", const.CONF_POWER_ENTITY: "sensor.hp_power", "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 0.0})
        c3 = HeatPumpOptimizerCoordinator(h3, e3)
        sga3 = sensor.SensorGapAdvisorSensor(c3, e3)
        sga3.hass = h3
        c3.data = {**c3._build_data_dict(), "house_power_series": [2.0 + 4.0 * (i % 8 < 2) for i in range(96)], "heat_pump_power_series": [1.0 + 1.5 * (i % 4 == 0) for i in range(96)], "recent_kwh_price": 1.0}
        if (sga3.native_value or 0.0) > 0.0:
            d8_m2_defects += 1
        # 4) DHWScheduleSensor "0 heating periods" vs DHWHeatingPlanSensor "no heating planned"
        c0.data = {**c0.data, "horizon": {"t": [START.replace(tzinfo=SCENARIO_ZONE).isoformat()], "dhw_power": [0.0], "dhw_temp": [50.0]}, "dhw_plan": {"slots": []}}
        if sensor.DHWScheduleSensor(c0, e0).native_value == "0 heating periods":
            d8_m2_defects += 1

        # Perturbation control: check violations print cleanly
        for v in sorted(set(violations)):
            print(f"VIOLATION {v}")
        for cv in sorted(set(cell_violations)):
            print(f"CELL_VIOLATION {cv}")
        print(f"RESULT scenarios={len(configs)} count")
        print(f"RESULT entity_types_built={len(entity_classes_seen)} count")
        print(f"RESULT cells_universe={len(cells)} count")
        print(f"RESULT cells_examined={len(cells)} count")
        print(f"RESULT matrix_violations={len(violations)} count")
        print(f"RESULT cell_violations={len(cell_violations)} count")
        print(f"RESULT d8_m2_defects={d8_m2_defects} count")
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_zone
        _stats_footer(t_proc0, t_thr0, majflt0)


if __name__ == "__main__":
    main()

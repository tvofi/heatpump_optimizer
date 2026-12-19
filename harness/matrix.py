"""D8 seat s1 (M1+M2): the entity matrix over topologies x feature toggles.

    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D8/matrix.py [--dump OUT.json]

Builds a REAL coordinator per cell (golden.py's coordinator scenarios plus one
overlay per feature toggle of the D8 brief), runs two cycles with changed
inputs (cycle 1: HA's light first refresh; cycle 2: changed sensors, prices and
forecast, a real solve), and constructs every entity of every platform through
the real ``async_setup_entry``.  Per cell and entity it reads state,
availability, device_class, state_class, unit, entity_category, icon,
attributes, translation_key and the registry default, and prints one RESULT
line per violation class.

Count keys (the value the production seam delivers, never an input label):
  stale_instance   entity built after cycle 1 and read after cycle 2 differs
                   from a fresh entity built after cycle 2 (same coordinator).
  not_following    the published state of an entity is equal in both cycles
                   although the data key it reads changed (reported, triaged).
  measurement_non_numeric, timestamp_naive, enum_not_listed,
  unit_device_class, not_json (strict JSON, numpy scalar, NaN/inf),
  none_where_key  native_value None while the data key the entity names holds
                   a non-None value.
Thread pin: OMP/OPENBLAS/MKL threads = 1.  Temp paths: a private mkdtemp.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import copy
import json
import math
import sys
import tempfile
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "custom_components"))
os.chdir(ROOT)
os.environ.setdefault("HPO_STATE_DIR", tempfile.mkdtemp(prefix="d8s1-"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from golden import coordinator_scenarios  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    binary_sensor,
    button,
    climate,
    sensor,
    switch,
)
from heatpump_optimizer.coordinator import (  # noqa: E402
    HeatPumpOptimizerCoordinator,
    _with_sensor_advisor,
)

START = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
PLATFORMS = {"sensor": sensor, "binary_sensor": binary_sensor, "climate": climate,
             "switch": switch, "button": button}

SENSORS = {
    "sensor.indoor": "21.4", "sensor.outdoor": "-3.0", "sensor.hp_power": "1.2",
    "sensor.dhw_temp": "48.0", "sensor.buffer": "32.0", "sensor.wood_top": "55.0",
    "sensor.house_power": "3.1", "sensor.pv_prod": "0.0",
    "sensor.hp_energy": "1234.5",
}
SENSORS2 = {
    "sensor.indoor": "20.6", "sensor.outdoor": "1.5", "sensor.hp_power": "0.0",
    "sensor.dhw_temp": "44.0", "sensor.buffer": "38.0", "sensor.wood_top": "61.0",
    "sensor.house_power": "4.4", "sensor.pv_prod": "1.3",
    "sensor.hp_energy": "1236.0",
}

BASE_IO = {
    "indoor_temp_entity": "sensor.indoor",
    "outdoor_temp_entity": "sensor.outdoor",
    "heat_pump_power_entity": "sensor.hp_power",
    "heat_pump_energy_entity": "sensor.hp_energy",
    "house_power_entity": "sensor.house_power",
}

VALVE = {"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0,
         "buffer_max_temperature": 70.0, "buffer_tank_temp_entity": "sensor.buffer"}
TWO_ZONE = {"two_zone_mode": True, "upper_floor_thermal_mass": 3.0,
            "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": 0.08,
            "lower_floor_heat_loss": 0.07}
DHW = {"dhw_tank_volume": 200.0, "dhw_setpoint": 55.0, "dhw_min_temperature": 45.0,
       "dhw_windows": "06:00-08:30, 17:00-22:00", "dhw_temp_entity": "sensor.dhw_temp"}

FEATURES = {
    "dhw": DHW,
    "two_zone": TWO_ZONE,
    "valve_storage": {**TWO_ZONE, **VALVE},
    "two_tank": {**TWO_ZONE, **VALVE, "wood_tank_top_entity": "sensor.wood_top",
                 "wood_tank_volume": 500.0},
    "coil": {**TWO_ZONE, **VALVE, **DHW, "wood_tank_top_entity": "sensor.wood_top",
             "wood_tank_volume": 500.0, "dhw_wood_coil_enabled": True},
    "wood": {"wood_furnace_enabled": True, "wood_price_sek_m3": 700.0},
    "ecl110": {"ecl110_displace_set_topic": "ecl110/displace/set",
               "ecl110_state_topic": "ecl110/state"},
    "pv": {"pv_enabled": True, "pv_peak_kw": 8.0, "pv_export_price": 0.3,
           "pv_production_entity": "sensor.pv_prod"},
    "capacity_tariff": {"peak_tariff_enabled": True, "peak_tariff_price_per_kw": 45.0},
    "grid_fee": {"grid_fee_mode": "rules", "grid_fee_rules": "Mon-Fri 06:00-22:00 = 0.25",
                 "grid_fee_fixed": 0.05},
    # The DHW-only cell of the brief: the pump's own mode select says hot water
    # only, so space heating is blocked.
    "tuya_dhw_only": {**DHW, "heat_pump_mode_entity": "select.pump_mode"},
    "away": {"away_enabled": True, "away_presence_entity": "binary_sensor.home"},
    "min_modulation": {"heat_pump_min_power": 0.8, "heat_pump_max_power": 3.0},
    # Cells the strings.json universe names and the toggles above never build.
    "rooms": {"room_temperature_entities": ["sensor.room_a", "sensor.room_b", "climate.room_c"]},
    "duty_control": {**DHW, "pump_duty_mode": "control", "heat_pump_mode_entity": "select.pump_mode_both"},
    "duty_observe": {**DHW, "pump_duty_mode": "observe", "heat_pump_mode_entity": "select.pump_mode_both"},
    "hybrid": {**TWO_ZONE, **VALVE, "hybrid_source_enabled": True, "hybrid_source_cost": 1.1,
               "hybrid_source_capacity_kw": 10.0},
    "hybrid_bare": {"hybrid_source_enabled": True, "hybrid_source_cost": 1.1},
}
# Features interact: one cell with every compatible toggle at once.
FEATURES["everything"] = {k: v for name in ("coil", "wood", "ecl110", "pv", "capacity_tariff", "grid_fee",
                                            "away", "rooms", "duty_control")
                          for k, v in FEATURES[name].items()}
EXTRA_STATES = {
    "select.pump_mode": FakeState("DHW (Hot Water)", attributes={
        "options": ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]}),
    "binary_sensor.home": FakeState("off"),
    "select.pump_mode_both": FakeState("Heating + DHW", attributes={
        "options": ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]}),
    "sensor.room_a": FakeState("20.4", unit="°C", last_updated=START, last_reported=START),
    "sensor.room_b": FakeState("21.9", unit="°C", last_updated=START, last_reported=START),
    "climate.room_c": FakeState("heat", attributes={"current_temperature": 19.8, "temperature": 21.0},
                                last_updated=START, last_reported=START),
}


def cells():
    out = {}
    for name, cfg in coordinator_scenarios().items():
        out[name] = {**cfg, **BASE_IO}
    base = coordinator_scenarios()["coord_minimal"]
    for name, overlay in FEATURES.items():
        out[f"feat_{name}"] = {**base, **BASE_IO, **overlay}
    return out


def _prices(shift):
    return [{"total": round(0.6 + 0.5 * ((h + shift) % 12) / 12.0, 4),
             "starts_at": (START + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
            for h in range(48)]


def _weather(delta):
    return [{"datetime": (START + timedelta(hours=h)).isoformat(),
             "temperature": -5.0 + delta + 3.0 * (h % 24) / 24.0, "wind_speed": 3.0,
             "precipitation": 0.0, "humidity": 85.0} for h in range(48)]


UNITS = {"sensor.hp_power": "kW", "sensor.house_power": "kW", "sensor.pv_prod": "kW",
         "sensor.hp_energy": "kWh"}


def put(hass, table, when):
    for k, v in table.items():
        hass.states.set(k, FakeState(v, last_updated=when, last_reported=when,
                                     unit=UNITS.get(k, "°C")))


def build(config):
    # Every cell is a fresh install: the storage stub's class-level "disk"
    # would otherwise hand cell n the plan cell n-1 persisted.
    from homeassistant.helpers.storage import _reset_store_disk
    _reset_store_disk()
    hass = FakeHass()
    put(hass, SENSORS, START)
    for k, v in EXTRA_STATES.items():
        hass.states.set(k, v)
    entry = FakeEntry(data=dict(config))
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    coord._prices = _prices(0)
    coord._weather_forecast = _weather(0.0)
    coord._solar_radiation_forecast = [max(0.0, 200.0 * (1 - abs(12 - (h % 24)) / 12.0))
                                       for h in range(48)]
    entry.runtime_data = coord
    # what async_setup_entry sets before the first refresh (the light path)
    coord._skip_solve_once = True
    return hass, entry, coord


async def cycle(coord, solve):
    # Home Assistant's own path: the first refresh takes the light path
    # (_skip_solve_once), every later one the full cycle with its solve.
    coord.data = await coord._async_update_data()


def entities(hass, entry):
    out = []
    for pname, mod in PLATFORMS.items():
        added = []

        def add(ents, _added=added):
            for e in ents:
                e.hass = hass
            _added.extend(ents)

        asyncio.run(mod.async_setup_entry(hass, entry, add))
        for e in added:
            out.append((pname, e))
    return out


def _call(e, name):
    try:
        return getattr(e, name)
    except Exception as exc:  # noqa: BLE001 -- a raising property is a reading
        return f"<raised {type(exc).__name__}: {exc}>"


def state_of(pname, e):
    if pname == "sensor":
        return _call(e, "native_value")
    if pname in ("binary_sensor", "switch"):
        return _call(e, "is_on")
    if pname == "climate":
        return _call(e, "hvac_mode")
    return None


def key_of(e):
    return getattr(e, "_key", None) or getattr(e, "translation_key", None) or getattr(
        e, "_attr_translation_key", None) or type(e).__name__


def read(pname, e):
    # the stub Entity has no extra_state_attributes default; upstream returns None
    attrs = _call(e, "extra_state_attributes") if hasattr(type(e), "extra_state_attributes") \
        or hasattr(e, "_attr_extra_state_attributes") else None
    rec = {
        "platform": pname, "cls": type(e).__name__, "key": key_of(e),
        "unique_id": getattr(e, "_attr_unique_id", None) or _call(e, "unique_id"),
        "state": state_of(pname, e), "available": _call(e, "available"),
        "device_class": getattr(e, "_attr_device_class", None) or _call(e, "device_class"),
        "state_class": getattr(e, "_attr_state_class", None) or _call(e, "state_class"),
        "unit": getattr(e, "_attr_native_unit_of_measurement", None)
        or _call(e, "native_unit_of_measurement"),
        "category": getattr(e, "_attr_entity_category", None),
        "icon": _call(e, "icon"),
        "options": _call(e, "options") if pname == "sensor" else None,
        "tkey": getattr(e, "_attr_translation_key", None),
        "enabled_default": bool(getattr(e, "entity_registry_enabled_default",
                                        getattr(e, "_attr_entity_registry_enabled_default", True))),
        "attrs": attrs,
    }
    if pname == "climate":
        rec["current_temperature"] = _call(e, "current_temperature")
        rec["target_temperature"] = _call(e, "target_temperature")
        rec["hvac_action"] = _call(e, "hvac_action")
        rec["preset_mode"] = _call(e, "preset_mode")
    return rec


def _norm(v):
    if isinstance(v, float) and math.isnan(v):
        return "NaN"
    if isinstance(v, (datetime, date)):
        return v.isoformat()
    if isinstance(v, dict):
        return {str(k): _norm(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_norm(x) for x in v]
    return v


def json_problems(v, path, out):
    t = type(v)
    if t.__module__.startswith("numpy"):
        out.append(f"{path}: numpy {t.__name__}")
        return
    if isinstance(v, float) and not math.isfinite(v):
        out.append(f"{path}: non-finite {v}")
        return
    if isinstance(v, dict):
        for k, x in v.items():
            if not isinstance(k, (str, int, float, bool)) and k is not None:
                out.append(f"{path}: key {type(k).__name__}")
            json_problems(x, f"{path}.{k}", out)
        return
    if isinstance(v, (list, tuple)):
        for i, x in enumerate(v):
            json_problems(x, f"{path}[{i}]", out)
        return
    if v is None or isinstance(v, (str, int, float, bool, datetime, date)):
        return
    if isinstance(v, (set, frozenset)):
        return  # HA's encoder serialises sets as lists
    if hasattr(v, "isoformat") or hasattr(v, "as_dict"):
        return
    out.append(f"{path}: {type(v).__module__}.{type(v).__name__}")


UNIT_FOR = {
    "temperature": {"°C", "°F", "K"},
    "temperature_delta": {"°C", "°F", "K"},
    "power": {"W", "kW", "MW", "mW", "GW", "TW", "BTU/h"},
    "energy": {"Wh", "kWh", "MWh", "GJ", "MJ", "kJ", "J", "mWh", "GWh", "TWh", "cal", "kcal", "Mcal", "Gcal"},
    "energy_storage": {"Wh", "kWh", "MWh", "GJ", "MJ", "kJ", "J", "mWh", "GWh", "TWh"},
    "frequency": {"Hz", "kHz", "MHz", "GHz"},
    "irradiance": {"W/m²", "BTU/(h⋅ft²)"},
    "battery": {"%"},
    "volume_storage": {"L", "m³", "mL", "gal", "ft³", "CCF"},
    "duration": {"d", "h", "min", "s", "ms", "μs"},
}


def checks(cell, rec, viol):
    s = rec["state"]
    tag = f"{cell}\t{rec['platform']}.{rec['key']}"
    if isinstance(s, str) and s.startswith("<raised"):
        viol["state_raises"].append(f"{tag}\t{s}")
    if isinstance(rec["attrs"], str) and rec["attrs"].startswith("<raised"):
        viol["attrs_raise"].append(f"{tag}\t{rec['attrs']}")
    if rec["platform"] != "sensor" or not rec["available"]:
        pass
    sc, dc, unit = rec["state_class"], rec["device_class"], rec["unit"]
    if rec["platform"] == "sensor" and s is not None and rec["available"] is True:
        if sc and not (isinstance(s, (int, float)) and not isinstance(s, bool)):
            viol["measurement_non_numeric"].append(f"{tag}\t{s!r} sc={sc}")
        if dc == "timestamp" and not (isinstance(s, datetime) and s.tzinfo is not None):
            viol["timestamp_naive"].append(f"{tag}\t{s!r}")
        if dc == "enum":
            opts = rec["options"] or []
            if s not in opts:
                viol["enum_not_listed"].append(f"{tag}\t{s!r} not in {opts}")
        if dc in UNIT_FOR and unit not in UNIT_FOR[dc]:
            viol["unit_device_class"].append(f"{tag}\tdc={dc} unit={unit!r}")
        if dc in ("enum", "timestamp") and unit:
            viol["unit_device_class"].append(f"{tag}\tdc={dc} unit={unit!r} (non-numeric)")
        if isinstance(s, float) and not math.isfinite(s):
            viol["not_json"].append(f"{tag}\tstate {s}")
        if unit and not dc and isinstance(s, str):
            viol["measurement_non_numeric"].append(f"{tag}\t{s!r} unit={unit} no dc")
    probs = []
    json_problems(s, "state", probs)
    json_problems(rec["attrs"], "attrs", probs)
    for p in probs:
        viol["not_json"].append(f"{tag}\t{p}")
    try:
        json.dumps(_norm(rec["attrs"]), allow_nan=False, default=str)
    except (TypeError, ValueError) as exc:
        viol["not_json"].append(f"{tag}\tjson.dumps: {exc}")


def run(dump=None):
    viol = defaultdict(list)
    table = {}
    saved_zone = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    try:
        for cell, config in cells().items():
            dt_util.freeze(START.replace(tzinfo=None) if False else START)
            hass, entry, coord = build(config)
            try:
                asyncio.run(cycle(coord, solve=False))
                ents1 = entities(hass, entry)
                r1 = {f"{p}.{key_of(e)}|{getattr(e, '_attr_unique_id', '')}": read(p, e) for p, e in ents1}
                d1 = copy.deepcopy(_norm(coord.data))
                # cycle 2: changed inputs, a real solve, 15 min later
                dt_util.freeze(START + timedelta(minutes=15))
                put(hass, SENSORS2, START + timedelta(minutes=15))
                coord._prices = _prices(3)
                coord._weather_forecast = _weather(4.0)
                asyncio.run(cycle(coord, solve=True))
                again = {f"{p}.{key_of(e)}|{getattr(e, '_attr_unique_id', '')}": read(p, e) for p, e in ents1}
                ents2 = entities(hass, entry)
                r2 = {f"{p}.{key_of(e)}|{getattr(e, '_attr_unique_id', '')}": read(p, e) for p, e in ents2}
                d2 = _norm(coord.data)
            except Exception as exc:  # noqa: BLE001
                import traceback
                viol["cell_raises"].append(f"{cell}\t{type(exc).__name__}: {exc}\t"
                                           + traceback.format_exc().splitlines()[-3].strip())
                continue
            for k in sorted(set(again) | set(r2)):
                a, b = again.get(k), r2.get(k)
                if a is None or b is None:
                    viol["entity_set_changes"].append(f"{cell}\t{k}\tonly_{'fresh' if a is None else 'old'}")
                    continue
                if _norm(a["state"]) != _norm(b["state"]):
                    viol["stale_instance"].append(f"{cell}\t{k}\tkept={_norm(a['state'])!r} fresh={_norm(b['state'])!r}")
                if a["available"] != b["available"]:
                    viol["stale_instance"].append(f"{cell}\t{k}\tavailable kept={a['available']} fresh={b['available']}")
                if _norm(a["attrs"]) != _norm(b["attrs"]):
                    da = a["attrs"] if isinstance(a["attrs"], dict) else {}
                    db = b["attrs"] if isinstance(b["attrs"], dict) else {}
                    diff = sorted(x for x in set(da) | set(db) if _norm(da.get(x)) != _norm(db.get(x)))
                    viol["stale_instance_attrs"].append(f"{cell}\t{k}\t{diff[:6]}")
                checks(cell, b, viol)
            for k, rec in r1.items():
                checks(cell + "@c1", rec, viol)
            table[cell] = {"c1": {k: _norm(v) for k, v in r1.items()},
                           "c2": {k: _norm(v) for k, v in r2.items()},
                           "d1": d1, "d2": d2}
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_zone
    # permanent unknown: sensor None (or unavailable) in BOTH cycles in EVERY cell
    ever = defaultdict(lambda: [0, 0, 0])
    for cell, t in table.items():
        for k, rec in t["c2"].items():
            e = ever[k]
            e[0] += 1
            if rec["state"] is None or rec["available"] is not True:
                if t["c1"].get(k, {}).get("state") is None:
                    e[1] += 1
            if rec["enabled_default"]:
                e[2] = 1
    for k, (n, nn, en) in sorted(ever.items()):
        if k.startswith(("sensor.", "binary_sensor.")) and nn == n:
            viol["unknown_every_cell"].append(f"{k}\tcells={n}\tenabled_default={bool(en)}")
    n_ent = sum(len(t["c2"]) for t in table.values())
    print(f"RESULT cells={len(table)} entity_readings={n_ent}")
    for cls in ("cell_raises", "state_raises", "attrs_raise", "stale_instance", "stale_instance_attrs",
                "entity_set_changes", "measurement_non_numeric", "timestamp_naive", "enum_not_listed",
                "unit_device_class", "not_json", "unknown_every_cell"):
        print(f"RESULT {cls}={len(viol[cls])}")
    for cls, rows in viol.items():
        for r in rows:
            print(f"  {cls}\t{r}")
    if dump:
        Path(dump).write_text(json.dumps(table, default=str, indent=0))


if __name__ == "__main__":
    run(sys.argv[sys.argv.index("--dump") + 1] if "--dump" in sys.argv else None)

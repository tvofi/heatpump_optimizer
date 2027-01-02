"""Every sensor slot of one fully equipped house, each failing alone: who reads it, what it says, what changes downstream.

Args: the tree, the JSON file to write, then the slots to drive (none: all). One solve is made and its answer reused, so a
cycle costs no solve; what each cycle HANDS the solve is compared instead. Everything is compared with the house in which
every sensor is live.
"""
import copy
import dataclasses
import json
import os
import sys
import traceback

R = os.getcwd()
sys.path.insert(0, os.path.join(R, "dev/audit/rounds/round13/D17/s1"))
import rig  # noqa: E402
import asyncio  # noqa: E402
import logging  # noqa: E402
from datetime import timedelta  # noqa: E402
from unittest import mock  # noqa: E402

import numpy as np  # noqa: E402
from harness import FakeEntry, FakeState  # noqa: E402
from homeassistant.helpers import storage  # noqa: E402
from heatpump_optimizer import const as c, coordinator as cmod, inputs as inp, notifier  # noqa: E402
from heatpump_optimizer.optimizer import optimize_in_process  # noqa: E402

logging.disable(logging.CRITICAL)
NOW = rig.NOW
H = timedelta(hours=1)
C, W, KW, KWH, HZ, LM = "°C", "W", "kW", "kWh", "Hz", "L/min"

#: slot -> (entity, live value, unit, wild high, wild low)
K = {
    c.CONF_OUTDOOR_TEMP_ENTITY: ("sensor.outdoor", "-3.0", C, "1000000", "-1000000"),
    c.CONF_SOLAR_RADIATION_ENTITY: ("sensor.solar", "120", "W/m²", "1000000", "-1000000"),
    c.CONF_PV_PRODUCTION_ENTITY: ("sensor.pv", "800", W, "1e12", "-1e12"),
    c.CONF_PV_EXPORT_PRICE_ENTITY: ("sensor.pv_export", "0.4", "SEK/kWh", "1000000", "-1000000"),
    c.CONF_INDOOR_TEMP_ENTITY: ("sensor.indoor", "21.0", C, "1000000", "-1000000"),
    c.CONF_LOWER_FLOOR_TEMP_ENTITY: ("sensor.lower", "20.5", C, "1000000", "-1000000"),
    c.CONF_FLOOR_RETURN_TEMP_ENTITY: ("sensor.floor_return", "27", C, "1000000", "-1000000"),
    c.CONF_HEAT_PUMP_SWITCH_ENTITY: ("switch.hp", "on", None, None, None),
    c.CONF_POWER_ENTITY: ("sensor.hp_power", "1500", W, "1e12", "-1e12"),
    c.CONF_ENERGY_ENTITY: ("sensor.hp_energy", "12345", KWH, "1e300", "-1000000"),
    c.CONF_HOUSE_POWER_ENTITY: ("sensor.house_power", "2500", W, "1e12", "-1e12"),
    c.CONF_HEAT_PUMP_MODE_ENTITY: ("select.mode", "Heating", None, None, None),
    c.CONF_HEAT_PUMP_DEFROST_ENTITY: ("binary_sensor.defrost", "off", None, None, None),
    c.CONF_HEAT_PUMP_ONLINE_ENTITY: ("binary_sensor.online", "on", None, None, None),
    c.CONF_HEAT_PUMP_FAULT_ENTITY: ("binary_sensor.fault", "off", None, None, None),
    c.CONF_FLOW_METER_ENTITY: ("sensor.flow", "18", LM, "1e9", "-1000000"),
    c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: ("sensor.supply", "35", C, "1000000", "-1000000"),
    c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: ("sensor.return", "30", C, "1000000", "-1000000"),
    c.CONF_THERMAL_POWER_ENTITY: ("sensor.thermal_power", "4.5", KW, "1e9", "-1000000"),
    c.CONF_HEAT_PUMP_DUTY_ENTITY: ("sensor.duty", "heating", None, None, None),
    c.CONF_HOUSE_FLOW_METER_ENTITY: ("sensor.house_flow", "12", LM, "1e9", "-1000000"),
    c.CONF_HOUSE_SUPPLY_TEMP_ENTITY: ("sensor.house_supply", "33", C, "1000000", "-1000000"),
    c.CONF_HOUSE_RETURN_TEMP_ENTITY: ("sensor.house_return", "28", C, "1000000", "-1000000"),
    c.CONF_SPACE_PUMP_ENTITY: ("switch.space_pump", "on", None, None, None),
    c.CONF_BUFFER_TANK_TEMP_ENTITY: ("sensor.buffer", "40", C, "1000000", "-1000000"),
    c.CONF_MIXING_VALVE_TARGET_ENTITY: ("sensor.valve_target", "24", C, "1000000", "-1000000"),
    c.CONF_DHW_TEMP_ENTITY: ("sensor.dhw", "50", C, "1000000", "-1000000"),
    c.CONF_VVC_PUMP_ENTITY: ("switch.vvc", "off", None, None, None),
    c.CONF_EXTERNAL_HEAT_ENTITY: ("sensor.flue", "20", C, "1000000", "-1000000"),
    c.CONF_WOOD_TANK_TOP_ENTITY: ("sensor.wood_top", "60", C, "1000000", "-1000000"),
    c.CONF_WOOD_TANK_BOTTOM_ENTITY: ("sensor.wood_bottom", "45", C, "1000000", "-1000000"),
    c.CONF_VALVE_OUTLET_TEMP_ENTITY: ("sensor.valve_outlet", "34", C, "1000000", "-1000000"),
    c.CONF_COP_ENTITY: ("sensor.cop", "3.4", None, "1000000", "-1000000"),
    c.CONF_HEAT_ENERGY_ENTITY: ("sensor.heat_energy", "45678", KWH, "1e300", "-1000000"),
    c.CONF_COMPRESSOR_FREQ_SENSOR: ("sensor.freq", "45", HZ, "1000000", "-1000000"),
    c.CONF_COMPRESSOR_FREQ_ENTITY: ("number.freq", "45", HZ, "1000000", "-1000000"),
    c.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY: ("binary_sensor.backup", "off", None, None, None),
    c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: ("binary_sensor.limited", "off", None, None, None),
    c.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY: ("binary_sensor.booster", "off", None, None, None),
    c.CONF_INDOOR_HUMIDITY_ENTITY: ("sensor.humidity", "45", "%", "1000000", "-1000000"),
    c.CONF_BUFFER_ROOM_TEMP_ENTITY: ("sensor.buffer_room", "18", C, "1000000", "-1000000"),
    c.CONF_DHW_INLET_ENTITY: ("sensor.inlet", "8", C, "1000000", "-1000000"),
    c.CONF_GRID_FEE_ENTITY: ("sensor.grid_fee", "0.2", "SEK/kWh", "1000000", "-1000000"),
    c.CONF_HYBRID_SOURCE_COST_ENTITY: ("sensor.hybrid_cost", "0.9", "SEK/kWh", "1000000", "-1000000"),
    c.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: ("binary_sensor.hybrid", "on", None, None, None),
    c.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: ("sensor.stove_surface", "80", C, "1000000", "-1000000"),
    c.CONF_ROOM_SOURCE_A_FLAG_ENTITY: ("binary_sensor.stove", "on", None, None, None),
    "room_source_b_power_entity": ("sensor.panel_power", "500", W, "1e12", "-1e12"),
    "room_source_b_flag_entity": ("binary_sensor.panel", "on", None, None, None),
}
FEATURES = {
    c.CONF_TWO_ZONE_MODE: "on", c.CONF_MIXING_VALVE_MODE: "smart_read", "mixing_valve_target": 22.5, c.CONF_BUFFER_TANK_VOLUME: 300.0,
    "dhw_enabled": True, "pv_enabled": True, c.CONF_HYBRID_SOURCE_ENABLED: True, "wood_furnace_enabled": True, c.CONF_WOOD_TANK_VOLUME: 500.0,
    "external_heat_detection_enabled": True, c.CONF_GRID_FEE_MODE: "entity", c.CONF_ROOM_SOURCE_A_KIND: "stove", "room_source_b_kind": "electric-panel",
    "room_temperature_entities": ["climate.r1", "climate.r2"],
}


def live(key):
    eid, value, unit, _hi, _lo = K[key]
    return FakeState(value, attributes=attrs(eid, unit), last_updated=NOW - timedelta(minutes=1))


def attrs(eid, unit):
    out = {} if unit is None else {"unit_of_measurement": unit}
    if eid.startswith("number."):
        out |= {"min": 20.0, "max": 120.0, "step": 1.0}
    if eid.startswith("select."):
        out |= {"options": ["Heating", "Hot water", "Heating + hot water", "Cooling", "Off"]}
    return out


def failing(key, how):
    eid, value, unit, hi, lo = K[key]
    a, minute = attrs(eid, unit), timedelta(minutes=1)
    if how == "missing":
        return None
    if how in ("unavailable", "unknown"):
        return FakeState(how, attributes=a, last_updated=NOW - minute)
    if how == "late":  # reports only on change, and has been silent for 50 h
        return FakeState(value, attributes=a, last_updated=NOW - 50 * H)
    if how == "late45":  # the same, for 45 minutes
        return FakeState(value, attributes=a, last_updated=NOW - 45 * minute)
    if how == "polled":  # one that repeats its value and fell silent 12 h ago
        return FakeState(value, attributes=a, last_updated=NOW - 20 * H, last_reported=NOW - 12 * H)
    if how == "stuck":  # one that goes on repeating the value it had 50 h ago
        return FakeState(value, attributes=a, last_updated=NOW - 50 * H, last_reported=NOW - minute)
    if how == "high":
        return None if hi is None else FakeState(hi, attributes=a, last_updated=NOW - minute)
    if how == "low":
        return None if lo is None else FakeState(lo, attributes=a, last_updated=NOW - minute)
    return FakeState({"nan": "nan", "word": "banana"}[how], attributes=a, last_updated=NOW - minute)


HOWS = ("missing", "unavailable", "unknown", "late", "late45", "polled", "stuck", "high", "low", "nan", "word")


def short(o):
    if isinstance(o, float):
        return repr(round(o, 4))
    if isinstance(o, np.ndarray):
        o = o.tolist()
    if isinstance(o, (list, tuple)):
        o = [round(x, 3) if isinstance(x, float) else x for x in o]
        text = repr(o)
        return text if len(text) < 160 else f"{text[:110]}... #{hash(text) & 0xffffff:06x}"
    return repr(o)[:200]


def flat(o, pre="", out=None, depth=0):
    out = {} if out is None else out
    if dataclasses.is_dataclass(o) and not isinstance(o, type):
        o = {f.name: getattr(o, f.name, None) for f in dataclasses.fields(o) if not f.name.startswith("_")}
    elif hasattr(o, "_asdict"):
        o = o._asdict()
    if isinstance(o, dict) and depth < 6:
        for k, v in o.items():
            flat(v, f"{pre}.{k}" if pre else str(k), out, depth + 1)
    elif isinstance(o, (str, int, float, bool, type(None), list, tuple, np.ndarray)):
        out[pre] = short(o)
    return out


CACHE, GIVEN, READS = [None], {}, []


async def _answer(hass, optimizer, inputs):
    GIVEN["inputs"], GIVEN["params"] = flat(inputs), flat(optimizer.model.params)
    if CACHE[0] is None:
        CACHE[0] = optimize_in_process(optimizer, inputs)
    return copy.deepcopy(CACHE[0])


def caller():
    f = sys._getframe(2)
    while f is not None and f.f_code.co_filename.endswith(("/inputs.py", "p_table.py")):
        f = f.f_back
    return "?" if f is None else f"{os.path.basename(f.f_code.co_filename)[:-3]}.{f.f_code.co_name}"


_finish_names = [n for n in ("read", "read_state", "read_bool", "read_power_kw", "read_state_power_kw", "read_flow_kg_s") if hasattr(inp.InputReader, n)]
_depth = [0]


def wrap(name):
    real = getattr(inp.InputReader, name)

    def logged(self, key, *a, **k):
        _depth[0] += 1
        try:
            got = real(self, key, *a, **k)
        finally:
            _depth[0] -= 1
        seen = got[0] if isinstance(got, tuple) and got else got
        if _depth[0] == 0:
            READS.append((key, caller(), short(seen.value), seen.problem, bool(getattr(seen, "quiet", False)), seen.max_age_minutes)
                         if hasattr(seen, "problem") else (key, caller(), short(got), None, False, None))
        return got
    return mock.patch.object(inp.InputReader, name, logged)


def one(override):
    """One cycle of the house with ``override`` {slot: state or None}: what was read, handed to the solve, published and named."""
    storage._reset_store_disk()
    inp_reset()
    GIVEN.clear()
    READS.clear()
    options = {**FEATURES, **{key: row[0] for key, row in K.items()}}
    entry = FakeEntry(data=dict(rig.BASE_DATA), options=options, entry_id="table")
    states = {K[key][0]: live(key) for key in K}
    for key, state in override.items():
        states.pop(K[key][0])
        if state is not None:
            states[K[key][0]] = state
    for eid, temp in (("climate.r1", 21.0), ("climate.r2", 20.5)):
        states[eid] = FakeState("heat", attributes={"current_temperature": temp, "temperature": 21.0, "hvac_action": "idle"}, last_updated=NOW)
    with mock.patch.object(rig, "BASE_STATES", {}):
        hass, coord = rig.build_coord(entry, states)
    patches = [wrap(n) for n in _finish_names]
    with mock.patch.object(cmod, "_await_optimize", _answer):
        for p in patches:
            p.start()
        try:
            data = asyncio.run(coord._async_update_data())
        finally:
            for p in patches:
                p.stop()
    health = coord._input_health
    return {"reads": [list(r) for r in READS], "given": {**{f"in.{k}": v for k, v in GIVEN.get("inputs", {}).items()}, **{f"par.{k}": v for k, v in GIVEN.get("params", {}).items()}},
            "state": flat(coord._ctx._current_state if hasattr(coord, "_ctx") else coord._current_state), "data": flat(data),
            "problems": sorted((p["input"], p["problem"]) for p in health.details()),
            "notices": sorted(notifier._inputs({"input_problems": health.details()}) or {}),
            "frozen": short(getattr(coord, "_learning_frozen", lambda: None)() if callable(getattr(coord, "_learning_frozen", None)) else None)}


def inp_reset():
    """Forget what the process has seen of each source: every arm is a fresh start."""
    for name, value in vars(inp).items():
        if name.startswith("_") and name.isupper() and isinstance(value, dict) and not name.startswith("__") and ("SEEN" in name or "SOURCE" in name):
            value.clear()


SKIP = ("last_update", "generated", "timestamp", "duration", "elapsed", "solve_ms", "_seconds", "computed_at", "input_ages", "input_problems", "input_age")


def moved(a, b):
    return {k: [a.get(k), b.get(k)] for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k) and not any(s in k for s in SKIP)}


def main():
    target, only = sys.argv[2], sys.argv[3:]
    base = one({})
    out = {"live": {"problems": base["problems"], "reads": base["reads"], "given": base["given"], "state": base["state"], "data": base["data"]}}
    print(f"the house with every sensor live: problems {base['problems']}; {len(base['reads'])} reads; {len(base['given'])} fields handed to the solve", flush=True)
    for key in K:
        if only and key not in only:
            continue
        for how in HOWS:
            state = failing(key, how)
            if state is None and how != "missing":
                continue
            try:
                got = one({key: state})
            except Exception as err:  # noqa: BLE001
                out[f"{key}|{how}"] = {"raised": f"{type(err).__name__}: {str(err)[:200]}", "at": traceback.format_exc()[-600:]}
                print(f"{key}|{how}: RAISED {type(err).__name__} {str(err)[:100]}", flush=True)
                continue
            out[f"{key}|{how}"] = {
                "reads": sorted({(r[1], r[2], r[3], r[4], r[5]) for r in got["reads"] if r[0] == key}, key=str),
                "problems": [p for p in got["problems"] if p not in base["problems"]], "notices": got["notices"],
                "frozen": got["frozen"] if got["frozen"] != base["frozen"] else None,
                "given": moved(base["given"], got["given"]), "state": moved(base["state"], got["state"]), "data": moved(base["data"], got["data"])}
        print(key, "done", flush=True)
    json.dump(out, open(target, "w"), indent=0, default=str)


if __name__ == "__main__":
    main()

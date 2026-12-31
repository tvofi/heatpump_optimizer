#!/usr/bin/env python3
"""D12-s1 driver: one plant through the REAL HeatPumpOptimizerCoordinator._async_update_data and every platform.

Not a harness itself; pair_cells.py, level_witness.py and the finding harnesses import it. Run them from the repository
root with PYTHONPATH=tests/hastub. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Counts only: immune to box load.

A mapped slot gets a live state in the ROW's units; prices arrive as a price entity's attributes or as Tibber rows, the
weather through the weather.get_forecasts service. Nothing is written into the coordinator but its operation mode.
"""
from __future__ import annotations
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, itertools, json, logging, math, sys, traceback  # noqa: E401,E402
from datetime import datetime, timedelta, timezone  # noqa: E402
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.helpers import storage  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
import profiles  # noqa: E402
from heatpump_optimizer import (binary_sensor, button, climate, const, coordinator as cmod, datetime as datetime_mod,  # noqa: E402
                                sensor, switch)
from heatpump_optimizer import open_meteo as om  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402


class _Reply:
    status = 200

    def __init__(self, body):
        self.body = body

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False

    async def json(self, content_type=None):
        return self.body


class _Session:
    """The HTTP session the test stub refuses: Open-Meteo's reply for the row's climate, hourly and per 15 minutes."""
    sun = [0.0] * 96

    def get(self, url, params=None, timeout=None):
        day = START.replace(hour=0)
        q = [(day + timedelta(minutes=15 * i)).strftime("%Y-%m-%dT%H:%M") for i in range(288)]
        ghi = [self.sun[i % 96] for i in range(288)]
        return _Reply({"minutely_15": {"time": q, "shortwave_radiation": ghi}, "hourly": {
            "time": q[::4], "shortwave_radiation": ghi[::4], "relative_humidity_2m": [80.0] * 72, "snowfall": [0.0] * 72}})

_IDS = itertools.count()
START = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
PLATFORMS = (("sensor", sensor), ("binary_sensor", binary_sensor), ("button", button), ("climate", climate), ("switch", switch), ("datetime", datetime_mod))
UNITS = {"power_unit": "kW", "flow_unit": "kg/s", "temperature_unit": "°C", "energy_unit": "kWh"}
#: const name -> (quantity, value in kW / kg/s / °C / kWh, or the state itself); an energy meter grows with the clock.
T, P, F, E, S = "temperature_unit", "power_unit", "flow_unit", "energy_unit", None
SLOTS = {
    "CONF_AWAY_PRESENCE_ENTITY": (S, "home"), "CONF_BUFFER_ROOM_TEMP_ENTITY": (T, 18.0), "CONF_BUFFER_TANK_TEMP_ENTITY": (T, 38.0),
    "CONF_COMPRESSOR_FREQ_ENTITY": (S, "55", "Hz", {"min": 20.0, "max": 90.0, "step": 1.0}), "CONF_COP_ENTITY": (S, "3.2"),
    "CONF_DHW_DISINFECTION_SWITCH_ENTITY": (S, "off"), "CONF_DHW_HYSTERESIS_ENTITY": (S, "5", "K"), "CONF_DHW_INLET_ENTITY": (T, 9.0),
    "CONF_DHW_SETPOINT_ENTITY": (T, 52.0), "CONF_DHW_TEMP_ENTITY": (T, 50.0), "CONF_ENERGY_ENTITY": (E, 1234.0),
    "CONF_EXTERNAL_HEAT_ENTITY": (S, "off"), "CONF_FLOOR_RETURN_TEMP_ENTITY": (T, 28.0), "CONF_FLOW_METER_ENTITY": (F, 0.30),
    "CONF_GRID_FEE_ENTITY": (S, "0.25", "SEK/kWh"), "CONF_HEAT_CURVE_DISPLACE_ENTITY": (S, "0", None, {"min": -10.0, "max": 10.0, "step": 1.0}),
    "CONF_HEAT_ENERGY_ENTITY": (E, 4000.0), "CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY": (S, "off"), "CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY": (S, "off"),
    "CONF_HEAT_PUMP_DEFROST_ENTITY": (S, "off"), "CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY": (S, "off"), "CONF_HEAT_PUMP_DUTY_ENTITY": (S, "heating"),
    "CONF_HEAT_PUMP_FAULT_ENTITY": (S, "off"), "CONF_HEAT_PUMP_MODE_ENTITY": (S, "HEATDHW"), "CONF_HEAT_PUMP_ONLINE_ENTITY": (S, "on"),
    "CONF_HEAT_PUMP_RETURN_TEMP_ENTITY": (T, 30.0), "CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY": (T, 35.0), "CONF_HEAT_PUMP_SWITCH_ENTITY": (S, "on"),
    "CONF_HOLIDAY_CALENDAR_ENTITY": (S, "off"), "CONF_HOUSE_FLOW_METER_ENTITY": (F, 0.25), "CONF_HOUSE_POWER_ENTITY": (P, 2.6),
    "CONF_HOUSE_RETURN_TEMP_ENTITY": (T, 29.0), "CONF_HOUSE_SUPPLY_TEMP_ENTITY": (T, 34.0), "CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY": (S, "on"),
    "CONF_HYBRID_SOURCE_COST_ENTITY": (S, "0.9", "SEK/kWh"), "CONF_INDOOR_HUMIDITY_ENTITY": (S, "42", "%"), "CONF_INDOOR_TEMP_ENTITY": (T, 21.0),
    "CONF_LOWER_FAN_ENTITY": (S, "on"), "CONF_LOWER_FLOOR_TEMP_ENTITY": (T, 20.5), "CONF_MIXING_VALVE_TARGET_ENTITY": (T, 35.0),
    "CONF_MIXING_VALVE_WRITE_ENTITY": (T, 35.0, None, {"min": 10.0, "max": 60.0, "step": 0.5}), "CONF_OUTDOOR_TEMP_ENTITY": (T, None),
    "CONF_POWER_ENTITY": (P, 1.8), "CONF_PV_EXPORT_PRICE_ENTITY": (S, "0.30", "SEK/kWh"), "CONF_PV_PRODUCTION_ENTITY": (P, 0.9),
    "CONF_ROOM_SOURCE_A_FLAG_ENTITY": (S, "off"), "CONF_ROOM_SOURCE_A_POWER_ENTITY": (P, 0.5), "CONF_ROOM_SOURCE_A_SURFACE_ENTITY": (T, 30.0),
    "CONF_ROOM_SOURCE_B_FLAG_ENTITY": (S, "off"), "CONF_ROOM_SOURCE_B_POWER_ENTITY": (P, 0.5), "CONF_ROOM_SOURCE_B_SURFACE_ENTITY": (T, 30.0),
    "CONF_SOLAR_RADIATION_ENTITY": (S, "120", "W/m²"), "CONF_SPACE_HYSTERESIS_ENTITY": (S, "2", "K"), "CONF_SPACE_PUMP_ENTITY": (S, "on"),
    "CONF_SPACE_SETPOINT_ENTITY": (T, 21.0, None, {"min": 5.0, "max": 60.0, "step": 0.5}), "CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY": (T, 55.0),
    "CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY": (T, 15.0), "CONF_THERMAL_POWER_ENTITY": (P, 5.8), "CONF_UPPER_FAN_ENTITY": (S, "on"),
    "CONF_VALVE_OUTLET_TEMP_ENTITY": (T, 33.0), "CONF_VVC_PUMP_ENTITY": (S, "on"), "CONF_WOOD_TANK_BOTTOM_ENTITY": (T, 45.0),
    "CONF_WOOD_TANK_TOP_ENTITY": (T, 60.0),
}


def in_unit(quantity, value, unit):
    """The number a sensor shows for ``value`` (kW, kg/s, °C, kWh) in ``unit``, by the unit's own definition."""
    if quantity == T:
        return value + 273.15 if unit == "K" else value * 9.0 / 5.0 + 32.0 if unit in ("°F", "F", "degF") else value
    if quantity == F:
        per_s = {"L/s": 1.0, "L/min": 60.0, "L/h": 3600.0, "m³/h": 3.6, "m³/s": 0.001}
        mass = {"kg/s": 1.0, "kg/min": 60.0, "kg/h": 3600.0}
        return value * mass[unit] if unit in mass else value / const.FLOW_UNIT_TO_KG_S["L/s"] * per_s[unit]
    return value * {"W": 1e3, "kW": 1.0, "MW": 1e-3, "mW": 1e6, "Wh": 1e3, "kWh": 1.0, "MWh": 1e-3}[unit]


def price_rows(shape, start):
    a = [float(x) for x in profiles.prices(shape, start.replace(tzinfo=None))]
    day = start.replace(hour=0, minute=0)
    return [(day + timedelta(minutes=15 * i), a[i % len(a)]) for i in range(192)]


def slot_states(cfg, row, now, outdoor, drop=()):
    out = {}
    for name, spec in SLOTS.items():
        eid = cfg.get(getattr(const, name))
        if not eid or name in drop:
            continue
        quantity, value = spec[0], spec[1]
        unit, attrs = (spec[2] if len(spec) > 2 else None), dict(spec[3]) if len(spec) > 3 else {}
        if name == "CONF_OUTDOOR_TEMP_ENTITY":
            value = outdoor
        if quantity is not None:
            unit = row.get(quantity, UNITS[quantity])
            if quantity == E:
                value += (now - START).total_seconds() / 3600.0 * (1.8 if name == "CONF_ENERGY_ENTITY" else 5.8)
            if quantity == T:
                attrs = {k: (in_unit(T, v, unit) if k != "step" else v) for k, v in attrs.items()}
            value = repr(in_unit(quantity, value, unit))
        out[eid] = FakeState(value, unit=unit, attributes=attrs, last_updated=now)
    for name, (state, attrs) in ({**ACTING, **(row.get("states") or {})}.items() if row.get("acting") else ()):
        if (eid := cfg.get(getattr(const, name))) and name not in drop:
            out[eid] = FakeState(state, attributes=attrs, last_updated=now)
    if eid := cfg.get(const.CONF_PRICE_ENTITY):
        rows = [{"start": t.isoformat(), "end": (t + timedelta(minutes=15)).isoformat(), "value": p} for t, p in price_rows(row["price_shape"], START)]
        out[eid] = FakeState(str(rows[24]["value"]), unit="SEK/kWh", attributes={"raw_today": rows[:96], "raw_tomorrow": rows[96:]}, last_updated=now)
    if eid := cfg.get(const.CONF_SCENARIO_ENTITY):
        out[eid] = FakeState(str(1.0), unit="SEK/kWh", attributes={"hypothetical": True, "raw_today": [
            {"start": (START.replace(hour=0) + timedelta(minutes=15 * i)).isoformat(), "value": 1.0} for i in range(96)]}, last_updated=now)
    pv = cfg.get(const.CONF_PV_FORECAST_ENTITIES) or ()
    for eid in ([pv] if isinstance(pv, str) else pv):
        out[eid] = FakeState("0", last_updated=now, attributes={"detailedForecast": [
            {"period_start": (START.replace(hour=0) + timedelta(minutes=30 * i)).isoformat(),
             "pv_estimate": round(max(0.0, 3.0 * math.sin(math.pi * ((i % 48) - 12) / 24.0)), 3)} for i in range(96)]})
    return out


#: States that let a gated slot act: a holiday now, nobody home, fans standing still, the second sources on.
ACTING = {"CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY": ("30", {"unit_of_measurement": "°C"}), "CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY": ("29", {"unit_of_measurement": "°C"}),
          "CONF_HEAT_CURVE_DISPLACE_ENTITY": ("2", {"min": -10.0, "max": 10.0, "step": 1.0}),
          "CONF_AWAY_PRESENCE_ENTITY": ("not_home", {}), "CONF_UPPER_FAN_ENTITY": ("off", {}), "CONF_LOWER_FAN_ENTITY": ("off", {}),
          "CONF_ROOM_SOURCE_A_FLAG_ENTITY": ("on", {}), "CONF_ROOM_SOURCE_B_FLAG_ENTITY": ("on", {}), "CONF_EXTERNAL_HEAT_ENTITY": ("on", {}),
          "CONF_HOLIDAY_CALENDAR_ENTITY": ("on", {"start_time": "2026-01-15 00:00:00", "end_time": "2026-01-17 00:00:00"})}
#: The options that turn the gated slots' features on (room_source.py, hybrid_source.py, scenario_offer.py, emitters.py).
FEATURES = {"room_source_a_kind": "stove", "room_source_a_zone": "upper", "room_source_b_kind": "air-to-air", "room_source_b_zone": "lower",
            "scenario_savings_enabled": True, "scenario_source": "external_integration", "hybrid_source_enabled": True, "hybrid_source_cost": 0.4,
            "zone_emitters": {"upper": [{"kind": "fan_convectors"}], "lower": [{"kind": "fan_convectors"}]}}


def finite(o, path, bad):
    if isinstance(o, dict):
        for k, v in o.items():
            finite(v, f"{path}.{k}", bad)
    elif isinstance(o, (list, tuple)):
        for i, v in enumerate(o):
            finite(v, f"{path}[{i}]", bad)
    elif isinstance(o, float) and (math.isnan(o) or (math.isinf(o) and not path.endswith("peak_threshold_kw"))):
        bad.append(path)


def drive(cfg, row, *, cycles=1, drop=(), step_min=30, keep=False):
    """Run ``cycles`` coordinator refreshes and every platform. Returns faults (named), the plan's sums and the published values."""
    storage._DISK.clear()
    out = {"faults": [], "status": None, "space": 0.0, "dhw": 0.0, "entities": 0, "unavailable": 0, "steps": 0}
    hass = FakeHass()
    hass.config.language = row.get("language", "en")
    wx = [[float(x) for x in a] for a in profiles.weather(row["climate"], START.replace(tzinfo=None))]

    async def forecasts(call):
        rows = [{"datetime": (START.replace(hour=0) + timedelta(hours=h)).isoformat(), "temperature": wx[0][(4 * h) % 96], "wind_speed": wx[1][(4 * h) % 96],
                 "precipitation": wx[2][(4 * h) % 96], "humidity": 80.0, "solar_irradiance": wx[3][(4 * h) % 96]} for h in range(int((cmod.dt_util.utcnow() - START.replace(hour=0)).total_seconds() // 3600), 60)]
        return {cfg[const.CONF_WEATHER_ENTITY]: {"forecast": rows}}

    hass.services.async_register("weather", "get_forecasts", forecasts)
    served, trace = {}, []

    async def set_value(call):  # a number entity takes the value it is sent
        served[call.data["entity_id"]] = repr(float(call.data["value"]))
        trace.append((round((dt_util.utcnow() - START).total_seconds() / 3600.0, 2), call.data["entity_id"], float(call.data["value"])))
    if row.get("follow"):
        for d in ("number", "input_number"):
            hass.services.async_register(d, "set_value", set_value)
    real_pull = cmod.pull_prices

    async def pull(session, c, *a, **kw):
        if cmod.entity_priced(c):
            return await real_pull(session, c, *a, **kw)
        return "ok", [{"total": p, "starts_at": t.isoformat(), "level": "NORMAL"} for t, p in price_rows(row["price_shape"], START)]

    # The stub keeps every store by key for the life of the process: a shared entry id would hand this house the last one's learning.
    entry = FakeEntry(data=dict(cfg), entry_id=f"d12_{next(_IDS)}")
    cmod.pull_prices = pull
    _Session.sun = wx[3]
    om.async_get_clientsession = cmod.async_get_clientsession = lambda *a, **k: _Session()
    step = "construct"
    saved = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    try:
        dt_util.freeze(START)
        coord = HeatPumpOptimizerCoordinator(hass, entry)
        entry.runtime_data = coord

        async def go():
            nonlocal step
            coord._mode = row.get("operation_mode", "auto")
            for c in range(cycles):
                now = START + timedelta(minutes=step_min * c)
                dt_util.freeze(now)
                outdoor = wx[0][(24 + int(step_min * c / 15)) % 96]
                hass.states.set(cfg[const.CONF_WEATHER_ENTITY], FakeState("cloudy", last_updated=now, attributes={
                    "temperature": outdoor, "temperature_unit": "°C", "wind_speed_unit": "m/s", "precipitation_unit": "mm", "humidity": 80.0}))
                for eid, st in slot_states(entry.data, row, now, outdoor, drop).items():
                    st.last_changed = START - timedelta(days=1)  # re-reported now, unchanged since yesterday: the pump's switch is settled
                    if eid in served:
                        st.state = served[eid]
                    hass.states.set(eid, st)
                step = f"cycle{c}"
                coord.data = await coord._async_update_data()
        asyncio.run(go())
    except Exception as e:  # noqa: BLE001
        out["faults"].append(f"raise:{step}:{type(e).__name__}")
        out["detail"] = traceback.format_exc()[-1200:]
        return out
    finally:
        cmod.pull_prices = real_pull
    try:
        data = coord.data
        hz = data.get("horizon") or {}
        out["status"], out["steps"] = data.get("optimization_status"), len(hz.get("space_power") or [])
        out["space"], out["dhw"] = round(sum(x or 0.0 for x in hz.get("space_power") or []), 3), round(sum(x or 0.0 for x in hz.get("dhw_power") or []), 3)
        out["cost"] = data.get("predicted_cost")
        solving = row.get("operation_mode", "auto") in ("auto", "economy")
        reason = cmod.solve_gate.gate_for(coord).reason
        out["reason"] = reason
        if solving and not out["steps"] and not reason:
            out["faults"].append("no-plan-unnamed")
        if solving and reason:
            out["faults"].append(f"refused:{reason}")
        bad = []
        finite(data, "data", bad)
        out["faults"] += [f"non-finite:{b}" for b in bad[:5]]
        p = coord._thermal_params
        if not p.dhw_enabled and out["dhw"] > 1e-6:
            out["faults"].append("invented-dhw-plan")
        if not p.two_zone_enabled and any(x is not None for x in hz.get("lower") or []):
            out["faults"].append("invented-lower-zone")
        if not cfg.get(const.CONF_PV_ENABLED) and any(x for x in hz.get("pv_surplus") or [] if x):
            out["faults"].append("invented-pv")
        out["writes"] = [[d, sv, json.loads(json.dumps(x, default=str))] for d, sv, x in hass.services.calls if (d, sv) != ("weather", "get_forecasts")]
        out["trace"] = trace
        out["plant"] = {"dhw": p.dhw_enabled, "two_zone": p.two_zone_enabled, "wood": p.wood_tank_configured, "pv": bool(cfg.get(const.CONF_PV_ENABLED)), "one_store": p.one_store}
        pub = {}
        for name, mod in PLATFORMS:
            added = []
            try:
                asyncio.run(mod.async_setup_entry(hass, entry, added.extend))
            except Exception as e:  # noqa: BLE001
                out["faults"].append(f"raise:setup_{name}:{type(e).__name__}")
                continue
            for ent in added:
                ent.hass = hass
                out["entities"] += 1
                k = f"{name}.{getattr(ent, '_key', None) or getattr(ent, '_attr_translation_key', None) or type(ent).__name__}"
                try:
                    av = bool(ent.available)
                    v = [getattr(ent, a, None) for a in ("native_value", "is_on", "current_temperature", "target_temperature", "hvac_mode")]
                    at = getattr(ent, "extra_state_attributes", None)
                except Exception as e:  # noqa: BLE001
                    out["faults"].append(f"raise:publish:{k}:{type(e).__name__}")
                    continue
                out["unavailable"] += not av
                pub[k] = [av, v, at]
                b = []
                finite(at, k, b), finite(v, k, b)
                out["faults"] += [f"non-finite:{x}" for x in b[:2]]
        if keep:
            out["pub"], out["data"], out["coord"] = pub, data, coord
        return out
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved

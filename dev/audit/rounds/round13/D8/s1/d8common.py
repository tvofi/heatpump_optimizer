"""Shared builder for the D8-s1 harnesses (audit round 13). Not a harness itself.

One cell = topology (tests/golden.py:coordinator_scenarios) x feature toggle. run_cell()
builds the real coordinator, runs the light first refresh and two solving cycles 30 min
apart with changed inputs, and after each solving cycle constructs every entity of every
platform through its real async_setup_entry and records what Home Assistant would show.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, importlib, logging, sys
from datetime import datetime, timedelta, timezone
sys.path.insert(0, "tests")
from harness import FakeEntry, FakeHass, FakeState
import golden
from homeassistant.util import dt as dt_util
from heatpump_optimizer import coordinator as cm

logging.disable(logging.CRITICAL)
T0 = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
PLATFORMS = ("sensor", "binary_sensor", "switch", "climate", "datetime", "button")
ALL_PROBES = {
    "floor_return_temp_entity": "sensor.floor_return", "lower_floor_temp_entity": "sensor.lower",
    "dhw_temp_entity": "sensor.tank", "buffer_tank_temp_entity": "sensor.buffer",
    "heat_pump_power_entity": "sensor.hp_power", "house_power_entity": "sensor.house_power",
    "solar_radiation_entity": "sensor.solar",
}
DHW = {"dhw_tank_volume": 200.0, "dhw_setpoint": 55.0, "dhw_min_temperature": 45.0, "dhw_windows": "06:00-08:30, 17:00-22:00"}
ZONE = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
        "upper_floor_heat_loss": 0.08, "lower_floor_heat_loss": 0.07}
VALVE = {"mixing_valve_mode": "manual", "buffer_tank_volume": 500.0, "mixing_valve_target": 21.0}
WOOD = {"wood_furnace_enabled": True, "wood_tank_volume": 500.0, "wood_tank_top_entity": "sensor.wood_top",
        "wood_tank_bottom_entity": "sensor.wood_bottom", "valve_outlet_temp_entity": "sensor.valve_out"}
#: toggle -> (config, {entity: state for cycle A}, operating mode)
TOGGLES = {
    "none": ({}, {}, None),
    "dhw": (DHW, {}, None),
    "two_zone": (ZONE, {}, None),
    "valve_storage": (VALVE, {}, None),
    "two_tank": ({**ZONE, **VALVE, **WOOD, "topology_layout": "two_tank_4way"}, {}, None),
    "coil": ({**DHW, **VALVE, **WOOD, "dhw_wood_coil_enabled": True}, {}, None),
    "combi": ({**DHW, **VALVE, "combi_store": "layered"}, {}, None),
    "wood": ({**WOOD, **VALVE}, {}, None),
    "ecl110": ({"ecl110_command_topic": "ecl/cmd", "ecl110_displace_set_topic": "ecl/set", "ecl110_state_topic": "ecl/state"}, {}, None),
    "pv": ({"pv_enabled": True, "pv_peak_kw": 8.0, "pv_export_price": 0.3}, {}, None),
    "tariff_fuse": ({"peak_tariff_enabled": True, "peak_tariff_price_per_kw": 45.0, "main_fuse_amperes": 20, "house_power_entity": "sensor.house_power"}, {}, None),
    "grid_fee": ({"grid_fee_mode": "rules", "grid_fee_rules": "Mon-Fri 06:00-22:00 = 0.25", "contract_fixed_price": 1.2}, {}, None),
    "tuya_dhw_only": ({**DHW, "heat_pump_mode_entity": "select.hp_mode", "heat_pump_online_entity": "binary_sensor.hp_online"},
                      {"select.hp_mode": "DHW", "binary_sensor.hp_online": "on"}, None),
    "tuya_heat_only": ({**DHW, "heat_pump_mode_entity": "select.hp_mode"}, {"select.hp_mode": "heat"}, None),
    "away": ({"away_enabled": True, "away_presence_entity": "input_boolean.away", "away_return_entity": "input_datetime.ret"},
             {"input_boolean.away": "on", "input_datetime.ret": "2026-01-17 18:00:00"}, None),
    "rooms": ({"room_temperature_entities": ["sensor.room_a", "sensor.room_b", "sensor.room_c"]}, {}, None),
    "hybrid": ({**VALVE, "hybrid_source_enabled": True, "hybrid_source_cost": 0.9, "hybrid_source_capacity_kw": 10.0,
                "hybrid_source_availability_entity": "binary_sensor.boiler"}, {"binary_sensor.boiler": "on"}, None),
    "duty": ({**DHW, "pump_duty_mode": "observe"}, {}, None),
    "all_probes": ({**DHW, **ZONE, **ALL_PROBES, "buffer_tank_volume": 300.0}, {}, None),
    "no_probe": ({"indoor_temp_entity": None, "outdoor_temp_entity": None}, {}, None),
    "min_mod": ({**DHW, "heat_pump_min_power": 1.5, "compressor_modulation": "modulating"}, {}, None),
    "on_off": ({**DHW, "heat_pump_min_power": 1.5, "compressor_modulation": "on_off"}, {}, None),
    "freq": ({"compressor_freq_entity": "number.hz", "heat_pump_power_entity": "sensor.hp_power"}, {"number.hz": "45"}, None),
    "quiet": ({**DHW, "quiet_silent_windows": "22:00-06:00", "quiet_off_windows": "02:00-03:00", "silent_mode_power_fraction": 0.5}, {}, None),
    "mode_off": (DHW, {}, "off"),
    "mode_boost": (DHW, {}, "boost"),
    "mode_comfort": (DHW, {}, "comfort"),
    "mode_economy": (DHW, {}, "economy"),
}
READINGS = {  # entity: (cycle A, cycle B, unit)
    "sensor.indoor": ("20.6", "21.3", "°C"), "sensor.outdoor": ("-3.0", "1.0", "°C"),
    "sensor.floor_return": ("26.0", "27.4", "°C"), "sensor.lower": ("20.1", "20.7", "°C"),
    "sensor.tank": ("48.0", "51.5", "°C"), "sensor.buffer": ("36.0", "38.5", "°C"),
    "sensor.hp_power": ("2.1", "1.6", "kW"), "sensor.house_power": ("3.4", "4.4", "kW"),
    "sensor.solar": ("40.0", "120.0", "W/m²"), "sensor.wood_top": ("70.0", "66.0", "°C"),
    "sensor.wood_bottom": ("45.0", "43.0", "°C"), "sensor.valve_out": ("34.0", "32.0", "°C"),
    "sensor.room_a": ("20.0", "20.5", "°C"), "sensor.room_b": ("21.5", "21.2", "°C"), "sensor.room_c": ("22.0", "22.4", "°C"),
}


def cells():
    return [(t, g) for t in golden.coordinator_scenarios() for g in TOGGLES]


def config_of(topology, toggle):
    cfg = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
           **golden.coordinator_scenarios()[topology], **TOGGLES[toggle][0]}
    return {k: v for k, v in cfg.items() if v is not None}


def plain_state(eid, st, now):
    """A real select carries its options; the mode reader decides on them."""
    unit = READINGS[eid][2] if eid in READINGS else "%" if eid == "sensor.rh" else None
    more = {"options": ["cool", "heat", "DHW", "COOLDHW", "HEATDHW"]} if eid.startswith("select.") else None
    return FakeState(st, last_updated=now, unit=unit, attributes=more)


def _set_states(hass, extra, idx, now):
    for eid, row in READINGS.items():
        hass.states.set(eid, FakeState(row[idx], last_updated=now, unit=row[2]))
    for eid, st in extra.items():
        hass.states.set(eid, plain_state(eid, st, now))
    t0 = now.replace(hour=0)
    hass.states.set("sensor.pv_forecast", FakeState("0", last_updated=now, attributes={"detailedForecast": [
        {"period_start": (t0 + timedelta(minutes=30 * i)).isoformat(), "pv_estimate": 3.0 if 18 <= i <= 32 else 0.0} for i in range(96)]}))


def _forecasts(coord, idx, flat=False):
    out = 5.0 if flat else (-5.0, -1.0)[idx]
    coord._prices = [{"total": round(0.6 + 0.1 * idx + (0.0 if flat else 0.5 * (h % 12) / 12), 4), "level": "NORMAL",
                      "starts_at": (T0 - timedelta(hours=6) + timedelta(hours=h)).isoformat()} for h in range(54)]
    coord._weather_forecast = [{"datetime": (T0 + timedelta(hours=h)).isoformat(),
                                "temperature": out + (0.0 if flat else 3.0 * (h % 24) / 24), "wind_speed": 3.0 + idx,
                                "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    coord._solar_radiation_forecast = [0.0 if flat else max(0.0, (200.0 + 60 * idx) * (1 - abs(12 - ((h + 6) % 24)) / 12.0)) for h in range(48)]


def entities_of(hass, entry, coord):
    entry.runtime_data = coord
    out = []
    for name in PLATFORMS:
        added = []
        mod = importlib.import_module(f"heatpump_optimizer.{name}")
        asyncio.run(mod.async_setup_entry(hass, entry, lambda es: added.extend(es)))
        for e in added:
            e.hass = hass
        out += [(name, e) for e in added]
    return out


def attr(e, name, default=None):
    return getattr(e, name, getattr(e, f"_attr_{name}", default))


def state_of(platform, e):
    if platform == "climate":
        return e.hvac_mode
    if platform in ("binary_sensor", "switch"):
        return e.is_on
    return None if platform == "button" else e.native_value


def view(hass, entry, coord):
    rows = []
    for platform, e in entities_of(hass, entry, coord):
        cat = attr(e, "entity_category")
        rows.append({
            "platform": platform, "tkey": getattr(e, "_attr_translation_key", None), "unique_id": e._attr_unique_id,
            "entity_id": e.entity_id, "available": bool(attr(e, "available", True)),
            "enabled": bool(attr(e, "entity_registry_enabled_default", True)), "category": None if cat is None else str(cat),
            "device_class": attr(e, "device_class"), "state_class": attr(e, "state_class"),
            "unit": attr(e, "native_unit_of_measurement"), "options": attr(e, "options"), "icon": attr(e, "icon"),
            "state": state_of(platform, e), "attrs": attr(e, "extra_state_attributes"),
            "climate": None if platform != "climate" else {"hvac_action": e.hvac_action, "preset": e.preset_mode,
                       "current": e.native_current_temperature, "target": e.native_target_temperature}, "cls": type(e).__name__})
    return rows


def build(topology, toggle, extra_config=None):
    """The coordinator of one cell, nothing run yet."""
    hass = FakeHass()
    entry = FakeEntry(data={**config_of(topology, toggle), **(extra_config or {})})
    dt_util.freeze(T0)
    _set_states(hass, TOGGLES[toggle][1], 0, T0)
    coord = cm.HeatPumpOptimizerCoordinator(hass, entry)

    async def none():
        return None
    coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = none
    return hass, entry, coord


def run_cell(topology, toggle, extra_config=None, flat=False, prepare=None, cycles=2, states=None, tick=None, zone=timezone.utc):
    """Views after each solving cycle: [(coordinator data, entity rows), ...]."""
    saved_zone, dt_util.DEFAULT_TIME_ZONE = dt_util.DEFAULT_TIME_ZONE, zone
    out = []
    try:
        hass, entry, coord = build(topology, toggle, extra_config)
        _forecasts(coord, 0, flat)
        coord.data = asyncio.run(coord._async_update_data())
        if (mode := TOGGLES[toggle][2]) is not None:
            asyncio.run(coord.async_set_mode(mode, refresh=False))
        if prepare:
            prepare(coord)
        for i in range(cycles):
            now = T0 + timedelta(minutes=30 * (i + 1))
            dt_util.freeze(now)
            _set_states(hass, TOGGLES[toggle][1], i % 2, now)
            for eid, st in (states or {}).items():
                hass.states.set(eid, st(now) if callable(st) else plain_state(eid, st, now))
            _forecasts(coord, i % 2, flat)
            if tick:
                tick(coord, i)
            coord.data = asyncio.run(coord._async_update_data())
            out.append((coord.data, view(hass, entry, coord), coord))
        return out
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_zone

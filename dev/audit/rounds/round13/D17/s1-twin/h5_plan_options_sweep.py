#!/usr/bin/env python3
"""D17-s1-twin differential sweep over non-flow options (including all
section-nested fields for C4) on a real coordinator with restart.

Metric: count of option items whose perturbed value moves an observable in
coordinator data, forecast arrays, ThermalParameters, OptimizationConfig,
pump/arbiter/sensor outputs, or solver plan schedule across a fresh coordinator
built from the updated entry (restart arm), vs items that show zero movement.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/h5_plan_options_sweep.py
Expected: zero unexplained zero-movement options (known-open D17-s1-04 and
D17-s2-02 reported separately as non_findings checks).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64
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
import dataclasses
import json
import math
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

import numpy as np

for _p in (".", "tests"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const, sensor as sensor_mod
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _ctx_of
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util

T0 = datetime(2026, 1, 14, 10, 0, tzinfo=timezone.utc)  # Wednesday morning


def _base_states(now_dt: datetime) -> dict:
    raw_today = [
        {"start": (now_dt + timedelta(hours=h)).isoformat(), "end": (now_dt + timedelta(hours=h + 1)).isoformat(), "value": round(0.4 + 1.2 * ((h % 12) / 12.0), 3)}
        for h in range(24)
    ]
    raw_tomorrow = [
        {"start": (now_dt + timedelta(hours=24 + h)).isoformat(), "end": (now_dt + timedelta(hours=25 + h)).isoformat(), "value": round(0.4 + 1.2 * ((h % 12) / 12.0), 3)}
        for h in range(24)
    ]
    return {
        "sensor.price": FakeState("0.9", attributes={"raw_today": raw_today, "raw_tomorrow": raw_tomorrow}, last_updated=now_dt),
        "weather.home": FakeState("cloudy", attributes={"temperature": -2.0}, last_updated=now_dt),
        "sensor.indoor": FakeState("20.5", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.outdoor": FakeState("-8.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.humidity": FakeState("68.0", attributes={"unit_of_measurement": "%"}, last_updated=now_dt),
        "sensor.dhw": FakeState("46.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.buffer": FakeState("42.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.buffer_room": FakeState("8.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.floor_ret": FakeState("24.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.lower_temp": FakeState("19.5", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.inlet": FakeState("6.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.power": FakeState("2.4", attributes={"unit_of_measurement": "kW"}, last_updated=now_dt),
        "sensor.house_power": FakeState("5.5", attributes={"unit_of_measurement": "kW"}, last_updated=now_dt),
        "sensor.thermal_power": FakeState("6.8", attributes={"unit_of_measurement": "kW"}, last_updated=now_dt),
        "sensor.energy": FakeState("1200.0", attributes={"unit_of_measurement": "kWh"}, last_updated=now_dt),
        "sensor.heat_energy": FakeState("4200.0", attributes={"unit_of_measurement": "kWh"}, last_updated=now_dt),
        "sensor.cop": FakeState("2.8", last_updated=now_dt),
        "sensor.solar_rad": FakeState("350.0", attributes={"unit_of_measurement": "W/m²"}, last_updated=now_dt),
        "sensor.pv_prod": FakeState("3.2", attributes={"unit_of_measurement": "kW"}, last_updated=now_dt),
        "sensor.pv_export": FakeState("0.45", last_updated=now_dt),
        "sensor.pv_fc": FakeState("0.0", attributes={
            "detailedForecast": [
                {"period_start": (now_dt + timedelta(minutes=30 * i)).isoformat(), "pv_estimate": 4.0 if 0 <= i < 8 else 0.0}
                for i in range(48)
            ]
        }, last_updated=now_dt),
        "sensor.grid_fee": FakeState("0.35", last_updated=now_dt),
        "sensor.scenario_price": FakeState("1.80", attributes={"raw_today": raw_today, "raw_tomorrow": raw_tomorrow}, last_updated=now_dt),
        "sensor.supply": FakeState("44.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.return": FakeState("35.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.house_supply": FakeState("36.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.house_return": FakeState("31.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.flow_meter": FakeState("18.0", attributes={"unit_of_measurement": "L/min"}, last_updated=now_dt),
        "sensor.house_flow": FakeState("15.0", attributes={"unit_of_measurement": "L/min"}, last_updated=now_dt),
        "sensor.valve_target": FakeState("22.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.valve_out": FakeState("33.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.wood_top": FakeState("72.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.wood_bot": FakeState("52.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.ext_heat": FakeState("180.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.hybrid_cost": FakeState("0.95", last_updated=now_dt),
        "binary_sensor.hybrid_avail": FakeState("on", last_updated=now_dt),
        "sensor.room1": FakeState("18.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "climate.room1": FakeState("heat", attributes={"current_temperature": 18.0, "temperature": 21.5, "hvac_mode": "heat"}, last_updated=now_dt),
        "sensor.space_hyst": FakeState("2.5", attributes={"unit_of_measurement": "K"}, last_updated=now_dt),
        "sensor.dhw_hyst": FakeState("4.0", attributes={"unit_of_measurement": "K"}, last_updated=now_dt),
        "sensor.sp_low": FakeState("24.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.sp_high": FakeState("48.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "number.space_sp": FakeState("35.0", attributes={"min": 20.0, "max": 55.0, "unit_of_measurement": "°C"}, last_updated=now_dt),
        "number.dhw_sp": FakeState("40.0", attributes={"min": 30.0, "max": 65.0, "unit_of_measurement": "°C"}, last_updated=now_dt),
        "number.valve_write": FakeState("21.0", attributes={"min": 15.0, "max": 30.0, "unit_of_measurement": "°C"}, last_updated=now_dt),
        "number.comp_freq": FakeState("45", attributes={"min": 20.0, "max": 90.0, "unit_of_measurement": "Hz"}, last_updated=now_dt),
        "sensor.comp_freq": FakeState("48", attributes={"unit_of_measurement": "Hz"}, last_updated=now_dt),
        "number.hc_offset": FakeState("0.0", attributes={"min": -5.0, "max": 5.0}, last_updated=now_dt),
        "select.hp_mode": FakeState("heat", attributes={"options": ["heat", "dhw", "heat_dhw", "off", "cool"]}, last_updated=now_dt),
        "sensor.hp_duty": FakeState("heating", last_updated=now_dt),
        "binary_sensor.defrost": FakeState("off", last_updated=now_dt),
        "binary_sensor.online": FakeState("on", last_updated=now_dt),
        "binary_sensor.fault": FakeState("off", last_updated=now_dt),
        "sensor.fault_text": FakeState("E5, P3", last_updated=now_dt),
        "binary_sensor.backup": FakeState("off", last_updated=now_dt),
        "binary_sensor.booster": FakeState("off", last_updated=now_dt),
        "binary_sensor.cap_lim": FakeState("off", last_updated=now_dt),
        "binary_sensor.upper_fan": FakeState("off", last_updated=now_dt),
        "binary_sensor.lower_fan": FakeState("off", last_updated=now_dt),
        "switch.hp": FakeState("on", last_updated=now_dt),
        "switch.vvc": FakeState("on", last_updated=now_dt),
        "switch.circ": FakeState("on", last_updated=now_dt),
        "switch.disinfect": FakeState("off", last_updated=now_dt),
        "person.owner": FakeState("home", last_updated=now_dt),
        "calendar.holiday": FakeState("off", last_updated=now_dt),
        "sensor.rs_a_surf": FakeState("65.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.rs_a_pwr": FakeState("1.5", attributes={"unit_of_measurement": "kW"}, last_updated=now_dt),
        "binary_sensor.rs_a_flag": FakeState("on", last_updated=now_dt),
        "sensor.rs_b_surf": FakeState("55.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.rs_b_pwr": FakeState("1.2", attributes={"unit_of_measurement": "kW"}, last_updated=now_dt),
        "binary_sensor.rs_b_flag": FakeState("on", last_updated=now_dt),
    }


def _to_json_norm(obj):
    if isinstance(obj, float):
        if math.isnan(obj):
            return "NaN"
        if math.isinf(obj):
            return "Inf" if obj > 0 else "-Inf"
        return round(obj, 6)
    if isinstance(obj, (int, str, bool)) or obj is None:
        return obj
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, np.ndarray):
        return [_to_json_norm(x) for x in obj.tolist()]
    if isinstance(obj, np.generic):
        return _to_json_norm(obj.item())
    if isinstance(obj, dict):
        return {str(k): _to_json_norm(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, (list, tuple)):
        return [_to_json_norm(x) for x in obj]
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return {f.name: _to_json_norm(getattr(obj, f.name)) for f in dataclasses.fields(obj)}
    return repr(obj)


def _snapshot(cfg: dict, tag: str, *, with_forecast: bool = True, solve: bool = False) -> dict:
    async def _go():
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            hass = FakeHass(_base_states(T0))
            entry = FakeEntry(data=dict(cfg), entry_id=f"h5_{tag}")
            entry.state = ConfigEntryState.LOADED
            hass.config_entries.entries.append(entry)
            coord = HeatPumpOptimizerCoordinator(hass, entry)
            entry.runtime_data = coord
            coord._prices = [
                {"total": round(0.4 + 1.2 * ((h % 12) / 12.0), 4), "starts_at": (T0 + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
                for h in range(48)
            ]
            if with_forecast:
                coord._weather_forecast = [
                    {"datetime": (T0 + timedelta(hours=h)).isoformat(), "temperature": -2.0 + 1.0 * (h % 6),
                     "wind_speed": 6.0, "precipitation": 1.5, "humidity": 80.0, "snow": 2.0}
                    for h in range(48)
                ]
            else:
                coord._weather_forecast = []
            coord._solar_radiation_forecast = [300.0 if 8 <= (10 + h) % 24 <= 16 else 0.0 for h in range(48)]
            await coord._update_current_state()
            await coord._resolve_away()
            arrays = coord._forecast_arrays()
            data = coord._build_data_dict()
            ctx = _ctx_of(coord)
            volatile = {"last_optimization", "next_optimization", "solve_time_ms"}
            snap = {
                "data": _to_json_norm({k: v for k, v in data.items() if k not in volatile}),
                "arrays": _to_json_norm(arrays),
                "params": _to_json_norm(ctx._thermal_params),
                "opt_cfg": _to_json_norm(ctx._opt_config),
                "entry_cfg": _to_json_norm(ctx._config),
            }
            if solve:
                await coord._pipeline.run_solve()
                res = coord._pipeline.hub.result
                if res is not None:
                    snap["solve"] = _to_json_norm({
                        "predicted_cost": res.predicted_cost,
                        "objective_value": res.objective_value,
                        "power": list(res.power_schedule[:16]),
                        "dhw_power": list(res.dhw_power_schedule[:16]),
                        "room": list(res.room_temp_trajectory[:16]),
                        "dhw_temp": list(res.dhw_temp_trajectory[:16]),
                        "space_reasons": list(res.space_reasons[:16]),
                    })
            return snap
    return asyncio.run(_go())


def _diff_keys(a: dict, b: dict) -> list[str]:
    changed = []
    for section in ("data", "arrays", "params", "opt_cfg", "solve"):
        sa, sb = a.get(section), b.get(section)
        if sa == sb:
            continue
        if isinstance(sa, dict) and isinstance(sb, dict):
            for k in sorted(set(sa) | set(sb)):
                if sa.get(k) != sb.get(k):
                    changed.append(f"{section}.{k}")
        else:
            changed.append(section)
    return changed


def _base_cfg() -> dict:
    return {
        const.CONF_PRICE_SOURCE: "entity",
        const.CONF_PRICE_ENTITY: "sensor.price",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TANK_VOLUME: 180.0,
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
        const.CONF_MIXING_VALVE_MODE: "manual",
        const.CONF_BUFFER_TANK_VOLUME: 500.0,
        const.CONF_TWO_ZONE_MODE: "on",
        const.CONF_POWER_ENTITY: "sensor.power",
        const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp",
        const.CONF_SPACE_SETPOINT_ENTITY: "number.space_sp",
        const.CONF_SPACE_SETPOINT_UNIT: "flow",
        const.CONF_PUMP_DUTY_MODE: "control",
        const.CONF_PEAK_TARIFF_ENABLED: True,
        const.CONF_PV_ENABLED: True,
        const.CONF_GRID_FEE_MODE: "rules",
        const.CONF_WOOD_FURNACE_ENABLED: True,
        const.CONF_WOOD_TANK_VOLUME: 500.0,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
        const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bot",
        const.CONF_SCENARIO_SAVINGS_ENABLED: True,
        const.CONF_MOLD_GUARD_ENABLED: True,
        const.CONF_INDOOR_HUMIDITY_ENTITY: "sensor.humidity",
        const.CONF_MAIN_FUSE_A: 20,
        const.CONF_HOUSE_FLOW_METER_ENTITY: "sensor.house_flow",
        const.CONF_COMPRESSOR_FREQ_ENTITY: "number.comp_freq",
        const.CONF_ROOM_SOURCE_A_KIND: "masonry",
        const.CONF_ROOM_SOURCE_B_KIND: "air-to-air",
        const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.hc_offset",
        const.CONF_HEAT_CURVE_TARGET_KIND: "persistent",
        const.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.disinfect",
        const.CONF_DHW_DISINFECTION_MODE: "control",
        const.CONF_DHW_ELASTIC_LEGIONELLA_ENABLED: True,
        const.CONF_DHW_SCHEDULE_ENABLED: True,
        const.CONF_DHW_WINDOWS: "06:00-08:00",
        const.CONF_VVC_PUMP_ENTITY: "switch.vvc",
        const.CONF_SOLAR_FORECAST_SOURCE: "open_meteo",
        const.CONF_PEAK_GUARD_ENABLED: True,
        const.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl110/set",
        const.CONF_COMBI_STORE: False,
        const.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        const.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.fault",
        const.CONF_ROOM_TEMPERATURE_ENTITIES: ["climate.room1"],
    }


def _perturbations() -> list[tuple[str, dict, dict]]:
    """(label, base_override, perturbed_override) for every non-flow option."""
    p = []
    def add(label, pert, base=None):
        p.append((label, base or {}, pert))

    # entities
    add("entities.price_surcharge", {"price_surcharge": 0.25})
    add("entities.price_vat", {"price_vat": 1.25})
    add("entities.indoor_temp_entity", {"indoor_temp_entity": "sensor.room1"})
    add("entities.outdoor_temp_entity", {"outdoor_temp_entity": "sensor.outdoor"}, {"outdoor_temp_entity": None})
    add("entities.space_setpoint_entity", {"space_setpoint_entity": "number.space_sp"}, {"space_setpoint_entity": None})
    add("entities.space_setpoint_unit", {"space_setpoint_unit": "return"}, {"space_setpoint_unit": "flow"})
    add("entities.flow_min_lift_k", {"flow_min_lift_k": 9.0})
    add("entities.flow_heat_c", {"flow_heat_c": 42.0})
    add("entities.space_setpoint_power_feedback", {"space_setpoint_power_feedback": False})
    add("entities.space_setpoint_low_limit_entity", {"space_setpoint_low_limit_entity": "sensor.sp_low"})
    add("entities.space_setpoint_high_limit_entity", {"space_setpoint_high_limit_entity": "sensor.sp_high"})
    add("entities.space_setpoint_high_limit_c", {"space_setpoint_high_limit_c": 40.0})
    add("entities.buffer_tank_temp_entity", {"buffer_tank_temp_entity": "sensor.buffer"})
    add("entities.dhw_temp_entity", {"dhw_temp_entity": "sensor.dhw"}, {"dhw_temp_entity": None})
    add("entities.floor_return_temp_entity", {"floor_return_temp_entity": "sensor.floor_ret"})
    add("entities.heat_pump_switch_entity", {"heat_pump_switch_entity": "switch.hp"}, {"heat_pump_switch_entity": None})
    add("entities.lower_floor_temp_entity", {"lower_floor_temp_entity": "sensor.lower_temp"})
    add("entities.frost_hold", {"frost_hold": False})
    add("entities.frost_hold_below_c", {"frost_hold_below_c": 5.0})

    # comfort
    add("comfort.target_temperature", {"target_temperature": 22.5})
    add("comfort.min_temperature", {"min_temperature": 17.0})
    add("comfort.max_temperature", {"max_temperature": 25.0})
    add("comfort.night_min_offset", {"night_min_offset": 2.0})
    add("comfort.comfort_temp_day", {"comfort_temp_day": 22.5})
    add("comfort.comfort_temp_night", {"comfort_temp_night": 17.5})
    add("comfort.day_start_hour", {"day_start_hour": 5})
    add("comfort.day_end_hour", {"day_end_hour": 20})
    add("comfort.indoor_humidity_entity", {"indoor_humidity_entity": "sensor.humidity"}, {"indoor_humidity_entity": None})
    add("comfort.mold_guard_enabled", {"mold_guard_enabled": False})
    add("comfort.mold_floor_breach_margin", {"mold_floor_breach_margin": 1.5})
    add("comfort.thermal_bridge_frsi", {"thermal_bridge_frsi": 0.55})

    # hot_water & hot_water_tank & hot_water_pumps
    add("hot_water.dhw_schedule_enabled", {"dhw_schedule_enabled": False})
    add("hot_water.dhw_windows", {"dhw_windows": "18:00-20:00"})
    add("hot_water.dhw_idle_min_temperature", {"dhw_idle_min_temperature": 30.0})
    add("hot_water.dhw_min_temperature", {"dhw_min_temperature": 50.0})
    add("hot_water.dhw_setpoint", {"dhw_setpoint": 62.0})
    add("hot_water.dhw_setpoint_entity", {"dhw_setpoint_entity": "number.dhw_sp"})
    add("hot_water.dhw_legionella_enabled", {"dhw_legionella_enabled": False})
    add("hot_water.dhw_legionella_interval_days", {"dhw_legionella_interval_days": 14})
    add("hot_water.dhw_legionella_temperature", {"dhw_legionella_temperature": 68.0})
    add("hot_water_tank.dhw_cooling_rate", {"dhw_cooling_rate": 0.8})
    add("hot_water_tank.dhw_daily_consumption", {"dhw_daily_consumption": 300.0})
    add("hot_water_tank.dhw_tank_volume", {"dhw_tank_volume": 320.0})
    add("hot_water_tank.shower_flow_lpm", {"shower_flow_lpm": 14.0})
    add("hot_water_tank.dhw_inlet_entity", {"dhw_inlet_entity": "sensor.inlet"})
    add("hot_water_tank.dhw_inlet_seasonal_amplitude", {"dhw_inlet_seasonal_amplitude": 6.0})
    add("hot_water_tank.dhw_inlet_temp", {"dhw_inlet_temp": 4.0})
    add("hot_water_tank.greywater_recovery_effectiveness", {"greywater_recovery_effectiveness": 0.5})
    add("hot_water_tank.dhw_disinfection_mode", {"dhw_disinfection_mode": "observe"})
    add("hot_water_tank.dhw_disinfection_switch_entity", {"dhw_disinfection_switch_entity": "switch.disinfect"}, {"dhw_disinfection_switch_entity": None})
    add("hot_water_tank.dhw_elastic_legionella_enabled", {"dhw_elastic_legionella_enabled": False})
    add("hot_water_tank.dhw_free_disinfection_enabled", {"dhw_free_disinfection_enabled": True})
    add("hot_water_tank.dhw_legionella_min_interval_days", {"dhw_legionella_min_interval_days": 10})
    add("hot_water_tank.dhw_quantile_targets_enabled", {"dhw_quantile_targets_enabled": True})
    add("hot_water_pumps.vvc_pump_entity", {"vvc_pump_entity": "switch.vvc"}, {"vvc_pump_entity": None})
    add("hot_water_pumps.vvc_lead_minutes", {"vvc_lead_minutes": 45})

    # building
    add("building.flow_curve_cop_enabled", {"flow_curve_cop_enabled": True}, {"mixing_valve_mode": "none", "wood_furnace_enabled": False})
    add("building.mixing_valve_mode", {"mixing_valve_mode": "none"})
    add("building.mixing_valve_target", {"mixing_valve_target": 23.0})
    add("building.mixing_valve_target_entity", {"mixing_valve_target_entity": "sensor.valve_target"}, {"mixing_valve_mode": "smart_read"})
    add("building.mixing_valve_write_entity", {"mixing_valve_write_entity": "number.valve_write"}, {"mixing_valve_mode": "smart_write"})
    add("building.mixing_valve_write_target_kind", {"mixing_valve_write_target_kind": "flow"}, {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve_write"})
    add("building.valve_outlet_temp_entity", {"valve_outlet_temp_entity": "sensor.valve_out"})
    add("building.buffer_max_temperature", {"buffer_max_temperature": 58.0})
    add("building.buffer_tank_volume", {"buffer_tank_volume": 800.0})
    add("building.tank_room_temperature", {"tank_room_temperature": 8.0})
    add("building.buffer_room_temp_entity", {"buffer_room_temp_entity": "sensor.buffer_room"})
    add("building.dhw_combi_tank_type", {"dhw_combi_tank_type": "fresh_water", "combi_store": True}, {"combi_store": True, "wood_furnace_enabled": False})
    add("building.combi_dhw_effectiveness", {"combi_dhw_effectiveness": 0.65, "combi_store": True}, {"combi_store": True, "wood_furnace_enabled": False})
    add("building.combi_potable_volume_l", {"combi_potable_volume_l": 120.0, "combi_store": True}, {"combi_store": True, "wood_furnace_enabled": False})
    add("building.dhw_combi_legionella_force", {"dhw_combi_legionella_force": True, "combi_store": True, "combi_potable_volume_l": 0.0}, {"combi_store": True, "combi_potable_volume_l": 0.0, "wood_furnace_enabled": False})
    add("building.combi_store", {"combi_store": True}, {"wood_furnace_enabled": False})
    add("building.dhw_wood_coil_enabled", {"dhw_wood_coil_enabled": True})
    add("building.external_heat_decay_minutes", {"external_heat_decay_minutes": 180})
    add("building.external_heat_detection_enabled", {"external_heat_detection_enabled": False})
    add("building.external_heat_entity", {"external_heat_entity": "sensor.ext_heat"})
    add("building.external_heat_min_rise", {"external_heat_min_rise": 3.0})
    add("building.wood_furnace_efficiency", {"wood_furnace_efficiency": 60.0})
    add("building.wood_lighting_lead_minutes", {"wood_lighting_lead_minutes": 90})
    add("building.wood_furnace_enabled", {"wood_furnace_enabled": False}, {"wood_tank_volume": 0.0, "wood_tank_top_entity": None, "wood_tank_bottom_entity": None})
    add("building.wood_packing", {"wood_packing": "loose", "wood_price_sek_m3": 800.0}, {"wood_price_sek_m3": 800.0})
    add("building.wood_price_sek_m3", {"wood_price_sek_m3": 950.0})
    add("building.wood_tank_bottom_entity", {"wood_tank_bottom_entity": "sensor.wood_bot"}, {"wood_tank_bottom_entity": None})
    add("building.wood_tank_top_entity", {"wood_tank_top_entity": "sensor.wood_top"}, {"wood_tank_top_entity": None})
    add("building.wood_tank_volume", {"wood_tank_volume": 1200.0})
    add("building.wood_type", {"wood_type": "pine", "wood_price_sek_m3": 800.0}, {"wood_price_sek_m3": 800.0})
    hyb_base = {"wood_furnace_enabled": False, "wood_tank_volume": 0.0, "wood_tank_top_entity": None, "wood_tank_bottom_entity": None, "hybrid_source_enabled": True}
    add("building.hybrid_source_enabled", {"hybrid_source_enabled": True}, {"wood_furnace_enabled": False, "wood_tank_volume": 0.0, "wood_tank_top_entity": None, "wood_tank_bottom_entity": None})
    add("building.hybrid_source_cost", {"hybrid_source_cost": 1.6}, hyb_base)
    add("building.hybrid_source_cost_entity", {"hybrid_source_cost_entity": "sensor.hybrid_cost"}, hyb_base)
    add("building.hybrid_source_availability_entity", {"hybrid_source_availability_entity": "binary_sensor.hybrid_avail"}, hyb_base)
    add("building.hybrid_source_capacity_kw", {"hybrid_source_capacity_kw": 8.0}, hyb_base)
    add("building.hybrid_source_hold_temp", {"hybrid_source_hold_temp": 45.0}, hyb_base)
    add("building.hybrid_source_design_spread", {"hybrid_source_design_spread": 10.0}, hyb_base)
    add("building.hybrid_source_owns_dhw", {"hybrid_source_owns_dhw": True}, hyb_base)
    add("building.space_circulation_pump_entity", {"space_circulation_pump_entity": "switch.circ"})
    add("building.upper_fan_entity", {"upper_fan_entity": "binary_sensor.upper_fan"}, {"upper_emitter_kinds": ["fan_convectors"]})
    add("building.lower_fan_entity", {"lower_fan_entity": "binary_sensor.lower_fan"}, {"lower_emitter_kinds": ["fan_convectors"]})
    rs_base = {"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.rs_a_surf", "room_source_a_flag_entity": "binary_sensor.rs_a_flag", "room_source_b_kind": "air-to-air", "room_source_b_power_entity": "sensor.rs_b_pwr"}
    for slot, kind_pert, ent_pert in [
        ("a", "stove", {"room_source_a_surface_entity": "sensor.rs_a_surf"}),
        ("b", "electric-panel", {"room_source_b_power_entity": "sensor.rs_b_pwr"}),
    ]:
        add(f"building.room_source_{slot}_kind", {f"room_source_{slot}_kind": kind_pert}, rs_base)
        add(f"building.room_source_{slot}_zone", {f"room_source_{slot}_zone": "lower"}, rs_base)
        add(f"building.room_source_{slot}_surface_entity", {f"room_source_{slot}_surface_entity": f"sensor.rs_{slot}_surf"}, {"room_source_a_kind": "masonry", "room_source_b_kind": "masonry"})
        add(f"building.room_source_{slot}_power_entity", {f"room_source_{slot}_power_entity": f"sensor.rs_{slot}_pwr"}, {"room_source_a_kind": "air-to-air", "room_source_b_kind": "air-to-air"})
        add(f"building.room_source_{slot}_flag_entity", {f"room_source_{slot}_flag_entity": f"binary_sensor.rs_{slot}_flag"}, {"room_source_a_kind": "stove", "room_source_b_kind": "stove"})
        add(f"building.room_source_{slot}_surface_coeff", {f"room_source_{slot}_surface_coeff": 0.25}, rs_base)
        add(f"building.room_source_{slot}_firing_kwh", {f"room_source_{slot}_firing_kwh": 35.0}, rs_base)
        add(f"building.room_source_{slot}_burn_hours", {f"room_source_{slot}_burn_hours": 5.0}, rs_base)
        add(f"building.room_source_{slot}_decay_hours", {f"room_source_{slot}_decay_hours": 14.0}, rs_base)
        add(f"building.room_source_{slot}_factor", {f"room_source_{slot}_factor": 4.2}, rs_base)
        add(f"building.room_source_{slot}_rated_kw", {f"room_source_{slot}_rated_kw": 9.0}, rs_base)

    # building_preset
    bp_base = {"building_preset_enabled": True, "upper_emitter_kinds": ["radiators", "fan_convectors"], "lower_emitter_kinds": ["floor_heating", "radiators", "fan_convectors"]}
    add("building_preset.building_era", {"building_era": "pre_1960"}, bp_base)
    add("building_preset.building_foundation", {"building_foundation": "basement_heated"}, bp_base)
    add("building_preset.building_structure", {"building_structure": "light"}, bp_base)
    add("building_preset.heated_area_m2", {"heated_area_m2": 240}, bp_base)
    add("building_preset.lower_floor_emitter", {"lower_floor_emitter": "radiators"}, bp_base)
    add("building_preset.upper_floor_emitter", {"upper_floor_emitter": "floor_heating"}, bp_base)
    add("building_preset.upper_emitter_kinds", {"upper_emitter_kinds": ["floor_heating"]}, bp_base)
    add("building_preset.upper_radiators_size", {"upper_radiators_size": 12.0}, bp_base)
    add("building_preset.upper_floor_size", {"upper_floor_size": 80.0}, bp_base)
    add("building_preset.upper_fan_convectors_size", {"upper_fan_convectors_size": 6.0}, bp_base)
    add("building_preset.lower_emitter_kinds", {"lower_emitter_kinds": ["radiators"]}, bp_base)
    add("building_preset.lower_radiators_size", {"lower_radiators_size": 15.0}, bp_base)
    add("building_preset.lower_floor_size", {"lower_floor_size": 100.0}, bp_base)
    add("building_preset.lower_fan_convectors_size", {"lower_fan_convectors_size": 8.0}, bp_base)
    add("building_preset.building_preset_enabled", {"building_preset_enabled": True}, {"building_preset_enabled": False})
    add("building_preset.rain_heat_loss_multiplier", {"rain_heat_loss_multiplier": 1.6})
    add("building_preset.solar_heat_gain_coefficient", {"solar_heat_gain_coefficient": 0.85})
    add("building_preset.wind_sensitivity_factor", {"wind_sensitivity_factor": 0.12})
    add("building_preset.window_area", {"window_area": 45.0})

    # tuning
    add("tuning.comfort_weight", {"comfort_weight": 18.0})
    add("tuning.optimization_interval", {"optimization_interval": 15})
    add("tuning.price_weight", {"price_weight": 8.0})
    add("tuning.compressor_cycling_cost", {"compressor_cycling_cost": 1.5})
    add("tuning.compressor_rated_starts", {"compressor_rated_starts": 50000, "compressor_replacement_cost": 40000.0}, {"compressor_replacement_cost": 40000.0})
    add("tuning.compressor_replacement_cost", {"compressor_replacement_cost": 50000.0})
    add("tuning.wear_autotune_enabled", {"wear_autotune_enabled": True, "compressor_replacement_cost": 40000.0, "compressor_rated_starts": 40000}, {"compressor_replacement_cost": 40000.0, "compressor_rated_starts": 40000})
    add("tuning.confidence_margins_enabled", {"confidence_margins_enabled": True})
    add("tuning.price_risk_lambda", {"price_risk_lambda": 2.0})
    add("tuning.price_tiles_enabled", {"price_tiles_enabled": True})

    # grid, grid_connection, grid_fees
    add("grid.peak_tariff_enabled", {"peak_tariff_enabled": False})
    add("grid.peak_tariff_price_per_kw", {"peak_tariff_price_per_kw": 120.0})
    add("grid.peak_tariff_peaks_averaged", {"peak_tariff_peaks_averaged": 1})
    add("grid.peak_tariff_window_minutes", {"peak_tariff_window_minutes": 15})
    add("grid.peak_tariff_months", {"peak_tariff_months": "Nov-Mar"})
    add("grid.peak_tariff_hours", {"peak_tariff_hours": "07:00-19:00"})
    add("grid.peak_tariff_weekdays_only", {"peak_tariff_weekdays_only": True})
    add("grid.peak_tariff_offpeak_factor", {"peak_tariff_offpeak_factor": 0.25})
    add("grid.peak_tariff_distinct_days", {"peak_tariff_distinct_days": False})
    add("grid_connection.main_fuse_amperes", {"main_fuse_amperes": 16})
    add("grid_connection.main_fuse_phases", {"main_fuse_phases": 1})
    add("grid_connection.fuse_guard_enabled", {"fuse_guard_enabled": True})
    add("grid_connection.peak_guard_enabled", {"peak_guard_enabled": False})
    add("grid_connection.peak_guard_margin_kw", {"peak_guard_margin_kw": 1.2})
    add("grid_connection.silent_mode_windows", {"silent_mode_windows": "08:00-18:00"})
    add("grid_connection.silent_mode_power_fraction", {"silent_mode_power_fraction": 0.65, "silent_mode_windows": "00:00-23:59"}, {"silent_mode_windows": "00:00-23:59"})
    add("grid_fees.grid_fee_mode", {"grid_fee_mode": "entity", "grid_fee_entity": "sensor.grid_fee"})
    add("grid_fees.grid_fee_fixed", {"grid_fee_fixed": 0.30})
    add("grid_fees.grid_fee_rules", {"grid_fee_rules": "00:00-23:59 = 0.45"})
    add("grid_fees.grid_fee_entity", {"grid_fee_entity": "sensor.grid_fee"}, {"grid_fee_mode": "entity"})
    add("grid_fees.contract_fixed_price", {"contract_fixed_price": 1.25})

    # solar_pv
    add("solar_pv.pv_enabled", {"pv_enabled": False})
    add("solar_pv.pv_peak_kw", {"pv_peak_kw": 12.0})
    add("solar_pv.pv_system_efficiency", {"pv_system_efficiency": 0.6})
    add("solar_pv.pv_export_price", {"pv_export_price": 0.8})
    add("solar_pv.pv_export_price_entity", {"pv_export_price_entity": "sensor.pv_export"})
    add("solar_pv.pv_production_entity", {"pv_production_entity": "sensor.pv_prod"})
    add("solar_pv.pv_forecast_entities", {"pv_forecast_entities": ["sensor.pv_fc"]})

    # heat_curve
    hc_base = {"ecl110_displace_set_topic": "ecl110/set", "heat_curve_displace_entity": "number.hc_offset", "heat_curve_target_kind": "persistent"}
    add("heat_curve.ecl110_displace_set_topic", {"ecl110_displace_set_topic": "ecl110/other"})
    add("heat_curve.ecl110_command_topic", {"ecl110_command_topic": "ecl110/cmd"})
    add("heat_curve.ecl110_state_topic", {"ecl110_state_topic": "ecl110/state"})
    add("heat_curve.ecl110_mqtt_qos", {"ecl110_mqtt_qos": 2})
    add("heat_curve.ecl110_mqtt_retain", {"ecl110_mqtt_retain": True})
    add("heat_curve.ecl110_displace_min", {"ecl110_displace_min": -8.0})
    add("heat_curve.ecl110_displace_max", {"ecl110_displace_max": 8.0})
    add("heat_curve.ecl110_pid_time_constant_hours", {"ecl110_pid_time_constant_hours": 10.0})
    add("heat_curve.heat_curve_displace_entity", {"heat_curve_displace_entity": "number.hc_offset"}, {"heat_curve_displace_entity": None})
    add("heat_curve.heat_curve_target_kind", {"heat_curve_target_kind": "offset"}, hc_base)
    add("heat_curve.heat_curve_offset_band_k", {"heat_curve_offset_band_k": 5.0}, {**hc_base, "heat_curve_target_kind": "offset"})
    add("heat_curve.heat_curve_persistent_band_k", {"heat_curve_persistent_band_k": 5.0}, hc_base)
    add("heat_curve.heat_curve_persistent_writes_per_day", {"heat_curve_persistent_writes_per_day": 4}, hc_base)
    add("heat_curve.heat_curve_persistent_min_dwell_minutes", {"heat_curve_persistent_min_dwell_minutes": 180}, hc_base)

    # rooms
    add("rooms.room_temperature_entities", {"room_temperature_entities": ["sensor.room1"]})
    add("rooms.room_lift_enabled", {"room_lift_enabled": True})

    # scenario_savings
    add("scenario_savings.scenario_savings_enabled", {"scenario_savings_enabled": False})
    add("scenario_savings.scenario_source", {"scenario_source": "external", "scenario_entity": "sensor.scenario_price"})
    add("scenario_savings.scenario_template", {"scenario_template": "flat"})
    add("scenario_savings.scenario_flat_price", {"scenario_flat_price": 1.9, "scenario_template": "flat"}, {"scenario_template": "flat"})
    add("scenario_savings.scenario_scale", {"scenario_scale": 1.5, "scenario_template": "scaled_spot"}, {"scenario_template": "scaled_spot"})
    add("scenario_savings.scenario_offset", {"scenario_offset": 0.4, "scenario_template": "scaled_spot"}, {"scenario_template": "scaled_spot"})
    add("scenario_savings.scenario_entity", {"scenario_entity": "sensor.scenario_price"})
    add("scenario_savings.scenario_currency_factor", {"scenario_currency_factor": 11.0, "scenario_entity": "sensor.scenario_price"})

    # learning & learning_features
    add("learning.staleness_watchdog_enabled", {"staleness_watchdog_enabled": False})
    add("learning.staleness_max_age_scale", {"staleness_max_age_scale": 3.0})
    add("learning.comfort_learning_enabled", {"comfort_learning_enabled": True})
    add("learning.debug_collect_enabled", {"debug_collect_enabled": True})
    add("learning.price_prior_enabled", {"price_prior_enabled": False})
    add("learning_features.open_window_relax_enabled", {"open_window_relax_enabled": True})
    add("learning_features.outage_recovery_enabled", {"outage_recovery_enabled": True})
    add("learning_features.precip_type_enabled", {"precip_type_enabled": True})
    add("learning_features.snow_roof_factor_enabled", {"snow_roof_factor_enabled": True})
    add("learning_features.capacity_curve_enabled", {"capacity_curve_enabled": True})
    add("learning_features.curve_learning_enabled", {"curve_learning_enabled": True})
    add("learning_features.internal_gains_learning_enabled", {"internal_gains_learning_enabled": True})
    add("learning_features.solar_aperture_learning_enabled", {"solar_aperture_learning_enabled": True})
    add("learning_features.immersion_feedback_enabled", {"immersion_feedback_enabled": True})

    # entities_metering
    add("entities_metering.solar_forecast_source", {"solar_forecast_source": "weather"})
    add("entities_metering.solar_location", {"solar_location": {"latitude": 65.0, "longitude": 20.0}})
    add("entities_metering.solar_radiation_entity", {"solar_radiation_entity": "sensor.solar_rad"})
    add("entities_metering.heat_pump_energy_entity", {"heat_pump_energy_entity": "sensor.energy"})
    add("entities_metering.heat_pump_heat_energy_entity", {"heat_pump_heat_energy_entity": "sensor.heat_energy"})
    add("entities_metering.heat_pump_power_entity", {"heat_pump_power_entity": "sensor.power"}, {"heat_pump_power_entity": None})
    add("entities_metering.heat_pump_thermal_power_entity", {"heat_pump_thermal_power_entity": "sensor.thermal_power"})
    add("entities_metering.heat_pump_power_source", {"heat_pump_power_source": "estimate"})
    add("entities_metering.heat_pump_thermal_power_source", {"heat_pump_thermal_power_source": "estimate", "heat_pump_thermal_power_entity": "sensor.thermal_power"})
    add("entities_metering.heat_meter_sees_dhw", {"heat_meter_sees_dhw": True})
    add("entities_metering.heat_pump_cop_entity", {"heat_pump_cop_entity": "sensor.cop"})
    add("entities_metering.heat_pump_cop_source", {"heat_pump_cop_source": "estimate", "heat_pump_cop_entity": "sensor.cop"})
    add("entities_metering.heat_pump_cop_sees_dhw", {"heat_pump_cop_sees_dhw": True, "heat_pump_cop_entity": "sensor.cop"})
    add("entities_metering.house_power_entity", {"house_power_entity": "sensor.house_power"})
    add("entities_metering.compressor_freq_entity", {"compressor_freq_entity": "number.comp_freq"}, {"compressor_freq_entity": None})
    add("entities_metering.compressor_freq_sensor", {"compressor_freq_sensor": "sensor.comp_freq"})
    add("entities_metering.freq_control_mode", {"freq_control_mode": "control"})
    add("entities_metering.compressor_freq_min_hz", {"compressor_freq_min_hz": 25.0})
    add("entities_metering.compressor_freq_max_hz", {"compressor_freq_max_hz": 110.0})
    add("entities_metering.flow_meter_entity", {"flow_meter_entity": "sensor.flow_meter", "heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_return_temp_entity": "sensor.return"})
    add("entities_metering.house_flow_meter_entity", {"house_flow_meter_entity": "sensor.house_flow", "house_supply_temp_entity": "sensor.house_supply", "house_return_temp_entity": "sensor.house_return"}, {"house_flow_meter_entity": None})
    add("entities_metering.house_supply_temp_entity", {"house_supply_temp_entity": "sensor.house_supply"}, {"house_supply_temp_entity": None})
    add("entities_metering.house_return_temp_entity", {"house_return_temp_entity": "sensor.house_return"}, {"house_return_temp_entity": None})

    # entities_pump
    add("entities_pump.heat_pump_mode_entity", {"heat_pump_mode_entity": "select.hp_mode"}, {"heat_pump_mode_entity": None})
    add("entities_pump.no_cooling_circuit", {"no_cooling_circuit": True})
    add("entities_pump.pump_duty_mode", {"pump_duty_mode": "observe"})
    add("entities_pump.mode_leg_dhw_min_minutes", {"mode_leg_dhw_min_minutes": 25})
    add("entities_pump.mode_leg_heat_min_minutes", {"mode_leg_heat_min_minutes": 30})
    add("entities_pump.space_hysteresis_entity", {"space_hysteresis_entity": "sensor.space_hyst"})
    add("entities_pump.dhw_hysteresis_entity", {"dhw_hysteresis_entity": "sensor.dhw_hyst"})
    add("entities_pump.heat_pump_fault_text_entities", {"heat_pump_fault_text_entities": ["sensor.fault_text"]})
    add("entities_pump.fault_hold", {"fault_hold": False})
    add("entities_pump.heat_pump_duty_entity", {"heat_pump_duty_entity": "sensor.hp_duty"})
    add("entities_pump.heat_pump_supply_temp_entity", {"heat_pump_supply_temp_entity": "sensor.supply"})
    add("entities_pump.heat_pump_return_temp_entity", {"heat_pump_return_temp_entity": "sensor.return"})
    add("entities_pump.heater_on_power_meter", {"heater_on_power_meter": "yes"})

    # thermal_model & thermal_model_zones
    one_z = {"two_zone_mode": "off"}
    add("thermal_model.compressor_modulation", {"compressor_modulation": "on_off"})
    add("thermal_model.cop_learning_enabled", {"cop_learning_enabled": False})
    add("thermal_model.heat_pump_cop_map", {"heat_pump_cop_map": "-10 0 10\n35 2.0 3.0 4.5\n50 1.5 2.2 3.2"})
    add("thermal_model.heat_pump_cop_map_includes_defrost", {"heat_pump_cop_map_includes_defrost": True, "heat_pump_cop_map": "-10 0 10\n35 2.0 3.0 4.5"}, {"heat_pump_cop_map": "-10 0 10\n35 2.0 3.0 4.5"})
    add("thermal_model.heat_pump_cop_nominal", {"heat_pump_cop_nominal": 4.8})
    add("thermal_model.heat_pump_cop_partload_derate", {"heat_pump_cop_partload_derate": 0.15})
    add("thermal_model.heat_pump_max_outlet_temp", {"heat_pump_max_outlet_temp": 52.0})
    add("thermal_model.heat_pump_max_power", {"heat_pump_max_power": 7.5})
    add("thermal_model.heat_pump_min_power", {"heat_pump_min_power": 1.8})
    add("thermal_model.house_heat_loss_coefficient", {"house_heat_loss_coefficient": 0.35}, one_z)
    add("thermal_model.house_thermal_mass", {"house_thermal_mass": 9.0}, one_z)
    add("thermal_model.slab_heat_transfer", {"slab_heat_transfer": 1.6}, one_z)
    add("thermal_model.slab_thermal_mass", {"slab_thermal_mass": 12.0}, one_z)
    add("thermal_model_zones.two_zone_mode", {"two_zone_mode": "off"})
    add("thermal_model_zones.inter_zone_heat_transfer", {"inter_zone_heat_transfer": 0.45})
    add("thermal_model_zones.lower_floor_heat_loss", {"lower_floor_heat_loss": 0.25})
    add("thermal_model_zones.lower_floor_thermal_mass", {"lower_floor_thermal_mass": 14.0})
    add("thermal_model_zones.radiator_power_fraction", {"radiator_power_fraction": 0.7})
    add("thermal_model_zones.solar_orientation_factor", {"solar_orientation_factor": 0.5})
    add("thermal_model_zones.upper_floor_area_ratio", {"upper_floor_area_ratio": 0.35})
    add("thermal_model_zones.upper_floor_heat_loss", {"upper_floor_heat_loss": 0.22})
    add("thermal_model_zones.upper_floor_thermal_mass", {"upper_floor_thermal_mass": 4.5})
    return p


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    base = _base_cfg()
    moved = []
    unchanged = []
    errors = []

    for i, (label, b_over, p_over) in enumerate(_perturbations()):
        try:
            cb = {**base, **b_over}
            cp = {**cb, **p_over}
            # Avoid forecast masking outdoor_temp_entity only after testing WITH forecast (D17-s2-02)
            sa = _snapshot(cb, f"b{i}", with_forecast=True, solve=False)
            sb = _snapshot(cp, f"p{i}", with_forecast=True, solve=False)
            diff = _diff_keys(sa, sb)
            if diff:
                moved.append((label, diff[:6]))
            else:
                # Re-check entry_cfg diff to distinguish pure pass-through options vs truly dead options
                ec_diff = [k for k in set(sa["entry_cfg"]) | set(sb["entry_cfg"]) if sa["entry_cfg"].get(k) != sb["entry_cfg"].get(k)]
                unchanged.append((label, ec_diff))
        except Exception as exc:
            errors.append((label, f"{type(exc).__name__}: {exc}"))

    # Check known-open D17-s2-02 (outdoor_temp_entity with vs without weather forecast)
    s2_with_fc = _snapshot({**base, "outdoor_temp_entity": "sensor.outdoor"}, "s2_fc_on", with_forecast=True)
    s2_no_ent_fc = _snapshot({**base, "outdoor_temp_entity": None}, "s2_fc_off", with_forecast=True)
    s2_no_fc_on = _snapshot({**base, "outdoor_temp_entity": "sensor.outdoor"}, "s2_nofc_on", with_forecast=False)
    s2_no_fc_off = _snapshot({**base, "outdoor_temp_entity": None}, "s2_nofc_off", with_forecast=False)
    d17_s2_02_with_fc_diff = _diff_keys(s2_with_fc, s2_no_ent_fc)
    d17_s2_02_no_fc_diff = _diff_keys(s2_no_fc_on, s2_no_fc_off)

    print(f"INFO moved_count={len(moved)} unchanged_count={len(unchanged)} errors_count={len(errors)}")
    print(f"INFO d17_s2_02_with_fc_outdoor_diff={d17_s2_02_with_fc_diff[:8]}")
    print(f"INFO d17_s2_02_no_fc_outdoor_diff={d17_s2_02_no_fc_diff[:8]}")
    if unchanged:
        print("INFO UNCHANGED:")
        for lbl, ec_d in unchanged:
            print(f"  UNCHANGED {lbl} entry_cfg_diff={ec_d}")
    if errors:
        print("INFO ERRORS:")
        for lbl, msg in errors:
            print(f"  ERROR {lbl}: {msg}")

    print(f"RESULT options_swept={len(moved) + len(unchanged) + len(errors)} count")
    print(f"RESULT options_moved={len(moved)} count")
    print(f"RESULT options_unchanged={len(unchanged)} count")
    print(f"RESULT options_errors={len(errors)} count")
    print(f"RESULT thread_factor={(time.process_time() - t0) / max(time.thread_time() - th0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

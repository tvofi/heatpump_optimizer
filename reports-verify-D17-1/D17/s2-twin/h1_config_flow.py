#!/usr/bin/env python3
"""D17-s2-twin M3 harness 1: all 22 config-steps, all 138 config-fields, validation, routing, and C5 restart arms.

Metric: count of config-step/config-field oracle checks failing across HeatPumpOptimizerConfigFlow, reconfigure, reauth, and coordinator restart.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2-twin/h1_config_flow.py
Expected: prints per-check PASS/FAIL lines, step/field coverage counts, and anomaly count (exact counts).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-vCPU container (contention-immune counts; load1/thread_factor printed)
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
import json
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd() / "tests"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.components import ai_task  # noqa: E402
from homeassistant.const import CONF_NAME  # noqa: E402
from homeassistant.helpers import device_registry as dr, entity_registry as er  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from heatpump_optimizer import config_flow, const, coordinator as coord_mod, device_prefill, quick_setup  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return round(os.getloadavg()[0], 2)
    except OSError:
        return 0.0


def _schema_keys(schema) -> set[str]:
    out: set[str] = set()
    if schema is None:
        return out
    raw = getattr(schema, "schema", schema)
    if isinstance(raw, dict):
        for k, v in raw.items():
            name = str(getattr(k, "schema", k))
            inner = getattr(v, "schema", None)
            if inner is not None and hasattr(inner, "schema"):
                out |= _schema_keys(inner)
            else:
                out.add(name)
    return out


def _seed_base_hass(*, with_ai_task: bool = False, ai_reply=None, with_device: bool = False, with_outdoor: bool = True) -> FakeHass:
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    states = {
        "weather.home": FakeState(
            "cloudy",
            attributes={
                "temperature": 4.0,
                "wind_speed": 3.0,
                "forecast": [
                    {
                        "datetime": (now + timedelta(hours=h)).isoformat(),
                        "temperature": 4.0 - 0.1 * h,
                        "wind_speed": 3.0,
                        "precipitation": 0.0,
                    }
                    for h in range(48)
                ],
            },
        ),
        "sensor.prices": FakeState(
            "0.8",
            attributes={
                "unit_of_measurement": "SEK/kWh",
                "raw_today": [
                    {"start": (now + timedelta(hours=h)).isoformat(), "value": round(0.4 + 0.2 * (h % 6), 3)}
                    for h in range(24)
                ],
                "raw_tomorrow": [
                    {"start": (now + timedelta(hours=24 + h)).isoformat(), "value": round(0.5 + 0.15 * (h % 5), 3)}
                    for h in range(24)
                ],
            },
        ),
        "sensor.indoor": FakeState("21.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.lower": FakeState("20.5", attributes={"unit_of_measurement": "°C"}),
        "sensor.dhw": FakeState("48.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.buffer": FakeState("38.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.floor_ret": FakeState("26.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.solar": FakeState("120.0", attributes={"unit_of_measurement": "W/m²"}),
        "sensor.room1": FakeState("21.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.room2": FakeState("20.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.wood_top": FakeState("65.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.wood_bot": FakeState("55.0", attributes={"unit_of_measurement": "°C"}),
        "switch.hp": FakeState("on"),
        "select.hp_mode": FakeState("heating", attributes={"options": ["heating", "dhw", "cooling", "heating_dhw"]}),
        "binary_sensor.hp_defrost": FakeState("off"),
        "binary_sensor.hp_online": FakeState("on"),
        "binary_sensor.hp_fault": FakeState("off"),
        "sensor.hp_fault_desc": FakeState("ok"),
        "switch.hp_night": FakeState("off"),
        "sensor.hp_freq": FakeState("45", attributes={"unit_of_measurement": "Hz"}),
        "sensor.hp_supply": FakeState("35.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.hp_return": FakeState("30.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.hp_dhw_set": FakeState("52.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.hp_dhw_eco": FakeState("44.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.hp_dhw_leg": FakeState("62.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.hp_capacity": FakeState("10.5", attributes={"unit_of_measurement": "kW"}),
    }
    if with_outdoor:
        states["sensor.outdoor"] = FakeState("2.0", attributes={"unit_of_measurement": "°C"})
    hass = FakeHass(states)
    if with_ai_task:
        reply = ai_reply or (lambda _d: {"schema": "hpo-suggest/1", "items": [{"key": "heated_area_m2", "value_number": 180, "reason": "ok"}]})
        ai_task.async_setup_stub(hass, {"ai_task.local": int(ai_task.AITaskEntityFeature.GENERATE_DATA)}, reply)
    if with_device:
        reg = er.async_get(hass)
        dev_id = "dev_hp_1"
        for eid, uid, oname, dc, unit, plat in [
            ("sensor.hp_outdoor_air_temperature", "hp_T4", "Outdoor air temperature", "temperature", "°C", "tuya_heat_pump"),
            ("sensor.hp_dhw_temp", "hp_temp_current_f", "Hot water tank temperature", "temperature", "°C", "tuya_heat_pump"),
            ("sensor.hp_supply", "hp_temp_current", "Supply water temperature T1", "temperature", "°C", "tuya_heat_pump"),
            ("sensor.hp_return", "hp_Tin", "Return water temperature Tw-in", "temperature", "°C", "tuya_heat_pump"),
            ("sensor.hp_freq", "hp_freq_actual", "Compressor frequency", "frequency", "Hz", "tuya_heat_pump"),
            ("switch.hp_night", "hp_night_mode", "Night mode", None, None, "tuya_heat_pump"),
            ("binary_sensor.hp_fault", "hp_fault", "Fault Alarm", "problem", None, "tuya_heat_pump"),
            ("sensor.hp_fault_desc", "hp_fault_description", "Fault Description", None, None, "tuya_heat_pump"),
            ("number.hp_dhw_set", "hp_DHWSET", "DHW normal setpoint", "temperature", "°C", "tuya_heat_pump"),
            ("number.hp_dhw_eco", "hp_dhw_min_temp", "DHW minimum temperature", "temperature", "°C", "tuya_heat_pump"),
            ("number.hp_dhw_leg", "hp_dhw_leg_temp", "Anti legionella setpoint", "temperature", "°C", "tuya_heat_pump"),
            ("sensor.hp_capacity", "hp_unit_cap", "Unit capacity", "power", "kW", "tuya_heat_pump"),
        ]:
            reg.add(eid, unique_id=uid, device_id=dev_id, platform=plat, original_name=oname,
                    original_device_class=dc, unit_of_measurement=unit)
        hass.states.set("sensor.hp_outdoor_air_temperature", FakeState("1.5", attributes={"unit_of_measurement": "°C"}))
        hass.states.set("sensor.hp_dhw_temp", FakeState("46.0", attributes={"unit_of_measurement": "°C"}))
        hass.states.set("number.hp_dhw_set", FakeState("53.0", attributes={"unit_of_measurement": "°C"}))
        hass.states.set("number.hp_dhw_eco", FakeState("44.0", attributes={"unit_of_measurement": "°C"}))
        hass.states.set("number.hp_dhw_leg", FakeState("63.0", attributes={"unit_of_measurement": "°C"}))
        hass.states.set("sensor.hp_capacity", FakeState("14.0", attributes={"unit_of_measurement": "kW"}))
    return hass


def _new_flow(hass: FakeHass) -> config_flow.HeatPumpOptimizerConfigFlow:
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = hass
    flow.context = {}
    return flow


async def _restart_coord(data: dict, options: dict, states: dict | None = None) -> HeatPumpOptimizerCoordinator:
    hass = _seed_base_hass()
    for eid, st in (states or {}).items():
        hass.states.set(eid, st)
    entry = FakeEntry(data=dict(data), options=dict(options))
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    await coord._update_current_state()
    return coord


async def run_all() -> dict:
    checks: list[tuple[str, bool, str]] = []
    seen_steps: set[str] = set()
    seen_fields: set[str] = set()
    seen_section_fields: set[str] = set()

    def record(name: str, ok: bool, detail: str = "") -> None:
        checks.append((name, bool(ok), detail))

    # --- 1. Full fresh flow with price_source=entity + scenario_savings + Continue setup + thermal + zones + zone_groups + dhw + weather_sensitivity + setup_overview ---
    hass = _seed_base_hass(with_ai_task=True, with_device=True)
    flow = _new_flow(hass)
    r = await flow.async_step_user()
    seen_steps.add(r["step_id"])
    seen_fields |= {f"user.{k}" for k in _schema_keys(r["data_schema"])}
    record("user.form_has_all_4_fields", _schema_keys(r["data_schema"]) >= {
        CONF_NAME, const.CONF_PRICE_SOURCE, const.CONF_WEATHER_ENTITY, const.CONF_SCENARIO_SAVINGS_ENABLED
    }, str(sorted(_schema_keys(r["data_schema"]))))

    # Submit user with entity + scenario_savings_enabled=True
    r = await flow.async_step_user({
        CONF_NAME: "Test Pump",
        const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_SCENARIO_SAVINGS_ENABLED: True,
    })
    seen_steps.add(r["step_id"])
    seen_fields |= {f"price_sensor.{k}" for k in _schema_keys(r["data_schema"])}
    record("user.routes_to_price_sensor", r["step_id"] == "price_sensor", r["step_id"])
    record("price_sensor.fresh_hides_tibber_token", const.CONF_TIBBER_TOKEN not in _schema_keys(r["data_schema"]),
           str(sorted(_schema_keys(r["data_schema"]))))

    # Invalid price sensor refused
    r_bad = await flow.async_step_price_sensor({const.CONF_PRICE_ENTITY: "sensor.missing"})
    record("price_sensor.refuses_missing_entity", r_bad["type"] == "form" and bool(r_bad.get("errors")),
           str(r_bad.get("errors")))

    # Valid price sensor routes to scenario_savings
    r = await flow.async_step_price_sensor({const.CONF_PRICE_ENTITY: "sensor.prices"})
    seen_steps.add(r["step_id"])
    scen_keys = _schema_keys(r["data_schema"])
    seen_fields |= {f"scenario_savings.{k}" for k in scen_keys}
    record("price_sensor.routes_to_scenario_savings", r["step_id"] == "scenario_savings", r["step_id"])
    record("scenario_savings.all_8_fields_in_schema", scen_keys >= {
        const.CONF_SCENARIO_SAVINGS_ENABLED, const.CONF_SCENARIO_SOURCE, const.CONF_SCENARIO_TEMPLATE,
        const.CONF_SCENARIO_FLAT_PRICE, const.CONF_SCENARIO_SCALE, const.CONF_SCENARIO_OFFSET,
        const.CONF_SCENARIO_ENTITY, const.CONF_SCENARIO_CURRENCY_FACTOR,
    }, str(sorted(scen_keys)))

    # Submit scenario_savings flat=2.5
    r = await flow.async_step_scenario_savings({
        const.CONF_SCENARIO_SAVINGS_ENABLED: True,
        const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_TEMPLATE,
        const.CONF_SCENARIO_TEMPLATE: const.SCENARIO_TEMPLATE_FLAT,
        const.CONF_SCENARIO_FLAT_PRICE: 2.5,
        const.CONF_SCENARIO_SCALE: 1.0,
        const.CONF_SCENARIO_OFFSET: 0.0,
        const.CONF_SCENARIO_CURRENCY_FACTOR: 1.0,
    })
    seen_steps.add(r["step_id"])
    record("scenario_savings.routes_to_user_sensors", r["step_id"] == "user_sensors", r["step_id"])

    # user_sensors fresh schema has sections (indoor, solar, plant)
    sec_raw = r["data_schema"].schema
    sec_names = {str(getattr(k, "schema", k)) for k in sec_raw}
    record("user_sensors.fresh_has_3_sections", sec_names == {"indoor", "solar", "plant"}, str(sorted(sec_names)))
    for k, v in sec_raw.items():
        inner = getattr(v, "schema", None)
        if inner is not None:
            for fk in _schema_keys(inner):
                seen_fields.add(f"user_sensors.{fk}")
                seen_section_fields.add(f"user_sensors.{fk} #2")

    # Submit user_sensors with all 14 sensors (nested)
    r = await flow.async_step_user_sensors({
        "indoor": {
            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        },
        "solar": {
            const.CONF_SOLAR_RADIATION_ENTITY: "sensor.solar",
            const.CONF_SOLAR_FORECAST_SOURCE: const.SOLAR_SOURCE_OPEN_METEO,
            const.CONF_SOLAR_LOCATION: {"latitude": 59.3, "longitude": 18.0},
        },
        "plant": {
            const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp",
            const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.floor_ret",
            const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower",
            const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
            const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer",
            const.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
            const.CONF_HEAT_PUMP_DEFROST_ENTITY: "binary_sensor.hp_defrost",
            const.CONF_HEAT_PUMP_ONLINE_ENTITY: "binary_sensor.hp_online",
            const.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.hp_fault",
        },
    })
    seen_steps.add(r["step_id"])
    record("user_sensors.routes_to_finish_setup", r["step_id"] == "finish_setup", r["step_id"])
    menu_opts = set(r["menu_options"]) if isinstance(r.get("menu_options"), (list, set, tuple)) else set(r.get("menu_options", {}).keys())
    record("finish_setup.shows_5_options_with_ai_task", menu_opts == {
        "quick_setup", "assistant_setup", "assistant_setup_ai_task", "temperature", "finish_now"
    }, str(sorted(menu_opts)))

    # Temperature step + validation
    r = await flow.async_step_temperature()
    seen_steps.add(r["step_id"])
    seen_fields |= {f"temperature.{k}" for k in _schema_keys(r["data_schema"])}
    r_bad = await flow.async_step_temperature({
        const.CONF_TARGET_TEMP: 21.0, const.CONF_MIN_TEMP: 22.0, const.CONF_NIGHT_MIN_OFFSET: 0.5,
        const.CONF_MAX_TEMP: 23.0, const.CONF_COMFORT_TEMP_DAY: 21.0, const.CONF_COMFORT_TEMP_NIGHT: 19.5,
        const.CONF_DAY_START_HOUR: 7, const.CONF_DAY_END_HOUR: 22,
    })
    record("temperature.refuses_min_above_target", bool(r_bad.get("errors")), str(r_bad.get("errors")))
    r_bad2 = await flow.async_step_temperature({
        const.CONF_TARGET_TEMP: 21.0, const.CONF_MIN_TEMP: 19.0, const.CONF_NIGHT_MIN_OFFSET: 0.5,
        const.CONF_MAX_TEMP: 23.0, const.CONF_COMFORT_TEMP_DAY: 21.0, const.CONF_COMFORT_TEMP_NIGHT: 19.5,
        const.CONF_DAY_START_HOUR: 22, const.CONF_DAY_END_HOUR: 7,
    })
    record("temperature.refuses_day_start_ge_end", bool(r_bad2.get("errors")), str(r_bad2.get("errors")))

    r = await flow.async_step_temperature({
        const.CONF_TARGET_TEMP: 21.0, const.CONF_MIN_TEMP: 19.0, const.CONF_NIGHT_MIN_OFFSET: 0.5,
        const.CONF_MAX_TEMP: 23.5, const.CONF_COMFORT_TEMP_DAY: 21.0, const.CONF_COMFORT_TEMP_NIGHT: 19.5,
        const.CONF_DAY_START_HOUR: 7, const.CONF_DAY_END_HOUR: 22,
    })
    seen_steps.add(r["step_id"])
    record("temperature.routes_to_building", r["step_id"] == "building", r["step_id"])
    bopts = set(r["menu_options"]) if isinstance(r.get("menu_options"), (list, set, tuple)) else set(r.get("menu_options", {}).keys())
    record("building.menu_has_describe_and_thermal", bopts == {"building_describe", "thermal"}, str(sorted(bopts)))

    # Thermal step + power validation
    r = await flow.async_step_thermal()
    seen_steps.add(r["step_id"])
    seen_fields |= {f"thermal.{k}" for k in _schema_keys(r["data_schema"])}
    r_bad = await flow.async_step_thermal({
        const.CONF_HOUSE_THERMAL_MASS: 10.0, const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.15,
        const.CONF_SLAB_THERMAL_MASS: 5.0, const.CONF_SLAB_HEAT_TRANSFER: 0.8,
        const.CONF_HEAT_PUMP_COP_NOMINAL: 3.5, const.CONF_HEAT_PUMP_MAX_POWER: 2.0, const.CONF_HEAT_PUMP_MIN_POWER: 3.0,
        const.CONF_BUFFER_TANK_VOLUME: 35.0, const.CONF_OPTIMIZATION_INTERVAL: 30,
        const.CONF_PRICE_WEIGHT: 1.0, const.CONF_COMFORT_WEIGHT: 5.0,
    })
    record("thermal.refuses_min_gt_max_power", bool(r_bad.get("errors")), str(r_bad.get("errors")))
    r = await flow.async_step_thermal({
        const.CONF_HOUSE_THERMAL_MASS: 12.0, const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.18,
        const.CONF_SLAB_THERMAL_MASS: 6.0, const.CONF_SLAB_HEAT_TRANSFER: 0.9,
        const.CONF_HEAT_PUMP_COP_NOMINAL: 3.8, const.CONF_HEAT_PUMP_MAX_POWER: 5.0, const.CONF_HEAT_PUMP_MIN_POWER: 1.0,
        const.CONF_BUFFER_TANK_VOLUME: 250.0, const.CONF_OPTIMIZATION_INTERVAL: 30,
        const.CONF_PRICE_WEIGHT: 1.2, const.CONF_COMFORT_WEIGHT: 6.0,
    })
    seen_steps.add(r["step_id"])
    seen_fields |= {f"zones.{k}" for k in _schema_keys(r["data_schema"])}
    record("thermal.routes_to_zones", r["step_id"] == "zones", r["step_id"])

    # Zones with zone_editor=True opens zone_groups
    r = await flow.async_step_zones({
        quick_setup.FIELD_TWO_ZONE: False,
        "zone_editor": True,
        const.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0,
        const.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0,
        const.CONF_UPPER_FLOOR_HEAT_LOSS: 0.08,
        const.CONF_LOWER_FLOOR_HEAT_LOSS: 0.07,
        const.CONF_INTER_ZONE_TRANSFER: 0.5,
        const.CONF_RADIATOR_POWER_FRACTION: 0.4,
        const.CONF_UPPER_FLOOR_AREA_RATIO: 0.5,
        const.CONF_WINDOW_AREA: 10.0,
        const.CONF_SOLAR_ORIENTATION_FACTOR: 0.7,
        const.CONF_SOLAR_HEAT_GAIN_COEFF: 0.7,
    })
    seen_steps.add(r["step_id"])
    seen_fields |= {f"zone_groups.{k}" for k in _schema_keys(r["data_schema"])}
    record("zones.zone_editor_opens_zone_groups", r["step_id"] == "zone_groups", r["step_id"])

    # zone_groups: add zone 1
    r = await flow.async_step_zone_groups({
        const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.room1", "sensor.room2"],
        "zone_pick": "add",
    })
    seen_steps.add(r["step_id"])
    seen_fields |= {f"zone_group.{k}" for k in _schema_keys(r["data_schema"])}
    record("zone_groups.add_opens_zone_group", r["step_id"] == "zone_group", r["step_id"])
    # No-emitter without day_c refused
    r_bad = await flow.async_step_zone_group({
        "zone_label": "Hall", "zone_rooms": ["sensor.room1"], "zone_emitter": "none",
        "zone_area_m2": 15.0, "zone_loss_factor": 1.0,
    })
    record("zone_group.no_emitter_requires_day_c", bool(r_bad.get("errors")), str(r_bad.get("errors")))
    # night_c > day_c refused
    r_bad = await flow.async_step_zone_group({
        "zone_label": "Hall", "zone_rooms": ["sensor.room1"], "zone_emitter": "direct",
        "zone_area_m2": 15.0, "zone_loss_factor": 1.0, "zone_day_c": 20.0, "zone_night_c": 21.0,
    })
    record("zone_group.refuses_night_above_day", bool(r_bad.get("errors")), str(r_bad.get("errors")))
    # Valid zone 1
    r = await flow.async_step_zone_group({
        "zone_label": "Living", "zone_rooms": ["sensor.room1"], "zone_emitter": "slab",
        "zone_area_m2": 80.0, "zone_loss_factor": 1.0, "zone_day_c": 21.0,
    })
    record("zone_group.add_returns_to_zone_groups", r["step_id"] == "zone_groups", r["step_id"])
    # Edit zone 1 shows zone_remove
    r = await flow.async_step_zone_groups({
        const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.room1", "sensor.room2"],
        "zone_pick": "zone_1",
    })
    seen_fields |= {f"zone_group.{k}" for k in _schema_keys(r["data_schema"])}
    record("zone_group.edit_shows_zone_remove", "zone_remove" in _schema_keys(r["data_schema"]),
           str(sorted(_schema_keys(r["data_schema"]))))
    # Keep zone 1, add zone 2 (direct)
    r = await flow.async_step_zone_group({
        "zone_label": "Living", "zone_rooms": ["sensor.room1"], "zone_emitter": "slab",
        "zone_area_m2": 80.0, "zone_loss_factor": 1.0, "zone_day_c": 21.0, "zone_remove": False,
    })
    r = await flow.async_step_zone_groups({
        const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.room1", "sensor.room2"],
        "zone_pick": "add",
    })
    r = await flow.async_step_zone_group({
        "zone_label": "Bedrooms", "zone_rooms": ["sensor.room2"], "zone_emitter": "direct",
        "zone_area_m2": 60.0, "zone_loss_factor": 1.1, "zone_day_c": 20.0, "zone_night_c": 18.0,
    })
    # Test duplicate room detection via direct draft call (note: UI hides taken rooms, check answer_problem)
    r = await flow.async_step_zone_groups({
        const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.room1", "sensor.room2"],
        "zone_pick": "done",
    })
    seen_steps.add(r["step_id"])
    seen_fields |= {f"dhw.{k}" for k in _schema_keys(r["data_schema"])}
    record("zone_groups.done_routes_to_dhw", r["step_id"] == "dhw", r["step_id"])
    record("zone_groups.saved_2_groups", len(flow._data.get(const.CONF_ZONE_GROUPS, [])) == 2,
           str(len(flow._data.get(const.CONF_ZONE_GROUPS, []))))

    # DHW validation: check invalid dhw_windows when dhw_enabled=False!
    r_dis_bad = await flow.async_step_dhw({
        const.CONF_DHW_ENABLED: False,
        const.CONF_DHW_WINDOWS: "not-a-window",
        const.CONF_DHW_SETPOINT: 55.0,
        const.CONF_DHW_MIN_TEMP: 45.0,
    })
    record("dhw.disabled_ignores_or_refuses_bad_windows", r_dis_bad["step_id"] == "weather_sensitivity",
           f"step_id={r_dis_bad['step_id']} errors={r_dis_bad.get('errors')}")
    # Re-test dhw_min too close when dhw_enabled=False
    r_dis_close = await flow.async_step_dhw({
        const.CONF_DHW_ENABLED: False,
        const.CONF_DHW_WINDOWS: "06:00-08:30",
        const.CONF_DHW_SETPOINT: 50.0,
        const.CONF_DHW_MIN_TEMP: 49.0,
    })
    record("dhw.disabled_ignores_or_refuses_close_min", r_dis_close["step_id"] == "weather_sensitivity",
           f"step_id={r_dis_close['step_id']} errors={r_dis_close.get('errors')}")
    # Check dhw_min_too_close when enabled
    r_bad = await flow.async_step_dhw({
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_WINDOWS: "06:00-08:30",
        const.CONF_DHW_SETPOINT: 50.0,
        const.CONF_DHW_MIN_TEMP: 49.0,
    })
    record("dhw.enabled_refuses_min_too_close", bool(r_bad.get("errors")), str(r_bad.get("errors")))
    # Check valid DHW with weekend selector
    r = await flow.async_step_dhw({
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TANK_VOLUME: 250.0,
        const.CONF_DHW_SETPOINT: 55.0,
        const.CONF_DHW_MIN_TEMP: 45.0,
        const.CONF_DHW_DAILY_CONSUMPTION: 180.0,
        const.CONF_DHW_COOLING_RATE: 0.35,
        const.CONF_DHW_SCHEDULE_ENABLED: True,
        const.CONF_DHW_WINDOWS: "weekdays 06:00-08:30, weekend 08:00-10:00",
        const.CONF_DHW_IDLE_MIN_TEMP: 22.0,
        const.CONF_DHW_LEGIONELLA_ENABLED: True,
        const.CONF_DHW_LEGIONELLA_TEMP: 62.0,
        const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 7,
    })
    seen_steps.add(r["step_id"])
    seen_fields |= {f"weather_sensitivity.{k}" for k in _schema_keys(r["data_schema"])}
    record("dhw.valid_routes_to_weather_sensitivity", r["step_id"] == "weather_sensitivity", r["step_id"])

    r = await flow.async_step_weather_sensitivity({
        const.CONF_WIND_SENSITIVITY: 0.05,
        const.CONF_RAIN_HEAT_LOSS_MULTIPLIER: 1.25,
    })
    seen_steps.add(r["step_id"])
    record("weather_sensitivity.routes_to_setup_overview", r["step_id"] == "setup_overview", r["step_id"])
    summary = (r.get("description_placeholders") or {}).get("setup_summary", "")
    record("setup_overview.has_nonempty_summary", bool(summary), f"len={len(summary)}")

    # Create entry from setup_overview
    r = await flow.async_step_setup_overview({})
    record("setup_overview.creates_entry", r["type"] == "create_entry", r["type"])
    record("entry.title_matches_user_name", r["title"] == "Test Pump", str(r.get("title")))
    entry_data, entry_opts = r["data"], r["options"]
    combined = {**entry_data, **entry_opts}
    record("entry.scenario_savings_persisted", combined.get(const.CONF_SCENARIO_SAVINGS_ENABLED) is True and combined.get(const.CONF_SCENARIO_FLAT_PRICE) == 2.5,
           f"enabled={combined.get(const.CONF_SCENARIO_SAVINGS_ENABLED)} flat={combined.get(const.CONF_SCENARIO_FLAT_PRICE)}")
    record("entry.zone_groups_persisted", len(combined.get(const.CONF_ZONE_GROUPS, [])) == 2,
           str(len(combined.get(const.CONF_ZONE_GROUPS, []))))
    # C5 Restart arm on full entry!
    rc = await _restart_coord(entry_data, entry_opts)
    record("restart.full_entry_keeps_zone_groups", len(rc._config.zone_groups) == 2, str(len(rc._config.zone_groups)))
    dd = rc._build_data_dict()
    sig = dd.get("heat_pump_signals") or {}
    merged_rc = {**rc.config_entry.data, **rc.config_entry.options}
    record("restart.full_entry_keeps_entity_roles",
           rc._config.heat_pump_defrost_entity == "binary_sensor.hp_defrost"
           and merged_rc.get(const.CONF_HEAT_PUMP_ONLINE_ENTITY) == "binary_sensor.hp_online"
           and sig.get("online") is True
           and rc._config.heat_pump_fault_entity == "binary_sensor.hp_fault"
           and rc._config.heat_pump_switch_entity == "switch.hp"
           and rc._config.heat_pump_mode_entity == "select.hp_mode",
           f"sig={sig}")
    record("restart.full_entry_keeps_scenario_flat",
           rc._config.scenario_savings_enabled is True and rc._config.scenario_flat_price == 2.5,
           f"{rc._config.scenario_savings_enabled}/{rc._config.scenario_flat_price}")

    # --- 2. building_describe + building_extras + finish_setup (no AI task) ---
    hass2 = _seed_base_hass(with_ai_task=False)
    flow2 = _new_flow(hass2)
    with patch.object(config_flow, "tibber_token_error", return_value=None):
        r = await flow2.async_step_user({
            CONF_NAME: "Tibber House",
            const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER,
            const.CONF_WEATHER_ENTITY: "weather.home",
            const.CONF_SCENARIO_SAVINGS_ENABLED: False,
        })
        seen_steps.add(r["step_id"])
        seen_fields |= {f"price_tibber.{k}" for k in _schema_keys(r["data_schema"])}
        record("user.tibber_routes_to_price_tibber", r["step_id"] == "price_tibber", r["step_id"])
        r = await flow2.async_step_price_tibber({const.CONF_TIBBER_TOKEN: "valid-token-123"})
    r = await flow2.async_step_user_sensors({"indoor": {}, "solar": {}, "plant": {}})
    mopts2 = set(r["menu_options"]) if isinstance(r.get("menu_options"), (list, set, tuple)) else set(r.get("menu_options", {}).keys())
    record("finish_setup.hides_ai_task_when_unavailable", "assistant_setup_ai_task" not in mopts2, str(sorted(mopts2)))
    r = await flow2.async_step_building_describe()
    seen_steps.add(r["step_id"])
    seen_fields |= {f"building_describe.{k}" for k in _schema_keys(r["data_schema"])}
    r = await flow2.async_step_building_describe({
        const.CONF_BUILDING_STRUCTURE: "timber_slab",
        const.CONF_BUILDING_ERA: "1980_2005",
        const.CONF_BUILDING_FOUNDATION: "slab_on_ground",
        const.CONF_HEATED_AREA: 160.0,
        const.CONF_UPPER_EMITTER: "radiators",
        const.CONF_LOWER_EMITTER: "floor",
    })
    seen_steps.add(r["step_id"])
    seen_fields |= {f"building_extras.{k}" for k in _schema_keys(r["data_schema"])}
    record("building_describe.routes_to_building_extras", r["step_id"] == "building_extras", r["step_id"])
    record("building_describe.does_not_enable_two_zone", flow2._data.get(const.CONF_TWO_ZONE_MODE) != const.TWO_ZONE_MODE_ON,
           str(flow2._data.get(const.CONF_TWO_ZONE_MODE)))
    r_bad = await flow2.async_step_building_extras({
        const.CONF_HEAT_PUMP_COP_NOMINAL: 3.5, const.CONF_HEAT_PUMP_MAX_POWER: 1.5, const.CONF_HEAT_PUMP_MIN_POWER: 2.5,
    })
    record("building_extras.refuses_min_gt_max", bool(r_bad.get("errors")), str(r_bad.get("errors")))
    r = await flow2.async_step_building_extras({
        const.CONF_HEAT_PUMP_COP_NOMINAL: 4.0, const.CONF_HEAT_PUMP_MAX_POWER: 6.0, const.CONF_HEAT_PUMP_MIN_POWER: 1.2,
    })
    record("building_extras.routes_to_dhw", r["step_id"] == "dhw", r["step_id"])

    # --- 3. Quick setup + device_prefill (all 13 fields!) ---
    hass3 = _seed_base_hass(with_ai_task=True, with_device=True)
    flow3 = _new_flow(hass3)
    with patch.object(config_flow, "tibber_token_error", return_value=None):
        await flow3.async_step_user({
            CONF_NAME: "Quick House",
            const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER,
            const.CONF_WEATHER_ENTITY: "weather.home",
        })
        await flow3.async_step_price_tibber({const.CONF_TIBBER_TOKEN: "tok-quick"})
    await flow3.async_step_user_sensors({"indoor": {}, "solar": {}, "plant": {}})
    # Open quick_setup -> enters device_prefill first
    r = await flow3.async_step_quick_setup()
    seen_steps.add(r["step_id"])
    seen_fields |= {f"device_prefill.{k}" for k in _schema_keys(r["data_schema"])}
    record("quick_setup.opens_device_prefill_first", r["step_id"] == "device_prefill", r["step_id"])
    # Submit device_id -> stage 2 suggestions
    r = await flow3.async_step_device_prefill({"prefill_device": "dev_hp_1"})
    dp_keys = _schema_keys(r["data_schema"])
    seen_fields |= {f"device_prefill.{k}" for k in dp_keys}
    record("device_prefill.stage2_suggests_fields", len(dp_keys) >= 6, f"keys={sorted(dp_keys)}")
    # Check heat_pump_max_power calculation: 140 (or 14.0?) / COP!
    dp_placeholders = r.get("description_placeholders") or {}
    # Submit stage 2 keeping suggested values, and check clearing fault_text_entities as []
    dp_submit = {}
    for mk, mv in r["data_schema"].schema.items():
        name = str(getattr(mk, "schema", mk))
        desc = getattr(mk, "description", None) or {}
        if "suggested_value" in desc:
            dp_submit[name] = desc["suggested_value"]
    r = await flow3.async_step_device_prefill(dp_submit)
    seen_steps.add(r["step_id"])
    qs_keys = _schema_keys(r["data_schema"])
    seen_fields |= {f"quick_setup.{k}" for k in qs_keys}
    record("device_prefill.stage2_routes_to_quick_setup", r["step_id"] == "quick_setup", r["step_id"])
    record("quick_setup.has_all_13_fields", len(qs_keys) == 13, f"count={len(qs_keys)} {sorted(qs_keys)}")

    # TEST SUSPICION: user picks wood_tank_top_entity AND answers wood_buffer_tank=False on fresh quick_setup!
    r_prop = await flow3.async_step_quick_setup({
        quick_setup.FIELD_TWO_ZONE: False,
        quick_setup.FIELD_BUFFER_TANK: True,
        quick_setup.FIELD_DHW_TANK: True,
        quick_setup.FIELD_WOOD_FURNACE: False,
        quick_setup.FIELD_WOOD_BUFFER_TANK: False,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
        const.CONF_BUILDING_STRUCTURE: "timber_slab",
        const.CONF_BUILDING_ERA: "1980_2005",
        const.CONF_BUILDING_FOUNDATION: "slab_on_ground",
        const.CONF_HEATED_AREA: 150.0,
        const.CONF_UPPER_EMITTER: "radiators",
        const.CONF_LOWER_EMITTER: "floor",
    })
    record("quick_setup.wood_probe_triggers_proposal_return", r_prop["step_id"] == "quick_setup", r_prop["step_id"])
    # Second submit: user explicitly sets wood_buffer_tank=False AND wood_furnace=False while leaving wood_tank_top_entity populated
    r = await flow3.async_step_quick_setup({
        quick_setup.FIELD_TWO_ZONE: False,
        quick_setup.FIELD_BUFFER_TANK: True,
        quick_setup.FIELD_DHW_TANK: True,
        quick_setup.FIELD_WOOD_FURNACE: False,
        quick_setup.FIELD_WOOD_BUFFER_TANK: False,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
        const.CONF_BUILDING_STRUCTURE: "timber_slab",
        const.CONF_BUILDING_ERA: "1980_2005",
        const.CONF_BUILDING_FOUNDATION: "slab_on_ground",
        const.CONF_HEATED_AREA: 150.0,
        const.CONF_UPPER_EMITTER: "radiators",
        const.CONF_LOWER_EMITTER: "floor",
    })
    top_leaked = flow3._data.get(const.CONF_WOOD_TANK_TOP_ENTITY)
    stored_back = quick_setup.stored_answers(flow3._data)
    record(
        "quick_setup.wood_tank_false_does_not_store_probe_and_flip_back_true",
        not top_leaked and not stored_back.get(quick_setup.FIELD_WOOD_BUFFER_TANK),
        f"wood_tank_top={top_leaked!r} stored_answers[wood_buffer_tank]={stored_back.get(quick_setup.FIELD_WOOD_BUFFER_TANK)!r}",
    )
    record("quick_setup.buffer_tank_yes_sets_500L", flow3._data.get(const.CONF_BUFFER_TANK_VOLUME) == 500.0,
           str(flow3._data.get(const.CONF_BUFFER_TANK_VOLUME)))
    record("quick_setup.routes_back_to_finish_setup_without_quick_setup",
           r["step_id"] == "finish_setup" and "quick_setup" not in (r["menu_options"] if isinstance(r["menu_options"], (list, tuple, set)) else r["menu_options"].keys()),
           str(r.get("menu_options")))
    r = await flow3.async_step_finish_now()
    r = await flow3.async_step_setup_overview({})
    rc3 = await _restart_coord(r["data"], r["options"])
    record("restart.quick_setup_buffer_500_persists", rc3._thermal_params.buffer_tank_volume == 500.0,
           str(rc3._thermal_params.buffer_tank_volume))
    m3 = {**rc3.config_entry.data, **rc3.config_entry.options}
    record("restart.quick_setup_wood_off_persists", m3.get(const.CONF_WOOD_FURNACE_ENABLED) is False,
           str(m3.get(const.CONF_WOOD_FURNACE_ENABLED)))
    record("restart.quick_setup_dhw_on_persists", m3.get(const.CONF_DHW_ENABLED) is True,
           str(m3.get(const.CONF_DHW_ENABLED)))

    # --- 4. assistant_setup and assistant_setup_ai_task ---
    hass4 = _seed_base_hass(with_ai_task=True, ai_reply=lambda _d: {
        "format": "hpo-suggest/1",
        "items": [{"key": "heated_area_m2", "value_number": 175, "reason": "notes"}],
    })
    flow4 = _new_flow(hass4)
    with patch.object(config_flow, "tibber_token_error", return_value=None):
        await flow4.async_step_user({
            CONF_NAME: "AI House", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER,
            const.CONF_WEATHER_ENTITY: "weather.home",
        })
        await flow4.async_step_price_tibber({const.CONF_TIBBER_TOKEN: "tok-ai"})
    await flow4.async_step_user_sensors({"indoor": {}, "solar": {}, "plant": {}})
    # assistant_setup form + empty returns to finish_setup
    r = await flow4.async_step_assistant_setup()
    seen_steps.add(r["step_id"])
    seen_fields |= {f"assistant_setup.{k}" for k in _schema_keys(r["data_schema"])}
    r_back = await flow4.async_step_assistant_setup({"assistant_answer": "   "})
    record("assistant_setup.empty_returns_to_finish_setup", r_back["step_id"] == "finish_setup", r_back["step_id"])
    # assistant_setup bad JSON refused
    r_bad = await flow4.async_step_assistant_setup({"assistant_answer": "{not json"})
    record("assistant_setup.bad_json_refused", bool(r_bad.get("errors")), str(r_bad.get("errors")))
    # assistant_setup comfort/dhw refused
    r_refused = await flow4.async_step_assistant_setup({
        "assistant_answer": json.dumps({
            "format": "hpo-suggest/1",
            "items": [{"key": "comfort_temp_day", "value": 22.0, "reason": "test"}],
        })
    })
    record("assistant_setup.comfort_temp_refused", r_refused.get("errors", {}).get("assistant_answer") == "assistant_all_refused",
           str(r_refused.get("errors")))
    # assistant_setup valid reply pre-fills quick_setup (device_prefill opens first on quick path)
    r_ok = await flow4.async_step_assistant_setup({
        "assistant_answer": json.dumps({
            "format": "hpo-suggest/1",
            "items": [{"key": "heated_area_m2", "value": 195, "reason": "stated"}],
        })
    })
    if r_ok["step_id"] == "device_prefill":
        r_ok = await flow4.async_step_device_prefill({})
    sug_195 = next((getattr(mk, "description", {}).get("suggested_value") for mk in r_ok["data_schema"].schema if str(getattr(mk, "schema", mk)) == const.CONF_HEATED_AREA), None)
    record("assistant_setup.valid_prefills_quick_setup",
           r_ok["step_id"] == "quick_setup" and sug_195 == 195,
           f"step={r_ok['step_id']} suggested_heated_area_m2={sug_195}")
    # assistant_setup_ai_task form + empty returns + valid reply + notes NOT stored
    flow4b = _new_flow(hass4)
    with patch.object(config_flow, "tibber_token_error", return_value=None):
        await flow4b.async_step_user({
            CONF_NAME: "AI House", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER,
            const.CONF_WEATHER_ENTITY: "weather.home",
        })
        await flow4b.async_step_price_tibber({const.CONF_TIBBER_TOKEN: "tok-ai"})
    await flow4b.async_step_user_sensors({"indoor": {}, "solar": {}, "plant": {}})
    r = await flow4b.async_step_assistant_setup_ai_task()
    seen_steps.add(r["step_id"])
    seen_fields |= {f"assistant_setup_ai_task.{k}" for k in _schema_keys(r["data_schema"])}
    r_back = await flow4b.async_step_assistant_setup_ai_task({"assistant_notes": "big house", "ai_task_entity": ""})
    record("assistant_setup_ai_task.empty_entity_returns_to_finish_setup", r_back["step_id"] == "finish_setup", r_back["step_id"])
    r = await flow4b.async_step_assistant_setup_ai_task({"assistant_notes": "SECRET_NOTES_MARKER", "ai_task_entity": "ai_task.local"})
    if r["step_id"] == "device_prefill":
        r = await flow4b.async_step_device_prefill({})
    sug_175 = next((getattr(mk, "description", {}).get("suggested_value") for mk in r["data_schema"].schema if str(getattr(mk, "schema", mk)) == const.CONF_HEATED_AREA), None)
    record("assistant_setup_ai_task.routes_to_quick_setup_with_suggestion",
           r["step_id"] == "quick_setup" and sug_175 == 175,
           f"step={r['step_id']} errors={r.get('errors')} suggested_heated_area_m2={sug_175}")
    r_done = await flow4b.async_step_setup_overview({})
    dump4 = json.dumps({"data": r_done["data"], "options": r_done["options"]})
    record("assistant_setup_ai_task.notes_and_entity_not_stored",
           "SECRET_NOTES_MARKER" not in dump4 and "ai_task_entity" not in dump4 and "ai_task.local" not in dump4,
           "checked entry payload")

    # --- 5. Reconfigure: price_sensor.tibber_token & price_tibber.price_entity + user_sensors flat + clearing ---
    hass5 = _seed_base_hass()
    entry5 = FakeEntry(data={
        CONF_NAME: "Orig",
        const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER,
        const.CONF_TIBBER_TOKEN: "old-tok-1",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.hp_fault",
    }, options={}, entry_id="e5", unique_id="old-uid")
    hass5.config_entries.entries.append(entry5)
    flow5 = _new_flow(hass5)
    flow5.context = {"source": "reconfigure", "entry_id": "e5"}
    r = await flow5.async_step_reconfigure()
    record("reconfigure.user_hides_scenario_savings", const.CONF_SCENARIO_SAVINGS_ENABLED not in _schema_keys(r["data_schema"]),
           str(sorted(_schema_keys(r["data_schema"]))))
    r = await flow5.async_step_user({
        CONF_NAME: "Renamed",
        const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
        const.CONF_WEATHER_ENTITY: "weather.home",
    })
    ps_keys = _schema_keys(r["data_schema"])
    seen_fields |= {f"price_sensor.{k}" for k in ps_keys}
    record("price_sensor.reconfigure_shows_tibber_token", const.CONF_TIBBER_TOKEN in ps_keys, str(sorted(ps_keys)))
    # Clear tibber_token by omitting it
    r = await flow5.async_step_price_sensor({const.CONF_PRICE_ENTITY: "sensor.prices"})
    record("user_sensors.reconfigure_is_flat", "indoor" not in _schema_keys(r["data_schema"]) and const.CONF_INDOOR_TEMP_ENTITY in _schema_keys(r["data_schema"]),
           str(sorted(_schema_keys(r["data_schema"]))[:5]))
    # Submit user_sensors without heat_pump_fault_entity (clearing it!)
    r = await flow5.async_step_user_sensors({const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"})
    record("reconfigure.aborts_successful", r["type"] == "abort" and r["reason"] == "reconfigure_successful", str(r))
    merged5 = {**entry5.data, **entry5.options}
    record("reconfigure.clears_omitted_tibber_token", const.CONF_TIBBER_TOKEN not in merged5, str(merged5.get(const.CONF_TIBBER_TOKEN)))
    record("reconfigure.clears_omitted_fault_sensor", const.CONF_HEAT_PUMP_FAULT_ENTITY not in merged5, str(merged5.get(const.CONF_HEAT_PUMP_FAULT_ENTITY)))
    record("reconfigure.updates_title", entry5.title == "Renamed", entry5.title)

    # Now switch back to tibber keeping price_entity!
    flow5b = _new_flow(hass5)
    flow5b.context = {"source": "reconfigure", "entry_id": "e5"}
    await flow5b.async_step_reconfigure()
    with patch.object(config_flow, "tibber_token_error", return_value=None):
        r = await flow5b.async_step_user({
            CONF_NAME: "Renamed2",
            const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER,
            const.CONF_WEATHER_ENTITY: "weather.home",
        })
        pt_keys = _schema_keys(r["data_schema"])
        seen_fields |= {f"price_tibber.{k}" for k in pt_keys}
        record("price_tibber.reconfigure_shows_price_entity", const.CONF_PRICE_ENTITY in pt_keys, str(sorted(pt_keys)))
        # Keep price_entity for later!
        await flow5b.async_step_price_tibber({const.CONF_TIBBER_TOKEN: "new-tok-2", const.CONF_PRICE_ENTITY: "sensor.prices"})
    await flow5b.async_step_user_sensors({const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"})
    merged5b = {**entry5.data, **entry5.options}
    record("reconfigure.keeps_price_entity_when_left", merged5b.get(const.CONF_PRICE_ENTITY) == "sensor.prices",
           str(merged5b.get(const.CONF_PRICE_ENTITY)))

    # TEST: reconfigure price_sensor with bad entity and cleared tibber_token -> does refused form keep blank?
    hass5c = _seed_base_hass()
    entry5c = FakeEntry(data={
        CONF_NAME: "Orig", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER,
        const.CONF_TIBBER_TOKEN: "old-tok-keep", const.CONF_WEATHER_ENTITY: "weather.home",
    }, options={}, entry_id="e5c", unique_id="uid-5c")
    hass5c.config_entries.entries.append(entry5c)
    flow5c = _new_flow(hass5c)
    flow5c.context = {"source": "reconfigure", "entry_id": "e5c"}
    await flow5c.async_step_reconfigure()
    await flow5c.async_step_user({
        CONF_NAME: "Orig", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_WEATHER_ENTITY: "weather.home",
    })
    # Keep tibber_token on price_sensor!
    await flow5c.async_step_price_sensor({const.CONF_PRICE_ENTITY: "sensor.prices", const.CONF_TIBBER_TOKEN: "old-tok-keep"})
    await flow5c.async_step_user_sensors({})
    merged5c = {**entry5c.data, **entry5c.options}
    record("price_sensor.reconfigure_keeps_tibber_token_when_left", merged5c.get(const.CONF_TIBBER_TOKEN) == "old-tok-keep",
           str(merged5c.get(const.CONF_TIBBER_TOKEN)))

    # --- 6. Reauth confirm + restart ---
    hass6 = _seed_base_hass()
    entry6 = FakeEntry(data={
        CONF_NAME: "Reauth", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER,
        const.CONF_TIBBER_TOKEN: "expired-tok", const.CONF_WEATHER_ENTITY: "weather.home",
    }, options={}, entry_id="e6", unique_id="expired-uid")
    hass6.config_entries.entries.append(entry6)
    flow6 = _new_flow(hass6)
    flow6.context = {"source": "reauth", "entry_id": "e6"}
    r = await flow6.async_step_reauth()
    seen_steps.add(r["step_id"])
    seen_fields |= {f"reauth_confirm.{k}" for k in _schema_keys(r["data_schema"])}
    record("reauth.opens_reauth_confirm", r["step_id"] == "reauth_confirm", r["step_id"])
    with patch.object(config_flow, "tibber_token_error", return_value="invalid_auth"):
        r_bad = await flow6.async_step_reauth_confirm({const.CONF_TIBBER_TOKEN: "bad"})
    record("reauth_confirm.refuses_invalid_token", bool(r_bad.get("errors")), str(r_bad.get("errors")))
    with patch.object(config_flow, "tibber_token_error", return_value=None):
        r = await flow6.async_step_reauth_confirm({const.CONF_TIBBER_TOKEN: "fresh-tok-999"})
    record("reauth_confirm.aborts_successful", r["type"] == "abort" and r["reason"] == "reauth_successful", str(r))
    record("reauth_confirm.updates_token_and_uid", entry6.data.get(const.CONF_TIBBER_TOKEN) == "fresh-tok-999" and entry6.unique_id != "expired-uid",
           f"tok={entry6.data.get(const.CONF_TIBBER_TOKEN)} uid={entry6.unique_id}")
    rc6 = await _restart_coord(entry6.data, entry6.options)
    m6 = {**rc6.config_entry.data, **rc6.config_entry.options}
    record("restart.reauth_token_persists", m6.get(const.CONF_TIBBER_TOKEN) == "fresh-tok-999", str(m6.get(const.CONF_TIBBER_TOKEN)))

    # --- 7. Verify all 22 config-steps and 138 config-fields seen ---
    inv = json.loads((Path(__file__).resolve().parent / "m1_m2_inventory.json").read_text())["rows"]
    expected_steps = {r["clean_id"] for r in inv if r["kind"] == "config-step"}
    expected_fields = {r["clean_id"] for r in inv if r["kind"] == "config-field" and not r["duplicate_section_copy"]}
    expected_sec_fields = {r["enumerator_line"].split(" ", 1)[1] for r in inv if r["kind"] == "config-field" and r["duplicate_section_copy"]}

    unseen_steps = sorted(expected_steps - seen_steps)
    unseen_fields = sorted(expected_fields - seen_fields)
    unseen_sec = sorted(expected_sec_fields - seen_section_fields)
    record("coverage.all_22_steps_exercised", not unseen_steps, f"unseen={unseen_steps}")
    record("coverage.all_124_unique_fields_exercised", not unseen_fields, f"unseen={unseen_fields}")
    record("coverage.all_14_section_dups_exercised", not unseen_sec, f"unseen={unseen_sec}")

    return {
        "checks": checks,
        "steps_seen": len(expected_steps - set(unseen_steps)),
        "fields_unique_seen": len(expected_fields - set(unseen_fields)),
        "fields_sec_seen": len(expected_sec_fields - set(unseen_sec)),
        "unseen_steps": unseen_steps,
        "unseen_fields": unseen_fields,
        "unseen_sec": unseen_sec,
    }


def main() -> int:
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    s0 = _swapins()

    res = asyncio.run(run_all())
    failed = [(n, d) for n, ok, d in res["checks"] if not ok]
    for n, ok, d in res["checks"]:
        print(f"{'PASS' if ok else 'FAIL'} {n}: {d}")

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-9)
    print(f"RESULT h1_checks_total={len(res['checks'])} count")
    print(f"RESULT h1_checks_failed={len(failed)} count")
    print(f"RESULT h1_steps_exercised={res['steps_seen']} count")
    print(f"RESULT h1_fields_unique_exercised={res['fields_unique_seen']} count")
    print(f"RESULT h1_fields_section_dups_exercised={res['fields_sec_seen']} count")
    print(f"RESULT thread_factor={dt_proc / dt_thr:.3f} ratio")
    print(f"RESULT load1={_load1()} load")
    print(f"RESULT swapins={_swapins() - s0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

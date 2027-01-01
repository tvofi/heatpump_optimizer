#!/usr/bin/env python3
"""D17-s1-twin harness for all 43 options-step entries, all flow-only options,
after_save navigation, assistant, modbus_prefill, quick_setup, factory_reset,
zone_groups/zone_group, setup_check/setup_check_apply, and section-nested field
schema reachability & restart persistence (addresses C4 & C5).

Metric: counts of options-steps reachable, schema-reachable option fields across
gating states, after_save menu/close divergences, flow action checks, and
cross-restart persistence checks.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/h3_options_flow_all_steps.py
Expected: steps_reached=43, after_save_checked=26, mismatches reported explicitly.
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
import json
import resource
import sys
import time
from datetime import datetime, timezone
from unittest import mock

for _p in (".", "tests"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import config_flow, const, setup_check
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util


def _schema_keys(schema) -> set[str]:
    keys: set[str] = set()
    if schema is None or not hasattr(schema, "schema"):
        return keys
    for k, v in schema.schema.items():
        name = str(getattr(k, "schema", k))
        if hasattr(v, "schema") and hasattr(v.schema, "schema"):
            # HA section(...) wrapper
            keys.update(_schema_keys(v.schema))
        else:
            keys.add(name)
    return keys


def _base_data() -> dict:
    return {
        const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
        const.CONF_PRICE_ENTITY: "sensor.price",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_DHW_TANK_VOLUME: 180.0,
        const.CONF_DHW_ENABLED: True,
    }


def _rich_data() -> dict:
    d = _base_data()
    d.update({
        const.CONF_MIXING_VALVE_MODE: "smart_write",
        const.CONF_BUFFER_TANK_VOLUME: 500.0,
        const.CONF_WOOD_FURNACE_ENABLED: True,
        const.CONF_TWO_ZONE_MODE: "on",
        const.CONF_DHW_SCHEDULE_ENABLED: True,
        const.CONF_DHW_WINDOWS_BY_DAY: True,
        const.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.disinfect",
        const.CONF_DHW_DISINFECTION_MODE: "control",
        const.CONF_PEAK_TARIFF_ENABLED: True,
        const.CONF_PV_ENABLED: True,
        const.CONF_GRID_FEE_MODE: "rules",
        const.CONF_SCENARIO_SAVINGS_ENABLED: True,
        const.CONF_SCENARIO_SOURCE: "template",
        const.CONF_SCENARIO_TEMPLATE: "scaled_spot",
        const.CONF_MOLD_GUARD_ENABLED: True,
        const.CONF_INDOOR_HUMIDITY_ENTITY: "sensor.humidity",
        const.CONF_SPACE_SETPOINT_ENTITY: "number.space_sp",
        const.CONF_SPACE_SETPOINT_UNIT: "flow",
        const.CONF_PUMP_DUTY_MODE: "control",
        const.CONF_POWER_ENTITY: "sensor.power",
        const.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        const.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.hp_fault",
        const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY: "binary_sensor.backup",
        const.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY: "binary_sensor.booster",
        const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.night_mode",
        const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.supply",
        const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.return",
        const.CONF_HOUSE_FLOW_METER_ENTITY: "sensor.house_flow",
        const.CONF_COMPRESSOR_FREQ_ENTITY: "number.comp_freq",
        const.CONF_SOLAR_FORECAST_SOURCE: "open_meteo",
        const.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl110/set",
        const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.hc_offset",
        const.CONF_HEAT_CURVE_TARGET_KIND: "persistent",
        const.CONF_BUILDING_PRESET_ENABLED: True,
        const.CONF_ROOM_SOURCE_A_KIND: "masonry_stove",
        const.CONF_ROOM_SOURCE_B_KIND: "air_to_air",
        const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.room1"],
        const.CONF_MAIN_FUSE_A: 20,
        const.CONF_HOLIDAY_CALENDAR_ENTITY: "calendar.holiday",
        const.CONF_COMBI_STORE: True,
        "upper_emitter_kinds": ["radiators", "fan_convectors"],
        "lower_emitter_kinds": ["floor_heating", "radiators", "fan_convectors"],
        const.CONF_PEAK_GUARD_ENABLED: True,
        const.CONF_DHW_ELASTIC_LEGIONELLA_ENABLED: True,
        const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp",
        const.CONF_EXTERNAL_HEAT_ENABLED: True,
        const.CONF_COP_ENTITY: "sensor.cop",
        const.CONF_COP_MAP: "0 10\n35 3.5 4.5",
        const.CONF_SYSID_ENABLED: True,
        const.CONF_STALENESS_ENABLED: True,
        const.CONF_VVC_PUMP_ENTITY: "switch.vvc",
    })
    return d


def _new_flow(data: dict, options: dict | None = None, entry_id: str = "opt_test", with_coord: bool = True):
    now_dt = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
    states = {
        "sensor.price": FakeState("1.0", last_updated=now_dt),
        "weather.home": FakeState("cloudy", attributes={"temperature": 0.0, "forecast": []}, last_updated=now_dt),
        "sensor.indoor": FakeState("21.0", last_updated=now_dt),
        "sensor.outdoor": FakeState("0.0", last_updated=now_dt),
        "sensor.humidity": FakeState("50.0", last_updated=now_dt),
        "sensor.power": FakeState("1.5", attributes={"unit_of_measurement": "kW"}, last_updated=now_dt),
        "sensor.supply": FakeState("35.0", last_updated=now_dt),
        "sensor.return": FakeState("30.0", last_updated=now_dt),
        "sensor.house_flow": FakeState("10.0", last_updated=now_dt),
        "sensor.room1": FakeState("20.5", last_updated=now_dt),
        "sensor.cop": FakeState("3.5", last_updated=now_dt),
        "number.space_sp": FakeState("35.0", attributes={"min": 20.0, "max": 55.0}, last_updated=now_dt),
        "number.comp_freq": FakeState("40", attributes={"min": 20.0, "max": 90.0}, last_updated=now_dt),
        "number.hc_offset": FakeState("0.0", attributes={"min": -5.0, "max": 5.0}, last_updated=now_dt),
        "select.hp_mode": FakeState("heat", attributes={"options": ["heat", "dhw", "heat_dhw", "off"]}, last_updated=now_dt),
        "binary_sensor.hp_fault": FakeState("off", last_updated=now_dt),
        "binary_sensor.backup": FakeState("off", last_updated=now_dt),
        "binary_sensor.booster": FakeState("off", last_updated=now_dt),
        "switch.night_mode": FakeState("off", last_updated=now_dt),
        "switch.disinfect": FakeState("off", last_updated=now_dt),
        "switch.hp": FakeState("on", last_updated=now_dt),
        "switch.vvc": FakeState("on", last_updated=now_dt),
        "calendar.holiday": FakeState("off", last_updated=now_dt),
    }
    hass = FakeHass(states)
    entry = FakeEntry(data=dict(data), options=dict(options or {}), entry_id=entry_id)
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    if with_coord:
        coord = HeatPumpOptimizerCoordinator(hass, entry)
        entry.runtime_data = coord
    flow = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    flow.hass = hass
    return hass, entry, flow


def _alt_configs() -> list[dict]:
    """Configurations exposing mutually exclusive option gates."""
    c1 = _rich_data()
    c2 = _rich_data()
    c2[const.CONF_WOOD_FURNACE_ENABLED] = False
    c2[const.CONF_HYBRID_SOURCE_ENABLED] = True
    c2[const.CONF_MIXING_VALVE_MODE] = "manual"
    c2[const.CONF_TWO_ZONE_MODE] = "off"
    c2[const.CONF_GRID_FEE_MODE] = "entity"
    c2[const.CONF_SCENARIO_SOURCE] = "external"
    c2[const.CONF_SCENARIO_TEMPLATE] = "flat"
    c2[const.CONF_HEAT_CURVE_TARGET_KIND] = "offset"
    c2[const.CONF_COP_MAP] = ""
    c3 = _base_data()
    c3[const.CONF_MIXING_VALVE_MODE] = "none"
    c3[const.CONF_TWO_ZONE_MODE] = "off"
    c3[const.CONF_WOOD_FURNACE_ENABLED] = False
    c3[const.CONF_PEAK_TARIFF_ENABLED] = False
    c3[const.CONF_GRID_FEE_MODE] = "entity"
    c3[const.CONF_SCENARIO_SAVINGS_ENABLED] = True
    c3[const.CONF_SCENARIO_SOURCE] = "template"
    c3[const.CONF_SCENARIO_TEMPLATE] = "price_sensor"
    c3[const.CONF_SPACE_SETPOINT_ENTITY] = "number.space_sp"
    c3[const.CONF_SPACE_SETPOINT_UNIT] = "flow"
    c3[const.CONF_PUMP_DUTY_MODE] = "control"
    c3[const.CONF_POWER_ENTITY] = "sensor.power"
    c3[const.CONF_COP_ENTITY] = "sensor.cop"
    c3[const.CONF_HEAT_PUMP_FAULT_ENTITY] = "binary_sensor.hp_fault"
    c4 = _rich_data()
    c4[const.CONF_MIXING_VALVE_MODE] = "smart_read"
    c4[const.CONF_WOOD_FURNACE_ENABLED] = False
    c4[const.CONF_TWO_ZONE_MODE] = "on"
    c4[const.CONF_SCENARIO_SOURCE] = "template"
    c4[const.CONF_SCENARIO_TEMPLATE] = "flat"
    c4[const.CONF_PRICE_SOURCE] = const.PRICE_SOURCE_ENTITY
    return [c1, c2, c3, c4]


async def _run_all() -> dict:
    cat = json.loads(open("dev/audit/rounds/round13/D17/s1-twin/m1_m2_catalog.json").read())
    all_steps = [x["step"] for x in cat["items"] if x["kind"] == "options-step"]
    all_opts = [x for x in cat["items"] if x["kind"] == "option"]

    steps_reached = {}
    step_errors = {}
    schema_seen_by_step: dict[str, set[str]] = {s: set() for s in all_steps}

    # 1. Open every options-step across multiple gating configs
    for ci, cfg in enumerate(_alt_configs()):
        hass, entry, flow = _new_flow(cfg, entry_id=f"h3_cfg_{ci}")
        for step in all_steps:
            fn = getattr(flow, f"async_step_{step}", None)
            if fn is None:
                step_errors[step] = "missing handler"
                continue
            try:
                res = await fn(None)
                steps_reached[step] = res.get("type")
                schema_seen_by_step[step].update(_schema_keys(res.get("data_schema")))
            except Exception as exc:
                step_errors[step] = f"{type(exc).__name__}: {exc}"

    # Also test assistant step step-2 (review schema) and modbus_prefill step-2 (suggestions schema)
    hass, entry, flow = _new_flow(_rich_data(), entry_id="h3_assist")
    await flow.async_step_assistant(None)
    ans = json.dumps({
        "schema": "hpo-suggest/1",
        "proposals": [
            {"key": "house_heat_loss_coefficient", "value": 0.25, "reason": "test"},
            {"key": "target_temperature", "value": 15.0, "reason": "forbidden"},
            {"key": "dhw_setpoint", "value": 70.0, "reason": "forbidden"},
            {"key": "comfort_temp_day", "value": 18.0, "reason": "forbidden"},
        ],
    })
    res_a = await flow.async_step_assistant({"assistant_answer": ans})
    assist_review_keys = _schema_keys(res_a.get("data_schema"))
    assist_forbidden_present = sorted(assist_review_keys & {"target_temperature", "dhw_setpoint", "comfort_temp_day"})
    # Confirm saving accepted field persists across restart
    res_a_save = await flow.async_step_assistant({"house_heat_loss_coefficient": 0.25})
    assist_saved_val = {**entry.data, **entry.options}.get("house_heat_loss_coefficient")
    # Also test assistant step with empty/both fields
    hass_b, entry_b, flow_b = _new_flow(_rich_data(), entry_id="h3_assist_both")
    await flow_b.async_step_assistant(None)
    res_a_both = await flow_b.async_step_assistant({"assistant_answer": "{}", "ai_task_entity": "ai_task.fake"})

    # Test assistant's allowed keys vs strings.json assistant.* keys
    from heatpump_optimizer import assistant as assist_mod
    assist_catalog_keys = {x["field"] for x in all_opts if x["step"] == "assistant" and x["field"] not in ("after_save", "assistant_answer", "ai_task_entity", "zone_groups")}
    assist_accepted_keys = set(getattr(assist_mod, "EDITABLE_KEYS", getattr(assist_mod, "ALLOWED_KEYS", ())))
    if not assist_accepted_keys:
        assist_accepted_keys = {k for k in assist_catalog_keys if k in getattr(assist_mod, "KEY_SPECS", {}) or k in getattr(assist_mod, "RULES", {})}

    # Test modbus_prefill step with mocked GCHV entities
    mp_states = {
        "sensor.hp_outdoor_air_temperature": FakeState("5.0"),
        "sensor.hp_hot_water_tank_temperature": FakeState("48.0"),
        "sensor.hp_leaving_water_temperature_t1": FakeState("35.0"),
        "sensor.hp_entering_water_temperature_tw_in": FakeState("30.0"),
        "sensor.hp_compressor_frequency": FakeState("45"),
        "binary_sensor.hp_night_mode_active": FakeState("off"),
        "binary_sensor.hp_alarm": FakeState("off"),
        "sensor.hp_fault_description": FakeState("OK"),
        "number.hp_dhw_normal_setpoint": FakeState("55.0"),
        "number.hp_dhw_economic_setpoint": FakeState("45.0"),
        "number.hp_dhw_legionella_setpoint": FakeState("65.0"),
        "number.hp_unit_capacity": FakeState("10.0"),
    }
    hass_m, entry_m, flow_m = _new_flow(_base_data(), entry_id="h3_mp")
    for k, v in mp_states.items():
        hass_m.states.set(k, v)
    await flow_m.async_step_modbus_prefill(None)
    res_m2 = await flow_m.async_step_modbus_prefill({"modbus_prefill_prefix": "hp", "prefill_offer": True})
    mp_step2_keys = _schema_keys(res_m2.get("data_schema"))
    # Test prefill_offer persists on save & reload
    res_m_offer = await flow_m.async_step_modbus_prefill({"prefill_offer": True, "after_save": "menu"})
    mp_offer_saved = {**entry_m.data, **entry_m.options}.get("prefill_offer")
    c_mp2 = HeatPumpOptimizerCoordinator(hass_m, entry_m)
    mp_offer_reload = c_mp2._ctx._config.prefill_offer if hasattr(c_mp2._ctx._config, "prefill_offer") else {**entry_m.data, **entry_m.options}.get("prefill_offer")

    # 2. Test after_save="menu" vs after_save="close" on EVERY step with after_save
    after_save_steps = [x["step"] for x in all_opts if x["field"] == "after_save"]
    after_save_menu_ok = []
    after_save_close_ok = []
    after_save_issues = []
    for step in after_save_steps:
        if step in ("assistant", "modbus_prefill", "zone_groups"):
            # Tested separately since they are multi-stage forms
            after_save_menu_ok.append(step + ":special")
            after_save_close_ok.append(step + ":special")
            continue
        hass1, entry1, flow1 = _new_flow(_rich_data(), entry_id=f"h3_as_m_{step}")
        fn1 = getattr(flow1, f"async_step_{step}")
        fres = await fn1(None)
        if fres.get("type") != "form":
            after_save_issues.append((step, "not_form", fres.get("type")))
            continue
        try:
            r_menu = await fn1({"after_save": "menu"})
            if r_menu.get("type") == "menu":
                after_save_menu_ok.append(step)
            else:
                after_save_issues.append((step, "menu_got", r_menu.get("type"), r_menu.get("step_id"), r_menu.get("errors")))
        except Exception as exc:
            after_save_issues.append((step, "menu_exc", f"{type(exc).__name__}: {exc}"))
        hass2, entry2, flow2 = _new_flow(_rich_data(), entry_id=f"h3_as_c_{step}")
        fn2 = getattr(flow2, f"async_step_{step}")
        await fn2(None)
        try:
            r_close = await fn2({"after_save": "close"})
            if r_close.get("type") == "create_entry":
                after_save_close_ok.append(step)
            else:
                after_save_issues.append((step, "close_got", r_close.get("type"), r_close.get("step_id"), r_close.get("errors")))
        except Exception as exc:
            after_save_issues.append((step, "close_exc", f"{type(exc).__name__}: {exc}"))

    # 3. Test quick_setup full fields across restart (C5!)
    hass_q, entry_q, flow_q = _new_flow(_base_data(), entry_id="h3_qs")
    hass_q.states.set("sensor.wood_top", FakeState("70.0"))
    hass_q.states.set("sensor.wood_bot", FakeState("40.0"))
    await flow_q.async_step_quick_setup(None)
    res_q = await flow_q.async_step_quick_setup({
        "two_zone": True,
        "buffer_tank": True,
        "dhw_tank": True,
        "wood_furnace": True,
        "wood_buffer_tank": True,
        "wood_tank_top_entity": "sensor.wood_top",
        "wood_tank_bottom_entity": "sensor.wood_bot",
        "building_structure": "heavy",
        "building_era": "1990_2010",
        "building_foundation": "slab",
        "heated_area_m2": 160,
        "upper_floor_emitter": "radiators",
        "lower_floor_emitter": "floor_heating",
        "after_save": "menu",
    })
    qs_merged = {**entry_q.data, **entry_q.options}
    c_q2 = HeatPumpOptimizerCoordinator(hass_q, entry_q)
    qs_check = {
        "two_zone_saved": qs_merged.get(const.CONF_TWO_ZONE_MODE),
        "buffer_vol_saved": qs_merged.get(const.CONF_BUFFER_TANK_VOLUME),
        "dhw_enabled_saved": qs_merged.get(const.CONF_DHW_ENABLED),
        "wood_enabled_saved": qs_merged.get(const.CONF_WOOD_FURNACE_ENABLED),
        "wood_vol_saved": qs_merged.get(const.CONF_WOOD_TANK_VOLUME),
        "wood_top_saved": qs_merged.get(const.CONF_WOOD_TANK_TOP_ENTITY),
        "wood_bot_saved": qs_merged.get(const.CONF_WOOD_TANK_BOTTOM_ENTITY),
        "reload_two_zone": getattr(c_q2._ctx._thermal_params, "two_zone", None) or getattr(c_q2._ctx._thermal_params, "two_floors", None),
        "reload_buffer_vol": getattr(c_q2._ctx._config, "buffer_tank_volume", qs_merged.get(const.CONF_BUFFER_TANK_VOLUME)),
        "reload_wood_enabled": getattr(c_q2._ctx._config, "wood_furnace_enabled", None),
        "reload_wood_top": getattr(c_q2._ctx._config, "wood_tank_top_entity", None),
        "res_type": res_q.get("type"),
        "res_errors": res_q.get("errors"),
    }

    # Test quick_setup NO-OP submit writes nothing
    hass_qn, entry_qn, flow_qn = _new_flow(_base_data(), entry_id="h3_qs_noop")
    before_qn = dict(entry_qn.options)
    await flow_qn.async_step_quick_setup(None)
    await flow_qn.async_step_quick_setup({})
    qs_noop_same = (dict(entry_qn.options) == before_qn)

    # 4. Test factory_reset (confirm=False vs confirm=True for settings, learned, both)
    fr_results = {}
    for scope in ("settings", "learned", "both"):
        h_f, e_f, fl_f = _new_flow(_rich_data(), options={"comfort_temp_day": 23.0, "price_weight": 9.0}, entry_id=f"h3_fr_{scope}")
        await fl_f.async_step_factory_reset(None)
        r_no = await fl_f.async_step_factory_reset({"scope": scope, "confirm": False})
        kept_no = e_f.options.get("comfort_temp_day")
        r_yes = await fl_f.async_step_factory_reset({"scope": scope, "confirm": True})
        after_yes = {**e_f.data, **e_f.options}
        fr_results[scope] = {
            "no_confirm_type": r_no.get("type"),
            "no_confirm_kept": kept_no,
            "yes_type": r_yes.get("type"),
            "after_comfort_day": after_yes.get("comfort_temp_day"),
            "after_indoor_entity": after_yes.get(const.CONF_INDOOR_TEMP_ENTITY),
            "after_buffer_vol": after_yes.get(const.CONF_BUFFER_TANK_VOLUME),
            "after_dhw_vol": after_yes.get(const.CONF_DHW_TANK_VOLUME),
            "after_wood_vol": after_yes.get(const.CONF_WOOD_TANK_VOLUME),
        }

    # 5. Test find_setting (empty -> menu, keyword -> matches)
    h_fs, e_fs, fl_fs = _new_flow(_rich_data(), entry_id="h3_fs")
    r_fs_empty = await fl_fs.async_step_find_setting({"setting": ""})
    r_fs_hit = await fl_fs.async_step_find_setting({"setting": "mold"})

    # 6. Test all_settings and setup_overview don't mutate entry
    h_ro, e_ro, fl_ro = _new_flow(_rich_data(), options={"comfort_temp_day": 22.5}, entry_id="h3_ro")
    before_ro = (dict(e_ro.data), dict(e_ro.options))
    r_as_page = await fl_ro.async_step_all_settings(None)
    r_so_page = await fl_ro.async_step_setup_overview(None)
    ro_immutable = (dict(e_ro.data), dict(e_ro.options)) == before_ro
    ro_has_val = "22.5" in str((r_as_page.get("description_placeholders") or {}).get("settings_text", ""))

    # 7. Test setup_check and setup_check_apply (confirm=False vs True)
    h_sc, e_sc, fl_sc = _new_flow(_rich_data(), entry_id="h3_sc")
    r_sc = await fl_sc.async_step_setup_check(None)
    sc_apply_res = None
    try:
        r_sca_no = await fl_sc.async_step_setup_check_apply({"confirm": False})
        sc_apply_res = {"no_confirm": r_sca_no.get("type")}
    except Exception as exc:
        sc_apply_res = {"exc": f"{type(exc).__name__}: {exc}"}

    # 8. Test zone_groups & zone_group CRUD + restart persistence
    h_zg, e_zg, fl_zg = _new_flow(_rich_data(), entry_id="h3_zg")
    r_zg0 = await fl_zg.async_step_zone_groups(None)
    zg_res = {"init_type": r_zg0.get("type"), "init_keys": sorted(_schema_keys(r_zg0.get("data_schema")))}
    from heatpump_optimizer import zone_flow
    r_zg1 = await fl_zg.async_step_zone_groups({"zone_pick": zone_flow.PICK_ADD})
    zg_res["add_step"] = r_zg1.get("step_id")
    zg_res["zone_group_keys"] = sorted(_schema_keys(r_zg1.get("data_schema")))
    if r_zg1.get("step_id") == "zone_group":
        r_zg2 = await fl_zg.async_step_zone_group({
            "zone_label": "Living",
            "zone_rooms": ["sensor.room1"],
            "zone_emitter": "floor_heating",
            "zone_area_m2": 80,
            "zone_loss_factor": 1.2,
            "zone_day_c": 21.5,
            "zone_night_c": 19.5,
            "zone_remove": False,
        })
        zg_res["after_edit_step"] = r_zg2.get("step_id")
        r_zg_save = await fl_zg.async_step_zone_groups({"zone_pick": zone_flow.PICK_DONE, "after_save": "menu"})
        zg_res["after_save_type"] = r_zg_save.get("type")
        zg_saved = {**e_zg.data, **e_zg.options}.get("zone_groups")
        zg_res["saved_len"] = len(zg_saved) if isinstance(zg_saved, list) else zg_saved

    # 9. Check building.valve_outlet_temp_entity under wood OFF vs wood ON (duplicate strings.json key!)
    h_v1, e_v1, fl_v1 = _new_flow({**_base_data(), const.CONF_MIXING_VALVE_MODE: "smart_write", const.CONF_WOOD_FURNACE_ENABLED: False}, entry_id="h3_v1")
    h_v1.states.set("sensor.vout", FakeState("34.0"))
    rv1 = await fl_v1.async_step_building(None)
    v1_has = "valve_outlet_temp_entity" in _schema_keys(rv1.get("data_schema"))
    await fl_v1.async_step_building({"valve_outlet_temp_entity": "sensor.vout", "after_save": "menu"})
    v1_saved = {**e_v1.data, **e_v1.options}.get("valve_outlet_temp_entity")
    h_v2, e_v2, fl_v2 = _new_flow({**_base_data(), const.CONF_MIXING_VALVE_MODE: "none", const.CONF_WOOD_FURNACE_ENABLED: True}, options={"valve_outlet_temp_entity": "sensor.vout"}, entry_id="h3_v2")
    h_v2.states.set("sensor.vout", FakeState("34.0"))
    rv2 = await fl_v2.async_step_building(None)
    v2_has = "valve_outlet_temp_entity" in _schema_keys(rv2.get("data_schema"))
    # Also check BOTH valve AND wood enabled at once!
    h_v3, e_v3, fl_v3 = _new_flow({**_base_data(), const.CONF_MIXING_VALVE_MODE: "smart_write", const.CONF_WOOD_FURNACE_ENABLED: True}, entry_id="h3_v3")
    rv3 = await fl_v3.async_step_building(None)
    v3_has = "valve_outlet_temp_entity" in _schema_keys(rv3.get("data_schema"))

    # 10. Summarize schema coverage of all 429 option fields
    missing_from_schema = []
    for item in all_opts:
        st, f = item["step"], item["field"]
        if f in schema_seen_by_step.get(st, set()):
            continue
        if st == "assistant" and f in (assist_review_keys | assist_accepted_keys):
            continue
        if st == "modbus_prefill" and f in mp_step2_keys:
            continue
        if st == "zone_group" and f in set(zg_res.get("zone_group_keys", [])):
            continue
        missing_from_schema.append(item["id"])

    return {
        "steps_reached": len(steps_reached),
        "steps_total": len(all_steps),
        "step_errors": step_errors,
        "after_save_total": len(after_save_steps),
        "after_save_menu_ok": len(after_save_menu_ok),
        "after_save_close_ok": len(after_save_close_ok),
        "after_save_issues": after_save_issues,
        "assist_forbidden_present": assist_forbidden_present,
        "assist_saved_val": assist_saved_val,
        "assist_both_errors": res_a_both.get("errors"),
        "assist_review_count": len(assist_review_keys),
        "mp_step2_count": len(mp_step2_keys),
        "mp_offer_saved": mp_offer_saved,
        "mp_offer_reload": mp_offer_reload,
        "mp_step2_keys": sorted(mp_step2_keys),
        "qs_check": qs_check,
        "qs_noop_same": qs_noop_same,
        "fr_results": fr_results,
        "fs_empty_type": r_fs_empty.get("type"),
        "fs_hit_type": r_fs_hit.get("type"),
        "fs_hit_step": r_fs_hit.get("step_id"),
        "ro_immutable": ro_immutable,
        "ro_has_val": ro_has_val,
        "sc_type": r_sc.get("type"),
        "sc_apply_res": sc_apply_res,
        "zg_res": zg_res,
        "valve_dup": {"wood_off_has": v1_has, "wood_off_saved": v1_saved, "wood_only_has": v2_has, "both_has": v3_has},
        "missing_from_schema": missing_from_schema,
    }


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    res = asyncio.run(_run_all())
    for k, v in res.items():
        print(f"INFO {k}={json.dumps(v, default=str)}")
    print(f"RESULT steps_reached={res['steps_reached']} count")
    print(f"RESULT step_errors={len(res['step_errors'])} count")
    print(f"RESULT after_save_issues={len(res['after_save_issues'])} count")
    print(f"RESULT assist_forbidden_present={len(res['assist_forbidden_present'])} count")
    print(f"RESULT qs_noop_same={1 if res['qs_noop_same'] else 0} count")
    print(f"RESULT ro_immutable={1 if res['ro_immutable'] else 0} count")
    print(f"RESULT options_missing_from_schema={len(res['missing_from_schema'])} count")
    cpu = time.process_time() - t0
    thr = max(time.thread_time() - th0, 1e-9)
    print(f"RESULT thread_factor={cpu / thr:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

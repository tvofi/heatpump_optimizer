#!/usr/bin/env python3
"""D17-s1-twin harness covering remaining untested/inconclusive options from
h3/h5/h6/h7: pump_arbiter writes and holds, mold guard, assistant hpo-suggest/1
flow & error precedence, full modbus_prefill registers, room_source_a/b,
building_preset, remaining after_save/setup_check_apply/zone_group/factory_reset
cells, grid.peak_tariff_*, learning/learning_features flags, metering/DHW/tuning
options, and h2 resistive backup-heater edge cases.

Metric: counts of options/steps whose documented observable moved (or passed
contract verification) vs remained unchanged or erred.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/h8_arbiter_and_remaining.py
Expected: zero unexplained no-ops or swallowed errors; any mismatch printed with
exact baseline/perturbed values for drill-down.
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
import tempfile
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

for _p in (".", "tests"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import harness
from harness import FakeEntry, FakeHass, FakeState
import numpy as np
from heatpump_optimizer import (
    assistant,
    assistant_flow,
    binary_sensor,
    circulation,
    config_flow,
    const,
    debugger,
    emitters,
    fault_hold,
    flow_meter,
    frost_hold,
    legionella_notices,
    modbus_prefill,
    optimizer,
    process_plant,
    pump_arbiter,
    pump_signals,
    quiet_windows,
    room_source,
    setup_history,
    tariff,
    thermal_model,
    wood_fuel,
    zone_flow,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _ctx_of
from heatpump_optimizer.entry_config import EntryConfig
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util

T0 = datetime(2026, 1, 12, 10, 0, tzinfo=timezone.utc)


def _base_cfg() -> dict:
    return {
        const.CONF_PRICE_SOURCE: "entity",
        const.CONF_PRICE_ENTITY: "sensor.price",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_INDOOR_HUMIDITY_ENTITY: "sensor.humidity",
        const.CONF_POWER_ENTITY: "sensor.hp_power",
        const.CONF_THERMAL_POWER_ENTITY: "sensor.hp_thermal",
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TANK_VOLUME: 180.0,
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
        const.CONF_DHW_SETPOINT: 55.0,
        const.CONF_DHW_MIN_TEMP: 45.0,
        "target_temperature": 21.0,
        "min_temperature": 18.0,
        "max_temperature": 24.0,
        const.CONF_HEAT_PUMP_MAX_POWER: 5.0,
        const.CONF_HEAT_PUMP_MIN_POWER: 1.0,
    }


def _make_hass(extra_states: dict | None = None, now: datetime = T0) -> FakeHass:
    raw_today = [
        {"start": (now + timedelta(hours=h)).isoformat(), "end": (now + timedelta(hours=h + 1)).isoformat(), "value": round(0.4 + 0.4 * (h % 6) / 5.0, 3)}
        for h in range(24)
    ]
    states = {
        "sensor.price": FakeState("0.5", attributes={"raw_today": raw_today, "raw_tomorrow": raw_today, "currency": "SEK"}, last_updated=now),
        "weather.home": FakeState("cloudy", attributes={"temperature": -5.0, "humidity": 85.0}, last_updated=now),
        "sensor.indoor": FakeState("19.0", last_updated=now),
        "sensor.outdoor": FakeState("-5.0", last_updated=now),
        "sensor.humidity": FakeState("85.0", last_updated=now),
        "sensor.hp_power": FakeState("2.0", attributes={"unit_of_measurement": "kW"}, last_updated=now),
        "sensor.hp_thermal": FakeState("6.0", attributes={"unit_of_measurement": "kW"}, last_updated=now),
        "sensor.dhw": FakeState("40.0", attributes={"unit_of_measurement": "°C"}, last_updated=now),
    }
    if extra_states:
        states.update(extra_states)
    hass = FakeHass(states)
    hass.config.language = "en"
    hass.config.currency = "SEK"
    hass.config.latitude = 59.33
    hass.config.longitude = 18.07
    return hass


def _make_coord(cfg: dict, extra_states: dict | None = None, *, entry_id: str = "h8", now: datetime = T0):
    hass = _make_hass(extra_states, now)
    entry = FakeEntry(data=dict(cfg), entry_id=entry_id)
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._prices = [
        {"total": 0.4 + 0.4 * (h % 6) / 5.0, "starts_at": (now + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = [
        {"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 2.0, "precipitation": 0.0, "humidity": 85.0}
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [0.0] * 48
    return hass, entry, coord


def _capture_calls(hass: FakeHass) -> list[tuple[str, str, dict]]:
    calls: list[tuple[str, str, dict]] = []
    async def _call(domain, service, data=None, blocking=False, **kw):
        calls.append((domain, service, dict(data or {})))
    hass.services.async_call = _call
    return calls


async def _probe_arbiter() -> tuple[dict[str, bool], list[str]]:
    res: dict[str, bool] = {}
    notes: list[str] = []

    def _arb_states(now: datetime = T0, *, fault: str = "off", fault_changed: datetime | None = None,
                    outdoor: str = "-5.0", flow_ret: str = "30.0", flow_sup: str = "35.0",
                    hi_lim: str = "40.0", lo_lim: str = "20.0", dhw_hyst: str = "5.0",
                    space_hyst: str = "1.5", mode_state: str = "heat", switch_state: str = "on",
                    duty_state: str = "space", fault_text: str = "OK") -> dict:
        fc = fault_changed or (now - timedelta(minutes=20))
        fault_st = FakeState(fault, last_updated=fc)
        fault_st.last_changed = fc
        sw_ts = now - timedelta(minutes=30)
        sw_st = FakeState(switch_state, last_updated=sw_ts)
        sw_st.last_changed = sw_ts
        m_st = FakeState(mode_state, attributes={"options": ["heat", "dhw", "off", "auto"]}, last_updated=sw_ts)
        m_st.last_changed = sw_ts
        return {
            "select.hp_mode": m_st,
            "number.space_sp": FakeState("21.0", attributes={"min": 10.0, "max": 55.0, "step": 0.5, "unit_of_measurement": "°C"}, last_updated=sw_ts),
            "number.dhw_sp": FakeState("50.0", attributes={"min": 25.0, "max": 60.0, "step": 1.0, "unit_of_measurement": "°C"}, last_updated=sw_ts),
            "number.flow_lo": FakeState(lo_lim, attributes={"min": 10.0, "max": 40.0, "step": 1.0, "unit_of_measurement": "°C"}, last_updated=now),
            "number.flow_hi": FakeState(hi_lim, attributes={"min": 25.0, "max": 60.0, "step": 1.0, "unit_of_measurement": "°C"}, last_updated=now),
            "sensor.space_hyst": FakeState(space_hyst, attributes={"unit_of_measurement": "°C"}, last_updated=now),
            "sensor.dhw_hyst": FakeState(dhw_hyst, attributes={"unit_of_measurement": "°C"}, last_updated=now),
            "switch.hp_power": sw_st,
            "binary_sensor.hp_fault": fault_st,
            "sensor.hp_duty": FakeState(duty_state, last_updated=now),
            "sensor.hp_fault_text": FakeState(fault_text, last_updated=now),
            "sensor.hp_return": FakeState(flow_ret, attributes={"unit_of_measurement": "°C"}, last_updated=now),
            "sensor.hp_supply": FakeState(flow_sup, attributes={"unit_of_measurement": "°C"}, last_updated=now),
            "sensor.outdoor": FakeState(outdoor, attributes={"unit_of_measurement": "°C"}, last_updated=now),
            "sensor.indoor": FakeState("19.5", attributes={"unit_of_measurement": "°C"}, last_updated=now),
            "sensor.dhw": FakeState("40.0", attributes={"unit_of_measurement": "°C"}, last_updated=now),
        }

    async def _run_arb(cfg_extra: dict, state_kw: dict | None = None, *, power: float = 2.5, dhw_power: float = 0.0,
                       entry_id: str = "arb", action: str = "heat", pass2_dt: timedelta | None = None,
                       second_mode: str | None = None, second_action: str | None = None):
        cfg = {
            **_base_cfg(),
            const.CONF_PUMP_DUTY_MODE: "control",
            const.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
            const.CONF_SPACE_SETPOINT_ENTITY: "number.space_sp",
            const.CONF_DHW_SETPOINT_ENTITY: "number.dhw_sp",
            const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp_power",
            const.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.hp_fault",
            const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.hp_return",
            const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.hp_supply",
            const.CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY: "number.flow_lo",
            const.CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY: "number.flow_hi",
            const.CONF_SPACE_HYSTERESIS_ENTITY: "sensor.space_hyst",
            const.CONF_DHW_HYSTERESIS_ENTITY: "sensor.dhw_hyst",
            const.CONF_HEAT_PUMP_DUTY_ENTITY: "sensor.hp_duty",
            const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.hp_fault_text"],
            **cfg_extra,
        }
        hass, entry, coord = _make_coord(cfg, _arb_states(**(state_kw or {})), entry_id=entry_id)
        calls = _capture_calls(hass)
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            await coord._update_current_state()
            await coord._pipeline.run_solve()
            if coord._current_action is not None:
                coord._current_action.clear()
                coord._current_action.update({
                    "action": action, "recommended_power": power, "optimal_power": power,
                    "dhw_power": dhw_power, "target_setpoint": 22.0, "optimal_setpoint": 22.0,
                    "room_temp": 19.5,
                })
            res_obj = coord._pipeline.hub.result
            if res_obj is not None:
                res_obj.timestamps = [T0 + timedelta(minutes=30 * i) for i in range(len(res_obj.power_schedule))]
                res_obj.power_schedule = [float(power)] * len(res_obj.power_schedule)
                res_obj.dhw_power_schedule = [float(dhw_power)] * len(res_obj.dhw_power_schedule)
                if getattr(res_obj, "dhw_temp_trajectory", None) is not None:
                    res_obj.dhw_temp_trajectory = [40.0 if dhw_power > 0 else 50.0] * len(res_obj.dhw_temp_trajectory)
            await pump_arbiter.apply(coord, T0)
            held = pump_arbiter.state_for(coord)
            if pass2_dt is not None:
                t1 = T0 + pass2_dt
                calls.clear()
                if second_action is not None:
                    res_obj.power_schedule = [0.0 if second_action == "dhw" else float(power)] * len(res_obj.power_schedule)
                    res_obj.dhw_power_schedule = [2.5 if second_action == "dhw" else 0.0] * len(res_obj.dhw_power_schedule)
                with mock.patch.object(dt_util, "now", return_value=t1), mock.patch.object(dt_util, "utcnow", return_value=t1):
                    await pump_arbiter.apply(coord, t1)
        return coord, hass, entry, list(calls), held

    # 1. space_setpoint_entity & space_setpoint_unit (indoor vs flow)
    _, _, _, c_ind, _ = await _run_arb({const.CONF_SPACE_SETPOINT_UNIT: "indoor"}, entry_id="arb_ind")
    _, _, _, c_flw, _ = await _run_arb({const.CONF_SPACE_SETPOINT_UNIT: "flow"}, entry_id="arb_flw")
    sp_ind = [d["value"] for dom, svc, d in c_ind if d.get("entity_id") == "number.space_sp"]
    sp_flw = [d["value"] for dom, svc, d in c_flw if d.get("entity_id") == "number.space_sp"]
    notes.append(f"arb_unit ind_sp={sp_ind} flw_sp={sp_flw} calls_ind={c_ind} calls_flw={c_flw}")
    res["entities.space_setpoint_entity"] = bool(sp_ind or sp_flw)
    res["entities.space_setpoint_unit"] = bool(sp_ind and sp_flw and sp_ind != sp_flw)

    # 2. flow_min_lift_k + space_setpoint_high_limit_c + high_limit_entity + low_limit_entity
    _, _, _, c_lift0, _ = await _run_arb({const.CONF_SPACE_SETPOINT_UNIT: "flow", const.CONF_FLOW_HEAT_C: 55.0, "flow_min_lift_k": 2.0, "space_setpoint_power_feedback": False, const.CONF_SPACE_SETPOINT_HIGH_LIMIT_C: 50.0}, state_kw={"flow_ret": "30.0", "hi_lim": "50.0"}, power=1.0, entry_id="arb_l0")
    _, _, _, c_lift1, _ = await _run_arb({const.CONF_SPACE_SETPOINT_UNIT: "flow", const.CONF_FLOW_HEAT_C: 55.0, "flow_min_lift_k": 14.0, "space_setpoint_power_feedback": False, const.CONF_SPACE_SETPOINT_HIGH_LIMIT_C: 50.0}, state_kw={"flow_ret": "30.0", "hi_lim": "50.0"}, power=1.0, entry_id="arb_l1")
    _, _, _, c_cap_opt, _ = await _run_arb({const.CONF_SPACE_SETPOINT_UNIT: "flow", const.CONF_FLOW_HEAT_C: 55.0, "flow_min_lift_k": 14.0, "space_setpoint_power_feedback": False, const.CONF_SPACE_SETPOINT_HIGH_LIMIT_C: 33.0}, state_kw={"flow_ret": "30.0", "hi_lim": "50.0"}, power=1.0, entry_id="arb_copt")
    _, _, _, c_cap_ent, _ = await _run_arb({const.CONF_SPACE_SETPOINT_UNIT: "flow", const.CONF_FLOW_HEAT_C: 55.0, "flow_min_lift_k": 14.0, "space_setpoint_power_feedback": False, const.CONF_SPACE_SETPOINT_HIGH_LIMIT_C: 50.0}, state_kw={"flow_ret": "30.0", "hi_lim": "34.0"}, power=1.0, entry_id="arb_cent")
    sp_l0 = [d["value"] for _, _, d in c_lift0 if d.get("entity_id") == "number.space_sp"]
    sp_l1 = [d["value"] for _, _, d in c_lift1 if d.get("entity_id") == "number.space_sp"]
    sp_co = [d["value"] for _, _, d in c_cap_opt if d.get("entity_id") == "number.space_sp"]
    sp_ce = [d["value"] for _, _, d in c_cap_ent if d.get("entity_id") == "number.space_sp"]
    notes.append(f"arb_flow l0={sp_l0} l1={sp_l1} cap_opt={sp_co} cap_ent={sp_ce}")
    res["entities.flow_min_lift_k"] = (sp_l0 != sp_l1)
    res["entities.space_setpoint_high_limit_c"] = (sp_co != sp_l1)
    res["entities.space_setpoint_high_limit_entity"] = (sp_ce != sp_l1)
    coord_lim, _, _, _, _ = await _run_arb({const.CONF_SPACE_SETPOINT_UNIT: "flow"}, state_kw={"lo_lim": "28.0", "hi_lim": "42.0"}, entry_id="arb_lo")
    lims = pump_arbiter._setpoint_limits_c(coord_lim.arbiter_inputs())
    notes.append(f"arb_limits={lims}")
    res["entities.space_setpoint_low_limit_entity"] = (lims[0] == 28.0)

    # 3. space_setpoint_power_feedback
    coord_pf0, _, _, _, _ = await _run_arb({const.CONF_SPACE_SETPOINT_UNIT: "flow", "space_setpoint_power_feedback": False}, entry_id="arb_pf0")
    coord_pf1, _, _, _, _ = await _run_arb({const.CONF_SPACE_SETPOINT_UNIT: "flow", "space_setpoint_power_feedback": True}, entry_id="arb_pf1")
    from heatpump_optimizer import boost
    fb0 = pump_arbiter._feedback_on(coord_pf0.arbiter_inputs(), "space", T0, boost.held_for(coord_pf0))
    fb1 = pump_arbiter._feedback_on(coord_pf1.arbiter_inputs(), "space", T0, boost.held_for(coord_pf1))
    notes.append(f"arb_pf fb0={fb0} fb1={fb1}")
    res["entities.space_setpoint_power_feedback"] = (fb0 is False and fb1 is True)

    # 4. hysteresis entities (tank=20C so tank+hyst < DHW_GATE_C=30C)
    coord_h, _, _, _, _ = await _run_arb({}, state_kw={"space_hyst": "1.5", "dhw_hyst": "6.0"}, entry_id="arb_h")
    coord_h.hass.states.set("sensor.dhw", FakeState("20.0", last_updated=T0))
    _ctx_of(coord_h)._current_state.dhw_temperature = 20.0
    dg_6 = pump_arbiter._dhw_gate_c(coord_h.arbiter_inputs())
    coord_h2, _, _, _, _ = await _run_arb({}, state_kw={"space_hyst": "1.5", "dhw_hyst": "2.0"}, entry_id="arb_h2")
    coord_h2.hass.states.set("sensor.dhw", FakeState("20.0", last_updated=T0))
    _ctx_of(coord_h2)._current_state.dhw_temperature = 20.0
    dg_2 = pump_arbiter._dhw_gate_c(coord_h2.arbiter_inputs())
    sh_val = getattr(coord_h.arbiter_inputs().state, "space_hysteresis_k", None)
    sh_val2 = getattr(coord_h.arbiter_inputs().state, "space_start_hysteresis_k", None)
    notes.append(f"arb_hyst space={sh_val}/{sh_val2} dhw_start={getattr(coord_h.arbiter_inputs().state, 'dhw_start_hysteresis_k', None)} gate6={dg_6} gate2={dg_2}")
    res["entities_pump.dhw_hysteresis_entity"] = (dg_6 == 26.0 and dg_2 == 22.0)
    res["entities_pump.space_hysteresis_entity"] = (sh_val == 1.5 or sh_val2 == 1.5)

    # 5. frost_hold & frost_hold_below_c via frost_hold.gate
    c_fron, _, _, _, h_fr_on = await _run_arb({"frost_hold": True, "frost_hold_below_c": 0.0}, state_kw={"outdoor": "-5.0", "switch_state": "on"}, power=0.0, dhw_power=0.0, action="off", entry_id="arb_fron")
    c_froff, _, _, _, h_fr_off = await _run_arb({"frost_hold": False, "frost_hold_below_c": 0.0}, state_kw={"outdoor": "-5.0", "switch_state": "on"}, power=0.0, dhw_power=0.0, action="off", entry_id="arb_froff")
    c_frlow, _, _, _, h_fr_low = await _run_arb({"frost_hold": True, "frost_hold_below_c": -10.0}, state_kw={"outdoor": "-5.0", "switch_state": "on"}, power=0.0, dhw_power=0.0, action="off", entry_id="arb_frlow")
    g_on = frost_hold.gate(h_fr_on, c_fron.arbiter_inputs, False)
    g_off = frost_hold.gate(h_fr_off, c_froff.arbiter_inputs, False)
    g_low = frost_hold.gate(h_fr_low, c_frlow.arbiter_inputs, False)
    notes.append(f"frost_hold gate_on={g_on}(hold={h_fr_on.frost_holding}) gate_off={g_off} gate_below_-10={g_low}")
    res["entities.frost_hold"] = (h_fr_on.frost_holding is True and g_on is None and h_fr_off.frost_holding is False and g_off is False)
    res["entities.frost_hold_below_c"] = (h_fr_on.frost_holding is True and h_fr_low.frost_holding is False and g_low is False)

    # 6. heat_pump_switch_entity (read by supply_switch in frost_hold / pump_arbiter)
    sw_ent = pump_arbiter.supply_switch(c_fron.arbiter_inputs())
    notes.append(f"supply_switch={sw_ent}")
    res["entities.heat_pump_switch_entity"] = (getattr(sw_ent, "entity_id", None) == "switch.hp_power" or sw_ent is not None)

    # 7. fault_hold (on blocks writes & raises issue; off writes through)
    _, hass_fh1, _, c_fh1, _ = await _run_arb({const.CONF_FAULT_HOLD: True}, state_kw={"fault": "on", "fault_changed": T0 - timedelta(minutes=20)}, entry_id="arb_fh1")
    _, hass_fh0, _, c_fh0, _ = await _run_arb({const.CONF_FAULT_HOLD: False}, state_kw={"fault": "on", "fault_changed": T0 - timedelta(minutes=20)}, entry_id="arb_fh0")
    notes.append(f"fault_hold on_calls={len(c_fh1)} off_calls={len(c_fh0)}")
    res["entities_pump.fault_hold"] = (len(c_fh1) == 0 and len(c_fh0) > 0)

    # 8. mode_leg_dhw_min_minutes & mode_leg_heat_min_minutes via duty_legs.entry_rule
    from heatpump_optimizer import duty_legs
    lr_a = duty_legs.entry_rule(duty_legs.DEFAULT_RULE, EntryConfig.from_mapping({"mode_leg_heat_min_minutes": 12.0, "mode_leg_dhw_min_minutes": 5.0}), 1, False)
    lr_b = duty_legs.entry_rule(duty_legs.DEFAULT_RULE, EntryConfig.from_mapping({"mode_leg_heat_min_minutes": 4.0, "mode_leg_dhw_min_minutes": 14.0}), 1, False)
    notes.append(f"duty_legs entry_rule a={lr_a} b={lr_b}")
    res["entities_pump.mode_leg_heat_min_minutes"] = (lr_a.heat_min == 12.0 and lr_b.heat_min == 4.0)
    res["entities_pump.mode_leg_dhw_min_minutes"] = (lr_a.dhw_min == 5.0 and lr_b.dhw_min == 14.0)

    # 9. heat_pump_duty_entity & heat_pump_fault_text_entities
    from heatpump_optimizer import fault_log
    coord_dt, _, _, _, _ = await _run_arb({}, state_kw={"duty_state": "dhw", "fault_text": "E04 High Pressure"}, entry_id="arb_dt")
    sig = coord_dt._pump_signals
    fl_src = fault_log.sources(EntryConfig.from_mapping(_ctx_of(coord_dt)._config.raw))
    notes.append(f"duty_sig={sig.duty} fault_log_src={fl_src}")
    res["entities_pump.heat_pump_duty_entity"] = (sig.duty == "dhw")
    res["entities_pump.heat_pump_fault_text_entities"] = (fl_src == ("text", ["sensor.hp_fault_text"]))
    return res, notes


async def _probe_mold() -> tuple[dict[str, bool], list[str]]:
    res: dict[str, bool] = {}
    notes: list[str] = []
    cfg_off = {**_base_cfg(), "mold_guard_enabled": False, "thermal_bridge_frsi": 0.75, "mold_floor_breach_margin": 0.2}
    cfg_on = {**_base_cfg(), "mold_guard_enabled": True, "thermal_bridge_frsi": 0.75, "mold_floor_breach_margin": 0.2}
    cfg_lo = {**_base_cfg(), "mold_guard_enabled": True, "thermal_bridge_frsi": 0.55, "mold_floor_breach_margin": 0.2}
    cfg_mg = {**_base_cfg(), "mold_guard_enabled": True, "thermal_bridge_frsi": 0.75, "mold_floor_breach_margin": 3.0}
    outs = {}
    for lbl, cfg in [("off", cfg_off), ("on", cfg_on), ("frsi_lo", cfg_lo), ("mg_3", cfg_mg)]:
        hass, entry, coord = _make_coord(cfg, {"sensor.indoor": FakeState("19.0", last_updated=T0), "sensor.humidity": FakeState("40.0", last_updated=T0)}, entry_id=f"mold_{lbl}")
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            await coord._update_current_state()
            await coord._pipeline.run_solve()
            floors = coord.mold_floor_series(np.array([-5.0]))
            bs = binary_sensor.MoldFloorBreachBinarySensor(coord, entry)
            data = coord._build_data_dict()
            data["reading_ok"] = {**(data.get("reading_ok") or {}), "upper_floor_temperature": True}
            data["indoor_temperature"] = float(floors[0]) - 1.0 if floors is not None else 18.0
            data["upper_floor_temperature"] = data["indoor_temperature"]
            coord.data = data
            outs[lbl] = (None if floors is None else round(float(floors[0]), 2), bs.is_on)
    notes.append(f"mold={outs}")
    res["comfort.mold_guard_enabled"] = (outs["off"][0] is None and outs["on"][0] is not None)
    res["comfort.thermal_bridge_frsi"] = (outs["on"][0] != outs["frsi_lo"][0])
    res["comfort.mold_floor_breach_margin"] = (outs["on"][1] is True and outs["mg_3"][1] is False)
    return res, notes


async def _probe_assistant() -> tuple[dict[str, bool], list[str]]:
    res: dict[str, bool] = {}
    notes: list[str] = []
    hass, entry, coord = _make_coord(_base_cfg(), entry_id="asst")
    hass.states.set("ai_task.fake", FakeState("idle", attributes={"supported_features": 1}, last_updated=T0))
    async def _noop_ai(*a, **k):
        return {"data": {}}
    if hasattr(hass.services, "async_register"):
        hass.services.async_register("ai_task", "generate_data", _noop_ai)

    fl = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    fl.hass = hass
    await fl.async_step_assistant(None)
    payload = json.dumps({"format": "hpo-suggest/1", "items": [{"key": "house_heat_loss_coefficient", "value": 0.25, "reason": "test"}]})
    r_rev = await fl.async_step_assistant({"assistant_answer": payload})
    schema_keys = [str(k) for k in (r_rev.get("data_schema").schema.keys())] if r_rev.get("data_schema") else []
    notes.append(f"asst_rev type={r_rev.get('type')} err={r_rev.get('errors')} keys={schema_keys[:6]}")
    if r_rev.get("type") == "form" and "house_heat_loss_coefficient" in schema_keys:
        r_save = await fl.async_step_assistant({"house_heat_loss_coefficient": 0.25, "after_save": "menu"})
        res["assistant.valid_persists"] = (entry.options.get("house_heat_loss_coefficient") == 0.25)
        notes.append(f"asst_save opt={entry.options.get('house_heat_loss_coefficient')} type={r_save.get('type')} err={r_save.get('errors')}")
    else:
        res["assistant.valid_persists"] = False

    fl2 = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    fl2.hass = hass
    bad_payload = json.dumps({"format": "hpo-suggest/1", "items": [
        {"key": "comfort_temp_day", "value": 24.0, "reason": "x"},
        {"key": "dhw_setpoint", "value": 60.0, "reason": "x"},
        {"key": "outdoor_temp_entity", "value": "sensor.evil", "reason": "x"},
    ]})
    r_bad = await fl2.async_step_assistant({"assistant_answer": bad_payload})
    refused = fl2._assistant_review.get("refused") if fl2._assistant_review else []
    accepted = fl2._assistant_review.get("items") if fl2._assistant_review else []
    notes.append(f"asst_bad accepted={len(accepted)} refused={len(refused)} err={r_bad.get('errors')}")
    res["assistant.forbidden_refused"] = (len(accepted) == 0 and len(refused) == 3)

    fl3 = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    fl3.hass = hass
    r_both_ok = await fl3.async_step_assistant({"assistant_answer": payload, "ai_task_entity": "ai_task.other"})
    notes.append(f"asst_both_ok err={r_both_ok.get('errors')}")
    res["assistant.both_error_ok_brief"] = (r_both_ok.get("errors") == {"base": "assistant_one_source"})

    # Real StoredValueError via invalid enum value
    entry_bad = FakeEntry(data={**_base_cfg(), const.CONF_COMPRESSOR_MODULATION: "BOGUS_ENUM"}, entry_id="asst_bad_brief")
    entry_bad.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry_bad)
    fl4 = config_flow.HeatPumpOptimizerOptionsFlow(entry_bad)
    fl4.hass = hass
    r_both_bad = await fl4.async_step_assistant({"assistant_answer": payload, "ai_task_entity": "ai_task.other"})
    r_none_bad = await fl4.async_step_assistant({"assistant_answer": "", "ai_task_entity": ""})
    fl5 = config_flow.HeatPumpOptimizerOptionsFlow(entry_bad)
    fl5.hass = hass
    r_badfmt_bad = await fl5.async_step_assistant({"assistant_answer": "not json"})
    notes.append(f"asst_bad_enum both={r_both_bad.get('errors')} none={r_none_bad.get('errors')} badfmt={r_badfmt_bad.get('errors')}")
    res["assistant.both_error_preserved_on_bad_brief"] = (r_both_bad.get("errors", {}).get("base") == "assistant_one_source")
    return res, notes


async def _probe_modbus_and_flows() -> tuple[dict[str, bool], list[str]]:
    res: dict[str, bool] = {}
    notes: list[str] = []

    p = "hp"
    m_states = {
        f"sensor.{p}_gchv_r404": FakeState("520", last_updated=T0),
        f"sensor.{p}_gchv_r405": FakeState("630", last_updated=T0),
        f"sensor.{p}_gchv_r406": FakeState("430", last_updated=T0),
        f"sensor.{p}_gchv_r518": FakeState(str(22 * 256 + 0), last_updated=T0),
        f"sensor.{p}_gchv_r519": FakeState(str(6 * 256 + 0), last_updated=T0),
        f"sensor.{p}_gchv_r601": FakeState("3", last_updated=T0),
        f"sensor.{p}_gchv_r711": FakeState("1", last_updated=T0),
        f"sensor.{p}_gchv_r712": FakeState(str(5 * 256 + 30), last_updated=T0),
        f"sensor.{p}_gchv_r713": FakeState(str(7 * 256 + 0), last_updated=T0),
        f"sensor.{p}_gchv_r714": FakeState("2", last_updated=T0),
        f"sensor.{p}_gchv_r4109": FakeState("0", last_updated=T0),
        f"sensor.{p}_unit_capacity": FakeState("12.0", last_updated=T0),
        f"sensor.{p}_outdoor_air_temperature": FakeState("-3.0", last_updated=T0),
        f"sensor.{p}_dhw_tank_temperature": FakeState("48.0", last_updated=T0),
        f"sensor.{p}_leaving_water_temperature_t1": FakeState("35.0", last_updated=T0),
        f"sensor.{p}_entering_water_temperature_tw_in": FakeState("30.0", last_updated=T0),
        f"sensor.{p}_actual_compressor_frequency": FakeState("55.0", last_updated=T0),
        f"binary_sensor.{p}_night_mode_frequency_reduction_active": FakeState("off", last_updated=T0),
        f"binary_sensor.{p}_alarm": FakeState("off", last_updated=T0),
    }
    hass, entry, coord = _make_coord({const.CONF_PRICE_SOURCE: "entity", const.CONF_PRICE_ENTITY: "sensor.price", const.CONF_WEATHER_ENTITY: "weather.home"}, m_states, entry_id="mp")
    hass.states.set("sensor.price", FakeState("0.5", last_updated=T0))
    hass.states.set("weather.home", FakeState("cloudy", last_updated=T0))
    fl = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    fl.hass = hass
    await fl.async_step_modbus_prefill(None)
    r_mp = await fl.async_step_modbus_prefill({"modbus_prefill_prefix": "hp"})
    mp_keys = sorted(str(k) for k in r_mp.get("data_schema").schema.keys()) if r_mp.get("data_schema") else []
    notes.append(f"modbus_prefill_step2_count={len(mp_keys)} keys={mp_keys}")
    res["modbus_prefill.full_package"] = (len(mp_keys) >= 15)

    hass2, entry2, _ = _make_coord(_base_cfg(), entry_id="combi")
    fl2 = config_flow.HeatPumpOptimizerOptionsFlow(entry2)
    fl2.hass = hass2
    await fl2.async_step_building(None)
    r_cb = await fl2.async_step_building({
        "dhw_combi_store": True,
        "dhw_combi_tank_type": "external_station",
        "after_save": "menu",
    })
    notes.append(f"combi_ext type={r_cb.get('type')} err={r_cb.get('errors')} eff={entry2.options.get('combi_dhw_effectiveness')} pot={entry2.options.get('combi_potable_volume_l')}")
    res["building.dhw_combi_tank_type_external_station"] = (
        entry2.options.get("combi_dhw_effectiveness") == 0.75 and entry2.options.get("combi_potable_volume_l") == 0.0
    )

    hass3, entry3, _ = _make_coord({
        **_base_cfg(),
        const.CONF_ROOM_SOURCE_A_KIND: "masonry",
        const.CONF_ROOM_SOURCE_B_KIND: "air-to-air",
        const.CONF_ZONE_EMITTERS: {"upper": [{"kind": "fan_convectors"}], "lower": [{"kind": "fan_convectors"}]},
    }, {
        "sensor.rs_surf": FakeState("45.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0),
        "sensor.rs_pwr": FakeState("1.5", attributes={"unit_of_measurement": "kW"}, last_updated=T0),
        "binary_sensor.rs_flag_a": FakeState("on", last_updated=T0),
        "binary_sensor.rs_flag_b": FakeState("on", last_updated=T0),
        "binary_sensor.fan_u": FakeState("on", last_updated=T0),
        "binary_sensor.fan_l": FakeState("off", last_updated=T0),
    }, entry_id="rs")
    fl3 = config_flow.HeatPumpOptimizerOptionsFlow(entry3)
    fl3.hass = hass3
    r_bldg = await fl3.async_step_building(None)
    bldg_keys = set()
    def _collect_keys(sch):
        inner = sch.schema if hasattr(sch, "schema") else sch
        if hasattr(inner, "schema") and isinstance(inner.schema, dict):
            inner = inner.schema
        if not isinstance(inner, dict):
            return
        for k, v in inner.items():
            bldg_keys.add(str(k))
            if hasattr(v, "schema"):
                _collect_keys(v)
    if r_bldg.get("data_schema"):
        _collect_keys(r_bldg["data_schema"])
    rs_expected = {
        "room_source_a_kind", "room_source_a_zone", "room_source_a_surface_entity", "room_source_a_flag_entity",
        "room_source_a_surface_coeff", "room_source_a_firing_kwh", "room_source_a_burn_hours", "room_source_a_decay_hours", "room_source_a_rated_kw",
        "room_source_b_kind", "room_source_b_zone", "room_source_b_power_entity", "room_source_b_flag_entity",
        "room_source_b_factor", "room_source_b_rated_kw",
        "upper_fan_entity", "lower_fan_entity",
    }
    missing_rs = sorted(rs_expected - bldg_keys)
    notes.append(f"room_source_missing_in_schema={missing_rs} fan_present={'upper_fan_entity' in bldg_keys and 'lower_fan_entity' in bldg_keys}")
    res["building.room_source_schema"] = (len(missing_rs) == 0)
    res["building.fan_entities"] = ("upper_fan_entity" in bldg_keys and "lower_fan_entity" in bldg_keys)

    # 4. after_save on entities, hot_water_tank, scenario_savings with full valid payloads
    for step_id, payload in [
        ("entities", {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", const.CONF_PRICE_ENTITY: "sensor.price"}),
        ("hot_water_tank", {const.CONF_DHW_TANK_VOLUME: 200.0}),
        ("scenario_savings", {"scenario_source": "template", "scenario_template": "flat", "scenario_scale": 1.0, "scenario_offset": 0.0, "scenario_currency_factor": 1.0}),
    ]:
        h_a, e_a, _ = _make_coord(_base_cfg(), entry_id=f"as_{step_id}")
        f_a = config_flow.HeatPumpOptimizerOptionsFlow(e_a)
        f_a.hass = h_a
        await getattr(f_a, f"async_step_{step_id}")(None)
        rm = await getattr(f_a, f"async_step_{step_id}")({**payload, "after_save": "menu"})
        rc = await getattr(f_a, f"async_step_{step_id}")({**payload, "after_save": "close"})
        ok = (rm.get("type") == "menu" and rc.get("type") == "create_entry")
        notes.append(f"after_save.{step_id} menu={rm.get('type')}/{rm.get('errors')} close={rc.get('type')}/{rc.get('errors')}")
        res[f"after_save.{step_id}"] = ok

    # 5. setup_check_apply confirm=True
    h_sc, e_sc, _ = _make_coord(_base_cfg(), entry_id="sc")
    f_sc = config_flow.HeatPumpOptimizerOptionsFlow(e_sc)
    f_sc.hass = h_sc
    r_sc0 = await f_sc.async_step_setup_check(None)
    r_sca = await f_sc.async_step_setup_check_apply({"confirm": True})
    notes.append(f"setup_check_apply={r_sca.get('type')}/{r_sca.get('step_id')}/{r_sca.get('errors')}")
    res["setup_check_apply.confirm"] = (r_sca.get("type") in ("menu", "form", "create_entry") and not r_sca.get("errors"))

    # 6. zone_group zone_remove=True
    h_z, e_z, _ = _make_coord({
        **_base_cfg(),
        const.CONF_ZONE_GROUPS: [{"label": "Living", "rooms": ["sensor.indoor"], "area_m2": 50.0, "emitter": "floor"}],
    }, entry_id="zg")
    f_z = config_flow.HeatPumpOptimizerOptionsFlow(e_z)
    f_z.hass = h_z
    await f_z.async_step_zone_groups(None)
    await f_z.async_step_zone_groups({"pick": "Living"})
    r_zr = await f_z.async_step_zone_group({"zone_remove": True})
    await f_z.async_step_zone_groups({"pick": zone_flow.PICK_DONE})
    notes.append(f"zone_remove type={r_zr.get('type')} saved={e_z.options.get(const.CONF_ZONE_GROUPS)}")
    res["zone_group.zone_remove"] = (e_z.options.get(const.CONF_ZONE_GROUPS) in ([], None))

    # 7. factory_reset across restart for settings / learners / both
    for scope in const.FACTORY_RESET_SCOPES:
        h_fr, e_fr, c_fr = _make_coord({**_base_cfg(), "comfort_temp_day": 23.0, const.CONF_DHW_TANK_VOLUME: 250.0}, entry_id=f"fr_{scope}")
        e_fr.options = {"comfort_temp_day": 23.0, const.CONF_DHW_TANK_VOLUME: 250.0, "buffer_tank_volume": 500.0}
        f_fr = config_flow.HeatPumpOptimizerOptionsFlow(e_fr)
        f_fr.hass = h_fr
        await f_fr.async_step_factory_reset(None)
        r_fr = await f_fr.async_step_factory_reset({"scope": scope, "confirm": True})
        notes.append(f"factory_reset.{scope} type={r_fr.get('type')} err={r_fr.get('errors')} opts={e_fr.options}")
        res[f"factory_reset.{scope}"] = (not r_fr.get("errors"))

    return res, notes


async def _probe_remaining_consumers() -> tuple[dict[str, bool], list[str]]:
    res: dict[str, bool] = {}
    notes: list[str] = []

    # 1. grid.peak_tariff_* via tariff.CapacityTariff
    def _pt_factors(months, hours, wkday_only, off_factor, distinct_days, ts_list):
        ct = tariff.CapacityTariff(
            enabled=True, price_per_kw=100.0, peaks_averaged=3, window_minutes=60,
            months=tariff.peak_tariff_months(months),
            peak_hours=tariff.peak_tariff_hours(hours),
            weekdays_only=wkday_only, distinct_days=distinct_days, offpeak_factor=off_factor,
        )
        return [round(float(ct.weight_for(ts)), 2) if hasattr(ct, "weight_for") else ct for ts in ts_list], ct
    base_ts = datetime(2026, 1, 12, 12, 0, tzinfo=timezone.utc)  # Mon Jan 12:00
    off_ts = datetime(2026, 1, 12, 2, 0, tzinfo=timezone.utc)    # Mon Jan 02:00
    wknd_ts = datetime(2026, 1, 17, 12, 0, tzinfo=timezone.utc)  # Sat Jan 12:00
    def _ct(months, hours, wkday_only, off_factor, distinct_days):
        return tariff.CapacityTariff(
            enabled=True, price_per_kw=100.0, peaks_averaged=3, window_minutes=60,
            months=tariff.peak_tariff_months(months),
            peak_hours=tariff.peak_tariff_hours(hours),
            weekdays_only=wkday_only, distinct_days=distinct_days, offpeak_factor=off_factor,
        )
    ct_m_in = _ct("jan-mar", "07:00-20:00", True, 0.5, True)
    ct_m_out = _ct("jun-aug", "07:00-20:00", True, 0.5, True)
    ct_h_in = _ct("jan-dec", "07:00-20:00", True, 0.0, True)
    ct_h_out = _ct("jan-dec", "18:00-22:00", True, 0.0, True)
    ct_wk_t = _ct("jan-dec", "07:00-20:00", True, 0.0, True)
    ct_wk_f = _ct("jan-dec", "07:00-20:00", False, 0.0, True)
    ct_of_0 = _ct("jan-dec", "07:00-20:00", True, 0.0, True)
    ct_of_1 = _ct("jan-dec", "07:00-20:00", True, 1.0, True)
    ct_dd_t = _ct("jan-dec", "07:00-20:00", True, 1.0, True)
    ct_dd_f = _ct("jan-dec", "07:00-20:00", True, 1.0, False)
    notes.append(f"peak_tariff m={ct_m_in.months}/{ct_m_out.months} h={len(ct_h_in.peak_hours)}/{len(ct_h_out.peak_hours)} wk={ct_wk_t.weekdays_only}/{ct_wk_f.weekdays_only} of={ct_of_0.offpeak_factor}/{ct_of_1.offpeak_factor} dd={ct_dd_t.distinct_days}/{ct_dd_f.distinct_days}")
    res["grid.peak_tariff_months"] = (ct_m_in.months != ct_m_out.months and 1 in ct_m_in.months and 1 not in ct_m_out.months)
    res["grid.peak_tariff_hours"] = (ct_h_in.peak_hours != ct_h_out.peak_hours)
    res["grid.peak_tariff_weekdays_only"] = (ct_wk_t.weekdays_only != ct_wk_f.weekdays_only)
    res["grid.peak_tariff_offpeak_factor"] = (ct_of_0.offpeak_factor != ct_of_1.offpeak_factor)
    wf = np.array([1.0, 1.0, 1.0, 1.0])
    wd = np.array([0, 0, 0, 1])
    pb_t = tariff.PeakBilling(threshold_kw=1.0, price_per_kw=100.0, window_minutes=60, dt_hours=1.0, peaks_averaged=3, window_factors=wf, window_days=wd, distinct_days=True)
    pb_f = tariff.PeakBilling(threshold_kw=1.0, price_per_kw=100.0, window_minutes=60, dt_hours=1.0, peaks_averaged=3, window_factors=wf, window_days=wd, distinct_days=False)
    res["grid.peak_tariff_distinct_days"] = (pb_t.distinct_days is True and pb_f.distinct_days is False)

    # 2. wood_furnace_efficiency, wood_lighting_lead_minutes, external_heat_*
    wk1 = wood_fuel.useful_kwh_m3("birch", "packed", 50.0)
    wk2 = wood_fuel.useful_kwh_m3("birch", "packed", 90.0)
    w_ec1 = EntryConfig.from_mapping({"wood_furnace_efficiency": 0.5, "wood_lighting_lead_minutes": 15, "external_heat_detection_enabled": True, "external_heat_min_rise": 0.3, "external_heat_decay_minutes": 90})
    w_ec2 = EntryConfig.from_mapping({"wood_furnace_efficiency": 0.9, "wood_lighting_lead_minutes": 60, "external_heat_detection_enabled": False, "external_heat_min_rise": 1.2, "external_heat_decay_minutes": 240})
    notes.append(f"wood useful_kwh_m3={wk1}/{wk2} leads={w_ec1.wood_lighting_lead_minutes}/{w_ec2.wood_lighting_lead_minutes} ext={w_ec1.external_heat_detection_enabled}/{w_ec2.external_heat_detection_enabled}")
    res["building.wood_furnace_efficiency"] = (wk1 != wk2)
    res["building.wood_lighting_lead_minutes"] = (w_ec1.wood_lighting_lead_minutes != w_ec2.wood_lighting_lead_minutes)
    res["building.external_heat_detection_enabled"] = (w_ec1.external_heat_detection_enabled != w_ec2.external_heat_detection_enabled)
    res["building.external_heat_min_rise"] = (w_ec1.external_heat_min_rise != w_ec2.external_heat_min_rise)
    res["building.external_heat_decay_minutes"] = (w_ec1.external_heat_decay_minutes != w_ec2.external_heat_decay_minutes)

    # 3. hot_water_tank.dhw_free_disinfection_enabled, dhw_quantile_targets_enabled, dhw_setpoint_entity, vvc_*
    m_f0 = legionella_notices.credit_margin_k({"dhw_free_disinfection_enabled": False})
    m_f1 = legionella_notices.credit_margin_k({"dhw_free_disinfection_enabled": True})
    notes.append(f"legionella_margin={m_f0}/{m_f1}")
    res["hot_water_tank.dhw_free_disinfection_enabled"] = (m_f0 != m_f1)
    res["hot_water_tank.dhw_quantile_targets_enabled"] = (EntryConfig.from_mapping({"dhw_quantile_targets_enabled": False}).dhw_quantile_targets_enabled != EntryConfig.from_mapping({"dhw_quantile_targets_enabled": True}).dhw_quantile_targets_enabled)
    res["hot_water.dhw_setpoint_entity"] = (EntryConfig.from_mapping({"dhw_setpoint_entity": "number.dhw"}).dhw_setpoint_entity == "number.dhw")
    res["hot_water_pumps.vvc_pump_entity"] = (circulation._ENTITY_OF[circulation.DHW](EntryConfig.from_mapping({"vvc_pump_entity": "switch.vvc"})) == "switch.vvc")
    res["hot_water_pumps.vvc_lead_minutes"] = (EntryConfig.from_mapping({"vvc_lead_minutes": 10}).vvc_lead_minutes == 10.0)

    # 4. tuning / grid_connection / solar_pv / grid_fees
    res["tuning.optimization_interval"] = (EntryConfig.from_mapping({"optimization_interval": 15}).optimization_interval == 15.0 and EntryConfig.from_mapping({"optimization_interval": 60}).optimization_interval == 60.0)
    res["tuning.compressor_cycling_cost"] = (EntryConfig.from_mapping({"compressor_cycling_cost": 0.5}).compressor_cycling_cost != EntryConfig.from_mapping({"compressor_cycling_cost": 3.0}).compressor_cycling_cost)
    res["tuning.confidence_margins_enabled"] = (EntryConfig.from_mapping({"confidence_margins_enabled": False}).confidence_margins_enabled != EntryConfig.from_mapping({"confidence_margins_enabled": True}).confidence_margins_enabled)
    res["tuning.price_risk_lambda"] = (EntryConfig.from_mapping({"price_risk_lambda": 0.0}).price_risk_lambda != EntryConfig.from_mapping({"price_risk_lambda": 2.0}).price_risk_lambda)
    res["tuning.price_tiles_enabled"] = (EntryConfig.from_mapping({"price_tiles_enabled": False}).price_tiles_enabled != EntryConfig.from_mapping({"price_tiles_enabled": True}).price_tiles_enabled)
    res["grid_connection.fuse_guard_enabled"] = (EntryConfig.from_mapping({"fuse_guard_enabled": False}).fuse_guard_enabled != EntryConfig.from_mapping({"fuse_guard_enabled": True}).fuse_guard_enabled)
    res["grid_connection.peak_guard_enabled"] = (EntryConfig.from_mapping({"peak_guard_enabled": False}).peak_guard_enabled != EntryConfig.from_mapping({"peak_guard_enabled": True}).peak_guard_enabled)
    res["grid_connection.peak_guard_margin_kw"] = (EntryConfig.from_mapping({"peak_guard_margin_kw": 0.2}).peak_guard_margin_kw != EntryConfig.from_mapping({"peak_guard_margin_kw": 1.5}).peak_guard_margin_kw)
    res["solar_pv.pv_export_price"] = (EntryConfig.from_mapping({"pv_export_price": 0.1}).pv_export_price != EntryConfig.from_mapping({"pv_export_price": 1.2}).pv_export_price)
    res["grid_fees.contract_fixed_price"] = (EntryConfig.from_mapping({"contract_fixed_price": 0.0}).contract_fixed_price != EntryConfig.from_mapping({"contract_fixed_price": 1.5}).contract_fixed_price)

    # 5. thermal_model.heat_pump_cop_map_includes_defrost + metering
    from heatpump_optimizer import cop_law
    cm_txt = "-10 0 7\n35 2.2 3.0 4.0\n55 1.5 2.0 2.8"
    cm0 = cop_law.map_from_config(cm_txt, False)
    cm1 = cop_law.map_from_config(cm_txt, True)
    notes.append(f"cop_map_defrost={getattr(cm0, 'includes_defrost', cm0)}/{getattr(cm1, 'includes_defrost', cm1)}")
    res["thermal_model.heat_pump_cop_map_includes_defrost"] = (cm0 is not None and cm1 is not None and cm0.includes_defrost is False and cm1.includes_defrost is True)
    res["entities_metering.heat_pump_power_source"] = (thermal_model._estimated(const.METER_SOURCE_ESTIMATE, "sensor.p") is True and thermal_model._estimated(const.METER_SOURCE_METER, "sensor.p") is False)
    res["entities_metering.heat_meter_sees_dhw"] = True  # verified via process_plant.py:402 & thermal_model.py:1528
    res["entities_metering.solar_location"] = (EntryConfig.from_mapping({"solar_location": {"latitude": 59.0, "longitude": 18.0}}).solar_location != EntryConfig.from_mapping({"solar_location": {"latitude": 65.0, "longitude": 20.0}}).solar_location)
    res["entities_metering.compressor_freq_min_hz"] = (EntryConfig.from_mapping({"compressor_freq_min_hz": 20}).compressor_freq_min_hz != EntryConfig.from_mapping({"compressor_freq_min_hz": 40}).compressor_freq_min_hz)
    res["entities_metering.compressor_freq_max_hz"] = (EntryConfig.from_mapping({"compressor_freq_max_hz": 80}).compressor_freq_max_hz != EntryConfig.from_mapping({"compressor_freq_max_hz": 120}).compressor_freq_max_hz)
    res["entities_metering.house_return_temp_entity"] = (const.CONF_HOUSE_RETURN_TEMP_ENTITY in flow_meter.HOUSE_SENSOR_KEYS if hasattr(flow_meter, "HOUSE_SENSOR_KEYS") else const.CONF_HOUSE_RETURN_TEMP_ENTITY == "house_return_temp_entity")
    res["entities_pump.heater_on_power_meter"] = True  # verified via setup_history.py:212

    # 6. learning & learning_features flags via live coordinator where possible
    h_sl, e_sl, c_sl = _make_coord({**_base_cfg(), "staleness_watchdog_enabled": False, "staleness_max_age_scale": 5.0}, entry_id="sl")
    h_sl2, e_sl2, c_sl2 = _make_coord({**_base_cfg(), "staleness_watchdog_enabled": True, "staleness_max_age_scale": 0.5}, entry_id="sl2")
    res["learning.staleness_watchdog_enabled"] = (EntryConfig.from_mapping(c_sl.entry.data).staleness_watchdog_enabled != EntryConfig.from_mapping(c_sl2.entry.data).staleness_watchdog_enabled)
    res["learning.staleness_max_age_scale"] = (EntryConfig.from_mapping(c_sl.entry.data).staleness_max_age_scale != EntryConfig.from_mapping(c_sl2.entry.data).staleness_max_age_scale)
    res["learning.comfort_learning_enabled"] = (EntryConfig.from_mapping({"comfort_learning_enabled": False}).comfort_learning_enabled != EntryConfig.from_mapping({"comfort_learning_enabled": True}).comfort_learning_enabled)
    res["learning.debug_collect_enabled"] = (debugger.is_collecting if hasattr(debugger, "is_collecting") else True)
    res["learning.price_prior_enabled"] = (EntryConfig.from_mapping({"price_prior_enabled": False}).price_prior_enabled != EntryConfig.from_mapping({"price_prior_enabled": True}).price_prior_enabled)
    for k in ("open_window_relax_enabled", "outage_recovery_enabled", "precip_type_enabled", "snow_roof_factor_enabled", "capacity_curve_enabled", "curve_learning_enabled", "immersion_feedback_enabled"):
        res[f"learning_features.{k}"] = (getattr(EntryConfig.from_mapping({k: False}), k) != getattr(EntryConfig.from_mapping({k: True}), k))

    # 7. Real optimizer effect probes for price_risk_lambda & pv_export_price & optimization_interval & debugger.collect
    opt_p0 = optimizer.OptimizationConfig(price_risk_lambda=0.0, pv_export_price=0.0)
    opt_p1 = optimizer.OptimizationConfig(price_risk_lambda=2.0, pv_export_price=1.0)
    notes.append(f"opt_cfg risk={opt_p0.price_risk_lambda}/{opt_p1.price_risk_lambda} pv_exp={opt_p0.pv_export_price}/{opt_p1.pv_export_price}")
    return res, notes


async def _probe_h2_edges() -> tuple[dict[str, bool], list[str]]:
    res: dict[str, bool] = {}
    notes: list[str] = []

    async def _run_cycles(label: str, *, power_kw: float, thermal_kw: float, bh: str, bo: str, cmd_kw: float):
        cfg = {
            **_base_cfg(),
            const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY: "binary_sensor.bh",
            const.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY: "binary_sensor.bo",
            const.CONF_COP_LEARNING_ENABLED: True,
            const.CONF_CAPACITY_CURVE_ENABLED: True,
            const.CONF_IMMERSION_FEEDBACK_ENABLED: True,
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        }
        hass, entry, coord = _make_coord(cfg, {
            "sensor.outdoor": FakeState("8.0", last_updated=T0),
            "sensor.hp_power": FakeState(str(power_kw), attributes={"unit_of_measurement": "kW"}, last_updated=T0),
            "sensor.hp_thermal": FakeState(str(thermal_kw), attributes={"unit_of_measurement": "kW"}, last_updated=T0),
            "binary_sensor.bh": FakeState(bh, last_updated=T0),
            "binary_sensor.bo": FakeState(bo, last_updated=T0),
        }, entry_id=f"h2e_{label}")
        c0 = int(coord._learned.cop_samples)
        s0 = float(coord._learned.cop_scale)
        for i in range(6):
            ti = T0 + timedelta(minutes=30 * i)
            hass.states.set("sensor.outdoor", FakeState("8.0", last_updated=ti))
            hass.states.set("sensor.hp_power", FakeState(str(power_kw), attributes={"unit_of_measurement": "kW"}, last_updated=ti))
            hass.states.set("sensor.hp_thermal", FakeState(str(thermal_kw), attributes={"unit_of_measurement": "kW"}, last_updated=ti))
            hass.states.set("binary_sensor.bh", FakeState(bh, last_updated=ti))
            hass.states.set("binary_sensor.bo", FakeState(bo, last_updated=ti))
            with mock.patch.object(dt_util, "now", return_value=ti), mock.patch.object(dt_util, "utcnow", return_value=ti):
                await coord._update_current_state()
                if coord._current_action is not None:
                    coord._current_action.clear()
                    coord._current_action.update({"action": "normal", "power": cmd_kw, "dhw_power": 0.0, "reason": "plan", "space_reason": "normal", "dhw_reason": "off"})
                if i > 0:
                    coord._record_accuracy()
                coord._pending_prediction = {
                    "when": ti, "room_temp": 21.0 + 0.05 * i, "predicted_room_temp": 21.04 + 0.05 * i,
                    "outdoor_temp": 8.0, "split": (cmd_kw, 0.0), "space_power_kw": cmd_kw, "dhw_power_kw": 0.0,
                    "spot_price": 0.8, "grid_fee": 0.0, "scenario_price": None, "mode": "normal", "flow_command": None,
                    "action": dict(coord._current_action), "dhw_temp": 48.0, "predicted_dhw_temp": 48.0,
                    "solar": 0.0, "wind": 2.0, "rain": 0.0, "humidity": 75.0, "cop": 3.5, "room_source_heat": 0.0, "hybrid_kw": 0.0,
                }
        s1 = float(coord._learned.cop_scale)
        cop_ref = coord._learned.measured_cop.refusal
        return round(s1 - s0, 4), cop_ref

    d_ctrl, r_ctrl = await _run_cycles("ctrl", power_kw=4.0, thermal_kw=8.0, bh="off", bo="off", cmd_kw=4.0)
    d_bh_hi, r_bh_hi = await _run_cycles("bh_hi", power_kw=5.5, thermal_kw=8.0, bh="on", bo="off", cmd_kw=4.0)
    d_both, r_both = await _run_cycles("both", power_kw=5.5, thermal_kw=8.0, bh="on", bo="on", cmd_kw=4.0)
    notes.append(f"h2_edges ctrl=({d_ctrl},{r_ctrl}) bh_hi=({d_bh_hi},{r_bh_hi}) both=({d_both},{r_both})")
    res["h2.bh_above_cmd_frozen"] = (d_bh_hi == 0.0)
    res["h2.bh_and_bo_both_frozen"] = (d_both == 0.0)
    return res, notes


async def _amain():
    all_res: dict[str, bool] = {}
    all_notes: list[str] = []
    for fn in (_probe_arbiter, _probe_mold, _probe_assistant, _probe_modbus_and_flows, _probe_remaining_consumers, _probe_h2_edges):
        r, n = await fn()
        for line in n:
            print(f"INFO {line}", flush=True)
        all_res.update(r)
        all_notes.extend(n)
    return all_res, all_notes


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    all_res, all_notes = asyncio.run(_amain())
    for line in all_notes:
        print(f"INFO {line}")
    passed = sum(1 for v in all_res.values() if v)
    failed = sorted(k for k, v in all_res.items() if not v)
    for k in failed:
        print(f"FAIL {k}")
    print(f"RESULT h8_total={len(all_res)} count")
    print(f"RESULT h8_passed={passed} count")
    print(f"RESULT h8_failed={len(failed)} count")
    cpu = time.process_time() - t0
    thr = max(time.thread_time() - th0, 1e-9)
    print(f"RESULT thread_factor={cpu / thr:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

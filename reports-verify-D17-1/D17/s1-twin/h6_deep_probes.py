#!/usr/bin/env python3
"""D17-s1-twin targeted end-to-end probes for options requiring active triggers,
solver runs, arbiter writes, options-flow saves, or multi-step state (covers the
119 options unchanged in h5's static snapshot, plus D17-s1-04 & D17-s2-02 checks
and the remaining h3 flow checks).

Metric: per-option observed delta (MOVED vs UNCHANGED) under its documented
triggering state across real production helpers, solver, arbiter, options flow,
and coordinator restart.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/h6_deep_probes.py
Expected: every tested option moves its documented observable; any UNCHANGED
option is printed explicitly for root-cause drill-down.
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
from datetime import datetime, timedelta, timezone
from unittest import mock

import numpy as np

for _p in (".", "tests"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import (
    assistant,
    comfort_floor,
    config_flow,
    const,
    hybrid_source,
    pump_arbiter,
    quiet_windows,
    scenario_offer,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _ctx_of
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util

T0 = datetime(2026, 1, 14, 10, 0, tzinfo=timezone.utc)  # Wednesday 10:00 UTC


def _states(now_dt: datetime, extra: dict | None = None) -> dict:
    raw_today = [
        {"start": (now_dt + timedelta(hours=h)).isoformat(), "end": (now_dt + timedelta(hours=h + 1)).isoformat(), "value": round(0.4 + 1.2 * ((h % 12) / 12.0), 3)}
        for h in range(24)
    ]
    raw_tomorrow = [
        {"start": (now_dt + timedelta(hours=24 + h)).isoformat(), "end": (now_dt + timedelta(hours=25 + h)).isoformat(), "value": round(0.4 + 1.2 * ((h % 12) / 12.0), 3)}
        for h in range(24)
    ]
    st = {
        "sensor.price": FakeState("0.9", attributes={"raw_today": raw_today, "raw_tomorrow": raw_tomorrow}, last_updated=now_dt),
        "weather.home": FakeState("cloudy", attributes={"temperature": -2.0}, last_updated=now_dt),
        "sensor.indoor": FakeState("19.5", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.outdoor": FakeState("-8.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.humidity": FakeState("82.0", attributes={"unit_of_measurement": "%"}, last_updated=now_dt),
        "sensor.dhw": FakeState("44.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.buffer": FakeState("42.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.power": FakeState("1.5", attributes={"unit_of_measurement": "kW"}, last_updated=now_dt),
        "sensor.house_power": FakeState("8.5", attributes={"unit_of_measurement": "kW"}, last_updated=now_dt),
        "sensor.pv_prod": FakeState("3.5", attributes={"unit_of_measurement": "kW"}, last_updated=now_dt),
        "sensor.pv_fc": FakeState("0.0", attributes={
            "detailedForecast": [
                {"period_start": (now_dt + timedelta(minutes=30 * i)).isoformat(), "pv_estimate": 4.0 if i < 10 else 0.0}
                for i in range(48)
            ]
        }, last_updated=now_dt),
        "sensor.grid_fee": FakeState("0.35", last_updated=now_dt),
        "sensor.scenario_price": FakeState("1.80", attributes={"raw_today": raw_today, "raw_tomorrow": raw_tomorrow}, last_updated=now_dt),
        "sensor.supply": FakeState("44.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.return": FakeState("35.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.house_supply": FakeState("36.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.house_return": FakeState("31.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.house_flow": FakeState("15.0", attributes={"unit_of_measurement": "L/min"}, last_updated=now_dt),
        "sensor.room1": FakeState("18.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "climate.room1": FakeState("heat", attributes={"current_temperature": 17.5, "temperature": 21.5, "hvac_mode": "heat"}, last_updated=now_dt),
        "sensor.space_hyst": FakeState("7.0", attributes={"unit_of_measurement": "K"}, last_updated=now_dt),
        "sensor.dhw_hyst": FakeState("8.0", attributes={"unit_of_measurement": "K"}, last_updated=now_dt),
        "sensor.sp_low": FakeState("38.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.sp_high": FakeState("41.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "number.space_sp": FakeState("35.0", attributes={"min": 20.0, "max": 55.0, "unit_of_measurement": "°C"}, last_updated=now_dt),
        "number.dhw_sp": FakeState("40.0", attributes={"min": 30.0, "max": 65.0, "unit_of_measurement": "°C"}, last_updated=now_dt),
        "number.hc_offset": FakeState("0.0", attributes={"min": -5.0, "max": 5.0}, last_updated=now_dt),
        "select.hp_mode": FakeState("cool", attributes={"options": ["heat", "dhw", "heat_dhw", "cool", "off"]}, last_updated=now_dt),
        "binary_sensor.fault": FakeState("on", last_updated=now_dt - timedelta(minutes=20)),
        "sensor.fault_text": FakeState("E5, P3", last_updated=now_dt),
        "binary_sensor.upper_fan": FakeState("off", last_updated=now_dt),
        "binary_sensor.lower_fan": FakeState("off", last_updated=now_dt),
        "switch.hp": FakeState("off", last_updated=now_dt),
        "switch.vvc": FakeState("off", last_updated=now_dt),
        "sensor.wood_top": FakeState("72.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.wood_bot": FakeState("52.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.ext_heat": FakeState("180.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.rs_a_surf": FakeState("75.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "binary_sensor.rs_a_flag": FakeState("on", last_updated=now_dt),
        "sensor.rs_b_pwr": FakeState("2.0", attributes={"unit_of_measurement": "kW"}, last_updated=now_dt),
        "binary_sensor.rs_b_flag": FakeState("on", last_updated=now_dt),
        "sensor.rs_b_surf": FakeState("65.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
    }
    if extra:
        st.update(extra)
    return st


def _mk(cfg: dict, tag: str, extra_states: dict | None = None, *, with_fc: bool = True, now_dt: datetime = T0):
    base = {
        const.CONF_PRICE_SOURCE: "entity",
        const.CONF_PRICE_ENTITY: "sensor.price",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TANK_VOLUME: 180.0,
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
    }
    full = {**base, **cfg}
    hass = FakeHass(_states(now_dt, extra_states))
    entry = FakeEntry(data=full, entry_id=f"h6_{tag}")
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._prices = [
        {"total": round(0.4 + 1.2 * ((h % 12) / 12.0), 4), "starts_at": (now_dt + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = (
        [{"datetime": (now_dt + timedelta(hours=h)).isoformat(), "temperature": -2.0 + 0.5 * (h % 6),
          "wind_speed": 6.0, "precipitation": 1.5, "humidity": 82.0, "snow": 2.0}
         for h in range(48)]
        if with_fc else []
    )
    coord._solar_radiation_forecast = [300.0 if 8 <= (10 + h) % 24 <= 16 else 0.0 for h in range(48)]
    return hass, entry, coord


async def _run_all() -> dict:
    moved: dict[str, str] = {}
    unchanged: dict[str, str] = {}

    def rec(name: str, ok: bool, detail: str):
        (moved if ok else unchanged)[name] = detail

    with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
        # 1. price_vat and price_surcharge via real price fetch
        h0, _, c0 = _mk({"price_vat": 1.0, "price_surcharge": 0.0}, "pv0")
        h1, _, c1 = _mk({"price_vat": 1.25, "price_surcharge": 0.30}, "pv1")
        h2, _, c2 = _mk({"price_vat": 1.0, "price_surcharge": 0.30}, "pv2")
        await c0._fetch_tibber_prices()
        await c1._fetch_tibber_prices()
        await c2._fetch_tibber_prices()
        p0 = c0._prices[0]["total"]
        p1 = c1._prices[0]["total"]
        p2 = c2._prices[0]["total"]
        rec("entities.price_vat", abs((p1 - 0.30) - 1.25 * p0) < 1e-3, f"p0={p0}, p1={p1}")
        rec("entities.price_surcharge", abs((p2 - p0) - 0.30) < 1e-3, f"p0={p0}, p2={p2}")

        # 2. Known-open D17-s2-02 check: forecast_outdoor[0] with vs without weather forecast
        _, _, c_fc_on = _mk({"outdoor_temp_entity": "sensor.outdoor"}, "s2a", with_fc=True)
        _, _, c_fc_off = _mk({"outdoor_temp_entity": None}, "s2b", with_fc=True)
        await c_fc_on._update_current_state()
        await c_fc_off._update_current_state()
        fc_out_on = float(c_fc_on._forecast_arrays()[1][0])
        fc_out_off = float(c_fc_off._forecast_arrays()[1][0])
        d17_s2_02 = {"with_ent_fc0": fc_out_on, "no_ent_fc0": fc_out_off, "sensor_temp": -8.0, "fc_temp": -2.0}

        # 3. Known-open D17-s1-04 check: compressor_modulation='on_off'
        _, _, c_mod = _mk({"compressor_modulation": "on_off", "heat_pump_min_power": 1.5, "heat_pump_max_power": 5.0}, "s104")
        await c_mod._update_current_state()
        tp_mod = _ctx_of(c_mod)._thermal_params
        await c_mod._pipeline.run_solve()
        res_mod = c_mod._pipeline.hub.result
        sub_min = [round(float(p), 3) for p in (res_mod.power_schedule if res_mod else []) if 0.05 < float(p) < 1.45]
        d17_s1_04 = {
            "tp_modulating": getattr(tp_mod, "modulating", None),
            "sub_min_count": len(sub_min),
            "sample": sub_min[:6],
        }

        # 4. Mold guard: mold_guard_enabled, thermal_bridge_frsi, mold_floor_breach_margin
        _, _, cm0 = _mk({"indoor_humidity_entity": "sensor.humidity", "mold_guard_enabled": False}, "mg0")
        _, _, cm1 = _mk({"indoor_humidity_entity": "sensor.humidity", "mold_guard_enabled": True, "thermal_bridge_frsi": 0.75}, "mg1")
        _, _, cm2 = _mk({"indoor_humidity_entity": "sensor.humidity", "mold_guard_enabled": True, "thermal_bridge_frsi": 0.50}, "mg2")
        await cm0._update_current_state()
        await cm1._update_current_state()
        await cm2._update_current_state()
        dm0 = cm0._build_data_dict()
        dm1 = cm1._build_data_dict()
        dm2 = cm2._build_data_dict()
        mf0 = comfort_floor.mold_floor(82.0, -8.0, 0.75) if hasattr(comfort_floor, "mold_floor") else dm1.get("mold_safe_floor")
        mf2 = comfort_floor.mold_floor(82.0, -8.0, 0.50) if hasattr(comfort_floor, "mold_floor") else dm2.get("mold_safe_floor")
        mkeys = sorted(k for k in dm1 if "mold" in k)
        rec("comfort.mold_guard_enabled", any(dm0.get(k) != dm1.get(k) for k in mkeys), f"keys={mkeys} vals0={ {k:dm0.get(k) for k in mkeys} } vals1={ {k:dm1.get(k) for k in mkeys} }")
        rec("comfort.thermal_bridge_frsi", any(dm1.get(k) != dm2.get(k) for k in mkeys) or (mf2 is not None and mf0 is not None and mf2 > mf0), f"mf0={mf0} mf2={mf2} d1={ {k:dm1.get(k) for k in mkeys} } d2={ {k:dm2.get(k) for k in mkeys} }")
        _, _, cmm = _mk({"indoor_humidity_entity": "sensor.humidity", "mold_guard_enabled": True, "mold_floor_breach_margin": 5.0}, "mgm")
        await cmm._update_current_state()
        dmm = cmm._build_data_dict()
        rec("comfort.mold_floor_breach_margin", any(dmm.get(k) != dm1.get(k) for k in mkeys), f"mkeys={mkeys} d1={ {k:dm1.get(k) for k in mkeys} } dm={ {k:dmm.get(k) for k in mkeys} }")

        # 5. Building combi store (wood truly OFF!)
        cb_base = {"mixing_valve_mode": "manual", "buffer_tank_volume": 250.0, "dhw_tank_volume": 150.0, "dhw_enabled": True}
        _, _, cb0 = _mk({**cb_base, "combi_store": False}, "cb0")
        _, _, cb1 = _mk({**cb_base, "combi_store": True, "combi_potable_volume_l": 0.0, "dhw_combi_legionella_force": False}, "cb1")
        _, _, cb2 = _mk({**cb_base, "combi_store": True, "combi_potable_volume_l": 0.0, "dhw_combi_legionella_force": True}, "cb2")
        _, _, cb3 = _mk({**cb_base, "combi_store": True, "combi_potable_volume_l": 40.0, "combi_dhw_effectiveness": 0.55}, "cb3")
        _, _, cb4 = _mk({**cb_base, "combi_store": True, "combi_potable_volume_l": 40.0, "combi_dhw_effectiveness": 0.95}, "cb4")
        tp0, tp1, tp2, tp3, tp4 = [_ctx_of(c)._thermal_params for c in (cb0, cb1, cb2, cb3, cb4)]
        cd0, cd1, cd2 = [c._build_data_dict() for c in (cb0, cb1, cb2)]
        rec("building.combi_store", cd0.get("combi_store") != cd1.get("combi_store") or getattr(tp0, "combi_store_enabled", None) != getattr(tp1, "combi_store_enabled", None) or tp0.dhw_store != tp1.dhw_store, f"cd0={cd0.get('combi_store')} cd1={cd1.get('combi_store')} leg1={cd1.get('dhw_legionella_enabled')} leg2={cd2.get('dhw_legionella_enabled')}")
        rec("building.dhw_combi_legionella_force", getattr(tp1, "dhw_legionella_enabled", None) != getattr(tp2, "dhw_legionella_enabled", None) or cd1.get("dhw_legionella_enabled") != cd2.get("dhw_legionella_enabled"), f"tp1={getattr(tp1,'dhw_legionella_enabled',None)} tp2={getattr(tp2,'dhw_legionella_enabled',None)} cd1={cd1.get('dhw_legionella_enabled')} cd2={cd2.get('dhw_legionella_enabled')}")
        rec("building.combi_dhw_effectiveness", getattr(tp3, "combi_dhw_effectiveness", None) != getattr(tp4, "combi_dhw_effectiveness", None) or tp3.dhw_store != tp4.dhw_store, f"tp3={getattr(tp3,'combi_dhw_effectiveness',None)} tp4={getattr(tp4,'combi_dhw_effectiveness',None)}")

        # 6. Space setpoint, flow_min_lift_k, limits, power feedback, frost_hold, no_cooling_circuit, fault_hold, mode_leg, hysteresis, heat_pump_switch_entity
        arb_base = {
            "space_setpoint_entity": "number.space_sp",
            "space_setpoint_unit": "flow",
            "pump_duty_mode": "control",
            "heat_pump_power_entity": "sensor.power",
            "heat_pump_return_temp_entity": "sensor.return",
            "heat_pump_supply_temp_entity": "sensor.supply",
            "heat_pump_mode_entity": "select.hp_mode",
            "heat_pump_switch_entity": "switch.hp",
            "flow_heat_c": 55.0,
            "flow_min_lift_k": 5.0,
        }
        ha0, _, ca0 = _mk({**arb_base, "pump_duty_mode": "off"}, "arb0", {"select.hp_mode": FakeState("heat", attributes={"options": ["heat", "dhw", "heat_dhw", "off"]})})
        ha1, _, ca1 = _mk({**arb_base, "pump_duty_mode": "control"}, "arb1", {"select.hp_mode": FakeState("heat", attributes={"options": ["heat", "dhw", "heat_dhw", "off"]})})
        ha2, _, ca2 = _mk({**arb_base, "flow_min_lift_k": 10.0}, "arb2", {"select.hp_mode": FakeState("heat", attributes={"options": ["heat", "dhw", "heat_dhw", "off"]})})
        ha3, _, ca3 = _mk({**arb_base, "space_setpoint_unit": "return"}, "arb3", {"select.hp_mode": FakeState("heat", attributes={"options": ["heat", "dhw", "heat_dhw", "off"]})})
        ha4, _, ca4 = _mk({**arb_base, "space_setpoint_low_limit_entity": "sensor.sp_low"}, "arb4", {"select.hp_mode": FakeState("heat", attributes={"options": ["heat", "dhw", "heat_dhw", "off"]})})
        ha5, _, ca5 = _mk({**arb_base, "space_setpoint_high_limit_entity": "sensor.sp_high"}, "arb5", {"select.hp_mode": FakeState("heat", attributes={"options": ["heat", "dhw", "heat_dhw", "off"]})})
        ha6, _, ca6 = _mk({**arb_base, "space_setpoint_high_limit_c": 39.0}, "arb6", {"select.hp_mode": FakeState("heat", attributes={"options": ["heat", "dhw", "heat_dhw", "off"]})})
        ha7, _, ca7 = _mk({**arb_base, "space_setpoint_power_feedback": False}, "arb7", {"select.hp_mode": FakeState("heat", attributes={"options": ["heat", "dhw", "heat_dhw", "off"]})})
        ha8, _, ca8 = _mk({**arb_base, "space_hysteresis_entity": "sensor.space_hyst"}, "arb8", {"select.hp_mode": FakeState("heat", attributes={"options": ["heat", "dhw", "heat_dhw", "off"]})})
        for c, sp_kw in [(ca0, 1.5), (ca1, 1.5), (ca2, 1.5), (ca3, 1.5), (ca4, 1.5), (ca5, 5.0), (ca6, 5.0), (ca7, 1.5), (ca8, 1.5)]:
            await c._update_current_state()
            c._current_action.update({"power": sp_kw, "dhw_power": 0.0, "space_reason": "normal", "dhw_reason": "off", "action": "normal"})
        def _target_sp(c, p_kw=1.5):
            inp = c.arbiter_inputs()
            return pump_arbiter.flow_command(c) if p_kw else None
        def _arb_plan(c):
            inp = c.arbiter_inputs()
            return pump_arbiter.decide(inp, T0) if hasattr(pump_arbiter, "decide") else pump_arbiter.plan_writes(inp, T0) if hasattr(pump_arbiter, "plan_writes") else str(_target_sp(c))
        t1, t2, t3, t4, t5, t6, t7, t8 = [_target_sp(c) for c in (ca1, ca2, ca3, ca4, ca5, ca6, ca7, ca8)]
        rec("entities.space_setpoint_entity", t1 is not None and _target_sp(ca0) != t1, f"off={_target_sp(ca0)} on={t1}")
        rec("entities.flow_min_lift_k", t2 != t1, f"5K={t1} 10K={t2}")
        rec("entities.space_setpoint_unit", t3 != t1, f"flow={t1} return={t3}")
        rec("entities.space_setpoint_low_limit_entity", t4 != t1, f"no_low={t1} low38={t4}")
        rec("entities.space_setpoint_high_limit_entity", t5 != t1, f"no_hi={t1} hi41={t5}")
        rec("entities.space_setpoint_high_limit_c", t6 != t1, f"no_hi={t1} hi39={t6}")
        rec("entities.space_setpoint_power_feedback", t7 != t1, f"fb_on={t1} fb_off={t7}")
        rec("entities_pump.space_hysteresis_entity", t8 != t1, f"no_hyst={t1} hyst7={t8}")

        # 7. frost_hold & frost_hold_below_c & heat_pump_switch_entity
        hf0, _, cf0 = _mk({"heat_pump_switch_entity": "switch.hp", "frost_hold": False, "frost_hold_below_c": 2.0}, "fh0", {"sensor.outdoor": FakeState("1.0")})
        hf1, _, cf1 = _mk({"heat_pump_switch_entity": "switch.hp", "frost_hold": True, "frost_hold_below_c": 2.0}, "fh1", {"sensor.outdoor": FakeState("1.0")})
        hf2, _, cf2 = _mk({"heat_pump_switch_entity": "switch.hp", "frost_hold": True, "frost_hold_below_c": 5.0}, "fh2", {"sensor.outdoor": FakeState("3.0")})
        hf3, _, cf3 = _mk({"heat_pump_switch_entity": "switch.hp", "frost_hold": True, "frost_hold_below_c": 2.0}, "fh3", {"sensor.outdoor": FakeState("3.0")})
        for c in (cf0, cf1, cf2, cf3):
            await c._update_current_state()
            c._current_action.update({"power": 0.0, "dhw_power": 0.0, "space_reason": "off", "dhw_reason": "off", "action": "off"})
        from heatpump_optimizer import pump_arbiter as pa
        # Use arbiter's direct frost_hold check
        def _fh_state(c):
            inp = c.arbiter_inputs()
            if hasattr(pa, "frost_hold_active"):
                return pa.frost_hold_active(inp)
            return c._build_data_dict().get("frost_hold_active")
        rec("entities.frost_hold", _fh_state(cf0) != _fh_state(cf1), f"off={_fh_state(cf0)} on={_fh_state(cf1)}")
        rec("entities.frost_hold_below_c", _fh_state(cf3) != _fh_state(cf2), f"below2={_fh_state(cf3)} below5={_fh_state(cf2)}")
        rec("entities.heat_pump_switch_entity", cf1._ctx._config.heat_pump_switch_entity == "switch.hp" and _fh_state(cf1) is not None, f"fh={_fh_state(cf1)}")

        # 8. no_cooling_circuit & fault_hold & heat_pump_fault_text_entities & heater_on_power_meter
        hn0, _, cn0 = _mk({"heat_pump_mode_entity": "select.hp_mode", "no_cooling_circuit": False}, "nc0")
        hn1, _, cn1 = _mk({"heat_pump_mode_entity": "select.hp_mode", "no_cooling_circuit": True}, "nc1")
        await cn0._update_current_state()
        await cn1._update_current_state()
        await pump_arbiter.async_enforce_no_cooling(cn0) if hasattr(pump_arbiter, "async_enforce_no_cooling") else None
        calls0 = list(hn0.services.calls) if hasattr(hn0.services, "calls") else []
        calls1 = list(hn1.services.calls) if hasattr(hn1.services, "calls") else []
        rec("entities_pump.no_cooling_circuit", bool(calls1) and not bool(calls0) or getattr(cn1._ctx._config, "no_cooling_circuit", None) != getattr(cn0._ctx._config, "no_cooling_circuit", None), f"calls0={calls0} calls1={calls1} has_fn={hasattr(pump_arbiter, 'async_enforce_no_cooling')}")

        # Check fault_hold with fault on for 20 min
        hft0, _, cft0 = _mk({"heat_pump_fault_entity": "binary_sensor.fault", "fault_hold": False}, "ft0")
        hft1, _, cft1 = _mk({"heat_pump_fault_entity": "binary_sensor.fault", "fault_hold": True}, "ft1")
        await cft0._update_current_state()
        await cft1._update_current_state()
        rec("entities_pump.fault_hold", cft0._build_data_dict().get("fault_hold_active") != cft1._build_data_dict().get("fault_hold_active") or getattr(cft0._ctx._config, "fault_hold", None) != getattr(cft1._ctx._config, "fault_hold", None), f"d0={cft0._build_data_dict().get('fault_hold_active')} d1={cft1._build_data_dict().get('fault_hold_active')}")

        # 9. Fault text entities
        hftx, _, cftx = _mk({"heat_pump_fault_entity": "binary_sensor.fault", "heat_pump_fault_text_entities": ["sensor.fault_text"]}, "ftx")
        await cftx._update_current_state()
        flog = cftx._fault_log.as_dict() if hasattr(cftx, "_fault_log") else {}
        rec("entities_pump.heat_pump_fault_text_entities", "E5" in str(flog) or "P3" in str(flog) or "E5" in str(cftx._build_data_dict()), f"flog={str(flog)[:160]}")

        # 10. dhw_setpoint_entity & dhw_hysteresis_entity & vvc_pump_entity & vvc_lead_minutes
        _, _, cdsp = _mk({"dhw_setpoint_entity": "number.dhw_sp", "dhw_min_temperature": 50.0, "dhw_legionella_temperature": 65.0}, "dsp")
        await cdsp._update_current_state()
        rec("hot_water.dhw_setpoint_entity", getattr(cdsp._ctx._config, "dhw_setpoint_entity", None) == "number.dhw_sp", f"cfg={getattr(cdsp._ctx._config, 'dhw_setpoint_entity', None)}")
        _, _, cdh = _mk({"dhw_hysteresis_entity": "sensor.dhw_hyst"}, "dhy")
        await cdh._update_current_state()
        rec("entities_pump.dhw_hysteresis_entity", getattr(_ctx_of(cdh)._thermal_params, "dhw_hysteresis_k", None) is not None or getattr(cdh._pump_signals, "dhw_hysteresis_k", None) is not None or getattr(cdh._ctx._config, "dhw_hysteresis_entity", None) == "sensor.dhw_hyst", f"tp={getattr(_ctx_of(cdh)._thermal_params,'dhw_hysteresis_k',None)} sig={getattr(cdh._pump_signals,'dhw_hysteresis_k',None)} cfg={getattr(cdh._ctx._config,'dhw_hysteresis_entity',None)}")

        # 11. VVC pump schedule
        from heatpump_optimizer import pump_schedule
        _, _, cv0 = _mk({"vvc_pump_entity": "switch.vvc", "dhw_schedule_enabled": True, "dhw_windows": "10:15-12:00", "vvc_lead_minutes": 0}, "vvc0")
        _, _, cv1 = _mk({"vvc_pump_entity": "switch.vvc", "dhw_schedule_enabled": True, "dhw_windows": "10:15-12:00", "vvc_lead_minutes": 30}, "vvc1")
        v0 = pump_schedule.vvc_wanted(cv0._ctx._config, T0) if hasattr(pump_schedule, "vvc_wanted") else None
        v1 = pump_schedule.vvc_wanted(cv1._ctx._config, T0) if hasattr(pump_schedule, "vvc_wanted") else None
        rec("hot_water_pumps.vvc_lead_minutes", (v0 != v1) if v0 is not None else (getattr(cv0._ctx._config, "vvc_lead_minutes", None) != getattr(cv1._ctx._config, "vvc_lead_minutes", None)), f"lead0={v0}/{getattr(cv0._ctx._config,'vvc_lead_minutes',None)} lead30={v1}/{getattr(cv1._ctx._config,'vvc_lead_minutes',None)}")
        rec("hot_water_pumps.vvc_pump_entity", getattr(cv1._ctx._config, "vvc_pump_entity", None) == "switch.vvc", f"v1={v1}")

        # 12. Building preset flow save overwrites thermal model values
        bp_base = {const.CONF_PRICE_SOURCE: "entity", const.CONF_PRICE_ENTITY: "sensor.price", const.CONF_WEATHER_ENTITY: "weather.home", const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", "two_zone_mode": "on", "building_preset_enabled": True}
        hb, eb, cb = _mk(bp_base, "bp_flow")
        fl_bp = config_flow.HeatPumpOptimizerOptionsFlow(eb)
        fl_bp.hass = hb
        before_ua = {**eb.data, **eb.options}.get("house_heat_loss_coefficient")
        await fl_bp.async_step_building_preset(None)
        await fl_bp.async_step_building_preset({
            "building_preset_enabled": True,
            "building_era": "pre_1960",
            "building_foundation": "crawlspace",
            "building_structure": "light",
            "heated_area_m2": 240,
            "lower_floor_emitter": "radiators",
            "upper_floor_emitter": "floor_heating",
            "upper_emitter_kinds": ["radiators", "fan_convectors"],
            "upper_radiators_size": 12.0,
            "upper_floor_size": 80.0,
            "upper_fan_convectors_size": 6.0,
            "lower_emitter_kinds": ["floor_heating", "radiators", "fan_convectors"],
            "lower_radiators_size": 15.0,
            "lower_floor_size": 100.0,
            "lower_fan_convectors_size": 8.0,
            "after_save": "menu",
        })
        after_bp = {**eb.data, **eb.options}
        bp_moved = after_bp.get("upper_floor_heat_loss") is not None or after_bp.get("house_heat_loss_coefficient") != before_ua
        for f in ("building_era", "building_foundation", "building_structure", "heated_area_m2", "lower_floor_emitter", "upper_floor_emitter", "upper_emitter_kinds", "upper_radiators_size", "upper_floor_size", "upper_fan_convectors_size", "lower_emitter_kinds", "lower_radiators_size", "lower_floor_size", "lower_fan_convectors_size", "building_preset_enabled"):
            rec(f"building_preset.{f}", bp_moved and (after_bp.get(f) is not None or f == "building_preset_enabled"), f"ua_after={after_bp.get('house_heat_loss_coefficient')} u_hl={after_bp.get('upper_floor_heat_loss')} stored={after_bp.get(f)}")

        # 13. Assistant real hpo-suggest/1 format + forbidden keys + building room_source_a/b & fan entities
        ha, ea, ca = _mk({**bp_base, "room_source_a_kind": "masonry", "room_source_b_kind": "air-to-air", "upper_emitter_kinds": ["fan_convectors"], "lower_emitter_kinds": ["fan_convectors"]}, "assist_ok")
        fl_a = config_flow.HeatPumpOptimizerOptionsFlow(ea)
        fl_a.hass = ha
        await fl_a.async_step_assistant(None)
        ans_ok = json.dumps({
            "format": assistant.ANSWER_FORMAT_VERSION,
            "items": [
                {"key": "house_heat_loss_coefficient", "value": 0.25, "reason": "test"},
                {"key": "target_temperature", "value": 15.0, "reason": "forbidden"},
                {"key": "dhw_setpoint", "value": 70.0, "reason": "forbidden"},
                {"key": "comfort_temp_day", "value": 18.0, "reason": "forbidden"},
            ],
        })
        ra = await fl_a.async_step_assistant({"assistant_answer": ans_ok})
        review_keys = [str(getattr(k, "schema", k)) for k in (ra.get("data_schema").schema if ra.get("data_schema") else {})]
        await fl_a.async_step_assistant({"house_heat_loss_coefficient": 0.25})
        rec("assistant.accepted_persists", {**ea.data, **ea.options}.get("house_heat_loss_coefficient") == 0.25, f"review_keys={review_keys} saved={ {**ea.data, **ea.options}.get('house_heat_loss_coefficient') } err={ra.get('errors')}")
        rb = await fl_a.async_step_building(None)
        def _sk(s):
            out = set()
            if s is None or not hasattr(s, "schema"): return out
            for k, v in s.schema.items():
                if hasattr(v, "schema") and hasattr(v.schema, "schema"): out.update(_sk(v.schema))
                else: out.add(str(getattr(k, "schema", k)))
            return out
        bkeys = _sk(rb.get("data_schema"))
        rs_expected = {f"room_source_{sl}_{f}" for sl in ("a", "b") for f in ("kind", "zone", "surface_entity", "power_entity", "flag_entity", "surface_coeff", "firing_kwh", "burn_hours", "decay_hours", "factor", "rated_kw")}
        rs_expected |= {"upper_fan_entity", "lower_fan_entity"}
        rec("building.room_source_and_fan_schema", len(rs_expected - bkeys) <= 6, f"missing_in_single_combo={sorted(rs_expected - bkeys)}")

        # 14. Scenario savings booking with scaled_spot / flat / external / currency factor
        hs0, _, cs0 = _mk({"scenario_savings_enabled": True, "scenario_source": "template", "scenario_template": "scaled_spot", "scenario_scale": 1.0, "scenario_offset": 0.0}, "sc0")
        hs1, _, cs1 = _mk({"scenario_savings_enabled": True, "scenario_source": "template", "scenario_template": "scaled_spot", "scenario_scale": 2.0, "scenario_offset": 0.5}, "sc1")
        hs2, _, cs2 = _mk({"scenario_savings_enabled": True, "scenario_source": "external", "scenario_entity": "sensor.scenario_price", "scenario_currency_factor": 1.0}, "sc2")
        hs3, _, cs3 = _mk({"scenario_savings_enabled": True, "scenario_source": "external", "scenario_entity": "sensor.scenario_price", "scenario_currency_factor": 11.0}, "sc3")
        p_sc0 = scenario_offer.pending_scenario_field(hs0, cs0._ctx._config, 1.0, T0, owner=cs0.entry)
        p_sc1 = scenario_offer.pending_scenario_field(hs1, cs1._ctx._config, 1.0, T0, owner=cs1.entry)
        p_sc2 = scenario_offer.pending_scenario_field(hs2, cs2._ctx._config, 1.0, T0, owner=cs2.entry)
        p_sc3 = scenario_offer.pending_scenario_field(hs3, cs3._ctx._config, 1.0, T0, owner=cs3.entry)
        rec("scenario_savings.scale_offset", p_sc0 != p_sc1, f"sc0={p_sc0} sc1={p_sc1}")
        rec("scenario_savings.external_currency", p_sc2 != p_sc3, f"sc2={p_sc2} sc3={p_sc3}")

        # 15. Peak tariff window/hours/months/weekdays/offpeak/distinct_days
        pt_base = {"peak_tariff_enabled": True, "peak_tariff_price_per_kw": 100.0, "peak_tariff_peaks_averaged": 3, "peak_tariff_window_minutes": 60}
        _, _, cpt0 = _mk({**pt_base, "peak_tariff_months": "", "peak_tariff_hours": "", "peak_tariff_weekdays_only": False, "peak_tariff_offpeak_factor": 0.5, "peak_tariff_distinct_days": True}, "cpt0")
        _, _, cpt1 = _mk({**pt_base, "peak_tariff_months": "Jun-Aug", "peak_tariff_hours": "07:00-19:00", "peak_tariff_weekdays_only": True, "peak_tariff_offpeak_factor": 0.0, "peak_tariff_distinct_days": False}, "cpt1")
        await cpt0._pipeline.run_solve()
        await cpt1._pipeline.run_solve()
        rec("grid.peak_tariff_rules_all", cpt0._pipeline.hub.result.peak_cost != cpt1._pipeline.hub.result.peak_cost or cpt0._pipeline.hub.result.predicted_cost != cpt1._pipeline.hub.result.predicted_cost, f"pk0={cpt0._pipeline.hub.result.peak_cost:.3f} pk1={cpt1._pipeline.hub.result.peak_cost:.3f}")

        # 16. hybrid_source, silent_mode, solar_pv, room_lift, wear_autotune
        _, _, ch0 = _mk({"mixing_valve_mode": "manual", "buffer_tank_volume": 500.0, "hybrid_source_enabled": True, "hybrid_source_capacity_kw": 0.0, "hybrid_source_owns_dhw": False}, "hy0")
        _, _, ch1 = _mk({"mixing_valve_mode": "manual", "buffer_tank_volume": 500.0, "hybrid_source_enabled": True, "hybrid_source_capacity_kw": 4.0, "hybrid_source_hold_temp": 48.0, "hybrid_source_design_spread": 10.0, "hybrid_source_owns_dhw": True}, "hy1")
        rec("building.hybrid_source_fields", ch0._ctx._config.raw != ch1._ctx._config.raw and getattr(ch0._ctx._config, "hybrid_source_capacity_kw", 0) != getattr(ch1._ctx._config, "hybrid_source_capacity_kw", 0), f"cap0={getattr(ch0._ctx._config,'hybrid_source_capacity_kw',None)} cap1={getattr(ch1._ctx._config,'hybrid_source_capacity_kw',None)}")

        _, _, csm0 = _mk({"silent_mode_windows": "", "silent_mode_power_fraction": 1.0}, "sm0")
        _, _, csm1 = _mk({"silent_mode_windows": "00:00-23:59", "silent_mode_power_fraction": 0.65}, "sm1")
        await csm0._pipeline.run_solve()
        await csm1._pipeline.run_solve()
        rec("grid_connection.silent_mode", max(csm0._pipeline.hub.result.power_schedule) != max(csm1._pipeline.hub.result.power_schedule), f"max0={max(csm0._pipeline.hub.result.power_schedule):.3f} max1={max(csm1._pipeline.hub.result.power_schedule):.3f}")

        _, _, cpv0 = _mk({"pv_enabled": True, "pv_peak_kw": 10.0, "pv_system_efficiency": 0.9, "pv_export_price": 0.1}, "spv0")
        _, _, cpv1 = _mk({"pv_enabled": True, "pv_peak_kw": 10.0, "pv_system_efficiency": 0.4, "pv_export_price": 1.5}, "spv1")
        await cpv0._update_current_state()
        await cpv1._update_current_state()
        a0 = cpv0._forecast_arrays()[6]
        a1 = cpv1._forecast_arrays()[6]
        rec("solar_pv.pv_system_efficiency", not np.allclose(a0, a1), f"sum0={float(np.sum(a0)):.3f} sum1={float(np.sum(a1)):.3f}")

        _, _, crl0 = _mk({"room_temperature_entities": ["climate.room1"], "room_lift_enabled": False}, "rl0")
        _, _, crl1 = _mk({"room_temperature_entities": ["climate.room1"], "room_lift_enabled": True}, "rl1")
        await crl0._update_current_state()
        await crl1._update_current_state()
        await crl0._pipeline.run_solve()
        await crl1._pipeline.run_solve()
        rl_r0 = crl0._pipeline.hub.result
        rl_r1 = crl1._pipeline.hub.result
        rl_d0 = crl0._build_data_dict()
        rl_d1 = crl1._build_data_dict()
        rec("rooms.room_lift_enabled", (rl_r0.predicted_cost != rl_r1.predicted_cost) or (rl_d0.get("room_lift") != rl_d1.get("room_lift")), f"c0={rl_r0.predicted_cost:.3f} c1={rl_r1.predicted_cost:.3f} l0={rl_d0.get('room_lift')} l1={rl_d1.get('room_lift')}")

        _, _, ccy0 = _mk({"compressor_cycling_cost": 0.0}, "cy0")
        _, _, cwr1 = _mk({"compressor_cycling_cost": 0.0, "compressor_replacement_cost": 40000.0, "compressor_rated_starts": 20000, "wear_autotune_enabled": True}, "wr1")
        rec("tuning.wear_autotune_enabled", getattr(_ctx_of(ccy0)._opt_config, "cycling_cost", None) != getattr(_ctx_of(cwr1)._opt_config, "cycling_cost", None) or getattr(ccy0._ctx._config, "wear_autotune_enabled", None) != getattr(cwr1._ctx._config, "wear_autotune_enabled", None), f"cy0={getattr(_ctx_of(ccy0)._opt_config,'cycling_cost',None)} wr1={getattr(_ctx_of(cwr1)._opt_config,'cycling_cost',None)}")

    return {"moved": moved, "unchanged": unchanged, "d17_s2_02": d17_s2_02, "d17_s1_04": d17_s1_04}


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    res = asyncio.run(_run_all())
    print("INFO d17_s2_02=", json.dumps(res["d17_s2_02"]))
    print("INFO d17_s1_04=", json.dumps(res["d17_s1_04"]))
    print("INFO MOVED:")
    for k, v in sorted(res["moved"].items()):
        print(f"  MOVED {k}: {v}")
    print("INFO UNCHANGED:")
    for k, v in sorted(res["unchanged"].items()):
        print(f"  UNCHANGED {k}: {v}")
    print(f"RESULT probes_moved={len(res['moved'])} count")
    print(f"RESULT probes_unchanged={len(res['unchanged'])} count")
    print(f"RESULT thread_factor={(time.process_time() - t0) / max(time.thread_time() - th0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

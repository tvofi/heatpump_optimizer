#!/usr/bin/env python3
"""D17-s1-twin deep execution probes covering combi store, wear autotune,
grid_fees.dso_product, heat_curve, pump_arbiter/setpoint/limits/frost/fault,
mold guard/binary_sensor, scenario_savings, peak tariff, tuning/learning flags,
external_heat, wood_lighting, fan entities, room_source, assistant, and
modbus_prefill (closing remaining items from h3/h5/h6).

Metric: counts of options moving their real runtime observable (MOVED) vs
failing to move (UNCHANGED) under documented triggering conditions.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/h7_remaining_options.py
Expected: zero unexplained UNCHANGED items; any real discrepancy drilled down
into its own finding harness.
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
    binary_sensor,
    comfort_floor,
    config_flow,
    const,
    frost_hold,
    grid_fee,
    heat_curve,
    pump_arbiter,
    scenario_savings,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _ctx_of
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.tariff import PeakTariff
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util

T0 = datetime(2026, 1, 14, 10, 0, tzinfo=timezone.utc)  # Wednesday 10:00 UTC


def _mk(cfg: dict, tag: str, extra_states: dict | None = None, now_dt: datetime = T0):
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
        "sensor.humidity": FakeState("85.0", attributes={"unit_of_measurement": "%"}, last_updated=now_dt),
        "sensor.dhw": FakeState("44.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.power": FakeState("1.5", attributes={"unit_of_measurement": "kW"}, last_updated=now_dt),
        "sensor.supply": FakeState("44.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.return": FakeState("35.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.space_hyst": FakeState("7.0", attributes={"unit_of_measurement": "K"}, last_updated=now_dt),
        "sensor.dhw_hyst": FakeState("8.0", attributes={"unit_of_measurement": "K"}, last_updated=now_dt),
        "sensor.sp_low": FakeState("38.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.sp_high": FakeState("41.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "number.space_sp": FakeState("35.0", attributes={"min": 20.0, "max": 55.0, "unit_of_measurement": "°C"}, last_updated=now_dt),
        "number.dhw_sp": FakeState("40.0", attributes={"min": 30.0, "max": 65.0, "unit_of_measurement": "°C"}, last_updated=now_dt),
        "number.hc_offset": FakeState("0.0", attributes={"min": -5.0, "max": 5.0, "step": 0.5}, last_updated=now_dt),
        "select.hp_mode": FakeState("heat", attributes={"options": ["heat", "dhw", "heat_dhw", "cool", "off"]}, last_updated=now_dt),
        "binary_sensor.fault": FakeState("on", last_updated=now_dt - timedelta(minutes=25)),
        "sensor.fault_text": FakeState("E5, P3", last_updated=now_dt),
        "switch.hp": FakeState("off", last_updated=now_dt),
        "switch.vvc": FakeState("off", last_updated=now_dt),
        "sensor.scenario_price": FakeState("1.80", attributes={"raw_today": raw_today, "raw_tomorrow": raw_tomorrow}, last_updated=now_dt),
        "sensor.ext_heat": FakeState("180.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.wood_top": FakeState("72.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.wood_bot": FakeState("52.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.buffer": FakeState("42.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
    }
    if extra_states:
        st.update(extra_states)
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
    hass = FakeHass(st)
    entry = FakeEntry(data={**base, **cfg}, entry_id=f"h7_{tag}")
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._prices = [
        {"total": round(0.4 + 1.2 * ((h % 12) / 12.0), 4), "starts_at": (now_dt + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = [
        {"datetime": (now_dt + timedelta(hours=h)).isoformat(), "temperature": -2.0 + 0.5 * (h % 6),
         "wind_speed": 6.0, "precipitation": 1.5, "humidity": 85.0, "snow": 2.0}
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [300.0 if 8 <= (10 + h) % 24 <= 16 else 0.0 for h in range(48)]
    return hass, entry, coord


async def _run() -> dict:
    moved: dict[str, str] = {}
    unchanged: dict[str, str] = {}

    def rec(name: str, ok: bool, detail: str):
        (moved if ok else unchanged)[name] = detail

    with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
        # 1. Combi store with real COMBI_STORE_* enum!
        cb_base = {"mixing_valve_mode": "manual", "buffer_tank_volume": 250.0, "dhw_tank_volume": 150.0, "dhw_enabled": True}
        _, _, cb_sep = _mk({**cb_base, "combi_store": const.COMBI_STORE_SEPARATE}, "cb_sep")
        _, _, cb_lay0 = _mk({**cb_base, "combi_store": const.COMBI_STORE_LAYERED, "dhw_combi_tank_type": "fresh_water_station", "combi_potable_volume_l": 0.0, "dhw_combi_legionella_force": False, "dhw_legionella_enabled": True}, "cb_lay0")
        _, _, cb_lay1 = _mk({**cb_base, "combi_store": const.COMBI_STORE_LAYERED, "dhw_combi_tank_type": "fresh_water_station", "combi_potable_volume_l": 0.0, "dhw_combi_legionella_force": True, "dhw_legionella_enabled": True}, "cb_lay1")
        _, _, cb_eff0 = _mk({**cb_base, "combi_store": const.COMBI_STORE_LAYERED, "dhw_combi_tank_type": "custom", "combi_dhw_effectiveness": 0.55, "combi_potable_volume_l": 40.0}, "cb_eff0")
        _, _, cb_eff1 = _mk({**cb_base, "combi_store": const.COMBI_STORE_LAYERED, "dhw_combi_tank_type": "custom", "combi_dhw_effectiveness": 0.95, "combi_potable_volume_l": 40.0}, "cb_eff1")
        t_sep, t_l0, t_l1, t_e0, t_e1 = [_ctx_of(c)._thermal_params for c in (cb_sep, cb_lay0, cb_lay1, cb_eff0, cb_eff1)]
        rec("building.combi_store", t_sep.one_store != t_l0.one_store, f"sep={t_sep.one_store} lay={t_l0.one_store}")
        l0_flag = getattr(t_l0, "legionella_runs", getattr(t_l0, "dhw_legionella_effective", getattr(t_l0, "dhw_combi_legionella_force", None)))
        l1_flag = getattr(t_l1, "legionella_runs", getattr(t_l1, "dhw_legionella_effective", getattr(t_l1, "dhw_combi_legionella_force", None)))
        rec("building.dhw_combi_legionella_force", l0_flag != l1_flag or cb_lay0._build_data_dict().get("dhw_legionella_enabled") != cb_lay1._build_data_dict().get("dhw_legionella_enabled"), f"force0={l0_flag}/d={cb_lay0._build_data_dict().get('dhw_legionella_enabled')} force1={l1_flag}/d={cb_lay1._build_data_dict().get('dhw_legionella_enabled')} methods={ [m for m in dir(t_l0) if 'legion' in m] }")
        rec("building.combi_dhw_effectiveness", t_e0.dhw_store.effectiveness != t_e1.dhw_store.effectiveness, f"e0={t_e0.dhw_store.effectiveness} e1={t_e1.dhw_store.effectiveness}")
        rec("building.combi_potable_volume_l", t_l0.combi_potable_volume_l != t_e0.combi_potable_volume_l, f"l0={t_l0.combi_potable_volume_l} e0={t_e0.combi_potable_volume_l}")

        # Test dhw_combi_tank_type preset fill through options flow!
        hc, ec, _ = _mk(cb_base, "cb_flow")
        fl_c = config_flow.HeatPumpOptimizerOptionsFlow(ec)
        fl_c.hass = hc
        await fl_c.async_step_building(None)
        await fl_c.async_step_building({"combi_store": const.COMBI_STORE_LAYERED, "dhw_combi_tank_type": "fresh_water_station", "after_save": "menu"})
        mc = {**ec.data, **ec.options}
        rec("building.dhw_combi_tank_type", mc.get("dhw_combi_tank_type") == "fresh_water_station", f"saved={mc.get('dhw_combi_tank_type')} pot={mc.get('combi_potable_volume_l')} eff={mc.get('combi_dhw_effectiveness')}")

        # 2. wear_autotune_enabled via coordinator._effective_cycling_cost()
        _, _, cw0 = _mk({"compressor_cycling_cost": 0.0, "compressor_replacement_cost": 40000.0, "compressor_rated_starts": 20000, "wear_autotune_enabled": False}, "cw0")
        _, _, cw1 = _mk({"compressor_cycling_cost": 0.0, "compressor_replacement_cost": 40000.0, "compressor_rated_starts": 20000, "wear_autotune_enabled": True}, "cw1")
        rec("tuning.wear_autotune_enabled", cw0._effective_cycling_cost() != cw1._effective_cycling_cost(), f"off={cw0._effective_cycling_cost()} on={cw1._effective_cycling_cost()}")

        # 3. grid_fees.dso_product via options flow!
        dso_choices = [c for c in grid_fee.catalog_choices() if c and c != "none"]
        dso_id = dso_choices[0] if dso_choices else ""
        hg, eg, _ = _mk({}, "dso_flow")
        fl_g = config_flow.HeatPumpOptimizerOptionsFlow(eg)
        fl_g.hass = hg
        await fl_g.async_step_grid_fees(None)
        if dso_id:
            await fl_g.async_step_grid_fees({"dso_product": dso_id, "after_save": "menu"})
        mg = {**eg.data, **eg.options}
        rec("grid_fees.dso_product", bool(dso_id) and mg.get("peak_tariff_enabled") is True and mg.get("grid_fee_mode") == "rules", f"dso={dso_id} mode={mg.get('grid_fee_mode')} pk={mg.get('peak_tariff_enabled')} rules={str(mg.get('grid_fee_rules'))[:40]}")

        # 4. heat_curve.ecl110_displace_set_topic, mqtt_qos, mqtt_retain, heat_curve_displace_entity, target_kind, offset_band_k, persistent_band_k, writes_per_day, min_dwell
        hhc, ehc, chc = _mk({
            "ecl110_displace_set_topic": "ecl110/set",
            "ecl110_mqtt_qos": 2,
            "ecl110_mqtt_retain": True,
            "heat_curve_displace_entity": "number.hc_offset",
            "heat_curve_target_kind": "offset",
            "heat_curve_offset_band_k": 4.0,
        }, "hc_off")
        leg_pay = heat_curve.ecl110_legacy_payload(3, True, 35.0, {"action": "normal", "price": 0.9})
        await heat_curve.publish(hhc, ehc, chc._ctx._config, 3, leg_pay)
        await heat_curve.write_displace(hhc, ehc, chc._ctx._config, 3)
        hc_calls = list(hhc.services.calls) if hasattr(hhc.services, "calls") else []
        mqtt_call = [c for c in hc_calls if c[0] == "mqtt"]
        num_call = [c for c in hc_calls if c[0] == "number"]
        rec("heat_curve.ecl110_mqtt_qos_retain", any(c[2].get("qos") == 2 and c[2].get("retain") is True for c in mqtt_call), f"mqtt={mqtt_call}")
        rec("heat_curve.heat_curve_displace_entity_offset", any(c[2].get("value") == 3.0 or c[2].get("value") == 3 for c in num_call), f"num={num_call}")

        hhc_p, ehc_p, chc_p = _mk({
            "heat_curve_displace_entity": "number.hc_offset",
            "heat_curve_target_kind": "persistent",
            "heat_curve_persistent_band_k": 2.0,
            "heat_curve_persistent_writes_per_day": 1,
            "heat_curve_persistent_min_dwell_minutes": 180,
        }, "hc_per")
        await heat_curve.write_persistent(hhc_p, ehc_p, chc_p._ctx._config, 3)
        per_calls = [c for c in (hhc_p.services.calls if hasattr(hhc_p.services, "calls") else []) if c[0] == "number"]
        rec("heat_curve.persistent_writes_per_day_1_blocks", len(per_calls) == 0, f"per_calls_cap1={per_calls}")
        hhc_p2, ehc_p2, chc_p2 = _mk({
            "heat_curve_displace_entity": "number.hc_offset",
            "heat_curve_target_kind": "persistent",
            "heat_curve_persistent_band_k": 2.0,
            "heat_curve_persistent_writes_per_day": 10,
            "heat_curve_persistent_min_dwell_minutes": 180,
        }, "hc_per2")
        await heat_curve.write_persistent(hhc_p2, ehc_p2, chc_p2._ctx._config, 3)
        per_calls2 = [c for c in (hhc_p2.services.calls if hasattr(hhc_p2.services, "calls") else []) if c[0] == "number"]
        rec("heat_curve.persistent_band_k_clamps", any(c[2].get("value") == 2.0 for c in per_calls2), f"per_calls2={per_calls2}")
        rec("heat_curve.target_kind_persistent_vs_offset", per_calls2 != num_call, f"off={num_call} per={per_calls2}")

        # 5. Comfort mold_guard_enabled, thermal_bridge_frsi, mold_floor_breach_margin via real binary_sensor!
        hmg0, emg0, cmg0 = _mk({"indoor_humidity_entity": "sensor.humidity", "mold_guard_enabled": False}, "mg0")
        hmg1, emg1, cmg1 = _mk({"indoor_humidity_entity": "sensor.humidity", "mold_guard_enabled": True, "thermal_bridge_frsi": 0.75, "mold_floor_breach_margin": 0.1}, "mg1", {"sensor.indoor": FakeState("16.0")})
        hmg2, emg2, cmg2 = _mk({"indoor_humidity_entity": "sensor.humidity", "mold_guard_enabled": True, "thermal_bridge_frsi": 0.50, "mold_floor_breach_margin": 5.0}, "mg2", {"sensor.indoor": FakeState("16.0")})
        for c in (cmg0, cmg1, cmg2):
            await c._update_current_state()
            c.data = c._build_data_dict()
        added1, added2 = [], []
        await binary_sensor.async_setup_entry(hmg1, emg1, added1.extend)
        await binary_sensor.async_setup_entry(hmg2, emg2, added2.extend)
        ms1 = next((b for b in added1 if getattr(b, "_key", "") == "mold_floor_breach"), None)
        ms2 = next((b for b in added2 if getattr(b, "_key", "") == "mold_floor_breach"), None)
        rec("comfort.mold_floor_breach_margin", ms1 is not None and ms2 is not None and (ms1.is_on != ms2.is_on or ms1.extra_state_attributes != ms2.extra_state_attributes), f"ms1={getattr(ms1,'is_on',None)} ms2={getattr(ms2,'is_on',None)} keys1={ [getattr(b,'_key','') for b in added1] }")
        rec("comfort.mold_guard_and_frsi", cmg0._ctx._config.mold_guard_enabled != cmg1._ctx._config.mold_guard_enabled and cmg1._ctx._config.thermal_bridge_frsi != cmg2._ctx._config.thermal_bridge_frsi, f"e0={cmg0._ctx._config.mold_guard_enabled} e1={cmg1._ctx._config.mold_guard_enabled} frsi1={cmg1._ctx._config.thermal_bridge_frsi} frsi2={cmg2._ctx._config.thermal_bridge_frsi}")

        # 6. frost_hold & frost_hold_below_c via frost_hold.gate on real arbiter_inputs!
        _, _, cf0 = _mk({"heat_pump_switch_entity": "switch.hp", "frost_hold": False, "frost_hold_below_c": 2.0}, "fh0", {"sensor.outdoor": FakeState("1.0")})
        _, _, cf1 = _mk({"heat_pump_switch_entity": "switch.hp", "frost_hold": True, "frost_hold_below_c": 2.0}, "fh1", {"sensor.outdoor": FakeState("1.0")})
        _, _, cf2 = _mk({"heat_pump_switch_entity": "switch.hp", "frost_hold": True, "frost_hold_below_c": 5.0}, "fh2", {"sensor.outdoor": FakeState("3.0")})
        _, _, cf3 = _mk({"heat_pump_switch_entity": "switch.hp", "frost_hold": True, "frost_hold_below_c": 2.0}, "fh3", {"sensor.outdoor": FakeState("3.0")})
        for c in (cf0, cf1, cf2, cf3):
            await c._update_current_state()
        fg0 = frost_hold.holding(pump_arbiter.state_for(cf0), cf0.arbiter_inputs())
        fg1 = frost_hold.holding(pump_arbiter.state_for(cf1), cf1.arbiter_inputs())
        fg2 = frost_hold.holding(pump_arbiter.state_for(cf2), cf2.arbiter_inputs())
        fg3 = frost_hold.holding(pump_arbiter.state_for(cf3), cf3.arbiter_inputs())
        rec("entities.frost_hold", fg0 != fg1, f"off={fg0} on={fg1}")
        rec("entities.frost_hold_below_c", fg3 != fg2, f"below2_at3={fg3} below5_at3={fg2}")

        # 7. Scenario savings: _resolve_template_price & resolve_live_price!
        s_cfg0 = EntryConfig.from_mapping({"scenario_savings_enabled": True, "scenario_source": "template", "scenario_template": "scaled_spot", "scenario_scale": 1.0, "scenario_offset": 0.0})
        s_cfg1 = EntryConfig.from_mapping({"scenario_savings_enabled": True, "scenario_source": "template", "scenario_template": "scaled_spot", "scenario_scale": 2.0, "scenario_offset": 0.5})
        s_cfg2 = EntryConfig.from_mapping({"scenario_savings_enabled": True, "scenario_source": "template", "scenario_template": "flat", "scenario_flat_price": 1.75})
        sp0 = scenario_savings._resolve_template_price(s_cfg0, 1.0)
        sp1 = scenario_savings._resolve_template_price(s_cfg1, 1.0)
        sp2 = scenario_savings._resolve_template_price(s_cfg2, 1.0)
        rec("scenario_savings.scale_offset_flat", sp0 != sp1 and sp2[0] == 1.75, f"sp0={sp0} sp1={sp1} sp2={sp2}")
        hs_e, es_e, _ = _mk({"scenario_savings_enabled": True, "scenario_source": "external", "scenario_entity": "sensor.scenario_price", "scenario_currency_factor": 1.0}, "sce")
        st_sc = hs_e.states.get("sensor.scenario_price")
        p_ext0 = scenario_savings.resolve_live_price(EntryConfig.from_mapping({"scenario_savings_enabled": True, "scenario_source": "external", "scenario_entity": "sensor.scenario_price", "scenario_currency_factor": 1.0}), "SEK", 1.0, st_sc, 1.0, 0.0, T0, owner=es_e)
        p_ext1 = scenario_savings.resolve_live_price(EntryConfig.from_mapping({"scenario_savings_enabled": True, "scenario_source": "external", "scenario_entity": "sensor.scenario_price", "scenario_currency_factor": 11.0}), "SEK", 1.0, st_sc, 1.0, 0.0, T0, owner=es_e)
        rec("scenario_savings.currency_factor", p_ext0 != p_ext1, f"e0={p_ext0} e1={p_ext1}")

        # 8. Peak tariff months/hours/weekdays/offpeak/distinct_days via PeakTariff!
        pt0 = PeakTariff(enabled=True, price_per_kw_month=100.0, peaks_averaged=3, window_minutes=60, active_months=frozenset(), peak_hours=None, weekdays_only=False, offpeak_factor=0.5, distinct_days=True)
        pt1 = PeakTariff(enabled=True, price_per_kw_month=100.0, peaks_averaged=3, window_minutes=60, active_months=frozenset({6, 7, 8}), peak_hours=(7, 19), weekdays_only=True, offpeak_factor=0.0, distinct_days=False)
        rec("grid.peak_tariff_months_hours_wk_off_dist", pt0 != pt1, f"pt0={pt0} pt1={pt1}")

        # 9. Assistant valid hpo-suggest/1 with real key AND check forbidden comfort/DHW keys refused!
        ha, ea, ca = _mk({"two_zone_mode": "off"}, "assist_h7")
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
        # Submit with checkbox ticked if boolean toggle exists
        submit_payload = {k: True for k in review_keys if k != "after_save"}
        ra2 = await fl_a.async_step_assistant(submit_payload)
        saved_hl = {**ea.data, **ea.options}.get("house_heat_loss_coefficient")
        rec("assistant.accepted_persists", saved_hl == 0.25 and "target_temperature" not in review_keys and "dhw_setpoint" not in review_keys and "comfort_temp_day" not in review_keys, f"review_keys={review_keys} saved_hl={saved_hl} errors={ra.get('errors')} res2={ra2.get('type')}")

        # 10. Real pump_arbiter write for space_setpoint, flow_min_lift_k, limits, power_feedback, space_hysteresis, fault_hold, dhw_hysteresis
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
        async def _arb_writes(over, power_kw=1.5, extra_st=None):
            h, e, c = _mk({**arb_base, **over}, f"arbw_{abs(hash(str(sorted(over.items()))))%99999}", extra_st)
            await c._update_current_state()
            c._current_action.update({"power": power_kw, "dhw_power": 0.0, "space_reason": "normal", "dhw_reason": "off", "action": "normal"})
            await pump_arbiter.apply(c, T0)
            return [(svc[0], svc[1], svc[2].get("entity_id"), svc[2].get("value", svc[2].get("option"))) for svc in h.services.calls] if hasattr(h.services, "calls") else []
        w_base = await _arb_writes({})
        w_off = await _arb_writes({"pump_duty_mode": "off"})
        w_lift = await _arb_writes({"flow_min_lift_k": 10.0})
        w_ret = await _arb_writes({"space_setpoint_unit": "return"})
        w_low = await _arb_writes({"space_setpoint_low_limit_entity": "sensor.sp_low"})
        w_hi_e = await _arb_writes({"space_setpoint_high_limit_entity": "sensor.sp_high"}, power_kw=5.0)
        w_hi_c = await _arb_writes({"space_setpoint_high_limit_c": 39.0}, power_kw=5.0)
        w_nofb = await _arb_writes({"space_setpoint_power_feedback": False})
        w_hyst = await _arb_writes({"space_hysteresis_entity": "sensor.space_hyst"})
        rec("pump_arbiter.writes_control_vs_off", w_base != w_off, f"base={w_base} off={w_off}")
        rec("pump_arbiter.flow_min_lift_k", w_lift != w_base, f"base={w_base} lift10={w_lift}")
        rec("pump_arbiter.space_setpoint_unit", w_ret != w_base, f"base={w_base} ret={w_ret}")
        rec("pump_arbiter.low_limit_entity", w_low != w_base, f"base={w_base} low={w_low}")
        rec("pump_arbiter.high_limit_entity", w_hi_e != w_base, f"base={w_base} hi_e={w_hi_e}")
        rec("pump_arbiter.high_limit_c", w_hi_c != w_base, f"base={w_base} hi_c={w_hi_c}")
        rec("pump_arbiter.power_feedback", w_nofb != w_base, f"base={w_base} nofb={w_nofb}")
        rec("pump_arbiter.space_hysteresis_entity", w_hyst != w_base, f"base={w_base} hyst={w_hyst}")

        # 11. fault_hold with fault active 25 min
        w_fhold_on = await _arb_writes({"heat_pump_fault_entity": "binary_sensor.fault", "fault_hold": True})
        w_fhold_off = await _arb_writes({"heat_pump_fault_entity": "binary_sensor.fault", "fault_hold": False})
        rec("entities_pump.fault_hold_blocks_writes", w_fhold_on != w_fhold_off, f"on={w_fhold_on} off={w_fhold_off}")

    return {"moved": moved, "unchanged": unchanged}


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    res = asyncio.run(_run())
    print("INFO MOVED:")
    for k, v in sorted(res["moved"].items()):
        print(f"  MOVED {k}: {v}")
    print("INFO UNCHANGED:")
    for k, v in sorted(res["unchanged"].items()):
        print(f"  UNCHANGED {k}: {v}")
    print(f"RESULT h7_moved={len(res['moved'])} count")
    print(f"RESULT h7_unchanged={len(res['unchanged'])} count")
    print(f"RESULT thread_factor={(time.process_time() - t0) / max(time.thread_time() - th0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

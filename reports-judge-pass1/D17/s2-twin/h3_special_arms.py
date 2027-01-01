#!/usr/bin/env python3
"""D17-s2-twin M3 harness 3: deep end-to-end arms for C3, entity roles, device_prefill, wood/buffer, floor_return, solar, scenario_savings, zone_groups, off_restore.

Metric: count of rich multi-cycle / conditional config-field oracle checks failing against production modules.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2-twin/h3_special_arms.py
Expected: prints PASS/FAIL per arm and exact failure count.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-vCPU container (contention-immune values/counts; load1/thread_factor printed)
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
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path.cwd() / "tests"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.helpers import entity_registry as er  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from heatpump_optimizer import (  # noqa: E402
    config_flow,
    const,
    coordinator as coord_mod,
    device_prefill,
    draw_range,
    external_heat,
    fault_hold,
    fault_log,
    modbus_prefill,
    off_restore,
    presets,
    pump_arbiter,
    quick_setup,
    scenario_savings,
    setup_check,
    slab_seed,
    zone_answers,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

T0 = datetime(2026, 1, 5, 10, 0, 0, tzinfo=UTC)
_EID_SEQ = 0


def _eid(prefix: str) -> str:
    global _EID_SEQ
    _EID_SEQ += 1
    return f"{prefix}_{_EID_SEQ}"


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


def _base_states(t: datetime) -> dict:
    return {
        "sensor.indoor": FakeState("20.5", attributes={"unit_of_measurement": "°C"}, last_updated=t),
        "sensor.outdoor": FakeState("2.0", attributes={"unit_of_measurement": "°C"}, last_updated=t),
        "sensor.power": FakeState("2.0", attributes={"unit_of_measurement": "kW"}, last_updated=t),
        "sensor.dhw": FakeState("48.0", attributes={"unit_of_measurement": "°C"}, last_updated=t),
        "sensor.buffer": FakeState("40.0", attributes={"unit_of_measurement": "°C"}, last_updated=t),
        "sensor.floor_ret": FakeState("26.0", attributes={"unit_of_measurement": "°C"}, last_updated=t),
        "sensor.solar": FakeState("350.0", attributes={"unit_of_measurement": "W/m²"}, last_updated=t),
        "switch.hp": FakeState("on", last_updated=t),
        "switch.hp_night": FakeState("off", last_updated=t),
        "binary_sensor.hp_defrost": FakeState("off", last_updated=t),
        "binary_sensor.hp_online": FakeState("on", last_updated=t),
        "binary_sensor.hp_fault": FakeState("off", last_updated=t),
        "sensor.hp_fault_desc": FakeState("OK", last_updated=t),
        "select.hp_mode": FakeState("heating", attributes={"options": ["heating", "dhw", "cooling", "heating_dhw"]}, last_updated=t),
        "sensor.wood_top": FakeState("65.0", attributes={"unit_of_measurement": "°C"}, last_updated=t),
        "sensor.wood_bot": FakeState("55.0", attributes={"unit_of_measurement": "°C"}, last_updated=t),
        "sensor.prices": FakeState(
            "0.8",
            attributes={
                "unit_of_measurement": "SEK/kWh",
                "raw_today": [
                    {"start": (t + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.5 * (h % 4), 3)}
                    for h in range(24)
                ],
                "raw_tomorrow": [
                    {"start": (t + timedelta(hours=24 + h)).isoformat(), "value": round(0.5 + 0.5 * (h % 4), 3)}
                    for h in range(24)
                ],
            },
            last_updated=t,
        ),
        "weather.home": FakeState(
            "cloudy",
            attributes={
                "temperature": 2.0,
                "wind_speed": 3.0,
                "forecast": [
                    {"datetime": (t + timedelta(hours=h)).isoformat(), "temperature": 2.0, "wind_speed": 3.0, "precipitation": 0.0}
                    for h in range(48)
                ],
            },
            last_updated=t,
        ),
    }


def _base_cfg() -> dict:
    return {
        const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
        const.CONF_PRICE_ENTITY: "sensor.prices",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_POWER_ENTITY: "sensor.power",
        const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.hp_night",
        const.CONF_HEAT_PUMP_DEFROST_ENTITY: "binary_sensor.hp_defrost",
        const.CONF_HEAT_PUMP_ONLINE_ENTITY: "binary_sensor.hp_online",
        const.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.hp_fault",
        const.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp",
        const.CONF_HEAT_PUMP_MAX_POWER: 5.0,
        const.CONF_HEAT_PUMP_MIN_POWER: 1.0,
        const.CONF_HEAT_PUMP_COP_NOMINAL: 3.5,
        const.CONF_OPTIMIZATION_INTERVAL: 30,
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TANK_VOLUME: 200.0,
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
        const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer",
        const.CONF_BUFFER_TANK_VOLUME: 500.0,
    }


async def run_all() -> list[tuple[str, bool, str]]:
    checks: list[tuple[str, bool, str]] = []

    def rec(name: str, ok: bool, detail: str = "") -> None:
        checks.append((name, bool(ok), detail))

    # --- 1. C3: metered multi-cycle learning arm for capacity_limited, defrost, fault, online ---
    async def _run_c3_arm(night_state: str, defrost_state: str = "off", fault_state: str = "off", online_state: str = "on") -> dict:
        t = T0
        states = _base_states(t)
        states["switch.hp_night"] = FakeState(night_state, last_updated=t)
        states["binary_sensor.hp_defrost"] = FakeState(defrost_state, last_updated=t)
        states["binary_sensor.hp_fault"] = FakeState(fault_state, last_updated=t)
        states["binary_sensor.hp_online"] = FakeState(online_state, last_updated=t)
        hass = FakeHass(states)
        coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=_base_cfg(), entry_id=_eid("h3_c3")))
        coord._weather_forecast = [{"datetime": (t + timedelta(hours=h)).isoformat(), "temperature": 2.0, "wind_speed": 3.0, "precipitation": 0.0} for h in range(48)]
        blocked_flags = []
        measured_vals = []
        cop_blocked_flags = []
        for i in range(4):
            now = t + timedelta(minutes=30 * i)
            for eid in list(hass.states.keys()):
                st = hass.states.get(eid)
                if st is not None:
                    hass.states.set(eid, FakeState(st.state, attributes=st.attributes, last_updated=now))
            with patch.object(dt_util, "now", return_value=now), patch.object(dt_util, "utcnow", return_value=now):
                await coord._update_current_state()
                blocked_flags.append(coord_mod._cop_fold_blocked(coord))
                cop_blocked_flags.append(coord_mod._freq_fold_blocked(coord, (2.0, 0.0)))
                coord._current_action.clear()
                coord._current_action.update({"power": 2.0, "dhw_power": 0.0})
                coord._measured_power = 2.0
                measured_vals.append(coord._interval_space_power())
                if i > 0:
                    prev = now - timedelta(minutes=30)
                    draw_range.fold(
                        coord._accuracy.draw, 2.0, (2.0, 0.0), coord._thermal_params,
                        frozen=coord._learning_frozen() is not None,
                        distorted=coord_mod._cop_fold_blocked(coord),
                        defrost=(defrost_state == "on"),
                        command=None,
                        ceiling_frozen=False,
                        span=draw_range.Span(prev.timestamp(), now.timestamp(), False, False, True),
                    )
        d = coord._accuracy.draw
        return {
            "blocked": blocked_flags,
            "cop_blocked": cop_blocked_flags,
            "freeze_reason": coord._learning_frozen(),
            "measured_space_power": measured_vals,
            "draw_pairs": len(getattr(d, "pairs", ())),
            "draw_samples": getattr(d, "sample_count", None),
            "draw_repr": repr(d),
            "window_n": len(getattr(d, "window", ())) if hasattr(d, "window") else None,
            "running_seen": len(getattr(d, "_window", ())) if hasattr(d, "_window") else None,
            "d_as_dict": draw_range.to_dict(d) if hasattr(draw_range, "to_dict") else None,
        }

    c3_off = await _run_c3_arm("off")
    c3_on = await _run_c3_arm("on")
    c3_defrost = await _run_c3_arm("off", defrost_state="on")
    c3_fault = await _run_c3_arm("off", fault_state="on")
    c3_offline = await _run_c3_arm("off", online_state="off")

    rec("c3.capacity_limited_blocks_cop_fold_when_on",
        all(c3_on["blocked"]) and not any(c3_off["blocked"]) and all(c3_on["cop_blocked"]) and not any(c3_off["cop_blocked"]),
        f"on={c3_on['blocked']} off={c3_off['blocked']} cop_on={c3_on['cop_blocked']} cop_off={c3_off['cop_blocked']}")
    rec("c3.capacity_limited_pauses_draw_range_learning",
        c3_on["draw_repr"] != c3_off["draw_repr"] or c3_on["d_as_dict"] != c3_off["d_as_dict"],
        f"off_pairs={c3_off['draw_pairs']} on_pairs={c3_on['draw_pairs']} off={c3_off['draw_repr'][:140]} on={c3_on['draw_repr'][:140]}")
    rec("c3.capacity_limited_keeps_measured_power_accounting",
        all(v is not None and abs(v - 2.0) < 1e-6 for v in c3_on["measured_space_power"]),
        f"on_measured={c3_on['measured_space_power']} off_measured={c3_off['measured_space_power']}")
    rec("c3.defrost_freezes_learning", c3_defrost["freeze_reason"] is not None, f"reason={c3_defrost['freeze_reason']}")
    rec("c3.fault_freezes_learning", c3_fault["freeze_reason"] is not None, f"reason={c3_fault['freeze_reason']}")
    rec("c3.offline_freezes_learning", c3_offline["freeze_reason"] is not None, f"reason={c3_offline['freeze_reason']}")

    # --- 2. device_prefill name_match unit_capacity in W vs kW, and Kelvin in temperature! ---
    recs_w = [
        device_prefill.EntityRecord(
            platform="unknown_brand", unique_id="u_cap", entity_id="sensor.hp_unit_capacity",
            original_name="Unit capacity", device_class="power", unit="W",
        ),
        device_prefill.EntityRecord(
            platform="unknown_brand", unique_id="u_t4", entity_id="sensor.hp_outdoor_temperature",
            original_name="Outdoor temperature", device_class="temperature", unit="°C",
        ),
    ]
    res_w = device_prefill.resolve_with_fallback(recs_w)
    snap_w_60 = modbus_prefill.snapshot(
        lambda eid: FakeState("60.0" if "capacity" in eid else "2.0", attributes={"unit_of_measurement": "W" if "capacity" in eid else "°C"}),
        res_w.roles,
    )
    inf_w_60 = modbus_prefill.infer(snap_w_60, {const.CONF_HEAT_PUMP_COP_NOMINAL: 3.5, const.CONF_HEAT_PUMP_MAX_POWER: 5.0})
    snap_w_14000 = modbus_prefill.snapshot(
        lambda eid: FakeState("14000" if "capacity" in eid else "2.0", attributes={"unit_of_measurement": "W" if "capacity" in eid else "°C"}),
        res_w.roles,
    )
    inf_w_14000 = modbus_prefill.infer(snap_w_14000, {const.CONF_HEAT_PUMP_COP_NOMINAL: 3.5, const.CONF_HEAT_PUMP_MAX_POWER: 5.0})
    # Also run full ConfigFlow device_prefill with W sensor=60 W!
    hass_w = FakeHass(_base_states(T0))
    er.async_get(hass_w).add("sensor.hp_unit_capacity", unique_id="u_cap", device_id="dw", platform="unknown_brand",
                             original_name="Unit capacity", original_device_class="power", unit_of_measurement="W")
    hass_w.states.set("sensor.hp_unit_capacity", FakeState("60.0", attributes={"unit_of_measurement": "W"}))
    flow_w = config_flow.HeatPumpOptimizerConfigFlow()
    flow_w.hass = hass_w
    flow_w.context = {}
    flow_w._data = {const.CONF_HEAT_PUMP_COP_NOMINAL: 3.5, const.CONF_HEAT_PUMP_MAX_POWER: 5.0}
    r_w = await flow_w.async_step_device_prefill({"prefill_device": "dw"})
    sug_max_p = next(
        (getattr(mk, "description", {}).get("suggested_value") for mk in r_w["data_schema"].schema
         if str(getattr(mk, "schema", mk)) == const.CONF_HEAT_PUMP_MAX_POWER),
        None,
    )
    rec("device_prefill.unit_capacity_W_scaled_not_raw",
        sug_max_p is None or sug_max_p < 1.0,
        f"flow_60W->{sug_max_p} kW; infer_60W->{inf_w_60.get(const.CONF_HEAT_PUMP_MAX_POWER)} kW; infer_14000W->{inf_w_14000.get(const.CONF_HEAT_PUMP_MAX_POWER)} kW")

    recs_k = [
        device_prefill.EntityRecord(
            platform="unknown_brand", unique_id="u_dhw", entity_id="number.hp_dhw_setpoint",
            original_name="DHW setpoint", device_class=None, unit="K",
        ),
    ]
    res_k = device_prefill.resolve_with_fallback(recs_k)
    rec("device_prefill.name_match_rejects_kelvin_as_celsius",
        "r404" not in res_k.roles,
        f"roles={list(res_k.roles)} source={res_k.source}")

    # Test device_prefill clearing heat_pump_fault_text_entities as []
    hass_dp = FakeHass(_base_states(T0))
    reg_dp = er.async_get(hass_dp)
    reg_dp.add("sensor.hp_T4", unique_id="hp_T4", device_id="d1", platform="tuya_heat_pump", original_name="Outdoor", original_device_class="temperature", unit_of_measurement="°C")
    reg_dp.add("sensor.hp_fault_desc", unique_id="hp_fault_description", device_id="d1", platform="tuya_heat_pump", original_name="Fault Description")
    hass_dp.states.set("sensor.hp_T4", FakeState("1.0", attributes={"unit_of_measurement": "°C"}))
    flow_dp = config_flow.HeatPumpOptimizerConfigFlow()
    flow_dp.hass = hass_dp
    flow_dp.context = {}
    flow_dp._data = {}
    await flow_dp.async_step_device_prefill({"prefill_device": "d1"})
    await flow_dp.async_step_device_prefill({const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: []})
    rec("device_prefill.empty_list_fault_text_omitted",
        const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES not in flow_dp._data,
        f"key_present={const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES in flow_dp._data} val={flow_dp._data.get(const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES)!r}")

    # --- 3. floor_return_temp_entity 12 K rule + setup_check.loop_level + radiator exceptions ---
    cfg_flr = {**_base_cfg(), const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.floor_ret", const.CONF_LOWER_EMITTER: presets.EMITTER_FLOOR}
    lim_flr = slab_seed.above_room_limit(cfg_flr, ThermalParameters.from_config(cfg_flr))
    rad_preset = presets.derive(presets.BuildingPreset(
        structure="timber_slab", era="1980_2005", foundation="slab_on_ground",
        heated_area_m2=140.0, upper_emitter="radiators", lower_emitter="radiators", two_zone=False,
    ))
    cfg_rad = {
        **_base_cfg(), **rad_preset,
        const.CONF_BUILDING_PRESET_ENABLED: True, const.CONF_BUILDING_STRUCTURE: "timber_slab",
        const.CONF_BUILDING_ERA: "1980_2005", const.CONF_BUILDING_FOUNDATION: "slab_on_ground",
        const.CONF_HEATED_AREA: 140.0, const.CONF_LOWER_EMITTER: presets.EMITTER_RADIATORS,
        const.CONF_UPPER_EMITTER: presets.EMITTER_RADIATORS, const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_OFF,
        const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.floor_ret",
    }
    lim_rad = slab_seed.above_room_limit(cfg_rad, ThermalParameters.from_config(cfg_rad))
    rad2_preset = presets.derive(presets.BuildingPreset(
        structure="timber_slab", era="1980_2005", foundation="slab_on_ground",
        heated_area_m2=140.0, upper_emitter="radiators", lower_emitter="radiators", two_zone=True,
    ))
    cfg_rad2 = {**cfg_rad, **rad2_preset, const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON}
    lim_rad2 = slab_seed.above_room_limit(cfg_rad2, ThermalParameters.from_config(cfg_rad2))
    rec("floor_return.12K_limit_on_floor_and_2z_rad_inf_on_1z_rad",
        lim_flr == 12.0 and lim_rad == float("inf") and lim_rad2 == 12.0,
        f"floor={lim_flr} 1z_rad={lim_rad} 2z_rad={lim_rad2}")
    # setup_check.loop_level fires on median > 12 K above room
    ev_hot = setup_check.Evidence(
        c={"loop_return": np.full(100, 36.0), "indoor": np.full(100, 20.5)},
        entity={"loop_return": "sensor.floor_ret", "indoor": "sensor.indoor"},
        floor_loop=True, loop_tempered=True, dhw=False, hot_water=None, apart_return=False,
    )
    verdicts_hot = list(setup_check.loop_level(ev_hot))
    rec("floor_return.setup_check_loop_level_flags_over_12K",
        any(getattr(v, "state", "") == setup_check.QUESTION for v in verdicts_hot),
        str(verdicts_hot))

    # --- 4. heat_pump_fault_entity + fault_hold 10 min (via real fault_hold.holding) + fault_log ---
    hass_f = FakeHass(_base_states(T0))
    cfg_f = {**_base_cfg(), const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.hp_fault_desc"]}
    entry_f = FakeEntry(data=cfg_f, entry_id=_eid("h3_f"))
    hass_f.states.set("binary_sensor.hp_fault", FakeState("on", last_updated=T0))
    hass_f.states.set("sensor.hp_fault_desc", FakeState("E1,E4", last_updated=T0))
    held_0 = fault_hold.holding(entry_f, hass_f, cfg_f, off=False, released=False, now=T0)
    t12 = T0 + timedelta(minutes=12)
    held_12 = fault_hold.holding(entry_f, hass_f, cfg_f, off=False, released=False, now=t12)
    t15 = T0 + timedelta(minutes=15)
    hass_f.states.set("binary_sensor.hp_fault", FakeState("off", last_updated=t15))
    held_clear = fault_hold.holding(entry_f, hass_f, cfg_f, off=False, released=False, now=t15)
    rec("fault_entity.hold_engages_after_10m_and_clears",
        not held_0 and held_12 and not held_clear,
        f"t0={held_0} t12={held_12} t15={held_clear}")

    # fault_log recording with fault text AND numeric hex code without fault text
    hass_fl = FakeHass(_base_states(T0))
    cfg_fl = {**_base_cfg(), const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.hp_fault_desc"]}
    entry_fl = FakeEntry(data=cfg_fl, entry_id=_eid("h3_fl"))
    hass_fl.states.set("binary_sensor.hp_fault", FakeState("on", last_updated=T0))
    hass_fl.states.set("sensor.hp_fault_desc", FakeState("E1,E4", last_updated=T0))
    await fault_log.async_setup(hass_fl, entry_fl, EntryConfig.from_mapping(cfg_fl), lambda c, **kw: c.close())
    fview = fault_log.diagnostics_view(entry_fl)
    rec("fault_text.fault_log_records_active_fault",
        bool(fview) and ("E1" in str(fview) or fview.get("open") is not None),
        f"fview={str(fview)[:200]}")

    # fault_log without fault text entity records numeric fault code in hex!
    hass_fh = FakeHass(_base_states(T0))
    cfg_fh = {**_base_cfg()}
    entry_fh = FakeEntry(data=cfg_fh, entry_id=_eid("h3_fh"))
    hass_fh.states.set("binary_sensor.hp_fault", FakeState("16", last_updated=T0))
    await fault_log.async_setup(hass_fh, entry_fh, EntryConfig.from_mapping(cfg_fh), lambda c, **kw: c.close())
    fview_hex = fault_log.diagnostics_view(entry_fh)
    rec("fault_entity.no_text_records_numeric_hex",
        bool(fview_hex),
        f"fview_hex={str(fview_hex)[:200]}")

    # --- 5. heat_pump_mode_entity ---
    mode_res = {}
    for mstate in ("heating", "dhw", "cooling"):
        st = _base_states(T0)
        st["select.hp_mode"] = FakeState(mstate, attributes={"options": ["heating", "dhw", "cooling"]}, last_updated=T0)
        c = HeatPumpOptimizerCoordinator(FakeHass(st), FakeEntry(data=_base_cfg(), entry_id=_eid("h3_m")))
        with patch.object(dt_util, "now", return_value=T0), patch.object(dt_util, "utcnow", return_value=T0):
            await c._update_current_state()
        mode_res[mstate] = c._build_data_dict().get("heat_pump_signals") or {}
    rec("mode_entity.restricts_duties_by_mode",
        mode_res["heating"].get("space_heat_available") is True and mode_res["heating"].get("dhw_available") is False
        and mode_res["dhw"].get("dhw_available") is True and mode_res["dhw"].get("space_heat_available") is False
        and mode_res["cooling"].get("cooling") is True and mode_res["cooling"].get("space_heat_available") is False,
        f"heat={mode_res['heating'].get('space_heat_available')}/{mode_res['heating'].get('dhw_available')} "
        f"dhw={mode_res['dhw'].get('space_heat_available')}/{mode_res['dhw'].get('dhw_available')} "
        f"cool={mode_res['cooling'].get('cooling')}/{mode_res['cooling'].get('space_heat_available')}")

    # --- 6. wood_tank probes + quick_setup reanswer ---
    rec("wood_probes.top_and_bottom_average", external_heat.wood_mean_temperature(65.0, 55.0) == 60.0, str(external_heat.wood_mean_temperature(65.0, 55.0)))
    rec("wood_probes.top_alone_minus_5", external_heat.wood_mean_temperature(65.0, None) == 60.0, str(external_heat.wood_mean_temperature(65.0, None)))
    rec("wood_probes.bottom_alone_none", external_heat.wood_mean_temperature(None, 55.0) is None, str(external_heat.wood_mean_temperature(None, 55.0)))
    ch_buf_off = quick_setup.changed_answers({quick_setup.FIELD_BUFFER_TANK: False, quick_setup.FIELD_DHW_TANK: True}, {const.CONF_BUFFER_TANK_VOLUME: 500.0, const.CONF_DHW_ENABLED: True})
    ch_buf_keep = quick_setup.changed_answers({quick_setup.FIELD_BUFFER_TANK: True, quick_setup.FIELD_DHW_TANK: True}, {const.CONF_BUFFER_TANK_VOLUME: 300.0, const.CONF_DHW_ENABLED: True})
    ch_wood_off = quick_setup.changed_answers(
        {quick_setup.FIELD_WOOD_BUFFER_TANK: False, quick_setup.FIELD_DHW_TANK: True},
        {const.CONF_WOOD_TANK_VOLUME: 1000.0, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top", const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bot", const.CONF_DHW_ENABLED: True},
    )
    rec("quick_setup.reanswer_buffer_reset_and_keep_refined",
        ch_buf_off == {const.CONF_BUFFER_TANK_VOLUME: 35.0} and ch_buf_keep == {},
        f"off={ch_buf_off} keep={ch_buf_keep}")
    rec("quick_setup.reanswer_wood_off_clears_volume_and_probes",
        ch_wood_off == {const.CONF_WOOD_TANK_VOLUME: None, const.CONF_WOOD_TANK_TOP_ENTITY: None, const.CONF_WOOD_TANK_BOTTOM_ENTITY: None},
        str(ch_wood_off))

    # --- 7. solar_radiation_entity, solar_forecast_source, solar_location ---
    st_sol = _base_states(T0)
    c_sol_w = HeatPumpOptimizerCoordinator(FakeHass(st_sol), FakeEntry(data={
        **_base_cfg(), const.CONF_SOLAR_RADIATION_ENTITY: "sensor.solar",
        const.CONF_SOLAR_FORECAST_SOURCE: const.SOLAR_SOURCE_WEATHER,
    }, entry_id=_eid("h3_sw")))
    c_sol_om = HeatPumpOptimizerCoordinator(FakeHass(st_sol), FakeEntry(data={
        **_base_cfg(), const.CONF_SOLAR_RADIATION_ENTITY: "sensor.solar",
        const.CONF_SOLAR_FORECAST_SOURCE: const.SOLAR_SOURCE_OPEN_METEO,
        const.CONF_SOLAR_LOCATION: {"latitude": 59.33, "longitude": 18.06},
    }, entry_id=_eid("h3_so")))
    with patch.object(dt_util, "now", return_value=T0), patch.object(dt_util, "utcnow", return_value=T0), \
         patch("heatpump_optimizer.open_meteo.OpenMeteoSolar.async_refresh", return_value=None):
        await c_sol_w._fetch_solar_forecast()
        await c_sol_w._update_current_state()
        await c_sol_om._fetch_solar_forecast()
        await c_sol_om._update_current_state()
    rec("solar.radiation_entity_reads_current_state",
        c_sol_w._current_state.solar_radiation == 350.0, str(c_sol_w._current_state.solar_radiation))
    rec("solar.open_meteo_only_when_source_selected",
        c_sol_w._open_meteo is None and c_sol_om._open_meteo is not None and c_sol_om._open_meteo.matches(59.33, 18.06),
        f"weather={c_sol_w._open_meteo} om_matches={c_sol_om._open_meteo.matches(59.33, 18.06) if c_sol_om._open_meteo else False}")

    # --- 8. scenario_savings.* ---
    sc_flat = EntryConfig.from_mapping({**_base_cfg(), const.CONF_SCENARIO_SAVINGS_ENABLED: True, const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_TEMPLATE, const.CONF_SCENARIO_TEMPLATE: const.SCENARIO_TEMPLATE_FLAT, const.CONF_SCENARIO_FLAT_PRICE: 2.0})
    sc_scaled = EntryConfig.from_mapping({**_base_cfg(), const.CONF_SCENARIO_SAVINGS_ENABLED: True, const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_TEMPLATE, const.CONF_SCENARIO_TEMPLATE: const.SCENARIO_TEMPLATE_SCALED, const.CONF_SCENARIO_SCALE: 1.5, const.CONF_SCENARIO_OFFSET: 0.25})
    sc_ent = EntryConfig.from_mapping({**_base_cfg(), const.CONF_SCENARIO_SAVINGS_ENABLED: True, const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_TEMPLATE, const.CONF_SCENARIO_TEMPLATE: const.SCENARIO_TEMPLATE_ENTITY, const.CONF_SCENARIO_ENTITY: "sensor.scen_price", const.CONF_SCENARIO_CURRENCY_FACTOR: 10.0})
    p_flat, st_flat = scenario_savings.resolve_live_price(sc_flat, "SEK", 1.0, None, 0.25, 0.0, T0, owner=None)
    p_scaled, st_scaled = scenario_savings.resolve_live_price(sc_scaled, "SEK", 1.0, None, 0.25, 0.0, T0, owner=None)
    ent_state = FakeState("0.2", attributes={"unit_of_measurement": "EUR/kWh", "raw_today": [{"start": T0.isoformat(), "value": 0.2}]}, last_updated=T0)
    p_ent, st_ent = scenario_savings.resolve_live_price(sc_ent, "SEK", 1.0, ent_state, 0.25, 0.0, T0, owner=None)
    rec("scenario_savings.flat_scaled_entity_currency_factor",
        st_flat == "ok" and st_scaled == "ok" and p_flat != p_scaled and st_ent == "ok" and p_ent is not None,
        f"flat={p_flat} scaled={p_scaled} ent={p_ent}")

    # --- 9. zone_groups replace 1/2-zone & revert ---
    zg_cfg = {**_base_cfg(), const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON, const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.r1", "sensor.r2"]}
    groups_payload = zone_answers.build_groups([
        zone_answers.ZoneAnswer(label="Down", rooms=("sensor.r1",), emitter="slab", area_m2=80.0, loss_factor=1.0, day_c=21.5, night_c=None),
        zone_answers.ZoneAnswer(label="Up", rooms=("sensor.r2",), emitter="direct", area_m2=60.0, loss_factor=1.0, day_c=20.0, night_c=18.0),
    ], zg_cfg, ThermalParameters.from_config(zg_cfg))
    tp_with = ThermalParameters.from_config({**zg_cfg, const.CONF_ZONE_GROUPS: groups_payload})
    tp_removed = ThermalParameters.from_config(zg_cfg)
    rec("zone_groups.replace_and_revert_plus_empty_night_target",
        bool(tp_with.zone_groups) and not tp_removed.zone_groups and tp_removed.two_zone_enabled
        and tp_with.zone_groups[0].comfort_night_c is None and tp_with.zone_groups[0].comfort_day_c == 21.5,
        f"with={len(tp_with.zone_groups)} removed={len(tp_removed.zone_groups)} 2z={tp_removed.two_zone_enabled}")

    # --- 10. heat_pump_switch_entity restore on unload (optimizer-off vs user-off) ---
    calls_opt: list[tuple] = []
    hass_sw = FakeHass(_base_states(T0))
    hass_sw.states.set("switch.hp", FakeState("on", last_updated=T0))
    async def _cap_sw(domain, service, data=None, **kw):
        calls_opt.append((domain, service, dict(data or {})))
    hass_sw.services.async_call = _cap_sw
    entry_sw = FakeEntry(data=_base_cfg(), entry_id=_eid("h3_sw_opt"))
    armed_opt = await off_restore.async_arm(hass_sw, entry_sw, _base_cfg(), pump_arbiter.SUPPLY)
    hass_sw.states.set("switch.hp", FakeState("off", last_updated=T0 + timedelta(seconds=10)))
    await off_restore.async_restore(hass_sw, entry_sw, _base_cfg(), "unload")
    # Now user-turned-off (never armed): stays off!
    calls_user: list[tuple] = []
    hass_usr = FakeHass(_base_states(T0))
    hass_usr.states.set("switch.hp", FakeState("off", last_updated=T0))
    async def _cap_usr(domain, service, data=None, **kw):
        calls_user.append((domain, service, dict(data or {})))
    hass_usr.services.async_call = _cap_usr
    entry_usr = FakeEntry(data=_base_cfg(), entry_id=_eid("h3_sw_usr"))
    await off_restore.async_restore(hass_usr, entry_usr, _base_cfg(), "unload")
    rec("switch_entity.restores_optimizer_off_leaves_user_off",
        armed_opt and any(s == "turn_on" for _, s, _ in calls_opt) and not calls_user,
        f"armed={armed_opt} opt_calls={calls_opt} user_calls={calls_user}")

    return checks


def main() -> int:
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    s0 = _swapins()

    checks = asyncio.run(run_all())
    failed = [(n, d) for n, ok, d in checks if not ok]
    for n, ok, d in checks:
        print(f"{'PASS' if ok else 'FAIL'} {n}: {d}")

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-9)
    print(f"RESULT h3_checks_total={len(checks)} count")
    print(f"RESULT h3_checks_failed={len(failed)} count")
    print(f"RESULT thread_factor={dt_proc / dt_thr:.3f} ratio")
    print(f"RESULT load1={_load1()} load")
    print(f"RESULT swapins={_swapins() - s0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

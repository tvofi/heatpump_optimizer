#!/usr/bin/env python3
# Metric: count of entity end-to-end oracle failures across all 18 user entities (exact).
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3-twin/h3_entities_e2e.py
# Expected: failures >= 0; perturbation flips entity state in-memory and moves failure count.
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64 (4 vCPU container)
from __future__ import annotations

import asyncio
import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "custom_components"))
sys.path.insert(0, str(ROOT / "tests"))

from homeassistant.components.climate import HVACAction, HVACMode
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.util import dt as dt_util

from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import (
    away as away_mode,
    boost,
    button as btn_mod,
    climate as clim_mod,
    const,
    coordinator as coord_mod,
    datetime as dt_mod,
    debugger,
    external_heat,
    hybrid_source,
    switch as sw_mod,
    sysid,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator


def _collect(module, entry, coord):
    added = []
    entry.runtime_data = coord
    asyncio.run(module.async_setup_entry(coord.hass, entry, added.extend))
    return added


def _by_key(entities):
    return {e._attr_translation_key: e for e in entities}


def _make_coord(extra_data=None, extra_options=None, states=None, dhw=True, entry_id="ent_1"):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("5.0"))
    hass.states.set("sensor.dhw_temp", FakeState("52.0"))
    hass.states.set("sensor.power", FakeState("1.5"))
    hass.states.set("sensor.supply_temp", FakeState("38.0"))
    hass.states.set("sensor.return_temp", FakeState("33.0"))
    hass.states.set("number.flow_sp", FakeState("35.0", attributes={"min": 25.0, "max": 55.0}))
    hass.states.set("binary_sensor.stove", FakeState("off"))
    hass.states.set("switch.hp_supply", FakeState("on"))
    hass.states.set("calendar.holidays", FakeState("off"))
    hass.states.set("person.alice", FakeState("home"))
    for eid, st in (states or {}).items():
        hass.states.set(eid, st)

    data = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_PRICE_SOURCE: "entity",
        const.CONF_PRICE_ENTITY: "sensor.prices",
        const.CONF_AWAY_PRESENCE_ENTITY: "person.alice",
        const.CONF_HOLIDAY_CALENDAR_ENTITY: "calendar.holidays",
    }
    if dhw:
        data[const.CONF_DHW_TANK_VOLUME] = 180.0
        data[const.CONF_DHW_ENABLED] = True
    else:
        data[const.CONF_DHW_ENABLED] = False
    data.update(extra_data or {})
    entry = FakeEntry(data=data, options=dict(extra_options or {}), entry_id=entry_id)
    entry.state = ConfigEntryState.LOADED
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    hass.config_entries.entries.append(entry)
    asyncio.run(boost.restore_session(coord, coord._adopt_away_override, coord.effective_config, lambda eid: (None, {})))
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    return hass, entry, coord


def _restart(hass, entry):
    c2 = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = c2
    asyncio.run(c2._async_load_accuracy())
    asyncio.run(c2._learned.async_load())
    asyncio.run(boost.restore_session(c2, c2._adopt_away_override, c2.effective_config, lambda eid: (None, {})))
    asyncio.run(c2._update_current_state())
    c2.data = c2._build_data_dict()
    return c2


def _run(perturb_climate_off=False):
    passed = []
    failures = []
    notes = []

    def check(label, ok, detail=""):
        if ok:
            passed.append(f"{label}: {detail}" if detail else label)
        else:
            failures.append(f"{label}: {detail}" if detail else label)

    def _press_bg(ent):
        async def _go():
            await ent.async_press()
            await asyncio.sleep(0)
        asyncio.run(_go())

    def _toggle(ent, on):
        async def _go():
            if on:
                await ent.async_turn_on()
            else:
                await ent.async_turn_off()
            await asyncio.sleep(0)
        asyncio.run(_go())

    # ================= BUTTONS (7) =================
    hass, entry, coord = _make_coord()
    btns = _by_key(_collect(btn_mod, entry, coord))
    check("buttons.count_7", set(btns) == {
        "optimize_now", "learning_run_system_identification", "learning_measure_power_response",
        "learning_reset_comfort_weight", "learning_reset_heat_loss", "learning_finalize_debug",
        "diagnose_last_interval",
    }, str(sorted(btns)))

    # 1. button.optimize_now
    opt_btn = btns["optimize_now"]
    check("button.optimize_now.available_idle", opt_btn.available is True)
    with mock.patch.object(HeatPumpOptimizerCoordinator, "optimization_running", new_callable=mock.PropertyMock, return_value=True):
        check("button.optimize_now.unavailable_while_running", opt_btn.available is False)
    with mock.patch.object(btn_mod, "async_optimize_now", return_value="no_prices"):
        try:
            _press_bg(opt_btn)
            check("button.optimize_now.no_prices_raises", False, "did not raise")
        except HomeAssistantError as err:
            check("button.optimize_now.no_prices_raises", err.translation_key == "run_optimization_no_prices", err.translation_key)

    # 2. button.learning_run_system_identification (disabled vs enabled + armed + restart)
    sys_btn = btns["learning_run_system_identification"]
    try:
        _press_bg(sys_btn)
        check("button.sysid.disabled_refuses", False, "did not raise")
    except ServiceValidationError as err:
        check("button.sysid.disabled_refuses", err.translation_key == "system_identification_disabled", err.translation_key)

    hass_s, entry_s, coord_s = _make_coord(extra_options={const.CONF_SYSID_ENABLED: True})
    sys_btn_s = _by_key(_collect(btn_mod, entry_s, coord_s))["learning_run_system_identification"]
    try:
        _press_bg(sys_btn_s)
        check("button.sysid.arms_when_enabled", coord_s.system_identification_active is True and sys_btn_s.available is False,
              f"active={coord_s.system_identification_active} avail={sys_btn_s.available}")
        cs_r = _restart(hass_s, entry_s)
        check("button.sysid.armed_persists_restart", cs_r.system_identification_active is True,
              f"active={cs_r.system_identification_active}")
    except ServiceValidationError as err:
        notes.append(f"button.sysid.press_with_enabled_refused: {err.translation_key} {err}")

    # 3. button.learning_measure_power_response (disabled, missing preconditions, valid >=8K band)
    pwr_btn = btns["learning_measure_power_response"]
    try:
        _press_bg(pwr_btn)
        check("button.sweep.disabled_refuses", False, "did not raise")
    except ServiceValidationError as err:
        check("button.sweep.disabled_refuses", err.translation_key == "system_identification_disabled", err.translation_key)
    pwr_btn_s = _by_key(_collect(btn_mod, entry_s, coord_s))["learning_measure_power_response"]
    try:
        _press_bg(pwr_btn_s)
        check("button.sweep.missing_duty_refuses", False, "should refuse without Control/flow/power")
    except ServiceValidationError as err:
        check("button.sweep.missing_duty_refuses", err.translation_key.startswith("system_identification_not_armed_"), err.translation_key)
    # Full preconditions for sweep (narrow band vs >=8K band)
    hass_sw, entry_sw, coord_sw = _make_coord(extra_options={
        const.CONF_SYSID_ENABLED: True,
        const.CONF_PUMP_DUTY_MODE: "control",
        const.CONF_SPACE_SETPOINT_ENTITY: "number.flow_sp",
        const.CONF_SPACE_SETPOINT_UNIT: "flow",
        const.CONF_POWER_ENTITY: "sensor.power",
        const.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 50.0,
        const.CONF_HEAT_PUMP_MAX_POWER: 4.0,
    })
    sw_btn = _by_key(_collect(btn_mod, entry_sw, coord_sw))["learning_measure_power_response"]
    try:
        _press_bg(sw_btn)
        check("button.sweep.arms_with_preconditions", coord_sw.system_identification_active is True,
              f"active={coord_sw.system_identification_active}")
    except ServiceValidationError as err:
        notes.append(f"button.sweep.with_preconditions_refused: {err.translation_key} {err}")

    # 4. button.learning_reset_comfort_weight
    from heatpump_optimizer import thermal_learning as tl_mod
    coord._comfort_learner.learned_weight = 9.9
    _press_bg(btns["learning_reset_comfort_weight"])
    c_r = _restart(hass, entry)
    check("button.reset_comfort_weight.resets_and_persists", abs(coord._comfort_learner.effective_weight - coord._config.comfort_weight) < 1e-6 and abs(c_r._comfort_learner.effective_weight - coord._config.comfort_weight) < 1e-6,
          f"before=9.9 after={coord._comfort_learner.effective_weight} restart={c_r._comfort_learner.effective_weight}")

    # 5. button.learning_reset_heat_loss
    coord._learned.house_heat_loss_scale = 1.5
    coord._learned._apply_split(tl_mod.LOWER, coord._learned.splits[tl_mod.LOWER]._replace(ratio=0.7, samples=5))
    coord._comfort_learner.learned_weight = 6.5
    asyncio.run(coord._async_save_accuracy())
    _press_bg(btns["learning_reset_heat_loss"])
    c_r = _restart(hass, entry)
    check("button.reset_heat_loss.resets_both_keeps_comfort",
          abs(c_r._learned.house_heat_loss_scale - 1.0) < 1e-6
          and abs(c_r._learned.splits[tl_mod.LOWER].ratio - 1.0) < 1e-6
          and abs(c_r._comfort_learner.effective_weight - 6.5) < 1e-6,
          f"h={c_r._learned.house_heat_loss_scale} l={c_r._learned.splits[tl_mod.LOWER].ratio} c={c_r._comfort_learner.effective_weight}")

    # 6. button.learning_finalize_debug
    dbg_btn = btns["learning_finalize_debug"]
    check("button.debug_finalize.unavail_when_off", dbg_btn.available is False and dbg_btn.extra_state_attributes == {"waiting_for": "debug_collect"},
          f"avail={dbg_btn.available} attrs={dbg_btn.extra_state_attributes}")
    collector = debugger.DebugCollector(hass, entry, lambda coro: coro.close())
    debugger._COLLECTORS[coord] = collector
    try:
        check("button.debug_finalize.avail_when_on", dbg_btn.available is True)
        _press_bg(dbg_btn)
        check("button.debug_finalize.stops_and_goes_unavail", collector.final is True and dbg_btn.available is False and dbg_btn.extra_state_attributes == {"waiting_for": "debug_collect_start"},
              f"final={collector.final} avail={dbg_btn.available} attrs={dbg_btn.extra_state_attributes}")
    finally:
        debugger._COLLECTORS.pop(coord, None)

    # 7. button.diagnose_last_interval
    diag_btn = btns["diagnose_last_interval"]
    with mock.patch.object(coord, "async_diagnose_interval", return_value={"ok": True}) as spy_d:
        _press_bg(diag_btn)
        check("button.diagnose.calls_coordinator", spy_d.call_count == 1, f"calls={spy_d.call_count}")
    with mock.patch.object(coord, "async_diagnose_interval", side_effect=coord_mod.ProcessWorkerUnavailable("boom")):
        try:
            _press_bg(diag_btn)
            check("button.diagnose.worker_err_raises", False, "did not raise")
        except HomeAssistantError as err:
            check("button.diagnose.worker_err_raises", err.translation_key == "diagnose_interval_failed", err.translation_key)

    # ================= SWITCHES (9) =================
    hass, entry, coord = _make_coord()
    sws = _by_key(_collect(sw_mod, entry, coord))
    check("switches.non_hybrid_count_7", set(sws) == {
        "optimizer_active", "away", "dhw_boost", "boost_space",
        "block_dhw", "block_space", "external_heat_ignore_block",
    }, str(sorted(sws)))

    # 8. switch.optimizer_active
    opt_sw = sws["optimizer_active"]
    asyncio.run(coord.async_set_mode("economy", refresh=False))
    check("switch.optimizer_active.on_in_economy", opt_sw.is_on is True)
    _toggle(opt_sw, True)
    check("switch.optimizer_active.turn_on_preserves_economy", coord._mode == "economy", f"mode={coord._mode}")
    _toggle(opt_sw, False)
    check("switch.optimizer_active.turn_off_sets_off", coord._mode == "off" and opt_sw.is_on is False, f"mode={coord._mode}")
    c_r = _restart(hass, entry)
    check("switch.optimizer_active.off_persists_restart", c_r._mode == "off", f"mode={c_r._mode}")
    _toggle(sws["optimizer_active"], True)
    check("switch.optimizer_active.turn_on_from_off_sets_auto", coord._mode == "auto", f"mode={coord._mode}")

    # 9. switch.away & 10. datetime.away_return
    away_sw = sws["away"]
    dt_ent = _by_key(_collect(dt_mod, entry, coord))["away_return"]
    future = (dt_util.now() + timedelta(hours=10)).replace(microsecond=0)
    asyncio.run(dt_ent.async_set_value(future))
    check("datetime.away_return.sets_without_activating", (not away_sw.is_on) and dt_ent.native_value is not None,
          f"away_on={away_sw.is_on} val={dt_ent.native_value}")
    _toggle(away_sw, True)
    check("switch.away.on_keeps_return", away_sw.is_on is True and dt_ent.native_value is not None,
          f"away_on={away_sw.is_on} val={dt_ent.native_value}")
    c_r = _restart(hass, entry)
    check("switch.away_and_datetime.persist_restart", c_r.away_state.override_active is True and c_r.away_state.override_return_iso is not None)
    # Test naive datetime passed to away_return.async_set_value
    naive_future = (dt_util.now() + timedelta(hours=14)).replace(tzinfo=None, microsecond=0)
    try:
        asyncio.run(dt_ent.async_set_value(naive_future))
        notes.append(f"datetime.away_return.naive_value -> stored={coord.away_state.override_return_iso} native={dt_ent.native_value}")
    except Exception as err:
        notes.append(f"datetime.away_return.naive_value raised {type(err).__name__}: {err}")
    # Turning away off clears away_return
    _toggle(away_sw, False)
    check("switch.away.off_clears_return", (not away_sw.is_on) and dt_ent.native_value is None,
          f"away_on={away_sw.is_on} val={dt_ent.native_value}")

    # Presence = not_home while override off: switch.away must stay OFF (docs/switch.py:137)
    hass.states.set("person.alice", FakeState("not_home"))
    asyncio.run(coord._update_current_state())
    asyncio.run(coord._resolve_away())
    check("switch.away.reflects_override_not_presence", coord.away_state.active is True and away_sw.is_on is False,
          f"away_active={coord.away_state.active} sw={away_sw.is_on}")
    hass.states.set("person.alice", FakeState("home"))

    # 11-14. DHW/Space Boost & Block switches (+ tankless gating + collision + full block + settling tail)
    hass_t, entry_t, coord_t = _make_coord(dhw=False)
    sws_t = _by_key(_collect(sw_mod, entry_t, coord_t))
    check("switches.dhw_unavailable_on_tankless",
          sws_t["dhw_boost"].available is False and sws_t["block_dhw"].available is False
          and sws_t["dhw_boost"].entity_registry_enabled_default is False
          and sws_t["block_dhw"].entity_registry_enabled_default is False,
          f"boost_avail={sws_t['dhw_boost'].available} block_avail={sws_t['block_dhw'].available}")

    # Test DHW block on ordinary install WITHOUT dhw_temp_entity (reading_ok['dhw_temperature']==False)
    bdhw_nosens, bspc_nosens = sws["dhw_boost"], sws["boost_space"]
    kdhw_nosens, kspc_nosens = sws["block_dhw"], sws["block_space"]
    boost.adopt_plan(coord, {"power": 0.5, "power_normalized": 0.2, "heat_pump_on": True, "mode": "heating", "dhw_power": 0.0, "dhw_heating_active": False})
    _toggle(kspc_nosens, True)
    _toggle(kdhw_nosens, True)
    boost.apply(coord, boost.BoostOverlay(max_power=4.0, max_temp=24.0, ecl_max=10.0, ecl_min=-10.0))
    check("switch.block_dhw.no_sensor_not_held_off_by_default_45",
          (kdhw_nosens.extra_state_attributes or {}).get("block_release") is None and coord._current_action.get("heat_pump_on") is False,
          f"reading_ok={coord._build_data_dict()['reading_ok']['dhw_temperature']} attrs={kdhw_nosens.extra_state_attributes} heat_pump_on={coord._current_action.get('heat_pump_on')}")
    _toggle(kdhw_nosens, False)
    _toggle(kspc_nosens, False)

    # Now test boost/block/full_block on install WITH configured dhw_temp_entity=52.0
    hass_d, entry_d, coord_d = _make_coord(extra_data={const.CONF_DHW_TEMP_ENTITY: "sensor.dhw_temp"})
    sws_d = _by_key(_collect(sw_mod, entry_d, coord_d))
    bdhw, bspc = sws_d["dhw_boost"], sws_d["boost_space"]
    kdhw, kspc = sws_d["block_dhw"], sws_d["block_space"]
    boost.adopt_plan(coord_d, {"power": 0.5, "power_normalized": 0.2, "heat_pump_on": True, "mode": "heating", "dhw_power": 0.0, "dhw_heating_active": False})
    _toggle(bdhw, True)
    _toggle(bspc, True)
    attrs_b = bspc.extra_state_attributes or {}
    check("switch.boost_space.on_and_attrs", bspc.is_on and {"started_at", "finishes_at", "duration"} <= set(attrs_b) and coord_d._mode == "auto",
          f"attrs={attrs_b} mode={coord_d._mode}")
    check("switch.dhw_boost.on_and_attrs", bdhw.is_on and {"started_at", "finishes_at", "duration"} <= set(bdhw.extra_state_attributes or {}),
          f"attrs={bdhw.extra_state_attributes}")
    # Check overlay on action
    boost.apply(coord_d, boost.BoostOverlay(max_power=4.0, max_temp=24.0, ecl_max=10.0, ecl_min=-10.0))
    check("switch.boost.overlays_action", coord_d._current_action.get("power") == 4.0 and coord_d._current_action.get("dhw_heating_active") is True,
          f"action={coord_d._current_action}")
    # Later press wins: Block Space clears Boost Space
    _toggle(kspc, True)
    check("switch.block_space.clears_boost_space", kspc.is_on and not bspc.is_on, f"block={kspc.is_on} boost={bspc.is_on}")
    # Single-channel block leaves heat_pump_on True
    boost.apply(coord_d, boost.BoostOverlay(max_power=4.0, max_temp=24.0, ecl_max=10.0, ecl_min=-10.0))
    check("switch.block_space.single_keeps_supply_on", coord_d._current_action.get("power") == 0.0 and coord_d._current_action.get("heat_pump_on") is True,
          f"action={coord_d._current_action}")
    # Both channels blocked -> full block zeroes heat_pump_on and mode="idle"
    _toggle(kdhw, True)
    boost.apply(coord_d, boost.BoostOverlay(max_power=4.0, max_temp=24.0, ecl_max=10.0, ecl_min=-10.0))
    check("switch.block_both.full_block_idle", coord_d._current_action.get("heat_pump_on") is False and coord_d._current_action.get("mode") == "idle",
          f"action={coord_d._current_action}")
    # Settling tail created on space boost end / block
    check("switch.boost_space.sets_settle_tail", boost.held_for(coord_d).space_settle_until is not None,
          f"tail={boost.held_for(coord_d).space_settle_until}")
    # Restart persists block_space and block_dhw
    c_r = _restart(hass_d, entry_d)
    hr = boost.held_for(c_r)
    check("switch.block.persists_restart", hr.block_active("space", dt_util.now()) and hr.block_active("dhw", dt_util.now()),
          f"blocked={list(hr.blocked)}")
    # Clear blocks and test safety-floor hold-off publishing block_release attribute
    _toggle(kdhw, False)
    _toggle(kspc, False)
    # Test block_space hold-off when room <= floor + margin (15.0)
    hass_d.states.set("sensor.indoor", FakeState("14.0"))
    asyncio.run(coord_d._update_current_state())
    check("switch.block_space.off_shows_release_reason", (kspc.extra_state_attributes or {}).get("block_release") == boost.RELEASE_ROOM,
          f"attrs={kspc.extra_state_attributes}")
    _toggle(kspc, True)
    boost.apply(coord_d, boost.BoostOverlay(max_power=4.0, max_temp=24.0, ecl_max=10.0, ecl_min=-10.0))
    check("switch.block_space.held_off_on_cold_room", (kspc.extra_state_attributes or {}).get("block_release") == boost.RELEASE_ROOM and coord_d._current_action.get("space_reason") != "blocked",
          f"attrs={kspc.extra_state_attributes} reason={coord_d._current_action.get('space_reason')}")

    # 15. switch.external_heat_ignore_block
    ext_sw = sws["external_heat_ignore_block"]
    _toggle(ext_sw, True)
    check("switch.extheat_ignore.on_and_persists", ext_sw.is_on is True, f"on={ext_sw.is_on}")
    c_r = _restart(hass, entry)
    check("switch.extheat_ignore.persists_restart", boost.extheat_block_ignored(c_r) is True)
    check("switch.extheat_ignore.inert_when_detection_off", ext_sw.extra_state_attributes == {"block_ignored": False},
          str(ext_sw.extra_state_attributes))
    # With external heat detection enabled and stove on -> block_ignored True
    hass_e, entry_e, coord_e = _make_coord(
        extra_data={const.CONF_EXTERNAL_HEAT_ENTITY: "binary_sensor.stove"},
        extra_options={const.CONF_EXTERNAL_HEAT_ENABLED: True},
        states={"binary_sensor.stove": FakeState("on")},
    )
    ext_sw_e = _by_key(_collect(sw_mod, entry_e, coord_e))["external_heat_ignore_block"]
    _toggle(ext_sw_e, True)
    asyncio.run(coord_e._update_current_state())
    coord_e.data = coord_e._build_data_dict()
    check("switch.extheat_ignore.active_when_fire_on", ext_sw_e.extra_state_attributes == {"block_ignored": True},
          str(ext_sw_e.extra_state_attributes))

    # 16 & 17. switch.hybrid_source & switch.hybrid_manual
    hass_h, entry_h, coord_h = _make_coord(
        extra_data={
            const.CONF_MIXING_VALVE_MODE: "manual",
            const.CONF_HYBRID_SOURCE_ENABLED: True,
            const.CONF_HYBRID_SOURCE_COST: 1.2,
        }
    )
    sws_h = _by_key(_collect(sw_mod, entry_h, coord_h))
    check("switches.hybrid_present_when_enabled", "hybrid_source" in sws_h and "hybrid_manual" in sws_h, str(sorted(sws_h)))
    h_src, h_man = sws_h["hybrid_source"], sws_h["hybrid_manual"]
    check("switch.hybrid.defaults", h_src.is_on is True and h_man.is_on is False, f"src={h_src.is_on} man={h_man.is_on}")
    _toggle(h_src, False)
    check("switch.hybrid_source.disables", h_src.is_on is False and hybrid_source.availability_reason(hybrid_source.flags_of(coord_h), cooling=False, mapped=False, state=None, stale=False) == "disabled")
    _toggle(h_man, True)
    check("switch.hybrid_manual.sets_manual", h_man.is_on is True and hybrid_source.flags_of(coord_h).manual is True)
    ch_r = _restart(hass_h, entry_h)
    check("switches.hybrid.persist_restart", hybrid_source.flags_of(ch_r).enabled is False and hybrid_source.flags_of(ch_r).manual is True,
          f"flags={hybrid_source.flags_of(ch_r)}")

    # 18. climate.heat_pump_optimizer
    hass_c, entry_c, coord_c = _make_coord()
    clim = _by_key(_collect(clim_mod, entry_c, coord_c))["heat_pump_optimizer"]
    check("climate.available_with_indoor", clim.available is True and clim.native_current_temperature == 21.4,
          f"avail={clim.available} curr={clim.native_current_temperature}")
    # Missing indoor reading -> unavailable and native_current_temperature None
    coord_c.data = {**coord_c.data, "reading_ok": {**(coord_c.data.get("reading_ok") or {}), "upper_floor_temperature": False, "dhw_temperature": False}, "dhw_temperature": 55.0}
    check("climate.unavail_without_indoor_and_no_fake_dhw", clim.available is False and clim.native_current_temperature is None and clim.extra_state_attributes.get("dhw_temperature") is None,
          f"avail={clim.available} curr={clim.native_current_temperature} dhw={clim.extra_state_attributes.get('dhw_temperature')}")
    # Restore reading_ok and check boost during MODE_OFF reports HEATING
    coord_c.data = {**coord_c.data, "reading_ok": {"upper_floor_temperature": True}, "current_action": {"heat_pump_on": True, "power_normalized": 1.0, "mode": "boost"}}
    asyncio.run(coord_c.async_set_mode("off", refresh=False))
    if perturb_climate_off:
        # Perturbation: simulate old bug where OFF masked active boost
        hvac_act = HVACAction.OFF
    else:
        hvac_act = clim.hvac_action
    check("climate.boost_during_off_reports_heating", hvac_act == HVACAction.HEATING and clim.preset_mode is None,
          f"action={hvac_act} preset={clim.preset_mode}")
    # Turn on from economy -> compare climate.async_turn_on vs switch.optimizer_active!
    asyncio.run(coord_c.async_set_mode("economy", refresh=False))
    asyncio.run(clim.async_turn_on())
    notes.append(f"climate.async_turn_on_from_economy -> mode={coord_c._mode} (switch.optimizer_active preserves 'economy')")
    # Set HVACMode.HEAT from economy -> sets MODE_COMFORT
    asyncio.run(coord_c.async_set_mode("economy", refresh=False))
    asyncio.run(clim.async_set_hvac_mode(HVACMode.HEAT))
    notes.append(f"climate.set_hvac_mode_HEAT_from_economy -> mode={coord_c._mode}")
    # Invalid preset_mode -> observe behaviour!
    asyncio.run(coord_c.async_set_mode("economy", refresh=False))
    try:
        asyncio.run(clim.async_set_preset_mode("not_a_preset"))
        check("climate.invalid_preset_refused", False, f"silently set mode={coord_c._mode} instead of raising")
    except Exception as err:
        check("climate.invalid_preset_refused", True, f"{type(err).__name__}: {err}")
    # async_set_temperature inside band vs outside band
    asyncio.run(clim.async_set_temperature(temperature=21.5))
    check("climate.set_temp_persists", entry_c.options.get(const.CONF_TARGET_TEMP) == 21.5, str(entry_c.options.get(const.CONF_TARGET_TEMP)))
    try:
        asyncio.run(clim.async_set_temperature(temperature=35.0))
        check("climate.set_temp_out_of_band_refused", False, "accepted 35.0")
    except ServiceValidationError as err:
        check("climate.set_temp_out_of_band_refused", err.translation_key.startswith("comfort_band_"), err.translation_key)
    # Check extra_state_attributes for predictive_info keys
    coord_c.data = {**coord_c.data, "predictive_info": {"solar_reduction_factor": 0.8, "wind_anticipation_factor": 1.1, "pre_heat_urgency": 0.5}}
    attrs_c = clim.extra_state_attributes
    check("climate.predictive_attrs", all(attrs_c.get(k) is not None for k in ("solar_reduction_factor", "wind_anticipation_factor", "pre_heat_urgency")),
          str({k: attrs_c.get(k) for k in ("solar_reduction_factor", "wind_anticipation_factor", "pre_heat_urgency")}))
    # Check whether coord_c._build_data_dict() populates those exact predictive_info keys!
    built = coord_c._build_data_dict()
    pi = built.get("predictive_info") or {}
    notes.append(f"climate.real_payload_predictive_info_keys={sorted(pi.keys())}")

    return passed, failures, notes


def main():
    t0 = time.thread_time()
    p0 = time.process_time()
    passed, failures, notes = _run(perturb_climate_off=False)
    _, pf, _ = _run(perturb_climate_off=True)
    dt = max(time.thread_time() - t0, 1e-9)
    dp = time.process_time() - p0
    load1 = os.getloadavg()[0]
    swapins = 0
    if Path("/proc/vmstat").exists():
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])

    for f in failures:
        print(f"FAIL: {f}")
    for n in notes:
        print(f"NOTE: {n}")
    print(f"RESULT entities_examined=18 count")
    print(f"RESULT checks_passed={len(passed)} count")
    print(f"RESULT failures={len(failures)} count")
    print(f"RESULT perturbed_failures={len(pf)} count")
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()

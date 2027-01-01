#!/usr/bin/env python3
"""D16.M6 restore matrix harness covering C1 (silent switch, GCHV night-mode, space circulation pump), all registered off_restore writers, disinfection, and known-open D16-s1-02/03/04 checks.

Metric: c1_triggers_passed = count of C1 checks passing restore-once expectations (silent switch off->on->off, silent switch on->off->on, GCHV 4 registers, space circulation pump); matrix_writers_tested = count of actuator writers exercised across mode_off, double mode_off, unload(final=True), unload(final=False), remove.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3-twin/m6_restore_matrix.py
Expected: c1_triggers_passed=16 count (all clean C1 paths restore once), matrix_writers_tested=10 count; plus known-open checks printed for non_findings citation.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import asyncio
import os
import resource
import sys
import time
from dataclasses import replace as dc_replace
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import patch

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../../.."))
sys.path.insert(0, os.path.join(REPO_ROOT, "tests"))
import harness  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
import heatpump_optimizer as integration  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    circulation,
    coordinator as coord_mod,
    heat_curve,
    number_restore,
    off_restore,
    pump_arbiter,
)
from heatpump_optimizer.const import (  # noqa: E402
    CONF_COMPRESSOR_FREQ_ENTITY,
    CONF_COMPRESSOR_FREQ_MAX_HZ,
    CONF_COMPRESSOR_FREQ_MIN_HZ,
    CONF_DHW_DISINFECTION_SWITCH_ENTITY,
    CONF_DHW_SETPOINT,
    CONF_DHW_SETPOINT_ENTITY,
    CONF_ECL110_DISPLACE_SET_TOPIC,
    CONF_FREQ_CONTROL_MODE,
    CONF_HEAT_CURVE_DISPLACE_ENTITY,
    CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_HEAT_PUMP_SWITCH_ENTITY,
    CONF_MIXING_VALVE_MODE,
    CONF_MIXING_VALVE_WRITE_ENTITY,
    CONF_PUMP_DUTY_MODE,
    CONF_QUIET_SILENT_WINDOWS,
    CONF_SPACE_PUMP_ENTITY,
    CONF_SPACE_SETPOINT_ENTITY,
    CONF_SPACE_SETPOINT_UNIT,
    CONF_VVC_PUMP_ENTITY,
    FREQ_MODE_CONTROL,
    MODE_AUTO,
    MODE_OFF,
)


def _sys_stats(t_proc0: float, t_thr0: float) -> tuple[float, float, int]:
    proc_dt = time.process_time() - t_proc0
    thr_dt = max(1e-9, time.thread_time() - t_thr0)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = int(getattr(resource.getrusage(resource.RUSAGE_SELF), "ru_nswap", 0))
    return proc_dt / thr_dt, load1, swapins


def _plan(now: datetime, *, space_kw: float = 3.0, dhw_kw: float = 0.0, sp: float = 21.0, room: float = 21.0):
    return SimpleNamespace(
        timestamps=[now, now + timedelta(minutes=15), now + timedelta(minutes=30)],
        power_schedule=[space_kw, space_kw, space_kw],
        dhw_power_schedule=[dhw_kw, dhw_kw, dhw_kw],
        optimal_setpoints=[sp, sp, sp],
        room_temp_trajectory=[room, room, room, room],
        duty_floor_kw=1.0,
        dhw_temp_trajectory=[50.0, 50.0, 50.0, 50.0],
        solve_band=None,
    )


async def _drive_c1_silent(init_state: str, trigger: str, *, duty_after: str = "control") -> tuple[int, list]:
    """C1: drive switch.pump_silent (initial off inside window or initial on outside window)."""
    t0 = datetime(2026, 12, 1, 22 if init_state == "off" else 12, 0, tzinfo=timezone.utc)
    expected_restore_svc = "turn_off" if init_state == "off" else "turn_on"
    cfg = {
        **harness._LC_DATA,
        CONF_PUMP_DUTY_MODE: "control",
        CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.pump_silent",
        CONF_QUIET_SILENT_WINDOWS: "22:00-06:00",
    }
    hass = harness.FakeHass({
        "switch.pump_silent": harness.FakeState(init_state, last_updated=t0),
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry = harness.FakeEntry(data=dict(cfg), options={}, entry_id=f"c1_sil_{init_state}_{trigger}_{duty_after}")
    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
        coord._mode = MODE_AUTO
        coord._pipeline.hub.result = _plan(t0)
        coord._pipeline.hub.solved_at = t0
        coord._pipeline.hub.action = {"mode": "auto", "heat_pump_on": True, "power": 3.0, "dhw_power": 0.0}
        entry.runtime_data = coord
        await off_restore.async_setup(hass, entry, coord.effective_config)
        await pump_arbiter.apply(coord, t0)
        hass.states.set("switch.pump_silent", harness.FakeState("on" if init_state == "off" else "off", last_updated=t0))

    hass.services.calls.clear()
    t1 = t0 + timedelta(minutes=1)
    with patch.object(dt_util, "now", return_value=t1), patch.object(dt_util, "utcnow", return_value=t1):
        if trigger == "mode_off":
            await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_AUTO, MODE_OFF)
            await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_OFF, MODE_OFF)
        elif trigger == "unload_final":
            await coord.async_shutdown(lambda: off_restore.async_unload(hass, entry, coord.effective_config, final=True))
        elif trigger == "reload":
            entry.options = {CONF_PUMP_DUTY_MODE: duty_after}
            await coord.async_shutdown(lambda: off_restore.async_unload(hass, entry, coord.effective_config, final=False))
            coord2 = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
            coord2._mode = MODE_AUTO
            coord2._pipeline.hub.result = _plan(t1)
            coord2._pipeline.hub.solved_at = t1
            entry.runtime_data = coord2
            await off_restore.async_setup(hass, entry, coord2.effective_config)
        elif trigger == "remove":
            await coord.async_shutdown(lambda: off_restore.async_unload(hass, entry, coord.effective_config, final=False))
            await integration.async_remove_entry(hass, entry)

    calls = list(hass.services.calls)
    restored_count = sum(1 for _, svc, d in calls if d.get("entity_id") == "switch.pump_silent" and svc == expected_restore_svc)
    want = 0 if (trigger == "reload" and duty_after == "control") else 1
    return int(restored_count == want), calls


async def _drive_c1_gchv(trigger: str, *, duty_after: str = "control") -> tuple[int, list]:
    """C1: drive GCHV night-mode 4 registers through the four triggers."""
    t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
    prefix = "hp"
    cap_ent = f"binary_sensor.{prefix}_night_mode_frequency_reduction_active"
    reg_ids = {
        "start_hour": f"number.{prefix}_night_mode_start_hour",
        "start_minute": f"number.{prefix}_night_mode_start_minute",
        "end_hour": f"number.{prefix}_night_mode_end_hour",
        "end_minute": f"number.{prefix}_night_mode_end_minute",
    }
    baselines = {"start_hour": 23, "start_minute": 30, "end_hour": 7, "end_minute": 15}
    cfg = {
        **harness._LC_DATA,
        CONF_PUMP_DUTY_MODE: "control",
        CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: cap_ent,
        CONF_QUIET_SILENT_WINDOWS: "22:00-06:00",
    }
    hass = harness.FakeHass({
        cap_ent: harness.FakeState("off", last_updated=t0),
        reg_ids["start_hour"]: harness.FakeState("23", last_updated=t0, attributes={"min": 0, "max": 23, "step": 1}),
        reg_ids["start_minute"]: harness.FakeState("30", last_updated=t0, attributes={"min": 0, "max": 59, "step": 1}),
        reg_ids["end_hour"]: harness.FakeState("7", last_updated=t0, attributes={"min": 0, "max": 23, "step": 1}),
        reg_ids["end_minute"]: harness.FakeState("15", last_updated=t0, attributes={"min": 0, "max": 59, "step": 1}),
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry = harness.FakeEntry(data=dict(cfg), options={}, entry_id=f"c1_gchv_{trigger}_{duty_after}")
    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
        coord._mode = MODE_AUTO
        coord._pipeline.hub.result = _plan(t0)
        coord._pipeline.hub.solved_at = t0
        coord._pipeline.hub.action = {"mode": "auto", "heat_pump_on": True, "power": 3.0, "dhw_power": 0.0}
        entry.runtime_data = coord
        await off_restore.async_setup(hass, entry, coord.effective_config)
        await pump_arbiter.apply(coord, t0)

    hass.services.calls.clear()
    t1 = t0 + timedelta(minutes=1)
    with patch.object(dt_util, "now", return_value=t1), patch.object(dt_util, "utcnow", return_value=t1):
        if trigger == "mode_off":
            await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_AUTO, MODE_OFF)
            await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_OFF, MODE_OFF)
        elif trigger == "unload_final":
            await coord.async_shutdown(lambda: off_restore.async_unload(hass, entry, coord.effective_config, final=True))
        elif trigger == "reload":
            entry.options = {CONF_PUMP_DUTY_MODE: duty_after}
            await coord.async_shutdown(lambda: off_restore.async_unload(hass, entry, coord.effective_config, final=False))
            coord2 = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
            coord2._mode = MODE_AUTO
            coord2._pipeline.hub.result = _plan(t1)
            coord2._pipeline.hub.solved_at = t1
            entry.runtime_data = coord2
            await off_restore.async_setup(hass, entry, coord2.effective_config)
        elif trigger == "remove":
            await coord.async_shutdown(lambda: off_restore.async_unload(hass, entry, coord.effective_config, final=False))
            await integration.async_remove_entry(hass, entry)

    calls = list(hass.services.calls)
    want = 0 if (trigger == "reload" and duty_after == "control") else 1
    ok = all(
        sum(1 for _, _, d in calls if d.get("entity_id") == reg_ids[k] and d.get("value") == v) == want
        for k, v in baselines.items()
    )
    return int(ok), calls


async def _drive_c1_space_pump(trigger: str) -> tuple[int, list]:
    """C1: drive space_circulation_pump_entity via _space_pump_to_drive and circulation.SPACE."""
    t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
    cfg = {
        **harness._LC_DATA,
        CONF_SPACE_PUMP_ENTITY: "switch.space_pump",
    }
    hass = harness.FakeHass({
        "switch.space_pump": harness.FakeState("on", last_updated=t0),
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry = harness.FakeEntry(data=dict(cfg), options={}, entry_id=f"c1_sp_{trigger}")
    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
        coord._mode = MODE_AUTO
        coord._pipeline.hub.result = _plan(t0, space_kw=0.0, dhw_kw=0.0)
        coord._pipeline.hub.solved_at = t0
        entry.runtime_data = coord
        assert coord_mod._space_pump_to_drive(coord) == "switch.space_pump"
        await off_restore.async_setup(hass, entry, coord.effective_config)
        # Arm circulation.SPACE (baseline=on -> 1.0) and turn pump off.
        if trigger == "stop":
            circulation._standing(entry).alone = True
            await circulation.command(hass, entry, coord._ctx._config, circulation.SPACE, False, "tank_stop")
        else:
            armed = await off_restore.async_arm(hass, entry, coord._ctx._config, circulation.SPACE)
            assert armed
            await hass.services.async_call("homeassistant", "turn_off", {"entity_id": "switch.space_pump"}, blocking=True)
        hass.states.set("switch.space_pump", harness.FakeState("off", last_updated=t0))

    hass.services.calls.clear()
    t1 = t0 + timedelta(minutes=1)
    with patch.object(dt_util, "now", return_value=t1), patch.object(dt_util, "utcnow", return_value=t1):
        if trigger == "mode_off":
            await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_AUTO, MODE_OFF)
            await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_OFF, MODE_OFF)
        elif trigger == "unload_final":
            await coord.async_shutdown(lambda: off_restore.async_unload(hass, entry, coord.effective_config, final=True))
        elif trigger == "unload_reload":
            await coord.async_shutdown(lambda: off_restore.async_unload(hass, entry, coord.effective_config, final=False))
        elif trigger == "remove":
            await coord.async_shutdown(lambda: off_restore.async_unload(hass, entry, coord.effective_config, final=False))
            await integration.async_remove_entry(hass, entry)
        elif trigger == "stop":
            await off_restore.async_let_go(hass, entry, coord.effective_config, "stop")

    calls = list(hass.services.calls)
    restored = sum(1 for _, svc, d in calls if d.get("entity_id") == "switch.space_pump" and svc == "turn_on")
    return int(restored == 1), calls


async def _drive_other_writers() -> dict[str, int]:
    """Verify restore-once on remaining registered off_restore keys + disinfection."""
    t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
    out: dict[str, int] = {}
    cases = [
        ("pump_arbiter_supply", {CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp_power", CONF_PUMP_DUTY_MODE: "control"},
         "switch.hp_power", harness.FakeState("on", last_updated=t0), "turn_on", pump_arbiter.SUPPLY, "off"),
        ("pump_arbiter_space", {CONF_SPACE_SETPOINT_ENTITY: "number.hp_space", CONF_SPACE_SETPOINT_UNIT: "indoor", CONF_PUMP_DUTY_MODE: "control"},
         "number.hp_space", harness.FakeState("21", last_updated=t0, unit="°C", attributes={"min": 15, "max": 28, "step": 0.5}), "set_value", pump_arbiter.CONSUMER, "19"),
        ("circulation_dhw", {CONF_VVC_PUMP_ENTITY: "switch.dhw_pump"},
         "switch.dhw_pump", harness.FakeState("on", last_updated=t0), "turn_on", circulation.DHW, "off"),
        ("heat_curve", {CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.hc_offset"},
         "number.hc_offset", harness.FakeState("0", last_updated=t0, attributes={"min": -5, "max": 5, "step": 0.5}), "set_value", heat_curve.CONSUMER, "2"),
        ("compressor_frequency", {CONF_COMPRESSOR_FREQ_ENTITY: "number.hp_freq", CONF_COMPRESSOR_FREQ_MIN_HZ: 20, CONF_COMPRESSOR_FREQ_MAX_HZ: 90, CONF_FREQ_CONTROL_MODE: FREQ_MODE_CONTROL},
         "number.hp_freq", harness.FakeState("35", last_updated=t0, unit="Hz", attributes={"min": 20, "max": 90, "step": 1}), "set_value", number_restore.FREQUENCY_RESTORE, "55"),
        ("mixing_valve_target", {CONF_MIXING_VALVE_WRITE_ENTITY: "number.valve_t", CONF_MIXING_VALVE_MODE: "smart_write"},
         "number.valve_t", harness.FakeState("35", last_updated=t0, unit="°C", attributes={"min": 20, "max": 60, "step": 1}), "set_value", number_restore.VALVE_RESTORE, "45"),
    ]
    for name, extra_cfg, eid, init_st, want_svc, key, written_val in cases:
        hass = harness.FakeHass({
            eid: init_st,
            "sensor.prices": harness.FakeState("0.5", last_updated=t0),
            "weather.home": harness.FakeState("cloudy", last_updated=t0),
        })
        entry = harness.FakeEntry(data={**harness._LC_DATA, **extra_cfg}, options={}, entry_id=f"m6_{name}")
        with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
            coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
            entry.runtime_data = coord
            await off_restore.async_setup(hass, entry, coord.effective_config)
            assert await off_restore.async_arm(hass, entry, coord._ctx._config, key), f"failed to arm {key}"
            hass.states.set(eid, harness.FakeState(written_val, last_updated=t0, unit=init_st.unit if hasattr(init_st, "unit") else None, attributes=init_st.attributes))
            hass.services.calls.clear()
            await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_AUTO, MODE_OFF)
            await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_OFF, MODE_OFF)
        hits = sum(1 for _, svc, d in hass.services.calls if d.get("entity_id") == eid and svc == want_svc)
        out[name] = int(hits == 1)

    # heat_curve MQTT consumer (non-entity neutral=0.0).
    hass_m = harness.FakeHass({
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry_m = harness.FakeEntry(data={**harness._LC_DATA, CONF_ECL110_DISPLACE_SET_TOPIC: "ecl110/displace/set"}, options={}, entry_id="m6_mqtt")
    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        coord_m = coord_mod.HeatPumpOptimizerCoordinator(hass_m, entry_m, skip_first_solve=True)
        entry_m.runtime_data = coord_m
        await off_restore.async_setup(hass_m, entry_m, coord_m.effective_config)
        assert await off_restore.async_arm(hass_m, entry_m, coord_m._ctx._config, heat_curve.MQTT_CONSUMER)
        hass_m.services.calls.clear()
        await off_restore.async_mode_change(hass_m, entry_m, coord_m.effective_config, MODE_AUTO, MODE_OFF)
        await off_restore.async_mode_change(hass_m, entry_m, coord_m.effective_config, MODE_OFF, MODE_OFF)
    mqtt_hits = sum(1 for dom, svc, d in hass_m.services.calls if dom == "mqtt" and svc == "publish" and d.get("topic") == "ecl110/displace/set")
    out["heat_curve_mqtt"] = int(mqtt_hits == 1)

    # Disinfection switch: async_release_switch on unload (no EVENT_HOMEASSISTANT_STOP registration).
    hass_d = harness.FakeHass({
        "switch.hp_disinfect": harness.FakeState("on", last_updated=t0),
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry_d = harness.FakeEntry(data={**harness._LC_DATA, CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.hp_disinfect"}, options={}, entry_id="m6_disinfect")
    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        coord_d = coord_mod.HeatPumpOptimizerCoordinator(hass_d, entry_d, skip_first_solve=True)
        entry_d.runtime_data = coord_d
        coord_d._legionella.disinfect.owned = ["switch.hp_disinfect"]
        orig = hass_d.services.async_call
        async def _echo(dom, svc, data, blocking=False):
            r = await orig(dom, svc, data, blocking=blocking)
            if data.get("entity_id") == "switch.hp_disinfect":
                hass_d.states.set("switch.hp_disinfect", harness.FakeState("off" if svc == "turn_off" else "on", last_updated=t0))
            return r
        with patch.object(coord_d._legionella.disinfect, "_service", _echo):
            await coord_d.async_shutdown(lambda: off_restore.async_unload(hass_d, entry_d, coord_d.effective_config, final=True))
    out["disinfection_unload"] = int(any(d.get("entity_id") == "switch.hp_disinfect" and svc == "turn_off" for _, svc, d in hass_d.services.calls))
    return out


async def _check_known_open() -> dict[str, str]:
    """Re-verify known-open D16-s1-02, D16-s1-03, D16-s1-04 for non_findings citation."""
    notes: dict[str, str] = {}
    t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)

    # D16-s1-02: space-only step, no heating-only mode, cold tank 20 C -> check DHW setpoint written.
    hass2 = harness.FakeHass({
        "select.hp_mode": harness.FakeState("Heating + DHW", last_updated=t0, attributes={"options": ["Heating + DHW", "Cooling + DHW"]}),
        "number.hp_dhw": harness.FakeState("50", last_updated=t0, unit="°C", attributes={"min": 25, "max": 60, "step": 1}),
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry2 = harness.FakeEntry(data={**harness._LC_DATA, CONF_PUMP_DUTY_MODE: "control", CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode", CONF_DHW_SETPOINT_ENTITY: "number.hp_dhw", CONF_DHW_SETPOINT: 50}, options={}, entry_id="ko_02")
    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        c2 = coord_mod.HeatPumpOptimizerCoordinator(hass2, entry2, skip_first_solve=True)
        c2._mode = MODE_AUTO
        c2._pipeline.hub.result = _plan(t0, space_kw=3.0, dhw_kw=0.0)
        c2._pipeline.hub.solved_at = t0
        c2._pipeline.hub.action = {"mode": "auto", "heat_pump_on": True, "power": 3.0, "dhw_power": 0.0}
        c2._ctx._current_state.dhw_temperature = 20.0
        c2._ctx._thermal_params.dhw_enabled = True
        entry2.runtime_data = c2
        await off_restore.async_setup(hass2, entry2, c2.effective_config)
        await pump_arbiter.apply(c2, t0)
    dhw_val = next((d.get("value") for _, svc, d in hass2.services.calls if d.get("entity_id") == "number.hp_dhw"), None)
    notes["D16-s1-02"] = f"dhw_gate_written={dhw_val}"

    # D16-s1-03: space boost on indoor set-point entity.
    hass3 = harness.FakeHass({
        "number.hp_space": harness.FakeState("20", last_updated=t0, unit="°C", attributes={"min": 15, "max": 28, "step": 0.5}),
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry3 = harness.FakeEntry(data={**harness._LC_DATA, CONF_PUMP_DUTY_MODE: "control", CONF_SPACE_SETPOINT_ENTITY: "number.hp_space", CONF_SPACE_SETPOINT_UNIT: "indoor"}, options={}, entry_id="ko_03")
    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        c3 = coord_mod.HeatPumpOptimizerCoordinator(hass3, entry3, skip_first_solve=True)
        c3._mode = MODE_AUTO
        c3._pipeline.hub.result = _plan(t0, space_kw=3.0, dhw_kw=0.0, sp=21.5)
        c3._pipeline.hub.solved_at = t0
        c3._pipeline.hub.action = {"mode": "auto", "heat_pump_on": True, "power": 3.0, "dhw_power": 0.0, "setpoint": 21.5}
        entry3.runtime_data = c3
        await off_restore.async_setup(hass3, entry3, c3.effective_config)
        await pump_arbiter.apply(c3, t0)
    sp_val = next((d.get("value") for _, svc, d in hass3.services.calls if d.get("entity_id") == "number.hp_space"), None)
    notes["D16-s1-03"] = f"indoor_setpoint_written={sp_val}"

    # D16-s1-04: plan goes stale on idle step with supply switch off.
    hass4 = harness.FakeHass({
        "switch.hp_power": harness.FakeState("on", last_updated=t0),
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry4 = harness.FakeEntry(data={**harness._LC_DATA, CONF_PUMP_DUTY_MODE: "control", CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp_power"}, options={}, entry_id="ko_04")
    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        c4 = coord_mod.HeatPumpOptimizerCoordinator(hass4, entry4, skip_first_solve=True)
        c4._mode = MODE_AUTO
        c4._pipeline.hub.result = _plan(t0, space_kw=0.0, dhw_kw=0.0)
        c4._pipeline.hub.solved_at = t0
        entry4.runtime_data = c4
        await off_restore.async_setup(hass4, entry4, c4.effective_config)
        await pump_arbiter.switch_supply(hass4, entry4, c4._ctx._config, "switch.hp_power", False, "idle")
        hass4.states.set("switch.hp_power", harness.FakeState("off", last_updated=t0))
        hass4.services.calls.clear()
    t_stale = t0 + timedelta(hours=3)
    with patch.object(dt_util, "now", return_value=t_stale), patch.object(dt_util, "utcnow", return_value=t_stale):
        stale = await coord_mod._async_hand_back(c4)
    back_on = any(d.get("entity_id") == "switch.hp_power" and svc == "turn_on" for _, svc, d in hass4.services.calls)
    notes["D16-s1-04"] = f"stale={stale},supply_restored={back_on}"
    return notes


async def _main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    c1_results: list[tuple[str, int]] = []
    for init_s in ("off", "on"):
        for trig in ("mode_off", "unload_final", "reload", "remove"):
            ok, _ = await _drive_c1_silent(init_s, trig, duty_after="control" if trig == "reload" else "off")
            c1_results.append((f"silent_{init_s}_{trig}", ok))
    for trig in ("mode_off", "unload_final", "reload", "remove"):
        ok, _ = await _drive_c1_gchv(trig, duty_after="control" if trig == "reload" else "off")
        c1_results.append((f"gchv_{trig}", ok))
    for trig in ("mode_off", "unload_final", "unload_reload", "remove", "stop"):
        ok, _ = await _drive_c1_space_pump(trig)
        c1_results.append((f"space_pump_{trig}", ok))

    # Extra C1 reload with duty_mode changed control->off (no fault): confirms clean restore!
    ok_sil_chg, _ = await _drive_c1_silent("off", "reload", duty_after="off")
    ok_gchv_chg, _ = await _drive_c1_gchv("reload", duty_after="off")
    c1_results.append(("silent_off_reload_to_off", ok_sil_chg))
    c1_results.append(("gchv_reload_to_off", ok_gchv_chg))

    other = await _drive_other_writers()
    known = await _check_known_open()
    tf, load1, swapins = _sys_stats(t_proc0, t_thr0)

    for k, v in c1_results:
        print(f"C1 {k}={v}")
    for k, v in other.items():
        print(f"OTHER {k}={v}")
    for k, v in known.items():
        print(f"KNOWN {k}: {v}")

    c1_passed = sum(v for _, v in c1_results)
    other_passed = sum(other.values())
    print(f"RESULT c1_checks_total={len(c1_results)} count")
    print(f"RESULT c1_checks_passed={c1_passed} count")
    print(f"RESULT other_writers_total={len(other)} count")
    print(f"RESULT other_writers_passed={other_passed} count")
    print(f"RESULT matrix_writers_tested={len(other) + 3} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))

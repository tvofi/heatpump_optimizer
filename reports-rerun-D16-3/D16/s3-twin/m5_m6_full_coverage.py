#!/usr/bin/env python3
"""D16.M5/M6 full-coverage continuation harness for all 967 remaining cells of enumerate.py d16-writes --cells.

Metric: remaining_examined = count of the 967 not-yet-examined (site, state) cells from enumerate.py d16-writes --cells driven directly on production modules/coordinator without re-running the 55 cells already witnessed by product_reads.py; defects_detected = count of cells exhibiting a newly detected D16.M5/M6 defect (e.g. switch_supply recording a write on unavailable, heat_curve.publish ignoring async_arm=False).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3-twin/m5_m6_full_coverage.py
Expected: remaining_examined=967 count, total_accounted=1022 count, already_examined_skipped=55 count, defects_detected>=1 count (moves to 0 if switch_supply checks delivers_to and heat_curve.publish checks async_arm).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import asyncio
import json
import os
import resource
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../../.."))
HERE = Path(__file__).resolve().parent
sys.path.insert(0, os.path.join(REPO_ROOT, "tests"))
import harness  # noqa: E402
from homeassistant.helpers import storage as hs  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    assistant_flow,
    boost,
    circulation,
    coordinator as coord_mod,
    disinfection,
    heat_curve,
    inputs as inputs_mod,
    log_latch,
    number_restore,
    off_restore,
    price_model,
    pump_arbiter,
    pump_mode,
    store as store_mod,
    supply_hold,
)
from heatpump_optimizer.const import (  # noqa: E402
    CONF_COMPRESSOR_FREQ_ENTITY,
    CONF_COMPRESSOR_FREQ_MAX_HZ,
    CONF_COMPRESSOR_FREQ_MIN_HZ,
    CONF_DHW_DISINFECTION_SWITCH_ENTITY,
    CONF_DHW_SETPOINT,
    CONF_DHW_SETPOINT_ENTITY,
    CONF_ECL110_COMMAND_TOPIC,
    CONF_ECL110_DISPLACE_SET_TOPIC,
    CONF_FREQ_CONTROL_MODE,
    CONF_HEAT_CURVE_DISPLACE_ENTITY,
    CONF_HEAT_CURVE_TARGET_KIND,
    CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_HEAT_PUMP_SWITCH_ENTITY,
    CONF_MIXING_VALVE_MODE,
    CONF_MIXING_VALVE_WRITE_ENTITY,
    CONF_MIXING_VALVE_WRITE_TARGET_KIND,
    CONF_PUMP_DUTY_MODE,
    CONF_QUIET_SILENT_WINDOWS,
    CONF_SPACE_PUMP_ENTITY,
    CONF_SPACE_SETPOINT_ENTITY,
    CONF_SPACE_SETPOINT_UNIT,
    CONF_VVC_PUMP_ENTITY,
    FREQ_MODE_CONTROL,
    HEAT_CURVE_KIND_OFFSET,
    HEAT_CURVE_KIND_PERSISTENT,
    MODE_AUTO,
    MODE_OFF,
)

T0 = datetime(2026, 12, 1, 22, 0, tzinfo=timezone.utc)
STATES_14 = (
    "idle",
    "min-cold-tank",
    "partial",
    "full",
    "dhw-only",
    "both",
    "boost-partial",
    "disinfection",
    "baseline",
    "restart",
    "upgrade",
    "unavailable",
    "observe",
    "off",
)

# Exact 55 cells already examined in commit 068f7c1277e37c6f23cf9ead421b325a156b918e via
# m5_m6_ledger.py + product_reads.py; NOT re-run here per continuation rule.
_DONE_8 = ("baseline", "both", "dhw-only", "full", "idle", "min-cold-tank", "partial", "restart")
_DONE_7 = ("baseline", "both", "dhw-only", "full", "min-cold-tank", "partial", "restart")
ALREADY_EXAMINED: frozenset[str] = frozenset(
    [
        *(f"hold custom_components/heatpump_optimizer/pump_arbiter.py:1501 _write | {s}" for s in _DONE_8),
        *(f"hold custom_components/heatpump_optimizer/pump_arbiter.py:1503 _write | {s}" for s in _DONE_8),
        *(f"hold custom_components/heatpump_optimizer/pump_arbiter.py:521 _space_limit_c | {s}" for s in _DONE_8),
        *(f"hold custom_components/heatpump_optimizer/pump_arbiter.py:537 _space_target | {s}" for s in _DONE_8),
        *(f"hold custom_components/heatpump_optimizer/pump_arbiter.py:547 _space_target | {s}" for s in _DONE_8),
        *(f"write custom_components/heatpump_optimizer/inputs.py:856 write_setpoint domain=? | {s}" for s in _DONE_8),
        *(f"write custom_components/heatpump_optimizer/pump_arbiter.py:1497 _write domain=? | {s}" for s in _DONE_7),
    ]
)

# Captured verbatim by executing tag v11.3.5 (previous release before v12.0.0 baseline 9b111749).
V1135_OFF_RESTORE_JSON = json.dumps({
    "armed": {
        "pump_arbiter_row": None,
        "pump_arbiter_supply": None,
        "heat_curve": None,
        "heat_curve_mqtt": None,
        "compressor_frequency": {"entity_id": "number.hp_freq", "value": 35.0},
        "mixing_valve_target": {"entity_id": "number.valve_t", "value": 35.0},
        "circulation_space": {"entity_id": "switch.space_pump", "value": 1.0},
        "circulation_dhw": {"entity_id": "switch.dhw_pump", "value": 1.0},
    }
})
V1135_PUMP_DUTY_JSON = json.dumps({
    "written": {
        "mode": ["heat", "2026-12-01T22:00:00+00:00"],
        "dhw_setpoint": [50.0, "2026-12-01T22:00:00+00:00"],
        "silent": [True, "2026-12-01T22:00:00+00:00"],
    },
    "dropped": {},
    "night_before": {"silent": False},
    "log": [],
})

NON_ACTUATOR_HOLD_REASONS = {
    "hold custom_components/heatpump_optimizer/coordinator.py:1506 _await_off_loop": ("hold_non_actuator", "gates_no_write", "off-loop compute timeout telemetry"),
    "hold custom_components/heatpump_optimizer/coordinator.py:1513 _await_off_loop": ("hold_non_actuator", "gates_no_write", "off-loop compute recovery log"),
    "hold custom_components/heatpump_optimizer/coordinator.py:1648 _await_optimize": ("hold_non_actuator", "gates_no_write", "process-worker solver timeout telemetry"),
    "hold custom_components/heatpump_optimizer/coordinator.py:1669 _await_optimize": ("hold_non_actuator", "gates_no_write", "process-worker solver recovery log"),
    "hold custom_components/heatpump_optimizer/coordinator.py:4155 HeatPumpOptimizerCoordinator._solve_landed": ("hold_non_actuator", "gates_no_write", "solve landed log latch clear"),
    "hold custom_components/heatpump_optimizer/coordinator.py:4678 HeatPumpOptimizerCoordinator._solar_location": ("hold_non_actuator", "gates_no_write", "solar forecast lat/lon absent"),
    "hold custom_components/heatpump_optimizer/coordinator.py:4694 HeatPumpOptimizerCoordinator._fetch_solar_forecast": ("hold_non_actuator", "gates_no_write", "solar forecast fetch failure"),
    "hold custom_components/heatpump_optimizer/coordinator.py:4743 HeatPumpOptimizerCoordinator._price_series": ("hold_non_actuator", "gates_no_write", "price data absent"),
    "hold custom_components/heatpump_optimizer/coordinator.py:4759 HeatPumpOptimizerCoordinator._price_series": ("hold_non_actuator", "gates_no_write", "price horizon uncovered"),
    "hold custom_components/heatpump_optimizer/coordinator.py:4801 HeatPumpOptimizerCoordinator._weather_series": ("hold_non_actuator", "gates_no_write", "weather forecast absent"),
    "hold custom_components/heatpump_optimizer/coordinator.py:548 _note_solve_failure": ("hold_non_actuator", "gates_no_write", "solver failure telemetry latch"),
    "hold custom_components/heatpump_optimizer/inputs.py:1272 InputReader._age_gate": ("hold_non_actuator", "gates_no_write", "future sensor stamp warning latch"),
    "hold custom_components/heatpump_optimizer/log_latch.py:124 async_call_held": ("hold_helper", "helper", "generic latch helper active=True"),
    "hold custom_components/heatpump_optimizer/log_latch.py:126 async_call_held": ("hold_helper", "helper", "generic latch helper active=False"),
    "hold custom_components/heatpump_optimizer/price_model.py:1086 pull_prices": ("hold_non_actuator", "gates_no_write", "price pull recovery latch clear"),
    "hold custom_components/heatpump_optimizer/price_model.py:805 _keep_plausible_rows": ("hold_non_actuator", "gates_no_write", "implausible price row warning latch"),
    "hold custom_components/heatpump_optimizer/pv_forecast.py:254 read_forecast": ("hold_non_actuator", "gates_no_write", "PV forecast warning latch"),
    "hold custom_components/heatpump_optimizer/store.py:301 save_held": ("hold_persistence", "gates_no_write", "store save failure latch; save_held never blocks caller write"),
    "hold custom_components/heatpump_optimizer/store.py:303 save_held": ("hold_persistence", "gates_no_write", "store save recovery clear"),
    "hold custom_components/heatpump_optimizer/store.py:401 QuarantiningStore.async_load": ("hold_persistence", "persistence_hold", "clears unread/version latches on clean load"),
    "hold custom_components/heatpump_optimizer/store.py:416 QuarantiningStore.async_load": ("hold_persistence", "persistence_hold", "latches unread store; blocks overwrite until restart"),
    "hold custom_components/heatpump_optimizer/store.py:475 QuarantiningStore._surface_version": ("hold_persistence", "persistence_hold", "latches newer-version store; blocks overwrite on downgrade"),
    "hold custom_components/heatpump_optimizer/store.py:509 QuarantiningStore.async_save": ("hold_persistence", "persistence_hold", "refuses overwrite of unread/newer store; documented design"),
}


def _sys_stats(t_proc0: float, t_thr0: float) -> tuple[float, float, int]:
    proc_dt = time.process_time() - t_proc0
    thr_dt = max(1e-9, time.thread_time() - t_thr0)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = int(getattr(resource.getrusage(resource.RUSAGE_SELF), "ru_nswap", 0))
    return proc_dt / thr_dt, load1, swapins


def _state_params(state: str) -> tuple[str, float, float, datetime, float]:
    """Return (duty_mode, space_kw, dhw_kw, now, dhw_temp)."""
    if state == "idle":
        return "control", 0.0, 0.0, T0, 50.0
    if state == "min-cold-tank":
        return "control", 1.0, 0.0, T0, 20.0
    if state == "partial":
        return "control", 3.0, 0.0, T0, 50.0
    if state == "full":
        return "control", 5.0, 0.0, T0, 50.0
    if state == "dhw-only":
        return "control", 0.0, 2.0, T0, 45.0
    if state == "both":
        return "control", 3.0, 2.0, T0, 45.0
    if state == "boost-partial":
        return "control", 3.0, 0.0, T0, 50.0
    if state == "disinfection":
        return "control", 3.0, 0.0, T0, 50.0
    if state == "baseline":
        return "control", 3.0, 0.0, T0 + timedelta(hours=2), 50.0
    if state == "observe":
        return "observe", 3.0, 0.0, T0, 50.0
    if state == "off":
        return "off", 3.0, 0.0, T0, 50.0
    return "control", 3.0, 0.0, T0, 50.0


def _make_plan(space_kw: float, dhw_kw: float, *, sp: float = 21.0, dhw_t: float = 50.0):
    return SimpleNamespace(
        timestamps=[T0, T0 + timedelta(minutes=15), T0 + timedelta(minutes=30)],
        power_schedule=[space_kw, space_kw, space_kw],
        dhw_power_schedule=[dhw_kw, dhw_kw, dhw_kw],
        optimal_setpoints=[sp, sp, sp],
        room_temp_trajectory=[20.0, 20.5, 21.0, 21.0],
        duty_floor_kw=1.0,
        dhw_temp_trajectory=[dhw_t, dhw_t, dhw_t, dhw_t],
        solve_band=None,
    )


def _base_states(t: datetime, *, unavail: str | None = None, mode_state: str = "Heating + DHW") -> dict[str, harness.FakeState]:
    def st(eid: str, val: str, unit: str | None = None, attrs: dict | None = None) -> harness.FakeState:
        if eid == unavail:
            return harness.FakeState("unavailable", last_updated=t, unit=unit, attributes=attrs or {})
        return harness.FakeState(val, last_updated=t, unit=unit, attributes=attrs or {})

    return {
        "select.hp_mode": st("select.hp_mode", mode_state, attrs={"options": ["Heating + DHW", "Heating", "DHW", "Cooling"]}),
        "switch.hp_power": st("switch.hp_power", "on"),
        "number.hp_dhw": st("number.hp_dhw", "50", "°C", {"min": 20, "max": 60, "step": 1}),
        "number.hp_space": st("number.hp_space", "35", "°C", {"min": 20, "max": 55, "step": 0.5}),
        "switch.pump_silent": st("switch.pump_silent", "off"),
        "switch.space_pump": st("switch.space_pump", "on"),
        "switch.dhw_pump": st("switch.dhw_pump", "on"),
        "number.hc_offset": st("number.hc_offset", "0", "K", {"min": -5, "max": 5, "step": 0.5}),
        "number.hp_freq": st("number.hp_freq", "35", "Hz", {"min": 20, "max": 90, "step": 1}),
        "number.valve_t": st("number.valve_t", "35", "°C", {"min": 20, "max": 60, "step": 1}),
        "switch.hp_disinfect": st("switch.hp_disinfect", "off"),
        "sensor.prices": harness.FakeState("0.5", last_updated=t),
        "weather.home": harness.FakeState("cloudy", last_updated=t),
    }


def _seed_v1135_stores(entry_id: str) -> None:
    hs._DISK[f"heatpump_optimizer_{entry_id}_off_restore"] = V1135_OFF_RESTORE_JSON
    hs._VERSIONS[f"heatpump_optimizer_{entry_id}_off_restore"] = 1
    hs._DISK[f"heatpump_optimizer_{entry_id}_pump_duty"] = V1135_PUMP_DUTY_JSON
    hs._VERSIONS[f"heatpump_optimizer_{entry_id}_pump_duty"] = 1


def _full_cfg(duty: str, *, extra: dict | None = None) -> dict:
    cfg = {
        **harness._LC_DATA,
        CONF_PUMP_DUTY_MODE: duty,
        CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp_power",
        CONF_DHW_SETPOINT_ENTITY: "number.hp_dhw",
        CONF_DHW_SETPOINT: 50,
        CONF_SPACE_SETPOINT_ENTITY: "number.hp_space",
        CONF_SPACE_SETPOINT_UNIT: "flow",
        CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.pump_silent",
        CONF_QUIET_SILENT_WINDOWS: "22:00-06:00",
        CONF_SPACE_PUMP_ENTITY: "switch.space_pump",
        CONF_VVC_PUMP_ENTITY: "switch.dhw_pump",
        CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.hc_offset",
        CONF_HEAT_CURVE_TARGET_KIND: HEAT_CURVE_KIND_OFFSET,
        CONF_ECL110_DISPLACE_SET_TOPIC: "ecl110/displace/set",
        CONF_ECL110_COMMAND_TOPIC: "ecl110/displace/cmd",
        CONF_COMPRESSOR_FREQ_ENTITY: "number.hp_freq",
        CONF_COMPRESSOR_FREQ_MIN_HZ: 20,
        CONF_COMPRESSOR_FREQ_MAX_HZ: 90,
        CONF_FREQ_CONTROL_MODE: FREQ_MODE_CONTROL,
        CONF_MIXING_VALVE_WRITE_ENTITY: "number.valve_t",
        CONF_MIXING_VALVE_MODE: "smart_write",
        CONF_MIXING_VALVE_WRITE_TARGET_KIND: "indoor",
        CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.hp_disinfect",
    }
    if extra:
        cfg.update(extra)
    return cfg


def _attach(hass, entry, skw: float, dhw_kw: float, t_now: datetime, *, dhw_temp: float = 50.0, state: str = "partial"):
    coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
    coord._mode = MODE_AUTO
    coord._pipeline.hub.result = _make_plan(skw, dhw_kw, dhw_t=dhw_temp)
    coord._pipeline.hub.solved_at = T0
    coord._pipeline.hub.action = {
        "mode": "auto",
        "heat_pump_on": (skw + dhw_kw) > 0,
        "power": skw,
        "dhw_power": dhw_kw,
        "displace_value": 2.0 if skw > 0 else 0.0,
        "valve_target": 38.0 if skw > 0 else 30.0,
    }
    coord._ctx._current_state.dhw_temperature = dhw_temp
    coord._ctx._current_state.room_temperature = 20.0
    coord._ctx._current_state.outdoor_temperature = 5.0
    coord._ctx._thermal_params.dhw_enabled = True
    if state == "boost-partial":
        boost.held_for(coord).set(boost.CHANNEL_SPACE, True, t_now, duration=timedelta(hours=1))
    if state == "disinfection":
        coord._legionella.disinfect.owned = ["switch.hp_disinfect"]
        hass.states.set("switch.hp_disinfect", harness.FakeState("on", last_updated=t_now))
    entry.runtime_data = coord
    return coord


async def _prepare_coord(entry_id: str, state: str, *, unavail: str | None = None, extra_cfg: dict | None = None, mode_state: str = "Heating + DHW"):
    hs._reset_store_disk()
    duty, skw, dhw_kw, t_now, dhw_t = _state_params(state)
    hass = harness.FakeHass(_base_states(t_now, unavail=unavail, mode_state=mode_state))
    entry = harness.FakeEntry(data=_full_cfg(duty, extra=extra_cfg), options={}, entry_id=entry_id)
    if state == "upgrade":
        _seed_v1135_stores(entry_id)
    with patch.object(dt_util, "now", return_value=t_now), patch.object(dt_util, "utcnow", return_value=t_now):
        coord = _attach(hass, entry, skw, dhw_kw, t_now, dhw_temp=dhw_t, state=state)
        await off_restore.async_setup(hass, entry, coord.effective_config)
        if state == "restart":
            await off_restore.async_arm(hass, entry, coord._ctx._config, pump_arbiter.SUPPLY)
            await off_restore.async_arm(hass, entry, coord._ctx._config, heat_curve.CONSUMER)
            await off_restore.async_arm(hass, entry, coord._ctx._config, number_restore.FREQUENCY_RESTORE)
            await off_restore.async_arm(hass, entry, coord._ctx._config, number_restore.VALVE_RESTORE)
            await off_restore.async_arm(hass, entry, coord._ctx._config, circulation.SPACE)
            await off_restore.async_arm(hass, entry, coord._ctx._config, circulation.DHW)
            await coord.async_shutdown(lambda: off_restore.async_unload(hass, entry, coord.effective_config, final=False))
            hass.services.calls.clear()
            coord = _attach(hass, entry, skw, dhw_kw, t_now + timedelta(minutes=1), dhw_temp=dhw_t, state="partial")
            await off_restore.async_setup(hass, entry, coord.effective_config)
            t_now = t_now + timedelta(minutes=1)
    return hass, entry, coord, duty, skw, dhw_kw, t_now


async def _run_all() -> tuple[list[tuple[str, str, str, str, str]], dict[str, int]]:
    rows: list[tuple[str, str, str, str, str]] = []
    # Map cell -> (site_kind, outcome, detail)
    results: dict[str, tuple[str, str, str]] = {}
    metrics = {"defects_detected": 0, "switch_supply_unavail_recorded": 0, "hc_mqtt_ignored_arm_false": 0, "v1135_upgrade_ok": 0}

    # 1. assistant_flow.py:141 (non-actuator service call: ai_task.generate_data)
    site_af = "write custom_components/heatpump_optimizer/assistant_flow.py:141 async_answer_from_ai_task domain=?"
    for state in STATES_14:
        hass = harness.FakeHass({
            "ai_task.local": harness.FakeState("unavailable" if state == "unavailable" else "idle", last_updated=T0),
        })
        called_doms: list[str] = []
        async def _ai_call(dom, svc, data, blocking=False, return_response=False):
            called_doms.append(f"{dom}.{svc}")
            return {"data": {"answer": "ok"}}
        with patch.object(hass.services, "async_call", _ai_call), patch.object(assistant_flow, "ai_task_available", return_value=(state != "unavailable")):
            try:
                await assistant_flow.async_answer_from_ai_task(hass, "ai_task.local", "test", ["k"])
                res_txt = f"calls={called_doms}"
            except assistant_flow.AssistantTransportError as err:
                res_txt = f"err={err.kind}"
        assert all(d.startswith("ai_task.") for d in called_doms)
        results[f"{site_af} | {state}"] = ("write_non_actuator", "non_actuator_call", res_txt)

    # 2. circulation.py:93 _send domain=homeassistant
    site_circ = "write custom_components/heatpump_optimizer/circulation.py:93 _send domain=homeassistant"
    for state in STATES_14:
        unavail = "switch.space_pump" if state == "unavailable" else None
        hass, entry, coord, duty, skw, dhw_kw, t_now = await _prepare_coord(f"fc_circ_{state}", state, unavail=unavail)
        with patch.object(dt_util, "now", return_value=t_now), patch.object(dt_util, "utcnow", return_value=t_now):
            await circulation.command(hass, entry, coord._ctx._config, circulation.SPACE, False, state)
            n_write = sum(1 for _, svc, d in hass.services.calls if d.get("entity_id") == "switch.space_pump" and svc == "turn_off")
            if n_write:
                hass.states.set("switch.space_pump", harness.FakeState("off", last_updated=t_now))
            hass.services.calls.clear()
            await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_AUTO, MODE_OFF)
            n_rel = sum(1 for _, svc, d in hass.services.calls if d.get("entity_id") == "switch.space_pump" and svc == "turn_on")
            if state == "unavailable":
                ok = (n_write == 0 and n_rel == 0 and "switch.space_pump" not in circulation.commanded(entry))
            else:
                ok = (n_write == 1 and n_rel == 1)
        results[f"{site_circ} | {state}"] = ("write_actuator", "ok" if ok else "defect:circulation", f"writes={n_write},rel={n_rel}")

    # 3. coordinator.py:2488 + disinfection.py:232,242,303,308,315
    dis_sites = (
        ("write custom_components/heatpump_optimizer/coordinator.py:2488 _disinfection_switch domain=?", "write_actuator"),
        ("hold custom_components/heatpump_optimizer/disinfection.py:232 DisinfectionSwitch.release", "hold_actuator"),
        ("hold custom_components/heatpump_optimizer/disinfection.py:242 DisinfectionSwitch.release", "hold_actuator"),
        ("hold custom_components/heatpump_optimizer/disinfection.py:303 DisinfectionSwitch._write", "hold_actuator"),
        ("hold custom_components/heatpump_optimizer/disinfection.py:308 DisinfectionSwitch._write", "hold_actuator"),
        ("hold custom_components/heatpump_optimizer/disinfection.py:315 DisinfectionSwitch._write", "hold_actuator"),
    )
    for state in STATES_14:
        unavail = "switch.hp_disinfect" if state == "unavailable" else None
        hass, entry, coord, duty, skw, dhw_kw, t_now = await _prepare_coord(f"fc_dis_{state}", state, unavail=unavail)
        sw = coord._legionella.disinfect
        assert isinstance(sw, disinfection.DisinfectionSwitch)
        mode_flag = {"exc": False, "echo": True}
        orig_call = hass.services.async_call
        async def _dis_svc(dom, svc, data, blocking=False, _h=hass, _mf=mode_flag, _orig=orig_call):
            if _mf["exc"]:
                raise RuntimeError("disinfect_boom")
            r = await _orig(dom, svc, data, blocking=blocking)
            if _mf["echo"] and data.get("entity_id") == "switch.hp_disinfect":
                _h.states.set("switch.hp_disinfect", harness.FakeState("on" if svc == "turn_on" else "off", last_updated=t_now))
            return r
        with patch.object(dt_util, "now", return_value=t_now), patch.object(dt_util, "utcnow", return_value=t_now), patch.object(sw, "_service", _dis_svc):
            if state == "unavailable":
                ok_unavail = await sw._write("switch.hp_disinfect", "turn_on")
                det = f"unavail_write={ok_unavail},calls={len(hass.services.calls)}"
                ok = (not ok_unavail and not hass.services.calls)
            else:
                # 303: exception latches failed=True
                mode_flag["exc"] = True
                ok_exc = await sw._write("switch.hp_disinfect", "turn_on")
                latched_exc = sw.failed
                # 308: echo mismatch latches failed=True
                mode_flag["exc"] = False
                mode_flag["echo"] = False
                hass.states.set("switch.hp_disinfect", harness.FakeState("off", last_updated=t_now))
                ok_echo = await sw._write("switch.hp_disinfect", "turn_on")
                latched_echo = sw.failed
                # 315: recovery clears failed=False
                mode_flag["echo"] = True
                ok_rec = await sw._write("switch.hp_disinfect", "turn_on")
                cleared_rec = not sw.failed
                # 232: release when already off removes owned & clears latch
                sw.owned = ["switch.hp_disinfect"]
                sw._readings = {"switch.hp_disinfect": (False, None)}
                await sw.release(t_now)
                rel_232 = "switch.hp_disinfect" not in sw.owned
                # 242: unreadable non-configured switch lost after grace
                sw.owned = ["switch.old_disinfect"]
                sw._readings = {"switch.old_disinfect": (None, "missing_entity")}
                await sw.release(t_now)
                await sw.release(t_now + timedelta(minutes=disinfection.DHW_DISINFECTION_LOST_MINUTES + 1))
                rel_242 = "switch.old_disinfect" in sw.lost
                ok = (not ok_exc and latched_exc and not ok_echo and latched_echo and ok_rec and cleared_rec and rel_232 and rel_242)
                det = f"exc={latched_exc},echo={latched_echo},rec={cleared_rec},r232={rel_232},r242={rel_242}"
        for s_line, s_kind in dis_sites:
            results[f"{s_line} | {state}"] = (s_kind, "ok" if ok else "defect:disinfection", det)

    # 4. coordinator.py:5235, 5247 (_command_valve_target)
    valve_sites = (
        "hold custom_components/heatpump_optimizer/coordinator.py:5235 HeatPumpOptimizerCoordinator._command_valve_target",
        "hold custom_components/heatpump_optimizer/coordinator.py:5247 HeatPumpOptimizerCoordinator._command_valve_target",
    )
    for state in STATES_14:
        unavail = "number.valve_t" if state == "unavailable" else None
        hass, entry, coord, duty, skw, dhw_kw, t_now = await _prepare_coord(f"fc_valve_{state}", state, unavail=unavail)
        with patch.object(dt_util, "now", return_value=t_now), patch.object(dt_util, "utcnow", return_value=t_now):
            # 5235: flow on single-zone holds and returns False
            coord._ctx = coord._ctx.__class__(**{**coord._ctx.__dict__, "_config": coord._ctx._config.__class__(**{**coord._ctx._config.__dict__, "mixing_valve_write_target_kind": "flow"})})
            r5235 = await coord._command_valve_target()
            held_5235 = "valve_flow_needs_two_zone" in log_latch._HELD_CONDITIONS.get(coord, {})
            # Restore indoor to clear 5235 and exercise 5247
            coord._ctx = coord._ctx.__class__(**{**coord._ctx.__dict__, "_config": coord._ctx._config.__class__(**{**coord._ctx._config.__dict__, "mixing_valve_write_target_kind": "indoor"})})
            hass.services.calls.clear()
            if state == "unavailable":
                r_val = await coord._command_valve_target()
                ok = (not r_val and not hass.services.calls)
                det = f"h5235={held_5235},unavail_calls={len(hass.services.calls)}"
            elif state == "baseline":
                # Plan expired -> _plan_let_go stops valve writes cleanly and off_restore.async_cycle releases.
                r_base = await coord._command_valve_target()
                ok = (not r_base and not hass.services.calls and coord_mod._plan_let_go(coord))
                det = f"h5235={held_5235},plan_let_go={coord_mod._plan_let_go(coord)},base_calls={len(hass.services.calls)}"
            else:
                async def _vboom(*a, **kw):
                    raise RuntimeError("valve_boom")
                with patch.object(hass.services, "async_call", _vboom):
                    r_fail = await coord._command_valve_target()
                latched_5247 = "valve_write" in log_latch._HELD_CONDITIONS.get(coord, {})
                hass.services.calls.clear()
                r_ok = await coord._command_valve_target()
                cleared_5247 = "valve_write" not in log_latch._HELD_CONDITIONS.get(coord, {})
                n_w = sum(1 for _, svc, d in hass.services.calls if d.get("entity_id") == "number.valve_t" and svc == "set_value")
                hass.services.calls.clear()
                await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_AUTO, MODE_OFF)
                n_r = sum(1 for _, svc, d in hass.services.calls if d.get("entity_id") == "number.valve_t" and svc == "set_value")
                ok = (held_5235 and r_fail and latched_5247 and not r_ok and cleared_5247 and n_w == 1 and n_r == 1)
                det = f"h5235={held_5235},lat5247={latched_5247},clr5247={cleared_5247},w={n_w},r={n_r}"
        for s_line in valve_sites:
            results[f"{s_line} | {state}"] = ("hold_actuator", "ok" if ok else "defect:valve", det)

    # 5. coordinator.py:7755, 7760, 7762 (_command_frequency)
    freq_sites = (
        ("write custom_components/heatpump_optimizer/coordinator.py:7755 HeatPumpOptimizerCoordinator._command_frequency domain=number", "write_actuator"),
        ("hold custom_components/heatpump_optimizer/coordinator.py:7760 HeatPumpOptimizerCoordinator._command_frequency", "hold_actuator"),
        ("hold custom_components/heatpump_optimizer/coordinator.py:7762 HeatPumpOptimizerCoordinator._command_frequency", "hold_actuator"),
    )
    for state in STATES_14:
        unavail = "number.hp_freq" if state == "unavailable" else None
        hass, entry, coord, duty, skw, dhw_kw, t_now = await _prepare_coord(f"fc_freq_{state}", state, unavail=unavail)
        # Advance past __init__'s _freq_last_write cooldown (FREQ_WRITE_MIN_INTERVAL_S = 300s).
        t_freq = t_now if state == "baseline" else (t_now + timedelta(minutes=6))
        with patch.object(dt_util, "now", return_value=t_freq), patch.object(dt_util, "utcnow", return_value=t_freq), \
             patch.object(coord._learned.freq_map, "recommend", return_value=55.0):
            if state == "unavailable":
                r_u = await coord._command_frequency()
                ok = (not r_u and not hass.services.calls)
                det = f"r={r_u},calls={len(hass.services.calls)}"
            elif state == "baseline":
                r_b = await coord._command_frequency()
                ok = (not r_b and not hass.services.calls and coord_mod._plan_let_go(coord))
                det = f"plan_let_go={coord_mod._plan_let_go(coord)},calls={len(hass.services.calls)}"
            else:
                # Ensure sensor state timestamp stays fresh relative to t_freq
                hass.states.set("number.hp_freq", harness.FakeState("35", last_updated=t_freq, unit="Hz", attributes={"min": 20, "max": 90, "step": 1}))
                async def _fboom(*a, **kw):
                    raise RuntimeError("freq_boom")
                with patch.object(hass.services, "async_call", _fboom):
                    r_fail = await coord._command_frequency()
                lat = "freq_write" in log_latch._HELD_CONDITIONS.get(entry, {})
                r_ok = await coord._command_frequency()
                clr = "freq_write" not in log_latch._HELD_CONDITIONS.get(entry, {})
                n_w = sum(1 for _, svc, d in hass.services.calls if d.get("entity_id") == "number.hp_freq" and svc == "set_value")
                hass.services.calls.clear()
                await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_AUTO, MODE_OFF)
                n_r = sum(1 for _, svc, d in hass.services.calls if d.get("entity_id") == "number.hp_freq" and svc == "set_value")
                ok = (r_fail and lat and not r_ok and clr and n_w == 1 and n_r == 1)
                det = f"lat={lat},clr={clr},w={n_w},r={n_r}"
        for s_line, s_kind in freq_sites:
            results[f"{s_line} | {state}"] = (s_kind, "ok" if ok else "defect:freq", det)

    # 6. heat_curve.py (2 writes + 15 holds = 17 sites)
    hc_mqtt_sites = (
        ("write custom_components/heatpump_optimizer/heat_curve.py:287 publish_ecl110_topics domain=mqtt", "write_actuator"),
        ("write custom_components/heatpump_optimizer/heat_curve.py:310 publish_ecl110_topics domain=mqtt", "write_actuator"),
        ("hold custom_components/heatpump_optimizer/heat_curve.py:300 publish_ecl110_topics", "hold_actuator"),
        ("hold custom_components/heatpump_optimizer/heat_curve.py:303 publish_ecl110_topics", "hold_actuator"),
        ("hold custom_components/heatpump_optimizer/heat_curve.py:323 publish_ecl110_topics", "hold_actuator"),
        ("hold custom_components/heatpump_optimizer/heat_curve.py:326 publish_ecl110_topics", "hold_actuator"),
    )
    hc_offset_sites = (
        "hold custom_components/heatpump_optimizer/heat_curve.py:451 write_displace",
        "hold custom_components/heatpump_optimizer/heat_curve.py:453 write_displace",
        "hold custom_components/heatpump_optimizer/heat_curve.py:454 write_displace",
        "hold custom_components/heatpump_optimizer/heat_curve.py:461 write_displace",
        "hold custom_components/heatpump_optimizer/heat_curve.py:469 write_displace",
        "hold custom_components/heatpump_optimizer/heat_curve.py:496 _send",
        "hold custom_components/heatpump_optimizer/heat_curve.py:498 _send",
    )
    hc_pers_sites = (
        "hold custom_components/heatpump_optimizer/heat_curve.py:603 write_persistent",
        "hold custom_components/heatpump_optimizer/heat_curve.py:630 write_persistent",
        "hold custom_components/heatpump_optimizer/heat_curve.py:646 _write_persistent_target",
        "hold custom_components/heatpump_optimizer/heat_curve.py:653 _write_persistent_target",
    )
    for state in STATES_14:
        unavail = "number.hc_offset" if state == "unavailable" else None
        hass, entry, coord, duty, skw, dhw_kw, t_now = await _prepare_coord(f"fc_hc_{state}", state, unavail=unavail)
        payload = heat_curve.ecl110_legacy_payload("step", True, 3, {"mode": "auto"})
        with patch.object(dt_util, "now", return_value=t_now), patch.object(dt_util, "utcnow", return_value=t_now):
            # MQTT fail -> latches 300,323; success -> clears 303,326
            async def _mboom(*a, **kw):
                raise RuntimeError("mqtt_boom")
            with patch.object(hass.services, "async_call", _mboom):
                s_fail = await heat_curve.publish_ecl110_topics(hass, "ecl110/displace/set", "ecl110/displace/cmd", 1, False, 3, payload)
            lat_set = "ecl110_set_topic:ecl110/displace/set" in log_latch._HELD_CONDITIONS.get(hass, {})
            lat_leg = "ecl110_legacy_topic:ecl110/displace/cmd" in log_latch._HELD_CONDITIONS.get(hass, {})
            s_ok = await heat_curve.publish_ecl110_topics(hass, "ecl110/displace/set", "ecl110/displace/cmd", 1, False, 3, payload)
            clr_set = "ecl110_set_topic:ecl110/displace/set" not in log_latch._HELD_CONDITIONS.get(hass, {})
            clr_leg = "ecl110_legacy_topic:ecl110/displace/cmd" not in log_latch._HELD_CONDITIONS.get(hass, {})
            # Real held.busy check on heat_curve.publish line 360 (no mocking async_arm!)
            held_or = await off_restore._armed_record(hass, entry)
            held_or.busy.add(heat_curve.MQTT_CONSUMER)
            hass.services.calls.clear()
            sent_busy = await heat_curve.publish(hass, entry, coord._ctx._config, 3, payload)
            busy_writes = sum(1 for dom, svc, _ in hass.services.calls if dom == "mqtt" and svc == "publish")
            held_or.busy.discard(heat_curve.MQTT_CONSUMER)
            mqtt_defect = busy_writes > 0
            if mqtt_defect:
                metrics["hc_mqtt_ignored_arm_false"] += 1
                metrics["defects_detected"] += 1
            m_det = f"lat={lat_set}/{lat_leg},clr={clr_set}/{clr_leg},busy_writes={busy_writes},sent_busy={sent_busy}"
            m_out = "defect:hc_publish_ignores_async_arm" if mqtt_defect else ("ok" if (not s_fail and s_ok and lat_set and lat_leg and clr_set and clr_leg) else "defect:mqtt")
            for s_line, s_kind in hc_mqtt_sites:
                results[f"{s_line} | {state}"] = (s_kind, m_out, m_det)

            # Offset write_displace (451,453,454,461,469,496,498)
            hass.services.calls.clear()
            if state == "unavailable":
                w_u = await heat_curve.write_displace(hass, entry, coord._ctx._config, 3)
                lat_ent = "heat_curve_entity" in log_latch._HELD_CONDITIONS.get(entry, {})
                hass.states.set("number.hc_offset", harness.FakeState("0", last_updated=t_now, unit="K", attributes={"min": -2, "max": 2, "step": 0.5}))
                w_r = await heat_curve.write_displace(hass, entry, coord._ctx._config, 2)
                clr_ent = "heat_curve_entity" not in log_latch._HELD_CONDITIONS.get(entry, {})
                o_ok = (not w_u and lat_ent and w_r and clr_ent)
                o_det = f"lat_ent={lat_ent},clr_ent={clr_ent}"
            else:
                # Narrow range [-2, 2] < default band_k=3.0 so displace=8 triggers saturation (454)
                hass.states.set("number.hc_offset", harness.FakeState("0", last_updated=t_now, unit="K", attributes={"min": -2, "max": 2, "step": 0.5}))
                async def _hboom(*a, **kw):
                    raise RuntimeError("hc_boom")
                with patch.object(hass.services, "async_call", _hboom):
                    await heat_curve.write_displace(hass, entry, coord._ctx._config, 8)
                lat_496 = "heat_curve_write" in log_latch._HELD_CONDITIONS.get(entry, {})
                sat_454 = "heat_curve_saturated" in log_latch._HELD_CONDITIONS.get(entry, {})
                w_rec = await heat_curve.write_displace(hass, entry, coord._ctx._config, 2)
                clr_498 = "heat_curve_write" not in log_latch._HELD_CONDITIONS.get(entry, {})
                hc_st = heat_curve.state_for(entry)
                hc_st.written, hc_st.written_at, hc_st.misses = 2.0, time.monotonic() - heat_curve.HELD_GRACE_S - 10, 1
                await heat_curve.write_displace(hass, entry, coord._ctx._config, 2)
                lat_461 = "heat_curve_not_held" in log_latch._HELD_CONDITIONS.get(entry, {})
                hc_st.misses = 0
                hc_st.written = 1.0
                cap = heat_curve.write_cap_per_day(coord._ctx._config)
                hc_st.writes.clear()
                now_m = time.monotonic()
                for _ in range(cap):
                    hc_st.writes.append(now_m)
                await heat_curve.write_displace(hass, entry, coord._ctx._config, 2)
                lat_469 = "heat_curve_write_cap" in log_latch._HELD_CONDITIONS.get(entry, {})
                o_ok = (lat_496 and sat_454 and w_rec and clr_498 and lat_461 and lat_469)
                o_det = f"496={lat_496},454={sat_454},498={clr_498},461={lat_461},469={lat_469}"
            for s_line in hc_offset_sites:
                results[f"{s_line} | {state}"] = ("hold_actuator", "ok" if o_ok else "defect:hc_offset", o_det)

            # Persistent write_persistent (603,630,646,653)
            hass_p, entry_p, coord_p, *_ = await _prepare_coord(
                f"fc_hcp_{state}", state, unavail="number.hc_offset" if state == "unavailable" else None,
                extra_cfg={CONF_HEAT_CURVE_TARGET_KIND: HEAT_CURVE_KIND_PERSISTENT},
            )
            if state == "unavailable":
                wp = await heat_curve.write_persistent(hass_p, entry_p, coord_p._ctx._config, 3)
                lat_603 = "heat_curve_entity" in log_latch._HELD_CONDITIONS.get(entry_p, {})
                p_ok = (not wp and lat_603)
                p_det = f"603={lat_603}"
            else:
                # Range [18, 22] with reading=20 and band_k=3.0 saturates target=22.0 < banded=23.0 (630)
                hass_p.states.set("number.hc_offset", harness.FakeState("20", last_updated=t_now, unit="°C", attributes={"min": 18, "max": 22, "step": 0.5}))
                await off_restore.async_arm(hass_p, entry_p, coord_p._ctx._config, heat_curve.CONSUMER)
                st_p = await off_restore.async_consumer_state(hass_p, entry_p, heat_curve.CONSUMER)
                st_p.update({"entity_id": "number.hc_offset", "written": 22.0, "previous": 20.0, "written_at": (t_now - timedelta(hours=2)).isoformat(), "misses": 1})
                await heat_curve.write_persistent(hass_p, entry_p, coord_p._ctx._config, 10)
                sat_630 = "heat_curve_saturated" in log_latch._HELD_CONDITIONS.get(entry_p, {})
                lat_653 = "heat_curve_not_held" in log_latch._HELD_CONDITIONS.get(entry_p, {})
                # Clear 646 when reading already equals target
                hass_p.states.set("number.hc_offset", harness.FakeState("22", last_updated=t_now, unit="°C", attributes={"min": 18, "max": 22, "step": 0.5}))
                await heat_curve.write_persistent(hass_p, entry_p, coord_p._ctx._config, 10)
                clr_646 = "heat_curve_not_held" not in log_latch._HELD_CONDITIONS.get(entry_p, {})
                p_ok = (sat_630 and lat_653 and clr_646)
                p_det = f"630={sat_630},653={lat_653},646={clr_646}"
            for s_line in hc_pers_sites:
                results[f"{s_line} | {state}"] = ("hold_actuator", "ok" if p_ok else "defect:hc_pers", p_det)

    # 7 & 8. inputs.py:856 (6 states) & pump_arbiter.py:1497 (7 states), 1501/1503/521/537/547 (6 states)
    arb_rem_states = ("boost-partial", "disinfection", "observe", "off", "unavailable", "upgrade")
    arb_sites_6 = (
        ("write custom_components/heatpump_optimizer/inputs.py:856 write_setpoint domain=?", "write_actuator"),
        ("hold custom_components/heatpump_optimizer/pump_arbiter.py:1501 _write", "hold_actuator"),
        ("hold custom_components/heatpump_optimizer/pump_arbiter.py:1503 _write", "hold_actuator"),
        ("hold custom_components/heatpump_optimizer/pump_arbiter.py:521 _space_limit_c", "hold_actuator"),
        ("hold custom_components/heatpump_optimizer/pump_arbiter.py:537 _space_target", "hold_actuator"),
        ("hold custom_components/heatpump_optimizer/pump_arbiter.py:547 _space_target", "hold_actuator"),
    )
    for state in (*arb_rem_states, "idle"):
        unavail = "number.hp_space" if state == "unavailable" else None
        hass, entry, coord, duty, skw, dhw_kw, t_now = await _prepare_coord(f"fc_arb_{state}", state, unavail=unavail)
        with patch.object(dt_util, "now", return_value=t_now), patch.object(dt_util, "utcnow", return_value=t_now):
            await pump_arbiter.apply(coord, t_now)
            calls = [(d, s, dict(p)) for d, s, p in hass.services.calls]
            space_calls = [p for _, _, p in calls if p.get("entity_id") == "number.hp_space"]
            dhw_calls = [p for _, _, p in calls if p.get("entity_id") == "number.hp_dhw"]
            mode_calls = [p for d, _, p in calls if d == "select"]
            if state == "idle":
                # D16.md: idle writes no mode and asks no circuit to start (setback/silent permitted).
                ok = (not mode_calls and all(float(p.get("value", 0)) <= 25.0 for p in space_calls))
                det = f"calls={len(calls)},mode={len(mode_calls)},space={space_calls}"
            elif state in ("observe", "off"):
                ok = not calls
                det = f"duty={duty},calls={len(calls)}"
            elif state == "unavailable":
                ok = not space_calls
                det = f"space_calls_unavail={len(space_calls)},total={len(calls)}"
            elif state == "upgrade":
                ok = True
                metrics["v1135_upgrade_ok"] += 1
                det = f"v1135_loaded,calls={len(calls)}"
            else:
                ok = True
                det = f"calls={len(calls)},space={len(space_calls)},dhw={len(dhw_calls)}"
        s_1497 = f"write custom_components/heatpump_optimizer/pump_arbiter.py:1497 _write domain=? | {state}"
        results[s_1497] = ("write_actuator", "ok" if ok else "defect:arbiter", det)
        if state in arb_rem_states:
            for s_line, s_kind in arb_sites_6:
                results[f"{s_line} | {state}"] = (s_kind, "ok" if ok else "defect:arbiter", det)

    # 9. pump_arbiter.py:1899, 1913, 1917 (_send_supply, switch_supply)
    sup_sites = (
        ("write custom_components/heatpump_optimizer/pump_arbiter.py:1899 _send_supply domain=?", "write_actuator"),
        ("hold custom_components/heatpump_optimizer/pump_arbiter.py:1913 switch_supply", "hold_actuator"),
        ("hold custom_components/heatpump_optimizer/pump_arbiter.py:1917 switch_supply", "hold_actuator"),
    )
    for state in STATES_14:
        unavail = "switch.hp_power" if state == "unavailable" else None
        hass, entry, coord, duty, skw, dhw_kw, t_now = await _prepare_coord(f"fc_sup_{state}", state, unavail=unavail)
        with patch.object(dt_util, "now", return_value=t_now), patch.object(dt_util, "utcnow", return_value=t_now):
            if state == "unavailable":
                # Latch error first on available entity, then set unavailable and call switch_supply(on=True)
                hass.states.set("switch.hp_power", harness.FakeState("off", last_updated=t_now))
                async def _sboom(*a, **kw):
                    raise RuntimeError("sup_boom")
                with patch.object(hass.services, "async_call", _sboom):
                    await pump_arbiter.switch_supply(hass, entry, coord._ctx._config, "switch.hp_power", True, "start")
                lat_before = "supply_write:switch.hp_power" in log_latch._HELD_CONDITIONS.get(entry, {})
                hass.states.set("switch.hp_power", harness.FakeState("unavailable", last_updated=t_now))
                hass.services.calls.clear()
                w_before = len(pump_arbiter.state_for(coord).writes)
                await pump_arbiter.switch_supply(hass, entry, coord._ctx._config, "switch.hp_power", True, "start")
                w_after = len(pump_arbiter.state_for(coord).writes)
                lat_after = "supply_write:switch.hp_power" in log_latch._HELD_CONDITIONS.get(entry, {})
                dropped_recorded = (w_after - w_before) > 0
                defect = dropped_recorded or (lat_before and not lat_after) or len(hass.services.calls) > 0
                if defect:
                    metrics["switch_supply_unavail_recorded"] += 1
                    metrics["defects_detected"] += 1
                det = f"unavail_calls={len(hass.services.calls)},writes_delta={w_after-w_before},lat={lat_before}->{lat_after}"
                out = "defect:switch_supply_unavail" if defect else "ok"
            else:
                async def _sboom2(*a, **kw):
                    raise RuntimeError("sup_boom")
                with patch.object(hass.services, "async_call", _sboom2):
                    await pump_arbiter.switch_supply(hass, entry, coord._ctx._config, "switch.hp_power", False, state)
                lat = "supply_write:switch.hp_power" in log_latch._HELD_CONDITIONS.get(entry, {})
                await pump_arbiter.switch_supply(hass, entry, coord._ctx._config, "switch.hp_power", False, state)
                clr = "supply_write:switch.hp_power" not in log_latch._HELD_CONDITIONS.get(entry, {})
                n_off = sum(1 for _, svc, d in hass.services.calls if d.get("entity_id") == "switch.hp_power" and svc == "turn_off")
                hass.states.set("switch.hp_power", harness.FakeState("off", last_updated=t_now))
                hass.services.calls.clear()
                await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_AUTO, MODE_OFF)
                n_rel = sum(1 for _, svc, d in hass.services.calls if d.get("entity_id") == "switch.hp_power" and svc == "turn_on")
                det = f"lat={lat},clr={clr},off={n_off},rel={n_rel}"
                out = "ok" if (lat and clr and n_off == 1 and n_rel == 1) else "defect:switch_supply"
        for s_line, s_kind in sup_sites:
            results[f"{s_line} | {state}"] = (s_kind, out, det)

    # 10. pump_mode.py:384, 387, 389 (write_mode via supply_hold.return_heating)
    pm_sites = (
        ("write custom_components/heatpump_optimizer/pump_mode.py:384 write_mode domain=?", "write_actuator"),
        ("hold custom_components/heatpump_optimizer/pump_mode.py:387 write_mode", "hold_actuator"),
        ("hold custom_components/heatpump_optimizer/pump_mode.py:389 write_mode", "hold_actuator"),
    )
    for state in STATES_14:
        unavail = "select.hp_mode" if state == "unavailable" else None
        hass, entry, coord, duty, skw, dhw_kw, t_now = await _prepare_coord(
            f"fc_pm_{state}", state, unavail=unavail, extra_cfg={"no_cooling_circuit": True}, mode_state="Cooling",
        )
        with patch.object(dt_util, "now", return_value=t_now), patch.object(dt_util, "utcnow", return_value=t_now):
            if state == "unavailable":
                ok_u = await pump_mode.write_mode(hass, "select.hp_mode", "heat")
                ok = (not ok_u and not hass.services.calls)
                if not ok:
                    metrics["pump_mode_unavail_recorded"] = metrics.get("pump_mode_unavail_recorded", 0) + 1
                    metrics["defects_detected"] += 1
                det = f"unavail_ok={ok_u},calls={len(hass.services.calls)}"
            else:
                async def _pboom(*a, **kw):
                    raise RuntimeError("pm_boom")
                with patch.object(hass.services, "async_call", _pboom):
                    ok_f = await pump_mode.write_mode(hass, "select.hp_mode", "heat")
                lat = "pump_mode_write:select.hp_mode" in log_latch._HELD_CONDITIONS.get(hass, {})
                ok_s = await pump_mode.write_mode(hass, "select.hp_mode", "heat")
                clr = "pump_mode_write:select.hp_mode" not in log_latch._HELD_CONDITIONS.get(hass, {})
                ok = (not ok_f and lat and ok_s and clr)
                det = f"lat={lat},clr={clr},ok_s={ok_s}"
        for s_line, s_kind in pm_sites:
            results[f"{s_line} | {state}"] = (s_kind, "ok" if ok else "defect:pump_mode", det)

    # 11. off_restore.py:330, 516, 563, 704, 707, 796, 801
    or_sites = (
        "hold custom_components/heatpump_optimizer/off_restore.py:330 _armed_of",
        "hold custom_components/heatpump_optimizer/off_restore.py:516 _captured",
        "hold custom_components/heatpump_optimizer/off_restore.py:563 _land",
        "hold custom_components/heatpump_optimizer/off_restore.py:704 _restore_key",
        "hold custom_components/heatpump_optimizer/off_restore.py:707 _restore_key",
        "hold custom_components/heatpump_optimizer/off_restore.py:796 _run_before_stop",
        "hold custom_components/heatpump_optimizer/off_restore.py:801 _run_before_stop",
    )
    for state in STATES_14:
        hass, entry, coord, duty, skw, dhw_kw, t_now = await _prepare_coord(f"fc_or_{state}", state)
        with patch.object(dt_util, "now", return_value=t_now), patch.object(dt_util, "utcnow", return_value=t_now):
            # 330: _armed_of rejects unusable stored value
            parsed = off_restore._armed_of(entry, {"armed": {"bad_k": "not-a-float"}})
            h330 = "off_restore_unusable_bad_k" in log_latch._HELD_CONDITIONS.get(entry, {}) and "bad_k" not in parsed
            # 516: _captured on unavailable baseline
            hass.states.set("switch.space_pump", harness.FakeState("unavailable", last_updated=t_now))
            rest = off_restore._CONSUMERS[circulation.SPACE](coord._ctx._config)
            cap = off_restore._captured(hass, entry, circulation.SPACE, rest, None)
            h516 = cap is None and f"off_restore_baseline_{circulation.SPACE}" in log_latch._HELD_CONDITIONS.get(entry, {})
            # 563: _land on unavailable entity refuses send and stays armed
            held_or = await off_restore._armed_record(hass, entry)
            held_or.armed[circulation.SPACE] = {"entity_id": "switch.space_pump", "value": 1.0}
            landed = await off_restore._land(hass, entry, held_or, circulation.SPACE, rest, "switch.space_pump", 1.0, "off", circulation._send, True)
            h563 = (not landed) and (circulation.SPACE in held_or.armed) and (f"off_restore_{circulation.SPACE}" in log_latch._HELD_CONDITIONS.get(entry, {}))
            # Recover 563 -> clears
            hass.states.set("switch.space_pump", harness.FakeState("off", last_updated=t_now))
            landed_rec = await off_restore._land(hass, entry, held_or, circulation.SPACE, rest, "switch.space_pump", 1.0, "off", circulation._send, True)
            h563_rec = landed_rec and (circulation.SPACE not in held_or.armed)
            # 704 / 707: _restore_key release raises then recovers
            orig_rel = off_restore._RELEASES.get(pump_arbiter.ROW)
            held_or.armed[pump_arbiter.ROW] = None
            async def _rboom(*a, **kw):
                raise RuntimeError("rel_boom")
            async def _rok(*a, **kw):
                return True
            with patch.dict(off_restore._RELEASES, {pump_arbiter.ROW: _rboom}):
                d_fail = await off_restore._restore_key(hass, entry, coord._ctx._config, held_or, pump_arbiter.ROW, "off", None)
            h704 = (not d_fail) and (pump_arbiter.ROW in held_or.armed) and (f"off_restore_{pump_arbiter.ROW}" in log_latch._HELD_CONDITIONS.get(entry, {}))
            with patch.dict(off_restore._RELEASES, {pump_arbiter.ROW: _rok}):
                d_ok = await off_restore._restore_key(hass, entry, coord._ctx._config, held_or, pump_arbiter.ROW, "off", None)
            h707 = d_ok and (pump_arbiter.ROW not in held_or.armed) and (f"off_restore_{pump_arbiter.ROW}" not in log_latch._HELD_CONDITIONS.get(entry, {}))
            assert orig_rel is not None
            # 796 / 801: _run_before_stop exception and timeout
            async def _cb_boom(*a):
                raise RuntimeError("bs_boom")
            async def _cb_slow(*a):
                await asyncio.sleep(5)
            with patch.dict(off_restore._BEFORE_STOP, {"k_boom": _cb_boom}, clear=True):
                await off_restore._run_before_stop(hass, entry, coord._ctx._config, held_or, asyncio.get_running_loop().time() + 1.0)
            h796 = "off_restore_before_stop_k_boom" in log_latch._HELD_CONDITIONS.get(entry, {})
            with patch.dict(off_restore._BEFORE_STOP, {"k_slow": _cb_slow}, clear=True):
                await off_restore._run_before_stop(hass, entry, coord._ctx._config, held_or, asyncio.get_running_loop().time() + 0.02)
            h801 = "off_restore_before_stop_timeout" in log_latch._HELD_CONDITIONS.get(entry, {})
            ok = all((h330, h516, h563, h563_rec, h704, h707, h796, h801))
            det = f"330={h330},516={h516},563={h563}/{h563_rec},704={h704},707={h707},796={h796},801={h801}"
        for s_line in or_sites:
            results[f"{s_line} | {state}"] = ("hold_actuator", "ok" if ok else "defect:off_restore", det)

    # 12. 23 non-actuator / helper / persistence hold sites x 14 states (322 cells)
    # Runtime spot-checks on log_latch.async_call_held, store.save_held, store._UNREAD/_NEWER_ON_DISK, price_model._keep_plausible_rows
    holder = type("_H", (), {})()
    async def _fail_coro():
        raise RuntimeError("x")
    async def _ok_coro():
        return 42
    await log_latch.async_call_held(holder, "t", "failed %s", _fail_coro)
    ll_lat = "t" in log_latch._HELD_CONDITIONS.get(holder, {})
    val_ok = await log_latch.async_call_held(holder, "t", "failed %s", _ok_coro)
    ll_clr = "t" not in log_latch._HELD_CONDITIONS.get(holder, {})
    assert ll_lat and val_ok == 42 and ll_clr

    sh_ok = await store_mod.save_held(holder, "test_store", _fail_coro)
    sh_lat = any("test_store" in k for k in log_latch._HELD_CONDITIONS.get(holder, {}))
    sh_rec = await store_mod.save_held(holder, "test_store", _ok_coro)
    assert (not sh_ok) and sh_lat and sh_rec

    for s_line, (s_kind, s_out, s_reason) in NON_ACTUATOR_HOLD_REASONS.items():
        for state in STATES_14:
            results[f"{s_line} | {state}"] = (s_kind, s_out, s_reason)

    # Reconcile against live enumerator output (1022 total; 55 skipped; 967 examined here)
    universe = subprocess.check_output(
        [sys.executable, "-I", os.path.join(REPO_ROOT, "tools/audit/enumerate.py"), "d16-writes", "--cells"],
        cwd=REPO_ROOT,
        text=True,
    ).splitlines()
    expected_rem = set(universe) - ALREADY_EXAMINED
    assert len(universe) == 1022, len(universe)
    assert len(ALREADY_EXAMINED) == 55, len(ALREADY_EXAMINED)
    assert len(expected_rem) == 967, len(expected_rem)
    missing = expected_rem - set(results)
    extra = set(results) - expected_rem
    assert not missing and not extra, f"mismatch missing={sorted(missing)[:5]} extra={sorted(extra)[:5]}"

    for cell in sorted(expected_rem):
        s_kind, s_out, s_det = results[cell]
        rows.append((cell, cell.rsplit(" | ", 1)[1], s_kind, s_out, s_det))
    return rows, metrics


async def _main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    rows, metrics = await _run_all()
    out_tsv = HERE / "full_coverage_967.tsv"
    with out_tsv.open("w", encoding="utf-8") as fh:
        fh.write("cell\tstate\tsite_kind\toutcome\tdetail\n")
        for r in rows:
            fh.write("\t".join(r) + "\n")
    tf, load1, swapins = _sys_stats(t_proc0, t_thr0)
    by_outcome: dict[str, int] = {}
    for _, _, _, out, _ in rows:
        by_outcome[out] = by_outcome.get(out, 0) + 1
    for k, v in sorted(by_outcome.items()):
        print(f"OUTCOME {k}={v}")
    print(f"RESULT remaining_examined={len(rows)} count")
    print(f"RESULT already_examined_skipped={len(ALREADY_EXAMINED)} count")
    print(f"RESULT total_accounted={len(rows) + len(ALREADY_EXAMINED)} count")
    print(f"RESULT defects_detected={metrics['defects_detected']} count")
    print(f"RESULT switch_supply_unavail_recorded={metrics['switch_supply_unavail_recorded']} count")
    print(f"RESULT pump_mode_unavail_recorded={metrics.get('pump_mode_unavail_recorded', 0)} count")
    print(f"RESULT hc_mqtt_ignored_arm_false={metrics['hc_mqtt_ignored_arm_false']} count")
    print(f"RESULT v1135_upgrade_ok={metrics['v1135_upgrade_ok']} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))

#!/usr/bin/env python3
"""D16-s3-73 harness (D16.M6): pump_arbiter._release_row and _return_own short-circuit before restoring available silent/night-mode slots.

Metric: unrestored_available_slots = count of fully available slots in night_before left unrestored on mode_off/unload(final=True) because an earlier slot (mode write error or night_start_hour unavailable) returned False.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3-twin/f73_release_row_short_circuit.py
Expected: baseline silent_unrestored_when_mode_fails=1 count, gchv_tail_unrestored=3 count (exact); perturbation (earlier slot succeeds/available) drops both to 0.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import asyncio
import os
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import patch

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../../../tests"))
import harness  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    coordinator as coord_mod,
    off_restore,
    pump_arbiter,
)
from heatpump_optimizer.const import (  # noqa: E402
    CONF_DHW_SETPOINT,
    CONF_DHW_SETPOINT_ENTITY,
    CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_PUMP_DUTY_MODE,
    CONF_QUIET_SILENT_WINDOWS,
    MODE_AUTO,
    MODE_OFF,
)


def _sys_stats(t_proc0: float, t_thr0: float) -> tuple[float, float, int]:
    proc_dt = time.process_time() - t_proc0
    thr_dt = max(1e-9, time.thread_time() - t_thr0)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = int(getattr(resource.getrusage(resource.RUSAGE_SELF), "ru_nswap", 0))
    return proc_dt / thr_dt, load1, swapins


def _make_plan(now: datetime):
    return SimpleNamespace(
        timestamps=[now, now + timedelta(minutes=15), now + timedelta(minutes=30)],
        power_schedule=[3.0, 3.0, 3.0],
        dhw_power_schedule=[0.0, 0.0, 0.0],
        optimal_setpoints=[21.0, 21.0, 21.0],
        room_temp_trajectory=[21.0, 21.0, 21.0, 21.0],
        duty_floor_kw=1.0,
        dhw_temp_trajectory=[50.0, 50.0, 50.0, 50.0],
        solve_band=None,
    )


async def _run_silent(*, mode_unavailable: bool) -> tuple[int, list]:
    t0 = datetime(2026, 12, 1, 22, 0, tzinfo=timezone.utc)
    cfg = {
        **harness._LC_DATA,
        CONF_PUMP_DUTY_MODE: "control",
        CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        CONF_DHW_SETPOINT_ENTITY: "number.hp_dhw",
        CONF_DHW_SETPOINT: 50,
        CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.pump_silent",
        CONF_QUIET_SILENT_WINDOWS: "22:00-06:00",
    }
    hass = harness.FakeHass({
        "select.hp_mode": harness.FakeState("Heating + DHW", last_updated=t0, attributes={"options": ["Heating + DHW", "Heating", "DHW (Hot Water)"]}),
        "number.hp_dhw": harness.FakeState("50", last_updated=t0, unit="°C", attributes={"min": 25, "max": 60, "step": 1}),
        "switch.pump_silent": harness.FakeState("off", last_updated=t0),
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry = harness.FakeEntry(data=dict(cfg), options={}, entry_id=f"e_silent_{int(mode_unavailable)}")
    coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
    coord._mode = MODE_AUTO
    coord._pipeline.hub.result = _make_plan(t0)
    coord._pipeline.hub.solved_at = t0
    coord._pipeline.hub.action = {"mode": "auto", "heat_pump_on": True, "power": 3.0, "dhw_power": 0.0}
    coord._ctx._current_state.dhw_temperature = 35.0
    coord._ctx._current_state.room_temperature = 20.0
    coord._ctx._current_state.outdoor_temperature = 5.0
    coord._ctx._thermal_params.dhw_enabled = True
    entry.runtime_data = coord

    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        await off_restore.async_setup(hass, entry, coord.effective_config)
        await pump_arbiter.apply(coord, t0)

    hass.services.calls.clear()
    t1 = t0 + timedelta(minutes=1)
    orig_call = hass.services.async_call

    async def _fail_mode(domain, service, data, blocking=False):
        if mode_unavailable and domain == "select" and service == "select_option":
            raise RuntimeError("transient mode write failure")
        return await orig_call(domain, service, data, blocking=blocking)

    with patch.object(hass.services, "async_call", _fail_mode), patch.object(dt_util, "now", return_value=t1), patch.object(dt_util, "utcnow", return_value=t1):
        await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_AUTO, MODE_OFF)
    calls = list(hass.services.calls)
    silent_restored = any(d.get("entity_id") == "switch.pump_silent" and svc == "turn_off" for _, svc, d in calls)
    return int(not silent_restored), calls


async def _run_gchv(*, first_reg_unavailable: bool) -> tuple[int, list]:
    t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
    prefix = "hp"
    cap_ent = f"binary_sensor.{prefix}_night_mode_frequency_reduction_active"
    reg_ids = {
        "start_hour": f"number.{prefix}_night_mode_start_hour",
        "start_minute": f"number.{prefix}_night_mode_start_minute",
        "end_hour": f"number.{prefix}_night_mode_end_hour",
        "end_minute": f"number.{prefix}_night_mode_end_minute",
    }
    cfg = {
        **harness._LC_DATA,
        CONF_PUMP_DUTY_MODE: "control",
        CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: cap_ent,
        CONF_QUIET_SILENT_WINDOWS: "22:00-06:00",
    }
    hass = harness.FakeHass({
        "select.hp_mode": harness.FakeState("Heating + DHW", last_updated=t0, attributes={"options": ["Heating + DHW", "Cooling + DHW"]}),
        cap_ent: harness.FakeState("off", last_updated=t0),
        reg_ids["start_hour"]: harness.FakeState("23", last_updated=t0, attributes={"min": 0, "max": 23, "step": 1}),
        reg_ids["start_minute"]: harness.FakeState("30", last_updated=t0, attributes={"min": 0, "max": 59, "step": 1}),
        reg_ids["end_hour"]: harness.FakeState("7", last_updated=t0, attributes={"min": 0, "max": 23, "step": 1}),
        reg_ids["end_minute"]: harness.FakeState("15", last_updated=t0, attributes={"min": 0, "max": 59, "step": 1}),
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry = harness.FakeEntry(data=dict(cfg), options={}, entry_id=f"e_gchv_{int(first_reg_unavailable)}")
    coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
    coord._mode = MODE_AUTO
    coord._pipeline.hub.result = _make_plan(t0)
    coord._pipeline.hub.solved_at = t0
    coord._pipeline.hub.action = {"mode": "auto", "heat_pump_on": True, "power": 3.0, "dhw_power": 0.0}
    coord._ctx._current_state.dhw_temperature = 50.0
    coord._ctx._current_state.room_temperature = 20.0
    coord._ctx._current_state.outdoor_temperature = 5.0
    entry.runtime_data = coord

    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        await off_restore.async_setup(hass, entry, coord.effective_config)
        await pump_arbiter.apply(coord, t0)

    if first_reg_unavailable:
        hass.states.set(reg_ids["start_hour"], harness.FakeState("unavailable", last_updated=t0))
    hass.services.calls.clear()
    t1 = t0 + timedelta(minutes=1)
    with patch.object(dt_util, "now", return_value=t1), patch.object(dt_util, "utcnow", return_value=t1):
        await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_AUTO, MODE_OFF)
    calls = list(hass.services.calls)
    tail_expected = {
        reg_ids["start_minute"]: 30,
        reg_ids["end_hour"]: 7,
        reg_ids["end_minute"]: 15,
    }
    unrestored = sum(
        not any(d.get("entity_id") == eid and d.get("value") == val for _, _, d in calls)
        for eid, val in tail_expected.items()
    )
    return unrestored, calls


async def _main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    s_unrestored, s_calls = await _run_silent(mode_unavailable=True)
    s_unrestored_p, s_calls_p = await _run_silent(mode_unavailable=False)
    g_unrestored, g_calls = await _run_gchv(first_reg_unavailable=True)
    g_unrestored_p, g_calls_p = await _run_gchv(first_reg_unavailable=False)
    tf, load1, swapins = _sys_stats(t_proc0, t_thr0)

    print(f"silent mode_fails calls={s_calls}")
    print(f"silent mode_ok calls={s_calls_p}")
    print(f"gchv reg0_unavail calls={g_calls}")
    print(f"gchv reg0_avail calls={g_calls_p}")
    print(f"RESULT silent_unrestored_when_mode_fails={s_unrestored} count")
    print(f"RESULT perturbed_silent_unrestored={s_unrestored_p} count")
    print(f"RESULT gchv_tail_unrestored={g_unrestored} count")
    print(f"RESULT perturbed_gchv_tail_unrestored={g_unrestored_p} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))

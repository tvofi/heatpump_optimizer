#!/usr/bin/env python3
"""D16-s3-72 harness (D16.M6): pump_arbiter._held_back blocks release=True restores during held.retry cooldown.

Metric: unrestored_on_release = count of armed ROW slots (mode, silent) not written back on unload(final=True) and on immediate MODE_AUTO->MODE_OFF while held.retry is active inside RETRY_MINUTES.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3-twin/f72_retry_blocks_release.py
Expected: baseline unload_unrestored=2 count, mode_off_immediate_unrestored=2 count (exact); perturbation (bypass held.retry when release=True) drops both to 0.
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


async def _run(*, trigger: str, perturb: bool = False) -> tuple[int, int, list]:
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
    entry = harness.FakeEntry(data=dict(cfg), options={}, entry_id=f"e_{trigger}_{int(perturb)}")
    coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
    coord._mode = MODE_AUTO
    coord._pipeline.hub.result = _make_plan(t0)
    coord._pipeline.hub.solved_at = t0
    coord._pipeline.hub.action = {"mode": "auto", "heat_pump_on": True, "power": 3.0, "dhw_power": 0.0}
    coord._ctx._current_state.dhw_temperature = 50.0
    coord._ctx._current_state.room_temperature = 20.0
    coord._ctx._current_state.outdoor_temperature = 5.0
    coord._ctx._thermal_params.dhw_enabled = True
    entry.runtime_data = coord

    # Pass 1: write mode=heat, dhw_setpoint=30 (gate), silent=True (night_before silent=False).
    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        await off_restore.async_setup(hass, entry, coord.effective_config)
        await pump_arbiter.apply(coord, t0)

    # Simulate device reverting mode and silent so hold() sets held.retry after 2 misses.
    t1 = t0 + timedelta(seconds=30)
    with patch.object(dt_util, "now", return_value=t1), patch.object(dt_util, "utcnow", return_value=t1):
        await pump_arbiter.apply(coord, t1)
    t2 = t1 + timedelta(seconds=30)
    with patch.object(dt_util, "now", return_value=t2), patch.object(dt_util, "utcnow", return_value=t2):
        await pump_arbiter.apply(coord, t2)

    held = pump_arbiter.state_for(coord)
    assert "mode" in held.retry and "silent" in held.retry, f"expected retry on mode & silent, got {held.retry}"

    # 1 minute later, inside RETRY_MINUTES (5 min), trigger restore.
    t3 = t2 + timedelta(minutes=1)
    hass.services.calls.clear()
    orig_held_back = pump_arbiter._held_back

    async def _bypass_retry_on_release(inp, ent, h, slot, entity, now, release=False):
        if release and slot in h.retry:
            saved = h.retry.pop(slot)
            try:
                return await orig_held_back(inp, ent, h, slot, entity, now, release)
            finally:
                h.retry[slot] = saved
        return await orig_held_back(inp, ent, h, slot, entity, now, release)

    ctx_patch = patch.object(pump_arbiter, "_held_back", _bypass_retry_on_release) if perturb else patch.object(pump_arbiter, "_held_back", orig_held_back)
    with ctx_patch, patch.object(dt_util, "now", return_value=t3), patch.object(dt_util, "utcnow", return_value=t3):
        if trigger == "unload_final":
            await coord.async_shutdown(lambda: off_restore.async_unload(hass, entry, coord.effective_config, final=True))
        elif trigger == "mode_off":
            await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_AUTO, MODE_OFF)
        elif trigger == "clear_silent":
            from dataclasses import replace as dc_replace
            coord._ctx = dc_replace(coord._ctx, _config=dc_replace(coord._ctx._config, quiet_silent_windows=""))
            await pump_arbiter._write_night_schedule(coord, coord.arbiter_inputs(), t3)

    calls = list(hass.services.calls)
    if trigger == "clear_silent":
        silent_back = any(d.get("entity_id") == "switch.pump_silent" and svc == "turn_off" for _, svc, d in calls)
        return int(not silent_back), int("silent" in held.night_before), calls
    mode_back = any(d.get("entity_id") == "select.hp_mode" and d.get("option") == "Heating + DHW" for _, _, d in calls)
    silent_back = any(d.get("entity_id") == "switch.pump_silent" and svc == "turn_off" for _, svc, d in calls)
    still_armed = int(pump_arbiter.ROW in (await off_restore._armed_record(hass, entry)).armed)
    return int(not mode_back) + int(not silent_back), still_armed, calls


async def _main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    u_unload, a_unload, c_unload = await _run(trigger="unload_final", perturb=False)
    u_unload_p, a_unload_p, c_unload_p = await _run(trigger="unload_final", perturb=True)
    u_off, a_off, c_off = await _run(trigger="mode_off", perturb=False)
    u_off_p, a_off_p, c_off_p = await _run(trigger="mode_off", perturb=True)
    u_clr, a_clr, c_clr = await _run(trigger="clear_silent", perturb=False)
    u_clr_p, a_clr_p, c_clr_p = await _run(trigger="clear_silent", perturb=True)
    tf, load1, swapins = _sys_stats(t_proc0, t_thr0)

    print(f"unload_final baseline={c_unload} perturbed={c_unload_p}")
    print(f"mode_off baseline={c_off} perturbed={c_off_p}")
    print(f"clear_silent baseline={c_clr} perturbed={c_clr_p}")
    print(f"RESULT unload_unrestored={u_unload} count")
    print(f"RESULT unload_row_still_armed={a_unload} flag")
    print(f"RESULT perturbed_unload_unrestored={u_unload_p} count")
    print(f"RESULT mode_off_immediate_unrestored={u_off} count")
    print(f"RESULT perturbed_mode_off_immediate_unrestored={u_off_p} count")
    print(f"RESULT clear_silent_unrestored={u_clr} count")
    print(f"RESULT perturbed_clear_silent_unrestored={u_clr_p} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))

#!/usr/bin/env python3
"""D16-s3-76 harness (D16.M6): unavailable select mode entity yields baseline_row.mode=None, so _release_row disarms ROW without restoring mode.

Metric: mode_restored_after_recovery = count of select.select_option calls restoring 'Heating + DHW' across MODE_OFF and 3 subsequent recovery ticks while select.hp_mode returns from unavailable; plus row_still_armed flag.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3-twin/f76_mode_unavail_disarms_row.py
Expected: baseline row_still_armed=0 flag, mode_restored_after_recovery=0 count (exact); perturbation (supply baseline mode option from prior written/options or keep entity available) gives mode_restored_after_recovery=1 count.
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
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_PUMP_DUTY_MODE,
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


async def _run(*, mode_unavail_at_off: bool, trigger: str = "mode_off") -> tuple[int, int, str, list]:
    t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
    attrs = {"options": ["Heating + DHW", "Heating", "DHW (Hot Water)"]}
    cfg = {
        **harness._LC_DATA,
        CONF_PUMP_DUTY_MODE: "control",
        CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        CONF_DHW_SETPOINT_ENTITY: "number.hp_dhw",
        CONF_DHW_SETPOINT: 50,
    }
    hass = harness.FakeHass({
        "select.hp_mode": harness.FakeState("Heating + DHW", last_updated=t0, attributes=attrs),
        "number.hp_dhw": harness.FakeState("50", last_updated=t0, unit="°C", attributes={"min": 25, "max": 60, "step": 1}),
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry = harness.FakeEntry(data=dict(cfg), options={}, entry_id=f"e_mode_{trigger}_{int(mode_unavail_at_off)}")
    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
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
        await off_restore.async_setup(hass, entry, coord.effective_config)
        await pump_arbiter.apply(coord, t0)
        # Echo Heating mode onto the entity.
        hass.states.set("select.hp_mode", harness.FakeState("Heating", last_updated=t0, attributes=attrs))

    assert pump_arbiter.state_for(coord).written.get("mode", (None,))[0] == "heat"
    if mode_unavail_at_off:
        hass.states.set("select.hp_mode", harness.FakeState("unavailable", last_updated=t0))

    hass.services.calls.clear()
    t1 = t0 + timedelta(minutes=1)
    with patch.object(dt_util, "now", return_value=t1), patch.object(dt_util, "utcnow", return_value=t1):
        if trigger == "mode_off":
            coord._mode = MODE_OFF
            await off_restore.async_mode_change(hass, entry, coord.effective_config, MODE_AUTO, MODE_OFF)
        else:
            await coord.async_shutdown(lambda: off_restore.async_unload(hass, entry, coord.effective_config, final=True))
    armed_after_trigger = int(pump_arbiter.ROW in (await off_restore._armed_record(hass, entry)).armed)
    written_mode_after = str(pump_arbiter.state_for(coord).written.get("mode"))

    # Now select.hp_mode recovers while still reading 'Heating', and 3 hand-back ticks run.
    hass.states.set("select.hp_mode", harness.FakeState("Heating", last_updated=t1 + timedelta(minutes=1), attributes=attrs))
    if trigger == "mode_off":
        for k in range(3):
            tk = t1 + timedelta(minutes=2 + k)
            with patch.object(dt_util, "now", return_value=tk), patch.object(dt_util, "utcnow", return_value=tk):
                await coord_mod._async_hand_back(coord)

    calls = list(hass.services.calls)
    restored = sum(1 for _, svc, d in calls if svc == "select_option" and d.get("option") == "Heating + DHW")
    return restored, armed_after_trigger, written_mode_after, calls


async def _main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    r_off, a_off, w_off, c_off = await _run(mode_unavail_at_off=True, trigger="mode_off")
    r_off_p, a_off_p, w_off_p, c_off_p = await _run(mode_unavail_at_off=False, trigger="mode_off")
    r_un, a_un, w_un, c_un = await _run(mode_unavail_at_off=True, trigger="unload_final")
    r_un_p, a_un_p, w_un_p, c_un_p = await _run(mode_unavail_at_off=False, trigger="unload_final")
    tf, load1, swapins = _sys_stats(t_proc0, t_thr0)

    print(f"mode_off unavail calls={c_off} written_mode={w_off}")
    print(f"mode_off avail calls={c_off_p} written_mode={w_off_p}")
    print(f"unload_final unavail calls={c_un} written_mode={w_un}")
    print(f"unload_final avail calls={c_un_p} written_mode={w_un_p}")
    print(f"RESULT mode_off_row_still_armed={a_off} flag")
    print(f"RESULT mode_off_restored_after_recovery={r_off} count")
    print(f"RESULT perturbed_mode_off_restored={r_off_p} count")
    print(f"RESULT unload_final_row_still_armed={a_un} flag")
    print(f"RESULT unload_final_restored={r_un} count")
    print(f"RESULT perturbed_unload_final_restored={r_un_p} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))

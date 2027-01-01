#!/usr/bin/env python3
"""D16-s3-74 harness (D16.M6): ArbiterState.night_before stores no entity_id, so changing heat_pump_capacity_limited_entity restores the old entity's baseline onto the new entity.

Metric: wrong_entity_writes = count of restore service calls writing the old entity's saved baseline to a different entity_id after reload changing heat_pump_capacity_limited_entity.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3-twin/f74_night_before_no_entity_id.py
Expected: baseline wrong_entity_writes=1 count, old_entity_restored=0 count (exact); perturbation (keep entity unchanged) gives wrong_entity_writes=0, old_entity_restored=1.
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
    CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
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


async def _run(*, swap_entity: bool) -> tuple[int, int, list]:
    t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)  # outside silent window -> writes turn_off
    cfg = {
        **harness._LC_DATA,
        CONF_PUMP_DUTY_MODE: "control",
        CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.silent_a",
        CONF_QUIET_SILENT_WINDOWS: "22:00-06:00",
    }
    hass = harness.FakeHass({
        "switch.silent_a": harness.FakeState("on", last_updated=t0),   # user had A ON
        "switch.silent_b": harness.FakeState("off", last_updated=t0),  # user had B OFF
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry = harness.FakeEntry(data=dict(cfg), options={}, entry_id=f"e_swap_{int(swap_entity)}")
    coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
    coord._mode = MODE_AUTO
    coord._pipeline.hub.result = _make_plan(t0)
    coord._pipeline.hub.solved_at = t0
    coord._pipeline.hub.action = {"mode": "auto", "heat_pump_on": True, "power": 3.0, "dhw_power": 0.0}
    entry.runtime_data = coord

    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        await off_restore.async_setup(hass, entry, coord.effective_config)
        await pump_arbiter.apply(coord, t0)
        hass.states.set("switch.silent_a", harness.FakeState("off", last_updated=t0))

    # Reload with heat_pump_capacity_limited_entity changed to switch.silent_b (still control mode).
    t1 = t0 + timedelta(minutes=1)
    if swap_entity:
        entry.options = {CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.silent_b"}
    with patch.object(dt_util, "now", return_value=t1), patch.object(dt_util, "utcnow", return_value=t1):
        await coord.async_shutdown(lambda: off_restore.async_unload(hass, entry, coord.effective_config, final=False))
        coord2 = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
        coord2._mode = MODE_AUTO
        coord2._pipeline.hub.result = _make_plan(t1)
        coord2._pipeline.hub.solved_at = t1
        coord2._pipeline.hub.action = {"mode": "auto", "heat_pump_on": True, "power": 3.0, "dhw_power": 0.0}
        entry.runtime_data = coord2
        await off_restore.async_setup(hass, entry, coord2.effective_config)

    # Turn optimizer Off: should restore switch.silent_a to ON and never turn switch.silent_b ON.
    hass.services.calls.clear()
    t2 = t1 + timedelta(minutes=1)
    with patch.object(dt_util, "now", return_value=t2), patch.object(dt_util, "utcnow", return_value=t2):
        await off_restore.async_mode_change(hass, entry, coord2.effective_config, MODE_AUTO, MODE_OFF)

    calls = list(hass.services.calls)
    wrong_writes = sum(1 for _, svc, d in calls if d.get("entity_id") == "switch.silent_b" and svc == "turn_on")
    old_restored = sum(1 for _, svc, d in calls if d.get("entity_id") == "switch.silent_a" and svc == "turn_on")
    return wrong_writes, old_restored, calls


async def _main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    w, o, calls = await _run(swap_entity=True)
    w_p, o_p, calls_p = await _run(swap_entity=False)
    tf, load1, swapins = _sys_stats(t_proc0, t_thr0)

    print(f"swap=True calls={calls}")
    print(f"swap=False calls={calls_p}")
    print(f"RESULT wrong_entity_writes={w} count")
    print(f"RESULT old_entity_restored={o} count")
    print(f"RESULT perturbed_wrong_entity_writes={w_p} count")
    print(f"RESULT perturbed_old_entity_restored={o_p} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))

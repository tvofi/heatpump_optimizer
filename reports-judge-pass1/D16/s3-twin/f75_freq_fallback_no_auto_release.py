#!/usr/bin/env python3
"""D16-s3-75 harness (D16.M5): coordinator._freq_fallback persists a stand-down with no automatic release path and leaves commanded Hz unrestored.

Metric: writes_after_recovery = count of number.set_value calls from _command_frequency after reported Hz converges back to commanded Hz, 24 h pass, and a reload from persisted store occurs; plus baseline_restored flag on trip.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3-twin/f75_freq_fallback_no_auto_release.py
Expected: baseline writes_after_recovery=0 count, fault_hold_trips_fallback=1 flag, restored_on_trip=0 flag; perturbation (divergent_ticks=2 < FREQ_WATCHDOG_TICKS) yields writes_after_recovery=1 count.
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
from unittest.mock import patch

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../../../tests"))
import harness  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    coordinator as coord_mod,
    fault_hold,
    off_restore,
)
from heatpump_optimizer.const import (  # noqa: E402
    CONF_COMPRESSOR_FREQ_ENTITY,
    CONF_COMPRESSOR_FREQ_MAX_HZ,
    CONF_COMPRESSOR_FREQ_MIN_HZ,
    CONF_FAULT_HOLD,
    CONF_FREQ_CONTROL_MODE,
    CONF_HEAT_PUMP_FAULT_ENTITY,
    FREQ_MODE_CONTROL,
    MODE_AUTO,
)


def _sys_stats(t_proc0: float, t_thr0: float) -> tuple[float, float, int]:
    proc_dt = time.process_time() - t_proc0
    thr_dt = max(1e-9, time.thread_time() - t_thr0)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = int(getattr(resource.getrusage(resource.RUSAGE_SELF), "ru_nswap", 0))
    return proc_dt / thr_dt, load1, swapins


def _seed_freq_map(coord) -> None:
    # Seed decile buckets with 6 samples each so recommend() returns ~45 Hz for 2.5 kW.
    fmap = coord._learned.freq_map
    for decile in range(10):
        fmap.buckets[decile] = [0.055, 6]


async def _run(*, divergent_ticks: int, with_fault_hold: bool = False) -> tuple[int, int, int, bool]:
    t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
    cfg = {
        **harness._LC_DATA,
        CONF_COMPRESSOR_FREQ_ENTITY: "number.hp_freq",
        CONF_COMPRESSOR_FREQ_MIN_HZ: 20.0,
        CONF_COMPRESSOR_FREQ_MAX_HZ: 90.0,
        CONF_FREQ_CONTROL_MODE: FREQ_MODE_CONTROL,
        CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.hp_fault",
        CONF_FAULT_HOLD: True,
    }
    hass = harness.FakeHass({
        "number.hp_freq": harness.FakeState("30", last_updated=t0, unit="Hz", attributes={"min": 20, "max": 90, "step": 1}),
        "binary_sensor.hp_fault": harness.FakeState("off", last_updated=t0 - timedelta(minutes=20)),
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry = harness.FakeEntry(data=dict(cfg), options={}, entry_id=f"e_freq_{divergent_ticks}_{int(with_fault_hold)}")
    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
        coord._mode = MODE_AUTO
        coord._pipeline.hub.solved_at = t0
        coord._pipeline.hub.action = {"mode": "auto", "heat_pump_on": True, "power": 2.5, "dhw_power": 0.0}
        coord._measured_power = 2.5
        _seed_freq_map(coord)
        entry.runtime_data = coord
        await off_restore.async_setup(hass, entry, coord.effective_config)
    t_cmd = t0 + timedelta(minutes=6)
    with patch.object(dt_util, "now", return_value=t_cmd), patch.object(dt_util, "utcnow", return_value=t_cmd):
        coord._pipeline.hub.solved_at = t_cmd
        await coord._command_frequency()
    first_cmd = coord._freq_watchdog.commanded
    assert first_cmd is not None, "expected initial frequency command"

    # Optionally activate fault_hold during the divergent reports.
    if with_fault_hold:
        hass.states.set("binary_sensor.hp_fault", harness.FakeState("on", last_updated=t_cmd - timedelta(minutes=20)))
        fault_hold.holding(entry, hass, coord.effective_config, off=False, now=t_cmd + timedelta(seconds=1))
        assert fault_hold.held(entry)

    # First observe clears grace; then divergent_ticks divergent observations at 75 Hz.
    t = t_cmd + timedelta(minutes=1)
    hass.states.set("number.hp_freq", harness.FakeState("75", last_updated=t, unit="Hz", attributes={"min": 20, "max": 90, "step": 1}))
    with patch.object(dt_util, "now", return_value=t), patch.object(dt_util, "utcnow", return_value=t):
        coord._observe_frequency()  # grace tick
        for i in range(divergent_ticks):
            ti = t + timedelta(minutes=i + 1)
            with patch.object(dt_util, "now", return_value=ti), patch.object(dt_util, "utcnow", return_value=ti):
                coord._observe_frequency()

    tripped = bool(coord._freq_fallback)
    # Check whether baseline 30 Hz was restored on trip.
    restored_on_trip = int(any(
        d.get("entity_id") == "number.hp_freq" and d.get("value") == 30
        for _, svc, d in hass.services.calls if svc == "set_value"
    ))

    # Persist and reload into a fresh coordinator after 24 h, with fault cleared and entity matching commanded Hz.
    await coord._learned.async_save()
    t_rec = t0 + timedelta(hours=24)
    t_rec_cmd = t_rec + timedelta(minutes=6)
    hass.states.set("binary_sensor.hp_fault", harness.FakeState("off", last_updated=t_rec))
    hass.states.set("number.hp_freq", harness.FakeState(str(first_cmd), last_updated=t_rec, unit="Hz", attributes={"min": 20, "max": 90, "step": 1}))
    hass.services.calls.clear()

    with patch.object(dt_util, "now", return_value=t_rec), patch.object(dt_util, "utcnow", return_value=t_rec):
        coord2 = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
        coord2._mode = MODE_AUTO
        coord2._pipeline.hub.solved_at = t_rec
        coord2._pipeline.hub.action = {"mode": "auto", "heat_pump_on": True, "power": 3.5, "dhw_power": 0.0}
        coord2._measured_power = 3.5
        entry.runtime_data = coord2
        await coord2._learned.async_load()
        _seed_freq_map(coord2)
    with patch.object(dt_util, "now", return_value=t_rec_cmd), patch.object(dt_util, "utcnow", return_value=t_rec_cmd):
        coord2._pipeline.hub.solved_at = t_rec_cmd
        coord2._observe_frequency()
        await coord2._command_frequency()

    writes_after = sum(1 for _, svc, d in hass.services.calls if svc == "set_value" and d.get("entity_id") == "number.hp_freq")
    return writes_after, restored_on_trip, int(tripped), bool(coord2._freq_fallback)


async def _main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    w3, r3, t3, persist3 = await _run(divergent_ticks=3, with_fault_hold=False)
    w2, r2, t2, persist2 = await _run(divergent_ticks=2, with_fault_hold=False)
    wf, rf, tfh, persistf = await _run(divergent_ticks=3, with_fault_hold=True)
    tf, load1, swapins = _sys_stats(t_proc0, t_thr0)

    print(f"RESULT writes_after_recovery={w3} count")
    print(f"RESULT fallback_tripped={t3} flag")
    print(f"RESULT fallback_persisted={int(persist3)} flag")
    print(f"RESULT restored_on_trip={r3} flag")
    print(f"RESULT perturbed_writes_after_recovery={w2} count")
    print(f"RESULT perturbed_fallback_tripped={t2} flag")
    print(f"RESULT fault_hold_trips_fallback={tfh} flag")
    print(f"RESULT fault_hold_writes_after_recovery={wf} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))

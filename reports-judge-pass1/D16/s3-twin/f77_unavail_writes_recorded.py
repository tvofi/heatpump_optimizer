#!/usr/bin/env python3
"""D16-s3-77 harness (D16.M6): switch_supply and pump_mode.write_mode omit delivers_to() and send/clear/record writes on unavailable entities.

Metric: unavail_sent_or_recorded = count of unavailable-entity test cases (switch_supply on=True, switch_supply on=False with SUPPLY armed, pump_mode.write_mode with retained options) that emit a service call, clear a latched log_held warning, or record/return success.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3-twin/f77_unavail_writes_recorded.py
Expected: baseline unavail_sent_or_recorded=3 count (exact), switch_on_ledger_delta=1, switch_off_ledger_delta=1, pump_mode_returned_true=1; perturbation (guarding both functions with delivers_to) gives perturbed_unavail_sent_or_recorded=0 count.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import asyncio
import os
import resource
import sys
import time
from datetime import datetime, timezone
from unittest.mock import patch

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../../../tests"))
import harness  # noqa: E402
from homeassistant.helpers import storage as hs  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    coordinator as coord_mod,
    log_latch,
    off_restore,
    pump_arbiter,
    pump_mode,
)
from heatpump_optimizer.const import (  # noqa: E402
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_HEAT_PUMP_SWITCH_ENTITY,
    CONF_PUMP_DUTY_MODE,
    MODE_AUTO,
)
from heatpump_optimizer.inputs import delivers_to  # noqa: E402


def _sys_stats(t_proc0: float, t_thr0: float) -> tuple[float, float, int]:
    proc_dt = time.process_time() - t_proc0
    thr_dt = max(1e-9, time.thread_time() - t_thr0)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = int(getattr(resource.getrusage(resource.RUSAGE_SELF), "ru_nswap", 0))
    return proc_dt / thr_dt, load1, swapins


async def _run(*, guard_delivers_to: bool) -> dict[str, int]:
    hs._reset_store_disk()
    t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
    attrs = {"options": ["Heating + DHW", "Heating", "Cooling"]}
    hass = harness.FakeHass({
        "switch.hp_power": harness.FakeState("off", last_updated=t0),
        "select.hp_mode": harness.FakeState("Cooling", last_updated=t0, attributes=attrs),
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry = harness.FakeEntry(
        data={
            **harness._LC_DATA,
            CONF_PUMP_DUTY_MODE: "control",
            CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp_power",
            CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        },
        options={},
        entry_id=f"f77_{int(guard_delivers_to)}",
    )
    orig_switch_supply = pump_arbiter.switch_supply
    orig_write_mode = pump_mode.write_mode

    async def _guarded_switch(h, e, cfg, eid, on, reason):
        if not delivers_to(h.states.get(eid)):
            return None
        return await orig_switch_supply(h, e, cfg, eid, on, reason)

    async def _guarded_mode(h, eid, key):
        if not delivers_to(h.states.get(eid)):
            return False
        return await orig_write_mode(h, eid, key)

    sw_fn = _guarded_switch if guard_delivers_to else orig_switch_supply
    pm_fn = _guarded_mode if guard_delivers_to else orig_write_mode

    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
        coord._mode = MODE_AUTO
        entry.runtime_data = coord
        await off_restore.async_setup(hass, entry, coord.effective_config)

        async def _boom(*a, **kw):
            raise RuntimeError("transient_boom")

        # Arm SUPPLY on an available switch first (needed for the on=False unavailable seam).
        hass.states.set("switch.hp_power", harness.FakeState("on", last_updated=t0))
        await off_restore.async_arm(hass, entry, coord._ctx._config, pump_arbiter.SUPPLY)

        # Latch errors on both entities while available.
        with patch.object(hass.services, "async_call", _boom):
            await orig_switch_supply(hass, entry, coord._ctx._config, "switch.hp_power", True, "start")
            await orig_write_mode(hass, "select.hp_mode", "heat")
        sup_lat_before = "supply_write:switch.hp_power" in log_latch._HELD_CONDITIONS.get(entry, {})
        pm_lat_before = "pump_mode_write:select.hp_mode" in log_latch._HELD_CONDITIONS.get(hass, {})
        assert sup_lat_before and pm_lat_before

        # Mark both entities unavailable (HA SelectEntity retains its options attribute).
        hass.states.set("switch.hp_power", harness.FakeState("unavailable", last_updated=t0))
        hass.states.set("select.hp_mode", harness.FakeState("unavailable", last_updated=t0, attributes=attrs))
        hass.services.calls.clear()

        # Case 1: switch_supply(on=True) on unavailable.
        w0 = len(pump_arbiter.state_for(coord).writes)
        await sw_fn(hass, entry, coord._ctx._config, "switch.hp_power", True, "start")
        w1 = len(pump_arbiter.state_for(coord).writes)
        c_on = sum(1 for _, svc, d in hass.services.calls if d.get("entity_id") == "switch.hp_power" and svc == "turn_on")
        sup_lat_after_on = "supply_write:switch.hp_power" in log_latch._HELD_CONDITIONS.get(entry, {})

        # Case 2: switch_supply(on=False) on unavailable while SUPPLY is already armed.
        hass.services.calls.clear()
        await sw_fn(hass, entry, coord._ctx._config, "switch.hp_power", False, "idle")
        w2 = len(pump_arbiter.state_for(coord).writes)
        c_off = sum(1 for _, svc, d in hass.services.calls if d.get("entity_id") == "switch.hp_power" and svc == "turn_off")

        # Case 3: pump_mode.write_mode on unavailable select with retained options.
        hass.services.calls.clear()
        pm_ok = await pm_fn(hass, "select.hp_mode", "heat")
        c_pm = sum(1 for _, svc, d in hass.services.calls if d.get("entity_id") == "select.hp_mode" and svc == "select_option")
        pm_lat_after = "pump_mode_write:select.hp_mode" in log_latch._HELD_CONDITIONS.get(hass, {})

    case1_bad = int(c_on > 0 or (w1 - w0) > 0 or not sup_lat_after_on)
    case2_bad = int(c_off > 0 or (w2 - w1) > 0)
    case3_bad = int(c_pm > 0 or pm_ok or not pm_lat_after)
    return {
        "total": case1_bad + case2_bad + case3_bad,
        "sw_on_calls": c_on,
        "sw_on_ledger": w1 - w0,
        "sw_on_latch_cleared": int(sup_lat_before and not sup_lat_after_on),
        "sw_off_calls": c_off,
        "sw_off_ledger": w2 - w1,
        "pm_calls": c_pm,
        "pm_returned_true": int(pm_ok),
        "pm_latch_cleared": int(pm_lat_before and not pm_lat_after),
    }


async def _main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    base = await _run(guard_delivers_to=False)
    pert = await _run(guard_delivers_to=True)
    tf, load1, swapins = _sys_stats(t_proc0, t_thr0)

    print(f"baseline={base}")
    print(f"perturbed={pert}")
    print(f"RESULT unavail_sent_or_recorded={base['total']} count")
    print(f"RESULT switch_on_ledger_delta={base['sw_on_ledger']} count")
    print(f"RESULT switch_on_latch_cleared={base['sw_on_latch_cleared']} flag")
    print(f"RESULT switch_off_ledger_delta={base['sw_off_ledger']} count")
    print(f"RESULT pump_mode_returned_true={base['pm_returned_true']} flag")
    print(f"RESULT pump_mode_latch_cleared={base['pm_latch_cleared']} flag")
    print(f"RESULT perturbed_unavail_sent_or_recorded={pert['total']} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))

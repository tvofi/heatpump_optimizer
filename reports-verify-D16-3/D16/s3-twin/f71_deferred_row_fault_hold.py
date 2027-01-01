#!/usr/bin/env python3
"""D16-s3-71 harness (D16.M6): deferred ROW unload restore blocked by fault_hold._RELEASED_HOLDING and never retried.

Metric: unrestored_row_slots = count of changed ROW slots (mode, silent) not restored to baseline after fault clears and 3 fresh MODE_AUTO cycles follow a pump_duty_mode control->off reload, plus unrestored_on_remove after unload->fault-clear->remove.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3-twin/f71_deferred_row_fault_hold.py
Expected: baseline unrestored_row_slots=2 count, unrestored_on_remove=2 count (exact); perturbation (clear fault_hold._RELEASED_HOLDING before setup/expire) drops both to 0.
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
import heatpump_optimizer as integration  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    coordinator as coord_mod,
    fault_hold,
    off_restore,
    pump_arbiter,
)
from heatpump_optimizer.const import (  # noqa: E402
    CONF_DHW_SETPOINT,
    CONF_DHW_SETPOINT_ENTITY,
    CONF_FAULT_HOLD,
    CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
    CONF_HEAT_PUMP_FAULT_ENTITY,
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_PUMP_DUTY_MODE,
    CONF_QUIET_SILENT_WINDOWS,
    MODE_AUTO,
)


def _sys_stats(t_proc0: float, t_thr0: float) -> tuple[float, float, int]:
    proc_dt = time.process_time() - t_proc0
    thr_dt = max(1e-9, time.thread_time() - t_thr0)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = int(getattr(resource.getrusage(resource.RUSAGE_SELF), "ru_nswap", 0))
    return proc_dt / thr_dt, load1, swapins


def _make_states(now: datetime, fault_state: str = "off") -> dict:
    return {
        "select.hp_mode": harness.FakeState(
            "Heating + DHW",
            last_updated=now,
            attributes={"options": ["Heating + DHW", "Heating", "DHW (Hot Water)"]},
        ),
        "number.hp_dhw": harness.FakeState(
            "50",
            last_updated=now,
            unit="°C",
            attributes={"min": 25, "max": 60, "step": 1},
        ),
        "switch.pump_silent": harness.FakeState("off", last_updated=now),
        "binary_sensor.hp_fault": harness.FakeState(fault_state, last_updated=now - timedelta(minutes=20)),
        "sensor.prices": harness.FakeState("0.5", last_updated=now),
        "weather.home": harness.FakeState("cloudy", last_updated=now),
    }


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


def _make_coord(hass, entry, now: datetime):
    cfg = {**entry.data, **entry.options}
    coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
    coord._mode = MODE_AUTO
    coord._pipeline.hub.result = _make_plan(now)
    coord._pipeline.hub.solved_at = now
    coord._pipeline.hub.action = {"mode": "auto", "heat_pump_on": True, "power": 3.0, "dhw_power": 0.0}
    coord._ctx._current_state.dhw_temperature = 35.0
    coord._ctx._current_state.room_temperature = 20.0
    coord._ctx._current_state.outdoor_temperature = 5.0
    coord._ctx._thermal_params.dhw_enabled = True
    entry.runtime_data = coord
    return coord


async def _run_scenario(*, scenario: str, clear_released_holding: bool = False) -> tuple[int, int, list]:
    t0 = datetime(2026, 12, 1, 22, 0, tzinfo=timezone.utc)  # inside silent window 22:00-06:00
    base_cfg = {
        **harness._LC_DATA,
        CONF_PUMP_DUTY_MODE: "control",
        CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        CONF_DHW_SETPOINT_ENTITY: "number.hp_dhw",
        CONF_DHW_SETPOINT: 50,
        CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.pump_silent",
        CONF_QUIET_SILENT_WINDOWS: "22:00-06:00",
        CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.hp_fault",
        CONF_FAULT_HOLD: True,
    }
    hass = harness.FakeHass(_make_states(t0, fault_state="off"))
    entry = harness.FakeEntry(data=dict(base_cfg), options={}, entry_id=f"e_{scenario}_{int(clear_released_holding)}")
    entry.disabled_by = None

    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        coord = _make_coord(hass, entry, t0)
        await off_restore.async_setup(hass, entry, coord.effective_config)
        await pump_arbiter.apply(coord, t0)
        # Update fake states to echo what the optimizer wrote.
        for dom, svc, data in hass.services.calls:
            if data.get("entity_id") == "select.hp_mode":
                hass.states.set("select.hp_mode", harness.FakeState(data["option"], last_updated=t0, attributes=hass.states.get("select.hp_mode").attributes))
            elif data.get("entity_id") == "number.hp_dhw":
                hass.states.set("number.hp_dhw", harness.FakeState(str(data["value"]), last_updated=t0, unit="°C", attributes=hass.states.get("number.hp_dhw").attributes))
            elif data.get("entity_id") == "switch.pump_silent":
                hass.states.set("switch.pump_silent", harness.FakeState("on" if svc == "turn_on" else "off", last_updated=t0))

        # Trigger fault_hold (on since t0 - 20 min >= 10 min).
        t1 = t0 + timedelta(minutes=1)
        hass.states.set("binary_sensor.hp_fault", harness.FakeState("on", last_updated=t0 - timedelta(minutes=20)))
        with patch.object(dt_util, "now", return_value=t1), patch.object(dt_util, "utcnow", return_value=t1):
            await pump_arbiter.apply(coord, t1)
        assert fault_hold.held(entry), "expected fault_hold to be active before unload"

        # Change pump_duty_mode to off and unload (reload: final=False).
        entry.options = {CONF_PUMP_DUTY_MODE: "off"}
        hass.services.calls.clear()
        with patch.object(dt_util, "now", return_value=t1), patch.object(dt_util, "utcnow", return_value=t1):
            await coord.async_shutdown(lambda: off_restore.async_unload(hass, entry, coord.effective_config, final=False))

        if clear_released_holding:
            fault_hold._RELEASED_HOLDING.discard(entry)

        if scenario == "remove":
            # Fault clears while unloaded, then entry is removed.
            t2 = t1 + timedelta(minutes=2)
            hass.states.set("binary_sensor.hp_fault", harness.FakeState("off", last_updated=t2))
            with patch.object(dt_util, "now", return_value=t2), patch.object(dt_util, "utcnow", return_value=t2):
                await integration.async_remove_entry(hass, entry)
            restore_calls = list(hass.services.calls)
            unrestored = _count_unrestored(restore_calls)
            return unrestored, len(restore_calls), restore_calls

        # Reload path: new coordinator with pump_duty_mode=off, then fault clears, then 3 fresh AUTO cycles.
        t2 = t1 + timedelta(minutes=2)
        with patch.object(dt_util, "now", return_value=t2), patch.object(dt_util, "utcnow", return_value=t2):
            coord2 = _make_coord(hass, entry, t2)
            await off_restore.async_setup(hass, entry, coord2.effective_config)
        hass.states.set("binary_sensor.hp_fault", harness.FakeState("off", last_updated=t2 + timedelta(minutes=1)))
        for k in range(3):
            tk = t2 + timedelta(minutes=30 * (k + 1))
            coord2._pipeline.hub.solved_at = tk
            coord2._pipeline.hub.result = _make_plan(tk)
            with patch.object(dt_util, "now", return_value=tk), patch.object(dt_util, "utcnow", return_value=tk):
                await coord_mod._async_hand_back(coord2)
                await pump_arbiter.apply(coord2, tk)

        restore_calls = list(hass.services.calls)
        unrestored = _count_unrestored(restore_calls)
        still_armed = int(pump_arbiter.ROW in (await off_restore._armed_record(hass, entry)).armed)
        return unrestored, still_armed, restore_calls


def _count_unrestored(calls: list) -> int:
    mode_back = any(d.get("entity_id") == "select.hp_mode" and d.get("option") == "Heating + DHW" for _, _, d in calls)
    silent_back = any(d.get("entity_id") == "switch.pump_silent" and svc == "turn_off" for _, svc, d in calls)
    return int(not mode_back) + int(not silent_back)


async def _main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    unrestored_reload, armed_reload, calls_reload = await _run_scenario(scenario="reload", clear_released_holding=False)
    unrestored_reload_p, armed_reload_p, calls_reload_p = await _run_scenario(scenario="reload", clear_released_holding=True)
    unrestored_remove, ncalls_remove, calls_remove = await _run_scenario(scenario="remove", clear_released_holding=False)
    unrestored_remove_p, ncalls_remove_p, calls_remove_p = await _run_scenario(scenario="remove", clear_released_holding=True)
    tf, load1, swapins = _sys_stats(t_proc0, t_thr0)

    print(f"reload baseline calls={calls_reload}")
    print(f"reload perturbed calls={calls_reload_p}")
    print(f"remove baseline calls={calls_remove}")
    print(f"remove perturbed calls={calls_remove_p}")
    print(f"RESULT unrestored_row_slots={unrestored_reload} count")
    print(f"RESULT reload_row_still_armed={armed_reload} flag")
    print(f"RESULT perturbed_unrestored_row_slots={unrestored_reload_p} count")
    print(f"RESULT perturbed_reload_row_still_armed={armed_reload_p} flag")
    print(f"RESULT unrestored_on_remove={unrestored_remove} count")
    print(f"RESULT perturbed_unrestored_on_remove={unrestored_remove_p} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))

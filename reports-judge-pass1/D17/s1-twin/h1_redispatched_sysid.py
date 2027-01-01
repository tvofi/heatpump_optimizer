#!/usr/bin/env python3
"""D17-s1-twin harness for C1/C2: learning.system_identification_enabled end to end.

Metric: count of experiment lifecycle transitions (refused when off, armed when on,
settling -> step planned & published as heat_pump_action=system_identification,
absent when off, ceiling probe & sweep button gating, and restart persistence).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/h1_redispatched_sysid.py
Expected: off_button_refused=1, on_fit_step_published=1, on_probe_step_published=1,
on_sweep_step_published=1, off_step_published=0.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64
"""
from __future__ import annotations

import os
for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import asyncio
import resource
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

import numpy as np

import sys
for _p in (".", "tests"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from harness import FakeEntry, FakeHass, FakeState
from homeassistant.exceptions import ServiceValidationError
from heatpump_optimizer import button as button_mod, const, sysid
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from homeassistant.util import dt as dt_util


def _make_coord(cfg: dict, now_dt: datetime, entry_id: str = "test_entry", states: dict | None = None, store_data: dict | None = None):
    st = {
        "sensor.indoor": FakeState("21.0", last_updated=now_dt),
        "sensor.outdoor": FakeState("6.0", last_updated=now_dt),
        "sensor.power": FakeState("1.5", attributes={"unit_of_measurement": "kW"}, last_updated=now_dt),
        "sensor.return_temp": FakeState("30.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "sensor.supply_temp": FakeState("35.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        "number.space_sp": FakeState("35.0", attributes={"min": 20.0, "max": 55.0, "unit_of_measurement": "°C"}, last_updated=now_dt),
    }
    if states:
        st.update(states)
    hass = FakeHass(st)
    entry = FakeEntry(data=cfg, entry_id=entry_id)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    if store_data is not None:
        coord._sysid.restore_state(
            store_data,
            now=now_dt,
            config=coord._ctx._config,
            plant=coord._ctx._thermal_params,
            draw=coord._accuracy.draw,
        )
    coord._prices = [
        {
            "total": 0.2 if h < 8 else 1.5,
            "starts_at": (now_dt + timedelta(hours=h)).isoformat(),
            "level": "VERY_CHEAP" if h < 8 else "EXPENSIVE",
        }
        for h in range(48)
    ]
    coord._weather_forecast = [
        {
            "datetime": (now_dt + timedelta(hours=h)).isoformat(),
            "temperature": 6.0,
            "wind_speed": 2.0,
            "precipitation": 0.0,
            "humidity": 80.0,
        }
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [0.0] * 48
    return hass, entry, coord


async def _make_coord_with_sensor(cfg: dict, now_dt: datetime, entry_id: str, store_data: dict | None = None):
    hass, entry, coord = _make_coord(cfg, now_dt, entry_id=entry_id, store_data=store_data)
    from heatpump_optimizer import sensor as sensor_mod
    added_sensors = []
    await sensor_mod.async_setup_entry(hass, entry, added_sensors.extend)
    action_sensor = next(s for s in added_sensors if getattr(s, "_key", None) == "heat_pump_action")
    return hass, entry, coord, action_sensor


async def _run_arm_and_cycles(cfg: dict, *, run_tag: str, sweep: bool = False, cycles: int = 10, disable_mid_run: bool = False):
    t0 = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)
    clock = [t0]
    with mock.patch.object(dt_util, "now", side_effect=lambda: clock[0]), \
         mock.patch.object(dt_util, "utcnow", side_effect=lambda: clock[0]):
        hass, entry, coord, action_sensor = await _make_coord_with_sensor(cfg, t0, run_tag)
        coord.async_request_refresh = lambda: asyncio.sleep(0)  # type: ignore[assignment]
        added = []
        await button_mod.async_setup_entry(hass, entry, added.extend)
        target_cls = button_mod.PowerResponseSweepButton if sweep else button_mod.SystemIdentificationButton
        btn = next(b for b in added if type(b) is target_cls)

        refused_key = None
        try:
            await btn.async_press()
        except ServiceValidationError as err:
            refused_key = getattr(err, "translation_key", str(err))

        phases = []
        actions = []
        overrides = []
        outcomes = []
        mid_saved = None
        for i in range(cycles):
            now_dt = t0 + timedelta(minutes=30 * i)
            clock[0] = now_dt
            for eid, val in (
                ("sensor.indoor", "21.0"),
                ("sensor.outdoor", "6.0"),
                ("sensor.power", "1.5"),
                ("sensor.return_temp", "30.0"),
                ("sensor.supply_temp", "35.0"),
                ("number.space_sp", "35.0"),
            ):
                prev = hass.states.get(eid)
                hass.states.set(eid, FakeState(val, attributes=dict(prev.attributes) if prev else {}, last_updated=now_dt))
            if disable_mid_run and i == 3:
                saved = coord._sysid.state_dict()
                new_cfg = dict(cfg)
                new_cfg[const.CONF_SYSID_ENABLED] = False
                hass, entry, coord, action_sensor = await _make_coord_with_sensor(new_cfg, now_dt, f"{run_tag}_off", store_data=saved)
                coord.async_request_refresh = lambda: asyncio.sleep(0)  # type: ignore[assignment]
            await coord._update_current_state()
            prices = np.array([0.2 if h < 8 else 1.5 for h in range(48)], dtype=float)
            coord._current_action.clear()
            coord._current_action.update({"power": 0.5, "action": "normal", "reason": "plan"})
            await coord._run_system_identification(prices)
            data = coord._build_data_dict()
            coord.data = data
            si = data.get("system_identification") or {}
            phases.append(si.get("phase"))
            actions.append(action_sensor.native_value)
            overrides.append(coord._current_action.get("power"))
            outcomes.append(si.get("result") or {})
            if si.get("phase") == sysid.PHASE_STEP and mid_saved is None:
                mid_saved = coord._sysid.state_dict()

        restarted_phase = None
        if mid_saved is not None:
            _, _, coord2, _ = await _make_coord_with_sensor(cfg, clock[0], f"{run_tag}_restart", store_data=mid_saved)
            restarted_phase = coord2._sysid.phase
        return {
            "refused_key": refused_key,
            "phases": phases,
            "actions": actions,
            "overrides": overrides,
            "restarted_phase": restarted_phase,
            "kind": coord._sysid.kind,
            "last_result": coord._sysid.result.reason if coord._sysid.result else None,
            "active_after": coord._sysid.active,
        }


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()

    base_fit_cfg = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_SYSID_ENABLED: True,
        const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.20,
        const.CONF_HOUSE_THERMAL_MASS: 5.0,
        const.CONF_SLAB_THERMAL_MASS: 4.0,
        const.CONF_SLAB_HEAT_TRANSFER: 0.8,
        const.CONF_HEAT_PUMP_MAX_POWER: 4.0,
        const.CONF_HEAT_PUMP_MIN_POWER: 1.0,
        const.CONF_OPTIMIZATION_INTERVAL: 30,
    }
    off_fit_cfg = dict(base_fit_cfg, **{const.CONF_SYSID_ENABLED: False})
    probe_cfg = dict(
        base_fit_cfg,
        **{
            const.CONF_POWER_ENTITY: "sensor.power",
            const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.return_temp",
            const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.supply_temp",
            const.CONF_SPACE_SETPOINT_ENTITY: "number.space_sp",
            const.CONF_SPACE_SETPOINT_UNIT: "flow",
            const.CONF_PUMP_DUTY_MODE: "control",
            const.CONF_FLOW_HEAT_C: 55.0,
            const.CONF_FLOW_MIN_LIFT_K: 5.0,
        },
    )

    off_fit = asyncio.run(_run_arm_and_cycles(off_fit_cfg, run_tag="off_fit", sweep=False, cycles=6))
    on_fit = asyncio.run(_run_arm_and_cycles(base_fit_cfg, run_tag="on_fit", sweep=False, cycles=10))
    on_fit_off_mid = asyncio.run(_run_arm_and_cycles(base_fit_cfg, run_tag="on_fit_mid", sweep=False, cycles=8, disable_mid_run=True))
    on_probe = asyncio.run(_run_arm_and_cycles(probe_cfg, run_tag="on_probe", sweep=False, cycles=10))
    on_sweep = asyncio.run(_run_arm_and_cycles(probe_cfg, run_tag="on_sweep", sweep=True, cycles=10))
    off_sweep = asyncio.run(_run_arm_and_cycles(dict(probe_cfg, **{const.CONF_SYSID_ENABLED: False}), run_tag="off_sweep", sweep=True, cycles=6))

    # Also test assistant-style direct arm check: without pressing button, phase stays idle even when enabled!
    t_now = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)
    with mock.patch.object(dt_util, "now", return_value=t_now), mock.patch.object(dt_util, "utcnow", return_value=t_now):
        _, _, c_nobtn = _make_coord(base_fit_cfg, t_now)
        asyncio.run(c_nobtn._update_current_state())
        asyncio.run(c_nobtn._run_system_identification(np.array([0.2] * 8 + [1.5] * 40)))
        nobtn_phase = c_nobtn._sysid.phase

    print("INFO off_fit:", off_fit)
    print("INFO on_fit:", on_fit)
    print("INFO on_fit_off_mid:", on_fit_off_mid)
    print("INFO on_probe:", on_probe)
    print("INFO on_sweep:", on_sweep)
    print("INFO off_sweep:", off_sweep)
    print("INFO nobtn_phase:", nobtn_phase)

    print(f"RESULT off_button_refused={1 if off_fit['refused_key'] == 'system_identification_disabled' else 0} count")
    print(f"RESULT off_sweep_refused={1 if off_sweep['refused_key'] == 'system_identification_disabled' else 0} count")
    print(f"RESULT nobtn_stays_idle={1 if nobtn_phase == 'idle' else 0} count")
    print(f"RESULT on_fit_step_published={1 if 'step' in on_fit['phases'] and 'system_identification' in on_fit['actions'] else 0} count")
    print(f"RESULT off_fit_step_published={1 if 'step' in off_fit['phases'] else 0} count")
    print(f"RESULT on_probe_step_published={1 if 'step' in on_probe['phases'] and 'system_identification' in on_probe['actions'] else 0} count")
    print(f"RESULT on_sweep_step_published={1 if 'step' in on_sweep['phases'] and 'system_identification' in on_sweep['actions'] else 0} count")
    print(f"RESULT restart_preserves_step={1 if on_fit['restarted_phase'] == 'step' else 0} count")
    print(f"RESULT mid_disable_stops_active={0 if on_fit_off_mid['active_after'] else 1} count")

    cpu = time.process_time() - t0
    thr = max(time.thread_time() - th0, 1e-9)
    print(f"RESULT thread_factor={cpu / thr:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

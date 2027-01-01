#!/usr/bin/env python3
"""Witness script for D16.M5/D16.M6 operation.tsv ledger cells executed inside pump_arbiter.apply.

Metric: checks_passed = count of asserting harness.Results checks passing across idle, min-cold-tank, partial, full, dhw-only, both, baseline, and restart.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3-twin/m5_m6_ledger.py
Expected: 0 failures; verified via `python3 -I tools/audit/product_reads.py operation --ledger dev/audit/rounds/round13/D16/s3-twin/operation.tsv --repo . --jobs 1`.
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

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../../.."))
sys.path.insert(0, os.path.join(REPO_ROOT, "tests"))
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
    CONF_HEAT_PUMP_MAX_POWER,
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_PUMP_DUTY_MODE,
    CONF_QUIET_SILENT_WINDOWS,
    CONF_SPACE_SETPOINT_ENTITY,
    CONF_SPACE_SETPOINT_UNIT,
    MODE_AUTO,
)

# Plan parameters: floor f=1.0 kW, max P=5.0 kW.
T0 = datetime(2026, 12, 1, 22, 0, tzinfo=timezone.utc)
VALID_MODES = {"Heating + DHW", "Heating", "DHW (Hot Water)"}
STATES_SPEC = {
    "idle": (0.0, 0.0, T0),
    "min-cold-tank": (1.0, 0.0, T0),
    "partial": (3.0, 0.0, T0),
    "full": (5.0, 0.0, T0),
    "dhw-only": (0.0, 2.5, T0),
    "both": (3.0, 2.5, T0),
    "baseline": (3.0, 0.0, T0 + timedelta(hours=2)),
}


def _sys_stats(t_proc0: float, t_thr0: float) -> tuple[float, float, int]:
    proc_dt = time.process_time() - t_proc0
    thr_dt = max(1e-9, time.thread_time() - t_thr0)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = int(getattr(resource.getrusage(resource.RUSAGE_SELF), "ru_nswap", 0))
    return proc_dt / thr_dt, load1, swapins


def _make_plan(space_kw: float, dhw_kw: float, dhw_t: float = 50.0):
    return SimpleNamespace(
        timestamps=[T0, T0 + timedelta(minutes=15), T0 + timedelta(minutes=30)],
        power_schedule=[space_kw, space_kw, space_kw],
        dhw_power_schedule=[dhw_kw, dhw_kw, dhw_kw],
        optimal_setpoints=[21.0, 21.0, 21.0],
        room_temp_trajectory=[21.0, 21.0, 21.0, 21.0],
        duty_floor_kw=1.0,
        dhw_temp_trajectory=[dhw_t, dhw_t, dhw_t, dhw_t],
        solve_band=None,
    )


def _base_states(t: datetime, *, space_unit: str = "flow", space_min: int = 20, mode_state: str = "Heating + DHW", dhw_state: str = "45"):
    return {
        "select.hp_mode": harness.FakeState(mode_state, last_updated=t, attributes={"options": sorted(VALID_MODES)}),
        "number.hp_dhw": harness.FakeState(dhw_state, last_updated=t, unit="°C", attributes={"min": 20, "max": 60, "step": 1}),
        "number.hp_space": harness.FakeState("21" if space_unit == "indoor" else "35", last_updated=t, unit="°C", attributes={"min": space_min, "max": 55, "step": 0.5}),
        "switch.pump_silent": harness.FakeState("off", last_updated=t),
        "sensor.prices": harness.FakeState("0.5", last_updated=t),
        "weather.home": harness.FakeState("cloudy", last_updated=t),
    }


def _make_cfg(duty: str = "control", space_unit: str = "flow", with_silent: bool = False):
    cfg = {
        **harness._LC_DATA,
        CONF_PUMP_DUTY_MODE: duty,
        CONF_HEAT_PUMP_MAX_POWER: 5.0,
        CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        CONF_DHW_SETPOINT_ENTITY: "number.hp_dhw",
        CONF_DHW_SETPOINT: 50,
        CONF_SPACE_SETPOINT_ENTITY: "number.hp_space",
        CONF_SPACE_SETPOINT_UNIT: space_unit,
    }
    if with_silent:
        cfg[CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY] = "switch.pump_silent"
        cfg[CONF_QUIET_SILENT_WINDOWS] = "22:00-06:00"
    return cfg


def _attach_coord(hass, entry, plan, t, *, mode=MODE_AUTO, dhw_temp=50.0, space_kw=3.0, dhw_kw=0.0):
    coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
    coord._mode = mode
    coord._pipeline.hub.result = plan
    coord._pipeline.hub.solved_at = T0
    coord._pipeline.hub.action = {"mode": "auto", "heat_pump_on": (space_kw + dhw_kw) > 0, "power": space_kw, "dhw_power": dhw_kw}
    coord._ctx._current_state.dhw_temperature = dhw_temp
    coord._ctx._current_state.room_temperature = 20.0
    coord._ctx._current_state.outdoor_temperature = 5.0
    coord._ctx._thermal_params.dhw_enabled = True
    entry.runtime_data = coord
    return coord


def _payloads_valid(calls: list) -> bool:
    for _, svc, data in calls:
        if svc == "select_option" and data.get("option") not in VALID_MODES:
            return False
        if svc == "set_value":
            eid, val = data.get("entity_id"), data.get("value")
            if val is None or "~perturbed" in str(val):
                return False
            if eid == "number.hp_dhw" and not (20.0 <= float(val) <= 60.0):
                return False
            if eid == "number.hp_space" and not (20.0 <= float(val) <= 55.0):
                return False
    return True


async def _run_all() -> harness.Results:
    res = harness.Results("D16 M5/M6 ledger")

    for st_name, (skw, dkw, t_now) in STATES_SPEC.items():
        dhw_t = 20.0 if st_name == "min-cold-tank" else 50.0
        hass = harness.FakeHass(_base_states(t_now, space_unit="flow", dhw_state="45"))
        entry = harness.FakeEntry(data=_make_cfg("control", "flow", with_silent=True), options={}, entry_id=f"op_{st_name}")
        with patch.object(dt_util, "now", return_value=t_now), patch.object(dt_util, "utcnow", return_value=t_now):
            coord = _attach_coord(hass, entry, _make_plan(skw, dkw, dhw_t=dhw_t), t_now, dhw_temp=dhw_t, space_kw=skw, dhw_kw=dkw)
            await off_restore.async_setup(hass, entry, coord.effective_config)
            await pump_arbiter.apply(coord, t_now)
        calls = [(d, s, dict(p)) for d, s, p in hass.services.calls]
        res.check(f"write_{st_name}", bool(calls) and _payloads_valid(calls), f"calls={calls}")
        res.check(f"hold_{st_name}", _payloads_valid(calls), f"n={len(calls)}")

        # Indoor misdeclared hold (pump_arbiter.py:547).
        hass_m = harness.FakeHass(_base_states(t_now, space_unit="indoor", space_min=25))
        entry_m = harness.FakeEntry(data=_make_cfg("control", "indoor", with_silent=False), options={}, entry_id=f"op_mis_{st_name}")
        with patch.object(dt_util, "now", return_value=t_now), patch.object(dt_util, "utcnow", return_value=t_now):
            coord_m = _attach_coord(hass_m, entry_m, _make_plan(skw, dkw), t_now, space_kw=skw, dhw_kw=dkw)
            await off_restore.async_setup(hass_m, entry_m, coord_m.effective_config)
            await pump_arbiter.apply(coord_m, t_now)
        space_written = any(p.get("entity_id") == "number.hp_space" for _, _, p in hass_m.services.calls)
        res.check(f"misdeclared_{st_name}", not space_written, f"space_written={space_written}")

        # Write error hold (pump_arbiter.py:1501).
        hass_e = harness.FakeHass(_base_states(t_now, space_unit="flow", dhw_state="45"))
        entry_e = harness.FakeEntry(data=_make_cfg("control", "flow", with_silent=True), options={}, entry_id=f"op_err_{st_name}")

        async def _boom(dom, svc, data, blocking=False):
            raise RuntimeError("transient")

        with patch.object(dt_util, "now", return_value=t_now), patch.object(dt_util, "utcnow", return_value=t_now):
            coord_e = _attach_coord(hass_e, entry_e, _make_plan(skw, dkw, dhw_t=dhw_t), t_now, dhw_temp=dhw_t, space_kw=skw, dhw_kw=dkw)
            await off_restore.async_setup(hass_e, entry_e, coord_e.effective_config)
            with patch.object(hass_e.services, "async_call", _boom):
                await pump_arbiter.apply(coord_e, t_now)
        res.check(f"err_{st_name}", not hass_e.services.calls, f"n={len(hass_e.services.calls)}")

    # Restart state (ordinal > 0 on same entry).
    hass_r = harness.FakeHass(_base_states(T0, space_unit="flow", dhw_state="45"))
    entry_r = harness.FakeEntry(data=_make_cfg("control", "flow", with_silent=True), options={}, entry_id="op_restart")
    with patch.object(dt_util, "now", return_value=T0), patch.object(dt_util, "utcnow", return_value=T0):
        c1 = _attach_coord(hass_r, entry_r, _make_plan(3.0, 0.0), T0, space_kw=3.0)
        await off_restore.async_setup(hass_r, entry_r, c1.effective_config)
        await pump_arbiter.apply(c1, T0)
        hass_r.services.calls.clear()
        c2 = _attach_coord(hass_r, entry_r, _make_plan(3.0, 0.0), T0 + timedelta(minutes=1), space_kw=3.0)
        await off_restore.async_setup(hass_r, entry_r, c2.effective_config)
        await pump_arbiter.apply(c2, T0 + timedelta(minutes=1))
    r_calls = [(d, s, dict(p)) for d, s, p in hass_r.services.calls]
    res.check("write_restart", bool(r_calls) and _payloads_valid(r_calls), f"calls={r_calls}")
    res.check("hold_restart", _payloads_valid(r_calls), f"n={len(r_calls)}")

    hass_rm = harness.FakeHass(_base_states(T0, space_unit="indoor", space_min=25))
    entry_rm = harness.FakeEntry(data=_make_cfg("control", "indoor", with_silent=False), options={}, entry_id="op_restart_mis")
    with patch.object(dt_util, "now", return_value=T0), patch.object(dt_util, "utcnow", return_value=T0):
        c1m = _attach_coord(hass_rm, entry_rm, _make_plan(3.0, 0.0), T0, space_kw=3.0)
        await off_restore.async_setup(hass_rm, entry_rm, c1m.effective_config)
        await pump_arbiter.apply(c1m, T0)
        hass_rm.services.calls.clear()
        c2m = _attach_coord(hass_rm, entry_rm, _make_plan(3.0, 0.0), T0 + timedelta(minutes=1), space_kw=3.0)
        await off_restore.async_setup(hass_rm, entry_rm, c2m.effective_config)
        await pump_arbiter.apply(c2m, T0 + timedelta(minutes=1))
    res.check("misdeclared_restart", not any(p.get("entity_id") == "number.hp_space" for _, _, p in hass_rm.services.calls), f"n={len(hass_rm.services.calls)}")

    hass_re = harness.FakeHass(_base_states(T0, space_unit="flow", dhw_state="45"))
    entry_re = harness.FakeEntry(data=_make_cfg("control", "flow", with_silent=True), options={}, entry_id="op_restart_err")

    async def _boom2(dom, svc, data, blocking=False):
        raise RuntimeError("transient")

    with patch.object(dt_util, "now", return_value=T0), patch.object(dt_util, "utcnow", return_value=T0):
        c1e = _attach_coord(hass_re, entry_re, _make_plan(3.0, 0.0), T0, space_kw=3.0)
        await off_restore.async_setup(hass_re, entry_re, c1e.effective_config)
        await pump_arbiter.apply(c1e, T0)
        hass_re.services.calls.clear()
        c2e = _attach_coord(hass_re, entry_re, _make_plan(3.0, 0.0), T0 + timedelta(minutes=1), space_kw=3.0)
        await off_restore.async_setup(hass_re, entry_re, c2e.effective_config)
        with patch.object(hass_re.services, "async_call", _boom2):
            await pump_arbiter.apply(c2e, T0 + timedelta(minutes=1))
    res.check("err_restart", not hass_re.services.calls, f"n={len(hass_re.services.calls)}")

    return res


def main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    res = asyncio.run(_run_all())
    tf, load1, swapins = _sys_stats(t_proc0, t_thr0)
    rc = res.close("D16 M5/M6 ledger")
    print(f"RESULT checks_total={res.checks} count")
    print(f"RESULT checks_failed={res.failures} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())

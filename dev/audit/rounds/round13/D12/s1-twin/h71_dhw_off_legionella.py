#!/usr/bin/env python3
"""Prove DHW-off plants leave legionella_cycle_active True and leak DHW state (D12-s1-71).

Metric: count of DHW-disabled plants (out of 1, default dhw_legionella_enabled=True)
where ThermalParameters.legionella_cycle_active is True, LegionellaGuard.due_in_hours()
is non-None, async_track_cycle() fails to close an active cycle, and coordinator._dhw_view()
publishes active DHW legionella / window / hold fields (count, exact).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1-twin/h71_dhw_off_legionella.py
Expected: baseline_leaked_signals=4, perturbed_leaked_signals=0 (exact)
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64, 4 vCPU, Python 3.14 (venv-ci)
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

import asyncio  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402
from unittest import mock  # noqa: E402

ROOT = Path(__file__).resolve().parents[6]
for _p in (str(ROOT / "tests" / "hastub"), str(ROOT / "tests"), str(ROOT / "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.disinfection import DisinfectionSwitch  # noqa: E402
from heatpump_optimizer.legionella import LegionellaGuard, RunningCycle  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

START = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)


def _measure(dhw_enabled: bool, *, patch_active: bool = False) -> dict[str, object]:
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(START)
    try:
        cfg = {
            "tibber_token": "x",
            "weather_entity": "weather.home",
            const.CONF_DHW_ENABLED: dhw_enabled,
            const.CONF_DHW_LEGIONELLA_ENABLED: True,
            const.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.disinfect",
            const.CONF_DHW_DISINFECTION_MODE: "control",
        }
        ctx = (
            mock.patch.object(
                ThermalParameters,
                "legionella_cycle_active",
                new_callable=mock.PropertyMock,
                return_value=False,
            )
            if patch_active
            else mock.patch.dict(os.environ, {}, clear=False)
        )
        with ctx:
            params = ThermalParameters.from_config(cfg)
            hass = FakeHass({"switch.disinfect": FakeState("on")})
            entry = FakeEntry(data=cfg)
            coord = HeatPumpOptimizerCoordinator(hass, entry)
            view = coord._dhw_view()

            sw = DisinfectionSwitch(
                cfg,
                hass.services.async_call,
                lambda eid: hass.states.get(eid).state if hass.states.get(eid) else None,
            )
            sw.memo = True
            sw.owned = ["switch.disinfect"]
            guard = LegionellaGuard(
                hass,
                "entry1",
                lambda: params,
                cfg,
                action=lambda: {"dhw_reason": "legionella"},
                disinfect=sw,
                dhw_blocked=lambda: False,
            )
            guard.last_cycle = START - timedelta(days=10)
            guard.cycle = RunningCycle(START - timedelta(minutes=30), shown=True)
            due = guard.due_in_hours()
            asyncio.run(guard.async_track_cycle(55.0))
            return {
                "dhw_enabled": params.dhw_enabled,
                "legionella_cycle_active": params.legionella_cycle_active,
                "due_in_hours": due,
                "boost_active_after": guard.boost_active,
                "view_leg_active": view.get("dhw_legionella_cycle_active"),
                "view_next_window_h": view.get("dhw_next_window_in_hours"),
                "view_hold_h": view.get("dhw_hold_hours"),
                "view_windows": view.get("dhw_windows"),
            }
    finally:
        dt_util.freeze(None)


def _leaked_count(m: dict[str, object]) -> int:
    if m["dhw_enabled"]:
        return 0
    return (
        int(bool(m["legionella_cycle_active"]))
        + int(m["due_in_hours"] is not None)
        + int(bool(m["boost_active_after"]))
        + int(bool(m["view_leg_active"]))
    )


def _telemetry(t0_cpu: float, t0_thr: float) -> None:
    cpu = time.process_time() - t0_cpu
    thr = time.thread_time() - t0_thr
    tf = cpu / thr if thr > 0 else 1.0
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = 0
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break
    except OSError:
        pass
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


def main() -> int:
    t0_cpu = time.process_time()
    t0_thr = time.thread_time()

    ctrl = _measure(True)
    base = _measure(False, patch_active=False)
    pert = _measure(False, patch_active=True)

    # Also measure sibling _dhw_view fields published when dhw_enabled=False
    view_non_null_when_off = (
        int(base["view_next_window_h"] is not None)
        + int(base["view_hold_h"] is not None)
        + int(bool(base["view_windows"]))
    )

    print(f"DETAIL null_control_dhw_on={ctrl}")
    print(f"DETAIL baseline_dhw_off={base}")
    print(f"DETAIL perturbed_dhw_off_patched={pert}")
    print(f"RESULT null_control_legionella_active={int(bool(ctrl['legionella_cycle_active']))} bool")
    print(f"RESULT baseline_leaked_signals={_leaked_count(base)} count")
    print(f"RESULT baseline_due_in_hours={base['due_in_hours']} h")
    print(f"RESULT baseline_view_extra_dhw_fields={view_non_null_when_off} count")
    print(f"RESULT baseline_view_next_window_h={base['view_next_window_h']} h")
    print(f"RESULT perturbed_leaked_signals={_leaked_count(pert)} count")
    _telemetry(t0_cpu, t0_thr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

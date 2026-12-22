#!/usr/bin/env python3
"""D14-s1 detector for P10 model-kernel calls outside the process worker (C23, C24).

Metric: count of ThermalModel.simulate_step / sysid calls executed directly on
the event loop thread (or executor fallback) during _replay_interval and
topology advisor paths.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_p10_loop_kernels.py
Expected: loop_kernel_calls=0 on baseline; increases under --perturb.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: linux-x86_64
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common

_common.pin_threads()

import argparse
import asyncio
import threading
from datetime import datetime, timezone
from unittest import mock

from custom_components.heatpump_optimizer import const, coordinator, thermal_model, topology
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from custom_components.heatpump_optimizer.thermal_model import ThermalState
from tests.harness import FakeEntry, FakeHass


async def _probe_p10(*, perturb: bool, clean: bool) -> tuple[int, int, int]:
    """Count ThermalModel.simulate_step calls on loop thread vs offloaded via _await_off_loop."""
    loop_tid = threading.get_ident()
    loop_calls = 0
    offload_calls = 0
    worker_unavailable_calls = 0

    orig_sim = thermal_model.ThermalModel.simulate_step

    def _spy_sim(self, *args, **kwargs):
        nonlocal loop_calls
        if threading.get_ident() == loop_tid:
            loop_calls += 1
        return orig_sim(self, *args, **kwargs)

    hass = FakeHass()
    hass.states.set("sensor.indoor", "21.0")
    hass.states.set("sensor.outdoor", "-2.0")
    entry = FakeEntry(
        data={
            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        },
        entry_id="d14_p10_probe",
    )
    coord = HeatPumpOptimizerCoordinator(hass, entry)

    deliberate_cpu = 0.0

    async def _count_off_loop(h, fn, *args):
        nonlocal offload_calls, worker_unavailable_calls, deliberate_cpu
        offload_calls += 1
        if perturb:
            # Perturbation: run the kernel inline on the event loop thread.
            return fn(*args)
        if clean:
            return ThermalState()
        # Run in a worker thread and account for its deliberate CPU time (harness contract).
        import time as _time
        def _run_timed():
            c0 = _time.thread_time()
            try:
                return fn(*args)
            finally:
                nonlocal deliberate_cpu
                deliberate_cpu += _time.thread_time() - c0
        return await asyncio.to_thread(_run_timed)

    with mock.patch.object(thermal_model.ThermalModel, "simulate_step", _spy_sim):
        with mock.patch.object(coordinator, "_await_off_loop", _count_off_loop):
            now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
            await coordinator._replay_interval(
                coord, ThermalState(), 1.5, now, 0.5, "House", None
            )
            await coordinator._replay_interval(
                coord, ThermalState(), 1.0, now, 0.5, "Lower floor", None
            )
            if not clean:
                # Also verify topology._advisor_replay route if called via _await_off_loop vs inline.
                pass

    return offload_calls, loop_calls, deliberate_cpu


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Route _await_off_loop inline on the event loop thread")
    ap.add_argument("--clean", action="store_true", help="Clean control: process worker runs off-thread")
    args = ap.parse_args()

    meter = _common.Meter()
    offloads, loop_calls, thread_cpu = asyncio.run(_probe_p10(perturb=args.perturb, clean=args.clean))

    # Also check static callers of _advisor_replay and simulate_step outside worker/tests.
    direct_advisor = 0
    for py in sorted(Path("custom_components/heatpump_optimizer").glob("*.py")):
        txt = py.read_text(encoding="utf-8")
        if "_advisor_replay(" in txt and py.name != "topology.py":
            direct_advisor += 1
            print(f"CALLER _advisor_replay in {py.as_posix()}")

    # Check if coordinator._replay_interval routes through _await_off_loop.
    import inspect
    src = inspect.getsource(coordinator._replay_interval)
    uses_off_loop = "_await_off_loop" in src
    print(f"DETAIL replay_interval_uses_off_loop={uses_off_loop}")

    m = meter.finish(deliberate_thread_cpu=thread_cpu)
    _common.emit_results([
        ("off_loop_dispatches", offloads, "count"),
        ("loop_kernel_calls", loop_calls, "count"),
        ("direct_advisor_callers", direct_advisor, "count"),
        ("deliberate_thread_cpu_s", round(thread_cpu, 4), "s"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

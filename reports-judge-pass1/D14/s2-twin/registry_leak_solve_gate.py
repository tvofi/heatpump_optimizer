#!/usr/bin/env python3
"""Measure torn-down coordinators retained by solve_gate._GATES after async_shutdown.

Metric: count of 5 HeatPumpOptimizerCoordinator instances still alive after
_solve_tail sets solve_gate.extras, async_shutdown runs, references drop, and gc.collect runs.
Command:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2-twin/registry_leak_solve_gate.py [--null | --perturb]
Expected:  torn_alive=5 of 5 at 9b111749ab; --null -> 0; --perturb -> 0 (to_zero).
Baseline:  9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux x86_64 4 vCPU.
Hooked:    custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._solve_tail and async_shutdown, solve_gate._GATES.
"""
from __future__ import annotations

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import gc
import sys
import tempfile
import time
import weakref
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "custom_components"))
sys.path.insert(0, str(ROOT / "tests"))

from harness import FakeEntry, FakeHass  # noqa: E402
from heatpump_optimizer import coordinator as coord_mod  # noqa: E402
from heatpump_optimizer import solve_gate  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

N = 5


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


async def _run_one(i: int, *, clear_in_shutdown: bool, run_publish_solved: bool) -> weakref.ReferenceType:
    hass = FakeHass({})
    entry = FakeEntry(data={}, entry_id=f"r13_leak_{i}")
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    ref = weakref.ref(coord)
    rec = SimpleNamespace(config=coord._ctx._opt_config)

    async def _noop(*_a, **_kw):
        return None

    with patch.object(coord_mod, "_schedule_next_cycle", lambda _c: None), \
         patch.object(coord, "_adopt_system_identification", lambda: None), \
         patch.object(coord, "_record_quiet_comfort_period", _noop):
        await coord._solve_tail(rec)

    if run_publish_solved:
        await solve_gate.async_publish_solved(
            solve_gate.gate_for(coord), None, coord._mode, True, lambda: {}, _noop,
            lambda fn, _msg: fn(),
        )

    await coord.async_shutdown()
    if clear_in_shutdown:
        g = solve_gate.peek(coord)
        if g is not None:
            g.extras = ()
            g.unplanned = None
    del rec, coord, entry, hass
    return ref


async def _exercise(mode: str) -> tuple[int, int]:
    solve_gate._GATES.clear()
    refs = []
    for i in range(N):
        refs.append(await _run_one(
            i,
            clear_in_shutdown=(mode == "perturb"),
            run_publish_solved=(mode == "null"),
        ))
    gc.collect()
    gc.collect()
    alive = sum(1 for r in refs if r() is not None)
    gates_left = len(solve_gate._GATES)
    solve_gate._GATES.clear()
    return alive, gates_left


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    sw0 = _swapins()

    mode = "perturb" if "--perturb" in argv else "null" if "--null" in argv else "baseline"
    with tempfile.TemporaryDirectory(prefix="hpo-d14-leak-") as tmp:
        os.environ["HPO_PLANDATA"] = tmp
        alive, gates_left = asyncio.run(_exercise(mode))

    print(f"RESULT mode={mode} flag")
    print(f"RESULT torn_alive={alive} count")
    print(f"RESULT gates_remaining={gates_left} count")
    print(f"RESULT total_coordinators={N} count")

    pc = time.process_time() - t0
    tc = time.thread_time() - th0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

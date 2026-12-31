"""D1.M4 harness: room_record._refresh passes live mutable History across the executor boundary.

Metric: race_failures = count of exceptions or stale-key cache commits under concurrent History mutation during executor execution (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1-twin/m4_room_history_race.py
Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894): race_failures=2 (exact); perturbed (HPO_PERTURB=1): race_failures=0 (exact).
Machine: Linux 6.18.65 x86_64, 4 vCPU, Python 3.14.7.
Perturbation key: delivered exception or rec.cached mismatch vs live rec.history.
"""
from __future__ import annotations

import os

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import asyncio
import contextlib
import copy
import resource
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from harness import FakeHass
from heatpump_optimizer import room_history, room_record, zone_learning
from heatpump_optimizer.rooms import RoomReading


class _RealLoopHass(FakeHass):
    def __init__(self) -> None:
        super().__init__()
        self._pool = ThreadPoolExecutor(max_workers=2)
        self.worker_cpu = 0.0

    def _run_counted(self, func, *args):
        t0 = time.thread_time()
        try:
            return func(*args)
        finally:
            self.worker_cpu += time.thread_time() - t0

    async def async_add_executor_job(self, func, *args):
        return await asyncio.get_running_loop().run_in_executor(self._pool, self._run_counted, func, *args)

    def shutdown_pool(self) -> None:
        self._pool.shutdown(wait=True)


def _make_history(base_min: int, rows: int = room_history.HISTORY_LENGTH) -> room_history.History:
    hist = room_history.History()
    hist.rooms["sensor.r1"] = {"t": [], "target": [], "call": []}
    for i in range(rows):
        hist.times.append(base_min + i * 30)
        hist.rooms["sensor.r1"]["t"].append(2100)
        hist.rooms["sensor.r1"]["target"].append(2100)
        hist.rooms["sensor.r1"]["call"].append(5000 if i % 2 == 0 else 0)
        for field_name in room_history.HOUSE_FIELDS:
            hist.house[field_name].append(500)
    return hist


def _snapshot_refresh_factory(orig_refresh):
    async def _snapshot_refresh(rec, run_report):
        key = (len(rec.history.times), rec.history.times[-1] if rec.history.times else 0)
        if rec.cached is None or rec.cached[0] != key:
            snap = copy.deepcopy(rec.history)
            rec.cached = (key, await run_report(snap))

    return _snapshot_refresh


async def _case_drop_ahead_crash(hass: _RealLoopHass, base_min: int) -> tuple[int, str]:
    hist = _make_history(base_min)
    rec = room_record._Record(hass=hass, store=None, history=hist, loaded=True)
    entered = threading.Event()
    proceed = threading.Event()
    orig_step = room_history._step_pairs

    def _slow_step(h, col):
        entered.set()
        proceed.wait(timeout=2.0)
        return orig_step(h, col)

    async def _run_report(h):
        return await hass.async_add_executor_job(zone_learning.group_identifiability_report, h, ())

    with mock.patch.object(room_history, "_step_pairs", _slow_step):
        task = asyncio.create_task(room_record._refresh(rec, _run_report))
        while not entered.is_set():
            await asyncio.sleep(0.001)
        room_history.drop_ahead(hist, base_min + 10 * 30)
        proceed.set()
        try:
            await task
        except Exception as err:
            return 1, f"{type(err).__name__}: {err}"
    return 0, "ok"


async def _case_note_stale_key(hass: _RealLoopHass, base_min: int) -> tuple[int, str]:
    hist = _make_history(base_min, rows=200)
    readings0 = [RoomReading("sensor.r1", 21.0, 21.0, True)]
    house0 = room_history.House(5.0, 35.0, 1.5, True)
    period, _ = room_history.note(hist, None, base_min + 200 * 30, readings0, house0)
    rec = room_record._Record(hass=hass, store=None, history=hist, period=period, loaded=True)
    entered = threading.Event()
    proceed = threading.Event()
    orig_report = zone_learning.group_identifiability_report

    def _slow_report(h, groups):
        entered.set()
        proceed.wait(timeout=2.0)
        return orig_report(h, groups)

    async def _run_report(h):
        return await hass.async_add_executor_job(_slow_report, h, ())

    task = asyncio.create_task(room_record._refresh(rec, _run_report))
    while not entered.is_set():
        await asyncio.sleep(0.001)
    # Close period on the loop while executor computes over the live History object:
    # mutates history.times, rooms, and house in place after key was captured.
    readings = [RoomReading("sensor.r1", 21.5, 21.0, True)]
    house = room_history.House(5.0, 35.0, 1.5, True)
    room_history.note(hist, period, base_min + 201 * 30, readings, house)
    proceed.set()
    try:
        await task
    except Exception as err:
        return 1, f"{type(err).__name__}: {err}"
    if rec.cached is not None:
        cached_key, payload = rec.cached
        pairs = payload["rooms"]["sensor.r1"]["pairs"]
        # Key recorded length 200 (199 pairs), but live mutation grew history to 201 (200 pairs).
        if cached_key[0] == 200 and pairs != 199:
            return 1, f"stale_key={cached_key} pairs={pairs}"
    return 0, "ok"


async def _run() -> None:
    now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
    base_min = (int(now.timestamp()) // 60) // 30 * 30
    perturb = os.environ.get("HPO_PERTURB") == "1"
    hass = _RealLoopHass()
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    sw0 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    try:
        ctx = mock.patch.object(
            room_record, "_refresh", _snapshot_refresh_factory(room_record._refresh)
        ) if perturb else contextlib.nullcontext()
        with ctx:
            f1, d1 = await _case_drop_ahead_crash(hass, base_min)
            f2, d2 = await _case_note_stale_key(hass, base_min)
        # Null control: no mutation during await.
        hist_ctrl = _make_history(base_min, rows=200)
        rec_ctrl = room_record._Record(hass=hass, store=None, history=hist_ctrl, loaded=True)
        async def _ctrl_report(h):
            return await hass.async_add_executor_job(zone_learning.group_identifiability_report, h, ())
        await room_record._refresh(rec_ctrl, _ctrl_report)
        ctrl_pairs = rec_ctrl.cached[1]["rooms"]["sensor.r1"]["pairs"]
        print(f"RESULT drop_ahead_race_failure={f1} count")
        print(f"RESULT drop_ahead_detail={d1.replace(' ', '_')} text")
        print(f"RESULT note_stale_key_failure={f2} count")
        print(f"RESULT note_detail={d2.replace(' ', '_')} text")
        print(f"RESULT race_failures={f1 + f2} count")
        print(f"RESULT null_control_pairs={ctrl_pairs} count")
    finally:
        hass.shutdown_pool()
    dp = time.process_time() - t0_proc
    dt = max(time.thread_time() - t0_thr, 1e-9)
    worker_cpu = hass.worker_cpu
    sw1 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    load1 = os.getloadavg()[0]
    print(f"RESULT deliberate_thread_cpu={worker_cpu:.4f} s")
    print(f"RESULT thread_factor={(dp - worker_cpu) / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={sw1 - sw0} count")


if __name__ == "__main__":
    asyncio.run(_run())

"""D1.M1 harness: post-unload / failed-setup retention and late-callback defects.

Metric: m1_defects = count of lifecycle leak / post-release spawn defects observed on real asyncio loop + ThreadPoolExecutor (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1-twin/m1_leaks_and_races.py
Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894): m1_defects=4 (exact); perturbed (HPO_PERTURB=1): m1_defects=0 (exact).
Machine: Linux 6.18.65 x86_64, 4 vCPU, Python 3.14.7.
Perturbation key: live coordinator weakref, _LEFT done-task count, early_cutoff wiring/on_unload registration, fault_log post-release spawn count, legionella post-unload follow/refresh count.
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
import gc
import resource
import sys
import time
import weakref
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers import event as ha_event, storage as ha_storage
from homeassistant.util import dt as dt_util
from harness import FakeEntry, FakeHass, FakeState, _LC_DATA, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integration
from heatpump_optimizer import (
    coordinator as coord_mod,
    debugger,
    early_cutoff,
    entry_tasks,
    fault_log,
    legionella,
    pump_arbiter,
    setup_history,
)


class _RealLoopHass(FakeHass):
    def __init__(self, states: dict | None = None) -> None:
        super().__init__(states)
        self._pool = ThreadPoolExecutor(max_workers=2)
        self.created_tasks: set[asyncio.Task] = set()
        self.state_listeners: list = []
        self.timers: list = []
        self.intervals: list = []
        self.worker_cpu = 0.0
        self.is_running = True

    def _run_counted(self, func, *args):
        t0 = time.thread_time()
        try:
            return func(*args)
        finally:
            self.worker_cpu += time.thread_time() - t0

    def async_create_task(self, coro, name=None, eager_start=True):
        task = asyncio.get_running_loop().create_task(coro, name=name)
        self.created_tasks.add(task)
        task.add_done_callback(self.created_tasks.discard)
        return task

    def async_create_background_task(self, coro, name=None, eager_start=True):
        return self.async_create_task(coro, name=name, eager_start=eager_start)

    async def async_add_executor_job(self, func, *args):
        return await asyncio.get_running_loop().run_in_executor(self._pool, self._run_counted, func, *args)

    async def async_add_import_executor_job(self, func, *args):
        self.import_jobs.append(func)
        return await asyncio.get_running_loop().run_in_executor(self._pool, self._run_counted, func, *args)

    async def close(self) -> None:
        pending = [t for t in list(self.created_tasks) if not t.done() and t is not asyncio.current_task()]
        for t in pending:
            t.cancel()
        if pending:
            await asyncio.gather(*pending, return_exceptions=True)
        self._pool.shutdown(wait=True)


def _cfg() -> dict:
    return {
        **_LC_DATA,
        "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor",
        "dhw_enabled": True,
        "dhw_temp_entity": "sensor.dhw_temp",
        "heat_pump_switch_entity": "switch.hp",
        "heat_pump_fault_entity": "binary_sensor.fault",
        "legionella_cycle_active": True,
    }


def _states(now: datetime) -> dict:
    raw_today = [
        {
            "start": (now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=h)).isoformat(),
            "value": 0.5 + 0.1 * (h % 4),
        }
        for h in range(48)
    ]
    return {
        "sensor.prices": FakeState("0.5", last_updated=now, attributes={"raw_today": raw_today}),
        "weather.home": FakeState(
            "5.0",
            last_updated=now,
            attributes={
                "temperature": 5.0,
                "wind_speed": 2.0,
                "humidity": 60,
                "forecast": [
                    {
                        "datetime": (now + timedelta(hours=h)).isoformat(),
                        "temperature": 5.0,
                        "wind_speed": 2.0,
                    }
                    for h in range(48)
                ],
            },
        ),
        "sensor.indoor": FakeState("21.0", last_updated=now, unit="°C"),
        "sensor.outdoor": FakeState("5.0", last_updated=now, unit="°C"),
        "sensor.dhw_temp": FakeState("50.0", last_updated=now, unit="°C"),
        "switch.hp": FakeState("on", last_updated=now),
        "binary_sensor.fault": FakeState("off", last_updated=now),
    }


def _patch_intervals(hass: _RealLoopHass):
    def _track(h, action, interval):
        rec = [interval, action]
        h.intervals.append(rec)

        def _unsub():
            if rec in h.intervals:
                h.intervals.remove(rec)

        return _unsub

    return [
        mock.patch.object(ha_event, "async_track_time_interval", _track),
        mock.patch.object(debugger, "async_track_time_interval", _track),
        mock.patch.object(legionella, "async_track_time_interval", _track),
        mock.patch.object(pump_arbiter, "async_track_time_interval", _track),
        mock.patch.object(setup_history, "async_track_time_interval", _track),
    ]


async def _do_auth_fail(hass: _RealLoopHass, entry: FakeEntry) -> weakref.ReferenceType:
    holder: list[weakref.ReferenceType] = []
    orig_init = coord_mod.HeatPumpOptimizerCoordinator.__init__

    def _cap(self, *a, **k):
        orig_init(self, *a, **k)
        holder.append(weakref.ref(self))

    with mock.patch.object(coord_mod.HeatPumpOptimizerCoordinator, "__init__", _cap), \
         mock.patch.object(
             coord_mod.HeatPumpOptimizerCoordinator,
             "async_config_entry_first_refresh",
             side_effect=ConfigEntryAuthFailed("bad token"),
         ):
        try:
            await ha_setup_entry(integration, hass, entry)
        except ConfigEntryAuthFailed:
            pass
    return holder[0]


async def _case_end_soon_leak(hass: _RealLoopHass, perturb: bool) -> tuple[int, int]:
    entry = FakeEntry(data=_cfg(), entry_id="m1_auth_fail")
    orig_end_soon = entry_tasks.EntryTasks.end_soon

    def _pruning_end_soon(self, landed, refresh=None):
        orig_end_soon(self, landed, refresh)
        bucket = entry_tasks._LEFT.get(self._entry)
        if bucket is not None:
            for task in list(bucket):
                def _drop(t, b=bucket, e=self._entry):
                    b.discard(t)
                    if not b and entry_tasks._LEFT.get(e) is b:
                        entry_tasks._LEFT.pop(e, None)
                if task.done():
                    _drop(task)
                else:
                    task.add_done_callback(_drop)

    ctx = mock.patch.object(entry_tasks.EntryTasks, "end_soon", _pruning_end_soon) if perturb else contextlib.nullcontext()
    with ctx:
        ref = await _do_auth_fail(hass, entry)
        await asyncio.sleep(0.05)
    gc.collect()
    left_done = sum(1 for t in entry_tasks._LEFT.get(entry, set()) if t.done())
    alive = int(ref() is not None)
    # Clean up _LEFT so harness exit is tidy
    entry_tasks._LEFT.pop(entry, None)
    return alive, left_done


async def _case_early_cutoff_released(hass: _RealLoopHass, now: datetime, perturb: bool) -> tuple[int, int]:
    entry = FakeEntry(data=_cfg(), entry_id="m1_ec")
    ec_state = early_cutoff.CutoffState()
    unloads: list = []

    class _Inp:
        def __init__(self) -> None:
            self.hass = hass
            self.entry_released = True
            self.config = _cfg()
            self.params = coord_mod.ThermalParameters()

    orig_arm = early_cutoff.arm

    async def _guarded_arm(held, inputs, boosts, on_unload, now=None, **kw):
        if inputs().entry_released:
            early_cutoff.detach(held)
            return
        return await orig_arm(held, inputs, boosts, on_unload, now=now, **kw)

    ctx = mock.patch.object(early_cutoff, "arm", _guarded_arm) if perturb else contextlib.nullcontext()
    with ctx:
        await early_cutoff.arm(ec_state, _Inp, None, unloads.append, now=now, entry=entry, spawn=lambda c: None)
    return int(ec_state.wiring is not None), len(unloads)


async def _case_fault_log_due_after_release(hass: _RealLoopHass, now: datetime, perturb: bool) -> int:
    entry = FakeEntry(data=_cfg(), entry_id="m1_fl")
    spawns: list[int] = []
    orig_req = fault_log._request_save

    def _guarded_req(rec):
        if rec.closed or rec.timer is not None:
            return
        wait = 0.0 if rec.saved_at is None else rec.saved_at + fault_log.SAVE_MIN_S - time.monotonic()
        if wait <= 0:
            rec.spawn(fault_log._save(rec))
            return

        def _due(_now):
            rec.timer = None
            if not rec.closed:
                rec.spawn(fault_log._save(rec))

        _due._hass_callback = True  # type: ignore[attr-defined]
        rec.timer = ha_event.async_call_later(rec.hass, wait, _due)

    ctx = mock.patch.object(fault_log, "_request_save", _guarded_req) if perturb else contextlib.nullcontext()
    with ctx:
        await fault_log.async_setup(
            hass,
            entry,
            coord_mod.EntryConfig.from_mapping(_cfg()),
            lambda coro: (spawns.append(1), coro.close(), None)[2],
        )
        rec = fault_log._RECORDS.get(entry)
        assert rec is not None
        rec.saved_at = time.monotonic()
        fault_log._request_save(rec)
        due_cbs = [cb for _d, cb in list(hass.timers) if getattr(cb, "__qualname__", "").endswith("_due")]
        fault_log._release(rec)
        before = len(spawns)
        for cb in due_cbs:
            cb(now)
        delta = len(spawns) - before
    await fault_log.async_close(entry)
    return int(delta > 0)


async def _case_legionella_tick_after_unload(hass: _RealLoopHass, now: datetime, perturb: bool) -> int:
    entry = FakeEntry(data=_cfg(), entry_id="m1_leg")
    await ha_setup_entry(integration, hass, entry)
    c = entry.runtime_data
    entered = asyncio.Event()
    proceed = asyncio.Event()
    holding_state = [True]
    post_unload_calls: list[str] = []

    async def _slow_sample():
        entered.set()
        await proceed.wait()
        holding_state[0] = False
        c._legionella.boost_active = True

    async def _spy_follow():
        if c._entry_released:
            post_unload_calls.append("follow")

    async def _spy_refresh():
        if c._entry_released:
            post_unload_calls.append("refresh")

    e2 = FakeEntry(data=_cfg(), entry_id="m1_leg2")
    local_intervals: list = []

    def _local_track(_h, action, interval):
        rec = [interval, action]
        local_intervals.append(rec)
        return lambda: local_intervals.remove(rec) if rec in local_intervals else None

    with mock.patch.object(legionella, "async_track_time_interval", _local_track):
        legionella.watch_tank(hass, e2, c._legionella, lambda: pump_arbiter.state_for(c).tail_lock, _spy_refresh)
    tick = local_intervals[0][1]
    cancelled = [False]
    if perturb:
        orig_tick = tick
        async def _guarded_tick(ts):
            await orig_tick(ts)
        # Simulate cancelling in-flight tick on unload.
        async def _slow_sample_guarded():
            entered.set()
            await proceed.wait()
            if cancelled[0]:
                raise asyncio.CancelledError
            holding_state[0] = False
            c._legionella.boost_active = True
        sample_fn = _slow_sample_guarded
    else:
        sample_fn = _slow_sample

    with mock.patch.object(type(c._legionella), "holding", new_callable=mock.PropertyMock, side_effect=lambda: holding_state[0]), \
         mock.patch.object(c._legionella, "async_sample", mock.AsyncMock()):
        await tick(now)
    with mock.patch.object(type(c._legionella), "holding", new_callable=mock.PropertyMock, side_effect=lambda: holding_state[0]), \
         mock.patch.object(c._legionella, "async_sample", sample_fn), \
         mock.patch.object(c._legionella.follower, "async_follow", _spy_follow):
        task = asyncio.create_task(tick(now))
        await entered.wait()
        c._entry_released = True
        cancelled[0] = True
        while e2._on_unload:
            e2._on_unload.pop()()
        proceed.set()
        try:
            await task
        except asyncio.CancelledError:
            pass
    await ha_unload_entry(integration, hass, entry)
    return int(bool(post_unload_calls))


async def _run() -> None:
    ha_storage._DISK.clear()
    ha_storage._VERSIONS.clear()
    now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
    perturb = os.environ.get("HPO_PERTURB") == "1"
    dt_util.freeze(now)
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    sw0 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    hass = _RealLoopHass(_states(now))
    patches = _patch_intervals(hass)
    for p in patches:
        p.start()
    try:
        alive, left_done = await _case_end_soon_leak(hass, perturb)
        ec_wire, ec_unload = await _case_early_cutoff_released(hass, now, perturb)
        fl_spawn = await _case_fault_log_due_after_release(hass, now, perturb)
        leg_post = await _case_legionella_tick_after_unload(hass, now, perturb)
        defects = alive + int(ec_wire > 0 or ec_unload > 0) + fl_spawn + leg_post
        print(f"RESULT failed_setup_coord_alive={alive} count")
        print(f"RESULT left_done_tasks_retained={left_done} count")
        print(f"RESULT early_cutoff_released_wiring_leaked={ec_wire} count")
        print(f"RESULT early_cutoff_released_on_unload={ec_unload} count")
        print(f"RESULT fault_log_due_after_release_spawns={fl_spawn} count")
        print(f"RESULT legionella_post_unload_action={leg_post} count")
        print(f"RESULT m1_defects={defects} count")
    finally:
        await hass.close()
        for p in reversed(patches):
            p.stop()
        dt_util.freeze(None)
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

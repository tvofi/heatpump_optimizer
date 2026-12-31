"""D1.M1 real-loop lifecycle harness over all 71 lines of enumerate.py d1-lifecycle.

Metric: lifecycle_defects = count of leaks, dangling registrations, escaping exceptions, or lost overrides across real-loop setup -> first refresh -> reload mid-solve -> unload mid-solve -> setup again -> remove (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1-twin/m1_real_loop_lifecycle.py
Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894): reports exact counts per lifecycle check and gc.get_referrers/tasks/listeners/timers/intervals/futures.
Machine: Linux 6.18.65 x86_64, 4 vCPU, Python 3.14.7.
Perturbation key: live references to torn-down coordinator, active listeners/timers/intervals/tasks, process_worker PIDs, and restored away override state.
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
import gc
import resource
import sys
import threading
import time
import weakref
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import callback
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import event as ha_event, storage as ha_storage
from homeassistant.util import dt as dt_util
from harness import (
    FakeEntry,
    FakeHass,
    FakeState,
    _LC_DATA,
    ha_setup_entry,
    ha_stop,
    ha_unload_entry,
)
import heatpump_optimizer as integration
from heatpump_optimizer import (
    away,
    boost,
    circulation,
    coordinator as coord_mod,
    debugger,
    early_cutoff,
    fault_log,
    frontend,
    legionella,
    notifier,
    off_restore,
    pump_arbiter,
    room_record,
    running_signal,
    scenario_offer,
    setup_history,
    setup_page,
)


def _install_interval_tracker(hass: FakeHass):
    """Patch async_track_time_interval so intervals are recorded and unsub really removes them."""
    hass.intervals = []  # type: ignore[attr-defined]

    def _track(h, action, interval):
        rec = [interval, action]
        h.intervals.append(rec)

        def _unsub():
            if rec in h.intervals:
                h.intervals.remove(rec)

        return _unsub

    patches = [
        mock.patch.object(ha_event, "async_track_time_interval", _track),
        mock.patch.object(debugger, "async_track_time_interval", _track),
        mock.patch.object(legionella, "async_track_time_interval", _track),
        mock.patch.object(pump_arbiter, "async_track_time_interval", _track),
        mock.patch.object(setup_history, "async_track_time_interval", _track),
    ]
    return patches


class RealLoopHass(FakeHass):
    """FakeHass subclass running executor jobs in ThreadPoolExecutor and scheduling real asyncio tasks."""

    def __init__(self, states: dict | None = None) -> None:
        super().__init__(states)
        self._pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="hpo_exec")
        self.created_tasks: set[asyncio.Task] = set()
        self.executor_futures: set[asyncio.Future] = set()
        self.state_listeners: list = []
        self.timers: list = []
        self.intervals: list = []
        self.worker_cpu = 0.0
        self.is_running = True
        self._unhandled_errors: list[BaseException] = []

    def _run_counted(self, func, *args):
        t0 = time.thread_time()
        try:
            return func(*args)
        finally:
            self.worker_cpu += time.thread_time() - t0

    def async_create_task(self, coro, name=None, eager_start=True):
        loop = asyncio.get_running_loop()
        task = loop.create_task(coro, name=name)
        self.created_tasks.add(task)
        task.add_done_callback(self.created_tasks.discard)
        return task

    def async_create_background_task(self, coro, name=None, eager_start=True):
        return self.async_create_task(coro, name=name, eager_start=eager_start)

    async def async_add_executor_job(self, func, *args):
        loop = asyncio.get_running_loop()
        fut = loop.run_in_executor(self._pool, self._run_counted, func, *args)
        self.executor_futures.add(fut)
        fut.add_done_callback(self.executor_futures.discard)
        return await fut

    async def async_add_import_executor_job(self, func, *args):
        self.import_jobs.append(func)
        loop = asyncio.get_running_loop()
        fut = loop.run_in_executor(self._pool, self._run_counted, func, *args)
        self.executor_futures.add(fut)
        fut.add_done_callback(self.executor_futures.discard)
        return await fut

    def snapshot_refs(self, coord_ref: weakref.ReferenceType) -> dict[str, int]:
        gc.collect()
        alive = coord_ref()
        live_tasks = [
            t
            for t in asyncio.all_tasks()
            if not t.done() and t is not asyncio.current_task()
        ]
        pending_futs = [f for f in self.executor_futures if not f.done()]
        referrers = []
        if alive is not None:
            for r in gc.get_referrers(alive):
                # Ignore local stack frames of this helper or gc list itself
                if isinstance(r, (list, dict)) and r is locals():
                    continue
                if type(r).__name__ == "frame":
                    continue
                referrers.append(f"{type(r).__name__}:{str(r)[:80]}")
        return {
            "coord_alive": int(alive is not None),
            "referrer_count": len(referrers),
            "state_listeners": len(self.state_listeners),
            "timers": len(self.timers),
            "intervals": len(self.intervals),
            "bus_listeners": len(self.bus.listeners),
            "shutdown_jobs": len(self.shutdown_jobs),
            "live_tasks": len(live_tasks),
            "pending_futures": len(pending_futs),
            "referrers_sample": ";".join(referrers[:6]),  # type: ignore[dict-item]
        }

    async def wait_bg_idle(self, timeout: float = 2.0) -> int:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            pending = [
                t
                for t in self.created_tasks
                if not t.done() and t is not asyncio.current_task()
            ]
            if not pending:
                return 0
            await asyncio.wait(pending, timeout=0.05)
        return sum(1 for t in self.created_tasks if not t.done())

    async def cancel_all_and_close(self) -> None:
        pending = [
            t
            for t in asyncio.all_tasks()
            if not t.done() and t is not asyncio.current_task()
        ]
        for t in pending:
            t.cancel()
        if pending:
            await asyncio.gather(*pending, return_exceptions=True)
        self._pool.shutdown(wait=True)


def _full_config() -> dict:
    return {
        **_LC_DATA,
        "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor",
        "dhw_enabled": True,
        "dhw_temp_entity": "sensor.dhw_temp",
        "dhw_setpoint_entity": "number.dhw_sp",
        "heat_pump_power_entity": "sensor.hp_power",
        "heat_pump_switch_entity": "switch.hp",
        "heat_pump_dhw_booster_entity": "switch.booster",
        "heat_pump_defrost_entity": "binary_sensor.defrost",
        "heat_pump_fault_entity": "binary_sensor.fault",
        "space_circulation_pump_entity": "switch.circ_pump",
        "space_setpoint_entity": "number.space_sp",
        "away_presence_entity": "person.home",
        "holiday_calendar_entity": "calendar.holidays",
        "room_temperature_entities": ["sensor.room1"],
        "peak_guard_enabled": True,
        "legionella_cycle_active": True,
    }


def _seed_states(now: datetime) -> dict:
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
        "number.dhw_sp": FakeState("50.0", last_updated=now, unit="°C"),
        "number.space_sp": FakeState("21.0", last_updated=now, unit="°C"),
        "sensor.hp_power": FakeState("1.5", last_updated=now, unit="kW"),
        "switch.hp": FakeState("on", last_updated=now),
        "switch.booster": FakeState("off", last_updated=now),
        "switch.circ_pump": FakeState("on", last_updated=now),
        "binary_sensor.defrost": FakeState("off", last_updated=now),
        "binary_sensor.fault": FakeState("off", last_updated=now),
        "person.home": FakeState("home", last_updated=now),
        "calendar.holidays": FakeState("off", last_updated=now),
        "sensor.room1": FakeState("21.0", last_updated=now, unit="°C"),
    }


def _make_entry(entry_id: str) -> FakeEntry:
    e = FakeEntry(data=_full_config(), options={"debug_collect_enabled": True}, entry_id=entry_id)
    e.version = 1
    e.minor_version = 1
    return e


async def _run_lifecycle() -> None:
    ha_storage._DISK.clear()
    ha_storage._VERSIONS.clear()
    ha_storage.SAVE_COUNTS.clear()
    now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
    dt_util.freeze(now)
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    sw0 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    hass = RealLoopHass(_seed_states(now))
    patches = _install_interval_tracker(hass)
    for p in patches:
        p.start()

    escaped_errors: list[str] = []
    # Also track process_worker handle before/after unload.
    try:
        # 1. async_migrate_entry (v1.1 -> current)
        entry = _make_entry("lc_main")
        mig_ok = await integration.async_migrate_entry(hass, entry)
        print(f"RESULT migrate_ok={int(mig_ok)} count")

        # 2. Setup -> first refresh (light) -> wait for first solve to start
        solve_started = asyncio.Event()
        solve_gate_release = asyncio.Event()
        orig_opt = coord_mod._await_optimize
        solve_calls = 0

        async def _blocking_opt(h, opt, inp):
            nonlocal solve_calls
            solve_calls += 1
            if solve_calls in (1, 2):
                solve_started.set()
                await solve_gate_release.wait()
            return await orig_opt(h, opt, inp)

        with mock.patch.object(coord_mod, "_await_optimize", _blocking_opt):
            ok1 = await ha_setup_entry(integration, hass, entry)
            c1 = entry.runtime_data
            c1_ref = weakref.ref(c1)
            # Trigger room_record, early_cutoff, pump_arbiter supply tick, and persist away override
            await c1._async_read_inputs()
            await c1.async_set_away(active=True, return_time=now + timedelta(hours=6), refresh=False)
            override_before = (c1._away_state.override_active, c1._away_state.override_return_iso)
            # Wait for first solve task to enter _await_optimize
            try:
                await asyncio.wait_for(solve_started.wait(), timeout=5.0)
            except TimeoutError:
                # Explicitly kick refresh if debouncer delayed it
                t_kick = hass.async_create_task(c1.async_refresh(), name="kick_solve1")
                await asyncio.wait_for(solve_started.wait(), timeout=5.0)
            # 3. RELOAD MID-SOLVE
            # Simulate options update changing entry -> triggers async_reload (unload + setup)
            await ha_unload_entry(integration, hass, entry)
            del c1
            await asyncio.sleep(0.05)
            snap_after_reload_unload = hass.snapshot_refs(c1_ref)

            # Setup instance 2 (completes reload) and verify stored override restored & resolved
            solve_started.clear()
            solve_gate_release.clear()
            ok2 = await ha_setup_entry(integration, hass, entry)
            c2 = entry.runtime_data
            c2_ref = weakref.ref(c2)
            # Wait for session restore and resolve away
            await boost.session_restored(c2)
            await c2._resolve_away()
            override_after_restore = (c2._away_state.override_active, c2._away_state.override_return_iso)
            override_preserved = int(
                override_after_restore[0] is True and override_after_restore[1] == override_before[1]
            )
            # Let c2's first solve enter _await_optimize, then UNLOAD MID-SOLVE
            try:
                await asyncio.wait_for(solve_started.wait(), timeout=5.0)
            except TimeoutError:
                hass.async_create_task(c2.async_refresh(), name="kick_solve2")
                await asyncio.wait_for(solve_started.wait(), timeout=5.0)
            await ha_unload_entry(integration, hass, entry)
            del c2
            await asyncio.sleep(0.05)
            snap_after_unload2 = hass.snapshot_refs(c2_ref)

        # 4. Arm off_restore ROW before unload to inspect held.grace retention
        entry_grace = _make_entry("lc_grace")
        ok_g = await ha_setup_entry(integration, hass, entry_grace)
        cg = entry_grace.runtime_data
        cg_ref = weakref.ref(cg)
        held_g = await off_restore._armed_record(hass, entry_grace)
        held_g.armed[pump_arbiter.ROW] = True
        await ha_unload_entry(integration, hass, entry_grace)
        del cg
        await asyncio.sleep(0.05)
        snap_after_grace_unload = hass.snapshot_refs(cg_ref)
        grace_timer_active = int(held_g.grace is not None)
        grace_holds_coord = int(
            held_g.grace is not None and held_g.grace[2] is cg_ref() and cg_ref() is not None
        )
        # Clean up grace before checking instance 3
        await off_restore.async_expire(hass, entry_grace)
        await asyncio.sleep(0.02)

        # 5. SETUP AGAIN -> FIRST FULL CYCLE COMPLETES (no mock blocking)
        entry3 = _make_entry("lc_setup3")
        ok3 = await ha_setup_entry(integration, hass, entry3)
        c3 = entry3.runtime_data
        c3_ref = weakref.ref(c3)
        await boost.session_restored(c3)
        await c3.async_refresh()
        c3_cycle_ok = int(c3.data is not None and c3._optimization_result is not None)
        # Test async_update_options no-op skip vs real reload call
        await integration.async_update_options(hass, entry3)
        reloaded_noop = len(hass.config_entries.reloaded)
        entry3.options = {**entry3.options, "comfort_temp_day": 22.0}
        await integration.async_update_options(hass, entry3)
        reloaded_changed = len(hass.config_entries.reloaded)
        # Test active interval/timer registrations while loaded
        loaded_state_listeners = len(hass.state_listeners)
        loaded_intervals = len(hass.intervals)
        loaded_timers = len(hass.timers)
        loaded_bus = len(hass.bus.listeners)
        loaded_shutdown_jobs = len(hass.shutdown_jobs)
        # Test unload + remove_entry
        await ha_unload_entry(integration, hass, entry3)
        await integration.async_remove_entry(hass, entry3)
        del c3
        await asyncio.sleep(0.05)
        snap_after_remove = hass.snapshot_refs(c3_ref)

        # 6. Failed setup (ConfigEntryNotReady during first refresh) -> zero lingering registrations
        entry_fail = _make_entry("lc_fail")
        fail_ref_holder: list[weakref.ReferenceType] = []
        orig_init = coord_mod.HeatPumpOptimizerCoordinator.__init__

        def _capture_init(self, *args, **kwargs):
            orig_init(self, *args, **kwargs)
            fail_ref_holder.append(weakref.ref(self))

        fail_raised = 0
        with mock.patch.object(coord_mod.HeatPumpOptimizerCoordinator, "__init__", _capture_init), \
             mock.patch.object(
                 coord_mod.HeatPumpOptimizerCoordinator,
                 "async_config_entry_first_refresh",
                 side_effect=ConfigEntryNotReady("price feed down"),
             ):
            try:
                await ha_setup_entry(integration, hass, entry_fail)
            except ConfigEntryNotReady:
                fail_raised = 1
        await asyncio.sleep(0.05)
        snap_after_failed_setup = hass.snapshot_refs(fail_ref_holder[0]) if fail_ref_holder else {}

        # 7. Check process_worker child alive after stop
        worker_alive_before = int(
            coord_mod._PROCESS_WORKER is not None and coord_mod._PROCESS_WORKER.poll() is None
        )
        ha_stop(hass)
        await hass.async_add_executor_job(coord_mod._shutdown_process_pool)
        worker_alive_after = int(
            coord_mod._PROCESS_WORKER is not None and coord_mod._PROCESS_WORKER.poll() is None
        )

        # 8. Test scenario_offer when hass.is_running=False -> listen_once registered and cancelled on unload
        entry_so = _make_entry("lc_so")
        hass.is_running = False
        bus_before = len(hass.bus.listeners)
        scenario_offer.schedule_offer_discovery(hass, entry_so, lambda coro, **kw: (coro.close(), None)[1])
        bus_during = len(hass.bus.listeners)
        while entry_so._on_unload:
            entry_so._on_unload.pop()()
        bus_after = len(hass.bus.listeners)
        hass.is_running = True

        # 9. Check early_cutoff.arm called when entry_released=True
        ec_state = early_cutoff.CutoffState()
        ec_unloads: list = []
        class _FakeArbInp:
            def __init__(self):
                self.hass = hass
                self.entry_released = True
                self.config = _full_config()
                self.params = coord_mod.ThermalParameters()
        await early_cutoff.arm(
            ec_state,
            lambda: _FakeArbInp(),
            None,
            ec_unloads.append,
            now=now,
            entry=entry_so,
            spawn=lambda c: None,
        )
        ec_leaked_wiring = int(ec_state.wiring is not None)
        ec_registered_unload = len(ec_unloads)

        # 10. Check fault_log._due firing after _release
        fl_entry = _make_entry("lc_fl")
        fl_spawns: list[int] = []
        await fault_log.async_setup(
            hass,
            fl_entry,
            coord_mod.EntryConfig.from_mapping(_full_config()),
            lambda coro: (fl_spawns.append(1), coro.close(), None)[2],
        )
        fl_rec = fault_log._RECORDS.get(fl_entry)
        fl_due_leaked = 0
        if fl_rec is not None:
            fl_rec.saved_at = time.monotonic()
            fault_log._request_save(fl_rec)
            # Capture pending _due callback before _release removes it from hass.timers
            due_cbs = [cb for _d, cb in hass.timers if getattr(cb, "__qualname__", "").endswith("_due")]
            fault_log._release(fl_rec)
            spawns_before = len(fl_spawns)
            for cb in due_cbs:
                cb(now)
            fl_due_leaked = int(len(fl_spawns) > spawns_before)
        await fault_log.async_close(fl_entry)

        # Print all RESULT lines
        print(f"RESULT setup1_ok={int(ok1)} count")
        print(f"RESULT setup2_ok={int(ok2)} count")
        print(f"RESULT setup3_ok={int(ok3)} count")
        print(f"RESULT c3_cycle_ok={c3_cycle_ok} count")
        print(f"RESULT override_preserved={override_preserved} count")
        print(f"RESULT update_options_noop_reloads={reloaded_noop} count")
        print(f"RESULT update_options_changed_reloads={reloaded_changed} count")
        print(f"RESULT loaded_state_listeners={loaded_state_listeners} count")
        print(f"RESULT loaded_intervals={loaded_intervals} count")
        print(f"RESULT loaded_timers={loaded_timers} count")
        print(f"RESULT loaded_bus={loaded_bus} count")
        print(f"RESULT loaded_shutdown_jobs={loaded_shutdown_jobs} count")
        for label, snap in (
            ("reload_unload", snap_after_reload_unload),
            ("unload2", snap_after_unload2),
            ("grace_unload", snap_after_grace_unload),
            ("remove", snap_after_remove),
            ("failed_setup", snap_after_failed_setup),
        ):
            for k, v in snap.items():
                if k == "referrers_sample":
                    if v:
                        print(f"RESULT {label}_{k}={v.replace(' ', '_')} text")
                else:
                    print(f"RESULT {label}_{k}={v} count")
        print(f"RESULT grace_timer_active={grace_timer_active} count")
        print(f"RESULT grace_holds_coord={grace_holds_coord} count")
        print(f"RESULT failed_setup_raised={fail_raised} count")
        print(f"RESULT worker_alive_before_stop={worker_alive_before} count")
        print(f"RESULT worker_alive_after_stop={worker_alive_after} count")
        print(f"RESULT scenario_offer_bus_delta={bus_during - bus_before}_{bus_after - bus_before} text")
        print(f"RESULT early_cutoff_released_wiring_leaked={ec_leaked_wiring} count")
        print(f"RESULT early_cutoff_released_on_unload={ec_registered_unload} count")
        print(f"RESULT fault_log_due_after_release_spawns={fl_due_leaked} count")
        print(f"RESULT escaped_errors={len(escaped_errors)} count")
    finally:
        await hass.cancel_all_and_close()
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
    asyncio.run(_run_lifecycle())

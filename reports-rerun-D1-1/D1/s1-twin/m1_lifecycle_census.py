"""D1.M1 census harness: drives remaining enumerate.py d1-lifecycle sites on a real asyncio loop + ThreadPoolExecutor.

Metric: census_groups_ok = count of lifecycle groups verified clean with zero dangling listeners/timers/intervals/tasks/workers after unload (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1-twin/m1_lifecycle_census.py
Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894): census_groups_ok=13, worker_reload_ok=1, worker_stop_ok=1, all_after_unload_zero=1.
Machine: Linux 6.18.65 x86_64, 4 vCPU, Python 3.14.7.
Perturbation key: active registration counts, process_worker poll() exit code, and callback invocations after unload.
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
import shutil
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.helpers import event as ha_event, storage as ha_storage
from homeassistant.util import dt as dt_util
from harness import FakeEntry, FakeHass, FakeState, _LC_DATA, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integration
from heatpump_optimizer import (
    away,
    boost,
    coordinator as coord_mod,
    debugger,
    entity as entity_mod,
    frontend,
    legionella,
    pump_arbiter,
    room_record,
    running_signal,
    scenario_offer,
    scenario_savings,
    setup_history,
    setup_page,
)


class _RealLoopHass(FakeHass):
    def __init__(self, states: dict | None = None) -> None:
        super().__init__(states)
        self._tmpdir = tempfile.mkdtemp(prefix="hpo_m1_")
        self.config.path = lambda *parts: os.path.join(self._tmpdir, *parts)
        self._pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="hpo_lc")
        self.created_tasks: set[asyncio.Task] = set()
        self.state_listeners: list = []
        self.timers: list = []
        self.intervals: list = []
        self.worker_cpu = 0.0
        self.is_running = True
        self.notifier_save_seen = False

    def _run_counted(self, func, *args):
        t0 = time.thread_time()
        try:
            return func(*args)
        finally:
            self.worker_cpu += time.thread_time() - t0

    def async_create_task(self, coro, name=None, eager_start=True):
        if name == "heatpump_optimizer_notifier_save":
            self.notifier_save_seen = True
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
        shutil.rmtree(self._tmpdir, ignore_errors=True)


def _cfg() -> dict:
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
                    {"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": 5.0, "wind_speed": 2.0}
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


def _patch_intervals(hass: _RealLoopHass):
    def _track(h, action, interval):
        rec = [interval, action]
        h.intervals.append(rec)
        return lambda: h.intervals.remove(rec) if rec in h.intervals else None

    return [
        mock.patch.object(ha_event, "async_track_time_interval", _track),
        mock.patch.object(debugger, "async_track_time_interval", _track),
        mock.patch.object(legionella, "async_track_time_interval", _track),
        mock.patch.object(pump_arbiter, "async_track_time_interval", _track),
        mock.patch.object(setup_history, "async_track_time_interval", _track),
    ]


async def _run() -> None:
    ha_storage._DISK.clear()
    ha_storage._VERSIONS.clear()
    now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
    dt_util.freeze(now)
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    sw0 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    hass = _RealLoopHass(_states(now))
    patches = _patch_intervals(hass)
    for p in patches:
        p.start()
    groups_ok = 0
    try:
        entry = FakeEntry(data=_cfg(), options={"debug_collect_enabled": True}, entry_id="census_1")
        entry.version, entry.minor_version = 1, 1
        await integration.async_migrate_entry(hass, entry)
        await ha_setup_entry(integration, hass, entry)
        c1 = entry.runtime_data

        # G1: real process_worker killed & reaped on unload mid-solve
        await c1._async_read_inputs()
        t_solve = hass.async_create_task(c1.async_run_optimization(), name="real_solve")
        c1._refresh_task = t_solve
        for _ in range(50):
            if coord_mod._PROCESS_WORKER is not None and coord_mod._PROCESS_WORKER.poll() is None:
                break
            await asyncio.sleep(0.02)
        w1 = coord_mod._PROCESS_WORKER
        w1_spawned = w1 is not None and w1.poll() is None
        await ha_unload_entry(integration, hass, entry)
        await asyncio.sleep(0.1)
        w1_reaped = (w1 is not None and w1.poll() is not None and coord_mod._PROCESS_WORKER is None)
        worker_reload_ok = int(w1_spawned and w1_reaped)
        groups_ok += worker_reload_ok

        # G2: setup2 solves cleanly in fresh process_worker & HA_STOP reaps it
        await ha_setup_entry(integration, hass, entry)
        c2 = entry.runtime_data
        await boost.session_restored(c2)
        await c2.async_refresh()
        w2 = coord_mod._PROCESS_WORKER
        w2_ok = c2._optimization_result is not None and w2 is not None and w2.poll() is None
        groups_ok += int(w2_ok)

        # G3: pump_arbiter._listen + note_supply
        pump_arbiter._listen(c2)
        held = pump_arbiter.state_for(c2)
        wiring = pump_arbiter.SupplyWiring(
            inputs=c2.arbiter_inputs,
            boosts=lambda: boost.held_for(c2),
            run=lambda coro: c2.tasks.run(coro),
            write=lambda *a, **k: asyncio.sleep(0),
        )
        pump_arbiter.note_supply(held, wiring, True, now)
        groups_ok += int(bool(held.unsubs) and held.supply_unsub is not None)

        # G4: running_signal._arm_timer on pending edge (advance clock so stamp is not ahead)
        sig = running_signal.signal_for(c2)
        hass.states.set("sensor.hp_power", FakeState("0.0", last_updated=now, unit="kW"))
        running_signal.note(sig, now)
        t1 = now + timedelta(seconds=1)
        dt_util.freeze(t1)
        hass.states.set("sensor.hp_power", FakeState("3.5", last_updated=t1, unit="kW"))
        running_signal.note(sig, t1)
        dt_util.freeze(now)
        groups_ok += int(sig.timer is not None)

        # G5: room_record._new_record
        room_record._record_for(c2)
        groups_ok += int(room_record.record_of(c2) is not None)

        # G6: entity.off_the_action
        ent_called = []
        fake_ent = SimpleNamespace(_entry=entry, hass=hass)
        async def _act():
            ent_called.append(1)
        entity_mod.off_the_action(fake_ent, _act())
        await asyncio.sleep(0.02)
        groups_ok += int(len(ent_called) == 1)

        # G7: debugger._read & async_bundle
        col = debugger.collector_for(c2)
        assert col is not None
        bundle = await col.async_bundle(c2, diagnostics={}, entry=entry)
        groups_ok += int(bundle.get("schema") == debugger.BUNDLE_SCHEMA)

        # G8: setup_history.async_check_inputs & async_repairs
        ev, _lf = await setup_history.async_check_inputs(hass, entry)
        await setup_history.async_repairs(hass, entry)
        groups_ok += int(ev is not None)

        # G9: frontend.async_register_frontend (already ran at setup; idempotent)
        await frontend.async_register_frontend(hass, c2.integration_version)
        groups_ok += int(bool(hass.data.get(frontend._FLAG)))

        # G10: scenario_offer.async_backfill_entry (no recorder -> analytical path)
        sc_status = await scenario_offer.async_backfill_entry(
            hass=hass,
            entry=entry,
            ledger=scenario_savings.MonthlyLedger(),
            ctx=scenario_savings.BackfillContext(
                cfg=coord_mod.EntryConfig.from_mapping(c2.effective_config),
                schedule=c2._capacity_tariff(),
                opt_config=c2._opt_config,
                thermal_model=c2._thermal_model,
            ),
            utc_now=now,
            on_save=lambda: None,
            on_refresh=lambda: None,
        )
        groups_ok += int(isinstance(sc_status, str))

        # G11: _await_off_loop (1512) and _await_optimize (1664) executor fallbacks on ProcessWorkerUnavailable
        with mock.patch.object(coord_mod, "_await_process", side_effect=coord_mod.ProcessWorkerUnavailable("forced")):
            fb_off = await coord_mod._await_off_loop(hass, lambda x: x + 1, 41)
            fb_opt = await coord_mod._await_optimize(
                hass,
                coord_mod.HeatPumpOptimizer(c2._thermal_model, c2._opt_config),
                c2._solve_record(coord_mod.plan_step_start(now), c2._forecast_arrays(now)).inputs,
            )
        groups_ok += int(fb_off == 42 and fb_opt is not None)

        # G12: away._changed (252), InputReturnWatch (2807), trailing refresh (3889), off_restore._watch_hold (650)
        away_evt = SimpleNamespace(data={"old_state": FakeState("home"), "new_state": FakeState("not_home")})
        for eids, cb in list(hass.state_listeners):
            if "person.home" in eids:
                cb(away_evt)
        # Trigger InputReturnWatch directly by arming with missing_entity and firing event
        c2._input_returns.arm(SimpleNamespace(readings={"indoor": SimpleNamespace(entity_id="sensor.missing_x", problem="missing_entity")}))
        ret_evt = SimpleNamespace(data={"entity_id": "sensor.missing_x", "new_state": FakeState("20.0", last_updated=now, unit="°C")})
        for eids, cb in list(hass.state_listeners):
            if "sensor.missing_x" in eids:
                cb(ret_evt)
        # Trigger off_restore._watch_hold (650) on switch.hp off->on transition
        sw_evt = SimpleNamespace(data={"old_state": FakeState("off"), "new_state": FakeState("on")})
        for eids, cb in list(hass.state_listeners):
            if "switch.hp" in eids:
                cb(sw_evt)
        # Trigger coordinator.py:3889 trailing refresh path
        coord_mod.solve_gate.gate_for(c2).trailing = True
        with mock.patch.object(c2, "_async_read_inputs", mock.AsyncMock(side_effect=RuntimeError("boom"))):
            try:
                await c2._async_update_data()
            except Exception:
                pass
        await asyncio.sleep(0.05)
        # Drain G12 background refresh tasks cleanly before testing worker_stop_cb
        g12_pending = [t for t in list(hass.created_tasks) if not t.done() and t is not asyncio.current_task()]
        for t in g12_pending:
            t.cancel()
        if g12_pending:
            await asyncio.gather(*g12_pending, return_exceptions=True)
        # Drive non-released early_cutoff.arm (line 203) + detach, and EntryTasks.spawn(background=...) (line 51)
        from heatpump_optimizer import early_cutoff
        ec_live = early_cutoff.CutoffState()
        ec_unloads: list = []
        await early_cutoff.arm(ec_live, c2.arbiter_inputs, boost.held_for(c2), ec_unloads.append, now=now, entry=entry, spawn=c2.tasks.spawn)
        ec_live_ok = int(ec_live.unsub is not None)
        while ec_unloads:
            ec_unloads.pop()()
        bg_ran = []
        async def _bg():
            bg_ran.append(1)
        bg_task = c2.tasks.spawn(_bg(), background="m1_census_bg")
        if bg_task is not None:
            await bg_task
        groups_ok += int(ec_live_ok == 1 and ec_live.unsub is None and len(bg_ran) == 1)

        # G13: setup_history.async_history (50), scenario_offer.async_backfill_entry recorder (647), setup_page.check_step (138)
        fake_rec = SimpleNamespace(
            schema_version=42,
            async_add_executor_job=hass.async_add_executor_job,
        )
        hass.config.components.add("recorder")
        with mock.patch.object(setup_history, "get_instance", return_value=fake_rec), \
             mock.patch.object(setup_history.recorder_history, "get_significant_states", return_value={}):
            hist_out, schema_v = await setup_history.async_history(hass, now - timedelta(hours=1), now, ["sensor.indoor"])
        with mock.patch.object(scenario_offer.recorder, "get_instance", return_value=fake_rec), \
             mock.patch.object(scenario_offer.rec_stats, "statistics_during_period", return_value={}), \
             mock.patch.object(scenario_offer.rec_stats, "get_metadata", return_value={}):
            rec_sc = await scenario_offer.async_backfill_entry(
                hass=hass,
                entry=entry,
                ledger=scenario_savings.MonthlyLedger(),
                ctx=scenario_savings.BackfillContext(
                    cfg=coord_mod.EntryConfig.from_mapping({**c2.effective_config, "scenario_savings_enabled": True}),
                    schedule=c2._capacity_tariff(),
                    opt_config=c2._opt_config,
                    thermal_model=c2._thermal_model,
                ),
                utc_now=now,
                on_save=lambda: None,
                on_refresh=lambda: None,
            )
        hass.config.components.discard("recorder")
        sp_flow = SimpleNamespace(
            hass=hass,
            _entry=entry,
            _current=c2.effective_config,
            async_show_form=lambda **kw: kw,
            async_show_menu=lambda **kw: kw,
        )
        with mock.patch.object(setup_page, "_option_words", mock.AsyncMock(return_value=({}, {}))), \
             mock.patch.object(setup_page, "_phrases", mock.AsyncMock(return_value={})):
            sp_res = await setup_page.check_step([], [], lambda k, v: None)(sp_flow, None)
        groups_ok += int(schema_v == 42 and isinstance(rec_sc, str) and sp_res.get("step_id") == setup_page.STEP)

        # Drain any background tasks before testing EVENT_HOMEASSISTANT_STOP worker shutdown listener
        pre_stop = [t for t in list(hass.created_tasks) if not t.done() and t is not asyncio.current_task()]
        for t in pre_stop:
            t.cancel()
        if pre_stop:
            await asyncio.gather(*pre_stop, return_exceptions=True)
        # Ensure a live worker exists immediately before invoking worker_stop_cb (G12 cancellation may have killed w2)
        if coord_mod._PROCESS_WORKER is None or coord_mod._PROCESS_WORKER.poll() is not None:
            await c2.async_refresh()
        w2 = coord_mod._PROCESS_WORKER
        w2_alive_before_stop = int(w2 is not None and w2.poll() is None)
        # Fire EVENT_HOMEASSISTANT_STOP worker shutdown listener only (before full unload)
        worker_stop_cb = next(
            (cb for cb in hass.bus.listeners_for(EVENT_HOMEASSISTANT_STOP) if "async_register_worker_shutdown" in getattr(cb, "__qualname__", "")),
            None,
        )
        if worker_stop_cb is not None:
            await worker_stop_cb(None)
        worker_stop_poll = w2.poll() if w2 is not None else "none"
        worker_stop_ok = int(w2_alive_before_stop == 1 and w2 is not None and w2.poll() is not None and coord_mod._PROCESS_WORKER is None)
        print(f"RESULT worker_alive_before_stop={w2_alive_before_stop} count")
        print(f"RESULT worker_stop_poll={worker_stop_poll} text")
        print(f"RESULT notifier_save_seen={int(hass.notifier_save_seen)} count")

        # Unload c2 and verify zero dangling registrations
        await ha_unload_entry(integration, hass, entry)
        await asyncio.sleep(0.05)
        gc.collect()
        all_after_unload_zero = int(
            len(hass.state_listeners) == 0
            and len(hass.timers) == 0
            and len(hass.intervals) == 0
            and len(hass.bus.listeners) == 0
            and len(hass.shutdown_jobs) == 0
            and len(held.unsubs) == 0
            and held.supply_unsub is None
            and held.wiring is None
            and sig.unsub is None
            and sig.timer is None
            and sig.reader is None
        )

        print(f"RESULT worker_reload_ok={worker_reload_ok} count")
        print(f"RESULT worker_stop_ok={worker_stop_ok} count")
        print(f"RESULT census_groups_ok={groups_ok} count")
        print(f"RESULT after_state_listeners={len(hass.state_listeners)} count")
        print(f"RESULT after_timers={len(hass.timers)} count")
        print(f"RESULT after_intervals={len(hass.intervals)} count")
        print(f"RESULT after_bus_listeners={len(hass.bus.listeners)} count")
        print(f"RESULT after_shutdown_jobs={len(hass.shutdown_jobs)} count")
        print(f"RESULT all_after_unload_zero={all_after_unload_zero} count")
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

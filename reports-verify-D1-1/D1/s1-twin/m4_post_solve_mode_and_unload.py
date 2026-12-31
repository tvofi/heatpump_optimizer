"""D1.M4 harness: SolvePipeline and _run_system_identification miss released/mode_superseded re-checks across prepare, experiment and tail awaits.

Metric: unguarded_seams = count of post-await seams where released/MODE_OFF still triggers build/solve/adopt/actuate or drops trailing refresh (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1-twin/m4_post_solve_mode_and_unload.py
Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894): unguarded_seams=4 (exact); perturbed (HPO_PERTURB=1): unguarded_seams=0 (exact).
Machine: Linux 6.18.65 x86_64, 4 vCPU, Python 3.14.7.
Perturbation key: delivered action/actuate/solve/adopt/trailing counts under MODE_OFF or _entry_released=True.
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
import resource
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from homeassistant.util import dt as dt_util
from harness import FakeEntry, FakeHass, FakeState, _LC_DATA
from heatpump_optimizer import (
    coordinator as coord_mod,
    solve_gate,
    solve_pipeline,
    sysid,
)
from heatpump_optimizer.const import MODE_AUTO, MODE_OFF


class _RealLoopHass(FakeHass):
    def __init__(self, states=None) -> None:
        super().__init__(states)
        self._pool = ThreadPoolExecutor(max_workers=2)
        self.created_tasks: list[asyncio.Task] = []

    def async_create_task(self, coro, name=None, eager_start=True):
        task = asyncio.get_running_loop().create_task(coro, name=name)
        self.created_tasks.append(task)
        return task

    def async_create_background_task(self, coro, name=None, eager_start=True):
        return self.async_create_task(coro, name=name, eager_start=eager_start)

    async def async_add_executor_job(self, func, *args):
        return await asyncio.get_running_loop().run_in_executor(self._pool, func, *args)

    async def drain(self) -> None:
        pending = [t for t in self.created_tasks if not t.done()]
        for t in pending:
            t.cancel()
        if pending:
            await asyncio.gather(*pending, return_exceptions=True)
        self._pool.shutdown(wait=True)


def _seed_hass(now: datetime) -> _RealLoopHass:
    raw_today = [
        {
            "start": (now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=h)).isoformat(),
            "value": 0.5 + 0.1 * (h % 4),
        }
        for h in range(48)
    ]
    states = {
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
        "switch.hp": FakeState("on", last_updated=now),
    }
    return _RealLoopHass(states)


def _make_coord(hass: _RealLoopHass, entry_id: str) -> coord_mod.HeatPumpOptimizerCoordinator:
    entry = FakeEntry(
        entry_id=entry_id,
        data={
            **_LC_DATA,
            "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor",
            "heat_pump_switch_entity": "switch.hp",
        }
    )
    return coord_mod.HeatPumpOptimizerCoordinator(hass, entry)


def _install_guarded_pipeline():
    orig_plan = solve_pipeline.SolvePipeline._plan_and_commit
    orig_end = solve_gate.end_solve

    async def _guarded_plan(self):
        if self.reads.released():
            return "shutdown"
        orig_prepare = self.effects.prepare
        orig_exp = self.effects.experiment
        orig_tail = self.effects.tail

        class _StopSeam(BaseException):
            def __init__(self, where: str) -> None:
                self.where = where

        async def _prep():
            await orig_prepare()
            if self.reads.released() or solve_gate.mode_superseded(self.reads.gate(), self.reads.mode()):
                raise _StopSeam("prepare")

        async def _exp(prices):
            await orig_exp(prices)
            if self.reads.released():
                raise _StopSeam("experiment_released")
            if solve_gate.mode_superseded(self.reads.gate(), self.reads.mode()):
                self.effects.fixed_mode()
                raise _StopSeam("experiment_mode")

        async def _tail(rec):
            await orig_tail(rec)
            if self.reads.released():
                raise _StopSeam("tail_released")
            if solve_gate.mode_superseded(self.reads.gate(), self.reads.mode()):
                self.effects.fixed_mode()
                raise _StopSeam("tail_mode")

        old_effects = self.effects
        self.effects = solve_pipeline.SolveEffects(
            **{**old_effects.__dict__, "prepare": _prep, "experiment": _exp, "tail": _tail}
        )
        try:
            return await orig_plan(self)
        except _StopSeam as stop:
            return "shutdown" if "released" in stop.where or self.reads.released() else None
        finally:
            self.effects = old_effects

    def _guarded_end(gate, mode):
        orig_end(gate, mode)

    return (
        mock.patch.object(solve_pipeline.SolvePipeline, "_plan_and_commit", _guarded_plan),
        mock.patch.object(solve_gate, "end_solve", _guarded_end),
    )


async def _run_cases(now: datetime, perturb: bool) -> dict[str, int]:
    orig_opt = coord_mod._await_optimize

    # Seam 1: prepare() releases entry and switches mode to OFF -> build_record + planning + run_solver still run.
    h1 = _seed_hass(now)
    try:
        c1 = _make_coord(h1, "m4_seam_prepare")
        await c1._async_read_inputs()
        s1_calls = {"build": 0, "planning": 0, "solver": 0}
        orig_build = c1._solve_record
        orig_plan = c1._note_blocked_channels

        def _spy_build(sn, h):
            s1_calls["build"] += 1
            return orig_build(sn, h)

        def _spy_plan(lim):
            s1_calls["planning"] += 1
            return orig_plan(lim)

        async def _prep_release():
            c1._entry_released = True
            c1._mode = MODE_OFF

        async def _spy_solver(h, opt, inp):
            s1_calls["solver"] += 1
            return await orig_opt(h, opt, inp)

        with mock.patch.object(c1, "_resolve_away", _prep_release), \
             mock.patch.object(c1, "_solve_record", _spy_build), \
             mock.patch.object(c1, "_note_blocked_channels", _spy_plan), \
             mock.patch.object(coord_mod, "_await_optimize", _spy_solver):
            await c1.async_run_optimization()
        seam_prepare = int(s1_calls["build"] > 0 or s1_calls["solver"] > 0)
    finally:
        await h1.drain()

    # Seam 2: async_set_mode(MODE_OFF, refresh=True) during experiment() -> actuates AUTO plan on OFF and clears trailing.
    h2 = _seed_hass(now)
    try:
        c2 = _make_coord(h2, "m4_seam_experiment")
        await c2._async_read_inputs()
        c2_calls: list[tuple[str, bool, float]] = []
        tasks_before_c2 = len(h2.created_tasks)

        async def _apply2():
            c2_calls.append((c2._mode, bool(c2._current_action.get("heat_pump_on")), float(c2._current_action.get("power") or 0.0)))

        async def _exp_off(prices):
            await c2.async_set_mode(MODE_OFF, refresh=True)

        with mock.patch.object(c2, "_run_system_identification", _exp_off), \
             mock.patch.object(c2, "_apply_action", _apply2):
            await c2._async_update_data()
        c2_trailing_tasks = sum(1 for t in h2.created_tasks[tasks_before_c2:] if t.get_name().endswith("_refresh"))
        seam_experiment_actuate = int(any(m == MODE_OFF and on for m, on, _p in c2_calls))
        seam_experiment_trailing_dropped = int(c2_trailing_tasks == 0 and seam_experiment_actuate == 1)
    finally:
        await h2.drain()

    # Seam 3: async_set_mode(MODE_OFF, refresh=True) during tail() -> actuates AUTO plan on OFF.
    h3 = _seed_hass(now)
    try:
        c3 = _make_coord(h3, "m4_seam_tail")
        await c3._async_read_inputs()
        c3_calls: list[tuple[str, bool, float]] = []

        async def _apply3():
            c3_calls.append((c3._mode, bool(c3._current_action.get("heat_pump_on")), float(c3._current_action.get("power") or 0.0)))

        orig_tail3 = c3._solve_tail

        async def _tail_off(rec):
            await orig_tail3(rec)
            await c3.async_set_mode(MODE_OFF, refresh=True)

        with mock.patch.object(c3, "_solve_tail", _tail_off), \
             mock.patch.object(c3, "_apply_action", _apply3):
            await c3._async_update_data()
        seam_tail_actuate = int(any(m == MODE_OFF and on for m, on, _p in c3_calls))
    finally:
        await h3.drain()

    # Seam 4: _run_system_identification adopts override after mid-await MODE_OFF + _entry_released=True.
    h4 = _seed_hass(now)
    try:
        c4 = _make_coord(h4, "m4_seam_sysid")
        await c4._async_read_inputs()
        c4._sysid.phase = sysid.PHASE_STEP
        c4._sysid.phase_started = dt_util.now()
        c4._pipeline.hub.run_action({"power": 1.0, "heat_pump_on": True, "space_power": 1.0, "dhw_power": 0.0, "dhw_on": False})

        async def _fake_sysid_await(h, fn, *args):
            c4._mode = MODE_OFF
            c4._entry_released = True
            return ({**vars(args[0]), "result": sysid.SysIdResult(completed=True, reason="ok")}, 4.2)

        if perturb:
            orig_adopt = coord_mod.boost.adopt_plan
            def _adopt_if_live(coord, action):
                if coord._entry_released or coord._mode not in (MODE_AUTO, "economy"):
                    return
                orig_adopt(coord, action)
            adopt_ctx = mock.patch.object(coord_mod.boost, "adopt_plan", _adopt_if_live)
        else:
            adopt_ctx = contextlib.nullcontext()

        with mock.patch.object(coord_mod, "_await_off_loop", _fake_sysid_await), \
             mock.patch.object(sysid, "hold_reason", return_value=None), \
             mock.patch.object(sysid, "sweep_hold_reason", return_value=None), \
             adopt_ctx:
            await c4._run_system_identification([1.0] * 96)
        seam_sysid_adopt = int(c4._current_action.get("mode") == "system_identification" and float(c4._current_action.get("power") or 0.0) == 4.2)
    finally:
        await h4.drain()

    # Known open D1-s1-02 check at the run_solver seam (contrast control).
    h5 = _seed_hass(now)
    try:
        c5 = _make_coord(h5, "m4_d1_s1_02_check")
        await c5._async_read_inputs()
        c5_calls: list[tuple[str, bool, float]] = []

        async def _apply5():
            c5_calls.append((c5._mode, bool(c5._current_action.get("heat_pump_on")), float(c5._current_action.get("power") or 0.0)))

        async def _off_in_solver(h, opt, inp):
            res = await orig_opt(h, opt, inp)
            await c5.async_set_mode(MODE_OFF, refresh=True)
            return res

        with mock.patch.object(coord_mod, "_await_optimize", _off_in_solver), \
             mock.patch.object(c5, "_apply_action", _apply5):
            await c5._async_update_data()
        run_solver_auto_on_off = int(any(m == MODE_OFF and on for m, on, _p in c5_calls))
    finally:
        await h5.drain()

    return {
        "seam_prepare": seam_prepare,
        "seam_experiment_actuate": seam_experiment_actuate,
        "seam_experiment_trailing_dropped": seam_experiment_trailing_dropped,
        "seam_tail_actuate": seam_tail_actuate,
        "seam_sysid_adopt": seam_sysid_adopt,
        "unguarded_seams": seam_prepare + seam_experiment_actuate + seam_tail_actuate + seam_sysid_adopt,
        "d1_s1_02_run_solver_auto_on_off": run_solver_auto_on_off,
    }


async def _run() -> None:
    now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
    perturb = os.environ.get("HPO_PERTURB") == "1"
    dt_util.freeze(now)
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    sw0 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    try:
        if perturb:
            p1, p2 = _install_guarded_pipeline()
            with p1, p2:
                res = await _run_cases(now, perturb=True)
        else:
            res = await _run_cases(now, perturb=False)
        for key, val in res.items():
            print(f"RESULT {key}={val} count")
    finally:
        dt_util.freeze(None)
    dp = time.process_time() - t0_proc
    dt = max(time.thread_time() - t0_thr, 1e-9)
    sw1 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    load1 = os.getloadavg()[0]
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={sw1 - sw0} count")


if __name__ == "__main__":
    asyncio.run(_run())

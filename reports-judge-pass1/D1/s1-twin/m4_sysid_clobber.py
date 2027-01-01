"""D1.M4 harness: _sysid_step_off_loop overwrites concurrent mutations to experiment.

Metric: clobbered_stand_downs = count of mid-await stand_down/restore_state/follow_plant mutations overwritten by vars(experiment).update(state) (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1-twin/m4_sysid_clobber.py
Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894): clobbered_mutations=3 (exact); perturbed (HPO_PERTURB=1): clobbered_mutations=0 (exact).
Machine: Linux 6.18.65 x86_64, 4 vCPU, Python 3.14.7.
Perturbation key: delivered post-await state of experiment (phase, active, result.reason, config.target) rather than input mocks.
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
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from harness import FakeHass
from heatpump_optimizer import coordinator as coord_mod, sysid
from heatpump_optimizer.thermal_model import ThermalParameters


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


def _guarded_sysid_step_off_loop_factory(orig):
    async def _guarded(hass, experiment, **kwargs):
        before = copy.deepcopy(vars(experiment))
        state, override = await coord_mod._await_off_loop(hass, sysid.step_detached, copy.deepcopy(experiment), kwargs)
        if vars(experiment) != before:
            return None
        vars(experiment).update(state)
        return None if override is None else float(override)

    return _guarded


async def _run_case_stand_down(hass: _RealLoopHass, now: datetime) -> bool:
    exp = sysid.SystemIdentification()
    exp.phase = sysid.PHASE_STEP
    exp.phase_started = now - timedelta(hours=1)
    orig_await = coord_mod._await_off_loop

    async def _paused(h, fn, *args):
        res = await orig_await(h, fn, *args)
        exp.stand_down("external heat started mid-step")
        return res

    with mock.patch.object(coord_mod, "_await_off_loop", _paused):
        await coord_mod._sysid_step_off_loop(
            hass,
            exp,
            now=now,
            room_temp=21.0,
            outdoor_temp=5.0,
            price=1.0,
            price_horizon=[1.0] * 96,
            learner_samples=0,
            max_power_kw=5.0,
            cop=3.0,
            plan_power_kw=1.0,
        )
    # Clobbered if stand_down() aborted/cleared active state yet experiment ended active in PHASE_STEP.
    return exp.active and exp.phase == sysid.PHASE_STEP and exp.result.reason == ""


async def _run_case_restore_state(hass: _RealLoopHass, now: datetime) -> bool:
    exp = sysid.SystemIdentification()
    exp.phase = sysid.PHASE_STEP
    exp.phase_started = now - timedelta(hours=1)
    restored_last_run = now - timedelta(hours=2)
    orig_await = coord_mod._await_off_loop

    async def _paused(h, fn, *args):
        res = await orig_await(h, fn, *args)
        # Concurrent restore_state() landing from _async_load_accuracy mid-await.
        exp.restore_state(
            {"last_run": restored_last_run.isoformat(), "probe_missed": True},
            now=now,
            config=None,
            plant=ThermalParameters(),
            draw=None,
        )
        return res

    with mock.patch.object(coord_mod, "_await_off_loop", _paused):
        await coord_mod._sysid_step_off_loop(
            hass,
            exp,
            now=now,
            room_temp=21.0,
            outdoor_temp=5.0,
            price=1.0,
            price_horizon=[1.0] * 96,
            learner_samples=0,
            max_power_kw=5.0,
            cop=3.0,
            plan_power_kw=1.0,
        )
    return exp.last_run != restored_last_run or not exp.probe_missed


async def _run_case_follow_plant(hass: _RealLoopHass, now: datetime) -> bool:
    exp = sysid.SystemIdentification()
    exp.kind = sysid.KIND_FIT
    exp.phase = sysid.PHASE_ARMED
    exp.phase_started = now - timedelta(minutes=15)
    initial_params = ThermalParameters()
    exp.follow_plant(initial_params)
    updated_params = ThermalParameters(heat_loss_coefficient=initial_params.heat_loss_coefficient * 2.0)
    expected_house = sysid.HousePlant.of_params(updated_params)
    expected_prior = (float(expected_house.ua), float(expected_house.capacity))
    orig_await = coord_mod._await_off_loop

    async def _paused(h, fn, *args):
        res = await orig_await(h, fn, *args)
        # Concurrent _refresh_model_corrections() updating the waiting experiment's plant seed.
        exp.follow_plant(updated_params)
        return res

    with mock.patch.object(coord_mod, "_await_off_loop", _paused):
        await coord_mod._sysid_step_off_loop(
            hass,
            exp,
            now=now,
            room_temp=21.0,
            outdoor_temp=5.0,
            price=1.0,
            price_horizon=[1.0] * 96,
            learner_samples=0,
            max_power_kw=5.0,
            cop=3.0,
            plan_power_kw=1.0,
        )
    return exp._slab_prior != expected_prior


async def _run() -> None:
    now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
    perturb = os.environ.get("HPO_PERTURB") == "1"
    hass = _RealLoopHass()
    orig = coord_mod._sysid_step_off_loop
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    sw0 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    try:
        # Null control: no concurrent mutation during await.
        exp_ctrl = sysid.SystemIdentification()
        exp_ctrl.phase = sysid.PHASE_STEP
        exp_ctrl.phase_started = now - timedelta(hours=1)
        await coord_mod._sysid_step_off_loop(
            hass,
            exp_ctrl,
            now=now,
            room_temp=21.0,
            outdoor_temp=5.0,
            price=1.0,
            price_horizon=[1.0] * 96,
            learner_samples=0,
            max_power_kw=5.0,
            cop=3.0,
            plan_power_kw=1.0,
        )
        ctx = mock.patch.object(
            coord_mod,
            "_sysid_step_off_loop",
            _guarded_sysid_step_off_loop_factory(orig),
        ) if perturb else contextlib.nullcontext()
        with ctx:
            c1 = await _run_case_stand_down(hass, now)
            c2 = await _run_case_restore_state(hass, now)
            c3 = await _run_case_follow_plant(hass, now)
        clobbered = int(c1) + int(c2) + int(c3)
        print(f"RESULT stand_down_clobbered={int(c1)} count")
        print(f"RESULT restore_state_clobbered={int(c2)} count")
        print(f"RESULT follow_plant_clobbered={int(c3)} count")
        print(f"RESULT clobbered_mutations={clobbered} count")
        print(f"RESULT null_control_active={int(exp_ctrl.active)} count")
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

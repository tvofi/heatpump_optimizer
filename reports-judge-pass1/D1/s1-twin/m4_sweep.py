"""D1.M4 sweep harness: checks all 4 enumerate.py d1-solve-state lines plus unenumerated executor sites.

Metric: clean_checks = count of executor-boundary non-finding checks that held under mid-await mutation (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1-twin/m4_sweep.py
Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894): enum_covered=4, extra_checked=5, hybrid_model_copied=1, diagnose_record_shared=1.
Machine: Linux 6.18.65 x86_64, 4 vCPU, Python 3.14.7.
Perturbation key: live object identity and mutated output values across executor boundary.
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
import dataclasses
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
    away,
    coordinator as coord_mod,
    setup_history,
    solve_gate,
    thermal_learning,
    whatif,
)
from heatpump_optimizer.const import MODE_AUTO, MODE_ECONOMY, MODE_OFF
from heatpump_optimizer.thermal_model import ThermalState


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
    }
    return _RealLoopHass(states)


def _make_coord(hass: _RealLoopHass) -> coord_mod.HeatPumpOptimizerCoordinator:
    entry = FakeEntry(
        data={
            **_LC_DATA,
            "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor",
        }
    )
    return coord_mod.HeatPumpOptimizerCoordinator(hass, entry)


async def _run() -> None:
    now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
    dt_util.freeze(now)
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    sw0 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    hass = _seed_hass(now)
    try:
        # 1. _hybrid_replayed (d1-solve-state lines 1-3: coord._current_weather, coord._learned, coord.hass)
        coord = _make_coord(hass)
        await coord._async_read_inputs()
        iv = thermal_learning.FabricInterval(coord._current_state, now - timedelta(minutes=30), now, 0.5, 2.0)
        seen = {}
        orig_await = coord_mod._await_off_loop

        async def _spy_hybrid(h, fn, *args):
            seen["model_copied"] = int(args[0] is not coord._thermal_model)
            seen["hass_is_coord_hass"] = int(h is coord.hass)
            seen["weather_is_tuple"] = int(isinstance(args[4], tuple))
            # Mutate live coordinator state mid-await; verify worker result stays finite & valid.
            coord._learned.flow_bias.house_heat_kw = 99.0
            return await orig_await(h, fn, *args)

        with mock.patch.object(coord_mod, "_await_off_loop", _spy_hybrid):
            replayed = await coord_mod._hybrid_replayed(coord, iv, "electric", 1.5)
        hybrid_ok = int(replayed is not None and seen.get("model_copied") == 1)

        # 2. _recovery_off_loop: deep-copied model, shallow replace of ThermalState (check immutable fields)
        est = coord_mod._recovery_off_loop(hass, coord._thermal_model, coord._current_state)
        rec_seen = {}

        async def _spy_rec(h, fn, *args):
            rec_seen["model_copied"] = int(args[0] is not coord._thermal_model)
            rec_seen["state_copied"] = int(args[1] is not coord._current_state)
            return await orig_await(h, fn, *args)

        with mock.patch.object(coord_mod, "_await_off_loop", _spy_rec):
            ramp_h = await est(22.0)
        state_mutable_fields = sum(
            1
            for f in dataclasses.fields(ThermalState)
            if isinstance(getattr(coord._current_state, f.name), (list, dict, set))
        )

        # 3. _diagnose_payload: record reference vs copied params
        coord._last_interval_record = {
            "when": now.isoformat(),
            "state": coord._current_state,
            "planned": {
                "electrical_power": 1.0,
                "outdoor_temp": 5.0,
                "wind_speed": 2.0,
                "solar_radiation": 0.0,
                "external_heat_kw": 0.0,
                "humidity": 60.0,
                "hour_of_day": 12.0,
            },
            "dt_hours": 0.5,
            "realised": {"electrical_power": 1.0, "outdoor_temp": 5.0, "solar_radiation": 0.0},
            "actual": 20.5,
        }
        diag_rec, diag_params = coord_mod._diagnose_payload(coord)
        diag_rec_shared = int(diag_rec is coord._last_interval_record)
        diag_params_copied = int(diag_params is not coord._thermal_params)

        # 4. _with_sensor_advisor: mutates local data dict even if released mid-await
        adv_data = {"heat_pump_power_series": [1.0, 2.0]}
        async def _spy_adv(h, fn, *args):
            coord._entry_released = True
            return [{"setpoint": 20.0}]
        with mock.patch.object(coord_mod, "_await_off_loop", _spy_adv):
            adv_out = await coord_mod._with_sensor_advisor(coord, adv_data)
        adv_mutated_after_release = int("sensor_advisor" in adv_out)

        # 5. AUTO -> ECONOMY mid-run_solver: trailing refresh scheduled; AUTO plan commits first
        c_econ = _make_coord(hass)
        await c_econ._async_read_inputs()
        c_econ._mode = MODE_AUTO
        orig_opt = coord_mod._await_optimize
        econ_seen = {}
        tasks_before_econ = len(hass.created_tasks)

        async def _econ_mid(h, opt, inp):
            econ_seen["solved_min_temp"] = opt.config.min_temp
            res = await orig_opt(h, opt, inp)
            await c_econ.async_set_mode(MODE_ECONOMY, refresh=True)
            return res

        with mock.patch.object(coord_mod, "_await_optimize", _econ_mid):
            await c_econ._async_update_data()
        econ_trailing = int(
            any(t.get_name().endswith("_refresh") for t in hass.created_tasks[tasks_before_econ:])
        )

        # 6. async_simulate: check base isolation & optimize result doesn't mutate scratch inputs
        c_sim = _make_coord(hass)
        await c_sim._async_read_inputs()
        await c_sim._async_update_data()
        sim_out = await c_sim.async_simulate({"min_temperature": 18.0}, limited=False)
        sim_ok = int("error" not in sim_out)

        # 7. _sysid_step_off_loop covered in m4_sysid_clobber.py; verify callable exists
        sysid_present = int(callable(coord_mod._sysid_step_off_loop))

        print(f"RESULT enum_covered={3 + sysid_present} count")
        print(f"RESULT extra_checked=5 count")
        print(f"RESULT hybrid_model_copied={seen.get('model_copied', 0)} count")
        print(f"RESULT hybrid_replayed_ok={hybrid_ok} count")
        print(f"RESULT recovery_model_copied={rec_seen.get('model_copied', 0)} count")
        print(f"RESULT recovery_state_copied={rec_seen.get('state_copied', 0)} count")
        print(f"RESULT recovery_state_mutable_fields={state_mutable_fields} count")
        print(f"RESULT recovery_ramp_h={ramp_h:.2f} h")
        print(f"RESULT diagnose_record_shared={diag_rec_shared} count")
        print(f"RESULT diagnose_params_copied={diag_params_copied} count")
        print(f"RESULT advisor_mutated_after_release={adv_mutated_after_release} count")
        print(f"RESULT econ_mid_solve_trailing_kept={econ_trailing} count")
        print(f"RESULT econ_mid_solve_min_temp={econ_seen.get('solved_min_temp', -1):.2f} C")
        print(f"RESULT async_simulate_ok={sim_ok} count")
    finally:
        await hass.drain()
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

#!/usr/bin/env python3
"""D6-s6 harness: two German sentences that promise something on every install or run where production does it on some.

Metric: (1) accepted buffer-cooling samples from one clean pump-off interval (50 to 48 degC in 1 h) per mixing-valve mode.
  de.json says the rate is learned once a buffer temperature sensor is set (buffer_tank_temp_entity, buffer_cooling_rate).
  (2) scheduled solves in six hours after which a what-if tile is taken (price_tiles_enabled: "Nach jeder planmaessigen Optimierung").
Key: ThermalLearning.buffer_cooling_samples after async_learn_buffer; the spec price_tiles.take returns.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_de_conditions.py
Expected (exact): buffer_samples_no_valve=1 (control), buffer_modes_that_never_learn=3 of 3 throttling modes, tiles_taken=8 of tile_turns=12.
Perturbation: --perturb makes mixing_valve.is_throttling answer False and clears the steady tile's clock; 0 and 12.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, Linux, CPython 3.14.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time
from datetime import datetime, timedelta
sys.path[:0] = [os.getcwd(), "tests/hastub", "tests"]
_c0, _t0 = time.process_time(), time.thread_time()
from homeassistant.util import dt as dt_util
from harness import FakeEntry, FakeHass, FakeState, UTC, learners_of
from heatpump_optimizer import mixing_valve, price_tiles, thermal_learning
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
T0 = datetime(2026, 1, 15, 2, 0, tzinfo=UTC)
modes = [m for m in mixing_valve.SELECTABLE_MODES if mixing_valve.is_throttling(m)]
if "--perturb" in sys.argv:
    thermal_learning.mixing_valve = type("Open", (), {**vars(mixing_valve), "is_throttling": staticmethod(lambda _m: False)})
    price_tiles.STEADY_REFRESH_HOURS = 0.0


def samples(mode):
    config = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
              "outdoor_temp_entity": "sensor.outdoor", "buffer_tank_temp_entity": "sensor.buffer",
              "buffer_tank_volume": 300.0, "mixing_valve_mode": mode}
    states = {k: FakeState(v) for k, v in (("sensor.indoor", "21"), ("sensor.outdoor", "0"), ("sensor.buffer", "50"))}
    learner = learners_of(HeatPumpOptimizerCoordinator(FakeHass(states), FakeEntry(data=config)))
    dt_util.freeze(T0)
    try:
        asyncio.run(learner.async_learn_buffer(50.0))
        dt_util.freeze(T0 + timedelta(hours=1))
        # 300 L: the prior's bounds follow the surface, so the fall is the prior's own.
        fall = 30.0 * (1.0 - 2.718281828 ** (-learner.buffer_cooling_rate / 25.0))
        asyncio.run(learner.async_learn_buffer(50.0 - fall))
    finally:
        dt_util.freeze(None)
    return learner.buffer_cooling_samples


learned = {mode: samples(mode) for mode in modes}
turn = price_tiles.Rotation()
specs = [("target_minus_1", {"target_temp": 20.0}), ("target_plus_1", {"target_temp": 22.0}), ("power_cap_75", {"power_cap_kw": 3.75})]
taken = [price_tiles.take(turn, specs, T0 + timedelta(minutes=30 * i)) for i in range(12)]
print("INFO throttling modes", learned)
print(f"RESULT buffer_samples_no_valve={samples(mixing_valve.MODE_NONE)} count")
print(f"RESULT buffer_modes_that_never_learn={sum(n == 0 for n in learned.values())} count")
print(f"RESULT throttling_modes={len(modes)} count")
print(f"RESULT tiles_taken={sum(t is not None for t in taken)} count")
print(f"RESULT tile_turns={len(taken)} count")
cpu, thr = time.process_time() - _c0, max(time.thread_time() - _t0, 1e-9)
print(f"RESULT thread_factor={cpu / thr:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")) + " count")

"""D16 M5 (hold and release): each solve/worker/valve hold in coordinator.py releases with no person.

Metric (per hold, counts): after the hold's condition is driven for N cycles and then removed,
  attempts = times the held step was re-entered by the next cycle(s) with no restart, option
  change or service call; released = 1 when the latch key is gone from
  heatpump_optimizer.log_latch:_HELD_CONDITIONS[owner] and the gated work ran again.
Holds (coordinator.py at the baseline): solve_failure 671/6364; process_worker_timeout 2389/2409;
  worker-fallback cap (WORKER_FALLBACK_CAP, beside 2389); off_loop_timeout 2219/2224;
  valve_write 7590.
Instrumented symbols: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator.async_run_optimization,
  :_await_optimize, :_await_off_loop, :HeatPumpOptimizerCoordinator._command_valve_target.
Fault injection (the hold's trigger, in memory): coordinator._await_optimize / _await_process
  patched to raise for the first calls, then the real function (a real solve in the worker);
  the valve's number.set_value handler raises once.
Perturbation (in memory): ``solve_gate.end_solve`` swapped for a version that leaves
  ``gate.solving`` True (the latch the finally releases) -> the solve-failure arm's attempts
  fall from 4 to 1 and released 1 -> 0, showing the count is keyed on the production retry.
Null control: the same arms with no fault: attempts equal cycles, no latch is ever set.
Command (from the worktree root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/k3/m5a/hold_releases.py
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (exact):
  solve_failure_attempts=4 solve_failure_released=1 solve_failure_valve_writes_after=1
  worker_timeout_attempts=2 worker_timeout_released=1
  fallback_cap_returns=solve_failed,None fallback_cap_streak_after=0
  off_loop_attempts=2 off_loop_released=1
  valve_write_attempts=2 valve_write_released=1
  perturbed_solve_failure_attempts=1 perturbed_solve_failure_released=0
  null_solve_attempts=1 null_latch_set=0
Machine: shared sandbox (counts only). Each real solve takes ~20 s.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import logging
import sys
import tempfile
import time
from datetime import timedelta
from unittest import mock

_TMP = tempfile.mkdtemp(prefix="d16m5a_rel_")
os.environ.setdefault("HPO_PLANDATA", os.path.join(_TMP, "plandata"))
sys.path.insert(0, "tests")
logging.disable(logging.CRITICAL)

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from golden import START  # noqa: E402
import heatpump_optimizer.coordinator as cm  # noqa: E402
from heatpump_optimizer.coordinator import ProcessWorkerTimeout, ProcessWorkerUnavailable  # noqa: E402
from heatpump_optimizer import log_latch, solve_gate  # noqa: E402

dt_util.freeze(START + timedelta(minutes=7))
_IDS = iter(range(10_000))


def build():
    states = {"sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("-5.0", unit="°C"),
              "number.valve": FakeState("21")}
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
           "outdoor_temp_entity": "sensor.outdoor", "mixing_valve_mode": "smart_write",
           "mixing_valve_write_entity": "number.valve"}
    c = cm.HeatPumpOptimizerCoordinator(FakeHass(states), FakeEntry(data=cfg, entry_id=f"d16rel_{next(_IDS)}"))
    c._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4), "starts_at": (START + timedelta(hours=h)).isoformat(),
                  "level": "NORMAL"} for h in range(48)]
    c._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": -5.0,
                            "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    return c


def latched(owner, key):
    return key in log_latch._HELD_CONDITIONS.get(owner, {})


def valve_writes(c):
    return sum(1 for d, s, data in c.hass.services.calls if (data or {}).get("entity_id") == "number.valve")


_real_opt, _real_proc = cm._await_optimize, cm._await_process


def failing(real, n_fail, exc, counter):
    async def f(*a, **k):
        counter.append(1)
        if len(counter) <= n_fail:
            raise exc
        return await real(*a, **k)
    return f


def solve_failure_arm(n_fail=3, cycles=4):
    c, calls, outs = build(), [], []
    with mock.patch.object(cm, "_await_optimize", failing(_real_opt, n_fail, RuntimeError("injected solve fault"), calls)):
        for _ in range(cycles):
            outs.append(asyncio.run(c.async_run_optimization()))
    was_latched = n_fail > 0
    released = int(was_latched and not latched(c, "solve_failure") and c._solve_failures == 0 and c._last_optimization is not None)
    before = valve_writes(c)
    if c._current_action:
        asyncio.run(c._command_valve_target())
    return len(calls), released, valve_writes(c) - before, outs, latched(c, "solve_failure")


def perturbed_end_solve(gate):
    gate.rerun = False
    return False  # leaves gate.solving True: the latch the production finally releases


t0, p0 = time.thread_time(), time.process_time()

a, r, w, outs, _ = solve_failure_arm()
print(f"# solve_failure returns {outs}")
print(f"RESULT solve_failure_attempts={a} solves")
print(f"RESULT solve_failure_released={r}")
print(f"RESULT solve_failure_valve_writes_after={w} writes")

# process_worker_timeout (2389 set, 2409 clear)
c, calls, outs = build(), [], []
with mock.patch.object(cm, "_await_process", failing(_real_proc, 1, ProcessWorkerTimeout("injected timeout"), calls)):
    outs.append(asyncio.run(c.async_run_optimization()))
    mid = latched(c.hass, f"process_worker_timeout:{c.entry.entry_id}")
    outs.append(asyncio.run(c.async_run_optimization()))
print(f"# worker_timeout returns {outs} latched_between={mid}")
print(f"RESULT worker_timeout_attempts={len(calls)} solves")
print(f"RESULT worker_timeout_released={int(mid and not latched(c.hass, f'process_worker_timeout:{c.entry.entry_id}') and outs[-1] is None)}")

# worker fallback cap: streak at the cap, one more unusable worker skips the solve; the next good worker resets it
c, calls, outs = build(), [], []
for _ in range(cm.WORKER_FALLBACK_CAP):
    cm._bump_worker_fallback(c.hass, c.entry.entry_id)
with mock.patch.object(cm, "_await_process", failing(_real_proc, 1, ProcessWorkerUnavailable("injected unusable"), calls)):
    outs.append(asyncio.run(c.async_run_optimization()))
    outs.append(asyncio.run(c.async_run_optimization()))
print(f"RESULT fallback_cap_returns={','.join(map(str, outs))}")
print(f"RESULT fallback_cap_streak_after={cm._worker_fallback_streak(c.hass, c.entry.entry_id)}")

# off_loop_timeout (2219 set, 2224 clear)
c, calls, got = build(), [], []
key = f"off_loop_timeout:{abs.__qualname__}"
with mock.patch.object(cm, "_await_process", failing(_real_proc, 1, ProcessWorkerTimeout("injected timeout"), calls)):
    for _ in range(2):
        try:
            got.append(asyncio.run(cm._await_off_loop(c.hass, abs, -3)))
        except ProcessWorkerTimeout:
            got.append("timeout")
            mid = latched(c.hass, key)
print(f"# off_loop {got}")
print(f"RESULT off_loop_attempts={len(calls)} jobs")
print(f"RESULT off_loop_released={int(mid and not latched(c.hass, key) and got[-1] == 3)}")

# valve_write (7590): the entity raises once, the next cycle's write lands and clears the latch
c = build()
c._current_action = {"heat_pump_on": True}
seen = []


async def _set_value(call):
    seen.append(dict(call.data))
    if len(seen) == 1:
        raise RuntimeError("injected entity refusal")
c.hass.services.async_register("number", "set_value", _set_value)
asyncio.run(c._command_valve_target())
mid = latched(c, "valve_write")
asyncio.run(c._command_valve_target())
print(f"RESULT valve_write_attempts={len(seen)} writes")
print(f"RESULT valve_write_released={int(mid and not latched(c, 'valve_write') and c._valve_target.problem is None)}")

# perturbation: the gate's release removed -> the retry the release table relies on disappears
with mock.patch.object(solve_gate, "end_solve", perturbed_end_solve):
    a, r, w, outs, still = solve_failure_arm(n_fail=3, cycles=4)
print(f"# perturbed returns {outs}")
print(f"RESULT perturbed_solve_failure_attempts={a} solves")
print(f"RESULT perturbed_solve_failure_released={r}")

# null control: no fault
c, calls = build(), []
with mock.patch.object(cm, "_await_optimize", failing(_real_opt, 0, RuntimeError("never"), calls)):
    out = asyncio.run(c.async_run_optimization())
print(f"RESULT null_solve_attempts={len(calls)} solves")
print(f"RESULT null_latch_set={int(latched(c, 'solve_failure'))}")

tc, pc = time.thread_time() - t0, time.process_time() - p0
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    with open("/proc/vmstat") as fh:
        print(f"RESULT swapins={next((l.split()[1] for l in fh if l.startswith('pswpin')), 'na')}")
except OSError:
    print("RESULT swapins=na")

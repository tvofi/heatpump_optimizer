#!/usr/bin/env python3
"""D6-s6 harness: when is the legionella cycle due again after the tank stopped warming?

Metric: due_in_hours() of the production LegionellaGuard right after a cycle closes as "stopped".
  how-it-works.md line 704 says such a cycle "stays due" (0 h, or at most the 24 h retry of line 693).
Key: the delivered countdown `LegionellaGuard.due_in_hours()`, never an input attribute.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_stalled_cycle_due.py
Expected: due_after_stall_h=167.9 +-0.2 (interval 7 d), due_after_shortfall_h=24 exact (control).
Perturbation: --perturb makes LegionellaGuard._retry_hours ignore attempt_stalled; due_after_stall_h goes to 24.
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
from harness import FakeHass, UTC
from heatpump_optimizer import disinfection, legionella
from heatpump_optimizer.optimizer import REASON_LEGIONELLA
from heatpump_optimizer.thermal_model import ThermalParameters

T0 = datetime(2026, 3, 2, 12, 0, tzinfo=UTC)
if "--perturb" in sys.argv:
    def _retry(self):
        interval_h = float(self._params().dhw_legionella_interval_days) * 24.0
        return min(interval_h, legionella.DHW_LEGIONELLA_RETRY_HOURS)
    legionella.LegionellaGuard._retry_hours = _retry


def drive(shown, temps):
    """One cycle followed at the given (hour, tank) readings, the plan asking throughout."""
    async def service(*_a, **_k):
        return None
    params = ThermalParameters(dhw_enabled=True, dhw_legionella_enabled=True, dhw_legionella_temp=60.0, dhw_setpoint=52.0)
    hass, config, action = FakeHass(), {"dhw_temp_entity": "sensor.tank"}, {"dhw_reason": REASON_LEGIONELLA}
    guard = legionella.LegionellaGuard(
        hass, f"d6s6-{shown}", lambda: params, config,
        action=lambda: {**action, "plan_start": None, "cycle_shown": shown},
        disinfect=disinfection.DisinfectionSwitch(config, service, lambda e: None),
        dhw_blocked=lambda: False, interrupted=lambda since: None, read_tank=lambda: None)
    guard.sensor_step.observe(50.1)
    guard.last_cycle = T0 - timedelta(days=7)
    dt_util.freeze(T0)
    due_before = guard.due_in_hours()
    for h, tank in temps:
        dt_util.freeze(T0 + timedelta(hours=h))
        asyncio.run(guard.async_track_cycle(tank))
    if not shown:
        action["dhw_reason"] = "idle"
        asyncio.run(guard.async_track_cycle(temps[-1][1]))
    key = [i[2]["translation_key"] for i in getattr(hass, "issues", []) if i[1] == "dhw_legionella_unreachable"]
    out = due_before, guard.due_in_hours(), guard.boost_active, key
    dt_util.freeze(None)
    return out


stall = drive(True, [(0, 50.0), (0.25, 53.0), (0.5, 55.0), (1.0, 55.2), (1.5, 55.2), (1.6, 55.2)])
short = drive(False, [(0, 50.0), (0.25, 53.0), (0.5, 55.0)])
print(f"RESULT due_before_h={stall[0]} h")
print(f"RESULT due_after_stall_h={stall[1]} h")
print(f"RESULT due_after_shortfall_h={short[1]} h")
print(f"INFO stall ended={not stall[2]} notice={stall[3]}; shortfall ended={not short[2]} notice={short[3]}")
cpu, thr = time.process_time() - _c0, max(time.thread_time() - _t0, 1e-9)
print(f"RESULT thread_factor={cpu / thr:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")) + " count")

#!/usr/bin/env python3
"""D6-s6 harness: which regression a finished system-identification night is fitted with.

Metric: entries into SystemIdentification.identify (the one-state regression on the room's rate of change with
  a +-0.5 kW intercept ridge and a two-column fallback, which how-it-works.md lines 1473-1497 describes as THE fit)
  against entries into identify_slab, per finished experiment armed on a declared plant, as production arms it.
Key: the fit entered, counted at the two production methods.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_sysid_fit_route.py
Expected: documented_fit_runs=0, two_state_fit_runs=3 over 3 plants (exact); control_documented_fit_runs=1 (no plant).
Perturbation: --perturb clears the declared slab pair before SystemIdentification._finish; documented_fit_runs goes up to 3.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, Linux, CPython 3.14.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
from dataclasses import replace
from datetime import datetime, timedelta
sys.path[:0] = [os.getcwd(), "tests/hastub", "tests"]
import numpy as np
_c0, _t0 = time.process_time(), time.thread_time()
from harness import UTC
from heatpump_optimizer.sysid import PHASE_DONE, SysIdConfig, SystemIdentification, slab_mode_identifiability
from heatpump_optimizer.thermal_model import ThermalParameters

count = {"identify": 0, "identify_slab": 0}
for name in count:
    def wrap(method, key):
        def inner(self, *a, **k):
            count[key] += 1
            return method(self, *a, **k)
        return inner
    setattr(SystemIdentification, name, wrap(getattr(SystemIdentification, name), name))
if "--perturb" in sys.argv:
    _finish = SystemIdentification._finish
    def unrouted(self, now):
        self._slab_pair = None
        return _finish(self, now)
    SystemIdentification._finish = unrouted

NIGHT = datetime(2026, 1, 15, 23, 30, tzinfo=UTC)
PRICES = np.concatenate([np.full(20, 0.5), np.full(76, 2.0)])


def night(plant):
    exp = SystemIdentification(SysIdConfig(settle_hours=0.5, max_excursion_c=5.0))
    assert exp.arm(NIGHT, **({} if plant is None else {"plant": plant})), exp.result
    room, when = 20.0, NIGHT
    for _ in range(40):
        kw = exp.step(now=when, room_temp=room, outdoor_temp=0.0, price=0.5, price_horizon=PRICES,
                      learner_samples=5, max_power_kw=5.0, cop=3.0)
        room += ((kw or 0.0) * 3.0 - 0.2 * room) / 8.0 * 0.25
        when += timedelta(minutes=15)
    return exp.phase


base = ThermalParameters()
plants = [base, replace(base, slab_thermal_mass=10.0), replace(base, slab_thermal_mass=0.5, slab_heat_transfer=0.4)]
assert all(slab_mode_identifiability(p)[0] for p in plants)
phases = [night(p) for p in plants]
prod = dict(count)
phases.append(night(None))
print(f"RESULT finished_experiments={sum(p == PHASE_DONE for p in phases)} count")
print(f"RESULT documented_fit_runs={prod['identify']} count")
print(f"RESULT two_state_fit_runs={prod['identify_slab']} count")
print(f"RESULT control_documented_fit_runs={count['identify'] - prod['identify']} count")
cpu, thr = time.process_time() - _c0, max(time.thread_time() - _t0, 1e-9)
print(f"RESULT thread_factor={cpu / thr:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")) + " count")

#!/usr/bin/env python3
"""D6-s6 harness: two figures of how-it-works.md that are longer or shorter than the code's.

Metric: (1) what-ifs the fuse advisor asks in the first 27 days of a month (line 926: "answers, monthly");
  (2) the longest lead, in hours before the return, at which away.resolve starts the recovery ramp
  (line 1112: estimate plus the hour's margin, "capped at 24 hours").
Key: calls of the delivered simulate callback, and AwayState.recovery_active.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_docs_cadences.py
Expected (exact): fuse_questions_per_month=4, recovery_longest_lead_h=25.0; control recovery_lead_estimate_10h=11.0.
Perturbation: --perturb sets fuse_advisor.EVERY to 31 days and RECOVERY_MARGIN_HOURS out of the cap (total clipped at 24);
  the numbers go down to 1 and 24.0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, Linux, CPython 3.14.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time
from datetime import datetime, timedelta
from types import SimpleNamespace
sys.path[:0] = [os.getcwd(), "tests/hastub", "tests"]
_c0, _t0 = time.process_time(), time.thread_time()
from harness import UTC
from heatpump_optimizer import away, fuse_advisor
if "--perturb" in sys.argv:
    fuse_advisor.EVERY = timedelta(days=31)
T0 = datetime(2026, 2, 1, 6, 0, tzinfo=UTC)


def fuse_questions():
    asked = []
    async def simulate(cap_kw, _turn):
        asked.append(cap_kw)
        return {"overrides": {"power_cap_kw": cap_kw}, "projected_peak_kw": 5.0, "min_temp_margin": 0.0}
    async def stored():
        return None
    watch = fuse_advisor.FuseWatch()
    async def month():
        for half_hours in range(27 * 48):
            await watch.review(fuse_advisor.FuseQuestion(
                now=T0 + timedelta(minutes=30 * half_hours), amps=20.0, smaller=16.0, candidate_kw=11.0, stored=stored,
                take_turn=lambda: SimpleNamespace(owed=False, pin=lambda _k, make: make()), baseline_kw=lambda: 1.0,
                simulate=simulate, steady_key="monthly_steady_cost_delta"), blocked=None)
    asyncio.run(month())
    return len(asked), dict(watch.verdict)


class Underpowered:
    """A house the pump cannot warm: production's estimator then answers its own cap."""
    params = SimpleNamespace(max_electrical_power=1.0)
    def simulate_step(self, state, *_a, **_k):
        return state


def longest_lead(estimate):
    async def estimated(target):
        return estimate(target)
    if "--perturb" in sys.argv:
        inner = estimated
        async def estimated(target):
            return min(await inner(target), away.MAX_RECOVERY_HOURS - away.RECOVERY_MARGIN_HOURS)
    last = 0.0
    for quarter in range(1, 30 * 4 + 1):
        lead = quarter * 0.25
        state = asyncio.run(away.resolve(
            away.AwayConfig(), now=T0, presence_raw=None, presence_attributes=None, return_raw=None, comfort_temp=21.0,
            estimate_recovery=estimated, override_active=True, override_return_time=T0 + timedelta(hours=lead)))
        if state.recovery_active:
            last = lead
    return last


from heatpump_optimizer.thermal_model import ThermalState
cold = ThermalState(room_temperature=16.0)
asked, verdict = fuse_questions()
print("INFO verdict", verdict)
print(f"RESULT fuse_questions_per_month={asked} count")
print(f"RESULT recovery_longest_lead_h={longest_lead(lambda t: away.estimate_recovery_hours(Underpowered(), cold, t, -10.0))} h")
print(f"RESULT recovery_lead_estimate_10h={longest_lead(lambda _t: 10.0)} h")
cpu, thr = time.process_time() - _c0, max(time.thread_time() - _t0, 1e-9)
print(f"RESULT thread_factor={cpu / thr:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")) + " count")

#!/usr/bin/env python3
"""D6-s6 harness: does the snapshot drift alarm use the CUSUM primitive how-it-works.md line 1583 gives all three detectors?

Metric: calls of drift.Cusum.update made by each detector while it is fed a tripping signal; and the alarm's answer to an
  interrupted 20-day bias, which an accumulator with a per-sample allowance trips on and a day counter does not.
Key: entries into the production method Cusum.update, and SnapshotRing.alarmed.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_snapshot_alarm_primitive.py
Expected (exact): snapshot_cusum_updates=0, snapshot_alarmed_interrupted=0, cusum_alarmed_same_signal=1,
  controls window_cusum_updates=20 and cop_cusum_updates=20 (the two detectors the sentence is right about).
Perturbation: --perturb makes SnapshotRing.observe_bias fold each day into a Cusum; both snapshot numbers go up.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, Linux, CPython 3.14.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
from datetime import datetime, timedelta
sys.path[:0] = [os.getcwd(), "tests/hastub", "tests"]
_c0, _t0 = time.process_time(), time.thread_time()
from harness import UTC
from heatpump_optimizer import const, snapshots
from heatpump_optimizer.drift import Cusum

calls = [0]
_update = Cusum.update
def counted(self, *a, **k):
    calls[0] += 1
    return _update(self, *a, **k)
Cusum.update = counted

# The allowance and threshold the day rule corresponds to: the band, and five days a whole band beyond it.
def as_cusum():
    return Cusum(threshold=snapshots.BIAS_BAND_C * snapshots.BIAS_TRIP_DAYS, drift=snapshots.BIAS_BAND_C, side=1)

if "--perturb" in sys.argv:
    def folded(self, now, bias, healthy):
        self.__dict__.setdefault("_d6s6", as_cusum())
        changed = self._d6s6.update(now, float(bias))
        self.alarmed = self._d6s6.tripped
        return changed
    snapshots.SnapshotRing.observe_bias = folded

T0 = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
# Four days 2 degrees off, one day at 0.4, repeated for twenty days.
signal = [0.4 if d % 5 == 4 else 2.0 for d in range(20)]


def fed(fold):
    before = calls[0]
    for d, bias in enumerate(signal):
        fold(T0 + timedelta(days=d), bias)
    return calls[0] - before


ring = snapshots.SnapshotRing()
n_snap = fed(lambda when, b: ring.observe_bias(when, b, True))
reference = as_cusum()
fed(reference.update)
window = Cusum(threshold=const.VENT_CUSUM_THRESHOLD_C, drift=const.VENT_CUSUM_DRIFT_C, side=-1)
cop = Cusum(threshold=const.COP_HEALTH_THRESHOLD, drift=const.COP_HEALTH_DRIFT, side=1)
print(f"RESULT snapshot_cusum_updates={n_snap} count")
print(f"RESULT snapshot_alarmed_interrupted={int(ring.alarmed)} bool")
print(f"RESULT cusum_alarmed_same_signal={int(reference.tripped)} bool")
print(f"RESULT window_cusum_updates={fed(window.update)} count")
print(f"RESULT cop_cusum_updates={fed(cop.update)} count")
cpu, thr = time.process_time() - _c0, max(time.thread_time() - _t0, 1e-9)
print(f"RESULT thread_factor={cpu / thr:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")) + " count")

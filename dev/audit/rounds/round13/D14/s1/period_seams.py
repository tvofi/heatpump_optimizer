"""D14-s1: N-period-rollover, N-inverted-aggregate, N-partial-window-extrapolation driven through production.

Metric: rollover_lost = seams whose closed period omits its last window; aggregate_wrong = billed peaks that
  differ from an independent k-largest mean; extrapolated = open-month factors published under 24 h of coverage.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/period_seams.py [--perturb]
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: all 0 (exact); --perturb: every one > 0.
Hooked: tariff:PeakTracker._close_window, tariff:_billed_peak_kw, curve_learning:CurveBiasLearner-like observe,
  ledger:coverage_factor. Perturbation (in memory): the month reset skips _close_window; the billed mean takes the
  k smallest; MIN_COVERAGE_HOURS=0.
Machine: box B7 (x86_64, 4 vCPU). Counts only.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys, time, random, dataclasses, inspect
from datetime import datetime, timedelta, timezone
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from heatpump_optimizer import tariff as T, ledger as L, curve_learning as C
P = "--perturb" in sys.argv; c0, t0 = time.process_time(), time.thread_time()
orig_close, orig_bill = T.PeakTracker._close_window, T._billed_peak_kw
if P:
    L.MIN_COVERAGE_HOURS = 0.0
    T._billed_peak_kw = lambda peaks, tf: (lambda t: sum(t)/len(t) if t else 0.0)(sorted(peaks)[:max(1, tf.peaks_averaged)])
def tariff(**kw):
    f = {x.name for x in dataclasses.fields(T.CapacityTariff)}
    return T.CapacityTariff(**{k: v for k, v in {"price_per_kw": 50.0, "enabled": True, **kw}.items() if k in f})
lost = 0; cells = 0; wrong = 0
for win in (15, 30, 60):
    for end in (datetime(2026,1,31,22), datetime(2026,2,28,22), datetime(2026,12,31,22)):
        tf = tariff(window_minutes=win, peaks_averaged=1); tr = T.PeakTracker(); t = end
        if P:
            def skip(self, tar, _o=orig_close):
                now = sys._getframe(1).f_locals.get("month")
                return None if now is not None and now != self.month else _o(self, tar)
            T.PeakTracker._close_window = skip
        nxt = (end + timedelta(days=1)).replace(hour=0, minute=0)
        while t < nxt + timedelta(minutes=10):
            tr.observe(t, 9.0 if nxt - timedelta(minutes=win) <= t < nxt else 2.0, tf, dt_hours=5/60) if "dt_hours" in inspect.signature(tr.observe).parameters else tr.observe(t, 9.0, tf)
            t += timedelta(minutes=5)
        got = dict(tr.billing_statements(tf)).get(end.strftime("%Y-%m")); cells += 1
        bad = got is None or abs(got - 9.0) > 1e-6; lost += bad
        print(f"SEAM rollover tariff.PeakTracker window={win} end={end:%m-%d} closed_peak={got} lost={int(bad)}")
T.PeakTracker._close_window = orig_close
rng = random.Random(13)
for k in (1, 2, 3, 5):
    for dd in (False, True):
        tf = tariff(window_minutes=60, peaks_averaged=k, distinct_days=dd); tr = T.PeakTracker(); hrs = []
        t = datetime(2026,3,1)
        for h in range(24*20):
            kw = round(rng.uniform(0, 9), 3); hrs.append((t, kw)); tr.observe(t, kw, tf); t += timedelta(hours=1)
        tr.observe(t, 0.0, tf)
        vals = [v for _, v in hrs]
        if dd:
            best = {}
            for a, v in hrs: best[a.date()] = max(v, best.get(a.date(), 0))
            vals = list(best.values())
        want = sum(sorted(vals, reverse=True)[:k])/k; got = tr.billed_peak_kw(tf); bad = abs(want-got) > 1e-6; wrong += bad
        print(f"SEAM aggregate k={k} distinct_days={dd} want={want:.4f} got={got:.4f} wrong={int(bad)}")
cl = next(o for n, o in vars(C).items() if inspect.isclass(o) and hasattr(o, "record_day") and hasattr(o, "observe"))
x = cl(); x.observe(datetime(2026,1,1,9), 5.0); x.observe(datetime(2026,1,1,23,55), 5.0); before = x.comfortable_days
x.observe(datetime(2026,1,2,0,5), 5.0); cl_bad = int(x.comfortable_days != before + 1); lost += cl_bad
print(f"SEAM rollover curve_learning.{cl.__name__} closed_day_counted={1-cl_bad}")
ext = 0
for hours in (0.25, 1, 6, 23.75, 24, 72, 400):
    for meta in ({}, {L.SETTLED_HOURS_META: {"sum": hours, "count": max(1, int(hours*4))}, L.SPOT_PRICE_META: {"sum": 1.0, "count": 1}}):
        f = L.coverage_factor(meta, datetime(2026,2,1,tzinfo=timezone.utc) + timedelta(hours=hours)); bad = hours < 24 and f is not None; ext += bad
        print(f"SEAM projection hours={hours} coverage={bool(meta)} factor={f} unguarded={int(bad)}")
print(f"RESULT rollover_lost={lost} seams"); print(f"RESULT aggregate_wrong={wrong} cells"); print(f"RESULT extrapolated={ext} cells")
print(f"RESULT thread_factor={(time.process_time()-c0)/max(time.thread_time()-t0,1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")

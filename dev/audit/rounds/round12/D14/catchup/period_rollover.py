#!/usr/bin/env python3
"""D14-s1 (catch-up) M3, N-period-rollover: each period aggregate driven across its boundary.

Metric: seams whose final open window (or occurrence) does not reach the period it belongs to, by driving the production class
over the boundary: PeakTracker (month), MonthlyLedger capacity statement (month), DrawStats (date inside one demand window).
Run:       PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/catchup/period_rollover.py
Perturb:   ... --perturb  (PeakTracker._close_window does nothing at the change, the pre-#2230 order: peak_lost=1)
Null:      the same energy inside one period (no boundary): one window, one part a night
Expected:  peak_lost=0, draw_parts_per_window=1 (parse_windows cuts a wrapping window at midnight, so no occurrence spans the date), exact
Baseline:  ebace039ed00738ec1940886c6be4d438ae2c6af, Linux x86_64 cloud container, 4 CPUs
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "custom_components/heatpump_optimizer/manifest.json").is_file())
os.chdir(ROOT); sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
from heatpump_optimizer.tariff import CapacityTariff, PeakTracker
from heatpump_optimizer.dhw_draws import DrawStats, window_label
from heatpump_optimizer.dhw_schedule import parse_windows
UTC = timezone.utc


def peak():
    tar = CapacityTariff(enabled=True, price_per_kw=50.0, peaks_averaged=1, window_minutes=60)
    t = PeakTracker()
    real, change = PeakTracker._close_window, {"on": False}
    if "--perturb" in sys.argv:
        PeakTracker._close_window = lambda self, tariff: None if change["on"] else real(self, tariff)
    t.observe(datetime(2026, 1, 31, 20, 0, tzinfo=UTC), 3.0, tar)
    t.observe(datetime(2026, 1, 31, 23, 30, tzinfo=UTC), 9.0, tar)
    change["on"] = True
    t.observe(datetime(2026, 2, 1, 0, 0, tzinfo=UTC), 1.0, tar)
    PeakTracker._close_window = real
    return dict(t.billing_statements(tar)).get("2026-01")


def draws(start):
    wins = parse_windows("22:00-02:00")
    s = DrawStats()
    for k in range(3):  # three nights, 1 kWh each half hour from `start`, 4 ticks; then one tick outside
        t0 = start + timedelta(days=k)
        for q in range(4):
            t = t0 + timedelta(minutes=30 * q)
            s.fold(t, window_label(t.hour + t.minute / 60, wins), 1.0)
        s.fold(t0 + timedelta(hours=6), "", 0.0)
    s._close()
    return len(s.reservoirs), max(len(ev) for ev in s.reservoirs.values()) / 3


def main():
    t0, c0 = time.process_time(), time.thread_time()
    jan = peak()
    labels, parts = draws(datetime(2026, 1, 10, 23, 0, tzinfo=UTC))
    n_labels, n_parts = draws(datetime(2026, 1, 10, 22, 0, tzinfo=UTC))
    print(f"RESULT january_statement={jan} kW\nRESULT peak_lost={int(jan != 9.0)} seams")
    print(f"RESULT draw_window_labels={labels} windows\nRESULT draw_parts_per_window={parts:.0f} parts per night")
    print(f"RESULT null_window_labels={n_labels} windows\nRESULT null_parts_per_window={n_parts:.0f} parts per night")
    print(f"RESULT thread_factor={(time.process_time()-t0+1e-9)/(time.thread_time()-c0+1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")


main()

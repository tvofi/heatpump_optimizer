"""Probe: tariff.PeakTracker.observe across a month boundary; the ending month's final window (the
largest, 9 kW at 23:00-24:00 on Jan 31) must be in closed_peaks.
Command: PYTHONPATH=tests/hastub python3 harnesses/N-period-rollover/probe_tariff.py --repo ."""
import argparse, os, sys
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="."); a = ap.parse_args()
os.chdir(a.repo); sys.path.insert(0, "tests")
import harness  # noqa
from datetime import datetime, timezone, timedelta
from heatpump_optimizer.tariff import PeakTracker, CapacityTariff
t = CapacityTariff(enabled=True, price_per_kw=50.0, peaks_averaged=3, window_minutes=60)
pt = PeakTracker()
base = datetime(2026, 1, 31, 20, 0, tzinfo=timezone.utc)
for h, kw in enumerate([2.0, 3.0, 4.0, 9.0]):
    pt.observe(base + timedelta(hours=h, minutes=10), kw, t)
pt.observe(datetime(2026, 2, 1, 0, 10, tzinfo=timezone.utc), 1.0, t)
print(f"closed_month={pt.closed_month} closed_peaks={pt.closed_peaks}")
print(f"RESULT final_window_in_closed={int(any(abs(p - 9.0) < 1e-9 for p in pt.closed_peaks))}")

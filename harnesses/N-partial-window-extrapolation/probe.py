#!/usr/bin/env python3
"""Probe for the N-partial-window-extrapolation instance coordinator._raise_cop_issue.

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 harnesses/N-partial-window-extrapolation/probe.py

Drives the production HeatPumpOptimizerCoordinator._raise_cop_issue with a steady
1 kWh/h load (month-to-date kWh = hours elapsed), 1.0/kWh prices and a 10 %
COP shortfall, and reads the ``cost_month`` placeholder of the repair issue it
raises. A steady load's true month is 720 kWh -> 72 per month. Metric:
cost_month at each instant, and the ratio max/min across the first day.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.getcwd())
from custom_components.heatpump_optimizer import coordinator as c  # noqa: E402

seen = {}


def run(now):
    month_start = now.replace(day=1, hour=0, minute=0)
    kwh = (now - month_start).total_seconds() / 3600.0
    stub = SimpleNamespace(
        _ledger=SimpleNamespace(month_summary=lambda key: {"spot": {"kwh": kwh}}),
        _prices=[{"total": 1.0}] * 4, _measured_cop=SimpleNamespace(cop=2.7), currency="EUR", hass=None)
    cap = {}
    with mock.patch.object(c.dt_util, "now", return_value=now), \
            mock.patch.object(c, "_create_issue", lambda *a, **k: cap.update(k["translation_placeholders"])):
        c.HeatPumpOptimizerCoordinator._raise_cop_issue(stub, 3.0)
    return float(cap["cost_month"])


points = [datetime(2027, 3, 1, 0, 15, tzinfo=timezone.utc), datetime(2027, 3, 1, 12, 0, tzinfo=timezone.utc),
          datetime(2027, 3, 1, 23, 45, tzinfo=timezone.utc), datetime(2027, 3, 15, 0, 15, tzinfo=timezone.utc)]
vals = [run(p) for p in points]
for p, v in zip(points, vals):
    print(f"RESULT cost_month_{p:%dT%H%M}={v:.0f} currency")
day1 = vals[:3]
print(f"RESULT first_day_swing_ratio={max(day1) / max(min(day1), 1e-9):.1f} x")
print("RESULT true_cost_month=72 currency")
import time
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}")

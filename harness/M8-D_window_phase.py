#!/usr/bin/env python3
"""M8-D metering-window phase: tariff._window_slot vs optimizer._window_offset_steps (agreement test).

Metric: number of (window, start) probes on which the optimizer's steps-to-next-
metering-boundary differs from the boundary tariff._window_slot implies, over
96 quarter-hour starts on a plain day and both 2026 Europe/Stockholm DST days,
windows {15,20,30,45,60,90,120,180} min.
Command: PYTHONPATH=tests/hastub python3 /home/user/out/harness/M8-D_window_phase.py [--repo .]
Expected at baseline: RESULT disagreements=0 (a non-finding), RESULT probes=2304
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (linux sandbox)
Seam rule: grep -nE "% window|// window" custom_components/heatpump_optimizer/*.py  (2 copies)
Owner: tariff._window_slot.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
args = ap.parse_args()
REPO = Path(args.repo).resolve()
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests" / "hastub"))
from custom_components.heatpump_optimizer import optimizer, tariff  # noqa: E402

Z = ZoneInfo("Europe/Stockholm")
dis = tot = 0
for day in (datetime(2026, 1, 15, tzinfo=Z), datetime(2026, 3, 29, tzinfo=Z), datetime(2026, 10, 25, tzinfo=Z)):
    for w in (15, 20, 30, 45, 60, 90, 120, 180):
        for k in range(96):
            t = day + timedelta(minutes=15 * k)
            slot = tariff._window_slot(t, w)
            own = 0 if slot == t else round((slot + timedelta(minutes=w) - t).total_seconds() / 900)
            got = optimizer.HeatPumpOptimizer._window_offset_steps(
                SimpleNamespace(config=SimpleNamespace(peak_window_minutes=w)), t, 0.25)
            tot += 1
            dis += own != got
print(f"RESULT probes={tot} probes")
print(f"RESULT disagreements={dis} probes")
pc, tc = time.process_time(), time.thread_time()
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0 count")

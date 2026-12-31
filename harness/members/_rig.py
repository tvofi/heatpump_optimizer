"""Shared rig for the m4tariff harnesses (round 12, D2, step M4).

Imported by the harnesses in this directory; not a harness itself. Sets the
thread pin and HASTUB_TZ before numpy / homeassistant import, puts tests/
and custom_components/ on sys.path (cwd = repository root), and builds a
real HeatPumpOptimizerCoordinator on FakeHass with an injected price list.
"""
import os
import resource
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
os.environ.setdefault("HASTUB_TZ", "Europe/Stockholm")

_ROOT = os.getcwd()
for _p in ("tests", "custom_components", "tests/hastub"):
    _ap = os.path.join(_ROOT, _p)
    if _ap not in sys.path:
        sys.path.insert(0, _ap)

_T0_PROC = time.process_time()
_T0_THR = time.thread_time()

import numpy as np  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from zoneinfo import ZoneInfo  # noqa: E402

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402,F401
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

STHLM = ZoneInfo("Europe/Stockholm")
UTC = timezone.utc

PROFILES = ("flat", "shoulder", "summer_negative", "summer_typical",
            "winter_extreme", "winter_moderate", "winter_narrow", "winter_typical")


def base_cfg(**extra):
    cfg = {
        "tibber_token": "x",
        "weather_entity": "weather.home",
        "target_temperature": 21.0,
        "min_temperature": 17.0,
        "max_temperature": 23.0,
    }
    cfg.update(extra)
    return cfg


def coord(entries, states=None, **cfg):
    built = HeatPumpOptimizerCoordinator(FakeHass(states or {}), FakeEntry(data=base_cfg(**cfg)))
    built._prices = list(entries)
    return built


def entries_from(fn, start_utc, hours, minutes):
    """Price rows every ``minutes`` from ``start_utc`` for ``hours``; value fn(utc instant)."""
    out = []
    n = int(hours * 60 // minutes)
    for i in range(n):
        t = start_utc + timedelta(minutes=minutes * i)
        out.append({"total": float(fn(t)), "starts_at": t.astimezone(STHLM).isoformat(),
                    "level": "NORMAL"})
    return out


def footer():
    proc = time.process_time() - _T0_PROC
    thr = time.thread_time() - _T0_THR
    print(f"RESULT thread_factor={proc / thr if thr > 0 else 1.0:.3f}")
    try:
        print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    except OSError:
        print("RESULT load1=nan")
    ru = resource.getrusage(resource.RUSAGE_SELF)
    print(f"RESULT swapins={getattr(ru, 'ru_majflt', 0)}")

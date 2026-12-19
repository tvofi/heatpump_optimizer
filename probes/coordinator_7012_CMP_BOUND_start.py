"""Probe: coordinator.py:7012 CMP_BOUND (start of the window) in HeatPumpOptimizerCoordinator._solar_forecast_view.

Mutant: `            if t <= now or t > horizon:`
Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/coordinator_7012_CMP_BOUND_start.py
Instrumented: the real _solar_forecast_view (published as the "solar_forecast" attribute,
  coordinator.py:7708) on a duck-typed coordinator whose Open-Meteo forecast holds hourly points
  from now-2 h to now+50 h, with the module's dt_util.utcnow pinned to an exact hour boundary
  (2026-12-19 12:00:00+00:00), i.e. now and now+48 h fall exactly on forecast timestamps. Live
  utcnow() carries microseconds, so this alignment is a frozen-clock or coincidence case.
Metric keys: n_points = number of published points; first_t / last_t = their interval starts.
Arms: orig, mutant, null (comment-only edit).
"""
import os, sys, types
from datetime import datetime, timedelta, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402

F = "custom_components/heatpump_optimizer/coordinator.py"
L = 7012
OLD = "            if t < now or t > horizon:"
ARMS = {"orig": None, "mutant": "            if t <= now or t > horizon:", "null": OLD + "  # probe-null"}
NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
times = [NOW + timedelta(hours=k) for k in range(-2, 51)]
series = types.SimpleNamespace(times=times, values=[100.0 + k for k in range(len(times))], resolution=timedelta(hours=1))

for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    mod.dt_util = types.SimpleNamespace(utcnow=lambda: NOW)
    fake = types.SimpleNamespace(_open_meteo=types.SimpleNamespace(forecast=series))
    pts = mod.HeatPumpOptimizerCoordinator._solar_forecast_view(fake)
    print(f"RESULT {arm}.n_points={len(pts)} first_t={pts[0]['t']} last_t={pts[-1]['t']}")

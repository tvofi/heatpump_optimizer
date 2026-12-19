#!/usr/bin/env python3
"""A03 D5 harness: OptimizationResult.compressor_starts comment vs the value the solve publishes.

Run from the tree root:  PYTHONPATH=tests/hastub python3 <this> --root .
Instrumented symbol: custom_components.heatpump_optimizer.optimizer:HeatPumpOptimizer.optimize
(-> _build_result -> compressor_starts). Key of the count: the PUBLISHED result.compressor_starts
against the off->on edges of result.power_schedule (the space heating schedule) under the plan's
running rule (thermal_model.MIN_RUNNING_DRAW_KW), as the field comment names it.
RESULT comment_says_space=1 when the comment above the field says "space heating schedule".
RESULT mismatch=1 when that comment is present and the published value differs from the space-only count.
Null control: the same solve with DHW disabled, where space is the whole draw (mismatch_null).
"""
import argparse, os, sys, re
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
sys.path.insert(0, os.path.abspath(a.root)); sys.path.insert(0, os.path.join(os.path.abspath(a.root), "tests", "hastub"))
from datetime import datetime, timezone
import numpy as np
from custom_components.heatpump_optimizer import optimizer as O
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, MIN_RUNNING_DRAW_KW

src = open(os.path.join(a.root, "custom_components/heatpump_optimizer/optimizer.py"), encoding="utf-8").read()
m = re.search(r"\n((?:\s*#:[^\n]*\n)+)\s*compressor_starts: int", src)
comment = m.group(1) if m else ""
says_space = int("space heating schedule" in comment)

def edges(x):
    on = np.asarray(x, float) > MIN_RUNNING_DRAW_KW
    return int(np.sum(on & ~np.r_[False, on[:-1]]))

def run(dhw):
    p = ThermalParameters(dhw_enabled=dhw, dhw_tank_volume=200.0)
    opt = O.HeatPumpOptimizer(ThermalModel(p), O.OptimizationConfig(horizon_hours=12.0))
    n = opt.config.n_steps
    hours = np.arange(n) * 0.25
    prices = 1.0 + 0.8 * np.sin(hours / 24 * 2 * np.pi * 2)
    st = ThermalState(room_temperature=20.5, slab_temperature=22.0, dhw_temperature=44.0)
    res = opt.optimize(inputs=O.SolveInputs(state=st, forecast=O.ForecastSeries(
        prices=prices, outdoor_temps=np.full(n, -2.0)), start_time=datetime(2026, 1, 12, 0, 0, tzinfo=timezone.utc)))
    return res.compressor_starts, edges(res.power_schedule), edges(np.asarray(res.power_schedule) + np.asarray(res.dhw_power_schedule or np.zeros(n)))

pub, space, total = run(True)
pub0, space0, _ = run(False)
print(f"RESULT comment_says_space={says_space}")
print(f"RESULT published_starts={pub}")
print(f"RESULT space_schedule_edges={space}")
print(f"RESULT combined_draw_edges={total}")
print(f"RESULT mismatch={int(says_space and pub != space)}")
print(f"RESULT mismatch_null={int(says_space and pub0 != space0)}")

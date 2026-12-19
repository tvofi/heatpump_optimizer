"""D0-s1 F1 harness: the DHW path's first space multi-start brackets the plan's energy only from below.

Metric (one line): J = OptimizationResult.objective_value of the SHIPPED plan (HeatPumpOptimizer.optimize,
  every stage after the multi-start included); delta_pct = 100*(J_base - J_arm)/|J_base| per cell.
Count key: the shipped OptimizationResult.objective_value the production seam returns.
Arms:  base  production as is.
       high  optimizer:_dhw_space_starts gets ONE extra start appended: the price-ranked bang-bang start at
             HIGH_FRAC (default 1.5) x max(guess energy, reference energy) -- the one-line edit
             `ranked(max(energy, ref_kwh) * 1.5)` inside its _unique_starts list.
Feasibility parity: the shipped plan's minimum room (upper zone if two-zone) temperature and its
  dhw_breach_cost, per arm; the objective itself prices comfort and hot-water shortfall.
Instrumented symbol: custom_components.heatpump_optimizer.optimizer:_dhw_space_starts (wrapped),
  HeatPumpOptimizer.optimize (driven).
Perturbation: the arm itself (HIGH_FRAC=1.5 vs the base); HIGH_FRAC=0 appends the all-off start, which
  _unique_starts already holds via _lower_bound_start's sibling, so delta must read 0 (null of the wrapper).
Null control: the `flat` profile cells of the same arms.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D0/s1/highseed.py CELL [CELL ...]   (CELL: cells.py line)
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Thread-pinned to 1 BLAS thread.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
from unittest import mock
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import race
from race import om
FRAC = float(os.environ.get("HIGH_FRAC", "1.5"))
ORIG = om._dhw_space_starts


def high(guess, init_base, reference_power, headroom, prices, p_max, dt, two_zone):
    out = ORIG(guess, init_base, reference_power, headroom, prices, p_max, dt, two_zone)
    e = float(np.sum(np.minimum(init_base, headroom)) * dt)
    ref = float(np.sum(np.minimum(reference_power[: len(headroom)], headroom)) * dt)
    s = np.asarray(np.minimum(om._price_ranked_start(prices, max(e, ref) * FRAC, p_max, dt), headroom), float)
    return om._unique_starts(out + [s])


def shipped(cell, arm):
    f, profile, a = cell.split("/")
    ctx = mock.patch.object(om, "_dhw_space_starts", high) if arm == "high" else mock.patch.object(om, "_dhw_space_starts", ORIG)
    with ctx:
        opt, res = race.run_coord_cell(a, profile) if f == "coordinator.py" else race.run_plan_cell(a, profile)
    return res


def feas(res):
    two = bool(res.upper_temp_trajectory)
    room = np.asarray(res.upper_temp_trajectory if two else res.room_temp_trajectory, float)
    return float(room.min()), float(res.dhw_breach_cost)


for cell in sys.argv[1:]:
    rb, rh = shipped(cell, "base"), shipped(cell, "high")
    jb, jh = float(rb.objective_value), float(rh.objective_value)
    cb, ch = float(rb.predicted_cost), float(rh.predicted_cost)
    (mb, db), (mh, dh) = feas(rb), feas(rh)
    print(f"RESULT {cell} J_base={jb:.5f} J_high={jh:.5f} delta_pct={100*(jb-jh)/abs(jb):+.4f} "
          f"cost_base={cb:.4f} cost_high={ch:.4f} room_min_base={mb:.3f} room_min_high={mh:.3f} dhw_breach_base={db:.4f} dhw_breach_high={dh:.4f} step0_differs={not np.allclose(rb.power_schedule[:1], rh.power_schedule[:1], atol=1e-6)}")

"""D0-s1 shipped-objective probe: J = OptimizationResult.objective_value of the shipped plan per cell, plus bill,
min room (upper zone if two-zone), dhw_breach_cost, and the solve's multi-start candidate counts.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D0/s1/shipj.py CELL [CELL ...]   (CELL: cells.py line)
Metric: J per cell (objective units, SEK-scaled production objective); compare two readings (before/after a
  production edit) cell by cell: delta_pct = 100*(J_before - J_after)/|J_before|.
Count key: the shipped OptimizationResult.objective_value; ncand = len(candidates) per _multi_start_minimize call.
Instrumented symbol: heatpump_optimizer.optimizer:_multi_start_minimize (counted), HeatPumpOptimizer.optimize (driven).
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. 1 BLAS thread.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import race
for cell in sys.argv[1:]:
    cap, opt, res = race.capture_cell(cell)
    two = bool(res.upper_temp_trajectory)
    room = np.asarray(res.upper_temp_trajectory if two else res.room_temp_trajectory, float)
    print(f"RESULT {cell} J={res.objective_value:.6f} bill={res.predicted_cost:.4f} room_min={room.min():.3f} "
          f"dhw_breach={res.dhw_breach_cost:.4f} ncand={','.join(str(len(c['candidates'])) for c in cap.calls)} "
          f"step0={res.power_schedule[0]:.4f}")

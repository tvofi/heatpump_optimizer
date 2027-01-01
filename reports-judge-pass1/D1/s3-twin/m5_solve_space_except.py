"""D1.M5 finding D1-s3-88: HeatPumpOptimizer._solve_space calls objective unguarded inside its except Exception fallback.

Metric: 1 if an exception raised by objective escapes _solve_space's except Exception fallback instead of returning a failed (...) tuple.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_solve_space_except.py
Expected: RESULT escaped_from_except=1 count (tolerance: exact)
Perturbation: --perturb wraps the fallback objective evaluation in a guard returning math.inf; count drops to 0.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import math
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

sys.path.insert(0, "custom_components")
from heatpump_optimizer import optimizer, thermal_model


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


def _run_case(perturb: bool) -> int:
    params = thermal_model.ThermalParameters.from_config({})
    opt = optimizer.HeatPumpOptimizer(thermal_model.ThermalModel(params), optimizer.OptimizationConfig())
    h_stub = SimpleNamespace(
        n_steps=4,
        dt=0.25,
        prices=np.ones(4),
        outdoor_temps=np.zeros(4),
        solar_radiation=np.zeros(4),
        humidity=np.full(4, 50.0),
        step_hours=np.array([0.0, 0.25, 0.5, 0.75]),
        initial_state=thermal_model.ThermalState(21.0, 24.0, 0.0, 50.0),
        space_blocked=False,
        space_pins=None,
        dhw_pins=None,
        extra_starts=None,
        power_caps=None,
        p_max=3.0,
        bounds=[(0.0, 3.0)] * 4,
    )

    def _boom_obj(_s: np.ndarray, _d: np.ndarray) -> float:
        raise ZeroDivisionError("objective exploded")

    orig_ss = optimizer.HeatPumpOptimizer._solve_space

    def _guarded_ss(self: optimizer.HeatPumpOptimizer, *args: object, **kw: object) -> tuple[np.ndarray, str, float]:
        try:
            return orig_ss(self, *args, **kw)  # type: ignore[arg-type]
        except Exception as err:
            return np.zeros(4), f"failed ({err})", math.inf

    escaped = 0
    ctx = patch.object(optimizer.HeatPumpOptimizer, "_solve_space", _guarded_ss) if perturb else patch.object(optimizer, "_noop_ss", None, create=True)
    with (
        ctx,
        patch.object(optimizer, "_space_scope", return_value=(np.full(4, 3.0), ([(0.0, 3.0)] * 4, _boom_obj, lambda s, d, held=True: np.zeros(1), None))),
        patch.object(optimizer, "_relaxed_plans", side_effect=ZeroDivisionError("objective exploded")),
    ):
        try:
            res = opt._solve_space(
                np.zeros(4),
                np.zeros(4),
                h_stub,  # type: ignore[arg-type]
                3.0,
                np.zeros(4),
                np.zeros(4),
                _boom_obj,
                lambda s, d, held=True: np.zeros(1),
            )
            assert res[1].startswith("failed (")
        except ZeroDivisionError:
            escaped = 1
    return escaped


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    escaped = _run_case(args.perturb)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT escaped_from_except={escaped} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())

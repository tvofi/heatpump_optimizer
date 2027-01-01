"""D1.M5 finding D1-s3-85: HeatPumpOptimizer._co_optimize leaks _space_avail and _dhw_requirement when discarding a candidate pass.

Metric: count of 3 state-mismatch assertions where _space_avail or _dhw_requirement retains discarded candidate state while _co_optimize returns the original plan.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_co_opt_leak.py
Expected: RESULT leaked_state_count=3 count (tolerance: exact)
Perturbation: --perturb wraps _co_optimize to restore (_space_avail, _dhw_requirement) whenever the original plan is returned; count drops to 0.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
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
    orig_avail = np.array([1.0, 1.0, 1.0, 1.0])
    orig_req = 12.3
    h_stub = SimpleNamespace(step_hours=np.array([0.0, 0.25, 0.5, 0.75]), dt=0.25)
    planner = SimpleNamespace(_dhw_coil_wood_forecast=lambda *_a: None)
    sp_in = np.array([3.0, 1.0, 1.0, 1.0])
    dhw_in = np.array([0.0, 2.0, 0.0, 0.0])

    orig_co_opt = optimizer.HeatPumpOptimizer._co_optimize

    def _patched(self: optimizer.HeatPumpOptimizer, h: object, **kw: object) -> tuple[np.ndarray, np.ndarray, str]:
        kept = (
            None if self._space_avail is None else self._space_avail.copy(),
            self._dhw_requirement,
        )
        res = orig_co_opt(self, h, **kw)  # type: ignore[arg-type]
        if res[0] is kw["space_power"] and res[1] is kw["dhw_power"]:
            self._space_avail, self._dhw_requirement = kept
        return res

    leaked = 0

    def _invoke(build_sched: np.ndarray, build_req: float, solve_space: object) -> None:
        nonlocal leaked
        opt._space_avail = orig_avail.copy()
        opt._dhw_requirement = orig_req
        ctx = (
            patch.object(optimizer.HeatPumpOptimizer, "_co_optimize", _patched)
            if perturb
            else patch.object(optimizer, "_co_optimize_noop", None, create=True)
        )
        with (
            ctx,
            patch.object(optimizer, "_dhw_build", return_value=(SimpleNamespace(schedule=build_sched), build_req)),
        ):
            sp_out, dhw_out, status_out = opt._co_optimize(
                h_stub,  # type: ignore[arg-type]
                space_power=sp_in,
                dhw_power=dhw_in,
                status="optimal",
                best_score=10.0,
                solve_space=solve_space,  # type: ignore[arg-type]
                p_max=3.0,
                planner=planner,  # type: ignore[arg-type]
            )
        assert sp_out is sp_in and dhw_out is dhw_in and status_out == "optimal"
        if opt._space_avail is None or not np.array_equal(opt._space_avail, orig_avail):
            leaked += 1
        if opt._dhw_requirement != orig_req:
            leaked += 1

    def _boom_solve(_replanned: np.ndarray, _sp: np.ndarray) -> tuple[np.ndarray, str, float]:
        opt._space_avail = np.array([0.0, 0.0, 0.0, 0.0])
        raise RuntimeError("candidate solve failed")

    # Case 1: exception after _dhw_build and solve_space mutated _dhw_requirement and _space_avail (2 leaks)
    _invoke(np.array([1.0, 0.0, 0.0, 0.0]), 99.9, _boom_solve)
    # Case 2: same-schedule early return after _dhw_build mutated _dhw_requirement (1 leak)
    _invoke(dhw_in.copy(), 77.7, _boom_solve)
    return leaked


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    leaked = _run_case(args.perturb)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT leaked_state_count={leaked} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())

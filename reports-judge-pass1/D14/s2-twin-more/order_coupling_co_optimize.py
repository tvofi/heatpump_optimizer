#!/usr/bin/env python3
"""Measure un-restored optimizer state after HeatPumpOptimizer._co_optimize rejects a replan.

Metric: count of attribute leaks across the early-return (allclose) and except
branches of HeatPumpOptimizer._co_optimize when the replan is not adopted.
Command:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2-twin/order_coupling_co_optimize.py [--null | --perturb]
Expected:  leaked_attrs=3 at 9b111749ab (1 early-return + 2 except); --null -> 0; --perturb -> 0 (to_zero).
Baseline:  9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux x86_64 4 vCPU.
Hooked:    custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._co_optimize.
"""
from __future__ import annotations

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "custom_components"))

from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters  # noqa: E402


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _make_opt() -> HeatPumpOptimizer:
    params = ThermalParameters.from_config({"two_zone": False, "dhw": True})
    cfg = OptimizationConfig(horizon_hours=1, time_step_minutes=15)
    return HeatPumpOptimizer(ThermalModel(params), cfg)


def _run_case(kind: str, restore_fix: bool) -> int:
    opt = _make_opt()
    kept_avail = np.array([1.0, 1.0, 1.0, 1.0])
    kept_req = object()
    new_req = object()
    new_avail = np.array([0.25, 0.25, 0.25, 0.25])
    opt._space_avail = kept_avail
    opt._dhw_requirement = kept_req

    space_power = np.array([3.0, 3.0, 0.0, 0.0])
    dhw_power = np.array([1.0, 0.0, 0.0, 0.0])
    h = SimpleNamespace(step_hours=np.array([0.0, 0.25, 0.5, 0.75]), dt=0.25)

    class _Planner:
        def _dhw_coil_wood_forecast(self, *_a, **_kw):
            return None

    def _fake_dhw_build(*_a, **_kw):
        sched = dhw_power.copy() if kind in ("early_return",) else np.array([2.0, 0.0, 0.0, 0.0])
        return SimpleNamespace(schedule=sched), new_req

    def _solve_space(_replanned, _prev):
        opt._space_avail = new_avail
        if kind == "exception":
            raise RuntimeError("boom")
        return space_power, "optimal", -100.0

    orig = HeatPumpOptimizer._co_optimize

    def _patched_co_opt(self, *args, **kwargs):
        ka, kr = self._space_avail, self._dhw_requirement
        sp, dp, st = orig(self, *args, **kwargs)
        if restore_fix and dp is dhw_power:
            self._space_avail, self._dhw_requirement = ka, kr
        return sp, dp, st

    with patch.object(opt_mod, "_dhw_build", _fake_dhw_build), \
         patch.object(opt_mod, "_hot_water_better", lambda *_a, **_kw: kind == "adopt"), \
         patch.object(HeatPumpOptimizer, "_co_optimize", _patched_co_opt):
        _sp, out_dhw, _st = opt._co_optimize(
            h, space_power=space_power, dhw_power=dhw_power, status="optimal",
            best_score=0.0, solve_space=_solve_space, p_max=3.0, planner=_Planner(),
        )

    if kind == "adopt":
        # Adopted replan must retain the matching requirement (null control).
        return int(out_dhw is dhw_power or opt._dhw_requirement is not new_req)
    leaked = int(opt._dhw_requirement is not kept_req) + int(opt._space_avail is not kept_avail)
    return leaked


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    sw0 = _swapins()

    restore_fix = "--perturb" in argv
    if "--null" in argv:
        leaked = _run_case("adopt", restore_fix=False)
        print("RESULT mode=null flag")
        print(f"RESULT leaked_attrs={leaked} count")
    else:
        early = _run_case("early_return", restore_fix=restore_fix)
        exc = _run_case("exception", restore_fix=restore_fix)
        print(f"RESULT mode={'perturb' if restore_fix else 'baseline'} flag")
        print(f"RESULT leaked_early_return={early} count")
        print(f"RESULT leaked_exception={exc} count")
        print(f"RESULT leaked_attrs={early + exc} count")

    pc = time.process_time() - t0
    tc = time.thread_time() - th0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

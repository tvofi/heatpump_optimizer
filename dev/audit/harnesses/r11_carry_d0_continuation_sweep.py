#!/usr/bin/env python3
"""R11-CARRY-D0-CONTINUATION (#3881): does the two-zone half-price
continuation ever ship a storage plan worse than the multi-start without it?

tests/features.py's R9-F2.1 P3 check solves one buffer-tank start (55 C) and
asserts a strict gain there; it says nothing about any other start. This
harness is that check's storage solve with the tank start as a parameter,
swept over 35, 38, 40, 42, 45, 50 and 55 C, each solved twice in one run:

  j_on   -- production's `HeatPumpOptimizer.optimize`, continuation live.
  j_off  -- the same solve with `_multi_start_minimize`'s `move_starts`
            forced to the parameter's own default identity: the plain
            multi-start, reached by one parameter, not by a second copy.
  regression = j_on - j_off. Positive is the defect #3881 names: the
            continuation's plan scores worse, under the true objective, than
            the plan the multi-start reaches without it.

Null arm, exact: `move_starts` returns its candidates untouched unless
`two_zone_enabled`, so the single-zone solve at each start must ship the
same schedule bit-identically on and off (`single_zone_bit_identical=1`);
a 0 there means the probe reads noise, not the continuation.

The figures move with the OpenBLAS kernel class; read them under each with

    bash tools/audit/seat/cloud-setup.sh --kernels \\
        python3 dev/audit/harnesses/r11_carry_d0_continuation_sweep.py

One RESULT line per start and arm, then `worst_regression` (the maximum of
`regression` over the starts) and thread_factor/load1/swapins per the
harness contract. No EXPECTED RESULT line: every figure is kernel-dependent.
"""
def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


import os  # noqa: E402
import resource  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from datetime import datetime  # noqa: E402
from unittest import mock  # noqa: E402

ROOT = str(repo_root(__file__))
os.chdir(ROOT)
for _part in ("custom_components", os.path.join("tests", "hastub"), "tests"):
    sys.path.insert(0, os.path.join(ROOT, _part))

import numpy as np  # noqa: E402

from profiles import house, prices, solve_inputs, weather  # noqa: E402
from heatpump_optimizer import optimizer as optm  # noqa: E402
from heatpump_optimizer.optimizer import (  # noqa: E402
    HeatPumpOptimizer, OptimizationConfig)
from heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel, ThermalParameters, ThermalState)

FULL_MS = optm._multi_start_minimize
STARTS_C = (35.0, 38.0, 40.0, 42.0, 45.0, 50.0, 55.0)


def nocont_ms(objective, starts, bounds, *a, **kw):
    """The production multi-start with the continuation removed."""
    kw = dict(kw)
    kw["move_starts"] = lambda cands, maxiter: cands
    return FULL_MS(objective, starts, bounds, *a, **kw)


def storage_solve(two_zone, tank_c, continuation=True):
    """features.py's _f21_storage_solve, the tank start a parameter."""
    cfg = house(two_zone=two_zone, dhw=False, buffer_tank_volume=750.0,
                buffer_max_temperature=70.0, mixing_valve_mode="manual")
    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = False
    opt = HeatPumpOptimizer(
        ThermalModel(params),
        OptimizationConfig(
            horizon_hours=24, time_step_minutes=15,
            target_temp=cfg["target_temperature"],
            min_temp=cfg["min_temperature"], max_temp=cfg["max_temperature"]))
    t0 = datetime(2026, 1, 15, 0, 0)
    out, wind, rain, sun = weather("winter_cold", t0)
    st = ThermalState(
        room_temperature=20.0, upper_floor_temperature=20.0,
        lower_floor_temperature=20.0, slab_temperature=21.0,
        buffer_tank_temperature=tank_c, outdoor_temperature=float(out[0]))
    inputs = solve_inputs(
        initial_state=st, prices=prices("winter_typical", t0),
        outdoor_temps=out, wind_speeds=wind, precipitation=rain,
        solar_radiation=sun, start_time=t0)
    if continuation:
        res = opt.optimize(inputs=inputs)
    else:
        with mock.patch.object(optm, "_multi_start_minimize", nocont_ms):
            res = opt.optimize(inputs=inputs)
    return np.asarray(res.power_schedule), float(res.objective_value)


core = os.environ.get("OPENBLAS_CORETYPE") or "(unset)"
head = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                      capture_output=True, text=True).stdout.strip()
print(f"environment: OPENBLAS_CORETYPE={core} numpy={np.__version__} "
      f"python={sys.version.split()[0]} head={head}", flush=True)
started = time.perf_counter()
cpu0 = time.process_time()
worst = -np.inf
for tank in STARTS_C:
    tag = f"{int(tank)}c"
    _, j_on = storage_solve(True, tank)
    _, j_off = storage_solve(True, tank, continuation=False)
    worst = max(worst, j_on - j_off)
    print(f"RESULT two_zone_{tag}_j_on={j_on:.6f}", flush=True)
    print(f"RESULT two_zone_{tag}_j_off={j_off:.6f}", flush=True)
    print(f"RESULT two_zone_{tag}_regression={j_on - j_off:+.6f}", flush=True)
    pw_on, s_on = storage_solve(False, tank)
    pw_off, s_off = storage_solve(False, tank, continuation=False)
    same = int(bool(s_on == s_off and np.array_equal(pw_on, pw_off)))
    print(f"RESULT single_zone_{tag}_bit_identical={same}", flush=True)
print(f"RESULT worst_regression={worst:+.6f}", flush=True)
wall = time.perf_counter() - started
print(f"RESULT thread_factor={(time.process_time() - cpu0) / max(wall, 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")

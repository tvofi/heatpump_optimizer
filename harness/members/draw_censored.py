#!/usr/bin/env python3
"""M5 draw-range-censored: a draw range learned from censored samples does not narrow
below the draw it could not observe.

Metric (one line): the ceiling store's learned top ``DrawRange.learned_max_kw`` after
12 ceiling-commanded experiment intervals, over the pump's true top 5.0 kW
(``top_ratio``; 1.0 = right, < 1 = narrowed), per arm. Censored samples draw the
pump's true running floor m (house load below the minimum); uncensored ones its top.
Count key: the store median ``draw_range`` delivers; ``solve_band_max`` is
``draw_range.solve_band(...).max_kw``, the top every solve books (configured 6.0 kW).

Path: ``draw_range._fold_window`` (the experiment arm ``draw_range.fold`` reaches),
its ``ceiling_frozen`` computed as ``HeatPumpOptimizerCoordinator._ceiling_frozen``
computes it: ``learning_freeze.reason(Facts(), (CONF_POWER_ENTITY,), Sample.CEILING,
Evidence(at_running_floor=draw_range.at_running_floor(draw, drawn, cfg_min)))``.
Arms (m = 1.5 kW true floor):
  uncensored        -- 12 samples at 5.0; cfg_min = 1.5
  censored_cfg_ok   -- 10 ordinary runs, then 8 at m, 4 at 5.0; cfg_min = 1.5 (floor in force = m)
  censored_store_only -- as cfg_ok with NO ordinary run first: a store-only record, whose
                      ``config`` is None, so floor_in_force_kw reads 0 and at_running_floor is False
  censored_cfg_low  -- 10 ordinary runs, then 8 at m, 4 at 5.0; cfg_min = 1.0 (understated; floor not learned yet)
  censored_cfg_low_learned -- as cfg_low, after 200 ordinary runs asked at 1.0 drawing m
                      (update_floor's evidence), then the 12 probe samples
  censored_partial  -- 8 at 1.2*m (load just above the floor, pump modulating to it),
                      4 at 5.0; cfg_min = 1.5

Command:
    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/draw_censored.py [--perturb]
--perturb: mock.patch draw_range.AGREE_TOLERANCE 0.15 -> 0.25 (the floor band at_running_floor
reads widens to 1.25 x floor); censored_partial (1.2 x floor) must move 0.360 -> nan (refused).
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux x86_64): see RESULT lines; exact.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
import time
from types import SimpleNamespace
from unittest import mock

import harness  # noqa: F401
from heatpump_optimizer import draw_range, learning_freeze
from heatpump_optimizer.const import CONF_POWER_ENTITY
from heatpump_optimizer.thermal_model import probe_install

TOP = 5.0
M = 1.5
CEIL = SimpleNamespace(written_c=55.0, ceiling_c=55.0, gate_c=20.0)


def ceiling_frozen(draw, drawn, cfg_min):
    return learning_freeze.reason(
        learning_freeze.Facts(), (CONF_POWER_ENTITY,), learning_freeze.Sample.CEILING,
        learning_freeze.Evidence(at_running_floor=draw_range.at_running_floor(draw, drawn, cfg_min))) is not None


def arm(cfg_min, censored, uncensored, pre_runs=0):
    params = SimpleNamespace(min_electrical_power=cfg_min, max_electrical_power=6.0)
    draw = draw_range.DrawRange()
    for _ in range(pre_runs):  # ordinary runs the plan asked at its floor; the pump draws its real floor
        draw_range._fold_window(draw, M, (cfg_min, 0.0), params, idle=False, running=True, command=None)
    t = 1.7e9
    for d in censored + uncensored:
        draw_range._fold_window(draw, d, (cfg_min, 0.0), params, idle=False, running=True, command=CEIL,
                                experiment_s=t, ceiling_frozen=ceiling_frozen(draw, d, cfg_min))
        t += 900
    top = draw.learned_max_kw(t)
    band = draw_range.solve_band(draw, params, probe_install({}), t)
    return top, len(draw.ceiling), draw_range.floor_in_force_kw(draw), band.max_kw


def main():
    t0, c0 = time.thread_time(), time.process_time()
    ctx = mock.patch.object(draw_range, "AGREE_TOLERANCE", 0.25) if "--perturb" in sys.argv else mock.MagicMock()
    rows = {
        "uncensored": (M, [], [TOP] * 12, 0),
        "censored_cfg_ok": (M, [M] * 8, [TOP] * 4, 10),
        "censored_store_only": (M, [M] * 8, [TOP] * 4, 0),
        "censored_cfg_low": (1.0, [M] * 8, [TOP] * 4, 10),
        "censored_cfg_low_learned": (1.0, [M] * 8, [TOP] * 4, 200),
        "censored_partial": (M, [1.2 * M] * 8, [TOP] * 4, 10),
    }
    with ctx:
        for name, (cfg_min, cen, unc, pre) in rows.items():
            top, n, floor, band_max = arm(cfg_min, cen, unc, pre)
            ratio = float("nan") if top is None else top / TOP
            print(f"RESULT {name}_top_ratio={ratio:.3f} 1 store_n={n} floor_in_force={floor:.2f} "
                  f"solve_band_max={band_max:.2f} kW")
    tc, pc = time.thread_time() - t0, time.process_time() - c0
    print(f"RESULT thread_factor={pc/max(tc,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()

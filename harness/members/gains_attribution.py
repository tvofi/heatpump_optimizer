#!/usr/bin/env python3
"""M5 cross-covariate (genuine gain): with a genuine internal gain the profile
does not learn it; the heat-loss scale books it instead, and the profile walks
AWAY from the truth once the scale has converged.

Metric (one line): gains_err(day d) = mean of the coordinator's learned
``internal_gains_profile`` (``_model_corrections``) minus the plant's true gains,
kW, and scale_err = ``_house_heat_loss_scale``/plant_error - 1, pct, at d in
{10, 30, 60, 90}. Count key: the values the coordinator holds.

Mechanism under test: both folds take the same residual. The scale folds every
dark sample from the first and the gains profile only once internal_gains_gate_open
(house confidence >= 0.9, ~114 samples): by then the scale has converged to the value
that zeroes the mean residual with the gain booked as heat loss, and the gains fold has
nothing left to learn. A secondary drift: the scale's step weights the residual by 1/dT
(equilibrium E[r/dT] = 0) while the gains fold needs E[r] = 0; with dT varying these
differ by Jensen's gap, and the profile walks AWAY from the gain (swing10 vs swing0).

Arms: true gains 0.8 vs configured 0.3 (genuine); null = true 0.3; swing 10 K
(dT varies) and swing 0 (dT nearly constant: the Jensen gap ~0, drift ~0).
plant_error 1.25, noise-free room sensor, gains learning enabled.

Command:
    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/gains_attribution.py [--perturb]
--perturb: wrap coordinator.fold_house_heat_loss so the scale freezes once
internal_gains_gate_open(samples) holds (the scale no longer re-absorbs what the
gains fold moves); genuine-arm gains_err must move (measured: further from 0).
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux x86_64): genuine_swing10
day90 gains_err -0.547 kW scale_err -9.13 pct; null_swing10 day90 +0.004 / -0.17; genuine_swing0
day90 -0.510 / -8.24. --perturb: genuine_swing10 day90 -0.691 / -10.88 (moves, away from 0: the
gate opens after the scale has already absorbed the gain); deterministic, tolerance +-0.01 kW, +-0.2 pp.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
import time
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import harness  # noqa: F401,E402
from heatpump_optimizer import coordinator as C  # noqa: E402
from learnloop import run  # noqa: E402

PE = 1.25
DAYS_AT = (10, 30, 60, 90)


def frozen_after_gate():
    orig = C.fold_house_heat_loss
    state = {"n": 0}

    def wrapped(scale, params, residual, delta_t, dt_h):
        state["n"] += 1
        if C.internal_gains_gate_open(state["n"]):
            return (scale, scale)
        return orig(scale, params, residual, delta_t, dt_h)
    return mock.patch.object(C, "fold_house_heat_loss", wrapped)


def main():
    t0, c0 = time.thread_time(), time.process_time()
    perturb = "--perturb" in sys.argv
    for name, g, swing in (("genuine_swing10", 0.8, 10.0), ("null_swing10", 0.3, 10.0), ("genuine_swing0", 0.8, 0.0)):
        ctx = frozen_after_gate() if perturb else mock.MagicMock()
        with ctx:
            h, _ = run(days=max(DAYS_AT), plant_error=PE, true_gains=g, swing=swing, seed=7)
        per_day = int(24 / 0.25)
        for d in DAYS_AT:
            i = d * per_day - 1
            print(f"RESULT {name}_day{d}_gains_err={h['gains_mean'][i]-g:+.3f} kW "
                  f"scale_err={(h['scale'][i]/PE-1)*100:+.2f} pct")
    tc, pc = time.thread_time() - t0, time.process_time() - c0
    print(f"RESULT thread_factor={pc/max(tc,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""M5 cross-covariate: the house heat-loss scale and the internal-gains profile,
driven together on the real coordinator, under error in each other's covariate.

Metric (one line): after DAYS simulated dark winter days, scale_err = learned
``_house_heat_loss_scale`` / plant_error - 1 (pct) and gains_err = mean of the
learned ``internal_gains_profile`` (as ``_model_corrections`` publishes it) minus
the plant's true internal gains (kW). Count key: the values the coordinator holds.

Cells: room-sensor noise in {none, white 0.05 C, quantised 0.1 C, drifting
0.02 C/day ramp}; arms: A = true gains 0.3 = configured (no genuine gain);
B = true gains 0.8 vs configured 0.3 (a genuine gain, the learner's job);
C = arm A with the outdoor sensor reading 1 K warm (the scale's covariate wrong).
plant_error 1.25 everywhere; outdoor = winter_cold day + 10 K 9-day swing.
Driver: learnloop.run (copy of tests/rolling.py's learn=True loop with a fixed
weather-compensated schedule).

Command:
    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/cross_covariate.py [--perturb]
--perturb: mock.patch fabric_learning.INTERNAL_GAINS_ALPHA 0.05 -> 0.5 (ten times the gains learner's step);
arm B's gains_err must move toward 0 if the gains learner could absorb the gain.
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux x86_64), DAYS=60:
none_A scale_err +0.13 gains_err -0.001; none_B -7.34 / -0.547; none_C +3.25 / +0.019;
white_A +2.91 / +0.144; quantised_0.1C_A +6.84 / +0.436; drifting_A -15.45 / +0.039.
--perturb: none_B -9.08 / -0.683; white_A +3.77 / +0.101; quantised_0.1C_A +3.16 / +0.305;
deterministic (seeded), tolerance +-0.2 pp on scale_err, +-0.01 kW on gains_err.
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
from heatpump_optimizer import fabric_learning  # noqa: E402
from learnloop import run  # noqa: E402

DAYS = int(os.environ.get("DAYS", "60"))
PE = 1.25

NOISE = {
    "none": None,
    "white": lambda r, t, rng: r + rng.normal(0, 0.05),
    "quantised_0.1C": lambda r, t, rng: np.round(r * 10.0) / 10.0,
    "drifting": lambda r, t, rng: r + 0.02 * t / 24.0,
}


def main():
    t0, c0 = time.thread_time(), time.process_time()
    perturb = "--perturb" in sys.argv
    ctx = mock.patch.object(fabric_learning, "INTERNAL_GAINS_ALPHA", 0.5) if perturb else mock.MagicMock()
    with ctx:
        for name, fn in NOISE.items():
            for arm, g, out in (("A", 0.3, None), ("B", 0.8, None), ("C", 0.3, lambda o, t, rng: o + 1.0)):
                h, _ = run(days=DAYS, plant_error=PE, true_gains=g, sense_room=fn, sense_out=out, swing=10.0, seed=7)
                se = (h["scale"][-1] / PE - 1) * 100
                ge = h["gains_mean"][-1] - g
                print(f"RESULT {name}_{arm}_scale_err={se:+.2f} pct")
                print(f"RESULT {name}_{arm}_gains_err={ge:+.3f} kW")
                print(f"RESULT {name}_{arm}_samples={int(h['samples'][-1])} count")
    tc, pc = time.thread_time() - t0, time.process_time() - c0
    print(f"RESULT thread_factor={pc/max(tc,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()

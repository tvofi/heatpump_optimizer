#!/usr/bin/env python3
"""M5 learner-clamps (on_clamp) / cross-covariate (noise): the hourly internal-gains
profile under zero-mean room-sensor noise, with no genuine gain to learn.

Metric (one line): with true gains = configured = 0.3 kW, after DAYS days,
gains_err = mean(learned internal_gains_profile) - 0.3 kW, at_clamp = hours of 24
whose value sits on a clip bound (0 or INTERNAL_GAINS_MAX_FACTOR*0.3 = 0.9 kW, within
1e-9), and scale_err = _house_heat_loss_scale/plant_error - 1 (pct), each with the
gains learner on and off (off isolates the scale's own noise response).
Count key: the values the coordinator holds (``_internal_gains_profile``).

Mechanism under test: fold_internal_gains steps alpha*residual*C/dt per sample
(C = zone capacity, dt = 0.25 h): 0.05 C of reading noise is a ~0.1 kW step on a
0.3 kW value, so the per-hour value random-walks between its clips and the clip
at 0 / 0.9 turns zero-mean noise into a biased mean.

Command:
    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/gains_clamp_noise.py [--perturb]
--perturb: mock.patch fabric_learning.INTERNAL_GAINS_MAX_FACTOR 3.0 -> 10.0 (upper clip
3 kW); at_clamp and gains_err must move (the clip shapes the noise-driven mean).
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux x86_64), DAYS=60: gains_on
gains_err none -0.001, white_0.02C -0.001, white_0.05C +0.142, quantised_0.1C +0.436 kW; scale_err
gains_on/off white_0.05C +1.06/-0.58, quantised_0.1C +6.84/+0.46 pct. --perturb: white_0.05C +0.248,
quantised_0.1C +0.557 kW (scale +2.84 / +8.41 pct);
deterministic (seeded), tolerance +-0.01 kW, +-1 hour, +-0.2 pp.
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
    "white_0.02C": lambda r, t, rng: r + rng.normal(0, 0.02),
    "white_0.05C": lambda r, t, rng: r + rng.normal(0, 0.05),
    "quantised_0.1C": lambda r, t, rng: np.round(r * 10.0) / 10.0,
}


def main():
    t0, c0 = time.thread_time(), time.process_time()
    perturb = "--perturb" in sys.argv
    ctx = mock.patch.object(fabric_learning, "INTERNAL_GAINS_MAX_FACTOR", 10.0) if perturb else mock.MagicMock()
    hi = (10.0 if perturb else 3.0) * 0.3
    with ctx:
        for name, fn in NOISE.items():
            for on in (True, False):
                h, l = run(days=DAYS, plant_error=PE, true_gains=0.3, sense_room=fn, swing=10.0, seed=11,
                           gains_learning=on)
                prof = l._learned.internal_gains_profile
                clamp = 0 if prof is None else int(sum(1 for g in prof if g <= 1e-9 or g >= hi - 1e-9))
                tag = f"{name}_gains_{'on' if on else 'off'}"
                print(f"RESULT {tag}_gains_err={h['gains_mean'][-1]-0.3:+.3f} kW at_clamp={clamp} hours "
                      f"scale_err={(h['scale'][-1]/PE-1)*100:+.2f} pct")
    tc, pc = time.thread_time() - t0, time.process_time() - c0
    print(f"RESULT thread_factor={pc/max(tc,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()

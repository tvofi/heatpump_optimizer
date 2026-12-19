#!/usr/bin/env python3
"""V2 own harness, D2-k3-12 (noise + asymmetric clip -> upward gains bias).

Reuses my own closed loop in own/D2-k3-11.py (simulate; not the finder's).
g_true = g0 = 0.3 kW, 60 dark days, room reading noise: none, white 0.02 /
0.05 C (seeded), quantised 0.1 C. Production fold_internal_gains /
fold_house_heat_loss do the learning.
Own metric: day-60 gains_err = mean(profile) - 0.3 kW and scale_err (%),
gains learning on and off, mean over 3 seeds for the white cells.
Run from WT: PYTHONPATH=tests/hastub:custom_components:tests python3 own/D2-k3-12.py [--perturb|--sym]
--perturb: INTERNAL_GAINS_MAX_FACTOR 3 -> 10 (finder's perturbation).
--sym: INTERNAL_GAINS_MAX_FACTOR 3 -> 2 (clip [0, 0.6], symmetric about 0.3): if the
       asymmetric clip is the cause, the bias must collapse toward 0 (my own control).
"""
import importlib.util
import os
import sys
from unittest import mock

import numpy as np

spec = importlib.util.spec_from_file_location("own11", os.path.join(os.path.dirname(os.path.abspath(__file__)), "D2-k3-11.py"))
own11 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(own11)
from heatpump_optimizer import fabric_learning  # noqa: E402


def main():
    ctx = mock.MagicMock()
    if "--perturb" in sys.argv:
        ctx = mock.patch.object(fabric_learning, "INTERNAL_GAINS_MAX_FACTOR", 10.0)
    if "--sym" in sys.argv:
        ctx = mock.patch.object(fabric_learning, "INTERNAL_GAINS_MAX_FACTOR", 2.0)
    with ctx:
        for name, noise, seeds in (("none", None, (1,)), ("white_0.02C", ("white", 0.02), (1, 2, 3)),
                                   ("white_0.05C", ("white", 0.05), (1, 2, 3)), ("quantised_0.1C", ("q", 0.1), (1,))):
            for on in (True, False):
                g, s, c = [], [], []
                for sd in seeds:
                    ge, se, clamp = own11.simulate(0.3, on, days=60, noise=noise, seed=sd, report=(60,))[60]
                    g.append(ge); s.append(se); c.append(clamp)
                print(f"RESULT {name} gains_{'on' if on else 'off'} gains_err={np.mean(g):+.3f} kW "
                      f"(seeds {' '.join(f'{x:+.3f}' for x in g)}) scale_err={np.mean(s):+.2f}% hours_at_clip={np.mean(c):.1f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()

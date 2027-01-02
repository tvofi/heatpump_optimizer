#!/usr/bin/env python3
"""p18_aperture.py: what the sun's learner converges to in a house whose true aperture is set.

The tree's own ThermalLearning._fold_aperture, half-hour samples. The house takes <true> times the modelled sun, has a constant
surplus nothing models (-1, 0 or +1 kW), and its room sensor reports in steps. Sun uniform 150 to 800 W/m2. After each fold the
learned scale is published as the coordinator publishes it. Median and the 5th and 95th percentile of the learned scale over
<seeds> homes, after 30, 60, 120, 300 and 900 samples.
"""
import sys
from types import SimpleNamespace as NS

import numpy as np

from harness import learners_of
from heatpump_optimizer.fabric_learning import zone_capacity
from plants import _t2_coord

SEEDS, AT = int(sys.argv[1]) if len(sys.argv) > 1 else 40, (30, 60, 120, 300, 900)
TRACE = "trace" in sys.argv[2:]
if TRACE:
    AT = (29, 30, 31, 32, 35, 40, 50, 70, 100, 150, 200, 250, 300)


def home(true, surplus, step, seed, store=None, n=max(AT)):
    c = _t2_coord(solar_aperture_learning_enabled=True)
    learner, rng = learners_of(c), np.random.default_rng(seed)
    if store:
        learner.solar_aperture.update(store)
    params = c._thermal_params
    capacity, base = zone_capacity(params), params.window_area * params.solar_orientation_factor * params.solar_heat_gain_coefficient / 1000.0
    out = {}
    for i in range(1, n + 1):
        scale = learner.solar_aperture["scale"] if learner.solar_aperture["n"] >= 30 else 1.0
        learner._ports.publish(solar_aperture_scale=scale)
        sun = float(rng.uniform(150.0, 800.0))
        residual = ((true - scale) * base * sun + surplus) * 0.5 / capacity
        if step:
            at, moved = float(rng.uniform(0.0, step)), float(rng.uniform(-0.2, 0.2))
            residual += (round((at + moved) / step) * step - moved) - round(at / step) * step
        learner._fold_aperture(NS(solar_radiation=sun), residual, 0.5)
        if i in AT:
            out[i] = learner.solar_aperture["scale"]
    return out


def show(text, rows):
    print(f"   {text}: " + "; ".join(f"n={i} {np.median([r[i] for r in rows]):.2f} ({np.percentile([r[i] for r in rows], 5):.2f}-{np.percentile([r[i] for r in rows], 95):.2f})"
                                     for i in AT if i in rows[0]))


if TRACE:  # one home sample by sample, then how many homes stand more than 0.25 off
    for true in (0.6, 0.8, 1.4):
        print(f"   true {true:g}, no surplus, exact sensor:", ", ".join(f"n={i} {v:.2f}" for i, v in home(true, 0.0, 0.0, 1).items()))
    for true in (0.6, 1.0, 1.4):
        rows = [home(true, 0.0, 0.1, s) for s in range(SEEDS)]
        print(f"   true {true:g}, no surplus, 0.1 C steps: homes more than 0.25 off, %:", ", ".join(f"n={i} {100 * np.mean([abs(r[i] - true) > 0.25 for r in rows]):.0f}" for i in AT))
    sys.exit()
for true in (0.6, 1.0, 1.4):
    for surplus in (-1.0, 0.0, 1.0):
        show(f"true {true:g}, surplus {surplus:+g} kW, exact sensor", [home(true, surplus, 0.0, s) for s in range(max(4, SEEDS // 8))])
for step in (0.1, 0.5):
    show(f"true 1.4, surplus -1 kW, {step:g} C steps", [home(1.4, -1.0, step, s) for s in range(SEEDS)])
    show(f"true 1.0, surplus 0 kW, {step:g} C steps", [home(1.0, 0.0, step, s) for s in range(SEEDS)])

#!/usr/bin/env python3
"""V2 own harness, D2-k3-11 (genuine internal gain vs heat-loss scale).

My own closed loop, independent of the finder's learnloop: a single-node
plant C dT/dt = Q + g_true - UA_true (T - To), UA_true = 1.2 x base_u
(ThermalParameters() defaults: base_u 0.15 kW/K, C 10 kWh/K), dt 0.25 h,
always dark. Outdoor: 0 C + 4 K diurnal + 8 K 7-day swing. A P-controller
holds ~21 C. The model predicts each step from the OBSERVED previous room
reading with the learned scale and the learned profile (or g0 = 0.3), and the
residual (observed - predicted) is folded exactly as
coordinator._async_learn_house_heat_loss does: |r| <= HOUSE_LOSS_MAX_RESIDUAL,
fold_internal_gains first (only while internal_gains_gate_open(n)), then
fold_house_heat_loss (n += 1). Production symbols driven:
fabric_learning.fold_internal_gains, fold_house_heat_loss,
coordinator.internal_gains_gate_open, coordinator.HOUSE_LOSS_MAX_RESIDUAL.

Own metric: at day 90, gains_err = mean(profile) - g_true (kW) and
scale_err = scale*base_u/UA_true - 1 (%), with gains learning ON and OFF.
Run from WT: PYTHONPATH=tests/hastub:custom_components:tests python3 own/D2-k3-11.py [--perturb|--gate0]
--perturb: INTERNAL_GAINS_ALPHA 0.05 -> 0.5 (finder's perturbation (b)).
--gate0: INTERNAL_GAINS_MIN_UA_CONFIDENCE 0.9 -> 0 (gains fold from sample 1: tests the gate-ordering claim).
"""
import math
import os
import sys
from datetime import datetime, timedelta
from unittest import mock

import numpy as np

import harness  # noqa: F401
from heatpump_optimizer import coordinator, fabric_learning
from heatpump_optimizer.fabric_learning import fold_house_heat_loss, fold_internal_gains, house_loss_terms
from heatpump_optimizer.thermal_model import ThermalParameters

DT = 0.25
T0 = datetime(2026, 1, 1)


def simulate(g_true, gains_on, days=90, noise=None, seed=1, err=1.2, report=(10, 30, 60, 90)):
    params = ThermalParameters()
    base_u, cap = house_loss_terms(params)
    g0 = float(params.internal_gains)
    ua_true = err * base_u
    rng = np.random.default_rng(seed)
    scale, n, profile = 1.0, 0, None
    T = 21.0

    def observe(x):
        if noise is None:
            return x
        kind, s = noise
        if kind == "white":
            return x + rng.normal(0.0, s)
        return round(x / s) * s  # quantised

    obs_prev = observe(T)
    out = {}
    steps = int(days * 24 / DT)
    for k in range(steps):
        t = T0 + timedelta(hours=k * DT)
        h = k * DT
        to = 0.0 + 4.0 * math.sin(2 * math.pi * (h % 24 - 9) / 24) + 8.0 * math.sin(2 * math.pi * h / (24 * 7))
        q = max(0.0, ua_true * (21.0 - to) - g_true + 1.0 * (21.0 - obs_prev))
        # plant: exact over the step for constant inputs
        tau = cap / ua_true
        t_eq = to + (q + g_true) / ua_true
        T = t_eq + (T - t_eq) * math.exp(-DT / tau)
        obs = observe(T)
        g_model = g0 if not gains_on or profile is None else profile[t.hour]
        pred = obs_prev + DT / cap * (q + g_model - scale * base_u * (obs_prev - to))
        r = obs - pred
        dtemp = obs_prev - to
        if abs(r) <= coordinator.HOUSE_LOSS_MAX_RESIDUAL:
            if gains_on and coordinator.internal_gains_gate_open(n):
                profile = fold_internal_gains(profile, params, t, r, DT)
            step = fold_house_heat_loss(scale, params, r, dtemp, DT)
            if step is not None:
                scale = step[1]
                n += 1
        obs_prev = obs
        day = (k + 1) * DT / 24
        if day in report:
            gm = g0 if profile is None else float(np.mean(profile))
            out[int(day)] = (gm - g_true, 100.0 * (scale * base_u / ua_true - 1.0),
                             0 if profile is None else sum(1 for v in profile if v <= 1e-9 or v >= 3 * g0 - 1e-9))
    return out


def ctx_from_argv():
    cx = []
    if "--perturb" in sys.argv:
        cx.append(mock.patch.object(fabric_learning, "INTERNAL_GAINS_ALPHA", 0.5))
    if "--gate0" in sys.argv:
        cx.append(mock.patch.object(coordinator, "INTERNAL_GAINS_MIN_UA_CONFIDENCE", 0.0))
    for c in cx:
        c.__enter__()


def main():
    ctx_from_argv()
    for name, g_true in (("genuine_0.8", 0.8), ("null_0.3", 0.3)):
        for on in (True, False):
            res = simulate(g_true, on)
            row = " ".join(f"d{d}:{ge:+.3f}kW/{se:+.2f}%" for d, (ge, se, _) in res.items())
            print(f"RESULT {name} gains_{'on' if on else 'off'} {row}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()

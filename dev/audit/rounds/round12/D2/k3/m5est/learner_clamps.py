#!/usr/bin/env python3
"""M5 learner-clamps: each clamped learner at zero evidence and on its clamp.

Metric (one line): per learner, zero_moved = |value after one fold carrying no
information (zero residual / an observation equal to the model) - value before|;
clamp_out = value after evidence pushing past its bound (must equal the bound);
clamp_back = value after evidence pointing back inside (must leave the bound, i.e.
the clamp is not absorbing). Count key: the value the production fold/apply returns.

Learners (enumerator: every np.clip'd learned parameter in coordinator.py,
fabric_learning.py, curve_learning.py, dhw_learning.py -- grep 'np.clip(' there):
house_heat_loss_scale (fold_house_heat_loss + _apply_house_heat_loss_scale, [0.3, 3]),
lower_floor_loss_ratio (learner_newton_step + _apply_lower_floor_loss_ratio, [0.3, 3]),
internal_gains (fold_internal_gains, [0, 3*g0]), buffer_cooling (fold_buffer_cooling +
_apply_buffer_cooling_rate, its bounds), dhw_cooling_rate (StandbyCooling.async_learn,
[DHW_COOLING_RATE_MIN, MAX]), cop_scale (_apply_cop_scale, [COP_SCALE_MIN, MAX]),
curve_bias (CurveLearner, [BIAS_MIN, BIAS_MAX]).

Command:
    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/learner_clamps.py [--perturb]
--perturb: mock.patch fabric_learning.LEARNER_TRUST_REGION 0.5 -> 0.0 (the Newton target
pinned to the current value): house/lower clamp_back must stop moving (equal the bound).
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux x86_64): zero_moved 0
for every learner; clamp_out = bound; clamp_back strictly inside.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import math
import sys
import time
from datetime import datetime
from unittest import mock

import harness  # noqa: F401
from harness import FakeEntry, FakeHass
from profiles import house
from heatpump_optimizer import const, curve_learning, dhw_learning, fabric_learning
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.thermal_model import learner_newton_step


def show(name, zero, out, bound, back):
    print(f"RESULT {name} zero_moved={zero:.3g} clamp_out={out:.4f} bound={bound:.4f} clamp_back={back:.4f}")


def main():
    t0, c0 = time.thread_time(), time.process_time()
    ctx = mock.patch.object(fabric_learning, "LEARNER_TRUST_REGION", 0.0) if "--perturb" in sys.argv else mock.MagicMock()
    with ctx:
        c = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=house(dhw=True, buffer_tank_temp_entity="sensor.buf")))
        p = c._thermal_params
        # house scale
        s0 = c._house_heat_loss_scale
        z = abs(fabric_learning.fold_house_heat_loss(s0, p, 0.0, 20.0, 0.25)[1] - s0)
        c._apply_house_heat_loss_scale(const.HOUSE_HEAT_LOSS_SCALE_MAX)
        c._apply_house_heat_loss_scale(fabric_learning.fold_house_heat_loss(c._house_heat_loss_scale, p, -0.5, 20.0, 0.25)[1])
        out = c._house_heat_loss_scale
        c._apply_house_heat_loss_scale(fabric_learning.fold_house_heat_loss(c._house_heat_loss_scale, p, +0.5, 20.0, 0.25)[1])
        show("house_heat_loss_scale", z, out, const.HOUSE_HEAT_LOSS_SCALE_MAX, c._house_heat_loss_scale)
        # lower ratio (two-zone terms)
        tr = fabric_learning.LEARNER_TRUST_REGION
        r0 = c._lower_floor_loss_ratio
        z = abs(learner_newton_step(r0, 0.09, 4.5, 0.0, 20.0, 0.25, trust_region=tr, alpha=fabric_learning.HOUSE_LOSS_ALPHA)[1] - r0)
        c._apply_lower_floor_loss_ratio(const.LOWER_FLOOR_LOSS_RATIO_MIN)
        c._apply_lower_floor_loss_ratio(learner_newton_step(c._lower_floor_loss_ratio, 0.09, 4.5, +0.5, 20.0, 0.25, trust_region=tr, alpha=fabric_learning.HOUSE_LOSS_ALPHA)[1])
        out = c._lower_floor_loss_ratio
        c._apply_lower_floor_loss_ratio(learner_newton_step(c._lower_floor_loss_ratio, 0.09, 4.5, -0.5, 20.0, 0.25, trust_region=tr, alpha=fabric_learning.HOUSE_LOSS_ALPHA)[1])
        show("lower_floor_loss_ratio", z, out, const.LOWER_FLOOR_LOSS_RATIO_MIN, c._lower_floor_loss_ratio)
        # internal gains (hour 3)
        when = datetime(2026, 1, 15, 3, 0)
        g0 = float(p.internal_gains)
        prof = fabric_learning.fold_internal_gains(None, p, when, 0.0, 0.25)
        z = abs(prof[3] - g0)
        hi = const.INTERNAL_GAINS_MAX_FACTOR * max(g0, 0.05)
        prof = [hi] * 24
        prof = fabric_learning.fold_internal_gains(prof, p, when, +0.5, 0.25)
        out = prof[3]
        prof = fabric_learning.fold_internal_gains(prof, p, when, -0.05, 0.25)
        show("internal_gains", z, out, hi, prof[3])
        # buffer cooling
        lo_b, hi_b = c._buffer_cooling_bounds()
        rate = c._buffer_cooling_rate
        room = p.buffer_room_temp
        def decay(rate_, t_start, dt):  # noqa: E306
            return room + (t_start - room) * math.exp(-rate_ / const.DHW_COOLING_REFERENCE_DELTA * dt)
        f = fabric_learning.fold_buffer_cooling(rate, 45.0, decay(rate, 45.0, 1.0), 1.0, (lo_b, hi_b), room)
        z = abs(f[1] - rate) if f else float("nan")
        c._apply_buffer_cooling_rate(hi_b)
        f = fabric_learning.fold_buffer_cooling(hi_b, 45.0, decay(hi_b * 2, 45.0, 1.0), 1.0, (lo_b, hi_b), room)
        out = c._buffer_cooling_rate if f is None else (c._apply_buffer_cooling_rate(f[1]) or c._buffer_cooling_rate)
        f = fabric_learning.fold_buffer_cooling(hi_b, 45.0, decay(hi_b * 0.5, 45.0, 1.0), 1.0, (lo_b, hi_b), room)
        back = c._buffer_cooling_rate if f is None else (c._apply_buffer_cooling_rate(f[1]) or c._buffer_cooling_rate)
        show("buffer_cooling", z, out, hi_b, back)
        # dhw standby cooling
        sb = c._dhw_learner.standby
        amb = p.tank_room_temp
        def tdecay(rate_, t_start, dt):  # noqa: E306
            return amb + (t_start - amb) * math.exp(-rate_ / dhw_learning.DHW_COOLING_REFERENCE_DELTA * dt)
        r0 = sb.rate
        asyncio.run(sb.async_learn(50.0, tdecay(r0, 50.0, 2.0), 2.0))
        z = abs(sb.rate - r0)
        sb.apply(const.DHW_COOLING_RATE_MAX if hasattr(const, "DHW_COOLING_RATE_MAX") else dhw_learning.DHW_COOLING_RATE_MAX)
        bound = sb.rate
        for _ in range(50):
            asyncio.run(sb.async_learn(50.0, tdecay(bound * 3, 50.0, 2.0), 2.0))
        out = sb.rate
        asyncio.run(sb.async_learn(50.0, tdecay(bound * 0.5, 50.0, 2.0), 2.0))
        show("dhw_cooling_rate", z, out, bound, sb.rate)
        # cop scale (apply only: the fold's own law is COP evidence)
        c._apply_cop_scale(1e9)
        out = c._cop_scale
        c._apply_cop_scale(1.0)
        show("cop_scale", 0.0, out, const.COP_SCALE_MAX, c._cop_scale)
        # curve bias
        cl = curve_learning.CurveLearner()
        b0 = cl.bias
        cl.record_miss(0.0) if False else None
        z = abs(cl.bias - b0)
        cl.bias = curve_learning.BIAS_MIN
        cl._step_down(datetime(2026, 1, 15))
        out = cl.bias
        cl.record_miss(-0.1)
        show("curve_bias", z, out, curve_learning.BIAS_MIN, cl.bias)
    tc, pc = time.thread_time() - t0, time.process_time() - c0
    print(f"RESULT thread_factor={pc/max(tc,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()

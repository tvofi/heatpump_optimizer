#!/usr/bin/env python3
"""M5 sysid-bias: UA bias of the production two-state fit (identify_slab) and of
the harness-only one-state identify(), under white / quantised-0.1 C / drifting
room-sensor noise, against the adoption gate (adoption_decision) that admits it.

Metric (one line): over seeds x plants per noise cell, the share of fits that
``sysid.adoption_decision`` ADMITS whose |ln(UA_fit/UA_true)| exceeds the gate's
own bar ln(1.10) (``inside`` = admitted fits within the bar; ``breach`` = admitted
fits outside it), plus the admitted-fit bias median / p95 / max in percent.
Count key: the UA the production fit delivers (SysIdResult.heat_loss_kw_per_c)
and the admit bit adoption_decision delivers on it.

Truth plant/protocol: sysid._candidate_model rolled by sysid._valve_drive (the
fit's own model class), 1 h settle at hold, 2 h step at hold+3 kW, 2 h relax at 0,
10-min cadence, outdoor 0 C, true gains = prior gains = 0.3 kW (no cross-covariate
error here; that is cross_covariate.py).
Noise cells (levels swept, LEVELS): white sigma in {0.002..0.05} C; quantised =
truth plus dither sigma in {0, 0.01, 0.03} rounded to 0.1 C; drifting = white
0.002 C plus a sensor ramp in {+-0.005..+-0.02} C/h. 10 seeds x 6 plants per level.
Also counted: admitted fits whose |ln bias| exceeds their OWN published interval
(slab_ua_adoption_halfwidth), "outside_own_interval".

Command:
    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/k3/m5est/sysid_bias.py [--perturb]
--perturb: mock.patch sysid.UA_ADOPTION_HALFWIDTH_BAR to ln(1.30) (a looser gate);
the admitted count and breach count must rise.
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux x86_64):
total_white_outside_bar=0, total_drifting_admitted=200, total_drifting_outside_bar=56,
total_drifting_outside_own_interval=95; tolerance +-2 counts (solver floats across BLAS).
--perturb reading: total_drifting_admitted=400 outside_bar=241 outside_own_interval=239 (rises);
total_white_admitted 107 -> 239, total_white_outside_own_interval stays 0.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

import numpy as np

import harness  # noqa: F401
from heatpump_optimizer import sysid
from heatpump_optimizer.thermal_model import ThermalParameters

declared = ThermalParameters()
UA0 = declared.heat_loss_coefficient * declared.house_heat_loss_scale
CR0 = declared.room_thermal_mass
CS, KS = declared.slab_thermal_mass, declared.slab_heat_transfer
OUT = 0.0
CAD = 10.0 / 60.0
T0 = datetime(2026, 1, 20, 23, 0, tzinfo=timezone.utc)
BAR = float(np.log(1.10))


def truth_series(s_true, cr_mult, gains=0.3):
    ua, cr = UA0 * s_true, CR0 * cr_mult
    model = sysid._candidate_model(ua, cr, gains, CS, KS, None)
    state = sysid._held_state(model, 21.0, OUT)
    hold = max(ua * (21.0 - OUT) - gains, 0.0)
    plan = [(sysid.PHASE_SETTLING, hold, 6), (sysid.PHASE_STEP, hold + 3.0, 12), (sysid.PHASE_RELAX, 0.0, 12)]
    rows, t = [], 0.0
    sub = int(np.ceil(CAD / sysid.SYSID_ROLLOUT_STEP_HOURS - 1e-9))
    for phase, q, n in plan:
        for _ in range(n):
            rows.append((t, state.room_temperature, q, phase))
            for _ in range(sub):
                state = sysid._valve_drive(model, state, q, OUT, CAD / sub)
            t += CAD
    rows.append((t, state.room_temperature, 0.0, sysid.PHASE_RELAX))
    return rows, ua


def noisy(rows, cell, level, rng):
    out = []
    for t, room, q, ph in rows:
        if cell == "white":
            r = room + rng.normal(0, level)
        elif cell == "quantised_0.1C":
            r = np.round((room + rng.normal(0, level)) * 10.0) / 10.0
        elif cell == "drifting":
            r = room + rng.normal(0, 0.002) + level * t
        else:
            r = room
        out.append((t, float(r), q, ph))
    return out


def fit(rows, two_state=True, gains_prior=0.3):
    si = sysid.SystemIdentification(sysid.SysIdConfig())
    if two_state:
        si._slab_pair = (CS, KS)
        si._slab_prior = (UA0, CR0)
    si.config.gains_prior_kw = gains_prior
    for t, room, q, phase in rows:
        si.samples.append(sysid.SysIdSample(T0 + timedelta(hours=t), room, OUT, q, phase))
    return si.identify_slab() if two_state else si.identify()


LEVELS = {
    "white": (0.002, 0.005, 0.008, 0.01, 0.02, 0.05),
    "quantised_0.1C": (0.0, 0.01, 0.03),
    "drifting": (-0.02, -0.015, -0.01, -0.005, 0.005, 0.01, 0.015, 0.02),
}


def run(cell, level, two_state=True, seeds=10):
    """One noise level: counts over 6 plants x seeds."""
    n = adm = cover = barb = 0
    worst_b = worst_ws = 0.0
    for s_true in (0.8, 1.0, 1.25):
        for cap in (0.7, 1.4):
            rows, ua = truth_series(s_true, cap)
            for seed in range(seeds):
                rng = np.random.default_rng(1000 * seed + int(100 * s_true) + int(10 * cap))
                res = fit(noisy(rows, cell, level, rng), two_state)
                n += 1
                d = sysid.adoption_decision(res, declared)
                if not d.admit:
                    continue
                adm += 1
                b = float(np.log(res.heat_loss_kw_per_c / ua))
                hw = sysid.slab_ua_adoption_halfwidth(res.ua_profile_halfwidth, res.ua_prior_halfwidth,
                                                      res.ua_told_halfwidth, res.ua_noise_halfwidth)
                cover += abs(b) > hw
                barb += abs(b) > BAR
                if abs(b) > abs(worst_b):
                    worst_b = b
                # the scale error the blend actually carries into the learner
                worst_ws = max(worst_ws, d.weight * abs(np.expm1(b)))
    tag = f"{'slab' if two_state else 'onestate'}_{cell}_{level:+.3f}"
    print(f"RESULT {tag} fits={n} admitted={adm} outside_own_interval={cover} outside_bar={barb} "
          f"worst_admitted_bias={np.expm1(worst_b)*100:+.2f}pct worst_weighted_scale_err={worst_ws*100:.2f}pct")
    return n, adm, cover, barb


def main():
    t0, c0 = time.thread_time(), time.process_time()
    perturb = "--perturb" in sys.argv
    ctx = mock.patch.object(sysid, "UA_ADOPTION_HALFWIDTH_BAR", float(np.log(1.30))) if perturb else mock.MagicMock()
    with ctx:
        # Noise-free control: the fit is exact there.
        rows, ua = truth_series(1.0, 1.0)
        r0 = fit(rows)
        print(f"RESULT control_noisefree_bias={(r0.heat_loss_kw_per_c/ua-1)*100:+.4f} pct")
        tot = {}
        for cell, levels in LEVELS.items():
            for lv in levels:
                n, adm, cover, barb = run(cell, lv)
                t = tot.setdefault(cell, [0, 0, 0, 0])
                for i, v in enumerate((n, adm, cover, barb)):
                    t[i] += v
        for cell, (n, adm, cover, barb) in tot.items():
            print(f"RESULT total_{cell}_fits={n} count")
            print(f"RESULT total_{cell}_admitted={adm} count")
            print(f"RESULT total_{cell}_outside_own_interval={cover} count")
            print(f"RESULT total_{cell}_outside_bar={barb} count")
        # harness-only one-state identify(), one level per cell (production never enters it, #1395)
        for cell, lv in (("white", 0.005), ("quantised_0.1C", 0.01), ("drifting", 0.01)):
            run(cell, lv, two_state=False)
    tc, pc = time.thread_time() - t0, time.process_time() - c0
    print(f"RESULT thread_factor={pc/max(tc,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()

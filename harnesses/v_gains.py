#!/usr/bin/env python3
"""Verifier D2 round 12 (M5 catch-up): own measurements for D2-s3-81 and D2-s3-82.

The plant is a hand-written one-node house, not the learner's ThermalModel. Each dark 15-minute interval's
residual is handed to production fabric_learning.fold_house_heat_loss_step, with production
fold_internal_gains behind production coordinator.internal_gains_gate_open as its fallback.

METRIC A slope (D2-s3-81): least-squares slope of the 18 learned dark-hour gains on the true ones.
  1 = the hour of day is learned, 0 = it is not. Six occupancy shapes.
METRIC A2 reshape: the household moves its peak from evening to morning after day 42; the slope on the
  NEW shape after 60 more days.
METRIC A3 room_err_K: worst open-loop room error over 6 evening hours, production ThermalModel replay,
  learned profile and scale against the true ones.
METRIC B scale_bias (D2-s3-82): learned/true heat-loss scale - 1, mean over 10 (weather, noise) seeds.
METRIC B2 net_err: learned (UA*dT - gains) over true, minus 1, at the run's mean dT and at mean + 10 K.
KEY: the scale and profile the fold returns.
Command (export root): PYTHONPATH=tests/hastub:custom_components:tests python3 <this file> [--legacy] [--clean-dt]
Perturbations: --legacy (JOINT_GAINS_MIN_SAMPLES = inf) sends A slope up to about 1;
  --clean-dt (same residual, regressor without the reading error) sends B scale_bias to about 0.
Null controls: flat true gains (A), sigma 0 (B). Tolerance 0.02; seeded.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, math, sys, time
from dataclasses import replace
from datetime import datetime, timedelta, timezone
sys.path[:0] = ["tests/hastub", "custom_components", "tests"]
import numpy as np
from harness import FakeEntry, FakeHass
from heatpump_optimizer import coordinator as cm, fabric_learning as fl
from heatpump_optimizer.thermal_model import ThermalModel, ThermalState

DT = .25
T0 = datetime(2026, 1, 5, tzinfo=timezone.utc)
DARK = [h for h in range(24) if not 9 <= h < 15]
CFG = {"tibber_token": "x", "indoor_temp_entity": "sensor.i", "outdoor_temp_entity": "sensor.o",
       "dhw_enabled": False, "mixing_valve_mode": "none", "internal_gains_learning_enabled": True}
P = cm.HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data=CFG))._thermal_params
U, C = fl.house_loss_terms(P)
G0 = float(P.internal_gains)


def weather(n, sd, rng):
    """dT's outdoor part: two incommensurate slow waves with random phase, white-driven residue, a daily wave."""
    t = np.arange(n) * DT
    slow = np.sin(2 * np.pi * t / 131 + rng.uniform(0, 6.28)) + np.sin(2 * np.pi * t / 79 + rng.uniform(0, 6.28))
    return -2 + sd * slow + 1.5 * np.sin(2 * np.pi * (t - 9) / 24)


def learn(shape, days, *, true_scale=1.0, sigma=0.0, rho=0.0, quantum=0.0, sd=4.0, seed=0, clean=False, start=None, restart_days=None, uslab=0.0):
    rng = np.random.default_rng(seed)
    n = int(days * 96)
    out = weather(n + 1, sd, rng)
    e = np.zeros(n + 1); x = rng.normal() * sigma
    for i in range(n + 1):
        e[i] = x; x = rho * x + math.sqrt(1 - rho * rho) * sigma * rng.normal()
    mom, scale, prof, k = start or (fl.JointGainsMoments(), 1.0, None, 0)
    room = 21.0; dts = []
    for i in range(n):
        when = T0 + timedelta(hours=i * DT); h = when.hour
        if restart_days and i and i % int(restart_days * 96) == 0:
            mom = fl.JointGainsMoments()          # the moments are not persisted
        # the plant: thermostat holds the room near 21 with a slow wander, so heat = need
        nxt = 21.0 + .3 * math.sin(2 * math.pi * i * DT / 37)
        heat = C * (nxt - room) / DT + U * true_scale * (room - out[i]) - shape[h]
        read = lambda v, j: (round((v + e[j]) / quantum) * quantum if quantum else v + e[j])
        op, cl = read(room, i), read(nxt, i + 1)
        g = prof[h] if prof is not None else G0
        pred = op + DT / C * (heat + g - U * scale * (op - out[i]) - uslab * (op - room))
        residual = cl - pred
        true_dt, dT = room - out[i], op - out[i]
        room = nxt
        if h not in DARK or dT < cm.HOUSE_LOSS_MIN_DELTA or abs(residual) > cm.HOUSE_LOSS_MAX_RESIDUAL:
            continue
        dts.append(true_dt)
        box = [prof]

        def gains():
            if cm.internal_gains_gate_open(k):
                box[0] = fl.fold_internal_gains(box[0], P, when, residual, DT)
        real = fl.fold_joint_heat_loss_and_gains
        if clean:
            fl.fold_joint_heat_loss_and_gains = lambda m, s, pr, p, t, r, d, dh: real(m, s, pr, p, t, r, true_dt, dh)
        try:
            step = fl.fold_house_heat_loss_step(mom, scale, prof, P, when, residual, dT, DT, joint_enabled=True,
                                                fallback=(gains, lambda: box[0]))
        finally:
            fl.fold_joint_heat_loss_and_gains = real
        if step:
            _, scale, prof = step
            scale = float(np.clip(scale, fl.HOUSE_HEAT_LOSS_SCALE_MIN, fl.HOUSE_HEAT_LOSS_SCALE_MAX)); k += 1
    return (mom, scale, prof, k), float(np.mean(dts)), float(np.var(dts))


def slope(prof, shape):
    a, b = np.array([shape[h] for h in DARK]), np.array([prof[h] for h in DARK])
    v = a - a.mean()
    return float(v @ (b - b.mean()) / (v @ v)) if v @ v > 1e-12 else float("nan")


def room_err(shape, prof, true_scale, scale):
    """Open loop from 17:00 for 6 h at 0 degC and the holding power, production replay."""
    def go(gs, sc):
        m = ThermalModel(replace(P, internal_gains_profile=list(gs), house_heat_loss_scale=sc))
        s = ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, outdoor_temperature=0.0)
        r = []
        for i in range(24):
            s = cm._replay_step(m, s, 1.0, 0.0, (0.0, 0.0), DT, 17 + i * DT, None, None); r.append(s.room_temperature)
        return np.array(r)
    d = go(prof, scale) - go(shape, true_scale)
    return float(d[np.argmax(abs(d))])


def peak(hours, hi, lo):
    return [hi if h in hours else lo for h in range(24)]


SHAPES = {"evening": peak(range(17, 23), .8, .2), "morning_evening": peak((6, 7, 8, 17, 18, 19, 20), .7, .2),
          "night_shift": peak((22, 23, 0, 1, 2, 3), .7, .2), "cooking_hour": peak((18,), .85, .25),
          "sine": [.45 + .3 * math.sin(2 * math.pi * (h - 14) / 24) for h in range(24)],
          "small_step": peak(range(17, 23), .4, .25)}


def agg(name, v, key=None):
    v = sorted(v, key=key)
    print(f"RESULT {name}={np.mean(v):+.4f} min={min(v):+.4f} max={max(v):+.4f} drop_most_favourable={np.mean(v[1:]):+.4f} cells={len(v)}")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--legacy", action="store_true"); ap.add_argument("--clean-dt", action="store_true")
    a = ap.parse_args()
    if a.legacy:
        fl.JOINT_GAINS_MIN_SAMPLES = math.inf
    tp, tt = time.process_time(), time.thread_time()
    print(f"PLANT U={U:.4f} kW/K C={C:.3f} kWh/K gains0={G0:.3f} kW clip={fl._internal_gains_ceiling(P):.2f}")
    sl = []
    for i, (nm, sh) in enumerate(SHAPES.items()):
        (m, sc, pr, k), _, _ = learn(sh, 42, seed=i)
        long = learn(sh, 180, seed=i)[0]
        wk = learn(sh, 42, seed=i, restart_days=7)[0]
        sl.append(slope(pr, sh))
        print(f"CELL A {nm} slope42={slope(pr, sh):+.3f} slope180={slope(long[2], sh):+.3f} slope42_weekly_restart={slope(wk[2], sh):+.3f} "
              f"scale_err={sc - 1:+.4f} max_hour_err_kW={max(abs(pr[h] - sh[h]) for h in DARK):.3f} room_err_K={room_err(sh, pr, 1.0, sc):+.2f}")
    agg("A_slope", sl, key=lambda x: x)
    st = learn(SHAPES["evening"], 42, seed=1)[0]; new = peak(range(5, 9), .8, .2)
    print(f"RESULT A2_reshape_slope={slope(learn(new, 60, seed=2, start=st)[0][2], new):+.4f}")
    for g in (.3, .6):
        (m, sc, pr, k), _, _ = learn([g] * 24, 42, seed=3)
        print(f"NULL A flat{g} mean_gain={np.mean([pr[h] for h in DARK]):.4f} spread={max(pr) - min(pr):.4f} scale_err={sc - 1:+.4f}")
    flat = [.3] * 24
    for nm, kw in (("sigma0", {}), ("white0.02", dict(sigma=.02)), ("white0.05", dict(sigma=.05)), ("white0.1", dict(sigma=.1)),
                   ("ar1h_0.1", dict(sigma=.1, rho=math.exp(-.25))), ("quant0.1", dict(quantum=.1)),
                   ("white0.05_calm", dict(sigma=.05, sd=1.8)), ("white0.1_calm", dict(sigma=.1, sd=1.8))):
        b, n0, n10, gs, an = [], [], [], [], []
        for sd in range(10):
            (m, sc, pr, k), mu, var = learn(flat, 42, seed=100 + sd, clean=a.clean_dt, **kw)
            g = float(np.mean([pr[h] for h in DARK])); b.append(sc - 1); gs.append(g)
            net = lambda d: (U * sc * d - g) / (U * d - .3) - 1
            n0.append(net(mu)); n10.append(net(mu + 10))
            an.append((kw.get("sigma", 0) ** 2 * (1 - kw.get("rho", 0))) * C / DT / var / U)
        agg(f"B_scale_bias_{nm}", b, key=lambda x: -x)
        print(f"  CELL B {nm} gains_mean={np.mean(gs):.3f} (true 0.3) predicted_bias={np.mean(an):+.4f} net_err_at_mean_dT={np.mean(n0):+.4f} net_err_at_mean+10K={np.mean(n10):+.4f}")
    print(f"RESULT thread_factor={(time.process_time()-tp)/max(time.thread_time()-tt,1e-9):.4f}\nRESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()

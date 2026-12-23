#!/usr/bin/env python3
"""D2.M5 cross-covariate / learner-clamps: the joint (dT, z) heat-loss and internal-gains fold.

METRIC shape_ratio: (mean learned gain over the dark evening hours 17-22 minus mean over the
  night hours 0-5) / (the same difference in the plant's true hourly gains), read from the
  coordinator's own internal_gains_profile after --days days. 1 = hourly shape learned, 0 = flat.
METRIC pred_err_kW: mean |learned gain - true gain| over the dark hours, kW.
METRIC scale_err: learned house_heat_loss_scale / true scale - 1.
KEY: the profile and scale the coordinator publishes to its model, never an input attribute.

Every step runs HeatPumpOptimizerCoordinator._async_learn_house_heat_loss on an interval of a
plant that IS the learner's own ThermalModel (production _replay_step) with other hourly gains
and another heat-loss scale, so a residual is the learner's error alone.

Command (repository root):
  PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/s3-catchup/m5_joint_gains.py
Perturbation: --legacy sets fabric_learning.JOINT_GAINS_MIN_SAMPLES to inf in memory, so the
  joint fold never takes over and fold_internal_gains (per hour) runs: shape_ratio goes UP.
Second finding (reading noise in the dT regressor), --seeds: METRIC scale_err_sigma<s>, the mean
  scale_err over 5 weather seeds at white room-reading noise s degC, all true gains and scales at
  the declaration. Perturbation --clean-dt: the same noisy residual against the TRUE dT in the
  moments; scale_err goes to ~0. Null control: sigma 0.
Null control: arm flat* (true gains the same every hour): shape_true is 0, pred_err small both ways.
Baseline c9e0387c. Expected values are in REPORT.md. Tolerance +-0.02 (seeded, deterministic).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, asyncio, math, sys, time
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[6]
for _p in ("tests/hastub", "custom_components", "tests"):
    sys.path.insert(0, str(ROOT / _p))
import numpy as np
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import coordinator as cm, fabric_learning as fl
from heatpump_optimizer.thermal_model import ThermalModel, ThermalState
from homeassistant.util import dt as dt_util

T0 = datetime(2026, 1, 5, tzinfo=timezone.utc)
DT = 0.25
EVE, NIGHT = range(17, 23), range(0, 6)
DARK = [h for h in range(24) if not 9 <= h < 15]


def build(gains_on=True, c_house=None):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
           "outdoor_temp_entity": "sensor.outdoor", "heat_pump_power_entity": "sensor.hp_power",
           "optimization_interval": 15.0, "heat_pump_min_power": 1.0, "heat_pump_max_power": 5.0,
           "dhw_enabled": False, "mixing_valve_mode": "none", "internal_gains_learning_enabled": gains_on}
    st = {"sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("0.0", unit="°C"),
          "sensor.hp_power": FakeState("1.5", unit="kW")}
    c = cm.HeatPumpOptimizerCoordinator(FakeHass(st), FakeEntry(data=cfg))
    c._current_weather = lambda: (0.0, 0.0)
    return c


def run(true_gains, true_scale, days, *, sigma=0.0, quantum=0.0, drift=0.0, synoptic=5.0, seed=1, gains_on=True, clean_dt=False):
    c = build(gains_on)
    rng = np.random.default_rng(seed)
    p = c._thermal_params
    plant = ThermalModel(replace(p, internal_gains_profile=list(true_gains), house_heat_loss_scale=true_scale))
    n = int(days * 96)
    # synoptic weather: AR(1) with a 2-day memory, plus a 2 K daily swing
    a = math.exp(-DT / 48.0); w = 0.0; out = []
    for i in range(n + 1):
        w = a * w + math.sqrt(1 - a * a) * synoptic * rng.normal()
        out.append(1.0 + w + 2.0 * math.sin(2 * math.pi * (i * DT - 9) / 24))
    ua = p.heat_loss_coefficient * true_scale
    s = ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0,
                     lower_floor_temperature=21.0, outdoor_temperature=out[0])

    def read(x, i):
        x = x + sigma * rng.normal() + drift * math.sin(2 * math.pi * i / (96 * 7))
        return round(x / quantum) * quantum if quantum else x
    r_prev = read(s.room_temperature, 0)
    real = dt_util.now
    orig = fl.fold_joint_heat_loss_and_gains
    truth = {}
    if clean_dt:
        # perturbation: the moments' regressor is the true dT, everything else unchanged
        def decoupled(m, scale, prof, params, t0, resid, dT, dt_h):
            return orig(m, scale, prof, params, t0, resid, truth["dT"], dt_h)
        fl.fold_joint_heat_loss_and_gains = decoupled
    try:
        for i in range(n):
            t = T0 + timedelta(hours=i * DT)
            hour = t.hour + t.minute / 60
            sun = 200.0 if 9 <= t.hour < 15 else 0.0
            s = replace(s, outdoor_temperature=out[i], solar_radiation=sun)
            cop = float(c._thermal_model.compute_cop(out[i]))
            need = (ua * (21.0 - out[i]) - 0.3) / cop + 1.2 * (21.0 - s.room_temperature)
            power = float(np.clip(need, 0.0, 5.0))
            nxt = cm._replay_step(plant, s, power, out[i], (0.0, 0.0), DT, hour, None, None)
            obs = read(nxt.room_temperature, i + 1)
            truth['dT'] = s.room_temperature - out[i]
            opening = replace(s, room_temperature=r_prev, upper_floor_temperature=r_prev)
            iv = cm.FabricInterval(opening, t, t + timedelta(hours=DT), DT, power)
            c._current_state = replace(nxt, room_temperature=obs, upper_floor_temperature=obs, outdoor_temperature=out[i])
            c._current_action = {"power": power}
            dt_util.now = lambda e=t + timedelta(hours=DT): e
            c._refresh_model_corrections()
            asyncio.run(c._async_learn_house_heat_loss(iv))
            s, r_prev = nxt, obs
    finally:
        dt_util.now = real
        fl.fold_joint_heat_loss_and_gains = orig
    prof = c._internal_gains_profile or [p.internal_gains] * 24
    return c, np.array(prof), float(c._house_heat_loss_scale), c._house_heat_loss_samples


def shape(g):
    return float(np.mean([g[h] for h in EVE]) - np.mean([g[h] for h in NIGHT]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--legacy", action="store_true")
    ap.add_argument("--days", type=float, default=42)
    ap.add_argument("--only")
    ap.add_argument("--noise", action="store_true", help="run the reading-noise arms instead")
    ap.add_argument("--seeds", action="store_true", help="the noise finding: white 0.1 and 0.05 degC over seeds and weather")
    ap.add_argument("--clean-dt", action="store_true")
    a = ap.parse_args()
    if a.legacy:
        fl.JOINT_GAINS_MIN_SAMPLES = math.inf
    tp, tt = time.process_time(), time.thread_time()
    pk = lambda e, n: [e if h in EVE else n for h in range(24)]
    if a.seeds:
        arms = {f"w{sg:g}_syn{sy:g}_s{sd}": (pk(.3, .3), 1.0, dict(sigma=sg, synoptic=sy, seed=sd))
                for sg in (0.0, .05, .1) for sy, sd in ((3.0, 11), (3.0, 12), (5.0, 13), (5.0, 14), (7.0, 15))}
    elif a.noise:
        arms = {f"{nm}_syn{sy:g}": (pk(.3, .3), 1.0, dict(synoptic=sy, **kw)) for sy in (2.0, 5.0) for nm, kw in
                (("clean", {}), ("white0.05", dict(sigma=.05)), ("white0.1", dict(sigma=.1)),
                 ("quant0.1", dict(quantum=.1)), ("drift0.2", dict(drift=.2)))}
    else:
        arms = {"eve0.8_s1": (pk(.8, .2), 1.0, {}), "eve0.8_s2": (pk(.8, .2), 1.0, dict(seed=2)),
                "eve0.6_s3": (pk(.6, .2), 1.0, dict(seed=3)), "eve0.8_ua1.2": (pk(.8, .2), 1.2, dict(seed=4)),
                "eve0.7_ua0.85": (pk(.7, .3), .85, dict(seed=5)), "eve0.8_syn3": (pk(.8, .2), 1.0, dict(seed=6, synoptic=3.0)),
                "flat0.3": (pk(.3, .3), 1.0, {}), "flat0.6": (pk(.6, .6), 1.0, dict(seed=2))}
    ratios, bias = [], {}
    for name, (g, sc, kw) in arms.items():
        if a.only and a.only not in name:
            continue
        c, prof, scale, k = run(g, sc, a.days, clean_dt=a.clean_dt, **kw)
        true, got = shape(g), shape(prof)
        err = float(np.mean([abs(prof[h] - g[h]) for h in DARK]))
        r = got / true if true else float("nan")
        bias.setdefault(kw.get('sigma', 0.0), []).append(scale / sc - 1)
        if true:
            ratios.append(r)
        print(f"CELL {name} shape_true={true:.3f} shape_learned={got:.3f} shape_ratio={r:.3f} pred_err_kW={err:.3f} "
              f"gain_mean_dark={np.mean([prof[h] for h in DARK]):.3f} true_mean_dark={np.mean([g[h] for h in DARK]):.3f} "
              f"scale={scale:.4f} scale_err={scale / sc - 1:+.4f} samples={k}", flush=True)
    if ratios:
        x = sorted(ratios)
        print(f"RESULT shape_ratio_mean={np.mean(x):.4f} ratio\nRESULT shape_ratio_min={x[0]:.4f} ratio\nRESULT shape_ratio_max={x[-1]:.4f} ratio")
        print(f"RESULT shape_ratio_drop_most_favourable={np.mean(x[1:]) if len(x) > 1 else x[0]:.4f} ratio")
    if a.seeds:
        for sg, b in bias.items():
            b = sorted(b)
            print(f"RESULT scale_err_sigma{sg:g}={np.mean(b):+.4f} ratio min={b[0]:+.4f} max={b[-1]:+.4f} drop_most_favourable={np.mean(b[:-1]) if len(b) > 1 else b[0]:+.4f} cells={len(b)}")
    print(f"RESULT thread_factor={(time.process_time() - tp) / max(time.thread_time() - tt, 1e-9):.4f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={open('/proc/vmstat').read().split('pswpin ')[1].split()[0]}")


if __name__ == "__main__":
    main()

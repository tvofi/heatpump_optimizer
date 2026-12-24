#!/usr/bin/env python3
"""D2.M5 sysid-bias: SystemIdentification's fitted UA and what adoption_decision admits.

METRIC admitted_over_bar: nights adoption_decision admits whose fitted UA is more than 10 % off the
  plant's true UA (the gate's own bar, UA_ADOPTION_HALFWIDTH_BAR = log 1.10).
KEY: the UA identify_slab delivers against the plant's simulated UA.
Grid: 8 derived single-zone presets (4 structures x 2 eras) x true UA 0.85/1.0/1.2 of the declared
  x reading noise clean / white / quantised 0.1 degC / drifting x seeds.
Command (repository root):
  PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round12/D2/s3-catchup/m5_sysid_bias.py [--noise white0.02]
Perturbation: --no-gate sets UA_ADOPTION_HALFWIDTH_BAR to 10 in memory: admitted_over_bar goes UP.
Null control: noise clean. Baseline c9e0387c.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, math, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[6]
for _p in ("tests/hastub", "custom_components", "tests"):
    sys.path.insert(0, str(ROOT / _p))
import numpy as np
import harness  # noqa: F401
from profiles import house
from heatpump_optimizer import presets, sysid as S
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

NIGHT = datetime(2026, 1, 15, 23, tzinfo=timezone.utc)
STRUCT = (presets.STRUCTURE_TIMBER_CRAWLSPACE, presets.STRUCTURE_TIMBER_SLAB, presets.STRUCTURE_CONCRETE_SLAB, presets.STRUCTURE_MASONRY)
ERAS = (presets.ERA_PRE_1960, presets.ERA_1960_1980)
NOISE = {"clean": {}, "white0.02": {"sigma": .02}, "white0.05": {"sigma": .05}, "quant0.1": {"q": .1},
         "drift0.02": {"drift": .02}, "drift0.05": {"drift": .05}}


def night(st, era, mult, seed, sigma=0.0, q=0.0, drift=0.0):
    cfg = house(two_zone=False, dhw=False)
    d = presets.derive(presets.BuildingPreset(structure=st, era=era, heated_area_m2=120, lower_emitter=presets.EMITTER_FLOOR))
    d.pop("heating_response_hours", None); cfg.update(d)
    decl = ThermalParameters.from_config(cfg); decl.two_zone_enabled = False
    tp = ThermalParameters.from_config(cfg); tp.two_zone_enabled = False; tp.house_heat_loss_scale = decl.house_heat_loss_scale * mult
    plant = ThermalModel(tp)
    ua0 = decl.heat_loss_coefficient * decl.house_heat_loss_scale; ua = ua0 * mult; g = float(decl.internal_gains)
    sid = S.SystemIdentification(S.SysIdConfig(min_days_between_runs=0.0, gains_prior_kw=g))
    if not sid.arm(NIGHT, plant=decl):
        return None
    hold = max(ua * 21 - g, 0.0)
    s = ThermalState(room_temperature=21.0, slab_temperature=21 + hold / decl.slab_heat_transfer, outdoor_temperature=0.0)
    rng = np.random.default_rng(seed); off = rng.uniform(0, q) if q else 0.0
    when = NIGHT
    for i in range(32):
        r = s.room_temperature + sigma * rng.normal() + drift * i * .25 * (1 if seed % 2 else -1) + off
        r = round(r / q) * q if q else r
        o = sid.step(now=when, room_temp=r, outdoor_temp=0.0, price=.1, price_horizon=np.full(48, 1.0), learner_samples=0,
                     max_power_kw=3.5, cop=3.0, plan_power_kw=hold / 3,
                     house=S.HousePlant(ua=ua0, capacity=decl.room_thermal_mass, gains=g, slab_mass=decl.slab_thermal_mass, slab_transfer=decl.slab_heat_transfer))
        if not sid.active:
            break
        el = hold / 3 if o is None else float(o)
        for _ in range(15):
            s = plant.simulate_step(s, electrical_power=0.0, outdoor_temp=0.0, dt_hours=1 / 60, external_heat_kw=el * 3)
        when += timedelta(hours=.25)
    res = sid.result
    if not res or not res.completed:
        return False, float("nan")
    return bool(S.adoption_decision(res, decl).admit), res.heat_loss_kw_per_c / ua - 1


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--noise"); ap.add_argument("--no-gate", action="store_true"); ap.add_argument("--seeds", type=int, default=2)
    a = ap.parse_args()
    if a.no_gate:
        S.UA_ADOPTION_HALFWIDTH_BAR = 10.0
    tp, tt = time.process_time(), time.thread_time()
    for nm, kw in NOISE.items():
        if a.noise and nm not in a.noise.split(","):
            continue
        n = adm = bad = 0; b, allb = [], []
        for st in STRUCT:
            for era in ERAS:
                for m in (.85, 1.0, 1.2):
                    for sd in range(1 if nm == "clean" else a.seeds):
                        r = night(st, era, m, sd, **kw)
                        if r is None:
                            continue
                        n += 1
                        if math.isfinite(r[1]): allb.append(r[1])
                        if r[0]:
                            adm += 1; b.append(r[1]); bad += abs(math.log1p(r[1])) > math.log(1.1)
        print(f"RESULT {nm}.nights={n} count admitted={adm} admitted_over_bar={bad} admitted_bias_min={min(b, default=float('nan')):+.4f} "
              f"max={max(b, default=float('nan')):+.4f} all_fits_bias_p5={np.percentile(allb,5) if allb else float('nan'):+.4f} p95={np.percentile(allb,95) if allb else float('nan'):+.4f}", flush=True)
    print(f"RESULT thread_factor={(time.process_time()-tp)/max(time.thread_time()-tt,1e-9):.4f}\nRESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()

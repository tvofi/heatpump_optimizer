#!/usr/bin/env python3
"""D14 detector, class N-objective-as-money.

Property: no currency field the optimizer publishes (every field of
``optimizer.OptimizationResult`` named ``prices`` or ending ``_cost`` /
``_savings``) may carry the solve-only price risk premium: with
``price_risk_lambda > 0`` each must equal the figure a meter bills on the raw
input prices.

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 <abs>/detect.py --repo .
Count's key: the value the production seam delivers on a solved
``HeatPumpOptimizer.optimize`` result (golden ``price_risk`` scenario,
lambda=1, sigma 0.5 on the 45 % guessed steps), checked by one of three
oracles per field:
  prices          == the raw input prices,
  predicted_cost  == sum(raw price * (space + dhw) * dt)   (no PV => linear),
  dhw_heating_cost== sum(raw price * dhw * dt),
  baseline_cost   == the same field solved at lambda=0 (the reference house
                     does not depend on the plan, so the premium cannot move it).
Every other currency field is listed as a seam with oracle 'none' (not counted).
Null control: --lam 0 (no premium) must print instances=0.
Expected at baseline 20d2f3a9e: instances=0.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, dataclasses, sys

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
ap.add_argument("--lam", type=float, default=1.0)
a = ap.parse_args()
repo = os.path.abspath(a.repo)
sys.path[:0] = [os.path.join(repo, "tests"), os.path.join(repo, "tests", "hastub"),
                os.path.join(repo, "custom_components")]
os.chdir(repo)
import numpy as np
import golden  # noqa: E402
from heatpump_optimizer import optimizer as O  # noqa: E402

FIELDS = [f.name for f in dataclasses.fields(O.OptimizationResult)
          if f.name == "prices" or f.name.endswith("_cost") or f.name.endswith("_savings")]


def solve(lam, dhw):
    built = golden.make(dhw=dhw, opt_overrides={"price_risk_lambda": lam})
    opt = built["optimizer"]
    n = len(built["prices"])
    known = golden.known_mask(n, int(n * 0.55))
    sigma = np.where(known, 0.0, 0.5)
    r = opt.optimize(inputs=golden.solve_inputs(
        initial_state=built["state"], prices=built["prices"],
        outdoor_temps=built["outdoor"], wind_speeds=built["wind"],
        precipitation=built["rain"], solar_radiation=built["solar"],
        start_time=golden.START, price_known=known, price_sigma=sigma))
    return r, np.asarray(built["prices"][:len(r.power_schedule)], float), opt.config.dt_hours


seams = inst = 0
for dhw in (False, True):
    r, raw, dt = solve(a.lam, dhw)
    r0, _, _ = solve(0.0, dhw)
    sp = np.asarray(r.power_schedule, float)
    dh = np.asarray(r.dhw_power_schedule or np.zeros_like(sp), float)[:len(sp)]
    for f in FIELDS:
        v = getattr(r, f)
        if f == "prices":
            want, got = raw.tolist(), list(v)[:len(raw)]
            bad = not np.allclose(got, want, rtol=1e-9, atol=1e-9)
            oracle = "raw input"
        elif f == "predicted_cost":
            want, got = float(np.sum(raw * (sp + dh)) * dt), float(v)
            bad = abs(got - want) > 1e-6 * max(1.0, abs(want))
            oracle = "sum raw*(space+dhw)*dt"
        elif f == "dhw_heating_cost" and dhw:
            want, got = float(np.sum(raw * dh) * dt), float(v)
            bad = abs(got - want) > 1e-6 * max(1.0, abs(want))
            oracle = "sum raw*dhw*dt"
        elif f == "baseline_cost":
            want, got = float(r0.baseline_cost), float(v)
            bad = abs(got - want) > 1e-6 * max(1.0, abs(want))
            oracle = "lambda=0 solve"
        else:
            print(f"SEAM optimizer.py:OptimizationResult.{f} dhw={dhw} oracle=none")
            continue
        seams += 1
        inst += bad
        g = got if not isinstance(got, list) else round(sum(got), 6)
        w = want if not isinstance(want, list) else round(sum(want), 6)
        print(f"SEAM optimizer.py:OptimizationResult.{f} dhw={dhw} oracle={oracle} "
              f"got={g:.6f} want={w:.6f} {'instance' if bad else 'guarded'}")
print(f"RESULT seams={seams} instances={inst}")

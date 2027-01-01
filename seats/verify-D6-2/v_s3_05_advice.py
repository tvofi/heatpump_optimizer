#!/usr/bin/env python3
"""verify-D6-2, D6-s3-05 (own harness). Metric: (1) share of post-1980 building answers whose derived loss is under the default, by W/K/m2;
(3) distinct triple-glazing figures in en.json; (4) cells where doubling comfort_weight (5->10) moves the plan (kWh moved between steps) more
than doubling price_weight or one degree of target: a local step, not the finder's full-range sweep.
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D6-2/v_s3_05_advice.py   Expected: REPORT.md. 2 processes."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v, "1")
import itertools, json, multiprocessing as mp, re, sys
from concurrent.futures import ProcessPoolExecutor
sys.path[:0] = [".", "custom_components", "tests"]
import harness, golden, numpy as np  # noqa
from heatpump_optimizer import const as c, presets as p, thermal_model as t
def solve(a):
    (pr, w), kw = a; b = golden.make(dhw=False, price_profile=pr, weather_profile=w, opt_overrides=kw)
    r = b["optimizer"].optimize(inputs=golden.solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"], precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START))
    return np.asarray(r.power_schedule, float)
if __name__ == "__main__":
    d = t.ThermalParameters(); dl = d.heat_loss_coefficient; rows = []
    for era, st in itertools.product(p.ERAS, getattr(p, "STRUCTURES", ("timber_slab", "masonry"))):
        rows.append((era, st, p.derive(p.BuildingPreset(era=era, structure=st, lower_emitter=p.EMITTER_FLOOR))["house_heat_loss_coefficient"]))
    new = [r for r in rows if r[0] in ("1980_2005", "post_2005", "low_energy")]
    print("default loss", dl, "kW/K; area", c.DEFAULT_HEATED_AREA, "->", round(1000 * dl / c.DEFAULT_HEATED_AREA, 2), "W/K/m2; newer rows", new); print("default COP", d.cop_nominal, "at", d.cop_reference_temp, d.cop_flow_reference_temp)
    print(f"RESULT newer_houses_under_default={sum(r[2] < dl for r in new)} of {len(new)}")
    s = json.dumps(json.load(open("custom_components/heatpump_optimizer/translations/en.json")), ensure_ascii=False); print("RESULT triple_glazing_figures=", sorted(set(re.findall(r"[^.\"]*[\d.]+[^\"]{0,40}triple[^\"]{0,40}", s))))
    base = dict(comfort_weight=5.0, price_weight=1.0); cells = list(itertools.product(("winter_typical", "winter_extreme", "shoulder"), ("winter_mild", "shoulder")))
    va = [base, {**base, "comfort_weight": 10.0}, {**base, "price_weight": 2.0}, {**base, "comfort_temp_day": 20.0, "comfort_temp_night": 18.5}, {**base, "comfort_temp_day": 21.0, "comfort_temp_night": 19.5}]
    jobs = [(x, v) for x in cells for v in va]
    with ProcessPoolExecutor(2, mp_context=mp.get_context("fork")) as ex: g = list(ex.map(solve, jobs))
    top = 0
    for i, x in enumerate(cells):
        q = g[5 * i:5 * i + 5]; m = [round(float(np.abs(a - b).sum() * .25), 2) for a, b in ((q[1], q[0]), (q[2], q[0]), (q[3], q[4]))]; top += m[0] == max(m) and m[0] > 0; print("  kWh moved by comfort_weight x2 / price_weight x2 / one degree", x, m)
    print(f"RESULT comfort_weight_strongest={top} of {len(cells)} cells\nRESULT load1={os.getloadavg()[0]:.2f}")

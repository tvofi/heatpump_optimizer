"""The one-walk charge against the row-by-row one, on a gradient's rows (one step nudged by 1 W). Command: PYTHONPATH=tests/hastub python3 spike/eq.py"""
import os, sys, time
sys.path[:0] = [".", "tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import numpy as np, bench2 as B, arms2 as A
from heatpump_optimizer.thermal_model import WeatherSeries
rng = np.random.default_rng(0); worst = 0; ta = tb = 0
for h in B.houses("derate") + B.houses("stores"):
    o, st, price, out = B.build(h, 0); dw = rng.uniform(0, 2, 96) * (rng.random(96) < .4)
    lv = dw + rng.uniform(0, 1, (97, 96)) * 0 + rng.uniform(0, 1, 96)[None]; lv[1:] += np.eye(96) * 1e-3; dr = [o.model.dhw_draw_rate(k / 4) for k in range(96)]
    w = WeatherSeries(outdoor_temps=out); t = time.perf_counter(); a = A._row_walk(o.model, 50., dw, w, dr, .25, lv); ta += time.perf_counter() - t
    t = time.perf_counter(); b = A.rows_walk(o.model, 50., dw, w, dr, .25, lv); tb += time.perf_counter() - t
    worst = max(worst, np.abs(a[0][0] - b[0][0]).max(), np.abs(a[1] - b[1]).max())
print(f"RESULT worst difference {worst:.2e}; row by row {ta:.2f} s, at once {tb:.2f} s")

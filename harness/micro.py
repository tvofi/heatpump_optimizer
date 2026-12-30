"""micro.py: us per call of the batch with a gradient's 97 rows and with one row, per plant; the 10th percentile of many calls."""
import sys, time; sys.argv = sys.argv[:1]
import numpy as np
from dataclasses import replace
from heatpump_optimizer import thermal_model as tm
import stress
want = ["shoulder/1z/space", "summer/1z/space/valve", "shoulder/2z/space"]
sp = {c["label"]: c for c in stress.sweep_combinations()}
for l in want:
    c = dict(sp[l]); c.pop("label"); r = stress.build_case(**c); m = r["model"]; n = r["n"]
    w = tm.WeatherSeries(outdoor_temps=r["outdoor"], wind_speeds=r["wind"], precipitation=r["rain"], solar_radiation=r["solar"])
    base = np.clip(np.asarray(r["result"].power_schedule, float)[:n], 0, 4); g = np.vstack([base, base + 1e-3 * np.eye(n)])
    out = []
    for P in (g, g[:1]):
        ts = []
        for _ in range(150):
            t = time.thread_time(); m.simulate_trajectory_batch(r["initial"], P, w, full_tracks=False); ts.append(time.thread_time() - t)
        out.append(1e6 * np.percentile(ts, 10))
    print(f"{l:26s} 97 rows {out[0]:7.0f} us   1 row {out[1]:7.0f} us")

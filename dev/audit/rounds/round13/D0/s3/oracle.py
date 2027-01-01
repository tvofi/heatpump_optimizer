"""D0.M8: the same-information oracle on the grid plants `regret_oracle.py` prints NO-READ for.

Metric: regret = C_real - C_same, C_real the followed day's bill of production's loop
  (re-plan every 2 h, the oracle's own cadence), C_same the cheapest of: the executed
  day, its energy moved to the cheapest steps, and 300 random energy moves (seed 0),
  admitted by `regret_oracle.py`'s rule (power limits; bound violation no larger; no
  store ends with less heat), held here on the buffer and wood tanks too. The model gap
  is not measured: the loop's forecast is the realised price, so a step is booked at it.
Hooks: heatpump_optimizer.optimizer:HeatPumpOptimizer.optimize (loop.py `run`),
  heatpump_optimizer.thermal_model:ThermalModel.simulate_trajectory_with_dhw.
Perturbation: `--drop-starts` cuts production to its first start: C_real and regret go UP.
Null control: the `flat` cells of the same grid (a flat bill cannot fall at equal energy).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/oracle.py
  [--filter SUBSTR ...] [--out FILE] [--jobs 4] [--drop-starts]
Expected: see results/oracle_summary.txt. Tolerance +-0.5 pct points.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux cloud box.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
import argparse, json, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import timedelta
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import d0s3_lib as L
import loop
DT = 0.25; TRIES = 300; TOL = 1e-6

def one(job):
    name, drop = job
    t0, w0 = time.process_time(), time.thread_time()
    out = dict(cell=name)
    try:
        r = loop.run(name, "prod", 1, 120, 1.0, drop=drop)
        _, inp = loop.system("/".join(name.split("/")[:5] + ["24h"]))
        p = r["params"]; plant = L.tm.ThermalModel(p); f = inp.forecast
        opt, _ = loop.system(name)
        x, d = r["x"], r["d"]; T = len(x)
        when = [inp.start_time + timedelta(hours=i * DT) for i in range(T)]
        hrs = np.array([w.hour + w.minute / 60 for w in when])
        nxt = [w + timedelta(hours=DT) for w in when]
        lo, hi = map(np.array, zip(*[opt.config.get_temp_bounds(w.hour + w.minute / 60, w) for w in nxt]))
        from heatpump_optimizer.dhw_schedule import hour_in_windows, parse_windows
        inside = np.array([hour_in_windows(w.hour + w.minute / 60, parse_windows("06:00-08:30, 17:00-22:00")) for w in nxt])
        ws = L.WeatherSeries(outdoor_temps=f.outdoor_temps, wind_speeds=f.wind_speeds, precipitation=f.precipitation, solar_radiation=f.solar_radiation)
        price = np.asarray(f.prices, dtype=float); pmax = float(p.max_electrical_power); dhw = p.dhw_enabled
        def score(s):
            w = plant.simulate_trajectory_with_dhw(initial_state=inp.state, space_power_schedule=s, dhw_power_schedule=d, weather=ws, step_hours=hrs, dt_hours=DT)
            z = np.array([w[2][1:], w[3][1:]] if p.two_zone_enabled else [w[0][1:]])
            v = float((np.maximum(0, lo - z.min(0)) + np.maximum(0, z.max(0) - hi)).sum() * DT)
            if dhw:
                t = np.asarray(w[4][1:], dtype=float)
                v += float((np.maximum(0, p.dhw_min_temp - t) * inside + np.maximum(0, t - p.dhw_hard_max_temp)).sum() * DT)
            return v, [float(q[-1]) for q in w[:7] if q is not None]
        ref = score(x)
        cost = lambda s: float(((s + d) * price).sum() * DT)
        def admits(s):
            if s.min() < -1e-9 or (s + d).max() > max(pmax, (x + d).max()) + 1e-9:
                return False
            v, e = score(s)
            return v <= ref[0] + TOL and all(a >= b - TOL for a, b in zip(e, ref[1]))
        c0 = cost(x); best, bc, win = x, c0, "executed"
        g, left = np.zeros(T), float(x.sum())
        for i in np.argsort(price, kind="stable"):
            g[i] = min(max(pmax - d[i], 0.0), left); left -= g[i]
        if cost(g) < bc - 1e-9 and admits(g):
            best, bc, win = g, cost(g), "greedy"
        rng = np.random.default_rng(0)
        b2, c2 = x.copy(), c0
        for _ in range(TRIES):
            i, j = (int(q) for q in rng.integers(0, T, 2))
            m = min(float(rng.uniform(0, pmax)), b2[i], pmax - d[j] - b2[j])
            if i == j or m <= 0:
                continue
            c = b2.copy(); c[i] -= m; c[j] += m
            if cost(c) < c2 - 1e-9 and admits(c):
                b2, c2 = c, cost(c)
        if c2 < bc - 1e-9:
            best, bc, win = b2, c2, "perturbed"
        out.update(C_real=c0, C_same=bc, regret=c0 - bc, winner=win, violation=ref[0], kwh=float((x + d).sum() * DT), bad=r["bad"],
                   min_room=r["min_room"], above=r["above"], below=r["below"], min_tank=r["min_tank"], starts=r["starts"])
    except Exception as e:  # noqa: BLE001 - a cell that cannot run is reported by name
        out["error"] = f"{type(e).__name__}: {e}"
    out["tf"] = (time.process_time() - t0) / max(1e-9, time.thread_time() - w0)
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--filter", nargs="*", default=[""]); ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--drop-starts", action="store_true")
    ap.add_argument("--out", default=os.path.join(HERE, "results", "oracle.jsonl"))
    a = ap.parse_args()
    cells = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d0-grid"], capture_output=True, text=True, check=True).stdout.split()
    done = {json.loads(l)["cell"] for l in open(a.out)} if os.path.exists(a.out) else set()
    order = {"24h": 0, "6h": 1, "48h": 2}
    todo = sorted((c for c in cells if c not in done and all(q in c for q in a.filter) and c.split("/")[4] != "plain"), key=lambda c: order[c.split("/")[5]])
    with ProcessPoolExecutor(a.jobs) as ex, open(a.out, "a") as f:
        for fu in as_completed([ex.submit(one, (c, a.drop_starts)) for c in todo]):
            f.write(json.dumps(fu.result()) + "\n"); f.flush()
    rows = [json.loads(l) for l in open(a.out)]; good = [r for r in rows if "error" not in r]
    print(f"RESULT cells={len(rows)} count\nRESULT errors={len(rows) - len(good)} count")
    print(f"RESULT C_real_sum={sum(r['C_real'] for r in good):.4f} SEK\nRESULT regret_sum={sum(r['regret'] for r in good):.4f} SEK")
    print(f"RESULT regret_flat={sum(r['regret'] for r in good if r['cell'].startswith('flat/')):.4f} SEK")
    print(f"RESULT thread_factor={max((r['tf'] for r in good), default=0):.3f} ratio\nRESULT load1={L.load1():.2f} load\nRESULT swapins={L.swapins()} count")

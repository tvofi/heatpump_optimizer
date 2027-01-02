"""The month's credit in tests/house_plant.py's house, which shares no equation with the model (every part up to 15 % off it).

Run as month.py. SEED draws the house. Same arms and columns; the truth is the same house, same seed, under the plain thermostat.
"""
import argparse, os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import datetime
import numpy as np


def one(job):
    import logging
    logging.disable(logging.CRITICAL)
    two, sky, ctl, seed, days, more, known = job
    import house_plant as HP, saving_house as H
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, WeatherSeries
    from profiles import house, prices, weather
    start = datetime(2026, 4, 13) if sky == "shoulder" else datetime(2026, 1, 12)
    cfg = house(two_zone=two, dhw=False, **dict(more))
    p = ThermalParameters.from_config(cfg)
    p.dhw_enabled = False
    opt = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig())
    out, _w, _r, sun = (np.asarray(a, float)[:96] for a in weather(sky, start))
    px = np.asarray(prices("shoulder" if sky == "shoulder" else "winter_typical", start), float)[:96]
    hours = np.arange(96) / 4
    want = np.where((hours >= 22) | (hours < 7), 19.5, 21.0)
    rank = np.argsort(np.argsort(px, kind="stable"), kind="stable")
    act = want + (np.where(rank < 32, 1.0, np.where(rank >= 64, -1.0, 0.0)) if ctl == "shift" else 0.0)
    a, b = HP.House(cfg, p, seed, 35.0), HP.House(cfg, p, seed, 35.0)
    if known:  # the pump's COP as the model has it, as where a heat meter taught it; every other part stays off
        a.cop = b.cop = lambda outdoor, flow: float(opt.model.compute_cop(outdoor))
    heat, kept, lead = opt._stored_thermal_energy, None, 2
    tot = dict.fromkeys(("paid", "kwh", "true", "today", "carried", "d_true", "d_today", "d_carried"), 0.0)
    cops, ser = [], lambda w: WeatherSeries(**dict(zip(("outdoor_temps", "wind_speeds", "precipitation", "solar_radiation"), (np.full(2, v) for v in w))))

    def run(h, kw, q):
        for m in range(30):
            h.minute(kw, 0.0, 0.0, float(out[(q + m // 15) % 96]), float(sun[(q + m // 15) % 96]), (q / 4 + m / 60) % 24, 21.0)
    for k in range(0, (days + lead) * 96, 2):
        q = k % 96
        w = (float(out[q]), 2.0, 0.0, float(sun[q]))
        s, t = HP.measured(a, w[0]), HP.measured(b, w[0])
        kw = float(np.mean(opt._compute_baseline_power(ser(w), s, 0.25, np.full(2, act[q]), start=s)[0]))
        tkw = float(np.mean(opt._compute_baseline_power(ser(w), t, 0.25, np.full(2, want[q]), start=t)[0]))
        held = float(np.mean(opt._compute_baseline_power(ser(w), s, 0.25, np.full(2, want[q]))[0]))
        pred = s
        for _ in range(2):
            pred = opt.model.simulate_step(pred, kw, *w, 0.25)
        run(a, kw, q); run(b, tkw, q)
        o = float(out[(q + 2) % 96])
        end, tend = HP.measured(a, o), HP.measured(b, o)
        kept, ckw, cheat = H.settle(opt, kept, s, end, kw, w, 0.5, float(want[q]))
        if k >= lead * 96:
            e = 0.5 * float(np.mean(px[[q, q + 1]]))
            for name, v in (("paid", kw), ("true", tkw), ("today", held), ("carried", ckw)):
                tot[name] += v * e
            tot["kwh"] += kw * 0.5
            tot["d_true"] += heat(end) - heat(s) - heat(tend) + heat(t); tot["d_today"] += heat(pred) - heat(s); tot["d_carried"] += cheat
            cops.append(opt.model.compute_cop(w[0]))
    each = tot["paid"] / max(tot["kwh"], 1e-9) / float(np.mean(cops))
    return job, tot["paid"], *(tot[n] - tot["paid"] + tot["d_" + n] * each for n in ("true", "today", "carried"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=10); ap.add_argument("--seeds", type=int, default=6); ap.add_argument("--skies", default="winter_mild,shoulder"); ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--known-cop", action="store_true")
    o = ap.parse_args()
    valve = (("buffer_tank_volume", 500.0), ("mixing_valve_mode", "manual"))
    jobs = [(z, s, c, n + 1, o.days, m, o.known_cop) for m in ((), valve) for z in (False, True) for s in o.skies.split(",") for c in ("plain", "shift") for n in range(o.seeds)]
    rows = {}
    with ProcessPoolExecutor(o.jobs) as ex:
        for (z, s, c, n, _d, m, _k), paid, true, today, kept in ex.map(one, jobs):
            rows.setdefault(("two floors" if z else "one zone") + (", valve" if m else "") + f", {s}, {c}", []).append((paid, true, today - true, kept - true))
    print(f"{o.days} days, {o.seeds} houses each; SEK off the truth per house")
    for k, v in rows.items():
        f = lambda i: " ".join(f"{x[i]:+6.0f}" for x in v)
        print(f"{k:40s} bill {np.mean([x[0] for x in v]):5.0f} true {np.mean([x[1] for x in v]):5.0f} | today {f(2)} | carried {f(3)}", flush=True)

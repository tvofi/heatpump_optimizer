"""One month, cycle by cycle, without a solve: what the month's row credits, beside an independent simulation.

Run from the repository's root: PYTHONPATH=tests/hastub:tests:custom_components:<this folder> python3 month.py [--days 30] [--houses SUB] [--seasons A,B] [--jobs 4]
The real house is the integration's model with its loss scaled (x1, x1.15, /1.15) or its windows opened at 24.5 degrees.
plain: it is run by the very thermostat it is compared with; the true saving is 0.
shift: a thermostat set 1 K up in the day's cheapest 8 hours and 1 K down in the dearest 8; it truly saves.
truth: the same real house under the plain thermostat, simulated on its own, heat left priced as the row prices it.
today: the row as main books it. carried: this design. off: SEK of credit less the truth, over the days run.
"""
import argparse, os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import datetime
import numpy as np

SEASONS = {"winter": ("winter_cold", "winter_typical", datetime(2026, 1, 1)), "spring": ("shoulder", "shoulder", datetime(2026, 4, 1)),
           "summer": ("summer_warm", "summer_typical", datetime(2026, 7, 1))}
WATER = 0.17  # kW, the hot water every arm buys alike: a summer month has a price per kWh
ROOMS = ("room_temperature", "upper_floor_temperature", "lower_floor_temperature")


def scaled(p, k):
    q = replace(p, heat_loss_coefficient=p.heat_loss_coefficient * k, upper_floor_heat_loss=p.upper_floor_heat_loss * k,
                lower_floor_heat_loss=p.lower_floor_heat_loss * k)
    return replace(q, zone_groups=tuple(replace(g, heat_loss_kw_per_k=g.heat_loss_kw_per_k * k) if getattr(g, "heat_loss_kw_per_k", None) else g for g in p.zone_groups)) if p.zone_groups else q


def one(job):
    import logging
    logging.disable(logging.CRITICAL)
    name, season, ctl, sched, loss, cap, days, restart, cycle, pump, event = job
    # pump: 'meter' draws 1.2 times the plan for the plan's heat, 'more' draws and heats 1.2 times, 'poor' gives 0.8 of the heat
    warms, draws = {'': (1.0, 1.0), 'meter': (1.0, 1.2), 'more': (1.2, 1.2), 'poor': (0.8, 1.0)}[pump]
    import kinds
    import saving_house as H
    from heatpump_optimizer.optimizer import HeatPumpOptimizer
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalState, WeatherSeries
    from profiles import prices, weather
    opt, _cfg, _gas = kinds.build({**kinds.houses()[name], "dhw": False}, {})
    p, model = opt.model.params, opt.model
    real = HeatPumpOptimizer(ThermalModel(scaled(p, loss)), opt.config)
    sky, price, start = SEASONS[season]
    out, wind, rain, sun = (np.asarray(a, float)[:96] for a in weather(sky, start))
    px = np.asarray(prices(price, start), float)[:96]
    rng = np.random.default_rng(7)
    warm, clear = np.zeros(days + 3), rng.uniform(0.3, 1.2, days + 3)
    for d in range(1, days + 3):
        warm[d] = 0.7 * warm[d - 1] + rng.normal(0, 2.0)
    zones = len(p.zone_groups) if p.nzone_active else 0
    rank = np.argsort(np.argsort(px, kind="stable"), kind="stable")
    hours = np.arange(96) / 4
    want = np.where((hours >= 22) | (hours < 7), 19.5, 21.0) if sched else np.full(96, 21.0)
    act = want + (np.where(rank < 32, 1.0, np.where(rank >= 64, -1.0, 0.0)) if ctl == "shift" else 0.0)
    vec = lambda t: tuple([float(t)] * zones) if zones else float(t)
    arr = lambda t, n: [np.full(n, float(t))] * zones if zones else np.full(n, float(t))
    DT = 0.25
    n = int(round(cycle / DT))
    opened = (lambda s: s) if cap is None else (lambda s: replace(
        s, **{f: min(getattr(s, f), cap) for f in ROOMS},
        **({"zone_temperatures": tuple(min(t, cap) for t in s.zone_temperatures)} if s.zone_temperatures else {})))

    def drive(s, kw, w):
        return opened(real.model.simulate_step(s, kw, *w, DT))
    s0 = ThermalState(room_temperature=21.0, slab_temperature=22.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                      buffer_tank_temperature=35.0, wood_tank_temperature=H._NO_WOOD_TANK_C if p.two_tank_modelled else None)
    s, t, kept = s0, s0, None
    heat = lambda x: opt._stored_thermal_energy(replace(x, wood_tank_temperature=None))
    tot = dict.fromkeys(("paid", "kwh", "true", "today", "carried", "t_heat", "c_heat", "cop", "k"), 0.0)
    lead = 3
    for k in range(0, (days + lead) * 96, n):
        d, q = divmod(k, 96)
        w = (float(out[q] + warm[d]), float(wind[q]), float(rain[q]), float(sun[q] * clear[d]))
        if k == lead * 96:
            first = heat(s) - heat(t)
        book = k >= lead * 96
        # event, from 06:00 on the third booked day: away (16 degrees for four days, both houses), pause (a day nobody settles,
        # the house on its own thermostat), boost (the pump at full power for three hours, the other house not)
        since = (k - (lead + 2) * 96 - 24) / 4.0
        away, paused, boosted = event == "away" and 0 <= since < 96, event == "pause" and 0 <= since < 24, event == "boost" and 0 <= since < 3
        goal, aim = (16.0, 16.0) if away else (want[q], want[q] if paused else act[q])
        # the command: the thermostat's own power from the measured state, held for the cycle
        ser = WeatherSeries(**dict(zip(("outdoor_temps", "wind_speeds", "precipitation", "solar_radiation"), (np.full(n, float(v)) for v in w))))
        kws = opt._compute_baseline_power(ser, s, DT, arr(aim, n), start=H.beside(s, None))[0]
        kw = p.max_electrical_power if boosted else float(np.mean(kws))
        end = s
        for _ in range(n):
            end = drive(end, kw * warms, w)
        tkw = 0.0
        tks = opt._compute_baseline_power(ser, t, DT, arr(goal, n), start=H.beside(t, None))[0]
        tkw = float(np.mean(tks))
        apart = heat(s) - heat(t)
        for _ in range(n):
            t = drive(t, tkw * warms, w)
        if restart and k % int(restart * 4) == 0:
            kept = None
        if paused:
            s, kept, book = end, None, False
            continue
        kept, ckw, cheat = H.settle(opt, kept, s, end, kw, w, cycle, vec(goal))
        if book:
            held = opt._compute_baseline_power(ser, s, DT, arr(goal, n))[0]
            pred = s
            for _ in range(n):
                pred = model.simulate_step(pred, kw, *w, DT)
            e = cycle * float(np.mean([px[(q + j) % 96] for j in range(n)]))
            tot["paid"] += (kw + WATER) * draws * e; tot["kwh"] += (kw + WATER) * draws * cycle; tot["true"] += (tkw + WATER) * draws * e; tot["plan"] = tot.get("plan", 0.0) + (kw + WATER) * cycle
            tot["today"] += (float(np.mean(held)) + WATER) * e; tot["carried"] += (ckw + WATER) * e
            tot["true_heat"] = tot.get("true_heat", 0.0) + heat(end) - heat(t) - apart
            tot["t_heat"] += heat(pred) - heat(s); tot["c_heat"] += cheat
            tot["cop"] += model.compute_cop(w[0]); tot["k"] += 1
        s = end
    cop = tot["cop"] / tot["k"]
    scale = tot["kwh"] / tot["plan"]  # the row's own calibration to the meter
    each = tot["paid"] / tot["kwh"] / cop if tot["kwh"] > 0 else 0.0
    truth = tot["true"] - tot["paid"] + tot["true_heat"] * each
    return job, {"bill": tot["paid"], "truth": truth, "today": tot["today"] * scale - tot["paid"] + tot["t_heat"] * each * scale,
                 "carried": tot["carried"] * scale - tot["paid"] + tot["c_heat"] * each * scale}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--days", type=int, default=30); a.add_argument("--houses", default=""); a.add_argument("--seasons", default="winter,spring,summer")
    a.add_argument("--jobs", type=int, default=4); a.add_argument("--ctl", default="plain,shift"); a.add_argument("--sched", default="0,1")
    a.add_argument("--real", default="1,1.15,0.87,windows"); a.add_argument("--restart", type=float, default=0); a.add_argument("--pump", default=""); a.add_argument("--event", default=""); a.add_argument("--cycle", type=float, default=0.5)
    o = a.parse_args()
    import kinds
    names = [h for h in kinds.houses() if "dhw" not in h and all(x in h for x in o.houses.split("+") if x)]
    jobs = [(h, s, c, int(f), 1.0 if r == "windows" else float(r), 24.5 if r == "windows" else None, o.days, o.restart, o.cycle, pu, o.event)
            for h in names for s in o.seasons.split(",") for c in o.ctl.split(",") for f in o.sched.split(",") for r in o.real.split(",") for pu in o.pump.split(",")]
    print(f"{'house':22s} {'season':7s} {'run by':6s} {'night':5s} {'real loss':9s} {'bill':>8s} {'truth':>8s} | {'today':>8s} {'off':>8s} | {'carried':>8s} {'off':>8s}")
    with ProcessPoolExecutor(o.jobs) as ex:
        for (h, s, c, f, l, cap, *_, pu, _ev), r in ex.map(one, jobs):
            print(f"{h:22s} {s:7s} {c:6s} {'19.5' if f else '21':5s} {('windows' if cap else f'x{l:.2f}') + (' ' + pu if pu else ''):9s} {r['bill']:8.1f} {r['truth']:8.1f} | {r['today']:8.1f} {r['today'] - r['truth']:+8.1f} | {r['carried']:8.1f} {r['carried'] - r['truth']:+8.1f}", flush=True)


if __name__ == "__main__":
    main()

"""Driven tanks: who makes the hot water, and when the pump takes it over and gives it back.

Command (root of a tree with prototype.patch): PYTHONPATH=tests:tests/hastub python3 spike/handback.py --hours 48 --seeds 2
Arms: always (the pump plans all of it, the option ignored: today), none (no memory), finish (the pump ends the charge it
began), rise (the source is trusted again once the tank rises 3 K with no hot water from the pump), latch (the prototype,
hybrid_source.fall_after: the same rise, but from a turning point above the minimum after a charge of the pump),
latch@N (that rule with a rise of N K), above@N (that rule, handed back N K above the minimum), window (that rule, the minimum asked only inside the use windows),
dip (the shape after the live review: a first short reading within 3 K of the minimum waits for the next one).
--lag M: the burner gives no heat in the first M minutes of the quarter it starts in.
Sources: ok (50 to 60 C), out (stops at hour 4), back (out from hour 4 to 28), low (42 to 55 C: starts under the 45 C minimum),
weak (3 kW, 48 to 56 C).
Metrics: the pump's hot-water kWh, SEK and starts; K h of tank under the minimum inside the use windows; lowest tank; source kWh.
Null control: source "out" from hour 0 with arm always equals the tree without the patch (no source in the plan).
"""
import argparse, os, sys, time
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
sys.path[:0] = [".", "tests", "custom_components"]
from dataclasses import replace
from datetime import datetime, timedelta
import numpy as np
import tests.golden as g
from profiles import solve_inputs
from heatpump_optimizer import hybrid_source as hs
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries, store_short_of_tap

DT, START = 0.25, datetime(2026, 1, 15, 0, 0)
#: starts at, stops at (C), hours it is out, its kW into the tank
SOURCES = {"ok": (50.0, 60.0, (), 12.0), "weak": (48.0, 56.0, (), 3.0), "out": (50.0, 60.0, ((4, 999),), 12.0),
           "back": (50.0, 60.0, ((4, 28),), 12.0), "low": (42.0, 55.0, (), 12.0), "near": (45.0, 50.0, (), 12.0)}


def series(seed, out_c, n):
    rng = np.random.default_rng(seed)
    hours = np.arange(n) * DT
    base = 1.2 + 0.7 * np.sin((hours - 9.0) * np.pi / 12.0) + 0.6 * np.exp(-((hours % 24 - 17.5) / 1.5) ** 2)
    price = np.repeat(np.maximum(base[::4] * rng.uniform(0.5, 1.6, len(base[::4])), 0.05), 4)[:n]
    return price, out_c + 2.5 * np.sin((hours - 9.0) * np.pi / 12.0)


def draws(seed, days, day_kwh):
    """A day's use in lumps: three morning showers, dishes, two evening showers; kW a step."""
    rng = np.random.default_rng(100 + seed)
    out = np.zeros(days * 96)
    for d in range(days):
        for hour, share in ((6.25, .15), (6.75, .15), (7.25, .15), (12.0, .05), (18.5, .1), (20.0, .2), (21.0, .2)):
            out[d * 96 + int((hour + rng.uniform(-.3, .3)) * 4)] += share * day_kwh * rng.uniform(.7, 1.3) / DT
    return out


def house(windows, out_c):
    made = g.make(**g.SCENARIOS["valve_storage"])
    p = replace(made["optimizer"].model.params, dhw_enabled=True, two_zone_enabled=False, heat_loss_coefficient=0.1, max_electrical_power=3.0,
                min_electrical_power=0.6, dhw_tank_volume=200.0, dhw_setpoint=55.0, dhw_min_temp=45.0, dhw_cooling_rate=0.3,
                **(dict(dhw_schedule_enabled=True, dhw_windows=((6.0, 9.0), (17.0, 23.0))) if windows else {}))
    st = replace(made["state"], room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=52.0,
                 buffer_tank_temperature=35.0, outdoor_temperature=out_c, solar_radiation=0.0, dhw_hours_since_legionella=24.0)
    return p, made["optimizer"].config, st


def record_after(arm, rec, tank, short, pump):
    """The arms the design refuses, and the prototype's own; None: the source is trusted."""
    if arm.startswith("above@"):
        return hs.fall_after(rec, tank, short, pump)
    if "@" in arm:  # latch@6: the prototype's rule with another rise, K
        hs.SEEN_RISE_K = float(arm.split("@")[1])
        return hs.fall_after(rec, tank, short, pump)
    if arm == "window":
        return hs.fall_after(rec, tank, short, pump)
    if arm == "latch":
        return hs.fall_after(rec, tank, short, pump)
    if arm == "none":
        return tank if short else None
    if short or (rec is not None and pump):
        return tank
    return None if arm == "finish" or rec is None or tank - rec >= 3.0 else min(rec, tank)


def life(arm, source, seed, hours, windows, out_c, every, note=1, lag=0.0):
    dip = None
    p, cfg, st = house(windows, out_c)
    price, outdoor = series(seed, out_c, hours * 4 + 96)
    on_c, off_c, gaps, source_kw = SOURCES[source]
    plant, c = ThermalModel(p), p.dhw_store.capacity_kwh_per_c
    use = draws(seed, hours // 24 + 2, p.dhw_draw_power * 24.0)
    firing, pump, lowest, held, age, plan, charged, now_held = False, False, None, None, 0, None, False, False
    log, solves, cpu = [], 0, 0.0
    for k in range(hours * 4):
        tank = round(st.dhw_temperature * 2) / 2
        charged = charged or pump
        in_use = (not windows) or 6.0 <= (k / 4) % 24 < 9.0 or 17.0 <= (k / 4) % 24 < 23.0
        if arm in ("dip",) and k % note in (0,):
            short = store_short_of_tap(p, tank)
            dip = tank if short and lowest is None and dip is None and not store_short_of_tap(p, tank + 3.0) else None
            lowest, charged = hs.fall_after(lowest, tank, short and dip is None, charged), False
            now_held = lowest is None
        elif arm != "always" and k % note == 0:
            lowest, charged = record_after(arm, lowest, tank, store_short_of_tap(p, tank - (float(arm.split("@")[1]) if arm.startswith("above@") else 0.0)) and (in_use or arm != "window"), charged), False
            now_held = lowest is None
        if plan is None or now_held != held or age >= every:
            q = replace(p, **{**hs.HELD_TANK, **({} if dip is None else dict(dhw_min_temp=dip, dhw_idle_min_temp=dip))}) if now_held else p
            opt = HeatPumpOptimizer(ThermalModel(q), cfg)
            t = time.process_time()
            plan = opt.optimize(inputs=solve_inputs(initial_state=replace(st, dhw_charge_under_way=pump), prices=price[k:k + 96], outdoor_temps=outdoor[k:k + 96],
                                                    start_time=START + timedelta(minutes=15 * k), space_blocked=True))  # heating off: the hot water alone
            cpu, solves, held, age = cpu + time.process_time() - t, solves + 1, now_held, 0
        sp, dw = float(plan.power_schedule[age]), float(plan.dhw_power_schedule[age])
        hour = (k / 4) % 24
        end = []
        w = plant.simulate_trajectory_with_dhw(st, np.array([sp]), np.array([dw]), WeatherSeries(outdoor_temps=outdoor[k:k + 1]),
                                               step_hours=np.array([hour]), dt_hours=DT, dhw_draw_rates=use[k:k + 1], end_state=end)
        temp, fuel = float(w.dhw[-1]), 0.0
        alive = not any(a * 4 <= k < b * 4 for a, b in gaps)
        was = firing
        firing = alive and (firing or temp <= on_c)
        if firing:
            fuel = min(source_kw * DT * (1.0 if was else 1.0 - lag / 15.0), c * max(0.0, off_c - temp))
            temp += fuel / c
            firing = temp < off_c - 0.05
        st = replace(st, room_temperature=float(w.room[-1]), slab_temperature=float(w.slab[-1]), buffer_tank_temperature=float(w.buffer[-1]),
                     upper_floor_temperature=float(w.upper[-1]), lower_floor_temperature=float(w.lower[-1]), dhw_temperature=temp,
                     outdoor_temperature=float(outdoor[k + 1]), dhw_hours_since_legionella=(st.dhw_hours_since_legionella or 0.0) + DT)
        inside = (not windows) or 6.0 <= hour < 9.0 or 17.0 <= hour < 23.0
        log.append((dw * DT, dw * DT * price[k], dw > 0 and not pump, max(0.0, 45.0 - temp) * DT * inside, temp, fuel, held, tank))
        pump, age = dw > 0, age + 1
    a = np.array(log, dtype=float)
    if os.environ.get("TRACE"):
        for k in range(0, len(a), 2):
            print(f"  h{k/4:5.1f} tank {a[k,7]:5.1f} held {int(a[k,6])} pump {a[k:k+2,0].sum():.2f} kWh source {a[k:k+2,5].sum():.2f} use {use[k:k+2].sum()*DT:.2f}")
    d = 24.0 / hours
    return dict(kwh=a[:, 0].sum() * d, sek=a[:, 1].sum() * d, starts=a[:, 2].sum() * d, short=a[:, 3].sum() * d, low=a[:, 4].min(), fuel=a[:, 5].sum() * d, held=a[:, 6].mean(),
                solves=solves, cpu=cpu)


def main():
    a = argparse.ArgumentParser(); a.add_argument("--arms", default="always,none,finish,rise,latch"); a.add_argument("--sources", default="ok,weak,out,back,low")
    a.add_argument("--hours", type=int, default=48); a.add_argument("--seeds", type=int, default=1); a.add_argument("--windows", default="day,set")
    a.add_argument("--out", type=float, default=8.0); a.add_argument("--every", type=int, default=2); a.add_argument("--note", type=int, default=1, help="steps between two readings of the record")
    a.add_argument("--lag", type=float, default=0.0); a = a.parse_args()
    for win in a.windows.split(","):
        for src in a.sources.split(","):
            for arm in a.arms.split(","):
                rows = [life(arm, src, s, a.hours, win == "set", a.out, a.every, a.note, a.lag) for s in range(a.seeds)]
                print(f"{win:4s} {src:5s} {arm:7s} " + " ".join(f"{k}={np.mean([r[k] for r in rows]) if k != 'low' else min(r[k] for r in rows):.2f}" for k in rows[0]), flush=True)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Hot water missed and money paid, arm against arm, over kinds of house.

Command: PYTHONPATH=tests/hastub python3 spike/bench.py --arms base,walk,back,prog --set own|stores|cold [--probe]
Metric: miss = K*h of the plan's own tank under what the plan owes (requirement), walked by
ThermalModel.simulate_trajectory_with_dhw; tap42 = K*h of tap water under 42 C; cold = K*h of rooms under 20.5 C.
Null control: --arms base,base gives 0 everywhere.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
import argparse, itertools, sys, time, traceback
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
sys.path[:0] = [".", "tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import tests.golden as g
from profiles import DT, solve_inputs
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries
import arms2 as arms

STORES = {
    "separate": {},
    "layered": dict(one_store=True, dhw_effectiveness=0.85, dhw_charge_below=0.0, combi_read_lower_probe=True),
    "tank_in_tank": dict(one_store=True, dhw_effectiveness=0.85, dhw_charge_below=0.0, combi_read_lower_probe=False),
    "uniform": dict(one_store=True, dhw_effectiveness=0.85, dhw_charge_below=0.7, combi_read_lower_probe=False),
}


def houses(which):
    out = []
    if which == "own":  # 68 houses with a tank of their own, three price seeds each
        for two, volume, loss, pmax, outlet in itertools.product((False, True), (150.0, 250.0), (0.12, 0.22), (2.0, 4.0), (None, 55.0)):
            for out_c in (-12.0, 4.0):
                out.append(("separate", two, volume, loss, pmax, outlet, out_c))
        out += [("separate", two, 200.0, 0.15, 3.0, None, 18.0) for two in (False, True)]
        out += [("separate", two, 300.0, 0.15, 3.0, 60.0, -2.0) for two in (False, True)]
    elif which == "stores":
        for store, two, loss, outlet, out_c in itertools.product(
                ("layered", "tank_in_tank", "uniform"), (False, True), (0.15,), (None, 45.0, 55.0), (-12.0, 0.0, 12.0)):
            out.append((store, two, 250.0, loss, 3.0, outlet, out_c))
    elif which == "derate_mixed":
        out = [h for h in houses("derate") if h[0] == "uniform"]
    elif which == "derate":  # a pump that loses efficiency near full power: both legs of a step share its level
        out = [(s, two, 250.0, loss, 3.0, None, o, 0.3) for s, two, loss, o in itertools.product(("separate", "layered", "uniform"), (False, True), (0.1, 0.18), (-8.0, 4.0))]
    else:
        for store, two, loss, pmax in itertools.product(tuple(STORES), (False, True), (0.15, 0.25), (2.5, 4.0)):
            out.append((store, two, 250.0, loss, pmax, None, -12.0))
    return out


def series(seed, out_c, n):
    rng = np.random.default_rng(seed)
    hours = np.arange(n) * DT
    base = 1.2 + 0.7 * np.sin((hours - 9.0) * np.pi / 12.0) + 0.6 * np.exp(-((hours % 24 - 17.5) / 1.5) ** 2)
    price = np.repeat(np.maximum(base[::4] * rng.uniform(0.5, 1.6, len(base[::4])), 0.05), 4)[:n]
    return price, out_c + 2.5 * np.sin((hours - 9.0) * np.pi / 12.0)


def build(house, seed, n=96):
    store, two, volume, loss, pmax, outlet, out_c, *derate = house
    made = g.make(**g.SCENARIOS["valve_storage"])
    opt0, state = made["optimizer"], made["state"]
    over = dict(
        dhw_enabled=True, mixing_valve_mode="manual", two_zone_enabled=two, dhw_tank_volume=volume, buffer_tank_volume=250.0,
        heat_loss_coefficient=loss, upper_floor_heat_loss=loss / 2, lower_floor_heat_loss=loss / 2, max_electrical_power=pmax,
        min_electrical_power=0.6, pump_max_outlet_c=outlet, buffer_max_temp=60.0, cop_flow_carnot=True, charge_offset_dhw_k=5.0,
        dhw_cooling_rate=0.15, buffer_cooling_rate=0.1, dhw_setpoint=50.0, dhw_min_temp=42.0, **({"cop_partload_derate": derate[0]} if derate else {}), **STORES[store])
    p = replace(opt0.model.params, **over)
    opt = HeatPumpOptimizer(ThermalModel(p), opt0.config)
    price, outdoor = series(seed, out_c, n)
    st = replace(state, room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=50.0,
                 buffer_tank_temperature=38.0, outdoor_temperature=float(outdoor[0]), solar_radiation=0.0, dhw_hours_since_legionella=float(os.environ.get("HYG", 24.0)))
    return opt, st, price, outdoor


def measure(opt, st, price, outdoor, r):
    p, space = opt.model.params, np.asarray(r.power_schedule, float)
    dhw = np.asarray(r.dhw_power_schedule, float)
    dhw = dhw if dhw.size == space.size else np.zeros_like(space)
    start = START.hour + START.minute / 60.0
    hours = (start + np.arange(space.size) * DT) % 24
    w = opt.model.simulate_trajectory_with_dhw(st, space, dhw, WeatherSeries(outdoor_temps=outdoor), step_hours=hours, dt_hours=DT)
    tank = np.asarray(w.dhw)[1:]
    need = np.asarray(opt._dhw_requirement, float)
    tap = p.dhw_store.tap_temp_for_store(tank) if not np.isscalar(tank) else tank
    rooms = np.minimum(w.upper, w.lower)[1:] if p.two_zone_enabled else np.asarray(w.room)[1:]
    return dict(miss=float(np.maximum(need - tank - 0.05, 0).sum() * DT), tap42=float(np.maximum(42.0 - tap, 0).sum() * DT),
                cold=float(np.maximum(20.5 - rooms, 0).sum() * DT), sek=float(np.sum(price * (space + dhw)) * DT),
                dhw_sek=float(np.sum(price * dhw) * DT), dhw_kwh=float(dhw.sum() * DT), space_kwh=float(space.sum() * DT), tank_end=float(tank[-1]),
                full=float(np.mean(space + dhw > 0.98 * p.max_electrical_power)))


START = g.make(**g.SCENARIOS["valve_storage"]).get("start") or __import__("datetime").datetime(2026, 1, 15, 0, 0)


def one(job):
    arm, house, seed = job
    try:
        opt, st, price, outdoor = build(house, seed)
        arms._SOLVE["now"] = (st.dhw_temperature, (START.hour + START.minute / 60 + np.arange(len(price)) * DT) % 24, DT)
        t = time.process_time()
        with arms.ARMS[arm]():
            r = opt.optimize(inputs=solve_inputs(initial_state=st, prices=price, outdoor_temps=outdoor, start_time=START))
        m = measure(opt, st, price, outdoor, r)
        return arm, house, seed, dict(m, cpu=time.process_time() - t, status=r.status)
    except Exception:
        return arm, house, seed, dict(error=traceback.format_exc()[-900:])


def main():
    a = argparse.ArgumentParser(); a.add_argument("--arms", default="base"); a.add_argument("--set", default="cold")
    a.add_argument("--seeds", type=int, default=3); a.add_argument("--probe", action="store_true"); a.add_argument("--rows", action="store_true")
    a = a.parse_args(); names = a.arms.split(",")
    hs = houses(a.set)
    if a.probe:
        hs, a.seeds = hs[:2], 1
    jobs = [(n, h, s) for h in hs for s in range(a.seeds) for n in dict.fromkeys(names)]
    t = time.time()
    with ProcessPoolExecutor(4) as ex:
        got = {(x[0], x[1], x[2]): x[3] for x in ex.map(one, jobs, chunksize=2)}
    bad = {k: v for k, v in got.items() if "error" in v}
    for k, v in list(bad.items())[:2]:
        print("ERROR", k, v["error"])
    print(f"RESULT houses={len(hs)} seeds={a.seeds} errors={len(bad)} wall_s={time.time() - t:.0f}")
    keys = ("miss", "tap42", "cold", "sek", "dhw_sek", "dhw_kwh", "space_kwh", "full", "cpu")
    for n in dict.fromkeys(names):
        for label in dict.fromkeys((h[0], h[1]) for h in hs):
            v = [m for (x, h, s), m in got.items() if x == n and (h[0], h[1]) == label and "error" not in m]
            if v:
                print(f"{n:8s} {label[0]:12s} {'two' if label[1] else 'one'} n={len(v):3d} " + " ".join(f"{k}={np.mean([m[k] for m in v]):.3f}" for k in keys))
    if bad:
        print(f"RESULT VOID: {len(bad)} plans raised, no comparison"); sys.exit(1)
    for n in names[1:]:
        worse = [(round(got[n, h, s]["miss"] - got[names[0], h, s]["miss"], 3), h, s) for h in hs for s in range(a.seeds)
                 if "miss" in got[n, h, s] and "miss" in got[names[0], h, s] and got[n, h, s]["miss"] > got[names[0], h, s]["miss"] + 0.02]
        d = [{k: got[n, h, s][k] - got[names[0], h, s][k] for k in keys} for h in hs for s in range(a.seeds) if "miss" in got[n, h, s] and "miss" in got[names[0], h, s]]
        print(f"DELTA {n}: " + " ".join(f"{k}={np.mean([x[k] for x in d]):+.3f}" for k in keys) + f" base_miss={np.mean([m['miss'] for (x, *_), m in got.items() if x == names[0] and 'miss' in m]):.3f}")
        better = sum("miss" in got[n, h, s] and "miss" in got[names[0], h, s] and got[n, h, s]["miss"] < got[names[0], h, s]["miss"] - 0.02 for h in hs for s in range(a.seeds))
        print(f"RESULT {n} against {names[0]}: misses_more={len(worse)} misses_less={better} worst={sorted(worse, key=str, reverse=True)[:0] or sorted(worse, key=lambda x: -x[0])[:5]}")
    if a.rows:
        for k, v in got.items():
            print(k, {a: round(b, 3) if isinstance(b, float) else b for a, b in v.items()})


if __name__ == "__main__":
    main()

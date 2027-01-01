#!/usr/bin/env python3
"""Hot water by 19:00: what the plan then does, over kinds of house.

Command: PYTHONPATH=tests/hastub python3 spike/wish.py [--arm rowsw] [--jobs 2] [--quick] PART
Parts: plans (one solve each, the wish against none), shower (the hour after it, solved again every quarter), late (pressed 15 min before).
Metric: tap = degC at the tap when the wish falls due, sek = the day's bill, cold = K*h of rooms under 20.5 C.
Null control: no wish gives the unpatched tree's plan bit for bit (--part null, run in both trees).
"""
import argparse, hashlib, itertools, os, sys, time, traceback
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import timedelta
sys.path[:0] = [".", "tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import bench2 as b
import arms2 as arms
from profiles import DT, solve_inputs
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries
from heatpump_optimizer import dhw_schedule
from heatpump_optimizer.dhw_schedule import parse_windows

BY = (19 - b.START.hour) % 24
TAP_MIN, SET = 42.0, 50.0


def houses(quick=False):
    out = {}
    for store, two in itertools.product(b.STORES, (False, True)):
        out[f"{store}/{'two' if two else 'one'}"] = ((store, two, 250.0, 0.18, 3.0, None, -8.0), {})
    sep = ("separate", False, 250.0, 0.18, 3.0, None, -8.0)
    uni = ("uniform", True, 250.0, 0.18, 3.0, 45.0, -8.0)
    out.update({
        "separate/mild": (sep[:6] + (8.0,), {}), "uniform/limit45": (uni, {}), "layered/limit45": (("layered",) + uni[1:], {}),
        "separate/small150": (("separate", False, 150.0) + sep[3:], {}), "separate/weak2kW": (sep[:4] + (2.0, None, -8.0), {}),
        "separate/derate": (sep + (0.3,), {}), "separate/start_rule": (sep, {"state": dict(dhw_start_hysteresis_k=10.0)}),
        "separate/windows17-22": (sep, {"windows": "06:00-08:30, 17:00-22:00"}), "separate/always": (sep, {"schedule": False}),
        "separate/learned": (sep, {"windows": ""}), "separate/on-off": (sep, {"params": dict(min_electrical_power=3.0)}),
        "separate/novalve": (sep, {"params": dict(mixing_valve_mode="none", buffer_tank_volume=0.0)}),
        "separate/away": (sep, {"params": dict(dhw_min_temp=20.0, dhw_idle_min_temp=20.0, dhw_daily_consumption=0.0)}),
    })
    return dict(list(out.items())[::4]) if quick else out


def make(name, seed, wish, n=96):
    house, extra = houses()[name]
    opt, st, price, outdoor = b.build(house, seed, n)
    windows = extra.get("windows", "06:00-08:30")
    over = dict(dhw_schedule_enabled=extra.get("schedule", True), dhw_windows=parse_windows(windows), dhw_weekly_windows=None,
                **{"dhw_idle_min_temp": 30.0, **extra.get("params", {})})
    if wish is not None and "window" in wish:
        over["dhw_windows"] = parse_windows(windows + ", " + wish["window"])
    if wish is not None and "tap" in wish:
        by = b.START + timedelta(hours=wish.get("by", BY))
        over["dhw_wish"] = dhw_schedule.HotWaterBy(by, by + timedelta(hours=wish["use"]), wish["tap"])
    opt = HeatPumpOptimizer(ThermalModel(replace(opt.model.params, **over)), opt.config)
    return opt, replace(st, **extra.get("state", {})), price, outdoor


def solve(arm, opt, st, price, outdoor, start):
    arms._SOLVE["now"] = (st.dhw_temperature, (start.hour + start.minute / 60 + np.arange(len(price)) * DT) % 24, DT)
    with arms.ARMS[arm]():
        return opt.optimize(inputs=solve_inputs(initial_state=st, prices=price, outdoor_temps=outdoor, start_time=start))


def walk(opt, st, r, outdoor, start):
    space, dhw = np.asarray(r.power_schedule, float), np.asarray(r.dhw_power_schedule, float)
    hours = (start.hour + start.minute / 60 + np.arange(space.size) * DT) % 24
    return space, dhw, opt.model.simulate_trajectory_with_dhw(st, space, dhw, WeatherSeries(outdoor_temps=outdoor), step_hours=hours, dt_hours=DT)


WISHES = {"none": None, "45/15min": dict(tap=45.0, use=0.25), "45/1h": dict(tap=45.0, use=1.0), "50/1h": dict(tap=SET, use=1.0),
          "window": dict(window="19:00-20:00")}


def plans(job):
    arm, name, seed, label = job
    opt, st, price, outdoor = make(name, seed, WISHES[label])
    r = solve(arm, opt, st, price, outdoor, b.START)
    space, dhw, w = walk(opt, st, r, outdoor, b.START)
    p, k = opt.model.params, int(BY / DT)
    tank = np.asarray(w.dhw, float)
    rooms = np.minimum(w.upper, w.lower)[1:] if p.two_zone_enabled else np.asarray(w.room)[1:]
    need = np.asarray(opt._dhw_requirement, float)
    return dict(tap=float(p.dhw_store.tap_temp_for_store(tank[k])), sek=float(np.sum(price * (space + dhw)) * DT), cold=float(np.maximum(20.5 - rooms, 0).sum() * DT),
                miss=float(np.maximum(need - tank[1:] - 0.05, 0).sum() * DT), end=float(tank[-1]),
                dig=hashlib.sha256(np.concatenate([space, dhw]).tobytes()).hexdigest()[:12])


def hour(job):
    """From just before the wish falls due, solved each quarter for six quarters; the shower is real, the plan does not know it."""
    arm, name, seed, label, late = job
    rule, tap, use = label
    opt, st, price, outdoor = make(name, seed, None, n=96 * 2)
    c = opt.model.params.dhw_store.capacity_kwh_per_c
    lead = 1 if late else 0
    i0 = int(BY / DT) - lead
    st = replace(st, dhw_temperature=opt.model.params.dhw_store.store_temp_for_tap(32.0 if late else tap))
    paid, tank, lowest, reached = 0.0, [st.dhw_temperature], 99.0, None
    asked = True
    for q in range(8):
        i = i0 + q
        now = b.START + timedelta(hours=i * DT)
        store = opt.model.params.dhw_store
        by = BY - i * DT
        if rule == "until_hot" and by <= 1e-9 and store.tap_temp_for_store(st.dhw_temperature) >= tap - 0.05:
            asked = False
        end = b.START + timedelta(hours=BY + use)
        wish = dhw_schedule.HotWaterBy(b.START + timedelta(hours=BY), end, tap) if asked and now < end else None
        o = HeatPumpOptimizer(ThermalModel(replace(opt.model.params, dhw_wish=wish)), opt.config)
        r = solve(arm, o, st, price[i:i + 96], outdoor[i:i + 96], now)
        space, dhw, w = walk(o, st, r, outdoor[i:i + 96], now)
        paid += float(price[i] * dhw[0] * DT)
        nxt = float(np.asarray(w.dhw)[1])
        # two showers in turn: 1.3 kWh each, the first at once, the second 30 min later
        nxt -= {lead: 1.3, lead + 2: 1.3}.get(q, 0.0) / c
        st = replace(st, dhw_temperature=nxt)
        tank.append(nxt)
        t = store.tap_temp_for_store(nxt)
        if reached is None and store.tap_temp_for_store(tank[-2]) >= tap - 0.05:
            reached = (q - lead) * 15
        if q in (lead, lead + 1, lead + 2):
            lowest = min(lowest, t)
    return dict(paid=paid, lowest=lowest, second=float(opt.model.params.dhw_store.tap_temp_for_store(tank[lead + 2])), end=float(tank[-1]),
                reached=999 if reached is None else reached)


RULES = [("none", 45.0, 0.0), ("fixed", 45.0, 0.25), ("fixed", 45.0, 1.0), ("until_hot", 45.0, 1.0)]


def guard(job):
    f, args = job
    try:
        return args, {"plans": plans, "hour": hour}[f](args)
    except Exception:
        return args, dict(error=traceback.format_exc()[-700:])


def main():
    a = argparse.ArgumentParser(); a.add_argument("part"); a.add_argument("--arm", default="rowsw"); a.add_argument("--jobs", type=int, default=2)
    a.add_argument("--quick", action="store_true"); a.add_argument("--only", default=""); a.add_argument("--seeds", type=int, default=1); a = a.parse_args()
    hs = [h for h in houses(a.quick) if not a.only or h in a.only.split(",")]
    if a.part == "null":
        jobs = [("plans", (a.arm, h, s, "none")) for h in hs for s in range(a.seeds)]
    elif a.part == "plans":
        jobs = [("plans", (a.arm, h, s, w)) for h in hs for s in range(a.seeds) for w in WISHES]
    else:
        pick = [h for h in hs if h in ("separate/one", "layered/two", "uniform/two", "separate/small150", "separate/weak2kW")]
        jobs = [("hour", (a.arm, h, s, r, a.part == "late")) for h in pick for s in range(a.seeds) for r in RULES]
    t = time.time()
    with ProcessPoolExecutor(a.jobs) as ex:
        for args, m in ex.map(guard, jobs):
            print(*args[1:], {k: round(v, 3) if isinstance(v, float) else v for k, v in m.items()}, flush=True)
    print(f"DONE {a.part} jobs={len(jobs)} wall_s={time.time() - t:.0f}")


if __name__ == "__main__":
    main()

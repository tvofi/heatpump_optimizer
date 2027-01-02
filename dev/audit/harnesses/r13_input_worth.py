"""What each input is worth: a closed loop over the plan, one house, with and without the input.

The house is the package's own model with another heat loss, pump efficiency, hot-water draw and weather than the plan
believes. An input that is there gives the plan that state and what its learner would have learned; one that is not
leaves the program's own stand-in: the plan's trajectory, the forecast, the set figure.
Cost: electricity at its price + rooms at the plan's own comfort price + hot water under its minimum at the same
price per K h as a room's floor - heat left in the house. The first day is left out; a month.

    PYTHONPATH=tests/hastub:tests:custom_components python3 worth.py DAYS HOURS_BETWEEN_PLANS [HOUSE ...]
"""
import json
import os
import sys

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
from dataclasses import replace
from datetime import datetime, timedelta

import numpy as np
from profiles import DT, house, prices, solve_inputs, weather

from heatpump_optimizer import optimizer as O
from heatpump_optimizer.dhw_schedule import hour_in_windows, parse_windows
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries

START = datetime(2026, 1, 15)
ROOM, OUT, DHW, LOWER, BUFFER, SLAB, METER = "indoor outdoor dhw lower buffer floor_return power".split()
RATIO = "ratio"  # not an input: the surface that learns without a meter
STORE = {"buffer_tank_volume": 750.0, "mixing_valve_mode": "manual", "mixing_valve_target": 21.0, "buffer_tank_max_temp": 65.0}
HOUSES = {  # kwargs of house(), overrides, weather
    "radiators": (dict(dhw=False), {"lower_floor_emitter": "radiators"}, "winter_cold"),
    "one_zone_dhw": (dict(), {}, "winter_cold"),
    "mild": (dict(), {}, "winter_mild"),
    "two_zone": (dict(two_zone=True), {"two_zone_mode": "on"}, "winter_mild"),
    "store": (dict(two_zone=True), {"two_zone_mode": "on", **STORE}, "winter_mild"),
    "store_one": (dict(), dict(STORE), "winter_mild"),
}
TRUTHS = {  # heat loss, efficiency, draw, outdoor minus forecast (K), lower floor loss
    "lossy": (1.2, 0.9, 1.3, -2.0, 1.25), "half": (1.1, 0.95, 1.15, -1.0, 1.125),
    "tight": (0.8, 1.1, 0.7, 2.0, 0.8),
    "mixed": (1.2, 1.1, 0.7, 2.0, 0.8), "crossed": (0.8, 0.9, 1.3, -2.0, 1.25),
}


def params_of(cfg, dhw, loss=1.0, cop=1.0, draw=1.0, lower=1.0):
    p = ThermalParameters.from_config({**cfg, "dhw_daily_consumption": cfg["dhw_daily_consumption"] * draw})
    p.dhw_enabled = dhw
    return replace(p, house_heat_loss_scale=loss, cop_scale=cop, lower_floor_heat_loss=p.lower_floor_heat_loss * lower)


def advance(model, state, sp, dh, w, now, dhw):
    hour = now.hour + now.minute / 60.0
    if not dhw:
        return model.simulate_step(state, sp, *(float(a[0]) for a in w), DT, hour_of_day=hour)
    t = model.simulate_trajectory_with_dhw(
        state, np.array([sp]), np.array([dh]),
        WeatherSeries(outdoor_temps=w[0], wind_speeds=w[1], precipitation=w[2], solar_radiation=w[3]),
        step_hours=np.array([hour]), dt_hours=DT)
    since = 0.0 if t[4][-1] >= model.params.dhw_legionella_temp - 1.0 else (state.dhw_hours_since_legionella or 0.0) + DT
    return replace(state, room_temperature=float(t[0][-1]), slab_temperature=float(t[1][-1]), upper_floor_temperature=float(t[2][-1]),
                   lower_floor_temperature=float(t[3][-1]), dhw_temperature=float(t[4][-1]), buffer_tank_temperature=float(t[5][-1]),
                   dhw_hours_since_legionella=since)


def run(name, truth, have, days=4, replan_h=2.0):
    kw, over, wx = HOUSES[name]
    cfg = {**house(**kw), **over}
    dhw, two = kw.get("dhw", True), kw.get("two_zone", False)
    loss, cop, draw, bias, lower = TRUTHS[truth]
    plant = ThermalModel(params_of(cfg, dhw, loss, cop, draw, lower if two else 1.0))
    # Without a meter a pump that cannot duty-cycle learns no heat loss (thermal_model.learner_unmetered); one that
    # can learns the loss against the power it was told, so loss and efficiency as one figure: RATIO.
    knows = ROOM in have and (METER in have or RATIO in have)
    mind = ThermalModel(params_of(cfg, dhw, (loss if METER in have else loss / cop) if knows else 1.0, cop if METER in have else 1.0,
                                  draw if DHW in have else 1.0, lower if two and LOWER in have else 1.0))
    oc = OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=20.0, max_temp=23.0)
    opt, n, every, hz = HeatPumpOptimizer(mind, oc), int(days * 24 / DT), int(replan_h / DT), int(24 / DT)
    span = n + hz + 4

    def tile(a):
        return np.tile(np.asarray(a, float), span // len(a) + 1)[:span]

    price = tile(prices("winter_typical", START))
    fore, wind, rain, sun = (tile(a) for a in weather(wx, START))
    real = fore + bias
    s0 = dict(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=float(real[0]), upper_floor_temperature=21.0,
              lower_floor_temperature=21.0, dhw_temperature=52.0, dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0)
    true, told = ThermalState(**s0), ThermalState(**s0)
    rows, plan = [], None
    for i in range(n):
        now = START + timedelta(hours=i * DT)
        if i % every == 0:
            see = {}
            if ROOM in have:
                see.update(room_temperature=true.room_temperature, upper_floor_temperature=true.upper_floor_temperature)
            if two:
                see["lower_floor_temperature"] = (true.lower_floor_temperature if LOWER in have
                                                  else see.get("upper_floor_temperature", told.upper_floor_temperature))
            if SLAB in have:
                see.update(slab_temperature=true.slab_temperature)
            if DHW in have:
                see.update(dhw_temperature=true.dhw_temperature, dhw_hours_since_legionella=true.dhw_hours_since_legionella)
            if BUFFER in have:
                see.update(buffer_tank_temperature=true.buffer_tank_temperature)
            seen = fore[i:i + hz] + (bias * np.exp(-np.arange(hz) * DT / 6.0) if OUT in have else 0.0)
            told = replace(told, outdoor_temperature=float(seen[0]), **see)
            plan = opt.optimize(inputs=solve_inputs(
                initial_state=told, prices=price[i:i + hz], outdoor_temps=seen, wind_speeds=wind[i:i + hz],
                precipitation=rain[i:i + hz], solar_radiation=sun[i:i + hz], start_time=now))
        k = i % every
        sp = float(plan.power_schedule[k])
        dh = float(plan.dhw_power_schedule[k]) if plan.dhw_power_schedule else 0.0
        sky = [a[i:i + 1] for a in (wind, rain, sun)]
        true = advance(plant, replace(true, outdoor_temperature=float(real[i])), sp, dh, [real[i:i + 1], *sky], now, dhw)
        told = advance(mind, told, sp, dh, [fore[i:i + 1], *sky], now, dhw)
        rows.append((sp + dh, true.room_temperature, true.upper_floor_temperature, true.lower_floor_temperature,
                     true.dhw_temperature, true.slab_temperature, true.buffer_tank_temperature, now.hour + now.minute / 60.0))
    d0 = int(24 / DT)
    b = np.array(rows)[d0:]
    m, hrs = len(b), b[:, 7]
    bounds = np.array([oc.get_temp_bounds(h)[:2] for h in hrs])
    wanted = np.array([oc.get_comfort_temp(h) for h in hrs])
    track = [np.concatenate([[b[0, c]], b[:, c]]) for c in (1, 2, 3)]
    opt.model = plant
    pen, pull = opt._comfort_terms(*track, wanted, bounds[:, 0], bounds[:, 1], np.full(m, 0.5))
    elec = float(np.sum(b[:, 0] * DT * price[d0:n]))
    wins = parse_windows(cfg["dhw_windows"])
    short = sum(max(0.0, cfg["dhw_min_temperature"] - t) * DT for t, h in zip(b[:, 4], hrs) if dhw and hour_in_windows(h, wins))
    water = short * oc.comfort_weight * O._COMFORT_FLOOR_L1
    p = plant.params

    def heat(r):
        rooms = p.upper_floor_thermal_mass * r[2] + p.lower_floor_thermal_mass * r[3] if two else p.room_thermal_mass * r[1]
        return rooms + p.slab_thermal_mass * r[5] + 1.163e-3 * (p.dhw_tank_volume * r[4] * dhw + p.buffer_tank_volume * r[6])

    left = (heat(b[-1]) - heat(b[0])) / 3.0 * float(np.mean(price[:96]))
    per = 30.0 / (days - 1)
    air = np.minimum(b[:, 2], b[:, 3]) if two else b[:, 1]
    return dict(sek=round((elec + pen + pull + water - left) * per, 1), elec=round(elec * per, 1),
                rooms=round((pen + pull) * per, 1), water=round(water * per, 1), left=round(left * per, 1),
                kwh=round(float(b[:, 0].sum()) * DT * per), low=round(float(air.min()), 2),
                mean=round(float(air.mean()), 2), tank=round(float(b[:, 4].min()), 1))


def sets_of(name):
    kw, over, _ = HOUSES[name]
    rest = [OUT, METER] + [DHW] * kw.get("dhw", True) + [LOWER] * kw.get("two_zone", False)
    rest += [SLAB] * (name != "radiators") + [BUFFER] * ("mixing_valve_mode" in over)
    every = (ROOM, *rest)
    first = {"all": every} | {f"-{k}": tuple(x for x in every if x != k) for k in every}
    first["-power~"] = (*first["-power"], RATIO)
    return first, {"room": (ROOM,)} | {f"room+{k}": (ROOM, k) for k in rest}


def job(j):
    name, truth, label, have, days, replan = j
    return dict(house=name, truth=truth, have=label, **run(name, truth, have, days, replan))


def main():
    """Every house and truth, two at a time; the second table (one input on top of the indoor one) last."""
    from multiprocessing import Pool
    days, replan, jobs = float(sys.argv[1]), float(sys.argv[2]), []
    for part in (0, 1):
        for truth in ("lossy", "tight"):
            for name in sys.argv[3:] or ("one_zone_dhw", "two_zone", "store", "radiators", "mild", "store_one"):
                jobs += [(name, truth, label, have, days, replan) for label, have in sets_of(name)[part].items()]
    with Pool(2) as pool:
        for out in pool.imap(job, jobs):
            print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()

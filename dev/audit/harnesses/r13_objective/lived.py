#!/usr/bin/env python3
"""R13-SEAM-OBJECTIVE: a house lived through at the interval a home plans at, beside its own null control.

  DOB=arm,arm PYTHONPATH=tests/hastub:tests:custom_components python3 lived.py --out F.jsonl --label SET [--mode lived|plan] [--hours 24] \
      [--step 15] [--every 30] [--jobs 4] [--list H1,H2] [--days cold,tariff] [--nudges 0,1,2] [--day-temp 21]

lived: planned again every --every minutes for --hours, the plan's own model is the house. plan: one plan.
nudge k: the house starts k x 0.005 K warmer. No home can measure that, so the spread of one tree over its nudges is what this
loop cannot tell apart: the null control every difference between two trees is read against.
The tariff bills each day's highest hour at 25 per kW over the month's 3 kW; `peak_today` follows the hours lived, as the tracker does.
Row: paid (electricity, gas, peak), settled (less the heat in store at the end, at COP 3 and the mean price), K h under the floor,
K h over the ceiling, K h hot water under its minimum in its windows, the first plan's score, its hash, mean room by day, CPU seconds.
"""
import argparse, hashlib, itertools, json, os, sys, time
for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from datetime import datetime, timedelta

START = datetime(2026, 1, 15)
TARIFF = {"peak_price_per_kw": 25.0, "peak_threshold_kw": 3.0, "baseline_load_kw": 1.0}
DAYS = {
    "cold": ("winter_typical", "winter_cold", {}), "tariff": ("winter_typical", "winter_cold", TARIFF),
    "mild": ("winter_moderate", "winter_mild", {}), "spring": ("shoulder", "shoulder", {}), "flat": ("flat", "winter_cold", {}),
    "starts": ("winter_moderate", "winter_mild", {"cycling_cost": 1.5}), "coldstarts": ("winter_typical", "winter_cold", {"cycling_cost": 1.5}),
    "moderate": ("winter_moderate", "winter_cold", {}), "negative": ("summer_negative", "summer_cool", {}), "cold+5": ("winter_typical", "winter_cold", {}),
}
WOOD = {"wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0}
WRITE = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve_write"}


def houses():
    tanks = {"no tank": {"buffer_tank_volume": 0.0}, "35 l": {"buffer_tank_volume": 35.0}, "500 l": {"buffer_tank_volume": 500.0},
             "500 l valve": {"buffer_tank_volume": 500.0, "mixing_valve_mode": "manual"}, "500 l set valve": {"buffer_tank_volume": 500.0, **WRITE}}
    out = {}
    for zones, (name, tank), dhw in itertools.product((False, True), tanks.items(), (False, True)):
        out[f"{2 if zones else 1}z {name}{' dhw' if dhw else ''}"] = {"two_zone": zones, "dhw": dhw, **tank}
    small = {"heat_pump_max_power": 2.5, "heat_pump_min_power": 0.5}
    for dhw in (False, True):
        t = " dhw" if dhw else ""
        out[f"1z small pump{t}"] = {"two_zone": False, "dhw": dhw, "buffer_tank_volume": 0.0, **small}
        out[f"2z small pump valve{t}"] = {"two_zone": True, "dhw": dhw, "buffer_tank_volume": 500.0, "mixing_valve_mode": "manual", **small}
        out[f"2z wood tank{t}"] = {"two_zone": True, "dhw": dhw, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual", **WOOD}
        out[f"2z gas{t}"] = {"two_zone": True, "dhw": dhw, "buffer_tank_volume": 500.0, "mixing_valve_mode": "manual", "gas": True}
        out[f"2z direct slab{t}"] = {"two_zone": True, "dhw": dhw, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual", "topology_layout": "valve_upper_direct_slab"}
        out[f"3 groups{t}"] = {"two_zone": False, "dhw": dhw, "buffer_tank_volume": 0.0, "groups": 3}
    out["2z combi dhw"] = {"two_zone": True, "dhw": True, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual", "combi_store": "layered"}
    out["1z combi dhw"] = {"two_zone": False, "dhw": True, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual", "combi_store": "uniform"}
    return out


def one(job):
    import logging
    logging.disable(logging.CRITICAL)
    name, day, nudge, a = job
    import numpy as np
    from heatpump_optimizer.dhw_schedule import hour_in_windows, parse_windows
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig, end_state
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
    from heatpump_optimizer.valve_store import SecondSource
    from heatpump_optimizer.zone_groups import ZoneGroupSpec
    from heatpump_optimizer.zone_physics import WalkTrail
    from profiles import house, prices, solve_inputs, weather
    price, sky, more = DAYS[day]
    options = dict(houses()[name])
    groups, gas = options.pop("groups", 0), options.pop("gas", False)
    options.update(dhw_enabled=options["dhw"], two_zone_mode="on" if options["two_zone"] else "off")
    options.update({"heat_pump_cop_partload_derate": float(os.environ["DERATE"])} if "DERATE" in os.environ else {})
    cfg = house(**options)
    p = ThermalParameters.from_config(cfg)
    p.dhw_enabled = options["dhw"]
    if groups:
        p = replace(p, zone_groups=tuple(ZoneGroupSpec(f"g{i}", f"g{i}", thermal_mass_kwh_per_k=2.0) for i in range(groups)))
    dt, n = a["step"] / 60.0, round(24 * 60 / a["step"])
    opt = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(
        horizon_hours=24, time_step_minutes=a["step"], target_temp=21.0, min_temp=19.0, max_temp=23.0,
        comfort_temp_day=a["day_temp"] + 0.01 * nudge * a["by_target"], **more))
    p, dhw = opt.model.params, opt.model.params.dhw_enabled

    def tile(v):
        return np.tile(np.asarray(v, dtype=float)[::a["step"] // 15], 6)

    def clock(i, j):
        return np.array([t.hour + t.minute / 60.0 for t in (START + timedelta(hours=k * dt) for k in range(i, j))])

    def src(k):
        return SecondSource(capacity_kw=np.full(k, 8.0), design_spread_k=5.0) if gas else None
    pr = tile(prices(price, START))
    out, wind, rain, sun = (tile(v) for v in weather(sky, START))
    out = out + 5.0 * (day == "cold+5")
    at = 21.0 + (0.0 if a["by_target"] else 0.005 * nudge)
    s = ThermalState(room_temperature=at, slab_temperature=at + 1.0, outdoor_temperature=float(out[0]), upper_floor_temperature=at, lower_floor_temperature=at,
                     dhw_temperature=50.0, buffer_tank_temperature=40.0, wood_tank_temperature=45.0 if p.wood_tank_configured else None)
    row = dict(label=a["label"], house=name, day=day, nudge=nudge, day_temp=a["day_temp"], el=0.0, gas=0.0, under=0.0, over=0.0, miss=0.0, cpu=0.0, solves=0, failed=0)
    wins = parse_windows(cfg["dhw_windows"])
    plan_only, per = a["mode"] == "plan", round(1 / dt)
    total, every = (n, n) if plan_only else (round(a["hours"] / dt), round(a["every"] / a["step"]))
    drawn, warm = [], []
    for k in range(0, total, every):
        w = slice(k, k + n)
        when = START + timedelta(hours=k * dt)
        if opt.config.peak_price_per_kw > 0:
            today = np.array(drawn[k // n * n:])
            hourly = today[: len(today) // per * per].reshape(-1, per).mean(axis=1) + 1.0
            opt.config.peak_today = (when.toordinal(), float(np.max(hourly, initial=0.0)))
        t0 = time.process_time()
        r = opt.optimize(inputs=solve_inputs(
            initial_state=s, prices=pr[w], outdoor_temps=out[w], wind_speeds=wind[w], precipitation=rain[w], solar_radiation=sun[w], start_time=when,
            second_source=src(n), source_cost=np.full(n, 1.1) if gas else None))
        row["cpu"] += time.process_time() - t0
        row["solves"] += 1
        row["failed"] += str(r.status).startswith("failed")
        sp = np.asarray(r.power_schedule, dtype=float)[:every]
        dw = np.asarray(r.dhw_power_schedule, dtype=float)[:every] if len(r.dhw_power_schedule) else np.zeros(every)
        if not k:
            both = np.r_[np.asarray(r.power_schedule, float), np.asarray(r.dhw_power_schedule, float)]
            row.update(score=r.objective_value, saving=r.savings_percentage, booked=r.predicted_cost, baseline=r.baseline_cost, deferred=r.deferred_energy_cost,
                       hash=hashlib.sha256(both.tobytes()).hexdigest()[:12], spent=r.work_spent)
        vt = np.asarray(r.valve_target_schedule, dtype=float)[:every] if len(r.valve_target_schedule) else None
        sky_w = WeatherSeries(outdoor_temps=out[k:k + every], wind_speeds=wind[k:k + every], precipitation=rain[k:k + every],
                              solar_radiation=sun[k:k + every], second_source=src(every))
        if p.nzone_active or plan_only:
            zones = list(r.zone_temps.values()) or ([r.upper_temp_trajectory, r.lower_temp_trajectory] if p.several_zones else [r.room_temp_trajectory])
            airs, tank = [np.asarray(z, float)[:every + 1] for z in zones], (np.asarray(r.dhw_temp_trajectory, float)[:every + 1] if dhw else None)
            if p.nzone_active and not plan_only:
                s = end_state(s, opt.model.simulate_trajectory_batch(s, sp[None], sky_w, dt_hours=dt, valve_targets=vt), sky_w)
                if dhw:
                    s = replace(s, dhw_temperature=float(tank[-1]))
            row["gas"] += sum(r.fuel_cost.values()) + (r.source_fuel_cost or 0.0) if plan_only else 0.0
        else:
            trail = WalkTrail()
            tr = opt.model.simulate_trajectory_with_dhw(s, sp, dw, sky_w, step_hours=clock(k, k + every), dt_hours=dt, valve_targets=vt, trail=trail)
            airs, tank, s = ([tr[2], tr[3]] if p.several_zones else [tr[0]]), tr[4], trail.states[-1]
            if tr[-1] is not None and gas:
                row["gas"] += float(np.sum(tr[-1])) * dt * 1.1
        row["el"] += float(np.sum((sp + dw) * pr[k:k + every]) * dt)
        drawn += list(sp + dw)
        hrs, whens = clock(k + 1, k + every + 1), [START + timedelta(hours=(i + 1) * dt) for i in range(k, k + every)]
        lo = np.array([opt.config.get_temp_bounds(float(h), t)[0] for h, t in zip(hrs, whens)])
        air = np.array([np.asarray(z, float)[1:every + 1] for z in airs])
        row["under"] += float(np.max(np.sum(np.maximum(0.0, lo - air), axis=1)) * dt)
        row["over"] += float(np.max(np.sum(np.maximum(0.0, air - 23.0), axis=1)) * dt)
        warm += [float(v) for v, h in zip(air.mean(axis=0), hrs) if 7 < h <= 22]
        if dhw and tank is not None and len(tank):
            tk = np.asarray(tank, float)[1:every + 1]
            inside = np.array([hour_in_windows(float(h), wins) for h in hrs[:len(tk)]])
            row["miss"] += float(np.sum(np.maximum(0.0, p.dhw_min_temp - tk)[inside]) * dt)
    days = [np.array(drawn[i:i + n]) for i in range(0, len(drawn), n)]
    tops = [float(np.max(d[: len(d) // per * per].reshape(-1, per).mean(axis=1))) + 1.0 for d in days]
    row["kw"] = max(tops)
    row["peak"] = sum(25.0 * max(0.0, t - 3.0) for t in tops) if opt.config.peak_price_per_kw > 0 else 0.0
    row["paid"] = row["el"] + row["gas"] + row["peak"]
    row["room"] = float(np.mean(warm))
    if not plan_only:
        row["settled"] = row["paid"] - float(opt._stored_thermal_energy(s, include_dhw=dhw, caps={"wood": 90.0})) * float(np.mean(pr[:n])) / 3.0
    return row


def main():
    q = argparse.ArgumentParser()
    q.add_argument("--out", required=True)
    q.add_argument("--label", required=True)
    q.add_argument("--mode", default="lived")
    q.add_argument("--hours", type=float, default=24.0)
    q.add_argument("--step", type=int, default=15)
    q.add_argument("--every", type=int, default=30)
    q.add_argument("--jobs", type=int, default=4)
    q.add_argument("--list", default="")
    q.add_argument("--days", default="cold,tariff")
    q.add_argument("--nudges", default="0,1,2")
    q.add_argument("--day-temp", type=float, default=21.0)
    q.add_argument("--by-target", action="store_true", help="the nudge is 0.01 K of day temperature, not of the start")
    a = vars(q.parse_args())

    def key(r):
        return r["label"], r["house"], r["day"], r["nudge"], r["day_temp"]
    done = {key(json.loads(line)) for line in open(a["out"])} if os.path.exists(a["out"]) else set()
    jobs = [(h, d, int(k), a) for k in a["nudges"].split(",") for d in a["days"].split(",") for h in (a["list"].split(",") if a["list"] else houses())]
    jobs = [j for j in jobs if (a["label"], j[0], j[1], j[2], a["day_temp"]) not in done]
    with ProcessPoolExecutor(a["jobs"]) as ex:
        for f in as_completed([ex.submit(one, j) for j in jobs]):
            try:
                line = json.dumps(f.result())
            except Exception as err:
                print("FAILED", repr(err), flush=True)
                continue
            with open(a["out"], "a") as g:
                g.write(line + "\n")


if __name__ == "__main__":
    main()

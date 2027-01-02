#!/usr/bin/env python3
"""R13-SEAM-OBJECTIVE: one day's plan (--mode plan) and one day replanned every 4 h (--mode loop) per kind of house, in the tree it runs in.

  PYTHONPATH=tests/hastub:tests:custom_components python3 kinds.py --out F.json [--mode plan|loop] [--jobs 4] [--houses SUB] [--days A,B]

plan: 24 h of 30 minutes, one solve. loop: 24 h, re-planned every 4 h with the same prices and weather tiled; the plan's
own model is the house. Row: cost, K h under the floor (worst zone), K h over the ceiling, K h hot water under its minimum in
its windows, stored heat at the end (kWh), objective, saving %, process CPU s, work units spent.
"""
import argparse, itertools, json, os, sys, time
for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from datetime import datetime, timedelta

EUR = 1.0 / 11.0  # the SEK prices read as euros
DT, N, REPLAN = 0.5, 48, 8
START = datetime(2026, 1, 15)
DAYS = {
    "cold": ("winter_typical", "winter_cold", {}),
    "tariff": ("winter_typical", "winter_cold", {"peak_price_per_kw": 25.0, "peak_threshold_kw": 3.0, "baseline_load_kw": 1.0}),
    "spring": ("shoulder", "shoulder", {}),
    "flat": ("flat", "winter_cold", {}),
    "starts": ("winter_moderate", "winter_mild", {"cycling_cost": 1.5}),
    "negative": ("summer_negative", "summer_cool", {}),
}
WOOD = {"wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0}
WRITE = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve_write"}


def houses():
    valves = {"no tank": {"buffer_tank_volume": 0.0}, "500 l": {"buffer_tank_volume": 500.0},
              "500 l valve": {"buffer_tank_volume": 500.0, "mixing_valve_mode": "manual"}, "500 l set valve": {"buffer_tank_volume": 500.0, **WRITE}}
    out = {}
    for zones, (name, tank), dhw in itertools.product((False, True), valves.items(), (False, True)):
        out[f"{2 if zones else 1}z {name}{' dhw' if dhw else ''}"] = {"two_zone": zones, "dhw": dhw, **tank}
    for dhw in (False, True):
        t = " dhw" if dhw else ""
        out[f"2z 500 l read valve{t}"] = {"two_zone": True, "dhw": dhw, "buffer_tank_volume": 500.0, "mixing_valve_mode": "smart_read"}
        out[f"1z small pump{t}"] = {"two_zone": False, "dhw": dhw, "buffer_tank_volume": 0.0, "heat_pump_max_power": 2.5, "heat_pump_min_power": 0.5}
        out[f"2z small pump valve{t}"] = {"two_zone": True, "dhw": dhw, "buffer_tank_volume": 500.0, "mixing_valve_mode": "manual", "heat_pump_max_power": 2.5, "heat_pump_min_power": 0.5}
        out[f"2z wood tank{t}"] = {"two_zone": True, "dhw": dhw, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual", **WOOD}
        out[f"2z gas{t}"] = {"two_zone": True, "dhw": dhw, "buffer_tank_volume": 500.0, "mixing_valve_mode": "manual", "gas": True}
        out[f"2z direct slab{t}"] = {"two_zone": True, "dhw": dhw, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual", "topology_layout": "valve_upper_direct_slab"}
    out["2z wood set valve"] = {"two_zone": True, "dhw": False, "buffer_tank_volume": 750.0, **WRITE, **WOOD}
    out["2z combi dhw"] = {"two_zone": True, "dhw": True, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual", "combi_store": "layered"}
    out["1z combi dhw"] = {"two_zone": False, "dhw": True, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual", "combi_store": "uniform"}
    out["3 groups"] = {"two_zone": False, "dhw": False, "buffer_tank_volume": 0.0, "groups": 3}
    for zones in (1, 2):
        base = {"two_zone": zones == 2, "dhw": True, "buffer_tank_volume": 500.0, "mixing_valve_mode": "manual"}
        out[f"{zones}z 35 l tank dhw"] = {**base, "buffer_tank_volume": 35.0, "mixing_valve_mode": "none"}
        for extra in ("solar panels", "pinned hours", "euro"):
            out[f"{zones}z 500 l valve dhw, {extra}"] = {**base, "extra": extra}
    return out


def build(options, more):
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
    from heatpump_optimizer.zone_groups import ZoneGroupSpec
    from profiles import house
    options = dict(options)
    groups, gas = options.pop("groups", 0), options.pop("gas", False)
    if options.pop("extra", "") == "euro":
        more = {**more, "money_level": EUR, **{k: more[k] * EUR for k in ("peak_price_per_kw", "cycling_cost") if k in more}}
    options.update(dhw_enabled=options["dhw"], two_zone_mode="on" if options["two_zone"] else "off")
    cfg = house(**options)
    p = ThermalParameters.from_config(cfg)
    p.dhw_enabled = options["dhw"]
    if groups:
        p = replace(p, zone_groups=tuple(ZoneGroupSpec(f"g{i}", f"g{i}", thermal_mass_kwh_per_k=2.0) for i in range(groups)))
    opt = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(
        horizon_hours=24, time_step_minutes=30, target_temp=21.0, min_temp=19.0, max_temp=23.0, **more))
    return opt, cfg, gas


def one(job):
    import logging
    logging.disable(logging.CRITICAL)
    name, day, mode = job
    import numpy as np
    from heatpump_optimizer.dhw_schedule import hour_in_windows, parse_windows
    from heatpump_optimizer.thermal_model import ThermalState, WeatherSeries
    from heatpump_optimizer.optimizer import end_state
    from heatpump_optimizer.valve_store import SecondSource
    from heatpump_optimizer.zone_physics import WalkTrail
    from profiles import prices, solve_inputs, weather
    price, sky, more = DAYS[day]
    opt, cfg, gas = build(houses()[name], more)
    p, dhw = opt.model.params, opt.model.params.dhw_enabled

    def tile(a):
        return np.tile(np.asarray(a, dtype=float)[::2], 4)

    def clock(a, b):
        return np.array([(t.hour + t.minute / 60.0) for t in (START + timedelta(hours=i * DT) for i in range(a, b))])

    def src(n):
        return SecondSource(capacity_kw=np.full(n, 8.0), design_spread_k=5.0) if gas else None

    extra = houses()[name].get("extra", "")
    pr = tile(prices(price, START)) * (EUR if extra == "euro" else 1.0)
    noon = (clock(0, 4 * N) >= 10) & (clock(0, 4 * N) < 15)
    sun_kw = np.where(noon, 2.0, 0.0) if extra == "solar panels" else None
    pins = np.where((clock(0, 4 * N) >= 6) & (clock(0, 4 * N) < 9), 0.0, np.nan) if extra == "pinned hours" else None
    out, wind, rain, sun = (tile(a) for a in weather(sky, START))
    s = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(out[0]), upper_floor_temperature=21.0,
                     lower_floor_temperature=21.0, dhw_temperature=50.0, buffer_tank_temperature=40.0,
                     wood_tank_temperature=45.0 if p.wood_tank_configured else None)
    total = N
    row = dict(cost=0.0, under=0.0, over=0.0, miss=0.0, cpu=0.0, spent=0.0, fuel=0.0, status="")
    wins = parse_windows(cfg["dhw_windows"])
    sp_all, dw_all = [], []
    for k in range(0, total, N if mode == "plan" else REPLAN):
        w = slice(k, k + N)
        t0 = time.process_time()
        r = opt.optimize(inputs=solve_inputs(initial_state=s, prices=pr[w], outdoor_temps=out[w], wind_speeds=wind[w], precipitation=rain[w],
                                             solar_radiation=sun[w], start_time=START + timedelta(hours=k * DT), second_source=src(N),
                                             source_cost=np.full(N, 1.1) if gas else None,
                                             pv_surplus=None if sun_kw is None else sun_kw[w], space_pins=None if pins is None else pins[w]))
        row["cpu"] += time.process_time() - t0
        row["spent"] += r.work_spent
        if not k:
            row.update(obj=r.objective_value, saving=r.savings_percentage, deferred=r.deferred_energy_cost, starts=r.compressor_starts,
                       booked=r.predicted_cost, baseline=r.baseline_cost, hw=r.dhw_breach_cost)
        if str(r.status).startswith("failed"):
            row["status"] = str(r.status)
        n = total if mode == "plan" else REPLAN
        sp = np.asarray(r.power_schedule, dtype=float)[:n]
        dw = np.asarray(r.dhw_power_schedule, dtype=float)[:n] if len(r.dhw_power_schedule) else np.zeros(n)
        vt = np.asarray(r.valve_target_schedule, dtype=float)[:n] if len(r.valve_target_schedule) else None
        sky_w = WeatherSeries(outdoor_temps=out[k:k + n], wind_speeds=wind[k:k + n], precipitation=rain[k:k + n],
                              solar_radiation=sun[k:k + n], second_source=src(n))
        if mode == "plan":
            airs = list(r.zone_temps.values()) or ([r.upper_temp_trajectory, r.lower_temp_trajectory] if p.several_zones else [r.room_temp_trajectory])
            tank = r.dhw_temp_trajectory
            row["fuel"] += sum(r.fuel_cost.values()) + (r.source_fuel_cost or 0.0)
        elif p.nzone_active:
            b = opt.model.simulate_trajectory_batch(s, sp[None], sky_w, dt_hours=DT, valve_targets=vt)
            airs, tank = [np.asarray(z)[:n + 1] for z in r.zone_temps.values()], None
            s = end_state(s, b, sky_w)
        else:
            trail = WalkTrail()
            tr = opt.model.simulate_trajectory_with_dhw(s, sp, dw, sky_w, step_hours=clock(k, k + n), dt_hours=DT, valve_targets=vt, trail=trail)
            airs, tank, s = ([tr[2], tr[3]] if p.several_zones else [tr[0]]), tr[4], trail.states[-1]
            if tr[-1] is not None and gas:
                row["fuel"] += float(np.sum(tr[-1])) * DT * 1.1
        row["cost"] += float(np.sum((sp + dw) * pr[k:k + n]) * DT)
        hrs, when = clock(k + 1, k + n + 1), [START + timedelta(hours=(i + 1) * DT) for i in range(k, k + n)]
        lo = np.array([opt.config.get_temp_bounds(float(h), t)[0] for h, t in zip(hrs, when)])
        air = np.array([np.asarray(a, dtype=float)[1:n + 1] for a in airs])
        row["under"] += float(np.max(np.sum(np.maximum(0.0, lo - air), axis=1)) * DT)
        row["over"] += float(np.max(np.sum(np.maximum(0.0, air - 23.0), axis=1)) * DT)
        if dhw and tank is not None and len(tank):
            tk = np.asarray(tank, dtype=float)[1:n + 1]
            inside = np.array([hour_in_windows(float(h), wins) for h in hrs[:len(tk)]])
            row["miss"] += float(np.sum(np.maximum(0.0, p.dhw_min_temp - tk)[inside]) * DT)
        sp_all += list(sp)
        dw_all += list(dw)
    if mode == "loop":
        row["stored"] = float(opt._stored_thermal_energy(s, include_dhw=dhw, caps={"wood": 90.0}))
        row["settled"] = row["cost"] + row["fuel"] - row["stored"] * float(np.mean(pr[:N])) / 3.0
    row["sched"] = [round(float(x), 4) for x in sp_all] + [round(float(x), 4) for x in dw_all]
    return f"{name}|{day}", row


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--out", required=True)
    a.add_argument("--mode", default="plan")
    a.add_argument("--jobs", type=int, default=4)
    a.add_argument("--houses", default="")
    a.add_argument("--list", default="", help="the houses by name, in this order")
    a.add_argument("--days", default=",".join(DAYS))
    a.add_argument("--more", action="store_true", help="only the small tank, solar panels, pinned hours and euro prices")
    a = a.parse_args()
    jobs = [(h, d, a.mode) for h in (a.list.split(",") if a.list else houses()) for d in a.days.split(",") if all(x in h for x in a.houses.split("+"))]
    if a.more:
        jobs = [j for j in jobs if "35 l" in j[0] or "," in j[0]]
    rows = json.load(open(a.out)) if os.path.exists(a.out) else {}
    jobs = [j for j in jobs if f"{j[0]}|{j[1]}" not in rows]
    with ProcessPoolExecutor(a.jobs) as ex:
        for done in as_completed([ex.submit(one, j) for j in jobs]):
            try:
                name, row = done.result()
            except Exception as err:
                print("FAILED", repr(err), flush=True)
                continue
            rows[name] = row
            with open(a.out + ".new", "w") as f:
                json.dump(rows, f)
            os.replace(a.out + ".new", a.out)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""R13-SEAM-OBJECTIVE controls: which plans of two trees differ, what a wish above 21 C buys, and what the reference house saves against itself.

34 kinds of house (zones, tanks, valves, hot water, a pump run flat out, wood, gas, a slab on the pump's side, three zone groups, both combi
stores) on simulated days in ``--step``-minute steps, each tree solving its own copy.

``null``: one plan each at 21 C, 20 C, a weekend day of 19.5 C beside 23 C on weekdays, and away without a return at 23 C at home; the price shapes
named by ``--days``. RESULT moved_<case>: plans with a step of power, a score or solver work that differs between the trees, of how many: 0 is asked.
``warm``: 21, 22 and 23 C, each the mean of ``--near`` targets 0.01 K apart, which no home can tell from one another. RESULT warm_<t>_<tree>:
how many houses are warmer and cooler by 0.05 K by day than at 21 C in the before tree, the mean, and the day's bill, lowest, mean and highest, %.
``self``: the saving, money a day, the settlement states for a house run by the reference's own thermostat from the measured start. RESULT
self_<day>_<tree>: the median and the worst distance from 0; on ``flat`` it has to be 0. RESULT over_pump_<tree>: the most kW the published
reference draws over the pump's limit.

Command:
  python3 dev/audit/harnesses/r13_objective.py --before <tree at the base> [--after <tree>] [--only null,warm,self] [--days cold,moderate] [--step 15] [--jobs 2]

The trees are solved side by side, each in ``--jobs`` processes.
"""
from __future__ import annotations

import argparse
import inspect
import itertools
import json
import os
import statistics
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

HERE = Path(__file__).resolve()
TARIFF = {"peak_price_per_kw": 25.0, "peak_threshold_kw": 3.0, "baseline_load_kw": 1.0}
#: price shape, weather, money options of the plan
DAYS = {
    "cold": ("winter_typical", "winter_cold", {}), "moderate": ("winter_moderate", "winter_cold", {}), "flat": ("flat", "winter_cold", {}),
    "spring": ("shoulder", "shoulder", {}), "tariff": ("winter_typical", "winter_cold", TARIFF),
    "starts": ("winter_moderate", "winter_mild", {"cycling_cost": 1.5}), "negative": ("summer_negative", "summer_cool", {}),
}
WEEKDAY, SATURDAY = datetime(2026, 1, 15), datetime(2026, 1, 17)
NULLS = {
    "21": ({}, WEEKDAY, False), "20": ({"comfort_temp_day": 20.0}, WEEKDAY, False),
    "weekend": ({"comfort_temp_day": 23.0, "comfort_temp_day_weekend": 19.5, "comfort_temp_night_weekend": 19.5}, SATURDAY, False),
    "away": ({"comfort_temp_day": 23.0}, WEEKDAY, True),
}


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


def houses():
    """Name to the options of each kind of house; ``groups`` and ``gas`` are not the configuration's."""
    manual = {"mixing_valve_mode": "manual"}
    tanks = {"no tank": {"buffer_tank_volume": 0.0}, "35 l": {"buffer_tank_volume": 35.0}, "500 l": {"buffer_tank_volume": 500.0},
             "500 l valve": {"buffer_tank_volume": 500.0, **manual},
             "500 l set valve": {"buffer_tank_volume": 500.0, "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve_write"}}
    small = {"heat_pump_max_power": 2.5, "heat_pump_min_power": 0.5}
    found = {f"{2 if zones else 1}z {name}": {"two_zone": zones, **tank} for zones, (name, tank) in itertools.product((False, True), tanks.items())} | {
        "1z small pump": {"two_zone": False, "buffer_tank_volume": 0.0, **small},
        "2z small pump valve": {"two_zone": True, "buffer_tank_volume": 500.0, **manual, **small},
        "2z wood tank": {"two_zone": True, "buffer_tank_volume": 750.0, **manual, "wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0},
        "2z gas": {"two_zone": True, "buffer_tank_volume": 500.0, **manual, "gas": True},
        "2z direct slab": {"two_zone": True, "buffer_tank_volume": 750.0, **manual, "topology_layout": "valve_upper_direct_slab"},
        "3 groups": {"two_zone": False, "buffer_tank_volume": 0.0, "groups": 3}}
    found = {f"{name}{' dhw' if dhw else ''}": {**options, "dhw": dhw} for dhw in (False, True) for name, options in found.items()}
    for zones, store in ((True, "layered"), (False, "uniform")):
        found[f"{2 if zones else 1}z combi dhw"] = {"two_zone": zones, "dhw": True, "buffer_tank_volume": 750.0, **manual, "combi_store": store}
    return found


def row(job):
    """One solve in this process's tree: its plan, its room by day, its bill, and the reference's own run settled."""
    import logging

    import numpy as np
    logging.disable(logging.CRITICAL)
    from heatpump_optimizer import away
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
    from heatpump_optimizer.valve_store import SecondSource
    from heatpump_optimizer.zone_groups import ZoneGroupSpec
    from profiles import house, prices, solve_inputs, weather
    name, day, label, config, begins, gone, step = job
    options = houses()[name]
    groups, gas = options.pop("groups", 0), options.pop("gas", False)
    params = ThermalParameters.from_config(house(**options, dhw_enabled=options["dhw"], two_zone_mode="on" if options["two_zone"] else "off"))
    params.dhw_enabled = options["dhw"]
    if groups:
        params = replace(params, zone_groups=tuple(ZoneGroupSpec(f"g{i}", f"g{i}", thermal_mass_kwh_per_k=2.0) for i in range(groups)))
    price, sky, more = DAYS[day]
    opt = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig(
        horizon_hours=24, time_step_minutes=step, target_temp=21.0, min_temp=19.0, max_temp=23.0, **more, **config))
    if gone:
        opt.config = replace(opt.config, **away.solve_bands(opt.config, opt.model.params, away.AwayState(active=True, target_temperature=16.0), ())[0])
    every, n = step // 15, 24 * 60 // step
    out, wind, rain, sun = (np.asarray(v, dtype=float)[::every] for v in weather(sky, begins))
    state = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(out[0]), upper_floor_temperature=21.0,
                         lower_floor_temperature=21.0, dhw_temperature=50.0, buffer_tank_temperature=40.0,
                         wood_tank_temperature=45.0 if opt.model.params.wood_tank_configured else None)
    own_saving, settle = [], opt._settle_horizon
    known = "baseline_power" in inspect.signature(settle).parameters

    def asked(h, sky_, targets, held_end, end, reference, dhw_caps=None):
        """The settlement as the solve asks it, and once more of the reference's own run in place of the plan."""
        if not own_saving:
            bill, at = opt._energy_cost_fn(h.money_prices, h.dt), h.initial_state
            if opt.model.params.two_tank_modelled:
                at = replace(at, wood_tank_temperature=0.0)
            walks = [opt._compute_baseline_power(sky_, h.initial_state, h.dt, targets, step_hours=h.step_hours, **how) for how in ({}, {"start": at})]
            (held, held_to), (own, own_to) = [(kw, replace(to, dhw_temperature=held_end.dhw_temperature, wood_tank_temperature=held_end.wood_tank_temperature))
                                              for kw, to in walks]
            own_saving.append(float(bill(held)) - float(bill(own)) - settle(
                h, sky_, targets, held_to, own_to, held if known else float(bill(held)), dhw_caps=dhw_caps))
        return settle(h, sky_, targets, held_end, end, reference, dhw_caps=dhw_caps)
    opt._settle_horizon = asked
    plan = opt.optimize(inputs=solve_inputs(
        initial_state=state, prices=np.asarray(prices(price, begins), dtype=float)[::every], outdoor_temps=out, wind_speeds=wind, precipitation=rain,
        solar_radiation=sun, start_time=begins, second_source=SecondSource(capacity_kw=np.full(n, 8.0), design_spread_k=5.0) if gas else None,
        source_cost=np.full(n, 1.1) if gas else None))
    zones = list(plan.zone_temps.values()) or (
        [plan.upper_temp_trajectory, plan.lower_temp_trajectory] if opt.model.params.several_zones else [plan.room_temp_trajectory])
    at = np.arange(n + 1) * step / 60.0
    return {"key": [name, day, label], "plan": [plan.power_schedule, plan.dhw_power_schedule, plan.objective_value, plan.work_spent],
            "room": float(np.mean(np.array(zones, dtype=float)[:, (at > 7) & (at <= 22)])), "self": own_saving[0],
            "paid": plan.predicted_cost + sum(plan.fuel_cost.values()) + float(plan.source_fuel_cost or 0.0) * (not plan.fuel_cost),
            "over": max(plan.baseline_power_schedule) - opt.model.params.max_electrical_power}


def jobs(a):
    days = a.days.split(",")
    for name in houses():
        if "null" in a.only:
            for day, (label, case) in itertools.product(days, NULLS.items()):
                yield name, day, label, *case, a.step
        if "warm" in a.only:
            for day, t, k in itertools.product(days, (21.0, 22.0, 23.0), range(a.near)):
                yield name, day, f"warm {t:.0f} {k}", {"comfort_temp_day": t + 0.01 * (k - a.near // 2)}, WEEKDAY, False, a.step
        if "self" in a.only:
            for day in dict.fromkeys(("flat", *days)):
                yield name, day, "self", {}, WEEKDAY, False, a.step


def solved(tree, a):
    """Every row of ``tree``, solved by this file in a process that imports that tree."""
    paths = os.pathsep.join(str(Path(tree).resolve() / part) for part in ("tests/hastub", "tests", "custom_components"))
    ran = subprocess.run([sys.executable, str(HERE), "--rows", "--before", tree, "--only", ",".join(a.only), "--days", a.days, "--jobs", str(a.jobs),
                          "--step", str(a.step), "--near", str(a.near)], env={**os.environ, "PYTHONPATH": paths}, stdout=subprocess.PIPE, text=True, check=True)
    return {tuple(r["key"]): r for r in map(json.loads, ran.stdout.splitlines())}


def warm(rows, base):
    """Per house and day: degrees and percent of the bill against the before tree at 21 C."""
    def mean(of, name, day, t, what):
        return statistics.fmean(r[what] for (n, d, label), r in of.items() if (n, d) == (name, day) and label.startswith(f"warm {t}"))
    cells = sorted({key[:2] for key in rows if key[2].startswith("warm")})
    return {t: [(mean(rows, *c, t, "room") - mean(base, *c, 21, "room"), 100.0 * (mean(rows, *c, t, "paid") / mean(base, *c, 21, "paid") - 1.0)) for c in cells]
            for t in (21, 22, 23)}


def main():
    q = argparse.ArgumentParser()
    q.add_argument("--before", required=True)
    q.add_argument("--after", default=str(repo_root(HERE)))
    q.add_argument("--only", default="null,warm,self", type=lambda v: v.split(","))
    q.add_argument("--days", default="cold,moderate")
    q.add_argument("--near", type=int, default=3)
    q.add_argument("--step", type=int, default=15)
    q.add_argument("--jobs", type=int, default=2)
    q.add_argument("--rows", action="store_true", help=argparse.SUPPRESS)
    a = q.parse_args()
    if a.rows:
        with ProcessPoolExecutor(a.jobs) as pool:
            for r in pool.map(row, list(jobs(a))):
                print(json.dumps(r), flush=True)
        return
    with ThreadPoolExecutor(2) as side:
        trees = dict(zip(("before", "after"), side.map(lambda tree: solved(tree, a), (a.before, a.after))))
    for label in NULLS if "null" in a.only else ():
        keys = [k for k in trees["before"] if k[2] == label]
        moved = [k[:2] for k in keys if trees["before"][k]["plan"] != trees["after"][k]["plan"]]
        print(f"RESULT moved_{label}={len(moved)} of {len(keys)} {moved[:6]}")
    for tree, rows in trees.items():
        if "warm" in a.only:
            for t, cells in warm(rows, trees["before"]).items():
                rooms, bills = zip(*cells)
                print(f"RESULT warm_{t}_{tree}: warmer {sum(r > 0.05 for r in rooms)}, cooler {sum(r < -0.05 for r in rooms)} of {len(cells)}; "
                      f"{min(rooms):+.2f} {statistics.fmean(rooms):+.2f} {max(rooms):+.2f} K; {min(bills):+.1f} {statistics.fmean(bills):+.1f} {max(bills):+.1f} %")
        if "self" in a.only:
            for day in dict.fromkeys(k[1] for k in rows if k[2] == "self"):
                worst = sorted((abs(r["self"]), k[0]) for k, r in rows.items() if k[1:] == (day, "self"))
                print(f"RESULT self_{day}_{tree}: median {statistics.median(w[0] for w in worst):.2f}, worst {worst[-1][0]:.2f} ({worst[-1][1]})")
            print(f"RESULT over_pump_{tree}={max(r['over'] for r in rows.values()):.3f} kW")


if __name__ == "__main__":
    main()

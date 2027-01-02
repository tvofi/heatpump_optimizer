#!/usr/bin/env python3
"""R13-SEAM-PINS: what a forced-off order leaves of a house, in two trees, over the kinds of house of ``r13_solve_record``.

Two readings of each kind under each order (space heating off for 20 h or 4 h, three runs arranged by hand, hot water off, both off).
``once``: one plan. ``day``: the 20 hours replanned at every step, each plan's first step run by a plant that loses ``--loss`` times the
heat the model thinks, the order standing throughout, as the coordinator re-applies it. 30-minute steps over 24 h.

RESULT <reading>_room_low / _tank_low: the lowest the sensor's room runs over its floor and the tank over its requirement, K, worst case.
RESULT <reading>_colder / _tank_colder: the most K h any case runs further under that line after than before.
RESULT <reading>_off_kwh: mean space heat planned (or run) in the steps ordered off. RESULT <reading>_freed: mean steps released.
RESULT <reading>_solves: solves per plan, mean and most. RESULT day_starts: compressor starts in the 20 hours, mean, and the most any case gains.
RESULT moved_unpinned: plans without an order, or whose order breaches nothing, that differ between the trees. The null control: 0.

Command:
  python3 dev/audit/harnesses/r13_seam_pins.py --before <tree at the base> [--after <tree>] [--only <part>[;<part>...]] [--reading once|day] [--loss 1.15]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r13_solve_record as houses  # noqa: E402

HERE, STEPS, WINDOW, SHARDS = Path(__file__).resolve(), 48, 40, 48
HAND = [0.0] * 8 + [1.0] * 4 + [0.0] * 8 + [1.0] * 3 + [0.0] * 10 + [1.0] * 3 + [0.0] * 4
UNORDERED = {"none": {}}
ORDERS = {
    "space off 20 h": {"space_pins": [0.0] * WINDOW}, "space off 4 h": {"space_pins": [0.0] * 8},
    "by hand": {"space_pins": HAND}, "water off 20 h": {"dhw_pins": [0.0] * WINDOW},
    "both off 20 h": {"space_pins": [0.0] * WINDOW, "dhw_pins": [0.0] * WINDOW},
}
#: The kinds a replanned day is run for: one of each plant, emitter, store and limit.
DAYS = ("1 zone, 0 l, none, dhw", "1 zone, 0 l, none, no dhw", "2 zone, 0 l, none, dhw", "1 zone, 500 l, manual, dhw", "1 zone, 500 l, smart_write, dhw",
        "three groups, dhw", "emitters floor/floor, none, dhw", "emitters radiators/radiators, none, dhw", "clamped, 1 zone dhw", "clamped, 2 zone dhw",
        "second source, 1 zone dhw", "outlet 35 C, 1 zone dhw", "winter_mild, none, 1 zone dhw", "summer_cool, none, 1 zone dhw",
        "combi layered, 1 zone", "combi tank_in_tank, 1 zone, wood coil", "switch and legs, 1 zone dhw", "peaks above 3, 1 zone dhw")


def named(name, only):
    """Whether ``name`` holds one of the ``;``-separated parts of ``only``."""
    return any(part in name for part in only.split(";"))


def orders(reading, only, few):
    """(name, house options, optimizer config, solve inputs) of every kind under every order the reading takes."""
    replanned = reading != "once"
    for name, options, config, given in houses.cases(STEPS):
        if any(k in given for k in ("space_pins", "dhw_pins")) or "blocked" in name or ((few or replanned) and name not in DAYS):
            continue
        for order, pins in (ORDERS if replanned else {**UNORDERED, **ORDERS}).items():
            if "dhw_pins" in pins and not options["dhw_enabled"]:
                continue
            full = {k: v + [None] * (STEPS - len(v)) for k, v in pins.items()}
            if named(f"{name} | {order}", only):
                yield f"{name} | {order}", options, config, {**given, **full}


def solves_counted(cls, posed):
    """Every solve's horizon goes to ``posed``: how many a plan took, and the floors it was held to."""
    for path in ("_optimize_with_dhw", "_optimize_space_only"):
        def one(self, h, *args, _solve=getattr(cls, path), **more):
            posed.append(h)
            return _solve(self, h, *args, **more)
        setattr(cls, path, one)


def ordered_off(inputs):
    import numpy as np
    pins = inputs.limits.space_pins
    return np.zeros(STEPS, dtype=bool) if pins is None else pins < 0.5


def once(opt, inputs, whole, count):
    """One plan under the order, as it is published."""
    import numpy as np
    del count[:]
    result = whole(opt, inputs=inputs)
    airs = np.array(list(result.zone_temps.values()) or [result.sensor_trajectory(opt.model.params.two_zone_enabled)])
    req, tank = result._dhw_requirement, result.dhw_temp_trajectory
    over = np.asarray(tank)[1:] - np.asarray(req) if req is not None and tank else np.zeros(1)
    plan = houses.plain({"space": result.power_schedule, "dhw": result.dhw_power_schedule, "objective": result.objective_value, "why": result.space_reasons})
    return {"room": np.min(airs[:, 1:] - np.atleast_2d(count[-1].temp_min_bounds), axis=0).tolist(), "tank": over.tolist(),
            "off_kwh": float(np.sum(np.asarray(result.power_schedule)[ordered_off(inputs)]) * 0.5), "solves": len(count),
            "freed": [len(result.manual_released_space), len(result.manual_released_dhw)], "starts": result.compressor_starts, "cost": result.predicted_cost,
            "plan": plan, "on": [round(float(v), 2) for v in result.power_schedule], "water": [round(float(v), 2) for v in result.dhw_power_schedule or []]}


def day(opt, inputs, whole, count, loss):
    """The order's 20 hours, each plan's first step run by a plant that loses ``loss`` times the heat."""
    from dataclasses import fields, replace
    from datetime import timedelta
    import numpy as np
    from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries
    from heatpump_optimizer.zone_physics import WalkTrail
    params = opt.model.params
    plant = ThermalModel(replace(params, house_heat_loss_scale=params.house_heat_loss_scale * loss))
    state, off, cost = inputs.state, ordered_off(inputs)[:WINDOW], 0.0
    room, tank, space, water, solves, freed = [], [], [], [], [], []
    for j in range(WINDOW):
        def rolled(part):
            own = {f.name: getattr(part, f.name) for f in fields(part)}
            return replace(part, **{k: np.roll(v, -j, axis=0) for k, v in own.items() if np.shape(v)[:1] == (STEPS,)})

        def pinned(pins):
            return None if pins is None else np.r_[pins[j:], np.full(j, np.nan)]
        forecast, limits = rolled(inputs.forecast), rolled(inputs.limits)
        limits = replace(limits, space_pins=pinned(inputs.limits.space_pins), dhw_pins=pinned(inputs.limits.dhw_pins))
        when, running = inputs.start_time + timedelta(minutes=30 * j), bool(space) and space[-1] + water[-1] > 0.05
        del count[:]
        plan = whole(opt, inputs=replace(inputs, state=state, forecast=forecast, limits=limits, start_time=when, compressor_running=running))
        kw, hot, walked = float(plan.power_schedule[0]), float((plan.dhw_power_schedule or [0.0])[0]), WalkTrail()
        plant.simulate_trajectory_with_dhw(
            state, np.array([kw]), np.array([hot]), WeatherSeries(
                outdoor_temps=forecast.outdoor_temps[:1], wind_speeds=forecast.wind_speeds[:1], precipitation=forecast.precipitation[:1],
                solar_radiation=forecast.solar_radiation[:1]),
            step_hours=np.array([when.hour + when.minute / 60]), dt_hours=0.5, trail=walked)
        state = walked.states[-1]
        air = np.array(state.zone_temperatures if params.zone_groups else [state.upper_floor_temperature if params.two_zone_enabled else state.room_temperature])
        room.append(float(np.min(air - np.atleast_2d(count[-1].temp_min_bounds)[:, 0])))
        tank.append(0.0 if plan._dhw_requirement is None else float(state.dhw_temperature - plan._dhw_requirement[0]))
        space.append(kw), water.append(hot), solves.append(len(count))
        freed.append(len(plan.manual_released_space) + len(plan.manual_released_dhw))
        cost += (kw + hot) * 0.5 * float(forecast.prices[0])
    on = np.array(space) + np.array(water) > 0.05
    return {"room": room, "tank": tank, "off_kwh": float(np.sum(np.array(space)[off]) * 0.5), "solves": max(solves), "freed": [float(np.mean(freed)), 0],
            "starts": int(np.sum(on[1:] & ~on[:-1]) + on[0]), "cost": cost, "plan": None, "on": [round(v, 2) for v in space], "water": [round(v, 2) for v in water]}


def shard(i, reading, only, loss, few):
    """{case: reading} of every ``SHARDS``-th case from ``i`` in the tree this process runs in."""
    import logging
    logging.disable(logging.CRITICAL)
    from heatpump_optimizer.optimizer import HeatPumpOptimizer
    whole, count, out = HeatPumpOptimizer.optimize, [], {}
    solves_counted(HeatPumpOptimizer, count)
    HeatPumpOptimizer.optimize = lambda self, inputs: day(self, inputs, whole, count, loss) if reading != "once" else once(self, inputs, whole, count)
    houses.record = lambda opt, result, spent, *_wall: {**result, "cpu": spent}
    for name, *rest in list(orders(reading, only, few))[i::SHARDS]:
        out[name] = houses.solve(STEPS, *rest)
    return out


def taken(tree, args):
    path = os.pathsep.join(str(Path(tree) / part) for part in ("tests/hastub", "tests", "custom_components"))

    def one(i):
        run = subprocess.run([sys.executable, str(HERE), "--shard", str(i), "--only", args.only, "--reading", args.reading, "--loss", str(args.loss), *(["--few"] if args.few else [])],
                             cwd=tree, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": path})
        if run.returncode:
            raise SystemExit(f"shard {i}: {run.stderr[-1500:]}")
        return json.loads(run.stdout.splitlines()[-1])
    with ThreadPoolExecutor(args.jobs) as pool:
        return {name: row for part in pool.map(one, range(SHARDS)) for name, row in part.items()}


def under(track, line=0.0):
    """K h a track runs below ``line`` over its floor."""
    return sum(max(0.0, line - v) for v in track) * 0.5


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--before")
    ask.add_argument("--after", default=str(houses.repo_root(HERE)))
    ask.add_argument("--only", default="")
    ask.add_argument("--few", action="store_true", help="only the kinds a replanned day is run for, in a reading of single plans too")
    ask.add_argument("--reading", default="once", choices=("once", "day"))
    ask.add_argument("--loss", type=float, default=1.15)
    ask.add_argument("--jobs", type=int, default=4)
    ask.add_argument("--keep", help="read the before side from this file, or write it there")
    ask.add_argument("--keep-after", help="as --keep, for the after side")
    ask.add_argument("--shard", type=int)
    args = ask.parse_args()
    if args.shard is not None:
        return print(json.dumps(shard(args.shard, args.reading, args.only, args.loss, args.few)))
    sides = []
    for tree, keep in ((args.before, args.keep), (args.after, args.keep_after)):
        kept = keep and Path(keep).is_file()
        rows = json.loads(Path(keep).read_text()) if kept else taken(tree, args)
        if keep and not kept:
            Path(keep).write_text(json.dumps(rows))
        sides.append(rows)
    (before, after), tag = sides, args.reading
    names = [n for n in after if named(n, args.only)]
    for n in names:
        b, a = before[n], after[n]
        print(f"  {n}: room low {min(b['room']):+.2f} -> {min(a['room']):+.2f}, tank low {min(b['tank']):+.2f} -> {min(a['tank']):+.2f}, off kWh {b['off_kwh']:.1f} -> "
              f"{a['off_kwh']:.1f}, freed {b['freed']} -> {a['freed']}, solves {b['solves']} -> {a['solves']}, starts {b['starts']} -> {a['starts']}, cost {b['cost']:.1f} -> {a['cost']:.1f}")

    def both(key, form):
        return " -> ".join(format(sum(key(side[n]) for n in names) / len(names), form) for side in (before, after))

    def most(key):
        return max(key(after[n]) - key(before[n]) for n in names)
    for part in ("room", "tank"):
        print(f"RESULT {tag}_{part}_low=" + " -> ".join(f"{min(min(side[n][part]) for n in names):+.3f}" for side in (before, after)))
    print(f"RESULT {tag}_colder={most(lambda r: under(r['room'])):.3f}")
    print(f"RESULT {tag}_tank_colder={most(lambda r: under(r['tank'], -0.5)):.3f}")
    print(f"RESULT {tag}_off_kwh={both(lambda r: r['off_kwh'], '.2f')}")
    print(f"RESULT {tag}_freed={both(lambda r: sum(r['freed']), '.1f')}")
    print(f"RESULT {tag}_solves={both(lambda r: r['solves'], '.2f')}, most {' -> '.join(str(max(side[n]['solves'] for n in names)) for side in (before, after))}")
    print(f"RESULT {tag}_cost={both(lambda r: r['cost'], '.2f')}")
    print(f"RESULT {tag}_starts={both(lambda r: r['starts'], '.2f')}, most gained {most(lambda r: r['starts'])}")
    if tag != "day":
        quiet = [n for n in names if not sum(before[n]["freed"])]
        print(f"RESULT moved_unpinned={sum(not houses.same(before[n]['plan'], after[n]['plan']) for n in quiet)} of {len(quiet)}")


if __name__ == "__main__":
    main()

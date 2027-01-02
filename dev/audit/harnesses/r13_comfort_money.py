#!/usr/bin/env python3
"""#5184 controls: the same house and day in krona, euro and yen, in every kind of house, on two trees.

Every money input of one winter day (prices, a start, the month's peak, export) times k, k = 1 (SEK), 0.088 (EUR) and
15.3 (JPY), solved by each tree's own optimizer as its coordinator configures it: with ``money_level`` = k where the tree
has the field, without it where it has not. 33 houses: one and two zones, buffer tank or none, each valve mode, hot water
or none (32), and a house of three zone groups. 30-minute steps, 24 hours.

RESULT krona_moved: houses whose krona plan, power by power and the objective to the last bit, differs between the trees. 0 wanted.
RESULT cost_<k>_<tree>: lowest, median and highest cost over k, against the same house in krona on that tree. 1 wanted after.
RESULT colder_<k>_<tree>: the most K h any house spends further under its floor than in krona. 0 wanted after.
RESULT below_euro_added: the most K h any euro house spends further under its floor after than before.
RESULT clamped_starts_<k>_<tree>: starts planned over 4 days with no start price and level steps, less krona's.

Command:
  python3 dev/audit/harnesses/r13_comfort_money.py --before <tree at the base> [--after <tree>]
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import statistics
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

HERE = Path(__file__).resolve()
SCALES = {"krona": 1.0, "euro": 0.088, "yen": 15.3}
SHARDS = 8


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
    """(name, options) of every kind of house; ``groups`` is the three-group one's own mark."""
    for zones, tank, valve, dhw in itertools.product((False, True), (0.0, 500.0), ("none", "manual", "smart_read", "smart_write"), (False, True)):
        yield (f"{'two zones' if zones else 'one zone'}, {tank:.0f} l, {valve}, {'hot water' if dhw else 'no hot water'}",
               {"two_zone": zones, "dhw": dhw, "buffer_tank_volume": tank, "mixing_valve_mode": valve, "dhw_enabled": dhw,
                "two_zone_mode": "on" if zones else "off"})
    yield "three groups", {"two_zone": False, "dhw": False, "dhw_enabled": False, "groups": 3}


def solve(options, k, price="winter_typical", **config):
    """(cost over k, K h under the floor, starts, digest) of one day in the tree this process runs in."""
    from dataclasses import fields, replace
    from datetime import datetime

    import numpy as np
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig, _step_clock
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    from heatpump_optimizer.zone_groups import ZoneGroupSpec
    from profiles import house, prices, solve_inputs, weather

    options = dict(options)
    groups, start, half = options.pop("groups", 0), datetime(2026, 1, 15), slice(None, None, 2)
    params = ThermalParameters.from_config(house(**options))
    if groups:
        params = replace(params, zone_groups=tuple(ZoneGroupSpec(f"g{i}", f"g{i}", thermal_mass_kwh_per_k=2.0) for i in range(groups)))
    level = {"money_level": k} if any(f.name == "money_level" for f in fields(OptimizationConfig)) else {}
    money = {name: value * k for name, value in {"cycling_cost": 0.5, "peak_price_per_kw": 2.0, "pv_export_price": 0.3, **config}.items()
             if name != "clamp_planned_levels"}
    opt = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig(
        horizon_hours=24, time_step_minutes=30, target_temp=21.0, min_temp=19.0, max_temp=23.0, **money, **level,
        clamp_planned_levels=config.get("clamp_planned_levels", False)))
    out, wind, rain, sun = (np.asarray(series)[half] for series in weather("winter_cold", start))
    result = opt.optimize(inputs=solve_inputs(
        initial_state=ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(out[0]), upper_floor_temperature=21.0,
                                   lower_floor_temperature=21.0, dhw_temperature=50.0, buffer_tank_temperature=40.0),
        prices=np.asarray(prices(price, start))[half] * k, outdoor_temps=out, wind_speeds=wind, precipitation=rain,
        solar_radiation=sun, start_time=start))
    airs = list(result.zone_temps.values()) if result.zone_temps else (
        [result.upper_temp_trajectory, result.lower_temp_trajectory] if params.several_zones else [result.room_temp_trajectory])
    times, hours = _step_clock(start, 48, 0.5)[:2]
    floor = opt._build_comfort_bounds(hours, 48, None, None, times)[1]
    floor = np.asarray(floor, dtype=float).reshape(-1, 48)[0]
    under = max(float(np.sum(np.maximum(0.0, floor - np.asarray(air, dtype=float)[1:49])) * 0.5) for air in airs)
    digest = hashlib.sha256(np.asarray(result.power_schedule, dtype=float).tobytes() + np.asarray(result.dhw_power_schedule, dtype=float).tobytes()
                            + np.float64(result.objective_value).tobytes()).hexdigest()[:16]
    return result.predicted_cost / k, under, result.compressor_starts, digest


def shard(i):
    """{"<house>|<scale>": row} of every ``SHARDS``-th case from ``i``."""
    import logging
    logging.disable(logging.CRITICAL)
    cases = [(f"{name}|{scale}", (options, k), {}) for name, options in houses() for scale, k in SCALES.items()]
    cases += [(f"clamped {price}|{scale}", ({"two_zone": False, "dhw": False, "dhw_enabled": False}, k, price),
               {"clamp_planned_levels": True, "cycling_cost": 0.0})
              for price in ("winter_typical", "winter_moderate", "winter_narrow", "shoulder") for scale, k in SCALES.items()]
    return {name: solve(*args, **more) for name, args, more in cases[i::SHARDS]}


def taken(tree):
    """Every case in ``tree``, four processes at a time."""
    path = os.pathsep.join(str(Path(tree) / part) for part in ("tests/hastub", "tests", "custom_components"))

    def one(i):
        run = subprocess.run([sys.executable, str(HERE), "--shard", str(i)], cwd=tree, capture_output=True, text=True,
                             env={**os.environ, "PYTHONPATH": path})
        if run.returncode:
            raise SystemExit(f"shard {i}: {run.stderr[-1500:]}")
        return json.loads(run.stdout.splitlines()[-1])
    with ThreadPoolExecutor(4) as pool:
        return {name: row for part in pool.map(one, range(SHARDS)) for name, row in part.items()}


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--before")
    ask.add_argument("--after", default=str(repo_root(HERE)))
    ask.add_argument("--shard", type=int)
    args = ask.parse_args()
    if args.shard is not None:
        return print(json.dumps(shard(args.shard)))
    trees = {"before": taken(args.before), "after": taken(args.after)}
    names = [name for name, _ in houses()]
    for name in names:
        print(f"{name:45s}" + "".join(
            f" {scale} {tree} {rows[f'{name}|{scale}'][0] / rows[f'{name}|krona'][0]:.3f} {rows[f'{name}|{scale}'][1]:.2f} K h"
            for scale in SCALES for tree, rows in trees.items()))
    clamped = [name for name in trees["after"] if name.startswith("clamped")]
    moved = [name for name in trees["after"] if name.endswith("|krona") and trees["before"][name][3] != trees["after"][name][3]]
    print(f"RESULT krona_moved={len(moved)} of {len(names) + len(clamped) // len(SCALES)} {moved or ''}")
    for scale in ("euro", "yen"):
        for tree, rows in trees.items():
            ratio = [rows[f"{n}|{scale}"][0] / rows[f"{n}|krona"][0] for n in names]
            print(f"RESULT cost_{scale}_{tree}={min(ratio):.3f} {statistics.median(ratio):.3f} {max(ratio):.3f}")
            print(f"RESULT colder_{scale}_{tree}={max(rows[f'{n}|{scale}'][1] - rows[f'{n}|krona'][1] for n in names):.3f}")
            print(f"RESULT clamped_starts_{scale}_{tree}={sum(rows[n][2] - rows[n.split('|')[0] + '|krona'][2] for n in clamped if n.endswith(scale)):+d}")
    print(f"RESULT below_euro_added={max(trees['after'][f'{n}|euro'][1] - trees['before'][f'{n}|euro'][1] for n in names):.3f}")


if __name__ == "__main__":
    main()

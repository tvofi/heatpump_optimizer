#!/usr/bin/env python3
"""R13-SEAM-SOLVE-RECORD controls: every plan of two trees, field by field to the last bit, and what each solve costs.

The golden scenarios as tests/golden.py builds them, each tree's own copy, and ``cases``: every kind of house (zones, buffer
tank, valve mode, hot water, three zone groups) with a start, a month's peak and an export price, then one axis at a time over
them: milder days, emitters, a low supply ceiling, learned approach, learned people's heat, priced mode switches, minimum legs, whole runs, pins, caps, blocked channels, a second
source, each combi store. ``--step``-minute steps (30, or the product's own 15) over ``--hours``; the golden scenarios keep their own clock. Left out are
``solve_time_ms`` and ``_dhw_requirement``, which one tree keeps on the optimizer.

``outlets``, run only where ``--only`` names it, is a sample of houses under a low supply ceiling, for a change that sends a descent to
another of several minima: read its mean by kind, not one house. ``peaks``, likewise, houses billed on the mean of several hours whatever
their day. ``score`` is a plan's objective with the exact bill in place of the surrogate, one yardstick for both trees.

RESULT moved_<set>: plans with any published field that differs between the trees, and which fields; apart, those whose own counters alone differ.
RESULT score_by_kind: ``score`` of each kind of ``outlets`` and ``peaks`` house, after less before.
RESULT starts: compressor starts a plan makes (``runs.edge_count`` of the combined draw), the mean before and after, the most after, and the
houses that start more often than before, apart those whose start has a price: 0 is asked of the houses without one.
RESULT colder / tank_colder: the most K h any house spends further under its floor after than before.
RESULT cost_up: the most any plan's predicted cost rises, money; RESULT score_up: its ``score``.
RESULT cpu_ratio: process time of all solves, after over before, lowest of ``--repeats``; and per case the worst one.
RESULT thread_factor: the most process time a solve takes per second of wall clock; 1 where nothing beside the pinned thread computes.

Command:
  python3 dev/audit/harnesses/r13_solve_record.py --before <tree at the base> [--after <tree>] [--only <substring>] [--repeats 1] [--hours 12] [--step 30]
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

HERE = Path(__file__).resolve()
SHARDS = 32
BOOKKEEPING = {"work_spent", "_ranked_dhw_breach_cost"}  # what a solve counts about itself: no step of a plan reads either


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


def cases(steps):
    """(name, house options, optimizer config, solve inputs by name) of every generated case."""
    money = {"cycling_cost": 0.5, "peak_price_per_kw": 2.0, "pv_export_price": 0.3}

    def built(zones, tank, valve, dhw, **more):
        return {"two_zone": zones, "dhw": dhw, "buffer_tank_volume": tank, "mixing_valve_mode": valve, "dhw_enabled": dhw,
                "two_zone_mode": "on" if zones else "off", **more}

    for zones, tank, valve, dhw in itertools.product((False, True), (0.0, 500.0), ("none", "manual", "smart_read", "smart_write"), (False, True)):
        yield f"{2 if zones else 1} zone, {tank:.0f} l, {valve}, {'dhw' if dhw else 'no dhw'}", built(zones, tank, valve, dhw), money, {}
    for dhw in (False, True):
        yield f"three groups, {'dhw' if dhw else 'no dhw'}", built(False, 0.0, "none", dhw, groups=3), money, {}
    plain = [(f"{2 if z else 1} zone {'dhw' if d else 'no dhw'}", z, d) for z in (False, True) for d in (False, True)]
    for upper, lower, dhw in itertools.product(("radiators", "floor"), ("radiators", "floor"), (False, True)):
        for valve in ("none", "manual"):
            yield (f"emitters {upper}/{lower}, {valve}, {'dhw' if dhw else 'no dhw'}",
                   built(True, 500.0 if valve != "none" else 0.0, valve, dhw, upper_floor_emitter=upper, lower_floor_emitter=lower), money, {})
    stops = {"duty_switch_stop_probability": (0.3, 0.3), "duty_switch_off_seconds": (600.0, 600.0)}
    legs = {"mode_leg_heat_min_minutes": 30.0, "mode_leg_dhw_min_minutes": 30.0, "serves_duty_legs": True}
    half, sixth = steps // 2, steps // 6
    for name, zones, dhw in plain:
        house = built(zones, 0.0, "none", dhw)
        yield f"approach, {name}", house, money, {"approach": True}
        yield f"learned gains, {name}", house, money, {"gains": [0.2] * 6 + [0.6] * 3 + [0.3] * 7 + [0.8] * 6 + [0.4] * 2}
        yield f"no start price, {name}", house, {}, {}
        yield f"priced switch, {name}", house, {**money, **stops}, {}
        yield f"switch and legs, {name}", house, {**money, **stops, **legs}, {}
        yield f"clamped, {name}", house, {**money, "clamp_planned_levels": True}, {}
        yield f"space pins, {name}", house, money, {"space_pins": [None] * sixth + [0.0] * (2 * sixth) + [1.0] * 4 + [None] * (steps - 3 * sixth - 4)}
        yield f"power caps, {name}", house, money, {"power_caps_extra": [2.5] * half + [0.5] * 4 + [6.0] * (half - 4)}
        yield f"space blocked, {name}", house, money, {"space_blocked": True}
        yield f"off steps, {name}", house, money, {"off_steps": [False] * sixth + [True] * sixth + [False] * (steps - 2 * sixth)}
        yield f"second source, {name}", house, money, {"second_source": 4.0, "source_cost": 0.5}
        yield f"peaks above 3, {name}", house, {**money, "peak_distinct_days": False, "peak_threshold_kw": 1.0}, {}
        for outlet in (35.0, 30.0):
            yield f"outlet {outlet:.0f} C, {name}", built(zones, 0.0, "none", dhw, heat_pump_max_outlet_temp=outlet), money, {}
        for day in ("summer_cool", "winter_mild"):
            for valve in ("none", "manual"):
                yield f"{day}, {valve}, {name}", built(zones, 500.0 if valve != "none" else 0.0, valve, dhw), money, {"day": day}
        if dhw:
            yield f"dhw pins, {name}", house, money, {"dhw_pins": [None] * 2 + [0.0] * (2 * sixth) + [1.0] * 2 + [None] * (steps - 2 * sixth - 4)}
            yield f"dhw blocked, {name}", house, money, {"dhw_blocked": True}
    for store, zones, wood in itertools.product(("layered", "tank_in_tank"), (False, True), (False, True)):
        yield (f"combi {store}, {2 if zones else 1} zone{', wood coil' if wood else ''}",
               built(zones, 300.0, "manual", True, combi_store=store, dhw_tank_volume=200.0,
                     **({"wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0, "dhw_wood_coil_enabled": True} if wood else {})),
               money, {"wood": wood})


def outlets(steps):
    """The houses whose descents meet a low supply ceiling: three outlets, one and two zones, two days, eight shifts of the price curve."""
    money = {"cycling_cost": 0.5, "peak_price_per_kw": 2.0, "pv_export_price": 0.3}
    for outlet, zones, day, shift in itertools.product((28.0, 32.0, 35.0), (False, True), ("winter_cold", "winter_mild"), range(2, 24, 3)):
        yield (f"{outlet:.0f} C, {2 if zones else 1} zone, {day}/+{shift} h",
               {"two_zone": zones, "dhw": False, "buffer_tank_volume": 0.0, "mixing_valve_mode": "none", "dhw_enabled": False,
                "two_zone_mode": "on" if zones else "off", "heat_pump_max_outlet_temp": outlet}, money, {"day": day, "shift": shift})


def peaks(steps):
    """Houses billed on the mean of their highest hours whatever the day: one and two zones, hot water, k, a start price or none, a learned
    approach or none, a flat load beside the pump or an evening one."""
    for zones, dhw, count, start, load, day, approach in itertools.product(
            (False, True), (False, True), (2, 3, 5), (0.0, 0.5), ("flat", "evening"), ("winter_cold", "shoulder"), (False, True)):
        yield (f"{2 if zones else 1} zone {'dhw' if dhw else 'no dhw'}, {'start price' if start else 'no start price'}{', approach' if approach else ''}"
               f"/+k={count}, {load}, {day}",
               {"two_zone": zones, "dhw": dhw, "buffer_tank_volume": 0.0, "mixing_valve_mode": "none", "dhw_enabled": dhw, "two_zone_mode": "on" if zones else "off"},
               {"cycling_cost": start, "peak_price_per_kw": 60.0, "peak_threshold_kw": 2.0, "peak_count": count, "peak_distinct_days": False},
               {"day": day, "load": load, "approach": approach})


def drawn(result):
    """A published plan's combined draw, kW a step."""
    import numpy as np
    return np.asarray(result.power_schedule, dtype=float) + (np.asarray(result.dhw_power_schedule, dtype=float) if result.dhw_power_schedule else 0.0)


def exact_score(opt, result, n):
    """The objective of a published plan with the billed peak charge in place of the surrogate a solve reads it by."""
    import numpy as np
    from heatpump_optimizer import tariff
    if not opt.config.peak_price_per_kw > 0:
        return float(result.objective_value)
    draw = drawn(result)
    if draw.size != n:
        return float(result.objective_value)
    beside, bill = opt.config.baseline_load_array(n), opt._peak_billing(n, opt.config.dt_hours, result.timestamps[0] if result.timestamps else None)
    return float(result.objective_value) - float(tariff.peak_cost_batch(draw[None], beside, bill)[0]) + float(tariff.peak_cost(draw, beside, bill))


def plain(value):
    """``value`` as JSON keeps it, floats to the last bit."""
    import numpy as np
    from dataclasses import asdict, is_dataclass
    if is_dataclass(value) and not isinstance(value, type):
        return plain(asdict(value))
    if isinstance(value, dict):
        return {str(k): plain(v) for k, v in value.items()}
    if isinstance(value, np.ndarray):
        return plain(value.tolist())
    if isinstance(value, (list, tuple, set, frozenset, range)):
        return [plain(v) for v in value]
    if isinstance(value, np.generic):
        return plain(value.item())
    return value if isinstance(value, (int, float, str, bool, type(None))) else str(value)


def record(opt, result, spent, wall):
    """One plan's published fields, the process time it took and how far under its floors it runs."""
    from dataclasses import fields
    import numpy as np
    from heatpump_optimizer import runs
    fields_ = {f.name: plain(getattr(result, f.name)) for f in fields(result) if f.name not in ("solve_time_ms", "_dhw_requirement")}
    fields_["predictive_info"] = {k: v for k, v in (fields_.get("predictive_info") or {}).items() if k != "solve_time_ms"}
    airs = list(result.zone_temps.values()) if result.zone_temps else (
        [result.upper_temp_trajectory, result.lower_temp_trajectory] if opt.model.params.several_zones else [result.room_temp_trajectory])
    dt = opt.config.dt_hours
    under = max(float(np.sum(np.maximum(0.0, opt.config.min_temp - np.asarray(air, dtype=float)[1:])) * dt) for air in airs)
    tank = result.dhw_temp_trajectory
    cold = float(np.sum(np.maximum(0.0, opt.model.params.dhw_min_temp - np.asarray(tank, dtype=float)[1:])) * dt) if tank else 0.0
    return {"fields": fields_, "cpu": spent, "wall": wall, "under": under, "cold": cold, "score": exact_score(opt, result, opt.config.n_steps),
            "starts": runs.edge_count(drawn(result)), "priced": opt.config.start_price > 0}


def solve(steps, options, config, given, step=30):
    """One generated case in the tree this process runs in."""
    from dataclasses import replace
    from datetime import datetime

    import numpy as np
    from heatpump_optimizer import runs
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    from heatpump_optimizer.valve_store import SecondSource
    from heatpump_optimizer.zone_groups import ZoneGroupSpec
    from profiles import house, prices, solve_inputs, weather

    options, given = dict(options), dict(given)
    groups, start, half = options.pop("groups", 0), datetime(2026, 1, 15), slice(None, None, step // 15)
    params = ThermalParameters.from_config(house(**options))
    if groups:
        params = replace(params, zone_groups=tuple(ZoneGroupSpec(f"g{i}", f"g{i}", thermal_mass_kwh_per_k=2.0) for i in range(groups)))
    if "gains" in given:
        params = replace(params, internal_gains_profile=given.pop("gains"))
    opt = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig(
        horizon_hours=steps * step / 60, time_step_minutes=step, target_temp=21.0, min_temp=19.0, max_temp=23.0, **config))
    out, wind, rain, sun = (np.asarray(series)[half][:steps] for series in weather(given.pop("day", "winter_cold"), start))
    approach, wood, shift = given.pop("approach", False), given.pop("wood", False), given.pop("shift", 0)
    load = given.pop("load", None)
    if load:
        opt.config.baseline_load_kw = np.where(np.arange(steps) * step // 60 % 24 == 18, 4.0, 0.4) if load == "evening" else np.full(steps, 0.5)
    for name in ("space_pins", "dhw_pins"):
        if name in given:
            given[name] = np.array([np.nan if v is None else v for v in given[name]], dtype=float)
    if "power_caps_extra" in given:
        given["power_caps_extra"] = np.array(given["power_caps_extra"])
    if "off_steps" in given:
        given["off_steps"] = np.array(given["off_steps"])
    if "second_source" in given:
        given["second_source"] = SecondSource(capacity_kw=np.full(steps, given["second_source"]), design_spread_k=5.0)
        given["source_cost"] = np.full(steps, given["source_cost"])
    inputs = solve_inputs(
        initial_state=ThermalState(
            room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(out[0]), upper_floor_temperature=21.0,
            lower_floor_temperature=21.0, dhw_temperature=50.0, buffer_tank_temperature=40.0, **({"wood_tank_temperature": 60.0} if wood else {})),
        prices=np.roll(np.asarray(prices("winter_typical", start)), 4 * shift)[half][:steps], outdoor_temps=out, wind_speeds=wind, precipitation=rain,
        solar_radiation=sun, start_time=start, **given)
    if approach:
        inputs = replace(inputs, approach=runs.Approach(np.array([3.0, 2.5]), np.array([1.0]), 0.0, 0.5))
    began, clock = time.process_time(), time.perf_counter()
    result = opt.optimize(inputs=inputs)
    return record(opt, result, time.process_time() - began, time.perf_counter() - clock)


def golden_case(name):
    """One golden scenario in the tree this process runs in, its result taken whole."""
    import golden
    from heatpump_optimizer.optimizer import HeatPumpOptimizer
    taken, whole = [], HeatPumpOptimizer.optimize

    def kept(self, *args, **more):
        began, clock = time.process_time(), time.perf_counter()
        result = whole(self, *args, **more)
        taken.append(record(self, result, time.process_time() - began, time.perf_counter() - clock))
        return result
    HeatPumpOptimizer.optimize = kept
    try:
        golden.capture(name, golden.SCENARIOS[name])
    finally:
        HeatPumpOptimizer.optimize = whole
    return taken[0]


def listed(only, steps):
    import golden
    return [*(("golden", name, None) for name in golden.SCENARIOS if only in f"golden {name}"),
            *(("houses", name, rest) for name, *rest in cases(steps) if only in f"houses {name}"),
            *(("peaks", name, rest) for name, *rest in peaks(steps) if only and only in f"peaks {name}"),
            *(("outlets", name, rest) for name, *rest in outlets(steps) if only and only in f"outlets {name}")]


def shard(i, only, steps, step):
    """{"<set>|<case>": record} of every ``SHARDS``-th case from ``i``; a case that raises is its message."""
    import logging
    logging.disable(logging.CRITICAL)
    out = {}
    for kind, name, rest in listed(only, steps)[i::SHARDS]:
        try:
            out[f"{kind}|{name}"] = golden_case(name) if kind == "golden" else solve(steps, *rest, step)
        except Exception as err:  # noqa: BLE001 - the two trees are compared on what they raise too
            out[f"{kind}|{name}"] = {"fields": {"raised": f"{type(err).__name__}: {err}"}, "cpu": 0.0, "under": 0.0, "cold": 0.0}
    return out


def taken(tree, only, jobs, hours, step):
    """Every case in ``tree``, ``jobs`` processes at a time."""
    path = os.pathsep.join(str(Path(tree) / part) for part in ("tests/hastub", "tests", "custom_components"))

    def one(i):
        run = subprocess.run([sys.executable, str(HERE), "--shard", str(i), "--only", only, "--hours", str(hours), "--step", str(step)], cwd=tree, capture_output=True, text=True,
                             env={**os.environ, "PYTHONPATH": path})
        if run.returncode:
            raise SystemExit(f"shard {i}: {run.stderr[-1500:]}")
        return json.loads(run.stdout.splitlines()[-1])
    with ThreadPoolExecutor(jobs) as pool:
        return {name: row for part in pool.map(one, range(SHARDS)) for name, row in part.items()}


def same(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--before")
    ask.add_argument("--after", default=str(repo_root(HERE)))
    ask.add_argument("--only", default="")
    ask.add_argument("--repeats", type=int, default=1)
    ask.add_argument("--jobs", type=int, default=4)
    ask.add_argument("--keep-after", help="as --keep, for the after side")
    ask.add_argument("--hours", type=int, default=12)
    ask.add_argument("--step", type=int, default=30, choices=(15, 30))
    ask.add_argument("--keep", help="read the before side from this file, or write it there")
    ask.add_argument("--shard", type=int)
    args = ask.parse_args()
    if args.shard is not None:
        return print(json.dumps(shard(args.shard, args.only, args.hours * 60 // args.step, args.step)))
    sides, cpu = {}, {"before": [], "after": []}
    for _ in range(args.repeats):
        for side, tree, keep in (("before", args.before, args.keep), ("after", args.after, args.keep_after)):
            if keep and Path(keep).is_file():
                rows = {k: v for k, v in json.loads(Path(keep).read_text()).items() if args.only in k.replace("|", " ")}
            else:
                rows = taken(tree, args.only, args.jobs, args.hours, args.step)
                if keep:
                    Path(keep).write_text(json.dumps(rows))
            sides[side] = rows
            cpu[side].append({k: v["cpu"] for k, v in rows.items()})
    before, after = sides["before"], sides["after"]
    if not after:
        raise SystemExit(f"no case is named by --only {args.only!r}")
    for kind in ("golden", "houses", "outlets", "peaks"):
        names = [n for n in after if n.startswith(kind + "|")]
        moved = {n: [f for f in {**before[n]["fields"], **after[n]["fields"]}
                     if not same(before[n]["fields"].get(f), after[n]["fields"].get(f))] for n in names}
        book = sum(bool(f) and set(f) <= BOOKKEEPING for f in moved.values())
        moved = {n: f for n, f in moved.items() if set(f) - BOOKKEEPING}
        for n, which in moved.items():
            b, a = before[n], after[n]
            print(f"  {n}: {', '.join(which)[:300]}\n      cost {b['fields'].get('predicted_cost')} -> {a['fields'].get('predicted_cost')}, "
                  f"objective {b['fields'].get('objective_value')} -> {a['fields'].get('objective_value')}, "
                  f"under {b['under']:.3f} -> {a['under']:.3f} K h, tank {b['cold']:.3f} -> {a['cold']:.3f} K h")
        print(f"RESULT moved_{kind}={len(moved)} of {len(names)}; bookkeeping alone in {book}")
        print(f"RESULT raised_{kind}={sum('raised' in after[n]['fields'] for n in names)} after, "
              f"{sum('raised' in before[n]['fields'] for n in names)} before")

    groups: dict[str, list[float]] = {}
    for n in (n for n in after if n.startswith(("outlets|", "peaks|"))):
        for kind in (n.split("/+")[0], f"{n.split('|')[0]}|all"):
            groups.setdefault(kind, []).append(after[n]["score"] - before[n]["score"])
    for name, by in groups.items():
        print(f"RESULT score_by_kind {name}: mean {sum(by) / len(by):+.4f}, {min(by):+.4f} to {max(by):+.4f}, "
              f"worse {sum(d > 1e-3 for d in by)} better {sum(d < -1e-3 for d in by)} of {len(by)}")

    def rise(key):
        return max((float(after[n]["fields"].get(key, 0.0)) - float(before[n]["fields"].get(key, 0.0)) for n in after), default=0.0)
    for priced in (False, True):
        pairs = [(before[n]["starts"], after[n]["starts"], n) for n in after if after[n].get("priced") is priced and "starts" in before[n]]
        up = sorted((a - b, n) for b, a, n in pairs if a > b)
        print(f"RESULT starts{'_priced' if priced else ''}: mean {sum(p[0] for p in pairs) / max(len(pairs), 1):.2f} -> {sum(p[1] for p in pairs) / max(len(pairs), 1):.2f}, "
              f"most {max((p[1] for p in pairs), default=0)}, more in {len(up)} of {len(pairs)}{f', by {up[-1][0]} at {up[-1][1]}' if up else ''}")
    print(f"RESULT colder={max(after[n]['under'] - before[n]['under'] for n in after):.4f}")
    print(f"RESULT tank_colder={max(after[n]['cold'] - before[n]['cold'] for n in after):.4f}")
    print(f"RESULT cost_up={rise('predicted_cost'):.4f}")
    print(f"RESULT score_up={max(after[n]['score'] - before[n]['score'] for n in after):.4f}")
    low = {side: {n: min(run[n] for run in runs_) for n in after} for side, runs_ in cpu.items()}
    ratio = sorted((low["after"][n] / max(low["before"][n], 1e-3), n) for n in after)
    print(f"RESULT cpu_ratio={sum(low['after'].values()) / max(sum(low['before'].values()), 1e-9):.3f} "
          f"median {ratio[len(ratio) // 2][0]:.3f} worst {ratio[-1][0]:.3f} ({ratio[-1][1]})")
    print(f"RESULT thread_factor={max(r['cpu'] / max(r['wall'], 1e-9) for rows in (before, after) for r in rows.values()):.3f}")


if __name__ == "__main__":
    main()

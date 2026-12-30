#!/usr/bin/env python3
"""R12-SIMPLIFY-P09: followed-plant and D12 matrix checks for P09 against another tree's solver.

    python3 dev/audit/harnesses/r12_simplify_p09.py [--tree DIR] [--rows SET|a,b] [--seeds 0,1,2] [--loop LOSS]
        [--every MIN] [--learn DAYS]

Metric: per row and price draw, with ``--loop LOSS``, a day re-planned every ``--every`` minutes
(default the product's ``DEFAULT_OPTIMIZATION_INTERVAL`` = 30 min, 2 steps; max 120 min, 8 steps; never 3 h)
by a new optimizer from a house that loses ``LOSS`` times the plan's figure with as much less mass,
stepped at five minutes from a 48 h thermostat-settled start (combi store reset to ``store_c`` after settle).
The single number is the bill (space + DHW power) plus comfort terms at the product's weights plus missed
hot water plus compressor starts at ``start_price``, less priced end-of-day store heat. ``missed_hot_water``,
``breach``, ``min_room``, ``min_dhw`` and ``starts`` are always printed separately so hot-water or hard-limit
failures are never hidden inside money. Without ``--loop``, the shipped plan's own objective, solve time and
``missed_hot_water``.
``--rows d12`` runs every row of the covering array (single-zone and multi-zone), every combi row, both
direct-slab rows and zone-group overlays per plant kind, printing every population axis level as REACHED,
INERT or UNREACHED.
Each row passes ``compressor_modulation``, ``compressor_cycling_cost``, ``dhw_enabled`` and its plant keys
through the stored config and asserts the tree reads them.
Perturbation: ``--tree`` a worktree of the base (e.g. P08 head ``f6ffcce2a1``); ``out35_*``, ``dhw_*`` and
``combi_*`` exercise M03's removal of ``free_batch`` across direct ceilings, hot water and combi stores.
Null: draw 0 uses exact prices; other draws move each quarter-hour price by 1e-6 so the draws' spread measures
solver noise. ``free_*`` rows price no start.
"""
from __future__ import annotations

import os

for _threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_threads, "1")
import argparse
import dataclasses
import functools
import importlib.util
import sys
import time
from dataclasses import fields, replace
from datetime import datetime, timedelta
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))
import r12_simplify_p08 as p08  # noqa: E402

TWO = {"two_zone": True}
VALVE = dict(p08.VALVE)
COMBI = dict(p08.COMBI)
OUT35 = {"mixing_valve_mode": "none", "heat_pump_max_outlet_temp": 35.0}
PLANTS = {"one": {}, "two": TWO, "one_valve": VALVE, "two_valve": {**TWO, **VALVE}}
DAYS = {"cold": ("winter_typical", "winter_cold"), "mild": ("flat", "winter_mild"), "shoulder": ("shoulder", "shoulder")}
STARTS = {"clamped": (0.0, True), "wear1": (1.0, False), "wear3": (3.0, True)}

#: name: (price_profile, weather_profile, hot, plant_figures, cycling_cost, clamp_levels)
ROW_SETS: dict[str, dict[str, tuple]] = {
    "priced": (
        {f"{s}_{p}_{d}": (*day, False, figures, *start)
         for s, start in STARTS.items() for p, figures in PLANTS.items() for d, day in DAYS.items()}
        | {f"free_two_{d}": (*day, False, TWO, 0.0, False) for d, day in DAYS.items()}
    ),
    "out35": {
        "out35_one_cold_nodhw": ("winter_typical", "winter_cold", False, OUT35, 0.0, False),
        "out35_two_cold_nodhw": ("winter_typical", "winter_cold", False, {**TWO, **OUT35}, 0.0, False),
        "out35_one_mild_nodhw": ("flat", "winter_mild", False, OUT35, 0.0, False),
        "out35_clamped_one_cold_nodhw": ("winter_typical", "winter_cold", False, OUT35, 0.0, True),
        "out35_wear1_one_cold_nodhw": ("winter_typical", "winter_cold", False, OUT35, 1.0, False),
    },
    "dhw": {
        "dhw_free_one_cold": ("winter_typical", "winter_cold", True, {}, 0.0, False),
        "dhw_free_two_cold": ("winter_typical", "winter_cold", True, TWO, 0.0, False),
        "dhw_clamped_one_cold": ("winter_typical", "winter_cold", True, {}, 0.0, True),
        "dhw_wear1_one_cold": ("winter_typical", "winter_cold", True, {}, 1.0, False),
        "dhw_wear3_one_shoulder": ("shoulder", "shoulder", True, {}, 3.0, True),
        "dhw_clamped_two_valve_cold": ("winter_typical", "winter_cold", True, {**TWO, **VALVE}, 0.0, True),
        "dhw_out35_one_cold": ("winter_typical", "winter_cold", True, OUT35, 0.0, False),
        "dhw_out35_two_cold": ("winter_typical", "winter_cold", True, {**TWO, **OUT35}, 0.0, False),
        "dhw_wear1_out35_one_cold": ("winter_typical", "winter_cold", True, OUT35, 1.0, False),
    },
    "combi": {
        "combi_direct_35": ("winter_typical", "winter_cold", True, {**COMBI, "topology_layout": "valve_upper_direct_slab", "store_c": 35.0}, 0.0, False),
        "combi_direct_55": ("winter_typical", "winter_cold", True, {**COMBI, "topology_layout": "valve_upper_direct_slab", "store_c": 55.0}, 0.0, False),
        "combi_valve_35": ("winter_typical", "winter_cold", True, {**COMBI, "store_c": 35.0}, 0.0, False),
        "combi_valve_55": ("winter_typical", "winter_cold", True, {**COMBI, "store_c": 55.0}, 0.0, False),
        "combi_direct_35_mild": ("winter_typical", "winter_mild", True, {**COMBI, "topology_layout": "valve_upper_direct_slab", "store_c": 35.0}, 0.0, False),
        "combi_wear1_direct_35": ("winter_typical", "winter_cold", True, {**COMBI, "topology_layout": "valve_upper_direct_slab", "store_c": 35.0}, 1.0, False),
        "combi_clamped_valve_35": ("winter_typical", "winter_cold", True, {**COMBI, "store_c": 35.0}, 0.0, True),
        "combi_one_35": ("winter_typical", "winter_cold", True, {k: v for k, v in {**COMBI, "store_c": 35.0}.items() if k != "two_zone"}, 0.0, False),
    },
}
ROW_SETS["focus"] = {
    k: ROW_SETS[group][k]
    for group, keys in (
        ("priced", ("clamped_one_mild", "wear3_one_shoulder", "wear1_one_cold", "free_two_cold")),
        ("out35", ("out35_one_cold_nodhw", "out35_two_cold_nodhw")),
        ("dhw", ("dhw_free_one_cold", "dhw_clamped_one_cold", "dhw_wear1_one_cold", "dhw_out35_one_cold", "dhw_out35_two_cold", "dhw_clamped_two_valve_cold")),
        ("combi", ("combi_direct_35", "combi_valve_35", "combi_wear1_direct_35", "combi_one_35")),
    )
    for k in keys
}
ROWS = {name: row for group in ("priced", "out35", "dhw", "combi") for name, row in ROW_SETS[group].items()}


def stored_for(name: str) -> dict:
    from profiles import house

    _px, _wx, hot, own, cycling_cost, clamp = ROWS[name]
    figures = {k: v for k, v in own.items() if k != "store_c"}
    stored = house(**figures)
    stored["dhw_enabled"] = hot
    stored["compressor_cycling_cost"] = cycling_cost
    stored["compressor_modulation"] = "on_off" if clamp else "modulating"
    return stored


@functools.lru_cache(maxsize=None)
def proven(name: str) -> None:
    """Exit unless every row setting changes what the tree reads from the stored config."""
    from heatpump_optimizer import optimizer as om
    from heatpump_optimizer.entry_config import EntryConfig
    from profiles import house

    _px, _wx, hot, own, cycling_cost, clamp = ROWS[name]
    full = stored_for(name)
    check_keys = [k for k in own if k != "store_c"] + ["dhw_enabled", "compressor_cycling_cost", "compressor_modulation"]
    for key in check_keys:
        if key == "compressor_modulation":
            alt = {**full, key: "modulating" if clamp else "on_off"}
        elif key == "compressor_cycling_cost":
            alt = {**full, key: cycling_cost + 2.5}
        elif key == "dhw_enabled":
            alt = {**full, key: not hot}
        elif key not in full:
            alt = house(**{k: v for k, v in own.items() if k != key and k != "store_c"})
            alt["dhw_enabled"] = hot
            alt["compressor_cycling_cost"] = cycling_cost
            alt["compressor_modulation"] = "on_off" if clamp else "modulating"
        else:
            val = full[key]
            alt = {k: v for k, v in full.items() if k != key}
            if alt == full or (
                om.ThermalParameters.from_config(alt) == om.ThermalParameters.from_config(full)
                and om.OptimizationConfig.from_mapping(alt) == om.OptimizationConfig.from_mapping(full)
            ):
                alt_val = (not val) if isinstance(val, bool) else val * 2 + 1 if isinstance(val, (int, float)) else ("manual" if val == "none" else "none")
                alt = {**full, key: alt_val}
        changed = any(
            read(full) != read(alt)
            for read in (om.ThermalParameters.from_config, om.OptimizationConfig.from_mapping, EntryConfig.from_mapping)
        )
        if not changed:
            raise SystemExit(f"row {name}: the tree does not read {key}")


def build(name: str, seed: int):
    import numpy as np
    from heatpump_optimizer import duty_switch, optimizer as om
    from heatpump_optimizer.dhw_learning import DhwProfileLearner
    from heatpump_optimizer.entry_config import EntryConfig
    from profiles import prices, solve_inputs, weather

    proven(name)
    price, wx, hot, figures, cycling_cost, clamp = ROWS[name]
    start = datetime(2026, 4, 15) if price == "shoulder" else datetime(2026, 1, 15)
    series = (np.full(96, wx), np.zeros(96), np.zeros(96), np.zeros(96)) if isinstance(wx, float) else weather(wx, start)
    paid = prices(price, start) * p08.drawn(seed)
    stored = stored_for(name)
    entry_cfg = EntryConfig.from_mapping(stored)
    params = om.ThermalParameters.from_config(stored)
    params.dhw_hourly_draw_pattern = DhwProfileLearner.normalize_profile(None, params.dhw_hourly_draw_pattern)
    config = replace(
        om.OptimizationConfig.from_mapping(stored),
        cycling_cost=entry_cfg.compressor_cycling_cost,
        **duty_switch._fields(None, entry_cfg),
    )
    assert params.dhw_enabled == hot, f"{name}: dhw_enabled {params.dhw_enabled} != {hot}"
    assert config.cycling_cost == cycling_cost, f"{name}: cycling_cost {config.cycling_cost} != {cycling_cost}"
    assert config.clamp_planned_levels == clamp, f"{name}: clamp_planned_levels {config.clamp_planned_levels} != {clamp}"
    expected_start_price = om.CLAMPED_DEFAULT_START_PRICE if (clamp and not cycling_cost > 0) else cycling_cost
    assert config.start_price == expected_start_price, f"{name}: start_price {config.start_price} != {expected_start_price}"
    if "heat_pump_max_outlet_temp" in figures:
        assert params.pump_max_outlet_c == figures["heat_pump_max_outlet_temp"], f"{name}: pump_max_outlet_c mismatch"
    tank = figures.get("store_c")
    state = om.ThermalState(
        room_temperature=21.0, slab_temperature=22.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
        buffer_tank_temperature=tank or 35.0, dhw_temperature=tank or 48.0, outdoor_temperature=float(series[0][0]))
    out, wind, rain, sun = series
    return om.HeatPumpOptimizer(om.ThermalModel(params), config), solve_inputs(
        initial_state=state, prices=paid, outdoor_temps=out, wind_speeds=wind, precipitation=rain, solar_radiation=sun,
        start_time=start)


def followed(name: str, seed: int, loss: float, every: int, learn: int) -> dict[str, float | int]:
    """Follow a day at ``every`` minutes (30..120, multiple of 15) from a settled start under the 25 Dec single-number rule."""
    import numpy as np
    from heatpump_optimizer import optimizer as om, thermal_model as tm, zone_solver as zs
    from heatpump_optimizer.dhw_planner import hot_water_breach_cost

    if not 10 <= every <= 120 or every % 15:
        raise ValueError(f"interval {every} min outside allowed 10..120 min (multiple of 15)")
    step_count = every // 15
    first, inputs = build(name, seed)
    p, config, day, hot = first.model.params, first.config, inputs.forecast, first.model.params.dhw_enabled
    lost = {"house_heat_loss_scale": p.house_heat_loss_scale * loss}
    lost.update({side: getattr(p, side) / loss for side in ("upper_floor_thermal_mass", "lower_floor_thermal_mass")})
    own = replace(p, **lost)
    plant = om.ThermalModel(own)
    state, last, believed = p08.settled(plant, p, config, inputs, learn or 2, every, bool(learn))
    if tank_c := ROWS[name][3].get("store_c"):
        state = replace(state, buffer_tank_temperature=tank_c, dhw_temperature=tank_c)
    running = bool(tm.planned_draws_run([last])[0])
    starts = 0
    power, air, comfort, need, tank = [], [], [], [], []
    min_room, min_dhw = float("inf"), float("inf")
    for at in range(0, 96, step_count):
        k = min(step_count, 96 - at)
        ahead = replace(day, **{f.name: np.roll(x, -at) for f in fields(day)
                                if isinstance(x := getattr(day, f.name), np.ndarray) and x.shape == (96,)})
        when = inputs.start_time + timedelta(hours=at / 4)
        opt, bounds = om.HeatPumpOptimizer(om.ThermalModel(believed), config), []
        real = opt._build_comfort_bounds
        opt._build_comfort_bounds = lambda *a, **kw: (bounds.append(real(*a, **kw)), bounds[-1])[1]
        plan = opt.optimize(inputs=replace(
            inputs, state=replace(state, dhw_charge_under_way=running), compressor_running=running, forecast=ahead,
            start_time=when))
        space = np.asarray(plan.power_schedule[:k], dtype=float)
        water = np.asarray(plan.dhw_power_schedule[:k], dtype=float) if hot else np.zeros(k)
        step_on = tm.planned_draws_run(space, water)
        for on in step_on:
            if on and not running:
                starts += 1
            running = bool(on)
        start, states = state, p08.walked(plant, state, space, water, ahead, when)
        state = states[-1]
        if learn and not water.any():
            believed = p08.learned(believed, start, state, float(np.mean(space)), ahead, k, when)
        power.extend(space + water)
        for s in states[2::3]:
            z_air = zs.zone_state(own, s)[0]
            air.append(z_air)
            min_room = min(min_room, min(z_air))
            if hot:
                min_dhw = min(min_dhw, float(s.dhw_temperature))
        comfort.extend(np.atleast_2d(np.asarray(x, dtype=float))[:, :k] for x in bounds[0][:3])
        if hot:
            tank.extend([] if tank else [start.dhw_temperature])
            tank.extend(s.dhw_temperature for s in states[2::3])
            required = opt._dhw_requirement
            need.extend(np.asarray(getattr(required, "owed", required), dtype=float)[:k])
    tracks = np.array(air).T
    target, low, high = (np.broadcast_to(np.concatenate(comfort[j::3], axis=1), tracks.shape) for j in range(3))
    breach, pull = zs.comfort_terms(
        tracks[None], (target, low, high, np.maximum((high - low) / 2.0, 1e-6)), zs.zone_table(p), config.comfort_weight,
        (om._COMFORT_FLOOR_L1, om._COMFORT_PULL))
    out = float(np.mean(day.outdoor_temps))
    caps = zs.zone_caps(own, float(target[0, -1]), out)
    held = zs.stored_heat_kwh(own, state, caps) + own.buffer_is_store * own.buffer_tank_thermal_mass * state.buffer_tank_temperature
    missed, water_kwh = 0.0, 0.0
    if hot:
        missed = float(hot_water_breach_cost(np.array(need), np.array(tank), day.prices) * config.price_weight)
        if own.dhw_store.combi:
            held += (own.dhw_store.capacity_kwh_per_c - own.buffer_is_store * own.buffer_tank_thermal_mass) * state.buffer_tank_temperature
        else:
            water_kwh = own.dhw_tank_thermal_mass * state.dhw_temperature / plant.compute_cop_dhw(out, own.dhw_setpoint)
    bill = float(0.25 * day.prices @ np.array(power))
    end_credit = float((held / plant.compute_cop(out) + water_kwh) * om._refill_price(day.prices))
    score = bill + float(breach[0]) + float(pull[0]) + missed + starts * config.start_price - end_credit
    return {
        "score": score, "bill": bill, "breach": float(breach[0]), "pull": float(pull[0]),
        "missed_hot_water": missed, "starts": starts, "end_credit": end_credit,
        "min_room": min_room, "min_dhw": min_dhw if hot else float("nan"),
        "loss_scale": believed.house_heat_loss_scale,
    }


@functools.lru_cache(maxsize=None)
def matrix():
    """All covering-array rows (single-zone and multi-zone), all combi rows, direct-slab rows, and zone-group overlays."""
    import harness, profiles  # noqa: F401,E401
    from heatpump_optimizer import const, thermal_model as tm
    from heatpump_optimizer.zone_groups import serialize_zone_groups

    saved, here = list(sys.path), Path(__file__).resolve().parents[3]
    spec = importlib.util.spec_from_file_location("generality_matrix", here / "tests" / "generality_matrix.py")
    gm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gm)
    axes, _totals, objective = gm.load_population(here)
    sys.path[:] = saved
    array = gm.generate_covering_array(axes)

    def built(levels, plant=None):
        return tm.ThermalParameters.from_config(p08.stored_row(gm, objective, levels, plant))

    rows = {f"d12_{i:02d}": (row, None, 20.0) for i, row in enumerate(array)}
    half = gm.row_to_config({**array[0], "two_zone_mode": const.TWO_ZONE_MODE_ON}, objective)
    floors = {k: half[k] for k in (const.CONF_UPPER_FLOOR_HEAT_LOSS, const.CONF_LOWER_FLOOR_HEAT_LOSS)}

    def sized(plant):
        return {**plant, **{k: v for k, v in floors.items() if k in plant}}

    for i, (_name, plant, since) in enumerate(gm.combi_rows()):
        rows[f"d12c_{i:02d}"] = (array[0], sized(plant), since)
    slab = {const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB, const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON,
            **gm.TWO_ZONE_KEYS, const.CONF_MIXING_VALVE_MODE: "manual", const.CONF_WOOD_TANK_TOP_ENTITY: None}
    for rname, water in (("d12l_hot", True), ("d12l_nohot", False)):
        plant = sized({**slab, const.CONF_DHW_ENABLED: water})
        params = built(array[0], plant)
        assert params.topology_layout == const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB and params.dhw_enabled == water, rname
        rows[rname] = (array[0], plant, 20.0)
    grouped = {"zone_groups": serialize_zone_groups(p08.groups("pair", 2))}
    kinds = set()
    for i, row in enumerate(array):
        if built(row).several_zones:
            params = built(row, grouped)
            assert params.nzone_active, i
            kind = (params.mixing_valve_mode, params.topology_layout, params.buffer_is_store, params.dhw_store.combi, params.dhw_enabled)
            if kind not in kinds:
                kinds.add(kind)
                rows[f"d12g_{i:02d}"] = (row, grouped, 20.0)
    return gm, objective, rows, axes, array


def reached() -> None:
    """Print every population axis level as REACHED, INERT or UNREACHED across all P09 matrix rows."""
    from heatpump_optimizer import const, optimizer as om, thermal_model as tm

    gm, objective, rows, axes, _array = matrix()
    taken = ("target_temp", "min_temp", "max_temp", "comfort_temp_day", "comfort_temp_night", "day_start_hour",
             "day_end_hour", "price_weight", "comfort_weight", "clamp_planned_levels")
    whole = tuple(f.name for f in dataclasses.fields(om.OptimizationConfig) if f.init)

    @functools.lru_cache(maxsize=None)
    def read(name: str, axis: str = "", level: str = "", config_fields: tuple = taken) -> tuple:
        levels, plant, _since = rows[name]
        levels = {**levels, axis: level} if axis else levels
        cfg = p08.stored_row(gm, objective, levels, plant)
        config = om.OptimizationConfig.from_mapping(cfg)
        return (repr(tm.ThermalParameters.from_config(cfg)), tuple(getattr(config, f) for f in config_fields),
                levels["price_shape"], levels["climate"])

    def carries(name: str, axis: str, level: str) -> bool:
        levels, plant, _since = rows[name]
        if axis == "layout":
            return tm.ThermalParameters.from_config(p08.stored_row(gm, objective, levels, plant)).topology_layout == level
        keys = (getattr(const, axis),) if axis.startswith("CONF_") else gm.OPTION_AXIS_KEYS.get(axis, ())
        if plant and any(key in plant for key in keys):
            value = plant[next(key for key in keys if key in plant)]
            return level == (("present" if value else "absent") if axis.startswith("CONF_") else value)
        return levels[axis] == level and any(read(name, axis, x) != read(name) for x in axes[axis])

    every = {(a, x) for a in axes for x in axes[a]}
    inert = sorted(a for a in axes if all(read(n, a, x, whole) == read(n, config_fields=whole) for n in rows for x in axes[a]))
    hit = {(a, x): [n for n in rows if carries(n, a, x)] for a, x in sorted(every) if a not in inert}
    for (axis, level), names in hit.items():
        if names:
            print(f"REACHED {axis}={level} {','.join(names)}")
    for axis in inert:
        print(f"INERT {axis} ({','.join(axes[axis])})")
    unreached = [pair for pair, names in hit.items() if not names]
    for axis, level in unreached:
        if axis == "layout" and not any(const.topology_layout_valid(level, two_zone=z, throttling=t, wood_probe=w)
                                        for z in (False, True) for t in (False, True) for w in (False, True)):
            why = "topology_layout_valid accepts it for no plant"
        elif all(read(n, axis, level) == read(n) for n in rows) and any(
                read(n, axis, level, whole) != read(n, config_fields=whole) for n in rows):
            why = "the configuration execute_row builds drops what it sets"
        else:
            why = "no row's solve reads it"
        print(f"UNREACHED {axis}={level} {why}")
    counted = [{p for p, names in hit.items() if names}, {(a, x) for a in inert for x in axes[a]}, set(unreached)]
    assert set().union(*counted) == every and sum(map(len, counted)) == len(every), "a level is missing or counted twice"
    print(f"LEVELS {len(every)}: reached {len(counted[0])}, inert {len(counted[1])}, unreached {len(counted[2])}; "
          f"rows {len(rows)}", flush=True)


def matrix_plan(name: str, seed: int):
    import profiles
    from heatpump_optimizer import optimizer as om

    gm, objective, rows, _axes, _array = matrix()
    levels, plant, since = rows[name]
    plans = []

    class Kept(om.HeatPumpOptimizer):
        def optimize(self, *, inputs):
            plans.append(super().optimize(inputs=inputs))
            return plans[-1]

    gm.HeatPumpOptimizer, gm.prices = Kept, lambda *a: profiles.prices(*a) * p08.drawn(seed)
    try:
        ok, detail, _refused = gm.execute_row(
            0, levels, objective, horizon_h=24.0, step_min=15, plant=plant, since_h=since)
        ok = ok or detail == "plant_without_a_combi_store"
    except Exception as exc:
        ok, detail = False, f"unhandled {type(exc).__name__}: {exc}"
    return (plans[-1] if plans else None), "" if ok else detail


def minutes(text: str) -> int:
    value = int(text)
    if not 10 <= value <= 120 or value % 15:
        raise argparse.ArgumentTypeError("10..120 minutes, a multiple of the plan's 15")
    return value


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--rows", default="focus")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--loop", type=float)
    ap.add_argument("--every", type=minutes, help="minutes between plans (10..120, multiple of 15); default tree's own interval")
    ap.add_argument("--learn", type=int, default=0, metavar="DAYS")
    args = ap.parse_args()
    asked_list = args.rows.split(",")
    if args.loop and any(r == "d12" or r.startswith("d12") for r in asked_list):
        ap.error("the d12 rows are single plans: no --loop")
    for part in ("tests", "custom_components", "tests/hastub"):
        sys.path.insert(0, str(Path(args.tree).resolve() / part))
    from heatpump_optimizer import const

    every = args.every or const.DEFAULT_OPTIMIZATION_INTERVAL
    cpu, wall = time.process_time(), time.perf_counter()
    names: list[str] = []
    for asked in asked_list:
        if asked == "d12":
            names.extend(matrix()[2])
        elif asked == "all":
            names.extend(ROWS)
        elif asked in ROW_SETS:
            names.extend(ROW_SETS[asked])
        else:
            names.append(asked)
    if "d12" in asked_list:
        reached()
    for name in names:
        if name.startswith("d12"):
            levels, plant, since = matrix()[2][name]
            over = {k: v for k, v in (plant or {}).items() if k != "zone_groups"}
            print(f"ROW {name} " + " ".join(f"{a}={x}" for a, x in sorted(levels.items()))
                  + (f" overlay={over} groups={bool(plant.get('zone_groups'))} since_h={since}" if plant else ""), flush=True)
        for seed in map(int, args.seeds.split(",")):
            began = time.perf_counter()
            if name.startswith("d12"):
                plan, failed = matrix_plan(name, seed)
                if failed:
                    print(f"FAILED {name}_{seed} {failed}", flush=True)
                if plan:
                    print(f"RESULT objective_{name}_{seed}={plan.objective_value:.4f} seconds={time.perf_counter() - began:.1f} "
                          f"missed_hot_water={plan.dhw_breach_cost:.4f} starts={plan.compressor_starts}", flush=True)
                continue
            if args.loop:
                res = followed(name, seed, args.loop, every, args.learn)
                print(
                    f"RESULT followed_{name}_{seed}={res['score']:.4f} every={every} seconds={time.perf_counter() - began:.1f} "
                    f"bill={res['bill']:.4f} breach={res['breach']:.4f} missed_hot_water={res['missed_hot_water']:.4f} "
                    f"starts={res['starts']} min_room={res['min_room']:.3f} min_dhw={res['min_dhw']:.3f} "
                    f"loss_scale={res['loss_scale']:.4f}",
                    flush=True,
                )
                continue
            opt, inputs = build(name, seed)
            plan = opt.optimize(inputs=inputs)
            print(f"RESULT objective_{name}_{seed}={plan.objective_value:.4f} seconds={time.perf_counter() - began:.1f} "
                  f"missed_hot_water={plan.dhw_breach_cost:.4f} starts={plan.compressor_starts}", flush=True)
    print(f"RESULT thread_factor={(time.process_time() - cpu) / (time.perf_counter() - wall):.2f}")


if __name__ == "__main__":
    main()

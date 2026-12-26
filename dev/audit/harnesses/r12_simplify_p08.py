#!/usr/bin/env python3
"""R12-SIMPLIFY-P08: one continuation for two floors and zone groups, against another tree's solver.

    python3 dev/audit/harnesses/r12_simplify_p08.py [--tree DIR] [--rows a,b|SET] [--seeds 0,1,2] [--loop LOSS]
        [--every MIN] [--learn DAYS]

Metric: per row and price draw, the shipped plan's own objective, its solve seconds and what hot water misses.
Each row's own settings are first shown to change what the tree reads from them, else the run stops.
With ``--loop LOSS`` the plan is followed instead: a day re-planned every ``--every`` minutes (the product's default
interval) by a new optimizer, as the coordinator builds one, from a house that loses LOSS times the plan's figure with
as much less mass, stepped at five minutes. It starts where 48 h of a solver-free thermostat leave it, and a combi
store at the row's temperature. The figure is one number: the bill, hot water's power in it, plus the comfort terms at
the product's weights and the missed-hot-water charge, less what the stores hold at the end at the price of making it
again. ``--learn DAYS`` settles the house for DAYS instead, and the tree's own heat-loss fold corrects the plan's loss
figure at every dark interval without hot water, then and in the day; without it the plan's figure stays wrong all day.
``--rows d12`` plans, as that file's ``execute_row`` builds it but a day in quarter hours, every row of this checkout's
covering array (``tests/generality_matrix.py``) with several zones, and names each axis level no such row carries.
Perturbation: ``--tree`` a worktree of the base; its own rule for groups moves every ``cut``, ``mixed`` and ``groups`` row.
Null: draw 0 is the row's own prices; any other moves each by one part in a million, so the draws' spread is the noise.
The limit: the house shares the model's physics; only its figures and its step differ. The plan sees the plant's whole
state, the learner is the loss fold alone (no splits, joint gains or aperture), and no other sensor or learner runs.
"""
from __future__ import annotations

import os

for _threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_threads, "1")
import argparse
import functools
import importlib.util
import sys
import time
from dataclasses import fields, replace
from datetime import datetime, timedelta
from pathlib import Path

VALVE = {"buffer_tank_volume": 500.0, "mixing_valve_mode": "smart_read"}
COMBI = {"two_zone": True, "buffer_tank_volume": 500.0, "mixing_valve_mode": "manual", "dhw_combi_tank_enabled": True,
         "combi_potable_volume_l": 40.0, "dhw_setpoint": 50.0, "dhw_min_temperature": 40.0}
#: name: (price profile, weather profile or outdoor C, zones, hot water, plant figures)
ROWS = {
    "cut": {f"cut{k}_{-int(out)}{'_hot' * hot}": ("winter_typical", out, ("cut", k), hot, {})
            for k in (2, 4, 8) for out in (-18.0, -10.0) for hot in (False, True)},
    "mixed": {f"mixed{k}_{-int(out)}{'_valve' * valve}": ("winter_typical", out, ("mixed", k), True, VALVE if valve else {})
              for k in (3, 6, 8) for out in (-18.0, -5.0, 3.0) for valve in (False, True)},
    "floors": {f"floors_{wx}{'_hot' * hot}": (px, wx, None, hot, {"two_zone": True})
               for px, wx in (("winter_typical", "winter_cold"), ("flat", "winter_mild"), ("shoulder", "shoulder"))
               for hot in (False, True)},
    "small_tank": {f"tank30_mixed{k}": ("winter_narrow", "winter_mild", ("mixed", k), True, {**VALVE, "buffer_tank_volume": 30.0})
                   for k in (3, 4)},
    "named": {"x2_10_winter": ("winter_typical", -10.0, ("cut", 2), False, {}),
              "g2_direct_typ_cold": ("winter_typical", "winter_cold", ("pair", 2), False, {})},
    #: ``store_c`` is the combi store's temperature at the start, not a setting of the house.
    "combi": {f"combi_{plumb}_{t}{'_mild' * mild}": (
                  "winter_typical", "winter_mild" if mild else "winter_cold", None, True, {**COMBI, **extra, "store_c": float(t)})
              for plumb, extra in (("direct", {"topology_layout": "valve_upper_direct_slab"}), ("valve", {}))
              for t in (35, 55) for mild in (False, True)} | {
                  f"combi_mixed{k}_{t}": ("winter_typical", "winter_mild", ("mixed", k), True, {**{x: v for x, v in COMBI.items() if x != "two_zone"},
                                                                                          "store_c": float(t)})
              for k in (2, 3) for t in (35, 55)},
}
ALL = {name: row for rows in ROWS.values() for name, row in rows.items()}


def groups(kind: str, k: int) -> list[object]:
    """``k`` equal zones of one house, as many with targets a kelvin apart, every other one on a slab, or a 21/19 pair."""
    from heatpump_optimizer.zone_groups import ZoneGroupSpec

    if kind == "pair":
        return [ZoneGroupSpec(f"z{i}", f"z{i}", thermal_mass_kwh_per_k=3.0, adjacency=((f"z{1 - i}", 0.2),),
                              comfort_day_c=day, comfort_night_c=day, comfort_min_c=day - 2.0)
                for i, day in enumerate((21.0, 19.0))]

    def own(i: int) -> dict[str, object]:
        day = 21.0 - i % 4
        slab = {"emitter_kind": "slab", "slab_mass_kwh_per_k": 8.0 / k, "slab_transfer_kw_per_k": 0.8 / k}
        return {} if kind == "cut" else {
            "comfort_day_c": day, "comfort_night_c": day - 1.0, "comfort_min_c": day - 2.0, **(slab if i % 2 else {})}

    return [ZoneGroupSpec(f"z{i}", f"z{i}", thermal_mass_kwh_per_k=6.0 / k,
                          adjacency=tuple((f"z{j}", 0.1) for j in range(k) if j != i), **own(i)) for i in range(k)]


def stored_for(figures: dict, zones) -> dict:
    from heatpump_optimizer.zone_groups import serialize_zone_groups
    from profiles import house

    stored = house(**figures)
    if zones:
        stored["zone_groups"] = serialize_zone_groups(groups(*zones))
    return stored


@functools.lru_cache(maxsize=None)
def proven(name: str) -> None:
    """Exit unless each of the row's own settings changes what the tree reads from the stored dict."""
    from heatpump_optimizer import optimizer as om

    _price, _wx, zones, _hot, own = ALL[name]
    figures = {k: v for k, v in own.items() if k != "store_c"}
    full = stored_for(figures, zones)
    for key in [*figures, *(["zone_groups"] if zones else [])]:
        less = stored_for({k: v for k, v in figures.items() if k != key}, None if key == "zone_groups" else zones)
        if less == full:  # the value is the house's own default: set a clearly different one
            v = full[key]
            less = {**full, key: (not v) if isinstance(v, bool) else v * 2 + 1 if isinstance(v, (int, float)) else "none"}
        if all(read(full) == read(less) for read in (om.ThermalParameters.from_config, om.OptimizationConfig.from_mapping)):
            raise SystemExit(f"row {name}: the tree does not read {key}")


def drawn(seed: int):
    """The price draw's factor per quarter hour: draw 0 leaves the prices, any other moves each by one part in a million."""
    import numpy as np

    return 1.0 + (1e-6 * np.random.default_rng(seed).choice([-1.0, 1.0], 96) if seed else 0.0)


@functools.lru_cache(maxsize=None)
def matrix():
    """This checkout's generality matrix on the measured tree's code: the module, its spec, and its several-zone rows."""
    import harness, profiles  # noqa: F401,E401 -- the measured tree's, ahead of the paths the matrix adds for its own
    from heatpump_optimizer import const, thermal_model as tm

    saved, here = list(sys.path), Path(__file__).resolve().parents[3]
    spec = importlib.util.spec_from_file_location("generality_matrix", here / "tests" / "generality_matrix.py")
    gm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gm)
    axes, _totals, objective = gm.load_population(here)
    sys.path[:] = saved
    array = gm.generate_covering_array(axes)

    def several(row) -> bool:
        cfg = {k: v for k, v in gm.row_to_config(row, objective).items() if v is not None}
        return tm.ThermalParameters.from_config(cfg).several_zones

    rows = {f"d12_{i:02d}": row for i, row in enumerate(array) if several(row)}
    carried = {pair for row in rows.values() for pair in row.items()}
    print(f"ROWS d12 {len(rows)} of {len(array)} covering-array rows have several zones", flush=True)
    for axis, level in sorted((a, x) for a in axes for x in axes[a] if (a, x) not in carried):
        twin = next(row for row in array if row[axis] == level)
        if axis != "two_zone_mode" and several({**twin, "two_zone_mode": const.TWO_ZONE_MODE_ON}):
            why = "the builder combines it with two_zone_mode on, the array never does"
        else:
            why = "the builder gives one zone with it" + ("" if axis == "two_zone_mode" else ", two_zone_mode on too")
        print(f"UNREACHED {axis}={level} ({why})", flush=True)
    return gm, objective, rows


def matrix_plan(name: str, seed: int):
    """The plan ``execute_row`` asks for on this matrix row, or None, and what it said of the row."""
    import profiles
    from heatpump_optimizer import optimizer as om

    gm, objective, rows = matrix()
    plans = []

    class Kept(om.HeatPumpOptimizer):
        def optimize(self, *, inputs):
            plans.append(super().optimize(inputs=inputs))
            return plans[-1]

    gm.HeatPumpOptimizer, gm.prices = Kept, lambda *a: profiles.prices(*a) * drawn(seed)
    try:
        ok, detail, _refused = gm.execute_row(int(name[4:]), rows[name], objective, horizon_h=24.0, step_min=15)
    except Exception as exc:  # a row one tree cannot plan is a result, not the end of the run
        ok, detail = False, f"unhandled {type(exc).__name__}: {exc}"
    return (plans[-1] if plans else None), "" if ok else detail


def build(name: str, seed: int):
    import numpy as np
    from heatpump_optimizer import duty_switch, optimizer as om
    from heatpump_optimizer.dhw_learning import DhwProfileLearner
    from heatpump_optimizer.entry_config import EntryConfig
    from profiles import prices, solve_inputs, weather

    proven(name)
    price, wx, zones, hot, figures = ALL[name]
    start = datetime(2026, 4, 15) if price == "shoulder" else datetime(2026, 1, 15)
    series = (np.full(96, wx), np.zeros(96), np.zeros(96), np.zeros(96)) if isinstance(wx, float) else weather(wx, start)
    paid = prices(price, start) * drawn(seed)
    stored = stored_for({k: v for k, v in figures.items() if k != "store_c"}, zones)
    params = om.ThermalParameters.from_config(stored)
    params.dhw_enabled = hot
    # What the coordinator adds with no extra sensor: the draw learner's unfed profile is the floored one, and the
    # duty-switch record of a pump never arbitrated still prices its minimum legs.
    params.dhw_hourly_draw_pattern = DhwProfileLearner.normalize_profile(None, params.dhw_hourly_draw_pattern)
    config = replace(om.OptimizationConfig.from_mapping(stored), **duty_switch._fields(None, EntryConfig.from_mapping(stored)))
    tank = figures.get("store_c")
    state = om.ThermalState(
        room_temperature=21.0, slab_temperature=22.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
        buffer_tank_temperature=tank or 35.0, dhw_temperature=tank or 48.0, outdoor_temperature=float(series[0][0]))
    out, wind, rain, sun = series
    return om.HeatPumpOptimizer(om.ThermalModel(params), config), solve_inputs(
        initial_state=state, prices=paid, outdoor_temps=out, wind_speeds=wind, precipitation=rain, solar_radiation=sun,
        start_time=start)


def learned(p, start, end, power: float, ahead, k: int, when):
    """``p`` with the loss scale the coordinator's house learner holds after this interval of ``k`` quarter hours."""
    import numpy as np
    from heatpump_optimizer import const, fabric_learning as fl, thermal_model as tm

    # Its sample window (``longest_sample_hours``) is 1.25 intervals or more, so no interval here is too long.
    outdoor, sun = float(ahead.outdoor_temps[0]), float(ahead.solar_radiation[0])
    delta = fl.learned_zone_temperature(start, p, by_loss=True) - outdoor
    if not delta >= fl.HOUSE_LOSS_MIN_DELTA or tm.is_sunlit_interval(sun):
        return p
    # One step over the interval on its mean power, wind and rain as read at its end: the coordinator's replay.
    replay = tm.ThermalModel(p).simulate_step(
        start, power, outdoor, float(ahead.wind_speeds[k % 96]), float(ahead.precipitation[k % 96]), sun, k / 4.0,
        hour_of_day=when.hour + when.minute / 60.0)
    residual = fl.learned_zone_temperature(end, p) - fl.learned_zone_temperature(replay, p)
    if fl.loss_residual_rejected(residual, "house heat loss"):
        return p
    folded = fl.fold_house_heat_loss(p.house_heat_loss_scale, p, residual, delta, k / 4.0)
    return p if folded is None else replace(p, house_heat_loss_scale=float(np.clip(
        folded[1], const.HOUSE_HEAT_LOSS_SCALE_MIN, const.HOUSE_HEAT_LOSS_SCALE_MAX)))


def settled(plant, believed, config, inputs, days: int, every: int, learn: bool):
    """The plant, its last power and the plan's figures after ``days`` held at the first step's target, with no solver.

    A thermostat holds it in the dark at the first step's outdoor temperature. With ``learn`` the loss learner reads
    each interval of it, as it does in an install that has run for that long.
    """
    import numpy as np
    from heatpump_optimizer import optimizer as om, zone_solver as zs

    state, when, p_max = inputs.state, inputs.start_time, plant.params.max_electrical_power
    out = float(inputs.forecast.outdoor_temps[0])
    still = replace(inputs.forecast, outdoor_temps=np.full(96, out), wind_speeds=np.zeros(96), precipitation=np.zeros(96),
                    solar_radiation=np.zeros(96))
    target = om.HeatPumpOptimizer(plant, config)._build_comfort_bounds(
        np.array([when.hour + when.minute / 60.0]), 1, None, None, [when])[0][..., 0]
    for _ in range(days * 1440 // every):
        start, used = state, []
        for _ in range(every // 5):
            used.append(float(np.clip(p_max * np.max(target - np.array(zs.zone_state(plant.params, state)[0])), 0.0, p_max)))
            state = plant.simulate_step(state, used[-1], out, dt_hours=1.0 / 12.0)
        if learn:
            believed = learned(believed, start, state, float(np.mean(used)), still, every // 15, when)
    return state, used[-1], believed


def walked(plant, state, space, water, ahead, when) -> list:
    """The plant's state after each five-minute step of the applied quarter hours."""
    import numpy as np
    from heatpump_optimizer import thermal_model as tm

    fine = [np.repeat(np.asarray(x, dtype=float)[:len(space)], 3) for x in (
        space, water, ahead.outdoor_temps, ahead.wind_speeds, ahead.precipitation, ahead.solar_radiation)]
    if not plant.params.dhw_enabled:
        states = []
        for power, _water, *sky in zip(*fine):
            states.append(state := plant.simulate_step(state, power, *sky, 0.25 / 3.0))
        return states
    hours = (when.hour + when.minute / 60.0 + np.arange(len(fine[0])) / 12.0) % 24.0
    trail = tm.WalkTrail()
    sky = dict(zip(("outdoor_temps", "wind_speeds", "precipitation", "solar_radiation"), fine[2:]))
    plant.simulate_trajectory_with_dhw(
        state, fine[0], fine[1], tm.WeatherSeries(**sky), step_hours=hours, dt_hours=1.0 / 12.0,
        dhw_draw_rates=plant.dhw_draw_rates(hours), trail=trail)
    return trail.states[1:]


def followed(name: str, seed: int, loss: float, every: int, learn: int) -> tuple[float, float, float]:
    """The day's one number in the house that is not the plan's, its missed hot water and the plan's last loss scale."""
    import numpy as np
    from heatpump_optimizer import optimizer as om, thermal_model as tm, zone_solver as zs
    from heatpump_optimizer.dhw_planner import hot_water_breach_cost

    first, inputs = build(name, seed)
    p, config, day, hot = first.model.params, first.config, inputs.forecast, first.model.params.dhw_enabled
    lost = {"house_heat_loss_scale": p.house_heat_loss_scale * loss}
    lost.update({"zone_groups": tuple(replace(g, thermal_mass_kwh_per_k=g.thermal_mass_kwh_per_k / loss) for g in p.zone_groups)}
                if p.zone_groups else {side: getattr(p, side) / loss for side in ("upper_floor_thermal_mass", "lower_floor_thermal_mass")})
    own = replace(p, **lost)
    plant = om.ThermalModel(own)
    state, last, believed = settled(plant, p, config, inputs, learn or 2, every, bool(learn))
    if tank_c := ALL[name][4].get("store_c"):
        state = replace(state, buffer_tank_temperature=tank_c, dhw_temperature=tank_c)
    running = bool(tm.planned_draws_run([last])[0])
    power, air, comfort, need, tank = [], [], [], [], []
    for at in range(0, 96, every // 15):
        k = min(every // 15, 96 - at)
        ahead = replace(day, **{f.name: np.roll(x, -at) for f in fields(day)
                                if isinstance(x := getattr(day, f.name), np.ndarray) and x.shape == (96,)})
        when = inputs.start_time + timedelta(hours=at / 4)
        opt, bounds = om.HeatPumpOptimizer(om.ThermalModel(believed), config), []
        real = opt._build_comfort_bounds
        opt._build_comfort_bounds = lambda *a, **kw: (bounds.append(real(*a, **kw)), bounds[-1])[1]
        # As the coordinator reads a pump with no signal: running, and charging, if the executing step drew.
        plan = opt.optimize(inputs=replace(
            inputs, state=replace(state, dhw_charge_under_way=running), compressor_running=running, forecast=ahead,
            start_time=when))
        space = np.asarray(plan.power_schedule[:k], dtype=float)
        water = np.asarray(plan.dhw_power_schedule[:k], dtype=float) if hot else np.zeros(k)
        start, states = state, walked(plant, state, space, water, ahead, when)
        state = states[-1]
        running = bool(tm.planned_draws_run(space[-1:], water[-1:])[0])
        if learn and not water.any():  # the coordinator skips an interval that ran hot water
            believed = learned(believed, start, state, float(np.mean(space)), ahead, k, when)
        power.extend(space + water)
        air.extend(zs.zone_state(own, s)[0] for s in states[2::3])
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
    caps = zs.zone_caps(own, tuple(target[:, -1]) if own.zone_groups else float(target[0, -1]), out)
    held = zs.stored_heat_kwh(own, state, caps) + own.buffer_is_store * own.buffer_tank_thermal_mass * state.buffer_tank_temperature
    missed, water_kwh = 0.0, 0.0
    if hot:
        missed = hot_water_breach_cost(np.array(need), np.array(tank), day.prices) * config.price_weight
        if own.dhw_store.combi:
            held += (own.dhw_store.capacity_kwh_per_c - own.buffer_is_store * own.buffer_tank_thermal_mass
                     ) * state.buffer_tank_temperature
        else:
            water_kwh = own.dhw_tank_thermal_mass * state.dhw_temperature / plant.compute_cop_dhw(out, own.dhw_setpoint)
    return (float(0.25 * day.prices @ np.array(power) + breach[0] + pull[0] + missed
                  - (held / plant.compute_cop(out) + water_kwh) * om._refill_price(day.prices)),
            missed, believed.house_heat_loss_scale)


def minutes(text: str) -> int:
    value = int(text)
    if not 10 <= value <= 120 or value % 15:
        raise argparse.ArgumentTypeError("10..120 minutes, a multiple of the plan's 15")
    return value


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--rows", default="cut,mixed,floors,small_tank")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--loop", type=float)
    ap.add_argument("--every", type=minutes, help="minutes between plans; default the tree's own interval")
    ap.add_argument("--learn", type=int, default=0, metavar="DAYS")
    args = ap.parse_args()
    if args.loop and any(name.startswith("d12") for name in args.rows.split(",")):
        ap.error("the d12 rows are single plans: no --loop")
    for part in ("tests", "custom_components", "tests/hastub"):
        sys.path.insert(0, str(Path(args.tree).resolve() / part))
    from heatpump_optimizer import const

    every = args.every or const.DEFAULT_OPTIMIZATION_INTERVAL
    cpu, wall = time.process_time(), time.perf_counter()
    names = [name for asked in args.rows.split(",") for name in (matrix()[2] if asked == "d12" else ROWS.get(asked, {asked: None}))]
    for name in names:
        if name.startswith("d12_"):
            print(f"ROW {name} " + " ".join(f"{a}={x}" for a, x in sorted(matrix()[2][name].items())), flush=True)
        for seed in map(int, args.seeds.split(",")):
            began = time.perf_counter()
            if name.startswith("d12_"):
                plan, failed = matrix_plan(name, seed)
                if failed:
                    print(f"FAILED {name}_{seed} {failed}", flush=True)
                if plan:
                    print(f"RESULT objective_{name}_{seed}={plan.objective_value:.4f} seconds={time.perf_counter() - began:.1f} "
                          f"missed_hot_water={plan.dhw_breach_cost:.4f}", flush=True)
                continue
            if args.loop:
                score, missed, scale = followed(name, seed, args.loop, every, args.learn)
                print(f"RESULT followed_{name}_{seed}={score:.4f} seconds={time.perf_counter() - began:.1f} "
                      f"missed_hot_water={missed:.4f} loss_scale={scale:.4f}", flush=True)
                continue
            opt, inputs = build(name, seed)
            plan = opt.optimize(inputs=inputs)
            print(f"RESULT objective_{name}_{seed}={plan.objective_value:.4f} seconds={time.perf_counter() - began:.1f} "
                  f"missed_hot_water={plan.dhw_breach_cost:.4f}", flush=True)
    print(f"RESULT thread_factor={(time.process_time() - cpu) / (time.perf_counter() - wall):.2f}")


if __name__ == "__main__":
    main()

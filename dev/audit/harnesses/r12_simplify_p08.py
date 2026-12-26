#!/usr/bin/env python3
"""R12-SIMPLIFY-P08: one continuation for two floors and zone groups, against another tree's solver.

    python3 dev/audit/harnesses/r12_simplify_p08.py [--tree DIR] [--rows a,b|SET] [--seeds 0,1,2] [--loop LOSS]

Metric: per row and price draw, the shipped plan's own objective, its solve seconds and what hot water misses.
With ``--loop LOSS`` the plan is followed instead: a day re-planned every three hours from a house that loses LOSS
times the plan's figure, with as much less mass, stepped at five minutes. The figure is then one number, the bill
plus the comfort terms at the product's weights less what the stores hold at the end, at the price of making it again.
Perturbation: ``--tree`` a worktree of the base; its own rule for groups moves every ``cut``, ``mixed`` and ``groups`` row.
Null: draw 0 is the row's own prices; any other moves each by one part in a million, so the draws' spread is the noise.
The limit: the house shares the model's physics; only its figures and its step differ, and hot water is off in it.
"""
from __future__ import annotations

import os

for _threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_threads, "1")
import argparse
import sys
import time
from dataclasses import fields, replace
from datetime import datetime, timedelta
from pathlib import Path

VALVE = {"buffer_tank_volume": 500.0, "mixing_valve_mode": "smart_read"}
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
}
ALL = {name: row for rows in ROWS.values() for name, row in rows.items()}


def groups(kind: str, k: int) -> list[object]:
    """``k`` equal zones of one house, or as many with targets a kelvin apart, every other one on a slab."""
    from heatpump_optimizer.zone_groups import ZoneGroupSpec

    def own(i: int) -> dict[str, object]:
        day = 21.0 - i % 4
        slab = {"emitter_kind": "slab", "slab_mass_kwh_per_k": 8.0 / k, "slab_transfer_kw_per_k": 0.8 / k}
        return {} if kind == "cut" else {
            "comfort_day_c": day, "comfort_night_c": day - 1.0, "comfort_min_c": day - 2.0, **(slab if i % 2 else {})}

    return [ZoneGroupSpec(f"z{i}", f"z{i}", thermal_mass_kwh_per_k=6.0 / k,
                          adjacency=tuple((f"z{j}", 0.1) for j in range(k) if j != i), **own(i)) for i in range(k)]


def build(name: str, seed: int):
    import numpy as np
    from heatpump_optimizer import optimizer as om
    from heatpump_optimizer.zone_groups import serialize_zone_groups
    from profiles import house, prices, solve_inputs, weather

    price, wx, zones, hot, figures = ALL[name]
    start = datetime(2026, 4, 15) if price == "shoulder" else datetime(2026, 1, 15)
    series = (np.full(96, wx), np.zeros(96), np.zeros(96), np.zeros(96)) if isinstance(wx, float) else weather(wx, start)
    paid = prices(price, start) * (1.0 + (1e-6 * np.random.default_rng(seed).choice([-1.0, 1.0], 96) if seed else 0.0))
    stored = house(dhw=hot, **figures)
    if zones:
        stored["zone_groups"] = serialize_zone_groups(groups(*zones))
    params = om.ThermalParameters.from_config(stored)
    params.dhw_enabled = hot
    state = om.ThermalState(
        room_temperature=21.0, slab_temperature=22.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
        buffer_tank_temperature=35.0, dhw_temperature=48.0, outdoor_temperature=float(series[0][0]))
    out, wind, rain, sun = series
    return om.HeatPumpOptimizer(om.ThermalModel(params), om.OptimizationConfig.from_mapping(stored)), solve_inputs(
        initial_state=state, prices=paid, outdoor_temps=out, wind_speeds=wind, precipitation=rain, solar_radiation=sun,
        start_time=start)


def followed(name: str, seed: int, loss: float) -> float:
    """The day's one number in the house that is not the plan's."""
    import numpy as np
    from heatpump_optimizer import optimizer as om, zone_solver as zs

    opt, inputs = build(name, seed)
    p, day, state = opt.model.params, inputs.forecast, inputs.state
    p.dhw_enabled = False
    lost = {"house_heat_loss_scale": p.house_heat_loss_scale * loss}
    lost.update({"zone_groups": tuple(replace(g, thermal_mass_kwh_per_k=g.thermal_mass_kwh_per_k / loss) for g in p.zone_groups)}
                if p.zone_groups else {side: getattr(p, side) / loss for side in ("upper_floor_thermal_mass", "lower_floor_thermal_mass")})
    own = replace(p, **lost)
    plant, bounds, real = om.ThermalModel(own), [], opt._build_comfort_bounds
    opt._build_comfort_bounds = lambda *a, **k: (bounds.append(real(*a, **k)), bounds[-1])[1]
    power, air, comfort = [], [], []
    for at in range(0, 96, 12):
        ahead = replace(day, **{f.name: np.roll(x, -at) for f in fields(day)
                                if isinstance(x := getattr(day, f.name), np.ndarray) and x.shape == (96,)})
        bounds.clear()
        plan = opt.optimize(inputs=replace(inputs, state=state, forecast=ahead, start_time=inputs.start_time + timedelta(hours=at / 4)))
        kept = [np.atleast_2d(np.asarray(x, dtype=float)) for x in bounds[0][:3]]
        for i in range(12):
            for _ in range(3):
                state = plant.simulate_step(
                    state, plan.power_schedule[i], ahead.outdoor_temps[i], ahead.wind_speeds[i], ahead.precipitation[i],
                    ahead.solar_radiation[i], 0.25 / 3.0)
            power.append(plan.power_schedule[i])
            air.append(zs.zone_state(own, state)[0])
            comfort.append([x[:, i] for x in kept])
    tracks = np.array(air).T
    target, low, high = (np.broadcast_to(np.array([row[j] for row in comfort]).T, tracks.shape) for j in range(3))
    breach, pull = zs.comfort_terms(
        tracks[None], (target, low, high, np.maximum((high - low) / 2.0, 1e-6)), zs.zone_table(p), opt.config.comfort_weight,
        (om._COMFORT_FLOOR_L1, om._COMFORT_PULL))
    out = float(np.mean(day.outdoor_temps))
    caps = zs.zone_caps(own, tuple(target[:, -1]) if own.zone_groups else float(target[0, -1]), out)
    held = zs.stored_heat_kwh(own, state, caps) + own.buffer_is_store * own.buffer_tank_thermal_mass * state.buffer_tank_temperature
    return float(0.25 * day.prices @ np.array(power) + breach[0] + pull[0]
                 - held / plant.compute_cop(out) * om._refill_price(day.prices))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default=str(Path(__file__).resolve().parents[3]))
    ap.add_argument("--rows", default="cut,mixed,floors,small_tank")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--loop", type=float)
    args = ap.parse_args()
    for part in ("tests", "custom_components", "tests/hastub"):
        sys.path.insert(0, str(Path(args.tree).resolve() / part))
    cpu, wall = time.process_time(), time.perf_counter()
    names = [name for asked in args.rows.split(",") for name in ROWS.get(asked, {asked: None})]
    for name in names:
        for seed in map(int, args.seeds.split(",")):
            began = time.perf_counter()
            if args.loop:
                print(f"RESULT followed_{name}_{seed}={followed(name, seed, args.loop):.4f}", flush=True)
                continue
            opt, inputs = build(name, seed)
            plan = opt.optimize(inputs=inputs)
            print(f"RESULT objective_{name}_{seed}={plan.objective_value:.4f} seconds={time.perf_counter() - began:.1f} "
                  f"missed_hot_water={plan.dhw_breach_cost:.4f}", flush=True)
    print(f"RESULT thread_factor={(time.process_time() - cpu) / (time.perf_counter() - wall):.2f}")


if __name__ == "__main__":
    main()

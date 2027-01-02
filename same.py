#!/usr/bin/env python3
"""R13-STEP-INPUT, trial: is every figure equal to the last bit in two trees, one with the step's record and one without?

  cd <tree>; python3 same.py run <out.json> [--houses N] [--first K] [--nudge 1e-12] [--parts step,walk,plan,learn]
  python3 same.py diff <a.json> <b.json> [<a second run of a.json's tree>]

Random houses: one or two floors, two or three groups; radiators, floor, both; no valve, a fixed and a steered one; 20 to 500 l,
no tank; a wood tank (apart, joined) with and without the hot-water coil; a combi tank; hot water or none; a second source.
  step   16 steps, each with some of: wind, rain, sun, free heat, humidity, hour, own valve target, level, room heat, pump meter, house meter, source
  walk   the coupled walk of 24 steps, taken up again after a change at step 9
  plan   a solved plan, every field of its result
  learn  the interval's replay, the second source's replay, the joined tanks' sample, the experiment, the way home, the diagnosis, the adviser
RESULT moved: entries that differ. Entries that differ between two runs of one tree (times) are left out where diff gets a third file.
"""
import dataclasses
import hashlib
import json
import os
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")


def flat(v, depth=0):
    import numpy as np
    if depth > 9:
        return "deep"
    if isinstance(v, (bool, str, type(None))):
        return repr(v)
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        return float(v).hex()
    if isinstance(v, np.ndarray):
        return [flat(x, depth + 1) for x in v.tolist()]
    if isinstance(v, dict):
        return {str(k): flat(x, depth + 1) for k, x in v.items()}
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        return {f.name: flat(getattr(v, f.name, None), depth + 1) for f in dataclasses.fields(v)}
    if isinstance(v, (list, tuple)):
        return [flat(x, depth + 1) for x in v]
    return type(v).__name__


def main(out, houses, first, nudge, parts):
    tree = os.getcwd()
    sys.path[:0] = [tree + "/tests/hastub", tree + "/tests", tree + "/custom_components"]
    import numpy as np
    from heatpump_optimizer import away, diagnosis, flow_lift, hybrid_source, optimizer as om, sysid, thermal_learning as tl, topology
    from heatpump_optimizer import valve_store as vs, zone_groups as zg, zone_physics as zp
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
    from profiles import solve_inputs
    new = hasattr(zp, "StepBooked")

    def step(model, state, power, outdoor, wind, rain, sun, dt, ext, target, hum, hour, pump, source, house, room, level):
        if new:
            got = model.simulate_step(state, zp.StepInput(
                power, outdoor, wind, rain, sun, humidity=hum, ext_kw=ext, source=source, room_heat_kw=room, level_kw=level,
                measured_kw=pump, valve_target=target, hour_of_day=hour), dt, house_heat_kw=house)
            b = got.booked
            return got.state, [b.buffer_refused_kw, b.wood_refused_kw, b.source_kw, b.emitter_kwh, b.wood_draw_kw, b.wood_loss_kw, tuple(b.metered)]
        model._step_wood_draw_kw = model._step_wood_loss_kw = 0.0  # left over from an earlier step where this one books none
        model._step_house = vs.MeteredStep()
        after = model.simulate_step(
            state, power, outdoor, wind, rain, sun, dt, ext, target, hum, hour, pump, source, house, room, level)
        return after, [model._step_buffer_refused, model._step_wood_refused, model._step_source_kw, model._step_emitter_kwh,
                       model._step_wood_draw_kw, model._step_wood_loss_kw, tuple(model._step_house)]

    def walked(model, start, space, dhw, weather, hours, dt, draws, targets, read, trail):
        if new:
            return model.simulate_trajectory_with_dhw(start, space, dhw, weather, zp.DhwWalk(hours, dt, draws, targets, trail), coil_wood_read=read)
        return model.simulate_trajectory_with_dhw(
            start, space, dhw, weather, step_hours=hours, dt_hours=dt, dhw_draw_rates=draws, valve_targets=targets, coil_wood_read=read, trail=trail)

    def replayed(model, state, interval, weather, heat, house, source, room):
        if new:
            return (model, state, interval.conditions(weather, heat, room, source), interval.dt_h, house)
        return (model, state, interval.power, state.outdoor_temperature, weather, interval.dt_h,
                interval.start.hour + interval.start.minute / 60.0, heat, house, source, room)

    def built(r, k):
        kinds = [("radiators",), ("floor",), ("floor", "radiators")]
        floors = int(r.integers(1, 3))
        valve = ("none", "manual", "smart_read", "smart_read")[k % 4]
        cfg = {"dhw_enabled": bool(r.random() < 0.6), "mixing_valve_mode": valve, "buffer_tank_volume": float(r.choice([0.0 if valve == "none" else 20.0, 35.0, 100.0, 500.0]))}
        pick = [kinds[int(r.integers(0, 3))] for _ in range(floors)]
        cfg["zone_emitters"] = {z: [{"kind": one} for one in p] for z, p in zip(("house",) if floors == 1 else ("upper", "lower"), pick)}
        answers = ["floor" if "floor" in p else "radiators" for p in pick]
        cfg.update(upper_floor_emitter=answers[0], lower_floor_emitter=answers[-1])
        if floors == 2:
            cfg["two_zone_mode"] = "on"
        kind = "plain"
        if k % 5 == 3 and valve != "none":
            kind = "wood"
            cfg.update(topology_layout="two_tank_4way", wood_tank_top_entity="sensor.wood_top", wood_tank_volume=500.0, dhw_enabled=True)
            if r.random() < 0.5:
                cfg.update(tank_coupling="joined", pump_inlet="joining_pipe")
        p = replace(ThermalParameters.from_config(cfg), two_zone_enabled=floors == 2, dhw_enabled=cfg["dhw_enabled"])
        extra = {}
        names = {f.name for f in dataclasses.fields(p)}
        if kind == "wood" and r.random() < 0.7 and "dhw_wood_coil_enabled" in names:
            extra["dhw_wood_coil_enabled"] = True
        if kind == "plain" and valve != "none" and k % 5 == 1 and "dhw_charge_below" in names:
            extra["dhw_charge_below"], kind = 0.6, "combi"
            extra["dhw_enabled"] = True
        if kind == "plain" and floors == 2 and k % 3 == 0:
            n = int(r.integers(2, 4))
            extra["zone_groups"] = tuple(zg.ZoneGroupSpec(
                f"g{i}", f"g{i}", thermal_mass_kwh_per_k=3.0 + i, adjacency=((f"g{(i + 1) % n}", 0.2),) if i == 0 else (),
                **({"emitter_kind": "slab", "slab_mass_kwh_per_k": 4.0, "slab_transfer_kw_per_k": 0.4} if i % 2 else {})) for i in range(n))
            kind = f"{n} groups"
        more = 1.0 + nudge
        p = replace(p, **extra, heat_loss_coefficient=p.heat_loss_coefficient * more, upper_floor_heat_loss=p.upper_floor_heat_loss * more,
                    lower_floor_heat_loss=p.lower_floor_heat_loss * more, slab_heat_transfer=p.slab_heat_transfer * more)
        return p, f"{k} {kind} {floors} {valve} {cfg['buffer_tank_volume']:.0f}l dhw={p.dhw_enabled} coil={p.dhw_coil_active}", valve != "none"

    told = {}
    for k in range(first, first + houses):
        r = np.random.default_rng(1000 + k)
        p, name, valved = built(r, k)
        K = len(p.zones)
        groups = {"zone_temperatures": tuple(r.uniform(18, 22, K).tolist()), "zone_slab_temperatures": tuple(r.uniform(19, 27, K).tolist())} if p.nzone_active else {}
        start = ThermalState(
            room_temperature=20.4, slab_temperature=23.0, upper_floor_temperature=20.6, lower_floor_temperature=20.2, dhw_temperature=47.0,
            buffer_tank_temperature=float(r.uniform(28, 45)), outdoor_temperature=-4.0, solar_radiation=60.0,
            wood_tank_temperature=float(r.uniform(35, 70)) if p.two_tank_modelled else None, **groups)
        source = vs.SourceStep(float(r.choice([1.0, 4.0])), None, 5.0) if valved and not p.two_tank_modelled and r.random() < 0.6 else None
        if "step" in parts:
            model, state, got = ThermalModel(p), start, []
            for i in range(16):
                maybe = lambda v, share=0.5: v if r.random() < share else None  # noqa: E731
                a = dict(power=float(r.uniform(0, 4)) * (r.random() < 0.8), outdoor=float(r.uniform(-15, 10)), wind=float(r.uniform(0, 8)) * (r.random() < 0.6),
                         rain=float(r.uniform(0, 2)) * (r.random() < 0.3), sun=float(r.uniform(0, 400)) * (r.random() < 0.6), dt=float(r.choice([0.25, 0.25, 1.0, 0.2])),
                         ext=float(r.uniform(-1, 2)) * (r.random() < 0.3), target=maybe(float(r.uniform(28, 48))) if valved else None, hum=maybe(float(r.uniform(40, 99))),
                         hour=maybe(float(r.uniform(0, 24))), pump=maybe(float(r.uniform(0, 6)), 0.2), source=source if i % 2 else None,
                         house=maybe(float(r.uniform(0, 5)), 0.25), room=maybe(tuple(r.uniform(0, 0.6, K).tolist()), 0.3), level=maybe(float(r.uniform(0, 5)), 0.3))
                state, booked = step(model, state, **a)
                got.append([flat(state), flat(booked)])
            told[f"step {name}"] = got
        n = 24
        sky = WeatherSeries(
            outdoor_temps=r.uniform(-12, 6, n), wind_speeds=r.uniform(0, 8, n), precipitation=r.uniform(0, 1, n), solar_radiation=r.uniform(0, 300, n),
            external_heat_kw=r.uniform(0, 1, n) * (r.random(n) < 0.3),
            second_source=None if source is None else vs.SecondSource(capacity_kw=np.full(n, source.capacity_kw), design_spread_k=5.0))
        if "walk" in parts and p.dhw_enabled:
            model, trail, got = ThermalModel(p), zp.WalkTrail(), []
            space, dhw = r.uniform(0, 4, n) * (r.random(n) < 0.7), r.uniform(0, 3, n) * (r.random(n) < 0.3)
            hours, draws = np.arange(n) * 0.25 + 5.0, r.uniform(0, 1.5, n)
            targets = r.uniform(28, 48, n) if valved and r.random() < 0.5 else None
            for change in (0.0, 0.7):
                space = space.copy()
                space[9] += change
                read = np.zeros(n)
                got.append([flat(walked(model, start, space, dhw, sky, hours, 0.25, draws if r.random() < 2 else None, targets, read, trail)), flat(read),
                            flat(trail.states[-1]), flat(model._step_store_below_refused)])
            got.append(flat(walked(model, start, space, dhw, sky, None, 0.25, None, None, None, None)))
            told[f"walk {name}"] = got
        if "plan" in parts:
            m = 24
            plan = om.HeatPumpOptimizer(ThermalModel(p), om.OptimizationConfig()).optimize(inputs=solve_inputs(
                initial_state=start, prices=np.array([1.0, 2.0, 0.5, 1.5] * (m // 4)) + r.uniform(0, 0.3, m), outdoor_temps=sky.outdoor_temps[:m],
                wind_speeds=sky.wind_speeds[:m], precipitation=sky.precipitation[:m], solar_radiation=sky.solar_radiation[:m]))
            whole = vars(plan) if hasattr(plan, "__dict__") else {f.name: getattr(plan, f.name) for f in dataclasses.fields(plan)}
            for key, value in whole.items():
                told[f"plan {name} .{key}"] = flat(value)
        if "learn" in parts:
            model, got = ThermalModel(p), {}
            begun = datetime(2027, 1, 1, 6, 30, tzinfo=timezone.utc)
            interval = tl.FabricInterval(start, begun, begun + timedelta(minutes=15), 0.25, 1.7)
            for tag, heat, house, src, room in (("bare", None, None, None, None), ("pump", 4.2, None, None, None), ("house", 4.2, 3.1, None, None),
                                                ("source", None, None, source, None), ("rooms", None, 2.0, None, (0.3, 0.2))):
                args = replayed(model, start, interval, (3.0, 0.4), heat, house, src, room)
                after = tl.replay_step(*args)
                got[f"replay {tag}"] = flat(after)
                got[f"source {tag}"] = flat(hybrid_source.replay_kwh(model, *args[1:]) if new else hybrid_source.replay_kwh(tl.replay_step, model, *args[1:]))
            got["coupling"] = flat(flow_lift.coupling_sample(p, model, start, 1.7, 4.2, (0.25, 1.1)))
            if not p.nzone_active and not p.two_tank_modelled:
                two = p if p.two_zone_enabled else None
                got["sysid path"] = flat(sysid._simulate_slab_path(
                    np.array([2.0, 0.0, 3.0]), np.array([-3.0, -2.0, 0.0]), np.array([0.5, 0.5, 1.0]), 20.5,
                    0.2, 8.0, 0.3, (12.0, 0.8), two) if sysid._simulate_slab_path.__code__.co_varnames[:1] == ("thermal_kw",) else "other signature")
            got["home"] = flat(away.estimate_recovery_hours(model, replace(start, room_temperature=17.5), 20.5, -5.0, 0.25)) if not p.nzone_active else "-"
            swap = {"electrical_power": 1.5, "outdoor_temp": -3.0, "wind_speed": 2.0, "solar_radiation": 100.0, "external_heat_kw": 0.3, "dt_hours": 0.25, "hour_of_day": 7.0}
            got["diagnosis"] = [flat(diagnosis._room_after(model, start, {**swap, one: 0.0})) for one in diagnosis.SWAPPABLE]
            got["adviser"] = flat(topology._advisor_replay(p, 1.5))
            for key, value in got.items():
                told[f"learn {name} .{key}"] = value
        print(name, flush=True)
    json.dump(told, open(out, "w"))


def diff(a, b, noise=None):
    one, two = json.load(open(a)), json.load(open(b))
    skip = set()
    if noise:
        again = json.load(open(noise))
        skip = {k for k in one if one[k] != again.get(k)}
        print("left out, differ between two runs of one tree:", sorted({k.split(" .")[-1] for k in skip}))
    moved = [k for k in sorted(one.keys() | two.keys()) if k not in skip and one.get(k) != two.get(k)]
    floats = sum(json.dumps(v).count("0x") for k, v in one.items() if k not in skip)
    for kind in ("step", "walk", "plan", "learn"):
        have = [k for k in one if k.startswith(kind) and k not in skip]
        print(f"RESULT moved_{kind}={sum(k.startswith(kind) for k in moved)} of {len(have)} entries")
    print(f"RESULT floats_compared={floats} digest={hashlib.sha256(json.dumps({k: v for k, v in sorted(two.items()) if k not in skip}).encode()).hexdigest()[:16]}")
    for k in moved[:12]:
        print("MOVED", k, str(one.get(k))[:90], "|", str(two.get(k))[:90])


if __name__ == "__main__":
    if sys.argv[1] == "diff":
        diff(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    else:
        def opt(name, default):
            return type(default)(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default
        main(os.path.abspath(sys.argv[2]), opt("--houses", 10), opt("--first", 0), opt("--nudge", 0.0), opt("--parts", "step,walk,plan,learn").split(","))

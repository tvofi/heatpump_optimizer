#!/usr/bin/env python3
"""R13-SEAM-STEP-KERNEL: which figures of which houses differ between two trees, to the last bit?

Houses: those of r13_two_floor_valve_null.py (one and two floors, one kind of
emitter or two, without a valve, behind one and around it, 500 l of tank and
none, emitter evidence 0 and 1, two and three zone groups), then houses with a
wood tank (separate and joined) and with hot water. Each runs, in both trees:

  step   a walk of 24 simulate_step calls: wind, rain, sun, free heat, room heat, a metered and a hard-driven step
  batch  the same horizon as three schedules of simulate_trajectory_batch
  held   the experiment's steady house (sysid._held_equilibrium) at three readings
  top    the valve's steady house (valve_top_equilibrium, _settled_groups) at four levels
  capped, uncapped  the walk with a second source of 1 kW, and one without a limit (single tank behind a valve)
  plan   a solved plan of 8 quarters with hot water (the hot-water houses)

RESULT moved_<part>: houses with any float that differs, by its hex. 0 wanted of a pure refactor.
RESULT capped_colder, capped_warmer: K, the most any floor's or group's temperature at any step of the capped walk is below, and above, the base's.
RESULT capped_less_heat: kWh, the most any house's emitters gave less over the capped walk.
RESULT seen_nudge: houses that move when the slab transfer and the losses are one part in 1e12 larger;
0 would mean the comparison sees nothing.

RESULT time_<house>_<source>_<step|batch>: with --time alone: processor time of one simulate_step, and of 12 schedules of
48 steps run as a batch, after over before, each the least of 12 walks in each of 5 processes that take turns; on a busy machine it says nothing. thread_factor, with it: the most processor time any process took over its one thread's.

Command:
  python3 dev/audit/harnesses/r13_step_kernel_equal.py --before <tree at the base> [--after <tree>] [--time]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import fields, replace
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

HERE = Path(__file__).resolve()
PARTS = ("step", "batch", "held", "top", "capped", "uncapped", "plan")
N = 24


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
    """(name, emitter evidence, config)."""
    sys.path.insert(0, str(HERE.parent))
    import r13_two_floor_valve_null as null
    rows = null.houses()
    two = {"two_zone_mode": "on", "zone_emitters": {"upper": ["radiators"], "lower": ["floor"]}}
    for joined in (False, True):
        for volume in (500.0, 35.0):
            rows.append((f"wood tank {'joined' if joined else 'separate'} {volume:.0f} l", 0.0,
                         {**two, "mixing_valve_mode": "smart_read", "buffer_tank_volume": volume, "topology_layout": "two_tank_4way",
                          "wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0,
                          **({"tank_coupling": "joined", "pump_inlet": "joining_pipe"} if joined else {})}))
    for valve in ("none", "smart_read"):
        for name, kinds in (("1 floor", {"house": ["floor"]}), ("2 floors", two["zone_emitters"])):
            rows.append((f"hot water {name} {valve}", 0.0,
                         {"dhw_enabled": True, "mixing_valve_mode": valve, "buffer_tank_volume": 500.0, "zone_emitters": kinds,
                          **({"two_zone_mode": "on"} if name == "2 floors" else {})}))
    return rows


def built(config, evidence, nudge):
    from heatpump_optimizer import zone_groups as zg
    from heatpump_optimizer.thermal_model import ThermalParameters
    config = {"dhw_enabled": False, **config}
    groups = config.pop("groups", 0)
    config["zone_emitters"] = {zone: [{"kind": kind} for kind in kinds] for zone, kinds in config.pop("zone_emitters", {}).items()}
    answers = ["floor" if any(one["kind"] == "floor" for one in kinds) else "radiators" for kinds in config["zone_emitters"].values()]
    if answers:
        config.update(upper_floor_emitter=answers[0], lower_floor_emitter=answers[-1])
    p = replace(ThermalParameters.from_config(config), emitter_evidence=evidence, dhw_enabled=config["dhw_enabled"])
    if groups:
        p = replace(p, zone_groups=tuple(
            zg.ZoneGroupSpec(f"g{k}", f"g{k}", thermal_mass_kwh_per_k=3.0 + k, adjacency=((f"g{(k + 1) % groups}", 0.2),) if k == 0 else (),
                             **({"emitter_kind": "slab", "slab_mass_kwh_per_k": 4.0, "slab_transfer_kw_per_k": 0.4} if k else {})) for k in range(groups)))
    else:
        p = replace(p, two_zone_enabled=len(answers) == 2)
    more = 1.0 + nudge
    return replace(p, slab_heat_transfer=p.slab_heat_transfer * more, heat_loss_coefficient=p.heat_loss_coefficient * more,
                   upper_floor_heat_loss=p.upper_floor_heat_loss * more, lower_floor_heat_loss=p.lower_floor_heat_loss * more)


def measure(rows, nudge):
    """One line of JSON per house: its name and, by part, every float as hex."""
    tree = Path.cwd()
    sys.path[:0] = [str(tree / part) for part in ("tests/hastub", "tests", "custom_components")]
    import numpy as np
    from heatpump_optimizer import optimizer as om, sysid, valve_store as vs
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalState, WeatherSeries
    from profiles import solve_inputs

    def told(state):
        return None if state is None else {f.name: getattr(state, f.name) for f in fields(state)}

    def flat(value):
        if isinstance(value, dict):
            return {key: flat(v) for key, v in value.items()}
        if isinstance(value, (list, tuple, np.ndarray)):
            return [flat(v) for v in value]
        return float(value).hex() if isinstance(value, (float, np.floating)) else repr(value)

    for name, evidence, config in rows:
        rng = np.random.default_rng(20270101)
        model = ThermalModel(built(config, evidence, nudge))
        p = model.params
        assert ("wood" in name) == p.two_tank_modelled and ("joined" in name) == vs.tanks_coupled(p), name
        wood, valved = p.two_tank_modelled, p.mixing_valve_mode != "none"
        start = ThermalState(
            room_temperature=20.4, slab_temperature=23.0, upper_floor_temperature=20.6, lower_floor_temperature=20.2,
            buffer_tank_temperature=33.0, outdoor_temperature=-6.0, wood_tank_temperature=45.0 if wood else None)
        out, wind, rain, sun = rng.uniform(-12, 6, N), rng.uniform(0, 8, N) * (rng.random(N) < 0.7), rng.uniform(0, 2, N) * (rng.random(N) < 0.3), rng.uniform(0, 400, N)
        free, power = rng.uniform(0, 2, N) * (rng.random(N) < 0.3), rng.uniform(0, 4, (3, N)) * (rng.random((3, N)) < 0.7)
        power[:, 5] = 30.0  # past what the emitters can pass: the heat they refuse
        room_heat = rng.uniform(0, 0.5, (N, len(p.zones)))

        def walk(source=None):
            state, got = start, []
            for i in range(N):
                state = model.simulate_step(
                    state, float(power[0, i]), float(out[i]), float(wind[i]), float(rain[i]), float(sun[i]), 0.25, float(free[i]),
                    hour_of_day=i * 0.25, source=source, room_heat_kw=tuple(room_heat[i].tolist()) if i % 3 == 0 else None,
                    measured_heat_kw=4.0 if i == 7 else None)
                got += [told(state), model._step_buffer_refused, model._step_wood_refused, model._step_source_kw, model._step_emitter_kwh]
            return got

        weather = WeatherSeries(outdoor_temps=out, wind_speeds=wind, precipitation=rain, solar_radiation=sun, external_heat_kw=free, room_heat_kw=room_heat)
        sky = (-6.0, 3.0, 0.0, 120.0)
        circuits = vs._valve_draw_circuits(model, start, *sky[:3]) if valved else None
        levels = (18.0, 27.0, 36.0, 60.0) if valved else (0.0, 2.0, 5.0, 9.0)
        parts = {
            "step": walk(), "batch": model.simulate_trajectory_batch(start, power, weather, dt_hours=0.25),
            "held": [(told(held), kw) for held, kw in (sysid._held_equilibrium(model, t, o) for t, o in ((20.0, -10.0), (21.3, 2.0), (22.0, 9.0)))],
            "top": [(told(held), kw) for held, kw in (vs._settled_groups(model, start, sky, circuits, level) for level in levels)]
            + ([told(vs.valve_top_equilibrium(model, start, o, 3.0, 0.0, 120.0)) for o in (-15.0, -3.0, 9.0)] if valved else []),
        }
        if valved and not wood and not p.slab_fed_direct:
            parts.update({key: walk(vs.SourceStep(cap, None, 5.0)) for key, cap in (("capped", 1.0), ("uncapped", float("inf")))})
        if p.dhw_enabled:
            steps = 8
            plan = om.HeatPumpOptimizer(model, om.OptimizationConfig()).optimize(inputs=solve_inputs(
                initial_state=start, prices=np.array([1.0, 2.0, 0.5, 1.5] * (steps // 4)), outdoor_temps=out[:steps],
                wind_speeds=wind[:steps], precipitation=rain[:steps], solar_radiation=sun[:steps]))
            parts["plan"] = [plan.power_schedule, plan.dhw_power_schedule, plan.predicted_cost]
        print(json.dumps([name, flat(parts)]), flush=True)


TIMED = ("1 floor one none 500 l e0", "1 floor one smart_read 500 l e0", "2 floors one,two none 500 l e0", "2 floors one,two smart_read 500 l e0", "3 groups smart_read")


def clock(rows):
    """One line of JSON: the least microseconds a step took, by house and source."""
    import time
    import numpy as np
    sys.path[:0] = [str(Path.cwd() / part) for part in ("tests/hastub", "tests", "custom_components")]
    from heatpump_optimizer import valve_store as vs
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalState, WeatherSeries
    power, least = np.random.default_rng(1).uniform(0, 4, (12, 48)), {}
    for name, evidence, config in rows:
        if name not in TIMED:
            continue
        model = ThermalModel(built(config, evidence, 0.0))
        for label, source in (("alone", None), ("capped", vs.SourceStep(1.0, None, 5.0))):
            if source is not None and "none" in name:
                continue
            series = None if source is None else vs.SecondSource(capacity_kw=np.full(48, source.capacity_kw), design_spread_k=5.0)
            weather = WeatherSeries(outdoor_temps=np.full(48, -3.0), second_source=series)
            took, batches = [], []
            for _ in range(12):
                state, begun = ThermalState(), time.process_time()
                for i in range(400):
                    state = model.simulate_step(state, 1.0 + i % 3, -3.0, 2.0, 0.0, 50.0, 0.25, source=source)
                took.append((time.process_time() - begun) / 400 * 1e6)
                begun = time.process_time()
                for _ in range(4):
                    model.simulate_trajectory_batch(ThermalState(), power, weather, dt_hours=0.25)
                batches.append((time.process_time() - begun) / 4 * 1e6)
            least.update({f"{name}_{label}_step": min(took), f"{name}_{label}_batch": min(batches)})
    print(json.dumps([least, time.process_time() / time.thread_time()]), flush=True)


def timed(before, after):
    least, threads = {before: {}, after: {}}, 0.0
    for _ in range(5):
        for tree in (before, after):
            out = subprocess.run([sys.executable, str(HERE), "--clock"], cwd=tree, stdout=subprocess.PIPE, text=True, check=True).stdout
            walks, factor = json.loads(out.splitlines()[-1])
            threads = max(threads, factor)
            for key, took in walks.items():
                least[tree][key] = min(took, least[tree].get(key, took))
    assert least[before].keys() == least[after].keys() and len(least[after]) == 16
    for key, took in least[after].items():
        print(f"RESULT time_{key.replace(' ', '_')}={took / least[before][key]:.3f} ratio ({least[before][key]:.1f} -> {took:.1f} us)")
    print(f"RESULT thread_factor={threads:.3f}")


def taken(tree, nudge=0.0, parts=2):
    """Every house's floats in ``tree``, by name."""
    runs = [subprocess.Popen([sys.executable, str(HERE), "--part", f"{k}/{parts}", "--nudge", repr(nudge)], cwd=tree,
                             stdout=subprocess.PIPE, text=True) for k in range(parts)]
    rows = {}
    for run in runs:
        text, _ = run.communicate()
        if run.returncode:
            raise SystemExit(f"{tree}: a part ended {run.returncode}")
        rows.update(json.loads(line) for line in text.splitlines() if line.startswith("["))
    return rows


def rooms_and_heat(walk):
    """The capped walk's temperatures of floors and groups, step by step, and the heat its emitters gave, kWh. ``walk`` holds five values a step."""
    names = ("room_temperature", "upper_floor_temperature", "lower_floor_temperature")
    groups = [state["zone_temperatures"] if isinstance(state["zone_temperatures"], list) else [] for state in walk[::5]]
    rooms = [kelvin for state, own in zip(walk[::5], groups) for kelvin in (*(state[name] for name in names), *own)]
    return ([float.fromhex(kelvin) for kelvin in rooms], sum(map(float.fromhex, walk[4::5])))


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--before")
    ask.add_argument("--after", default=str(repo_root(HERE)))
    ask.add_argument("--part")
    ask.add_argument("--nudge", type=float, default=0.0)
    ask.add_argument("--time", action="store_true")
    ask.add_argument("--clock", action="store_true")
    args = ask.parse_args()
    if args.clock:
        return clock(houses())
    if args.time:
        return timed(args.before, args.after)
    if args.part:
        k, parts = map(int, args.part.split("/"))
        return measure(houses()[k::parts], args.nudge)
    with ThreadPoolExecutor(2) as pool:
        before, after = pool.map(taken, (args.before, args.after))
    nudged = taken(args.after, 1e-12, parts=4)
    moved = {part: [name for name in after if before[name].get(part) != after[name].get(part)] for part in PARTS}
    for part, names in moved.items():
        for name in names:
            print(f"MOVED {part:8s} {name}")
    print(f"RESULT houses={len(after)} count")
    for part in PARTS:
        print(f"RESULT moved_{part}={len(moved[part])} of {sum(part in got for got in after.values())} count")
    capped = [(rooms_and_heat(before[name]["capped"]), rooms_and_heat(got["capped"])) for name, got in after.items() if "capped" in got]
    gaps = [b - a for (rooms, _), (now, _) in capped for a, b in zip(rooms, now, strict=True)]
    print(f"RESULT capped_colder={max(0.0, -min(gaps)):.4f} K")
    print(f"RESULT capped_warmer={max(gaps):.4f} K")
    print(f"RESULT capped_less_heat={max(0.0, max(was - now for (_, was), (_, now) in capped)):.4f} kWh")
    print(f"RESULT seen_nudge={sum(nudged[name] != after[name] for name in after)} count")


if __name__ == "__main__":
    main()

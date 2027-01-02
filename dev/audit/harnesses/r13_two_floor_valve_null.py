#!/usr/bin/env python3
"""#5138 null control: which houses plan, and is a plan that was made before the same to the last bit after?

Solves one short horizon (12 quarters) for a matrix of houses in two trees and
compares every float by its hex: the schedule, the cost, the reference's power
and its start and end state, and the steady house at four levels.

Matrix: one floor with one kind of emitter or two; two floors with one kind on
both, two on either and two on both; each without a valve, behind one, and (two
floors) with the slab around it; with a 500 l buffer tank and none; at emitter
evidence 0 and 1. Then two and three zone groups, without a valve and behind one.

RESULT planned_before, planned_after: houses whose solve returned a plan.
RESULT moved: houses planned in both trees with any float that differs. 0 wanted.
RESULT seen_nudge: the same comparison with this tree's slab transfer one part
in 1e12 larger; 0 would mean the comparison sees nothing.

Command:
  python3 dev/audit/harnesses/r13_two_floor_valve_null.py --before <tree at the base> [--after <tree>]
"""
from __future__ import annotations

import argparse
import itertools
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
STEPS = 12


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
    one, two = {"upper": ["radiators"], "lower": ["floor"]}, {"upper": ["radiators", "floor"], "lower": ["floor", "radiators"]}
    floors = {"one,one": one, "two,one": {**one, "upper": two["upper"]}, "one,two": {**one, "lower": two["lower"]}, "two,two": two}
    rows = []
    for tank, evidence in itertools.product((500.0, 0.0), (0.0, 1.0)):
        plant = {"buffer_tank_volume": tank}
        for valve in ("none", "smart_read"):
            for name, kinds in (("one", ["floor"]), ("two", ["floor", "radiators"])):
                rows.append((f"1 floor {name} {valve} {tank:.0f} l e{evidence:.0f}", evidence,
                             {**plant, "mixing_valve_mode": valve, "zone_emitters": {"house": kinds}}))
        for layout in ("none", "smart_read", "direct"):
            valve = {"mixing_valve_mode": "smart_read", "topology_layout": "valve_upper_direct_slab"} if layout == "direct" else {"mixing_valve_mode": layout}
            for name, kinds in floors.items():
                rows.append((f"2 floors {name} {layout} {tank:.0f} l e{evidence:.0f}", evidence,
                             {**plant, **valve, "two_zone_mode": "on", "zone_emitters": kinds}))
    for count, valve in itertools.product((2, 3), ("none", "smart_read")):
        rows.append((f"{count} groups {valve}", 0.0, {"mixing_valve_mode": valve, "buffer_tank_volume": 500.0, "groups": count}))
    return rows


def solve(rows, nudge):
    """One line of JSON per house: its name and every float as hex, or the error."""
    tree = Path.cwd()
    sys.path[:0] = [str(tree / part) for part in ("tests/hastub", "tests", "custom_components")]
    import numpy as np
    from heatpump_optimizer import optimizer as om, valve_store as vs, zone_groups as zg
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    from profiles import solve_inputs

    weather = {"outdoor_temps": np.linspace(-6.0, -3.0, STEPS), "wind_speeds": np.full(STEPS, 3.0),
               "precipitation": np.zeros(STEPS), "solar_radiation": np.linspace(0.0, 200.0, STEPS)}
    start = ThermalState(room_temperature=20.4, slab_temperature=23.0, upper_floor_temperature=20.6, lower_floor_temperature=20.2,
                         buffer_tank_temperature=33.0, outdoor_temperature=-6.0)

    def told(state):
        return [getattr(state, f.name) for f in fields(state)]

    def flat(value):
        if isinstance(value, (list, tuple, np.ndarray)):
            return [flat(v) for v in value]
        return float(value).hex() if isinstance(value, (float, np.floating)) else repr(value)

    for name, evidence, config in rows:
        config = {"dhw_enabled": False, **config}
        groups = config.pop("groups", 0)
        config["zone_emitters"] = {zone: [{"kind": kind} for kind in kinds] for zone, kinds in config.pop("zone_emitters", {}).items()}
        lists = list(config["zone_emitters"].values())
        answers = ["floor" if "floor" in kinds else "radiators" for kinds in lists]
        if answers:
            config.update(upper_floor_emitter=answers[0], lower_floor_emitter=answers[-1])
        params = ThermalParameters.from_config(config)
        known = {f.name for f in fields(params)}  # the position before R13-EMITTER-KNOWN, 0 or 1; the nameplate or the plan's own start since
        params = replace(params, dhw_enabled=False, **({"emitter_evidence": evidence} if "emitter_evidence" in known else {"emitters_rated": not evidence}))
        if groups:
            params = replace(params, zone_groups=tuple(
                zg.ZoneGroupSpec(f"g{k}", f"g{k}", thermal_mass_kwh_per_k=3.0 + k, adjacency=((f"g{(k + 1) % groups}", 0.2),) if k == 0 else (),
                                 **({"emitter_kind": "slab", "slab_mass_kwh_per_k": 4.0, "slab_transfer_kw_per_k": 0.4} if k else {})) for k in range(groups)))
        else:
            params = replace(params, two_zone_enabled=len(lists) == 2)
        params = replace(params, slab_heat_transfer=params.slab_heat_transfer * (1.0 + nudge))
        model = ThermalModel(params)
        opt = om.HeatPumpOptimizer(model, om.OptimizationConfig())
        try:
            plan = opt.optimize(inputs=solve_inputs(initial_state=start, prices=np.array([1.0, 2.0, 0.5] * (STEPS // 3)), **weather))
            inputs = om.WeatherSeries(**weather)
            held = om._thermostat_held_state(model, start, inputs, opt.target)
            power, end = opt._compute_baseline_power(inputs, start, 0.25)
            out = [plan.power_schedule, plan.predicted_cost, power, told(held), told(end)]
            sky = (-6.0, 3.0, 0.0, 120.0)
            circuits = vs._valve_draw_circuits(model, start, *sky[:3]) if params.mixing_valve_mode != "none" else None
            if params.several_zones:
                for level in (18.0, 27.0, 36.0, 60.0) if circuits else (0.0, 2.0, 5.0, 9.0):
                    state, kw = vs._settled_groups(model, start, sky, circuits, level)
                    out += [told(state), kw]
                out.append(None if circuits is None else repr(vs.valve_top_equilibrium(model, start, *sky)))
            print(json.dumps([name, flat(out)]), flush=True)
        except ValueError as error:
            print(json.dumps([name, str(error)]), flush=True)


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


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--before")
    ask.add_argument("--after", default=str(repo_root(HERE)))
    ask.add_argument("--part")
    ask.add_argument("--nudge", type=float, default=0.0)
    args = ask.parse_args()
    if args.part:
        k, parts = map(int, args.part.split("/"))
        return solve(houses()[k::parts], args.nudge)
    with ThreadPoolExecutor(2) as pool:
        before, after = pool.map(taken, (args.before, args.after))
    nudged = taken(args.after, 1e-12, parts=4)

    def plans(rows):
        return {name for name, got in rows.items() if not isinstance(got, str)}

    for name, *_ in houses():
        verdict = "no plan" if name not in plans(after) else "new plan" if name not in plans(before) else "same" if before[name] == after[name] else "MOVED"
        print(f"{name:42s} {verdict}")
    both = plans(before) & plans(after)
    print(f"RESULT houses={len(houses())}")
    print(f"RESULT planned_before={len(plans(before))}")
    print(f"RESULT planned_after={len(plans(after))}")
    print(f"RESULT moved={sum(before[name] != after[name] for name in both)}")
    print(f"RESULT seen_nudge={sum(nudged[name] != after[name] for name in plans(after))}")


if __name__ == "__main__":
    main()

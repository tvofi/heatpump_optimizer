#!/usr/bin/env python3
"""R13-SEAM-NOTICES null control: which kinds of house publish, plan or say anything else than before?

Builds each house's coordinator as ``tests/golden.py`` does (``capture_coordinator``: the published
data and every sensor), solves one short horizon (12 quarters) on its parameters (every field of the
plan, the trajectories included), and runs one input cycle, in two trees. Every value is compared by its text, a notice less its entry's suffix.

Matrix: one floor or two; a separate hot-water tank with disinfection, one without, a combi store,
and no hot water; no mixing valve, one watched and one controlled; a 500 l buffer tank and none.

RESULT houses, planned: the matrix, and the houses whose solve returned a plan in both trees.
RESULT moved_hot_water: houses with hot water where anything differs. 0 wanted.
RESULT moved_cold: houses without hot water where a field outside COLD differs. 0 wanted.
RESULT cold_restated: houses without hot water where a field of COLD differs (#5093).
RESULT seen_nudge: the same comparison with this tree's heat loss one part in 1e9 larger; 0 would
mean the comparison sees nothing.

Command:
  python3 dev/audit/harnesses/r13_notice_house_null.py --before <tree at the base> [--after <tree>]
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

HERE = Path(__file__).resolve()
STEPS = 12
#: What a house without hot water no longer states: a window, a hold, a disinfection cycle.
COLD = ("dhw_windows", "dhw_hold_hours", "dhw_in_demand_window", "dhw_next_window_in_hours", "dhw_legionella_cycle_active", "dhw_legionella_due_in_hours")

ZONES = {"one floor": {}, "two floors": {"upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
                                         "upper_floor_heat_loss": 0.08, "lower_floor_heat_loss": 0.07}}
_TANK = {"dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_windows": "06:00-08:30, 17:00-22:00"}
WATER = {"tank": {**_TANK, "dhw_legionella_enabled": True}, "tank, no disinfection": {**_TANK, "dhw_legionella_enabled": False},
         "combi store": {**_TANK, "dhw_combi_tank_enabled": True, "combi_store": "layered", "buffer_tank_volume": 500.0},
         "no hot water": {"dhw_enabled": False}}
VALVE = {"no valve": {}, "valve watched": {"mixing_valve_mode": "observe", "mixing_valve_target": 21.0},
         "valve controlled": {"mixing_valve_mode": "control", "mixing_valve_target": 21.0,
                              "mixing_valve_write_entity": "number.valve"}}
BUFFER = {"no buffer": {}, "buffer": {"buffer_tank_volume": 500.0}}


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
    return [(", ".join(names), {k: v for axis, name in zip((ZONES, WATER, VALVE, BUFFER), names) for k, v in axis[name].items()})
            for names in itertools.product(ZONES, WATER, VALVE, BUFFER)]


def flat(value, path=()):
    """``{path: text}`` of every leaf."""
    if isinstance(value, dict):
        return {k: v for key, sub in value.items() for k, v in flat(sub, (*path, str(key))).items()}
    if isinstance(value, (list, tuple)):
        return {k: v for i, sub in enumerate(value) for k, v in flat(sub, (*path, str(i))).items()}
    return {"/".join(path): float(value).hex() if isinstance(value, float) else repr(value)}


def take(rows, nudge):
    """Print each house's leaves in the tree this process runs in."""
    import asyncio
    import logging
    sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
    logging.disable(logging.CRITICAL)
    import numpy as np
    from golden import START, capture_coordinator, coordinator_scenarios
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer import optimizer as om
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    from profiles import solve_inputs
    base = coordinator_scenarios()["coord_minimal"]
    weather = {"outdoor_temps": np.linspace(-6.0, -3.0, STEPS), "wind_speeds": np.full(STEPS, 3.0),
               "precipitation": np.zeros(STEPS), "solar_radiation": np.linspace(0.0, 200.0, STEPS)}
    for name, extra in rows:
        config = {**base, **extra}
        params = ThermalParameters.from_config(config)
        for part in ("heat_loss_coefficient", "upper_floor_heat_loss"):
            setattr(params, part, getattr(params, part) * (1.0 + nudge))
        start = ThermalState(room_temperature=20.4, slab_temperature=23.0, upper_floor_temperature=20.6, lower_floor_temperature=20.2,
                             buffer_tank_temperature=42.0, dhw_temperature=47.0, outdoor_temperature=-6.0)
        try:
            plan = om.HeatPumpOptimizer(ThermalModel(params), om.OptimizationConfig()).optimize(
                inputs=solve_inputs(initial_state=start, start_time=START, prices=np.array([1.0, 2.0, 0.5] * (STEPS // 3)), **weather))
            solved = {k: np.asarray(v).tolist() if isinstance(v, (list, np.ndarray)) else v
                      for k, v in vars(plan).items() if k not in ("solve_time_ms", "timestamps")}
        except ValueError as error:
            solved = {"refused": str(error)}
        entry = FakeEntry(data=config, entry_id="house")
        coord = HeatPumpOptimizerCoordinator(FakeHass(), entry)
        asyncio.run(coord._update_current_state())
        said = sorted((i[1].removesuffix("_house"), i[2].get("translation_key")) for i in getattr(coord.hass, "issues", []))
        print(json.dumps([name, flat({"plan": solved, "published": capture_coordinator(config), "notices": said})]), flush=True)


def taken(tree, nudge=0.0, parts=2):
    """Every house's leaves in ``tree``, by name."""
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
        return take(houses()[k::parts], args.nudge)
    with ThreadPoolExecutor(2) as pool:
        before, after = pool.map(taken, (args.before, args.after))
    nudged = taken(args.after, 1e-9, parts=4)

    def differ(one, other):
        return {k for k in one.keys() | other.keys() if one.get(k) != other.get(k)}

    def cold_field(path):
        return any(part in COLD for part in path.split("/"))

    hot, outside, restated = 0, 0, 0
    for name, _ in houses():
        moved = differ(before[name], after[name])
        if "no hot water" in name:
            outside += any(not cold_field(k) for k in moved)
            restated += any(cold_field(k) for k in moved)
        else:
            hot += bool(moved)
        print(f"{name:60s} {len(moved):3d} {sorted(moved)[:12]}")
    print(f"RESULT houses={len(houses())}")
    print(f"RESULT planned={sum('plan/refused' not in before[n] and 'plan/refused' not in after[n] for n in before)}")
    print(f"RESULT moved_hot_water={hot}")
    print(f"RESULT moved_cold={outside}")
    print(f"RESULT cold_restated={restated}")
    print(f"RESULT seen_nudge={sum(bool(differ(after[n], nudged[n])) for n in after)}")


if __name__ == "__main__":
    main()

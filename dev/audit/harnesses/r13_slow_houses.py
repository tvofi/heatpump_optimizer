#!/usr/bin/env python3
"""R13-SEAM-SPEED: every kind of house behind a mixing valve that the setup can describe, and what a plan of a whole day takes in each.

Finding D9-s1-02 (#5434). Two figures per house, both in ``tests/work_budgets.json``, where they may only fall:

* the exact sub-steps one gradient walks, the schedules in them, and the package's function calls. ``tests/features_surface.py`` imports this file and holds them;
* ``pi4_s``: process CPU of one ``HeatPumpOptimizer.optimize`` of 96 quarters without a work budget, over the mean of
  ``stress.reference_solve`` sampled through it, times the 0.115 s a Raspberry Pi 4 takes for that solve. Good to about 10 % on one
  machine. Another kind of processor can end on up to 29 % more gradients, and so on that much more time.

PERTURBATION: "one tank" at 750 l in place of 35 l. NULL CONTROL: one house on one tree twice. Compare two trees on one machine only.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_slow_houses.py "one tank, 35 l" "one tank, 750 l"
    ... --all --jobs 3 --record     every house, and its figures written into tests/work_budgets.json
    ... --parts "two tanks, 35 l"   where a gradient's time goes, by function (cProfile)

RESULT thread_factor: the most processor time a reference solve took over its one thread's; 1 wanted.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import contextlib
import cProfile
import json
import os
import pstats
import subprocess
import sys
import time
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest import mock
for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")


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


ROOT = repo_root(__file__)
if __name__ == "__main__":
    sys.path[:0] = [str(ROOT / part) for part in ("tests/hastub", "custom_components", "tests")]

import golden  # noqa: E402
import numpy as np  # noqa: E402
from heatpump_optimizer import cop_law, optimizer, thermal_model, zone_physics  # noqa: E402
from heatpump_optimizer.thermal_model import WeatherSeries  # noqa: E402
from heatpump_optimizer.valve_store import SecondSource  # noqa: E402
from heatpump_optimizer.zone_groups import legacy_zone_groups  # noqa: E402
from heatpump_optimizer.zone_solver import ZoneComfort  # noqa: E402

BUDGETS = ROOT / "tests" / "work_budgets.json"

_VALVE = {"mixing_valve_mode": "manual", "buffer_max_temperature": 70.0}
_WOOD = {**_VALVE, "wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0}
_JOINED = {**_WOOD, "tank_coupling": "joined", "pump_inlet": "joining_pipe"}
_COP_MAP = cop_law.CopMap(
    (-15.0, -5.0, 2.0, 7.0, 15.0), (30.0, 40.0, 50.0, 60.0),
    ((2.9, 3.4, 3.9, 4.6, 5.4), (2.3, 2.8, 3.2, 3.8, 4.4), (1.8, 2.2, 2.6, 3.0, 3.5), (1.4, 1.7, 2.0, 2.4, 2.8)), False)


def _with_cop_map(built: dict[str, Any]) -> None:
    built["optimizer"].model.params.cop_map = _COP_MAP


def _with_bent_emitters(built: dict[str, Any]) -> None:
    """Radiators over a floor, both answered, whose output bends with the water's excess."""
    model = built["optimizer"].model
    model.params = replace(model.params, upper_floor_emitter="radiators", lower_floor_emitter="floor", emitter_evidence=1.0)


def _zone_groups(count: int) -> Any:
    """``count`` zone groups, the two floors' by turns, each with comfort limits of its own."""
    def edit(built: dict[str, Any]) -> None:
        optimizer = built["optimizer"]
        two = list(legacy_zone_groups(optimizer.model.params))
        groups = tuple(replace(two[k % 2], group_id=f"g{k}", adjacency=()) for k in range(count))
        optimizer.model.params = replace(optimizer.model.params, zone_groups=groups)
        optimizer.config = replace(optimizer.config, zones=tuple(
            ZoneComfort(group.group_id, min_c=20.0, day_c=21.0, night_c=20.5) for group in groups))
    return edit


def _second_source(built: dict[str, Any]) -> None:
    built["optimizer"].model.params.second_source = True
    steps = len(built["outdoor"])
    built["more"] = {"second_source": SecondSource(capacity_kw=np.full(steps, 3.0), hold_temp_c=None, design_spread_k=5.0),
                     "source_cost": np.full(steps, 1.2)}


def _with_clamped_pump(built: dict[str, Any]) -> None:
    """A pump that runs between its least and its full power, or not at all: every install with a power switch and no frequency entity."""
    built["optimizer"].config = replace(built["optimizer"].config, clamp_planned_levels=True)


#: Two choices of the setup are left out, as the solver has the same house for another: a slab shunt is not modelled ("one tank"),
#: and a tank in tank differs from a uniform store by its form's defaults alone.
#: kind: its litres, its configuration, its edit, and the floors and hot water it is made with.
_KINDS: dict[str, tuple[tuple[int, ...], dict[str, Any], Any, dict[str, bool]]] = {
    "one tank": ((10, 20, 35, 60, 100, 200, 750), _VALVE, None, {}),
    "one tank, one zone": ((10, 35, 100), _VALVE, None, {"two_zone": False}),
    "one tank, hot water": ((10, 35), _VALVE, None, {"dhw": True}),
    "two tanks": ((10, 35, 60, 100, 200, 750), _WOOD, None, {}),
    "two tanks, one zone": ((35, 100), _WOOD, None, {"two_zone": False}),
    "two tanks, hot water": ((35, 100), _WOOD, None, {"dhw": True}),
    "joined tanks": ((35, 100, 200, 750), _JOINED, None, {}),
    "upper valved, slab direct": ((10, 35), {**_VALVE, "topology_layout": "valve_upper_direct_slab"}, None, {}),
    "valve set by the plan": (
        (35,), {**_VALVE, "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve_write"}, None, {}),
    "COP map": ((10, 35), _VALVE, _with_cop_map, {}),
    "two tanks, COP map": ((100, 200), _WOOD, _with_cop_map, {}),
    "bent emitters": ((10, 35), _VALVE, _with_bent_emitters, {}),
    "bent emitters, two tanks": ((35,), _WOOD, _with_bent_emitters, {}),
    "two zone groups": ((35,), _VALVE, _zone_groups(2), {}),
    "two zone groups, two tanks": ((35, 100), _WOOD, _zone_groups(2), {}),
    "three zones": ((35,), _VALVE, _zone_groups(3), {}),
    "two tanks, three zones": ((100,), _WOOD, _zone_groups(3), {}),
    "eight zones": ((35,), _VALVE, _zone_groups(8), {}),
    "second source": ((35, 60, 750), _VALVE, _second_source, {}),
    "wood coil": ((35, 100), {**_WOOD, "dhw_wood_coil_enabled": True}, None, {"dhw": True}),
    "combi store, layered": ((300,), {**_VALVE, "dhw_enabled": True, "combi_store": "layered"}, None, {"dhw": True}),
    "combi store, uniform": ((300,), {**_VALVE, "dhw_enabled": True, "combi_store": "uniform"}, None, {"dhw": True}),
    "combi store, layered, one zone": (
        (300,), {**_VALVE, "dhw_enabled": True, "combi_store": "layered"}, None, {"two_zone": False, "dhw": True}),
    "pump on or off only": ((35,), _VALVE, _with_clamped_pump, {}),
    "pump on or off only, hot water": ((35,), _VALVE, _with_clamped_pump, {"dhw": True}),
    "pump on or off only, two tanks": ((100,), _WOOD, _with_clamped_pump, {}),
    "pump on or off only, two tanks, hot water": ((35, 100), _WOOD, _with_clamped_pump, {"dhw": True}),
    "four-way valve, two tanks": ((100,), {**_WOOD, "topology_layout": "two_tank_4way"}, None, {}),
}

HOUSES: dict[str, tuple[str, int]] = {f"{kind}, {litres} l": (kind, litres) for kind, row in _KINDS.items() for litres in row[0]}


def built(name: str) -> dict[str, Any]:
    """``golden.make``'s bundle for the house ``name`` of :data:`HOUSES`, and under ``more`` the solve inputs only it has."""
    kind, litres = HOUSES[name]
    _, config, edit, made_with = _KINDS[kind]
    warm = 50.0 if "combi_store" in config else 32.0
    state = {"buffer_tank_temperature": warm, **({"wood_tank_temperature": 55.0} if "wood_tank_volume" in config else {})}
    house = golden.make(**{"two_zone": True, "dhw": False, **made_with},
                        config_overrides={**config, "buffer_tank_volume": float(litres)}, state_overrides=state)
    house["more"] = {}
    if edit is not None:
        edit(house)
    return house


def gradient_batch(house: dict[str, Any], free_kw: float = 0.0, **state: float) -> dict[str, np.ndarray | None]:
    """The tracks of one gradient's batch: a day at seven tenths of full power, 1.5 h on and 1.5 h off, and the same with each step moved.
    ``free_kw`` heats the wood tank, or the one tank, all day, and ``state`` replaces what the house opens at."""
    model, steps = house["optimizer"].model, len(house["outdoor"])
    plan = np.where(np.arange(steps) // 6 % 2 == 0, 0.7 * model.params.max_electrical_power, 0.0)
    weather = WeatherSeries(
        outdoor_temps=house["outdoor"], wind_speeds=house["wind"], precipitation=house["rain"], solar_radiation=house["solar"],
        external_heat_kw=np.full(steps, free_kw) if free_kw else None, second_source=house["more"].get("second_source"))
    return dict(model.simulate_trajectory_batch(replace(house["state"], **state), np.vstack([plan, plan + 1e-4 * np.eye(steps)]), weather))


@contextlib.contextmanager
def counted() -> Iterator[SimpleNamespace]:
    """Counts the sub-steps walked behind a valve, the ones walked twice too, and the schedules of each."""
    seen, real = SimpleNamespace(sub_steps=0, sub_step_rows=0), zone_physics._valved_flows

    def walked(p: Any, circuits: Any, rooms: Any, node: Any, buffer: Any, *rest: Any) -> Any:
        seen.sub_steps += 1
        seen.sub_step_rows += len(buffer)
        return real(p, circuits, rooms, node, buffer, *rest)

    with mock.patch.object(zone_physics, "_valved_flows", walked):
        yield seen


@contextlib.contextmanager
def asked_at_once() -> Iterator[None]:
    """The walk as the law is written: every sub-step asks the tanks' bounds itself."""
    with mock.patch.object(zone_physics._Reach, "asked", property(lambda _self: 1, lambda _self, _steps: None), create=True):
        yield


def work_of(name: str) -> dict[str, int]:
    """The exact work of one gradient of the house ``name``."""
    house = built(name)
    with counted() as seen:
        gradient_batch(house)
    return {**vars(seen), "calls": calls_of(house)}


def calls_of(house: dict[str, Any]) -> int:
    """The integration's function calls in one gradient of ``house``, exact: one before it fills the caches, so that none of an
    earlier house count. The sub-steps alone do not tell a walk that asks the tanks' bounds in each of them from one that does not."""
    from replay import PackageCalls

    gradient_batch(house)
    with PackageCalls(Path(zone_physics.__file__).parent) as counter:
        gradient_batch(house)
    return counter.calls


def budgets() -> dict[str, Any]:
    held: dict[str, Any] = json.loads(BUDGETS.read_text())
    return held


#: Seconds of ``stress.reference_solve`` on a Raspberry Pi 4, by D9-criteria.md's factor of five over the box that recorded 23 ms.
PI4_REFERENCE_S = 0.115
#: Trajectory batches between two samples of the reference.
SAMPLE_EVERY = 30


def solved(name: str) -> dict[str, float]:
    """One whole solve of the house ``name``: its seconds, gradients, sub-steps and the time of each."""
    from profiles import solve_inputs
    from stress import reference_solve

    house = built(name)
    inputs = solve_inputs(
        initial_state=house["state"], prices=house["prices"], outdoor_temps=house["outdoor"], wind_speeds=house["wind"],
        precipitation=house["rain"], solar_radiation=house["solar"], start_time=golden.START, **house["more"])
    reference, spent, batches, gradients = [], 0.0, 0, 0
    batch, fused = thermal_model.ThermalModel.simulate_trajectory_batch, optimizer._fused_value_and_gradient

    def sampled(*args, **kwargs):
        nonlocal spent, batches
        if batches % SAMPLE_EVERY == 0:
            began = time.process_time()
            reference.append(reference_solve()[1])
            spent += time.process_time() - began
        batches += 1
        return batch(*args, **kwargs)

    def counting(*args, **kwargs):
        inner = fused(*args, **kwargs)

        def one(*point):
            nonlocal gradients
            gradients += 1
            return inner(*point)
        return one

    thermal_model.ThermalModel.simulate_trajectory_batch, optimizer._fused_value_and_gradient = sampled, counting
    reference_solve()
    with counted() as seen:
        began = time.process_time()
        house["optimizer"].optimize(inputs=inputs)
        cpu = time.process_time() - began - spent
    began, alone = time.process_time(), time.thread_time()
    for _ in range(10):  # a solve runs in threads of its own, so BLAS's are looked for beside it
        reference_solve()
    factor = (time.process_time() - began) / max(time.thread_time() - alone, 1e-9)
    pi4_s = cpu * 1000.0 / (sum(reference) / len(reference)) * PI4_REFERENCE_S
    return {"pi4_s": round(pi4_s), "gradients": gradients, "us_per_sub_step": round(1e6 * pi4_s / max(seen.sub_steps, 1)),
            "thread_factor": round(factor, 2)}


def parts(name: str, runs: int = 5) -> None:
    """Print where the time of ``name``'s gradient goes."""
    house, profile = built(name), cProfile.Profile()
    gradient_batch(house)
    profile.enable()
    for _ in range(runs):
        gradient_batch(house)
    profile.disable()
    pstats.Stats(profile).sort_stats("cumulative").print_stats(28)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", maxsplit=1)[0])
    ap.add_argument("houses", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--parts", action="store_true")
    ap.add_argument("--one", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.one:
        print(json.dumps(solved(args.houses[0])))
        return 0
    if args.parts:
        for name in args.houses:
            parts(name)
        return 0
    names = list(HOUSES) if args.all else args.houses

    def apart(name: str) -> dict[str, float]:
        ran = subprocess.run([sys.executable, __file__, "--one", name], capture_output=True, text=True, check=True)
        figures: dict[str, float] = json.loads(ran.stdout.splitlines()[-1])
        factors.append(figures.pop("thread_factor"))
        print(f"RESULT {name}: {figures}", flush=True)
        return figures

    factors: list[float] = []
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        measured = dict(zip(names, pool.map(apart, names)))
    print(f"RESULT thread_factor={max(factors, default=1.0)}")
    if args.record:
        held = json.loads(BUDGETS.read_text()) if BUDGETS.exists() else {"replayed_day": {}, "houses": {}}
        for name, figures in measured.items():
            held["houses"][name] = {**held["houses"].get(name, {}), **work_of(name), **figures}
        BUDGETS.write_text(json.dumps(held, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

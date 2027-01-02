#!/usr/bin/env python3
"""Whether a what-if that asks for nothing is solved from the plan's own inputs, and what follows a failed one (#5221).

Metric: ``ask`` prints, per house, the fields of the solver's configuration, house and inputs in which a what-if that
    changes nothing differs from the plan: the card's ask, then a background ask against the plan's record. Houses: the
    twelve of ``HOUSES`` and every install row of ``tests/generality_matrix.py``;
    ``answer`` solves the plan and the card's ask in each of ``HOUSES`` and prints the ask's ``cost_delta``;
    ``plan`` prints a hash of the plan's own configuration, house and inputs in each house of ``ask``: equal
    lines from two trees are equal plans;
    ``month`` prints a floor's, a cap's and a schedule's monthly steady figures with the house quiet, a car on charge,
    a manual plan and a fire, and counts those that are not the quiet house's;
    ``stale`` prints 1 if the rate-limited call right after a failed what-if answers the success before it, else 0.
Source: the real coordinator of ``--repo`` on ``tests/plants.py``'s injected series; ``ask`` reads the job and runs no solve.
Run: PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_solve_inputs.py ask|answer|month|plan|stale [--repo DIR] [--perturb]
Expect: at the head ``differing_fields=0``, ``houses_moved=0`` and ``stale_success_returned=0``; at 4989674191b5 all above 0;
    ``plan`` and ``month`` print the same lines at both, and ``month`` 0.
Null control: at 4989674191b5 a house with no limit of its own differs in the fuel's price alone, which prices no heat
    there, and its ``answer`` is 0 at both ends. ``--perturb`` takes the manual
    pins (``ask``, ``answer``; ``plan`` moves the first) or the failure (``stale``) away from the head's own answer, and the counts leave 0.
"""
from __future__ import annotations

import argparse
import asyncio
import contextlib
import dataclasses
import hashlib
import logging
import os
import sys
from datetime import timedelta
from pathlib import Path
from unittest import mock

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

args = argparse.ArgumentParser()
args.add_argument("arm", choices=("ask", "answer", "month", "plan", "stale"))
args.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
args.add_argument("--perturb", action="store_true")
OPT = args.parse_args()
sys.path[:0] = [f"{OPT.repo}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)

import generality_matrix as gm  # noqa: E402
import numpy as np  # noqa: E402
from harness import FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from plants import _R9F13_NOW as NOW, _r9f13_make as make  # noqa: E402

from heatpump_optimizer import coordinator as cm, manual_plan, price_tiles, whatif  # noqa: E402
from heatpump_optimizer.away import AwayState  # noqa: E402
from heatpump_optimizer.inputs import source_polls  # noqa: E402

FUSE = {"fuse_guard_enabled": True, "main_fuse_amperes": 16}
SILENT = {"quiet_silent_windows": "00:00-23:45", "silent_mode_power_fraction": 0.9,
          "heat_pump_capacity_limited_entity": "switch.silent", "heat_pump_power_entity": "sensor.kw"}


def pins(c):
    slot = {"start": (NOW + timedelta(hours=2)).isoformat(), "end": (NOW + timedelta(hours=5)).isoformat()}
    c._manual_override = manual_plan.build_override(
        dhw_slots=None, space_slots=[slot], expires_at=NOW + timedelta(hours=12), now=NOW)


def away(c):
    c._away_state = AwayState(active=True, setback_temperature=16.0, target_temperature=16.0, hours_until_return=None)


def died(c):
    """4.2 kW drawn under a silent flag on ``on`` for 7 h, after hass had seen its source poll."""
    for eid, value, hours, unit in (("switch.silent", "on", 7, None), ("sensor.kw", "4.2", 0, "kW")):
        at = NOW - timedelta(hours=hours)
        c.hass.states.set(eid, FakeState(value, last_updated=at, last_reported=at, unit=unit))
    source_polls(c.hass, "switch.silent", FakeState("on", last_updated=NOW - timedelta(hours=8), last_reported=NOW - timedelta(hours=7)))


#: House: its options and what its live state holds.
HOUSES = {
    "one zone": ({}, None),
    "two zones, hot water": ({"two_zone_mode": "on", "dhw_tank_volume": 200.0}, None),
    "buffer tank, manual valve": ({"buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"}, None),
    "buffer tank, smart valve": ({"buffer_tank_volume": 750.0, "mixing_valve_mode": "smart_read"}, None),
    "manual pins": ({}, pins),
    "fuse guard": (FUSE, lambda c: setattr(c, "_measured_house_power", 8.0)),
    "learned capacity": ({"capacity_curve_enabled": True},
                         lambda c: c._learned.capacity_envelope.update({b: [4.0, 500] for b in range(-6, 6)})),
    "free heat": ({}, lambda c: setattr(c, "_external_heat_forecast", lambda n: np.full(n, 0.5))),
    "economy": ({}, lambda c: setattr(c, "_mode", cm.MODE_ECONOMY)),
    "away": ({"dhw_tank_volume": 200.0}, away),
    "silent flag whose polling source died": (SILENT, died),
    "silent-mode slot stored as a list": ({**SILENT, "heat_pump_power_entity": ["sensor.kw"]}, None),
}


def differing(a, b, path=""):
    """The dotted names of the fields in which two records differ."""
    if dataclasses.is_dataclass(a) and dataclasses.is_dataclass(b):
        return [x for f in dataclasses.fields(a) if not f.name.endswith(("_cache", "_memo"))
                for x in differing(getattr(a, f.name), getattr(b, f.name), f"{path}.{f.name}")]
    a, b = (v.tolist() if isinstance(v, np.ndarray) else getattr(v, "__dict__", v) for v in (a, b))
    return [] if repr(a) == repr(b) else [path[1:]]


def solving(job, plan=None):
    """The coordinator with a plan in place and ``job`` in the solver's."""
    plan = object() if plan is None else plan
    stack = contextlib.ExitStack()
    stack.enter_context(mock.patch.object(cm, "_await_optimize", job))
    stack.enter_context(mock.patch.object(
        cm.HeatPumpOptimizerCoordinator, "_optimization_result", property(lambda _c: plan)))
    return stack


def background(coord, ask, record):
    if hasattr(coord, "_simulate_against"):
        return coord._simulate_against(ask, base=record)
    return coord.async_simulate(ask, limited=False, base=record)


async def house(name, coord):
    """The fields each of the two asks differs in; None where no plan or no job was built."""
    jobs = []

    async def keep(_hass, optimizer, inputs):
        jobs.append((optimizer.config, optimizer.model.params, inputs))
        raise RuntimeError("the job is the measurement")

    with solving(keep):
        record = coord._solve_record(cm.plan_step_start(NOW), coord._forecast_arrays(NOW))
        with contextlib.suppress(TypeError):  # 4989674191b5 raises in every ask with a slot stored as a list
            await coord.async_simulate({}, limited=False)
            await background(coord, {"comfort_weight": record.config.comfort_weight}, record)
    live = (record.config, record.params, record.inputs)
    if OPT.perturb:
        for _, _, i in jobs:
            object.__setattr__(i, "limits", dataclasses.replace(i.limits, space_pins=None))
    if len(jobs) != 2:
        print(f"HOUSE {name}: {len(jobs)} of 2 asks reached the solver", flush=True)
        return None
    got = [sorted({x for a, b in zip(live, job) for x in differing(a, b)}) for job in jobs]
    print(f"HOUSE {name}: card {len(got[0])} {got[0]} background {len(got[1])} {got[1]}", flush=True)
    return sum(map(len, got))


def leaves(o, path=""):
    if dataclasses.is_dataclass(o):
        return [x for f in dataclasses.fields(o) if not f.name.endswith(("_cache", "_memo"))
                for x in leaves(getattr(o, f.name), f"{path}.{f.name}")]
    return [f"{path}={o.tolist() if isinstance(o, np.ndarray) else getattr(o, '__dict__', o)!r}"]


async def planned(name, coord):
    record = coord._solve_record(cm.plan_step_start(NOW), coord._forecast_arrays(NOW))
    if OPT.perturb and record.inputs.limits.space_pins is not None:
        record.inputs.limits.space_pins[0] += 1.0
    fields = [x for part in (record.config, record.params, record.inputs) for x in leaves(part)]
    print(f"HOUSE {name}: {hashlib.sha256(chr(10).join(fields).encode()).hexdigest()[:16]} of {len(fields)} fields", flush=True)


def coordinators():
    """Each of ``HOUSES``, then each install row; None in place of an install the integration refuses."""
    for name, (extra, state) in HOUSES.items():
        coord = make(f"si_{name}", extra)[2]
        if state is not None:
            state(coord)
        yield name, coord
    axes, _totals, spec = gm.load_population(gm.ROOT)
    for index, row in enumerate(gm.generate_covering_array(axes)):
        config = gm.row_to_config(row, spec)
        for key in ("indoor_temp_entity", "outdoor_temp_entity", "price_source"):
            config.pop(key, None)
        try:
            hass, _entry, coord = make(f"matrix_{index}", config)
        except Exception as err:  # noqa: BLE001 - a refused install has no plan at either end
            print(f"HOUSE row {index:03d}: refused {type(err).__name__}", flush=True)
            yield f"row {index:03d}", None
            continue
        for value in config.values():
            if isinstance(value, str) and ".matrix_" in value and hass.states.get(value) is None:
                hass.states.set(value, FakeState("20.0"))
        yield f"row {index:03d}", coord


def plan() -> None:
    dt_util.freeze(NOW)
    for name, coord in coordinators():
        if coord is not None:
            asyncio.run(planned(name, coord))


def ask() -> None:
    dt_util.freeze(NOW)
    houses = list(coordinators())
    counts = [asyncio.run(house(name, coord)) for name, coord in houses if coord is not None]
    solved = [c for c in counts if c is not None]
    print(f"RESULT houses={len(solved)} count")
    print(f"RESULT refused={len(houses) - len(counts)} count")
    print(f"RESULT unsolved={len(counts) - len(solved)} count")
    print(f"RESULT houses_differing={sum(c > 0 for c in solved)} count")
    print(f"RESULT differing_fields={sum(solved)} count")


async def answered(coord):
    """The ``cost_delta`` of the card's ask for nothing, against the plan solved from the same readings."""
    async def solve(_hass, optimizer, inputs):
        if OPT.perturb:
            inputs = dataclasses.replace(inputs, limits=dataclasses.replace(inputs.limits, space_pins=None))
        return cm.optimize_in_process(optimizer, inputs)

    record = coord._solve_record(cm.plan_step_start(NOW), coord._forecast_arrays(NOW))
    plan = cm.optimize_in_process(cm.HeatPumpOptimizer(cm.ThermalModel(record.params), record.config), record.inputs)
    with solving(solve, plan):
        return await coord.async_simulate({}, limited=False)


def answer() -> None:
    dt_util.freeze(NOW)
    moved = 0
    for name, (extra, state) in HOUSES.items():
        coord = make(f"sa_{name}", extra)[2]
        if state is not None:
            state(coord)
        try:
            got = asyncio.run(answered(coord))
        except TypeError as err:
            got = {"error": str(err)}
        moved += got.get("cost_delta") != 0
        print(f"HOUSE {name}: plan {got.get('baseline_cost')} cost_delta {got.get('cost_delta')} {got.get('error', '')}", flush=True)
    print(f"RESULT houses={len(HOUSES)} count")
    print(f"RESULT houses_moved={moved} count")


async def months(coord, asks):
    async def solve(_hass, optimizer, inputs):
        return cm.optimize_in_process(optimizer, inputs)

    async def here(_hass, fn, *a):
        return fn(*a)

    record = coord._solve_record(cm.plan_step_start(NOW), coord._forecast_arrays(NOW))
    plan = cm.optimize_in_process(cm.HeatPumpOptimizer(cm.ThermalModel(record.params), record.config), record.inputs)
    with solving(solve, plan), mock.patch.object(cm, "_await_off_loop", here):
        got = [await coord.async_simulate(a, limited=False, steady=True) for a in asks.values()]
    return {n: (g.get(whatif.STEADY_KEY), g.get(price_tiles.SHIFTED_KEY)) for n, g in zip(asks, got)}


def month() -> None:
    dt_util.freeze(NOW)
    asks = {"floor 18": {"min_temp": 18.0}, "cap 3 kW": {"power_cap_kw": 3.0}, "schedule 22": {"target_temp": 22.0, "comfort_temp_day": 22.0}}
    states = {"quiet": None, "a car on charge": lambda c: setattr(c, "_measured_house_power", 9.0), "manual plan": pins,
              "a fire": lambda c: setattr(c, "_external_heat_forecast", lambda n: np.r_[np.full(8, 3.0), np.zeros(n - 8)])}
    rows = {}
    for name, state in states.items():
        coord = make(f"sm_{name}", {**FUSE, "main_fuse_phases": 3, "dhw_tank_volume": 200.0})[2]
        coord._measured_house_power = 0.5
        if state is not None:
            state(coord)
        rows[name] = asyncio.run(months(coord, asks))
        print(f"HOUSE {name}: {rows[name]}", flush=True)
    print(f"RESULT month_figures_moved={sum(rows[n][a] != rows['quiet'][a] for n in rows for a in asks)} count")


async def fail_after_success(coord):
    async def boom(*_a, **_k):
        raise RuntimeError("worker exploded")

    held = whatif.state_for(coord)
    held.answer = {"cost_delta": -1.0}
    with solving(boom):
        first = await coord.async_simulate({})
        if OPT.perturb:
            held.answer = {"cost_delta": -1.0}
        return first, await coord.async_simulate({})


def stale() -> None:
    dt_util.freeze(NOW)
    first, then = asyncio.run(fail_after_success(make("si_stale")[2]))
    print(f"failed call: {first}; next call: {then}")
    assert "error" in first and then["rate_limited"], "the precondition: a failure, then a limited call"
    print(f"RESULT stale_success_returned={int('error' not in then and 'cost_delta' in then)} count")


{"ask": ask, "answer": answer, "month": month, "plan": plan, "stale": stale}[OPT.arm]()

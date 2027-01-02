#!/usr/bin/env python3
"""R13-NZONE-ROOM-LAW: what a run of the room law takes, and what its ceilings are worth over days in the product's own house.

Two arms over ``HOUSES``, each a house of ``tests/room_plant.py``'s ``chosen`` at 96 quarters a day, every thermostat found open:

* ``--times``: process CPU of a day's first run, which searches whole, and of a later one, in seconds of a Raspberry Pi 4.
  The scale is ``r13_slow_houses.py``'s: 0.115 s for the mean of ``stress.reference_solve`` sampled beside it.
* ``--days N``: N days alike, planned every six hours from where the house really stands. One house runs each run's plan with its
  ceilings, the other the first plan. Cost: the bill and the product's comfort terms, and the heat missing at the end at the mean price.

PERTURBATION: ``--margin 0`` takes every gain. NULL CONTROL: ``alike``, where no ceiling is taken and the two houses cost the same.
Times compare on one machine only.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_room_law.py --times --jobs 2
    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_room_law.py --days 3 --jobs 4

RESULT thread_factor: the most processor time a run took over its wall clock; 1 wanted.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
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
sys.path[:0] = [str(ROOT / part) for part in ("tests/hastub", "custom_components", "tests")]

import numpy as np  # noqa: E402
import room_plant  # noqa: E402
from heatpump_optimizer import room_alloc, room_law  # noqa: E402
from heatpump_optimizer.emitters import nzone_start_uas  # noqa: E402
from heatpump_optimizer.thermal_model import WeatherSeries  # noqa: E402
from heatpump_optimizer.zone_groups import with_zone_temperatures, zone_arrays  # noqa: E402

PI4_S = 0.115
STEPS = 24  # quarters between two runs
HOUSES = {
    "alike": {"wants": (21.0,) * 3},
    "one cooler": {"wants": (21.0, 17.5, 21.0)},
    "one cooler, sunny": {"wants": (21.0, 16.0, 21.0), "sun": (0.3, 4.0, 0.3)},
    "one cooler, slabs": {"wants": (21.0, 17.5, 21.0), "slabs": (0, 2)},
    "one sunny slab": {"wants": (21.0,) * 3, "sun": (4.0, 0.3, 0.3), "slabs": (0,)},
    "one small emitter": {"wants": (21.0,) * 3, "emitter": (0.4, 1.0, 1.0)},
    "one cooler, hot water": {"wants": (21.0, 16.0, 21.0), "sun": (0.3, 4.0, 0.3), "hot_water": True},
    "eight rooms, two cooler": {"wants": (21.0, 17.5, 21.0, 21.0) * 2, "sun": (1.0, 3.0, 0.5, 0.5)},
}


def built(name):
    house = HOUSES[name]
    opt, inputs = room_plant.chosen(**house, hours=24.0, minutes=15.0)
    return opt, inputs, (room_law.Thermostat(None),) * len(house["wants"])


def run(opt, inputs, found, last):
    live = opt.optimize(inputs=inputs)
    hot = np.asarray(live.dhw_power_schedule) if opt.model.params.dhw_enabled else None
    began, wall = time.process_time(), time.monotonic()
    plan = room_alloc.plan_rooms(opt, inputs, room_alloc.Ask(np.asarray(live.power_schedule), hot, found, last))
    took = time.process_time() - began
    return plan, took, took / (time.monotonic() - wall)


def times(name):
    from stress import reference_solve
    opt, inputs, found = built(name)
    ruler = [reference_solve()[1] for _ in range(3)]
    first, whole_s, one = run(opt, inputs, found, None)
    ruler += [reference_solve()[1] for _ in range(3)]
    _, later_s, two = run(opt, inputs, found, first)
    scale = PI4_S / (float(np.mean(ruler + [reference_solve()[1] for _ in range(3)])) / 1000.0)
    return name, whole_s * scale, later_s * scale, max(one, two)


def turned(inputs, steps):
    """The same day ``steps`` quarters on."""
    series = inputs.forecast
    rolled = {name: np.roll(getattr(series, name), -steps) for name in ("prices", "outdoor_temps", "solar_radiation")}
    return replace(inputs, forecast=replace(series, **rolled), start_time=inputs.start_time + timedelta(minutes=15 * steps))


class _Horizon(Exception):
    """Carries a solve's horizon out of ``optimize``."""


def discomfort(opt, inputs, air):
    """What the product's objective charges for the rooms' ``air``, ``[K, steps + 1]``, over the first steps of ``inputs``' horizon."""
    def handed(optimizer, h, planner):
        raise _Horizon(h)

    try:
        opt.optimize(inputs=replace(inputs, instead=handed))
    except _Horizon as got:
        h = got.args[0]
    targets, low, high = (np.asarray(bound)[..., :air.shape[1] - 1] for bound in (h.comfort_targets, h.temp_min_bounds, h.temp_max_bounds))
    penalty, pull = opt._comfort_terms_batch(None, None, None, targets, low, high, np.maximum(targets - low, 1.0), zone_air=air[None])
    return float(penalty[0] + pull[0])


def lived(name, days, margin):
    """What ``days`` cost a house that runs the ceilings each run takes over ``margin``, infinite for the first plan alone, and how many runs took some."""
    room_alloc.MARGIN = margin  # both arms set it: a worker plays one house after the other
    opt, begun, found = built(name)
    p, state, last, taken = opt.model.params, begun.state, None, 0
    rooms, slab = np.arange(len(found)), np.flatnonzero(zone_arrays(p.zones).is_slab)
    bill, comfort = 0.0, 0.0
    for step in range(0, 96 * days, STEPS):
        inputs = replace(turned(begun, step), state=state)
        plan, _, _ = run(opt, inputs, found, last)
        last, taken = plan, taken + (plan.ceilings is not None)
        ceilings = np.full((96, len(rooms)), np.inf) if plan.ceilings is None else plan.ceilings
        sky = WeatherSeries(outdoor_temps=inputs.forecast.outdoor_temps, solar_radiation=inputs.forecast.solar_radiation, rooms=room_law.RoomLaw(
            ceilings, np.array(nzone_start_uas(p)), np.ones(len(rooms)), np.ones(len(rooms), dtype=bool)))
        walk = opt.model.simulate_trajectory_batch(state, plan.heat[None], sky, dt_hours=0.25)
        bill += float(inputs.forecast.prices[:STEPS] @ plan.heat[:STEPS]) * 0.25
        comfort += discomfort(opt, inputs, walk["zone_air"][0][:, :STEPS + 1])
        slabs = np.array(walk["zone_slab"][0][:, STEPS])
        state = with_zone_temperatures(p, state, walk["zone_air"][0][:, STEPS], slabs)
    zones, want = zone_arrays(p.zones), np.array(HOUSES[name]["wants"])
    held = float(np.minimum(walk["zone_air"][0][:, STEPS], want) @ zones.c_air + (np.minimum(slabs, want + 4.0) * zones.c_slab)[slab].sum())
    return bill, comfort, held, taken


def day_row(job):
    name, days, margin = job
    return name, lived(name, days, np.inf), lived(name, days, margin)


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--times", action="store_true")
    ask.add_argument("--days", type=int, default=0)
    ask.add_argument("--margin", type=float, default=room_alloc.MARGIN)
    ask.add_argument("--jobs", type=int, default=2)
    ask.add_argument("--only", default="")
    args = ask.parse_args()
    names, factor = [n for n in HOUSES if args.only in n], 1.0
    with ProcessPoolExecutor(args.jobs) as pool:
        if args.times:
            for name, whole, later, ratio in pool.map(times, names):
                factor = max(factor, ratio)
                print(f"{name:26s} first run {whole:5.0f} s, a later one {later:5.0f} s on a Raspberry Pi 4", flush=True)
        for name, first, law in pool.map(day_row, [(n, args.days, args.margin) for n in names] if args.days else []):
            missing = (first[2] - law[2]) / 3.0  # kWh of the pump's at a mean COP of 3 and the mean price, 1
            print(f"{name:26s} first plan {first[0]:8.2f} + comfort {first[1]:8.2f} | with ceilings {law[0] + missing - first[0]:+8.2f} {law[1] - first[1]:+9.2f} "
                  f"| together {law[0] + missing + law[1] - first[0] - first[1]:+9.2f}, taken {law[3]}", flush=True)
    print(f"RESULT thread_factor={factor:.2f} ratio")


if __name__ == "__main__":
    main()

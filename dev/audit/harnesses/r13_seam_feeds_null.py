#!/usr/bin/env python3
"""R13-SEAM-FEEDS null control: does a house whose feeds answer get another plan, write, view or stored value?

Runs two whole cycles of the coordinator, half an hour apart, for a matrix of
houses in two trees, and compares everything a cycle leaves: the payload bar
its clocks, the service calls and the stores on disk. Prices and weather come
in through the production fetches (a scripted Tibber reply, the weather
entity's service), so no name inside a tree is used and the trees may differ.

Matrix: one floor, two floors and named zones, heated by a floor or by
radiators; each valve mode; a 500 l buffer tank, none, and one combi store; hot
water on and off. Every house with an outdoor thermometer and without. By
default the sixteen houses in which every two of those values meet; --all is the
full product, 96 houses and some hours.

RESULT moved_thermometer: houses with a thermometer that differ while both feeds answer. 0 wanted.
RESULT moved_forecast_only: houses without one that differ while both feeds answer: the first cycle of a start stood on the
  model's default there (D1-s2-01), so they move by the repair.
RESULT moved_unexplained: of those, houses whose first cycle did not stand on that default in the before tree. 0 wanted.
RESULT moved_silent: houses without a thermometer that differ while the weather entity answers with no rows:
  the fault of D1-s2-01, so 0 would mean the comparison sees nothing.
RESULT colder_silent: of those, houses planned less heat in the after tree at -15 degC. 0 wanted.

A solve without a tank can end elsewhere when the machine is busy: run a moved house again with both trees the same
(--after <the tree at the base>) before it is read as a difference.

Command:
  python3 dev/audit/harnesses/r13_seam_feeds_null.py --before <tree at the base> [--after <tree>] [--only <text in the name>] [--all]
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
CLOCKS = ("last_optimization", "next_optimization", "solve_time_ms")
#: (arm, outdoor thermometer, the weather entity answers with rows)
ARMS = (("thermometer", True, True), ("forecast only", False, True), ("silent weather", False, False))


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


def houses(every=False):
    """Each house's name and configuration: the whole matrix, or sixteen that hold every pair of its values."""
    floors = [
        ("1 floor slab", {"two_zone_mode": "off", "lower_floor_emitter": "floor"}),
        ("1 floor radiators", {"two_zone_mode": "off", "lower_floor_emitter": "radiators"}),
        ("2 floors radiators over slab", {"two_zone_mode": "on", "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor"}),
        ("zones", {"two_zone_mode": "off", "zone_groups": [
            {"id": "a", "label": "A", "emitter": "floor", "sensor_entity": "sensor.a", "area_m2": 60.0},
            {"id": "b", "label": "B", "emitter": "radiators", "sensor_entity": "sensor.b", "area_m2": 40.0}]}),
    ]
    tanks = (("500 l", {"buffer_tank_volume": 500.0}), ("no tank", {"buffer_tank_volume": 0.0}),
             ("combi store", {"buffer_tank_volume": 500.0, "combi_store": "layered"}))
    valves = ("none", "manual", "smart_read", "smart_write")
    for f, v, t, d in itertools.product(range(4), range(4), range(3), range(2)):
        if not every and (t, d) != ((f + v) % 3, (f // 2 + v // 2) % 2):
            continue
        (name, config), valve, (tank, store), dhw = floors[f], valves[v], tanks[t], not d
        yield (f"{name}, valve {valve}, {tank}, hot water {'on' if dhw else 'off'}",
               {**config, **store, "mixing_valve_mode": valve, "dhw_enabled": dhw})


def lived(config, thermometer, answers):
    """What two cycles of one house leave, as plain data."""
    import asyncio
    from datetime import datetime, timedelta, timezone

    from harness import FakeEntry, FakeHass, FakeState
    from homeassistant.helpers import storage
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import coordinator as cm

    async def here(_hass, fn, *args):
        return fn(*args)

    start = datetime(2026, 1, 15, tzinfo=timezone.utc)
    prices = [{"total": 0.5 + (1.5 if h % 24 in (7, 8, 9, 17, 18, 19) else 0.0) + 0.02 * (h % 24),
               "startsAt": (start + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
    body = {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": prices[:24], "tomorrow": prices[24:]}}}]}}}

    class Reply:
        status = 200

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_exc):
            return False

        async def json(self):
            return body

    class Session:
        def post(self, *_args, **_kwargs):
            return Reply()

    async def forecast(_call):
        rows = [{"datetime": (start + timedelta(hours=h)).isoformat(), "temperature": -15.0 + 4.0 * (h % 24 >= 12), "wind_speed": 3.0 + h % 5,
                 "precipitation": 0.2 * (h % 7 == 0), "humidity": 85.0, "solar_irradiance": 120.0 * (9 <= h % 24 < 15)} for h in range(48)]
        return {"weather.home": {"forecast": rows if answers else []}}

    cm._await_off_loop = here
    cm.async_get_clientsession = lambda *_args, **_kwargs: Session()
    storage._reset_store_disk()
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    hass = FakeHass()
    hass.services.async_register("weather", "get_forecasts", forecast)
    states = {"sensor.indoor": 21.0, "sensor.a": 21.0, "sensor.b": 20.5, "number.valve": 21.0}
    config = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
              "mixing_valve_target_entity": "number.valve", "mixing_valve_write_entity": "number.valve", **config}
    if thermometer:
        states["sensor.outdoor"], config["outdoor_temp_entity"] = -14.0, "sensor.outdoor"
    seen = []
    try:
        dt_util.freeze(start)
        coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=config, entry_id="null"))
        for cycle in range(2):
            now = start + timedelta(minutes=30 * cycle)
            dt_util.freeze(now)
            for name, value in states.items():
                hass.states.set(name, FakeState(str(value), unit="°C", last_updated=now))
            hass.states.set("weather.home", FakeState("cloudy", last_updated=now, attributes={
                "temperature": -15.0, "temperature_unit": "°C", "wind_speed": 3.0, "wind_speed_unit": "m/s"}))
            data = dict(asyncio.run(coord._async_update_data()))
            coord.data = data
            plan = coord._optimization_result
            seen.append({"payload": {k: v for k, v in data.items() if k not in CLOCKS},
                         "plan": None if plan is None else [list(plan.power_schedule), list(plan.slab_temp_trajectory), plan.predicted_cost]})
        asyncio.run(coord.slab_keep.async_flush())
        return json.loads(json.dumps(
            {"cycles": seen, "calls": [repr(call) for call in hass.services.calls], "disk": storage._DISK}, default=repr, sort_keys=True))
    finally:
        dt_util.freeze(None)


def taken(tree, only, every, parts=2):
    """Every arm's result in ``tree``, by house and arm."""
    runs = [subprocess.Popen([sys.executable, str(HERE), "--part", f"{k}/{parts}", "--only", only, *["--all"] * every], cwd=tree, stdout=subprocess.PIPE, text=True)
            for k in range(parts)]
    rows = {}
    with ThreadPoolExecutor(parts) as pool:  # read side by side: a full pipe would hold its part still
        texts = list(pool.map(lambda run: run.communicate()[0], runs))
    for run, text in zip(runs, texts):
        if run.returncode:
            raise SystemExit(f"a part ended {run.returncode}")
        for line in text.splitlines():
            if line.startswith("["):
                name, arm, row = json.loads(line)
                rows[name, arm] = row
    return rows


def heat(row):
    """kWh the second cycle plans, or ``None`` without a plan."""
    plan = row["cycles"][1]["plan"]
    return None if plan is None else round(sum(plan[0]) / 4.0, 2)


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--before")
    ask.add_argument("--after", default=str(repo_root(HERE)))
    ask.add_argument("--part")
    ask.add_argument("--only", default="")
    ask.add_argument("--all", action="store_true")
    args = ask.parse_args()
    chosen = [house for house in houses(args.all) if args.only in house[0]]
    if args.part:
        import logging
        logging.disable(logging.CRITICAL)
        sys.path[:0] = [str(Path.cwd() / part) for part in ("tests/hastub", "tests", "custom_components")]
        k, parts = map(int, args.part.split("/"))
        for name, config in chosen[k::parts]:
            for arm, thermometer, answers in ARMS:
                print(json.dumps([name, arm, lived(config, thermometer, answers)]), flush=True)
        return
    with ThreadPoolExecutor(2) as pool:
        before, after = pool.map(lambda tree: taken(tree, args.only, args.all), (args.before, args.after))
    moved = {key for key in after if before[key] != after[key]}
    for name, _config in chosen:
        print(f"{name:72s} " + "; ".join(
            f"{arm} {'MOVED' if (name, arm) in moved else 'same'} {heat(before[name, arm])}/{heat(after[name, arm])} kWh" for arm, *_ in ARMS))
    silent = [name for name, arm in moved if arm == "silent weather"]
    print(f"RESULT houses={len(chosen)}")
    print(f"RESULT planned_healthy={sum(heat(row) is not None for (_n, arm), row in after.items() if arm != 'silent weather')}")
    alone = [name for name, arm in moved if arm == "forecast only"]
    print(f"RESULT moved_thermometer={sum(arm == 'thermometer' for _n, arm in moved)}")
    print(f"RESULT moved_forecast_only={len(alone)}")
    print(f"RESULT moved_unexplained={sum(before[n, 'forecast only']['cycles'][0]['payload']['outdoor_temperature'] != 5.0 for n in alone)}")
    print(f"RESULT moved_silent={len(silent)}")
    print(f"RESULT colder_silent={sum((heat(after[n, 'silent weather']) or 0) < (heat(before[n, 'silent weather']) or 0) for n in silent)}")


if __name__ == "__main__":
    main()

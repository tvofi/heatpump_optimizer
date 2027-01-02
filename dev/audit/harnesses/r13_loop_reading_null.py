#!/usr/bin/env python3
"""#5176 null control: which houses get another plan, write, view or stored value from the loop return's new rule?

Runs two whole cycles of the coordinator, half an hour apart, for a matrix of
houses in two trees, and compares everything a cycle leaves: the payload bar
its clocks, the slabs, the service calls and the stores on disk.

Matrix: one floor heated by a floor or by radiators, and two floors with every
pair of the two; each valve mode; with a 500 l buffer tank and none; hot water
on and off. Each without the sensor, and with it reading 27 and 38 degC.

RESULT moved_no_sensor: houses without the sensor that differ between the trees. 0 wanted.
RESULT moved_named: houses with the sensor that differ, where floor heating is upstairs only: the fault's own.
RESULT moved_other: every other house with the sensor that differs. 0 wanted.
RESULT unlike_bare_before, unlike_bare_after: of the fault's houses, those whose plan, slabs, calls
  or stores are not what the same house has without the sensor. 0 wanted after.
RESULT other_sensor_acts: houses not the fault's whose sensor does change something: 0 would mean the comparison sees nothing.

``--upstairs`` asks what a house of that kind loses that did put the sensor in the upper floor's loop: over a day at
2 kW, the error of the slab estimate without the reading and with an ideal one, where the slab starts as the estimate
does or 6 K warmer, and where its real transfer to the room is the model's or a fifth less or a quarter more.

Command:
  python3 dev/audit/harnesses/r13_loop_reading_null.py --before <tree at the base> [--after <tree>] [--only <text in the name>]
  python3 dev/audit/harnesses/r13_loop_reading_null.py --upstairs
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
READINGS = (None, 27.0, 38.0)
CLOCKS = ("last_optimization", "next_optimization", "solve_time_ms")
#: What the sensor itself shows, so no part of "as without the sensor".
SHOWN = ("floor_return_temperature", "reading_ok")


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
    """Each house's name, whether it is the fault's kind, and its configuration."""
    kinds = ("floor", "radiators")
    floors = [(f"1 floor {low}", False, {"two_zone_mode": "off", "lower_floor_emitter": low}) for low in kinds]
    floors += [(f"2 floors {up} over {low}", (up, low) == ("floor", "radiators"),
                {"two_zone_mode": "on", "upper_floor_emitter": up, "lower_floor_emitter": low}) for up in kinds for low in kinds]
    for _name, _named, config in floors:
        if config["lower_floor_emitter"] == "radiators":  # what the building questionnaire stores for a radiator loop: no 12 K limit
            config.update(building_preset_enabled=True, slab_thermal_mass=0.12)
    for (name, named, config), valve, tank, dhw in itertools.product(
            floors, ("none", "manual", "smart_read", "smart_write"), (500.0, 0.0), (True, False)):
        yield (f"{name}, valve {valve}, {tank:.0f} l, hot water {'on' if dhw else 'off'}", named,
               {**config, "mixing_valve_mode": valve, "buffer_tank_volume": tank, "dhw_enabled": dhw})


def lived(config, reading):
    """What two cycles of one house leave, as plain data."""
    import asyncio
    from datetime import datetime, timedelta, timezone

    from harness import FakeEntry, FakeHass, FakeState
    from homeassistant.helpers import storage
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import coordinator as cm

    async def here(_hass, fn, *args):
        return fn(*args)

    cm._await_off_loop = here
    storage._reset_store_disk()
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    start = datetime(2026, 1, 15, tzinfo=timezone.utc)
    hass = FakeHass()
    states = {"sensor.indoor": 21.0, "sensor.outdoor": -3.0, "number.valve": 21.0}
    config = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
              "mixing_valve_target_entity": "number.valve", "mixing_valve_write_entity": "number.valve", **config}
    if reading is not None:
        states["sensor.loop"], config["floor_return_temp_entity"] = reading, "sensor.loop"
    entry = FakeEntry(data=config, entry_id="null")
    seen = []
    try:
        dt_util.freeze(start)
        coord = cm.HeatPumpOptimizerCoordinator(hass, entry)

        async def quiet(*_args, **_kwargs):
            return None

        coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = quiet
        coord._prices = [{"total": 0.5 + (1.5 if h % 24 in (7, 8, 9, 17, 18, 19) else 0.0) + 0.02 * (h % 24), "level": "NORMAL",
                          "starts_at": (start + timedelta(hours=h)).isoformat()} for h in range(48)]
        coord._weather_forecast = [{"datetime": (start + timedelta(hours=h)).isoformat(), "temperature": -3.0, "wind_speed": 3.0,
                                    "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
        coord._solar_radiation_forecast = [0.0] * 48
        for cycle in range(2):
            now = start + timedelta(minutes=30 * cycle)
            dt_util.freeze(now)
            for name, value in states.items():
                hass.states.set(name, FakeState(str(value), unit="°C", last_updated=now))
            data = dict(asyncio.run(coord._async_update_data()))
            coord.data = data
            # A temperature nothing reads is flagged False or left out; every reader takes the two alike.
            data["reading_ok"] = {k: v for k, v in data["reading_ok"].items() if v}
            state = coord._current_state
            plan = coord._optimization_result
            seen.append({"payload": {k: v for k, v in data.items() if k not in CLOCKS}, "slabs": [state.slab_temperature, state.upper_slab_temperature],
                         "plan": None if plan is None else [list(plan.power_schedule), list(plan.slab_temp_trajectory), plan.predicted_cost]})
        asyncio.run(coord.slab_keep.async_flush())
        calls = [repr(call) for call in hass.services.calls]
        return json.loads(json.dumps({"cycles": seen, "calls": calls, "disk": storage._DISK}, default=repr, sort_keys=True))
    finally:
        dt_util.freeze(None)


def effect(row):
    """The part of ``row`` a house without the sensor has too: its plan, slabs and calls, and the slabs it stored."""
    return [[[c["plan"], c["slabs"]] for c in row["cycles"]], row["calls"],
            {k: v for k, v in row["disk"].items() if k.endswith("_slab_state")}]


def taken(tree, only, parts=2):
    """Every arm's result in ``tree``, by house and reading."""
    runs = [subprocess.Popen([sys.executable, str(HERE), "--part", f"{k}/{parts}", "--only", only], cwd=tree, stdout=subprocess.PIPE, text=True) for k in range(parts)]
    rows = {}
    with ThreadPoolExecutor(parts) as pool:  # read side by side: a full pipe would hold its part still
        texts = list(pool.map(lambda run: run.communicate()[0], runs))
    for run, text in zip(runs, texts):
        if run.returncode:
            raise SystemExit(f"a part ended {run.returncode}")
        for line in text.splitlines():
            if line.startswith("["):
                name, reading, row = json.loads(line)
                rows[name, reading] = row
    return rows


def upstairs():
    """What the estimate of a slab upstairs loses without a reading of its own."""
    from dataclasses import replace

    from heatpump_optimizer import emitters
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

    params = ThermalParameters.from_config({"two_zone_mode": "on", "upper_floor_emitter": "floor", "lower_floor_emitter": "radiators",
                                            "heated_area_m2": 140.0, "buffer_tank_volume": 0.0})
    slab = emitters.slabs(params)[0]
    print(f"RESULT slab_mass={slab.mass:.2f} kWh/K")
    print(f"RESULT slab_tau={slab.mass / slab.transfer:.2f} h")
    for fit, warmer in itertools.product((1.0, 0.8, 1.25), (0.0, 6.0)):
        model = ThermalModel(params)
        house = ThermalModel(replace(params, upper_slab_fit=(1.0, fit)))
        real, bare, read = (ThermalState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=20.0, slab_temperature=c,
                                         upper_slab_temperature=c, outdoor_temperature=-3.0) for c in (22.0 + warmer, 22.0, 22.0))
        errors = []
        for quarter in range(1, 97):
            real = house.simulate_step(real, 2.0, -3.0, 0.25)
            bare, read = (model.simulate_step(state, 2.0, -3.0, 0.25) for state in (bare, read))
            for state in (bare, read):  # the thermometers, which every house has
                state.room_temperature = state.upper_floor_temperature = real.upper_floor_temperature
                state.lower_floor_temperature = real.lower_floor_temperature
            read.slab_temperature = read.upper_slab_temperature = 0.7 * real.upper_slab_temperature + 0.3 * read.upper_slab_temperature
            if quarter in (1, 18, 36, 96):
                errors.append(f"{quarter / 4:g} h {bare.upper_slab_temperature - real.upper_slab_temperature:+.2f} K"
                              f" (read {read.upper_slab_temperature - real.upper_slab_temperature:+.2f})")
        print(f"transfer x{fit:g}, {warmer:g} K warmer at the start: {', '.join(errors)}")


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--before")
    ask.add_argument("--after", default=str(repo_root(HERE)))
    ask.add_argument("--part")
    ask.add_argument("--upstairs", action="store_true")
    ask.add_argument("--only", default="")
    args = ask.parse_args()
    chosen = [house for house in houses() if args.only in house[0]]
    if args.part or args.upstairs:
        import logging
        logging.disable(logging.CRITICAL)
        sys.path[:0] = [str(Path.cwd() / part) for part in ("tests/hastub", "tests", "custom_components")]
    if args.upstairs:
        return upstairs()
    if args.part:
        k, parts = map(int, args.part.split("/"))
        for name, _named, config in chosen[k::parts]:
            for reading in READINGS:
                print(json.dumps([name, reading, lived(config, reading)]), flush=True)
        return
    with ThreadPoolExecutor(2) as pool:
        before, after = pool.map(lambda tree: taken(tree, args.only), (args.before, args.after))
    moved = {arm for arm in after if before[arm] != after[arm]}
    named = {name for name, is_named, _ in chosen if is_named}
    for name, *_ in chosen:
        told = [f"{'no sensor' if r is None else f'{r:.0f} C'} {'MOVED' if (name, r) in moved else 'same'}"
                f" {[round(sum(rows[name, r]['cycles'][1]['plan'][0]), 2) if rows[name, r]['cycles'][1]['plan'] else None for rows in (before, after)]}" for r in READINGS]
        print(f"{name:66s} {'; '.join(told)}")

    def unlike(rows, among):
        return sum(effect(rows[name, r]) != effect(rows[name, None]) for name in among for r in READINGS[1:])

    others = {name for name, *_ in chosen} - named
    print(f"RESULT houses={len(chosen)}")
    print(f"RESULT moved_no_sensor={sum(r is None for _, r in moved)}")
    print(f"RESULT moved_named={sum(r is not None and name in named for name, r in moved)}")
    print(f"RESULT moved_other={sum(r is not None and name not in named for name, r in moved)}")
    print(f"RESULT unlike_bare_before={unlike(before, named)}")
    print(f"RESULT unlike_bare_after={unlike(after, named)}")
    print(f"RESULT other_sensor_acts={unlike(after, others)}")


if __name__ == "__main__":
    main()

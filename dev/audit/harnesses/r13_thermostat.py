#!/usr/bin/env python3
"""R13-THERMOSTAT (#5168): what a turn of the thermostat does to the plan, and that nothing moves where nobody turns it.

36 houses through the real coordinator and every entity: one zone, two zones or three zone groups; no valve, one set by hand
to 21, one this integration writes; with and without a tank and a second heat source. One cycle at 15:30 on a cold day.
The solver's work budget is a count, not seconds, so two trees compare bit by bit.

Run from a tree's root, the houses shared out over N processes:
    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_thermostat.py run OUT.json 0/3 null|up|down
    python3 dev/audit/harnesses/r13_thermostat.py same A.json,... B.json,...     every plan, action, attribute and notice
    python3 dev/audit/harnesses/r13_thermostat.py wish NULL.json,... UP.json,...  what the wish changed, house by house
``null`` asks for nothing and runs on a tree without the wish too: the base. ``up`` and ``down`` ask the house for 1.5 K more
or less until 22:00. Perturbation: ``up`` against ``null`` must move every house but those whose valve or second source decides.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import hashlib
import json
import sys
from collections import Counter
from dataclasses import replace
from datetime import datetime, timedelta, timezone


def _diff(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        return [d for k in sorted(set(a) | set(b)) for d in _diff(a.get(k), b.get(k), f"{path}.{k}")]
    return [] if a == b else [path]


def _read(paths):
    return {k: v for p in paths.split(",") for k, v in json.load(open(p, encoding="utf-8")).items()}


def same(first, second):
    a, b = _read(first), _read(second)
    seen = Counter(d for k in a for d in _diff(a[k]["entities"], b[k]["entities"]))
    print(f"RESULT houses={len(a)} count")
    for what in ("plan", "action", "notices"):
        print(f"RESULT same_{what}={sum(a[k][what] == b[k][what] for k in a)} count")
    for path, n in sorted(seen.items()):
        print(f"  {n:3d} {path}")


def wish(null, asked):
    a, b = _read(null), _read(asked)
    moved = 0
    for k in a:
        by = max((y - x for x, y in zip(a[k]["evening"], b[k]["evening"])), key=abs)
        moved += abs(by) >= 0.3
        print(f"  {k:28s} 19-22h moved {by:+.2f} K, cost {b[k]['cost'] - a[k]['cost']:+.2f} on {a[k]['cost']:.1f}, {b[k]['asked']}")
    print(f"RESULT houses={len(a)} count\nRESULT moved={moved} count")


DHW = {"dhw_tank_volume": 200.0, "dhw_setpoint": 55.0, "dhw_min_temperature": 45.0, "dhw_windows": "06:00-08:30, 17:00-22:00"}
VALVE = {"buffer_tank_volume": 500.0, "mixing_valve_target": 21.0}
TEN = datetime(2026, 1, 15, 22, tzinfo=timezone.utc)
NOW = datetime(2026, 1, 15, 15, 30, tzinfo=timezone.utc)


def _houses(zg):
    rooms = [zg.ZoneGroupSpec(f"z{i}", name, emitter_share=share, comfort_min_c=low, comfort_day_c=day, comfort_night_c=night, comfort_max_c=high)
             for i, (name, share, low, day, night, high) in enumerate((
                 ("Living", 0.5, 17.0, 21.0, 19.5, 25.0), ("Office", 0.3, 16.0, 21.0, 17.0, 25.0), ("Bath", 0.2, 18.0, 22.0, 22.0, 26.0)))]
    zones = {"one": {}, "two": {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
                                "upper_floor_heat_loss": 0.08, "lower_floor_heat_loss": 0.07}, "rooms": {"zone_groups": zg.serialize_zone_groups(rooms)}}
    valves = {"": {}, "+hand": {**VALVE, "mixing_valve_mode": "manual"},
              "+written": {**VALVE, "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve"}}
    source = {"hybrid_source_enabled": True, "hybrid_source_cost": 0.9, "hybrid_source_capacity_kw": 10.0, "hybrid_source_availability_entity": "binary_sensor.boiler"}
    return {z + v + t + s: {**zones[z], **valves[v], **tank, **more} for z in zones for v in valves
            for t, tank in (("", {}), ("+tank", DHW)) for s, more in (("", {}), ("+source", source))}


def run(out_path, part, arm):
    sys.path[:0] = ["tests", "custom_components"]
    import importlib
    import logging

    import numpy as np
    from harness import FakeEntry, FakeHass, FakeState
    from heatpump_optimizer import coordinator as cm, work, zone_groups as zg
    from heatpump_optimizer.optimizer import optimize_in_process
    from homeassistant.helpers import storage
    from homeassistant.util import dt as dt_util

    logging.disable(logging.CRITICAL)

    async def solve(_hass, optimizer, inputs, *_a, **_k):
        return optimize_in_process(optimizer, replace(inputs, limits=replace(inputs.limits, work_budget=float(work.LEAST_UNITS))))

    async def nothing():
        return None

    cm._await_optimize = solve

    def house(config):
        storage._reset_store_disk()
        dt_util.freeze(NOW)
        hass = FakeHass()
        for entity, state, unit in (("sensor.indoor", "20.6", "°C"), ("sensor.outdoor", "-3.0", "°C"), ("number.valve", "21", "°C"), ("binary_sensor.boiler", "on", None)):
            hass.states.set(entity, FakeState(state, last_updated=NOW, unit=unit))
        entry = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
                                "two_zone_mode": "off", "dhw_enabled": "dhw_tank_volume" in config, "comfort_temp_day": 21.0, "comfort_temp_night": 19.5,
                                "max_temperature": 25.0, "day_start_hour": 7, "day_end_hour": 22, **config})
        coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
        coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = nothing
        hours = [NOW.replace(hour=0, minute=0) + timedelta(hours=h) for h in range(54)]
        coord._prices = [{"total": round(0.6 + 0.5 * (t.hour % 12) / 12, 4), "level": "NORMAL", "starts_at": t.isoformat()} for t in hours]
        coord._weather_forecast = [{"datetime": t.isoformat(), "temperature": -5.0 + t.hour / 8.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for t in hours]
        coord._solar_radiation_forecast = [0.0] * 48
        coord.data = asyncio.run(coord._async_update_data())
        if arm != "null":
            from heatpump_optimizer import thermostat
            asyncio.run(thermostat.turn(coord, 21.0 + {"up": 1.5, "down": -1.5}[arm], until=TEN.isoformat()))
        dt_util.freeze(NOW + timedelta(minutes=30))
        coord.data = asyncio.run(coord._async_update_data())
        entry.runtime_data, entities = coord, {}
        for platform in ("sensor", "binary_sensor", "switch", "climate", "datetime", "button"):
            made = []
            asyncio.run(importlib.import_module(f"heatpump_optimizer.{platform}").async_setup_entry(hass, entry, made.extend))
            for e in made:
                e.hass = hass
                value = {"climate": "native_target_temperature", "switch": "is_on", "binary_sensor": "is_on"}.get(platform, "native_value")
                attrs = {k: v for k, v in (getattr(e, "extra_state_attributes", None) or {}).items() if not any(w in k for w in ("_ms", "seconds", "duration"))}
                entities[f"{platform}.{e._attr_unique_id.split('_', 1)[1]}"] = {"value": getattr(e, value, None), "attrs": attrs}
        r = coord._optimization_result
        air = list(r.zone_temps.values()) if r.zone_temps else [t for t in (r.upper_temp_trajectory, r.lower_temp_trajectory) if t] or [r.room_temp_trajectory]
        evening = [i for i, t in enumerate(r.timestamps) if TEN - timedelta(hours=3) <= t < TEN]
        tracks = ("power_schedule", "room_temp_trajectory", "dhw_power_schedule", "dhw_temp_trajectory")
        return json.loads(json.dumps({
            "plan": hashlib.sha256(b"".join(np.asarray(getattr(r, n), float).tobytes() for n in tracks if getattr(r, n, None))).hexdigest(),
            "action": coord.data.get("current_action"), "notices": sorted(str(i) for i in getattr(hass, "issues", ())), "entities": entities,
            "evening": [float(np.mean(np.asarray(t)[evening])) for t in air], "cost": r.predicted_cost,
            "asked": {k: v for k, v in entities["climate." + next(k for k in entities if k.startswith("climate.")).split(".", 1)[1]]["attrs"].items() if k.startswith("asked")},
        }, default=str))

    i, n = map(int, part.split("/"))
    houses, out = _houses(zg), {}
    for name in list(houses)[i::n]:
        out[name] = house(houses[name])
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(out, f)


if __name__ == "__main__":
    {"run": run, "same": same, "wish": wish}[sys.argv[1]](*sys.argv[2:])

"""R13-NUMBER-DOOR: one house lived through N quarter-hours on one tree, with sensors that misspeak.

    python3 life.py TREE HOUSE CYCLES OUT [--disk FILE] [--bad 0.06] [--seed 1] [--cycles-from 0]
    python3 life.py --compare OUT_A OUT_B

Every quarter-hour each sensor gives its reading in the house's own unit (degrees Celsius, Fahrenheit or
kelvin; W or kW; Wh, kWh or MWh) and, now and then, one of the texts a real entity can show instead: a
comma, a unit inside the value, unknown, unavailable, nothing, nan, an infinity, minus zero, a huge number,
spaces around it. The whole coordinator answers. OUT gets one line per cycle: what was published, the
service calls and the entities' states; then the stores on disk and the diagnostics download.
``--disk`` starts the house from stores an earlier run (or an earlier release) left.
``--feeds`` lets the house fetch for itself: a price entity's rows, the weather service's reply, Open-Meteo's
JSON, a solar forecast entity and the number entities' own min, max and step, all misspeaking as well.
RESULT differing counts the lines of two runs that are not the same, bar the clocks.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import random
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

MISSPOKEN = ["21,5", "21.5 °C", "unknown", "unavailable", "", "None", "True", "on", "[21.5]", "nan", "NaN", "inf", "-inf",
             "-0.0", "1e300", "1e400", " 21.5 ", "3.5 kW", "1_0", "\u06612", "\u22125", "0x10", "1e-320"]
ODD = ["1,23", None, "nan", float("nan"), float("inf"), float("-inf"), "1.23 SEK", 1e300, -1e300, -0.0, "", "unknown", "unavailable", " 1.1 ", "1.1",
       [1.0], {}, "1e400"]
AIR = [None, "nan", float("nan"), float("inf"), float("-inf"), -0.0, " 1.1 ", "1.1", "1e400"]  # a weather row's: no unreadable text
FEEDS = {"price_source": "entity", "price_entity": "sensor.price", "solar_forecast_source": "open_meteo", "solar_latitude": 59.3, "solar_longitude": 18.1,
         "pv_enabled": True, "pv_peak_kw": 6.0, "pv_forecast_entities": ["sensor.pv_fc"]}
CLOCKS = {"solve_time_ms", "last_optimization", "next_optimization", "solved_in_s", "elapsed_s", "duration_s", "speed"}
FLAGS = dict(solar_aperture_learning_enabled=True, internal_gains_learning_enabled=True, capacity_curve_enabled=True, curve_learning_enabled=True)
TWO = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "lower_floor_temp_entity": "sensor.lower"}
MONEY = {"peak_tariff_enabled": True, "peak_tariff_price_per_kw": 80.0, "peak_tariff_hours": "07:00-19:00", "peak_tariff_offpeak_factor": 0.5,
         "grid_fee_mode": "rules", "grid_fee_rules": "nov-mar 06:00-22:00 = 0,62\n= 0.25", "grid_fee_fixed": 0.1}
WATER = {"dhw_enabled": True, "dhw_temp_entity": "sensor.dhw", "dhw_legionella_enabled": True, "dhw_legionella_interval_days": 7}
HYB = {"hybrid_source_enabled": True, "hybrid_source_cost": 0.6, "hybrid_source_capacity_kw": 6.0, "hybrid_source_hold_temp": 40.0,
       "mixing_valve_mode": "smart_read", "buffer_tank_temp_entity": "sensor.buffer"}
METERS = {"heat_pump_heat_energy_entity": "sensor.heat_kwh", "heat_pump_energy_entity": "sensor.hp_kwh",
          "heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"}
HOUSES = {
    "plain": {**FLAGS, **MONEY, **WATER},
    "two": {**FLAGS, **TWO, **MONEY, "mixing_valve_mode": "manual", "buffer_tank_temp_entity": "sensor.buffer"},
    "hybrid": {**FLAGS, **HYB, **METERS},
    "curve": {**FLAGS, **METERS, **WATER, "heat_curve_displace_entity": "number.curve"},
    "freq": {**FLAGS, "compressor_freq_entity": "number.freq", "freq_control_mode": "control", "compressor_freq_min_hz": 20, "compressor_freq_max_hz": 90},
    "duty": {**FLAGS, **WATER, "pump_duty_mode": "control", "heat_pump_switch_entity": "switch.hp", "heat_pump_mode_entity": "select.hp", "buffer_tank_temp_entity": "sensor.buffer"},
    "setpoint": {**FLAGS, **MONEY, "space_setpoint_entity": "number.space", "heat_pump_cop_entity": "sensor.cop"},
    "wood": {**FLAGS, **WATER, "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.buffer", "wood_tank_volume": 750, "heat_pump_thermal_power_entity": "sensor.heat"},
    "combi": {**FLAGS, "dhw_enabled": True, "combi_store": "unasked", "mixing_valve_mode": "smart_read", "buffer_tank_temp_entity": "sensor.buffer"},
    "write": {**FLAGS, **TWO, "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "buffer_tank_temp_entity": "sensor.buffer"},
    "stove": {**FLAGS, **TWO, "room_source_a_kind": "stove", "room_source_a_zone": "both", "room_source_a_power_entity": "sensor.stove_kw", "room_source_a_rated_kw": 4.0,
              "external_heat_detection_enabled": True, "external_heat_entity": "binary_sensor.stove"},
    "pv": {**FLAGS, **WATER, "pv_enabled": True, "pv_peak_kw": 6.0, "pv_production_entity": "sensor.pv", "pv_export_price_entity": "sensor.export",
           "grid_fee_mode": "entity", "grid_fee_entity": "sensor.fee"},
}
BASE = dict(tibber_token="x", weather_entity="weather.home", indoor_temp_entity="sensor.indoor", outdoor_temp_entity="sensor.outdoor",
            heat_pump_power_entity="sensor.hp_power", solar_radiation_entity="sensor.solar", optimization_interval=15)
TEMPS = {"°C": lambda c: c, "°F": lambda c: c * 9 / 5 + 32, "K": lambda c: c + 273.15}
KW = {"kW": 1.0, "W": 1000.0}
KWH = {"kWh": 1.0, "Wh": 1000.0, "MWh": 0.001}


def live(tree, house, cycles, out, disk, bad, seed, feeds=False):
    sys.path[:0] = [f"{tree}/tests/hastub", f"{tree}/tests", f"{tree}/custom_components"]
    import importlib
    import logging
    logging.disable(logging.CRITICAL)
    from harness import FakeEntry, FakeHass, FakeState
    from homeassistant.helpers import storage
    from homeassistant.util import dt as dt_util
    import heatpump_optimizer as integration
    from heatpump_optimizer import coordinator as cm, diagnostics

    async def here(_hass, fn, *args, **kw):
        return fn(*args, **kw)

    async def quiet(*_a, **_k):
        return None

    loads = []
    cm._await_off_loop = here
    if hasattr(cm, "optimize_in_process"):
        async def in_process(_hass, optimizer, inputs):
            return cm.optimize_in_process(optimizer, inputs)
        cm._await_optimize = in_process
    cm.HeatPumpOptimizerCoordinator._spawn = lambda self, coro, *a, **k: loads.append(coro)
    storage._reset_store_disk()
    if disk:
        storage._DISK.update(json.load(open(disk)))
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    start = datetime(2026, 1, 5 if not disk else 9, tzinfo=timezone.utc)
    rnd = random.Random(seed)
    unit = {k: rnd.choice(list(TEMPS)) for k in ("indoor", "lower", "outdoor", "buffer", "dhw", "supply")}
    unit.update({k: rnd.choice(list(KW)) for k in ("hp_power", "heat", "stove_kw", "pv")})
    unit.update({k: rnd.choice(list(KWH)) for k in ("heat_kwh", "hp_kwh")})
    hass = FakeHass()
    entry = FakeEntry(data={**BASE, **HOUSES[house], **(FEEDS if feeds else {})}, entry_id="life")
    dt_util.freeze(start)
    coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
    coord._ctx = replace(coord._ctx, _opt_config=replace(coord._ctx._opt_config, horizon_hours=4.0))
    sky, air = {}, []
    if feeds:
        from heatpump_optimizer import open_meteo
        really = hass.services.async_call

        async def reply(domain, service, data=None, *args, **kw):
            if (domain, service) == ("weather", "get_forecasts"):
                return {data["entity_id"]: {"forecast": [dict(r) for r in air]}}
            return await really(domain, service, data, *args, **kw)

        async def get_json(_self, _session, _url, _params):
            return json.loads(json.dumps(sky)) if sky else None
        hass.services.async_call = reply
        open_meteo.OpenMeteoSolar._get_json = get_json
    else:
        coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = quiet
    entry.runtime_data = coord

    async def land():
        while loads:
            await loads.pop(0)

    asyncio.run(land())
    entities = []
    lines = []
    room, lower, buf, dhw, heat_kwh, hp_kwh = 21.0, 20.3, 38.0, 50.0, 100.0, 50.0
    told = plans = 0

    def shown(ent):
        got = {}
        for name in ("native_value", "is_on", "extra_state_attributes", "available", "current_temperature", "target_temperature",
                     "current_option", "options", "native_unit_of_measurement", "hvac_action", "hvac_mode", "native_min_value", "native_max_value"):
            try:
                got[name] = getattr(ent, name)
            except AttributeError:
                continue
            except Exception as err:  # noqa: BLE001
                got[name] = f"raised {type(err).__name__}"
        return got

    for i in range(cycles):
        t = start + timedelta(minutes=15 * i)
        dt_util.freeze(t)
        h = (i * 0.25) % 24
        outside = 1 + 5 * math.sin((h - 9) / 24 * 6.28) - 3 * (i // 96 % 3)
        asked = 3.0 if (h < 6 or 12 < h < 16) else 1.0 if h < 20 else 0.0
        drawn = max(0.0, asked * (1.05 + rnd.uniform(-.08, .08)))
        heat = drawn * 3.1
        sun = max(0.0, 400 * math.sin((h - 8) / 8 * 3.14)) if 8 < h < 16 else 0.0
        room = min(max(room + .25 * (heat + sun / 400 - .16 * (room - outside)) / 9.0, 17), 24) + rnd.uniform(-.02, .02)
        lower = room - .8 + rnd.uniform(-.05, .05)
        heat_kwh += heat * .25
        hp_kwh += drawn * .25
        buf = min(buf + (.6 if asked else -.12), 45)
        dhw = dhw - (.1 if h > 7 else 1.0) if dhw > 42 else 52.0
        truth = {"indoor": room, "lower": lower, "outdoor": outside, "buffer": buf, "dhw": dhw, "supply": 30 + 8 * (asked > 0)}
        put = {k: (TEMPS[unit[k]](v), unit[k]) for k, v in truth.items()}
        power = {"hp_power": drawn, "heat": heat, "stove_kw": 3.0 if 17 < h < 21 else 0.0, "pv": sun / 100}
        put |= {k: (v * KW[unit[k]], unit[k]) for k, v in power.items()}
        put |= {"heat_kwh": (heat_kwh * KWH[unit["heat_kwh"]], unit["heat_kwh"]), "hp_kwh": (hp_kwh * KWH[unit["hp_kwh"]], unit["hp_kwh"])}
        put |= {"solar": (sun, "W/m²"), "cop": (3.1 + rnd.uniform(-.1, .1), ""), "fee": (0.4 + 0.2 * (h > 6), "SEK/kWh"), "export": (0.3, "SEK/kWh")}
        for name, (value, u) in put.items():
            text = f"{value:.4f}"
            if rnd.random() < bad:
                text = rnd.choice(MISSPOKEN)
                if name in ("solar", "fee", "export") and text == "1e300":
                    text = "1e400"  # no range bounds these three, on either tree: one such reading would hide all that follows
                told += 1
            hass.states.set(f"sensor.{name}", FakeState(text, last_updated=t, unit=u or None))
        hass.states.set("binary_sensor.stove", FakeState("on" if 17 < h < 21 else "off", last_updated=t))
        for name, text, u in (("number.freq", f"{20 + 14 * drawn:.1f}", "Hz"), ("number.curve", "0", None), ("number.valve", "21", "°C"), ("number.space", "21", "°C")):
            if rnd.random() < bad:
                text = rnd.choice(MISSPOKEN)
            if hass.states.get(name) is None or text != hass.states.get(name).state:
                hass.states.set(name, FakeState(text, last_updated=t, unit=u, attributes={"min": -10, "max": 60, "step": 0.5}))
        hass.states.set("switch.hp", FakeState("on" if asked else "off", last_updated=t))
        hass.states.set("select.hp", FakeState("Heating", last_updated=t, attributes={"options": ["Heating", "Cooling", "Heating + DHW", "DHW (Hot Water)"]}))
        hass.states.set("weather.home", FakeState("cloudy", last_updated=t, attributes={"temperature": outside, "humidity": 85}))
        midnight = t.replace(hour=0, minute=0)
        if feeds:
            def odd(value):
                return rnd.choice(ODD) if rnd.random() < bad else value

            def mild(value):
                return rnd.choice([v for v in ODD if v not in (1e300, -1e300)]) if rnd.random() < bad else value

            def aired(value):
                return rnd.choice(AIR) if rnd.random() < bad else value

            def block(day):
                return [{"start": (midnight + timedelta(days=day, hours=k)).isoformat(), "end": (midnight + timedelta(days=day, hours=k + 1)).isoformat(),
                         "value": odd(round(100 + 30 * (k in (7, 8, 17, 18)) + 2 * k, 2))} for k in range(24)]
            hass.states.set("sensor.price", FakeState("100", last_updated=t, unit="öre/kWh", attributes={"raw_today": block(0), "raw_tomorrow": block(1)}))
            air[:] = [{"datetime": (t.replace(minute=0) + timedelta(hours=k)).isoformat(), "temperature": aired(round(TEMPS["°F"](outside), 1)), "wind_speed": aired(12.0),
                       "precipitation": aired(0.2), "humidity": aired(85), "solar_irradiance": aired(sun)} for k in range(48)]
            hass.states.set("weather.home", FakeState("cloudy", last_updated=t, attributes={
                "temperature": odd(round(TEMPS["°F"](outside), 1)), "temperature_unit": "°F", "humidity": odd(85), "wind_speed": odd(12.0), "wind_speed_unit": "km/h",
                "precipitation_unit": "mm"}))
            hours = [midnight + timedelta(hours=k) for k in range(72)]
            light = [max(0.0, 400 * math.sin((x.hour - 8) / 8 * 3.14)) if 8 < x.hour < 16 else 0.0 for x in hours]
            plain = [v for v in ODD if not isinstance(v, float)] + [1e300]
            sky.update(hourly={"time": [x.strftime("%Y-%m-%dT%H:%M") for x in hours],
                               "shortwave_radiation": [rnd.choice(plain) if rnd.random() < bad else v for v in light],
                               "relative_humidity_2m": [rnd.choice(plain) if rnd.random() < bad else 85 for _ in hours],
                               "snowfall": [rnd.choice(plain) if rnd.random() < bad else 0.1 for _ in hours]})
            hass.states.set("sensor.pv_fc", FakeState("1", last_updated=t, unit="W", attributes={"forecast_unit": "W", "forecast": [
                {"start": x.isoformat(), "end": (x + timedelta(hours=1)).isoformat(), "value": odd(v * 10)} for x, v in zip(hours, light)]}))
            for name in ("number.freq", "number.curve", "number.valve", "number.space"):
                shown_now = hass.states.get(name)
                hass.states.set(name, FakeState(shown_now.state, last_updated=t, unit=shown_now.attributes.get("unit_of_measurement"),
                                                attributes={"min": odd(-10), "max": odd(60), "step": odd(0.5)}))
        else:
            coord._prices = [{"starts_at": (midnight + timedelta(hours=k)).isoformat(), "total": 1 + .3 * (k % 24 in (7, 8, 17, 18)) + .02 * (k % 24), "level": "NORMAL"} for k in range(48)]
            coord._weather_forecast = [{"datetime": (t.replace(minute=0) + timedelta(hours=k)).isoformat(), "temperature": outside, "wind_speed": 3.0,
                                        "precipitation": 0.0, "humidity": 85.0} for k in range(48)]
            coord._solar_radiation_forecast = [sun] * 48
        before = len(hass.services.calls)
        try:
            data = dict(asyncio.run(coord._async_update_data()))
        except Exception as err:  # noqa: BLE001
            data = {"RAISED": f"{type(err).__name__}: {err}"}
        asyncio.run(land())
        coord.data = data
        row = {"i": i, "data": data, "calls": [repr(c) for c in hass.services.calls[before:]],
               "state": repr(coord._ctx._current_state), "params": repr(coord._ctx._thermal_params),
               "fed": [coord._prices, coord._weather_forecast, coord._solar_radiation_forecast] if feeds else None}
        if i % 12 == 11:
            if not entities:
                for platform in integration.PLATFORM_LIST:
                    module = importlib.import_module(f"heatpump_optimizer.{platform}")
                    asyncio.run(module.async_setup_entry(hass, entry, lambda e, *a, **k: entities.extend(e)))
            row["entities"] = {f"{type(e).__name__}/{getattr(e, 'unique_id', None) or n}": shown(e) for n, e in enumerate(entities)}
        plans += coord._optimization_result is not None
        lines.append(json.dumps(timeless(row), default=repr, sort_keys=True))
    download = asyncio.run(diagnostics.async_get_config_entry_diagnostics(hass, entry))
    lines.append(json.dumps(timeless({"diagnostics": download}), default=repr, sort_keys=True))
    for name in ("async_shutdown", "async_flush", "async_save_all"):
        if hasattr(coord, name):
            try:
                asyncio.run(getattr(coord, name)())
            except Exception as err:  # noqa: BLE001
                print(name, "raised", type(err).__name__, err, file=sys.stderr)
    asyncio.run(land())
    lines.append(json.dumps({"disk": {k: json.loads(v) for k, v in storage._DISK.items()}}, default=repr, sort_keys=True))
    with open(out, "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(out + ".disk.json", "w") as f:
        json.dump(storage._DISK, f)
    learnt = json.loads(storage._DISK.get(next((k for k in storage._DISK if "thermal_learning" in k), ""), "{}"))
    print(f"{house}: {cycles} quarter-hours, {plans} with a plan, {told} misspoken readings, {len(hass.services.calls)} calls, {len(entities)} entities, "
          f"{len(storage._DISK)} stores, samples { {k: v for k, v in learnt.items() if k.endswith('samples')} }, units {' '.join(unit.values())}, cpu {sum(os.times()[:2]):.0f} s")


def timeless(value):
    """``value`` without the wall clock's own figures."""
    if isinstance(value, dict):
        return {str(k): timeless(v) for k, v in value.items() if k not in CLOCKS}
    return [timeless(v) for v in value] if isinstance(value, (list, tuple)) else value


def walk(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                yield f"{path}/{k}", a.get(k, "<absent>"), b.get(k, "<absent>")
            else:
                yield from walk(a[k], b[k], f"{path}/{k}")
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for k, (x, y) in enumerate(zip(a, b)):
            yield from walk(x, y, f"{path}/{k}")
    elif a != b and not (a != a and b != b):
        yield path, a, b


def compare(one, two):
    was, now = open(one).read().splitlines(), open(two).read().splitlines()
    differing = shown = 0
    for x, y in zip(was, now):
        if x == y:
            continue
        differing += 1
        for path, a, b in walk(json.loads(x), json.loads(y)):
            if shown < 25:
                print(f"  line {json.loads(x).get('i', 'end')} {path[:110]}: {str(a)[:90]} -> {str(b)[:90]}")
            shown += 1
    print(f"RESULT lines={len(was)},{len(now)} differing={differing} leaves={shown}")
    return int(bool(differing) or len(was) != len(now))


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("args", nargs="+")
    ask.add_argument("--compare", action="store_true")
    ask.add_argument("--disk")
    ask.add_argument("--bad", type=float, default=0.06)
    ask.add_argument("--seed", type=int, default=1)
    ask.add_argument("--feeds", action="store_true")
    got = ask.parse_args()
    if got.compare:
        sys.exit(compare(*got.args))
    live(got.args[0], got.args[1], int(got.args[2]), got.args[3], got.disk, got.bad, got.seed, got.feeds)

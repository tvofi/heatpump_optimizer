#!/usr/bin/env python3
"""g2_diagnostics -- D10 gold rule `diagnostics`, Q2 at every option set and state.

Drives heatpump_optimizer.diagnostics:async_get_config_entry_diagnostics (the only diagnostics
entry point; there is no device diagnostics) over a grid of cells:
  * the five tests/golden.py coordinator_scenarios topologies, each with a completed build
    (prices, forecasts, coord.data = _build_data_dict()),
  * coord_all_features crossed with every option holding a location, credential or private id:
    solar location in data / in options / both / absent with Open-Meteo on (hass.config fallback,
    a live OpenMeteoSolar), a malformed free-text solar location, the away presence / return /
    holiday-calendar entities, the entry name, the Tibber token,
  * the same with a debug collector registered (one recorded payload, one trace minute),
  * the coordinator-absent states: runtime_data None, coord.data None, coord.data {}.

Metrics (one line each; count key = the payload the production function returns):
  cells            = grid cells driven.
  crashes          = cells where async_get_config_entry_diagnostics raised.
  unserialisable   = cells whose payload Home Assistant's ExtendedJSONEncoder (emulated: datetime/
                     date/time -> isoformat, timedelta -> total_seconds dict, set -> list, as_dict,
                     else a {"__type","repr"} fallback) cannot dump (TypeError, e.g. a non-str key)
                     or dumps only through the repr fallback, or that carries NaN/Infinity.
  nonfinite_cells  = cells whose returned payload holds a float that is NaN or +-inf anywhere (Home
                     Assistant's json.dumps writes it as the bare token Infinity/NaN, which RFC 8259
                     and strict parsers refuse).
  missing_sections = cells whose payload lacks one of config, coordinator (when a coordinator is
                     present), plan, inputs, learning, exported_at.
  privacy_leaks    = cells in which a planted coordinate (full precision or rounded to 2-5 places),
                     the token, the entry name or a planted private entity id appears in the
                     dumped payload. DX0 (owner-only): detail goes ONLY to
                     /tmp/claude-0/out/DX0-OWNER-ONLY.md; only the count is printed.

Command:  cd <repo root> && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g2_diagnostics.py [--perturb]
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: printed counts, tolerance 0.
Perturbation (--perturb): diagnostics.TO_REDACT swapped to drop LOCATION_KEYS (in memory) -> the
privacy_leaks count must rise (proves the scan sees the seam); and diagnostics._plan_summary
swapped to raise -> crashes must rise (proves the crash count sees the seam); and
debugger._dumps (the payload-snapshot encoder) wrapped by a non-finite -> None scrub -> nonfinite_cells
must fall to 0.
Machine: shared audit box (counts only).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import json
import math
import sys
import tempfile
import time
import traceback
from datetime import date, datetime, timedelta, timezone
from datetime import time as dtime
from pathlib import Path
from unittest import mock

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "custom_components"))
sys.path.insert(0, str(ROOT / "tests"))
PERTURB = "--perturb" in sys.argv
TMP = Path(tempfile.mkdtemp(prefix="g2diag_"))
DX0 = Path("/tmp/claude-0/out/DX0-OWNER-ONLY.md")
t_cpu0 = time.process_time(); t_thr0 = time.thread_time()

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
import golden  # noqa: E402
from heatpump_optimizer import const, debugger, diagnostics  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.open_meteo import OpenMeteoSolar  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

LAT_D, LON_D = 59.334591, 18.063240     # in entry.data
LAT_O, LON_O = 57.708870, 11.974560     # in entry.options
LAT_H, LON_H = 63.825847, 20.263035     # hass.config (the home)
TOKEN = "tok-SECRET-9f8e7d6c5b4a"
NAME = "Villa Smithsonian Kallio"
PRIV = {const.CONF_AWAY_PRESENCE_ENTITY: "person.alice_kallio",
        const.CONF_AWAY_RETURN_ENTITY: "device_tracker.alice_phone_kallio",
        const.CONF_HOLIDAY_CALENDAR_ENTITY: "calendar.family_kallio"}
BS_PRESENCE = "binary_sensor.alice_home_kallio"


def coord_tokens():
    out = {}
    for tag, v in (("lat_data", LAT_D), ("lon_data", LON_D), ("lat_opt", LAT_O), ("lon_opt", LON_O),
                   ("lat_home", LAT_H), ("lon_home", LON_H)):
        for p in (2, 3, 4, 5):
            out[f"{tag}@{p}"] = f"{v:.{p}f}"
        out[f"{tag}@repr"] = repr(v)
    return out


TOKENS = {**coord_tokens(), "token": TOKEN, "name": NAME, **{k: v for k, v in PRIV.items()},
          "binary_sensor_presence": BS_PRESENCE}


class ExtendedJSONEncoder(json.JSONEncoder):
    """homeassistant.helpers.json.ExtendedJSONEncoder, emulated (the stub has none)."""
    fallbacks = 0

    def default(self, o):
        if isinstance(o, timedelta):
            return {"__type": str(type(o)), "total_seconds": o.total_seconds()}
        if isinstance(o, (datetime, date, dtime)):
            return o.isoformat()
        if isinstance(o, set):
            return list(o)
        if hasattr(o, "as_dict"):
            return o.as_dict()
        ExtendedJSONEncoder.fallbacks += 1
        return {"__type": str(type(o)), "repr": repr(o)}


def build_coord(config, options=None, hass=None):
    hass = hass or FakeHass()
    hass.config.latitude, hass.config.longitude = LAT_H, LON_H
    hass.config.path = lambda *parts: str(Path(TMP, *parts))
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    for eid in PRIV.values():
        hass.states.set(eid, FakeState("home"))
    hass.states.set(BS_PRESENCE, FakeState("on"))
    entry = FakeEntry(data=dict(config), options=dict(options or {}))
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=dict(config), options=dict(options or {})))
    start = golden.START
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
                      "starts_at": (start + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
    coord._weather_forecast = [{"datetime": (start + timedelta(hours=h)).isoformat(),
                                "temperature": -5.0 + 3.0 * (h % 24) / 24.0, "wind_speed": 3.0,
                                "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    coord._solar_radiation_forecast = [max(0.0, 200.0 * (1 - abs(12 - (h % 24)) / 12.0)) for h in range(48)]
    loc = coord._solar_location() if hasattr(coord, "_solar_location") else None
    if (({**config, **(options or {})}).get(const.CONF_SOLAR_FORECAST_SOURCE) == const.SOLAR_SOURCE_OPEN_METEO
            and loc is not None):
        coord._open_meteo = OpenMeteoSolar(hass, *loc)
    try:
        asyncio.run(coord._update_current_state())
    except Exception:  # noqa: BLE001 - inputs are best-effort here
        pass
    coord.data = coord._build_data_dict()
    entry.runtime_data = coord
    return hass, entry, coord


def with_collector(hass, entry, coord):
    col = debugger.DebugCollector(hass, entry.entry_id, lambda c: c.close())
    col.begin(entry, "0.0.0")
    now = dt_util.utcnow()
    col.record(coord, coord.data, now)
    col.sample(now, {})
    coord.integration_version = "0.0.0"
    debugger._COLLECTORS[coord] = col
    return col


def cells():
    scen = golden.coordinator_scenarios()
    base = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}
    for name, cfg in scen.items():
        yield name, {**base, **cfg}, {}, False
    allf = {**base, **scen["coord_all_features"], const.CONF_TIBBER_TOKEN: TOKEN, "name": NAME}
    loc_d = {const.CONF_SOLAR_LOCATION: {"latitude": LAT_D, "longitude": LON_D, "radius": 0}}
    loc_o = {const.CONF_SOLAR_LOCATION: {"latitude": LAT_O, "longitude": LON_O}}
    om = {const.CONF_SOLAR_FORECAST_SOURCE: const.SOLAR_SOURCE_OPEN_METEO}
    yield "solar_in_data", {**allf, **loc_d, **om}, {}, False
    yield "solar_in_options", {**allf, **om}, loc_o, False
    yield "solar_both", {**allf, **loc_d, **om}, loc_o, False
    yield "solar_home_fallback", {**allf, **om}, {}, False
    yield "solar_malformed", {**allf, **om, const.CONF_SOLAR_LOCATION: {"latitude": "Storgatan 5", "longitude": "x"}}, {}, False
    yield "away_private_ids", {**allf, **PRIV}, {}, False
    yield "away_binary_sensor", {**allf, const.CONF_AWAY_PRESENCE_ENTITY: BS_PRESENCE}, {}, False
    yield "away_in_options", allf, dict(PRIV), False
    yield "all_private", {**allf, **loc_d, **om, **PRIV}, loc_o, False
    for n in ("solar_in_data", "solar_home_fallback", "all_private", "away_binary_sensor"):
        c = {"solar_in_data": ({**allf, **loc_d, **om}, {}),
             "solar_home_fallback": ({**allf, **om}, {}),
             "all_private": ({**allf, **loc_d, **om, **PRIV}, loc_o),
             "away_binary_sensor": ({**allf, const.CONF_AWAY_PRESENCE_ENTITY: BS_PRESENCE}, {})}[n]
        yield n + "+debug", c[0], c[1], True
    for n in ("coord_minimal", "coord_grid_fee"):
        yield n + "+debug", {**base, **scen[n]}, {}, True
    yield "no_runtime_data", allf, {}, "none"
    yield "coord_data_none", allf, {}, "data_none"
    yield "coord_data_empty", allf, {}, "data_empty"


def nonfinite(n, path):
    if isinstance(n, dict):
        for k, v in n.items():
            yield from nonfinite(v, path + [str(k)])
    elif isinstance(n, (list, tuple)):
        for i, v in enumerate(n):
            yield from nonfinite(v, path + [str(i)])
    elif isinstance(n, float) and not math.isfinite(n):
        yield "/".join(path) + "=" + repr(n)


REQUIRED = ("config", "plan", "inputs", "learning", "exported_at")


def run_grid(tag):
    res = {"cells": 0, "crashes": [], "unser": [], "missing": [], "leaks": {}, "nonfinite": []}
    for name, cfg, opts, mode in cells():
        res["cells"] += 1
        debugger._COLLECTORS.clear()
        try:
            hass, entry, coord = build_coord(cfg, opts)
            if mode is True:
                with_collector(hass, entry, coord)
            elif mode == "none":
                entry.runtime_data = None
            elif mode == "data_none":
                coord.data = None
            elif mode == "data_empty":
                coord.data = {}
        except Exception as err:  # noqa: BLE001
            res["crashes"].append((name, "build: " + repr(err)[:200]))
            continue
        try:
            out = asyncio.run(diagnostics.async_get_config_entry_diagnostics(hass, entry))
        except Exception as err:  # noqa: BLE001
            res["crashes"].append((name, repr(err)[:300] + " @ " + traceback.format_exc().splitlines()[-3][:200]))
            continue
        nf = list(nonfinite(out, []))
        if nf:
            res["nonfinite"].append((name, nf[:3], len(nf)))
        ExtendedJSONEncoder.fallbacks = 0
        try:
            text = json.dumps(out, indent=2, cls=ExtendedJSONEncoder)
            bad = []
            if ExtendedJSONEncoder.fallbacks:
                bad.append(f"repr_fallbacks={ExtendedJSONEncoder.fallbacks}")
            if any(t in text for t in (": NaN", ": Infinity", ": -Infinity", "NaN,", "Infinity,")):
                bad.append("nan_or_inf")
            if bad:
                res["unser"].append((name, bad))
        except (TypeError, ValueError) as err:
            res["unser"].append((name, repr(err)[:200]))
            text = json.dumps(out, default=str)
        need = REQUIRED + (("coordinator",) if entry.runtime_data is not None else ())
        miss = [k for k in need if k not in out or (k == "coordinator" and out[k] is None)]
        if miss:
            res["missing"].append((name, miss))
        hits = []
        for key, tok in TOKENS.items():
            if key.endswith("@2") or key.endswith("@3"):
                # short roundings: count only as a standalone number, not inside a longer one
                import re
                if re.search(r"(?<![\d.])" + re.escape(tok) + r"(?!\d)", text):
                    hits.append(key)
            elif tok in text:
                hits.append(key)
        if hits:
            res["leaks"][name] = hits
    return res


def report(tag, r):
    print(f"# [{tag}] crashes: {r['crashes']}")
    print(f"# [{tag}] unserialisable: {r['unser']}")
    print(f"# [{tag}] missing sections: {r['missing']}")
    sfx = "" if tag == "baseline" else f"_{tag}"
    print(f"RESULT cells{sfx}={r['cells']}")
    print(f"RESULT crashes{sfx}={len(r['crashes'])}")
    print(f"RESULT unserialisable{sfx}={len(r['unser'])}")
    print(f"RESULT missing_sections{sfx}={len(r['missing'])}")
    print(f"# [{tag}] non-finite: {r['nonfinite']}")
    print(f"RESULT nonfinite_cells{sfx}={len(r['nonfinite'])}")
    print(f"RESULT privacy_leaks{sfx}={len(r['leaks'])}")


base = run_grid("baseline")
report("baseline", base)
if base["leaks"]:
    DX0.parent.mkdir(parents=True, exist_ok=True)
    with DX0.open("a") as fh:
        fh.write("\n## D10 g2 diagnostics harness (g2_diagnostics.py) -- baseline 20d2f3a9\n")
        for cell, hits in base["leaks"].items():
            fh.write(f"- cell `{cell}`: tokens found in the download: {hits}\n")

if PERTURB:
    with mock.patch.object(diagnostics, "TO_REDACT", diagnostics.TO_REDACT - set(const.LOCATION_KEYS)):
        report("perturbed_redact", run_grid("p1"))

    def boom(*a, **k):
        raise RuntimeError("perturbation")
    with mock.patch.object(diagnostics, "_plan_summary", boom):
        report("perturbed_plan", run_grid("p2"))

if PERTURB:
    real_dumps = debugger._dumps

    def scrub(v):
        if isinstance(v, float) and not math.isfinite(v):
            return None
        if isinstance(v, dict):
            return {k: scrub(x) for k, x in v.items()}
        if isinstance(v, (list, tuple)):
            return [scrub(x) for x in v]
        return v
    with mock.patch.object(debugger, "_dumps", lambda value: real_dumps(scrub(value))):
        report("perturbed_snapshot_scrub", run_grid("p3"))

pc, tc = time.process_time() - t_cpu0, time.thread_time() - t_thr0
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    sw = [l for l in open('/proc/vmstat') if l.startswith('pswpin')][0].split()[1]
except Exception:
    sw = "na"
print(f"RESULT swapins={sw}")

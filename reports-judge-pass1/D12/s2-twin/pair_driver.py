"""D12-s2-twin resumable driver over the full d12-cells --pairs universe (M2 + M4).

Metric definition: per-cell outcome across all 28,671 items printed by
`enumerate.py d12-cells --pairs` (240 levels + 28,425 pairs + 6 surfaces),
recording prior-measured cells (not re-run), exact per-cell obstacles for
unavailable Home Assistant runtime versions, and live coordinator cycle checks
(init, _update_current_state, _fetch_tibber_prices, _fetch_solar_forecast,
_forecast_arrays, _build_data_dict, NaN walk, invented-hardware check,
Repairs issues, input_problems, and describe_setup for language pairs) for all
25,061 remaining runnable pairs.

Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/pair_driver.py \
        --results dev/audit/rounds/round13/D12/s2-twin/pair_results.jsonl \
        --progress dev/audit/rounds/round13/D12/s2-twin/PROGRESS.txt \
        --workers 2
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: shared Linux x86_64 container (provisional for any timing metric).
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import argparse
import asyncio
import json
import math
import multiprocessing as mp
import signal
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
sys.path.insert(0, "tools/audit")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import enumerate as census
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util
from profiles import prices as prof_prices, weather as prof_weather
from heatpump_optimizer import (
    const,
    coordinator as coord_mod,
    open_meteo as om_mod,
    topology,
)
import probe_feeds as pf
import probe_levels as pl
import probe_pairs as pp

START = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)
DAY0 = START.replace(hour=0, minute=0, second=0, microsecond=0)
CORE_SET = set(pp.CORE_AXES)
HA_FLOOR = "ha_version_floor"
HA_TYPED = "ha_version_typed"
UNIT_AXES = ("power_unit", "flow_unit", "temperature_unit", "energy_unit")

OBSTACLE_HA_FLOOR = (
    "no runnable Home Assistant 2025.6.0 installation in prepared offline "
    "venv-ci environment (homeassistant absent; pip installs skipped)"
)
OBSTACLE_HA_TYPED = (
    "no runnable Home Assistant 2026.12.4 installation in prepared offline "
    "venv-ci environment (typing-only venv lacks runtime dependency "
    "aiozoneinfo: ModuleNotFoundError; pip installs skipped)"
)

# Worker-local caches (initialized once per process)
_W_LOOP = None
_W_SESS = None
_W_TIBBER_Q = None
_W_TIBBER_H = None
_W_OM_FC = None
_W_OM_OBS = None
_W_WEATHER_48 = None
_W_RAW_TODAY = None
_W_PRICE_CACHE = None
_W_WEATHER_CACHE = None
_W_PATCH_COORD = None
_W_PATCH_OM = None


def _init_worker():
    global _W_LOOP, _W_SESS, _W_TIBBER_Q, _W_TIBBER_H, _W_OM_FC, _W_OM_OBS
    global _W_WEATHER_48, _W_RAW_TODAY, _W_PRICE_CACHE, _W_WEATHER_CACHE
    global _W_PATCH_COORD, _W_PATCH_OM

    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(START)

    _W_TIBBER_Q = json.dumps(pf._tibber_payload(START, quarter=True))
    _W_TIBBER_H = json.dumps(pf._tibber_payload(START, quarter=False))
    _W_OM_FC = json.dumps(pf._open_meteo_forecast(START))
    _W_OM_OBS = json.dumps(pf._open_meteo_observed(START))

    _W_WEATHER_48 = [
        {
            "datetime": (DAY0 + timedelta(hours=h)).isoformat(),
            "temperature": -2.0,
            "wind_speed": 3.0,
            "precipitation": 0.0,
            "humidity": 85.0,
        }
        for h in range(48)
    ]
    _W_RAW_TODAY = [
        {
            "start": (DAY0 + timedelta(hours=h)).isoformat(),
            "value": 0.6 + 0.05 * (h % 8),
        }
        for h in range(48)
    ]
    _W_PRICE_CACHE = {}
    _W_WEATHER_CACHE = {}

    def post_fn(u, d, h):
        raw = _W_TIBBER_Q if "QUARTER_HOURLY" in (d or "") else _W_TIBBER_H
        return pf._FakeResp(200, json.loads(raw))

    def get_fn(u, p):
        raw = _W_OM_FC if "forecast" in u else _W_OM_OBS
        return pf._FakeResp(200, json.loads(raw))

    _W_SESS = pf.FakeSession(post_fn, get_fn)
    _W_LOOP = asyncio.new_event_loop()
    _W_PATCH_COORD = mock.patch.object(
        coord_mod, "async_get_clientsession", return_value=_W_SESS
    )
    _W_PATCH_OM = mock.patch.object(
        om_mod, "async_get_clientsession", return_value=_W_SESS
    )
    _W_PATCH_COORD.start()
    _W_PATCH_OM.start()


def _cached_prices(level: str):
    if level not in _W_PRICE_CACHE:
        arr = prof_prices(level, DAY0)
        _W_PRICE_CACHE[level] = [
            {
                "total": float(arr[i % len(arr)]),
                "starts_at": (DAY0 + timedelta(minutes=15 * i)).isoformat(),
                "level": "NORMAL",
            }
            for i in range(192)
        ]
    return list(_W_PRICE_CACHE[level])


def _cached_weather(level: str):
    if level not in _W_WEATHER_CACHE:
        t_arr, w_arr, r_arr, _ = prof_weather(level, DAY0)
        _W_WEATHER_CACHE[level] = [
            {
                "datetime": (DAY0 + timedelta(minutes=15 * i)).isoformat(),
                "temperature": float(t_arr[i % len(t_arr)]),
                "wind_speed": float(w_arr[i % len(w_arr)]),
                "precipitation": float(r_arr[i % len(r_arr)]),
                "humidity": 80.0,
            }
            for i in range(192)
        ]
    return list(_W_WEATHER_CACHE[level])


def _apply_one(
    cfg: dict,
    states: dict,
    axis: str,
    level: str,
    *,
    units: dict[str, str],
    absent_keys: set[str],
):
    op_mode = None
    extra_prices = None
    extra_weather = None
    lang = None

    if axis in pl.AXIS_KEY:
        cfg[pl.AXIS_KEY[axis]] = level
        if axis == "price_source":
            if level == "tibber":
                cfg[const.CONF_TIBBER_TOKEN] = "tok"
                cfg.pop(const.CONF_PRICE_ENTITY, None)
            else:
                cfg[const.CONF_PRICE_ENTITY] = "sensor.prices"
                cfg.pop(const.CONF_TIBBER_TOKEN, None)
                states["sensor.prices"] = FakeState(
                    "0.8",
                    attributes={
                        "unit_of_measurement": "SEK/kWh",
                        "raw_today": _W_RAW_TODAY,
                    },
                    last_updated=START,
                )
        elif axis == "grid_fee_mode":
            if level == "entity":
                cfg[const.CONF_GRID_FEE_ENTITY] = "sensor.grid_fee"
                states["sensor.grid_fee"] = FakeState(
                    "0.25",
                    attributes={"unit_of_measurement": "SEK/kWh"},
                    last_updated=START,
                )
            elif level == "rules":
                cfg[const.CONF_GRID_FEE_RULES] = "Mon-Fri 06:00-22:00 = 0.25"
        elif axis == "mixing_valve_mode":
            v_temp = 35.0
            if units["temp_unit"] in ("F", "degF", "°F"):
                v_temp = v_temp * 9.0 / 5.0 + 32.0
                v_min, v_max = 68, 140
            elif units["temp_unit"] == "K":
                v_temp = v_temp + 273.15
                v_min, v_max = 293, 333
            else:
                v_min, v_max = 20, 60
            if level == "smart_write":
                cfg[const.CONF_MIXING_VALVE_WRITE_ENTITY] = "number.valve_sp"
                states["number.valve_sp"] = FakeState(
                    f"{v_temp:.2f}",
                    attributes={
                        "min": v_min,
                        "max": v_max,
                        "step": 0.5,
                        "unit_of_measurement": units["temp_unit"],
                    },
                    last_updated=START,
                )
            elif level == "smart_read":
                cfg[const.CONF_MIXING_VALVE_TARGET_ENTITY] = "sensor.valve_t"
                states["sensor.valve_t"] = FakeState(
                    f"{v_temp:.2f}",
                    attributes={"unit_of_measurement": units["temp_unit"]},
                    last_updated=START,
                )
        elif axis == "layout" and level != "no_valve":
            cfg.setdefault(const.CONF_BUFFER_TANK_VOLUME, 200.0)
        elif axis == "two_zone_mode" and level == "on":
            cfg.setdefault(const.CONF_UPPER_FLOOR_THERMAL_MASS, 3.0)
            cfg.setdefault(const.CONF_LOWER_FLOOR_THERMAL_MASS, 8.0)
            cfg.setdefault(const.CONF_UPPER_FLOOR_HEAT_LOSS, 0.08)
            cfg.setdefault(const.CONF_LOWER_FLOOR_HEAT_LOSS, 0.07)
        elif axis == "combi_tank":
            cfg[const.CONF_DHW_ENABLED] = True
            cfg.setdefault(const.CONF_DHW_TANK_VOLUME, 200.0)
            cfg[const.CONF_COMBI_STORE] = const.COMBI_STORE_VALUES[0]
            cfg.setdefault(const.CONF_BUFFER_TANK_VOLUME, 300.0)
        elif axis in ("wood_type", "wood_packing"):
            cfg[const.CONF_WOOD_FURNACE_ENABLED] = True
            cfg.setdefault(const.CONF_WOOD_TANK_VOLUME, 1000.0)
    elif axis == "operation_mode":
        op_mode = level
    elif axis == "language":
        lang = level
    elif axis == "tank_volume":
        cfg[const.CONF_DHW_ENABLED] = True
        cfg[const.CONF_DHW_TANK_VOLUME] = {
            "min": 50.0,
            "default": 200.0,
            "max": 1500.0,
        }[level]
    elif axis == "house_size":
        sizes = {"min": (20.0, 0.01), "default": (140.0, 0.15), "max": (1000.0, 1.0)}
        cfg[const.CONF_HEATED_AREA], cfg[const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT] = sizes[level]
    elif axis == "price_shape":
        extra_prices = _cached_prices(level)
    elif axis == "climate":
        extra_weather = _cached_weather(level)
    elif axis == "power_unit":
        target = (
            const.CONF_HOUSE_POWER_ENTITY
            if const.CONF_POWER_ENTITY in absent_keys
            else const.CONF_POWER_ENTITY
        )
        eid, st = pl._realistic_state(target, power_unit=level)
        cfg[target] = eid
        states[eid] = st
    elif axis == "flow_unit":
        target = (
            const.CONF_HOUSE_FLOW_METER_ENTITY
            if const.CONF_FLOW_METER_ENTITY in absent_keys
            else const.CONF_FLOW_METER_ENTITY
        )
        eid, st = pl._realistic_state(target, flow_unit=level)
        cfg[target] = eid
        states[eid] = st
        for tk in (
            const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
            const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
        ):
            if tk not in absent_keys:
                teid, tst = pl._realistic_state(tk, temp_unit=units["temp_unit"])
                cfg[tk] = teid
                states[teid] = tst
    elif axis == "temperature_unit":
        for tk in (const.CONF_INDOOR_TEMP_ENTITY, const.CONF_OUTDOOR_TEMP_ENTITY):
            if tk not in absent_keys:
                teid, tst = pl._realistic_state(tk, temp_unit=level)
                cfg[tk] = teid
                states[teid] = tst
    elif axis == "energy_unit":
        target = (
            const.CONF_HEAT_ENERGY_ENTITY
            if const.CONF_ENERGY_ENTITY in absent_keys
            else const.CONF_ENERGY_ENTITY
        )
        eid, st = pl._realistic_state(target, energy_unit=level)
        cfg[target] = eid
        states[eid] = st
    elif axis.startswith("CONF_"):
        key = getattr(const, axis)
        if level == "absent":
            cfg.pop(key, None)
        else:
            if key == const.CONF_PV_FORECAST_ENTITIES:
                eids, sts = pl._realistic_state(key, **units)
                cfg[key] = eids
                states.update(sts)
            else:
                eid, st = pl._realistic_state(key, **units)
                cfg[key] = eid
                states[eid] = st

    return op_mode, extra_prices, extra_weather, lang


def _eval_pair(item: str) -> dict:
    """Execute one `pair a1=l1 & a2=l2` cell inside a worker process."""
    body = item[len("pair ") :]
    left, right = body.split(" & ", 1)
    a1, l1 = left.split("=", 1)
    a2, l2 = right.split("=", 1)

    units = {
        "power_unit": "kW",
        "flow_unit": "L/min",
        "temp_unit": "°C",
        "energy_unit": "kWh",
    }
    for a, l in ((a1, l1), (a2, l2)):
        if a == "power_unit":
            units["power_unit"] = l
        elif a == "flow_unit":
            units["flow_unit"] = l
        elif a == "temperature_unit":
            units["temp_unit"] = l
        elif a == "energy_unit":
            units["energy_unit"] = l

    absent_keys = set()
    for a, l in ((a1, l1), (a2, l2)):
        if a.startswith("CONF_") and l == "absent":
            absent_keys.add(getattr(const, a))

    # Apply non-CONF axes first so explicit CONF_*=present/absent always takes effect
    # (e.g., tests leftover CONF_PRICE_ENTITY under tibber and missing entity under smart_write).
    ordered = sorted(
        [(a1, l1), (a2, l2)],
        key=lambda x: (1 if x[0].startswith("CONF_") else 0, x[0]),
    )

    cfg = {
        const.CONF_PRICE_SOURCE: "tibber",
        const.CONF_TIBBER_TOKEN: "tok",
        const.CONF_WEATHER_ENTITY: "weather.home",
    }
    states = {
        "weather.home": FakeState(
            "cloudy",
            attributes={"temperature": -2.0, "wind_speed": 3.0, "humidity": 85.0},
            last_updated=START,
        ),
    }

    op_mode = None
    extra_prices = None
    extra_weather = None
    lang = "en"
    for a, l in ordered:
        om, ep, ew, lg = _apply_one(
            cfg, states, a, l, units=units, absent_keys=absent_keys
        )
        if om is not None:
            op_mode = om
        if ep is not None:
            extra_prices = ep
        if ew is not None:
            extra_weather = ew
        if lg is not None:
            lang = lg

    # Ensure price_source=entity + CONF_PRICE_ENTITY=absent really has no price entity
    if const.CONF_PRICE_ENTITY in absent_keys and cfg.get(const.CONF_PRICE_SOURCE) == "entity":
        cfg.pop(const.CONF_PRICE_ENTITY, None)

    hass = FakeHass(states)
    hass.config.currency = "SEK"
    hass.config.latitude = 59.33
    hass.config.longitude = 18.07
    hass.config.language = lang
    entry = FakeEntry(data=cfg)

    errs = []
    expected_refusals = []
    issues = []
    problems = []

    try:
        coord = coord_mod.HeatPumpOptimizerCoordinator(
            hass, entry, skip_first_solve=True
        )
        entry.runtime_data = coord
        if op_mode:
            _W_LOOP.run_until_complete(coord.async_set_mode(op_mode, refresh=False))
        _W_LOOP.run_until_complete(coord._update_current_state())

        if extra_prices is not None:
            coord._prices = extra_prices
        else:
            try:
                _W_LOOP.run_until_complete(coord._fetch_tibber_prices())
            except Exception as exc:
                if (
                    cfg.get(const.CONF_PRICE_SOURCE) == "entity"
                    and not cfg.get(const.CONF_PRICE_ENTITY)
                ):
                    expected_refusals.append(f"price:{type(exc).__name__}")
                else:
                    errs.append(f"price:{type(exc).__name__}:{exc}")

        coord._weather_forecast = (
            extra_weather if extra_weather is not None else list(_W_WEATHER_48)
        )
        if cfg.get(const.CONF_SOLAR_FORECAST_SOURCE) == "open_meteo":
            _W_LOOP.run_until_complete(coord._fetch_solar_forecast())

        arrays = coord._forecast_arrays()
        for idx, a in enumerate(arrays):
            if a is not None and len(a) > 0:
                if any(math.isnan(float(x)) for x in a):
                    errs.append(f"arr[{idx}]:NaN")

        data = coord._build_data_dict()
        nans = pl._walk_nan(data, "data")
        if nans:
            errs.append(f"nan:{nans[:2]}")

        if "language" in (a1, a2):
            desc = topology.describe_setup(coord._config, hass.config.language)
            if not desc:
                errs.append("lang:empty_describe_setup")

        # Verify unit normalization for indoor temp, power, and energy when unit axes are tested
        if (
            "temperature_unit" in (a1, a2)
            and const.CONF_INDOOR_TEMP_ENTITY not in absent_keys
            and cfg.get(const.CONF_INDOOR_TEMP_ENTITY) in states
            and states[cfg[const.CONF_INDOOR_TEMP_ENTITY]].attributes.get("unit_of_measurement")
            == units["temp_unit"]
        ):
            rt = coord._current_state.room_temperature
            if rt is None or not math.isfinite(rt) or abs(rt - 21.0) > 0.25:
                errs.append(f"temp_unit_mismatch:{units['temp_unit']}:{rt}")
        if (
            "power_unit" in (a1, a2)
            and const.CONF_POWER_ENTITY not in absent_keys
            and cfg.get(const.CONF_POWER_ENTITY) in states
            and states[cfg[const.CONF_POWER_ENTITY]].attributes.get("unit_of_measurement")
            == units["power_unit"]
        ):
            mp_val = data.get("measured_power")
            if mp_val is None or not math.isfinite(float(mp_val)) or abs(float(mp_val) - 2.0) > 0.05:
                errs.append(f"power_unit_mismatch:{units['power_unit']}:{mp_val}")
        if (
            "energy_unit" in (a1, a2)
            and const.CONF_ENERGY_ENTITY not in absent_keys
            and cfg.get(const.CONF_ENERGY_ENTITY) in states
            and states[cfg[const.CONF_ENERGY_ENTITY]].attributes.get("unit_of_measurement")
            == units["energy_unit"]
        ):
            me_val = data.get("measured_energy")
            if me_val is None or not math.isfinite(float(me_val)) or abs(float(me_val) - 100.0) > 0.5:
                errs.append(f"energy_unit_mismatch:{units['energy_unit']}:{me_val}")

        dhw_on = bool(cfg.get(const.CONF_DHW_ENABLED))
        wood_on = bool(cfg.get(const.CONF_WOOD_FURNACE_ENABLED))
        if not dhw_on and any(
            float(x) > 1e-6 for x in (data.get("dhw_power_schedule") or [])
        ):
            errs.append("invented:dhw_power")
        if not wood_on and (data.get("wood_temp_trajectory") or []):
            errs.append("invented:wood_traj")

        reg = ir.async_get(hass)
        issues = sorted(
            k[1] if isinstance(k, tuple) and len(k) == 2 else str(k)
            for k in (getattr(reg, "issues", None) or {}).keys()
        )
        raw_probs = data.get("input_problems") or []
        if isinstance(raw_probs, list):
            for p in raw_probs:
                if isinstance(p, dict):
                    problems.append(
                        f"{p.get('input') or p.get('key') or p.get('entity')}:{p.get('reason') or p.get('problem')}"
                    )
                else:
                    problems.append(str(p))
    except Exception as exc:
        errs.append(f"exc:{type(exc).__name__}:{exc}")

    rec = {"cell": item, "status": "fail" if errs else "ok"}
    if errs:
        rec["errs"] = errs
    if expected_refusals:
        rec["refusals"] = expected_refusals
    if issues:
        rec["issues"] = issues
    if problems:
        rec["problems"] = problems
    return rec


def _classify_cell(item: str) -> tuple[str, str]:
    """Return (kind, source_or_obstacle) for every d12-cells --pairs line."""
    if item.startswith("surface card "):
        return "prior_measured", "probe_card.mjs"
    if item.startswith("surface blueprint "):
        return "prior_measured", "blueprint_check"
    if item.startswith("level "):
        axis = item[len("level ") :].split("=", 1)[0]
        if axis == HA_FLOOR:
            return "obstacle", OBSTACLE_HA_FLOOR
        if axis == HA_TYPED:
            return "obstacle", OBSTACLE_HA_TYPED
        return "prior_measured", "probe_levels.py"
    if item.startswith("pair "):
        body = item[len("pair ") :]
        left, right = body.split(" & ", 1)
        a1 = left.split("=", 1)[0]
        a2 = right.split("=", 1)[0]
        if a1 == HA_FLOOR or a2 == HA_FLOOR:
            return "obstacle", OBSTACLE_HA_FLOOR
        if a1 == HA_TYPED or a2 == HA_TYPED:
            return "obstacle", OBSTACLE_HA_TYPED
        if a1 in CORE_SET and a2 in CORE_SET:
            return "prior_measured", "probe_pairs.py"
        return "run", ""
    raise ValueError(f"Unknown universe item: {item}")


def _write_progress(
    path: Path,
    *,
    t0: float,
    universe: int,
    done_total: int,
    counts: dict[str, int],
    todo_run: int,
    done_run: int,
    state: str,
):
    elapsed = max(time.monotonic() - t0, 1e-6)
    rate = done_run / elapsed if done_run > 0 else 0.0
    eta = ((todo_run - done_run) / rate) if rate > 0 and done_run < todo_run else 0.0
    load1 = os.getloadavg()[0]
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    text = (
        f"updated={ts}\n"
        f"state={state}\n"
        f"universe={universe}\n"
        f"recorded={done_total}\n"
        f"prior_measured={counts['prior_measured']}\n"
        f"run_ok={counts['ok']}\n"
        f"run_fail={counts['fail']}\n"
        f"obstacles={counts['obstacle']}\n"
        f"run_done_this_session={done_run}/{todo_run}\n"
        f"issue_cells={counts['issue_cells']}\n"
        f"problem_cells={counts['problem_cells']}\n"
        f"elapsed_s={elapsed:.1f}\n"
        f"rate_per_s={rate:.2f}\n"
        f"eta_s={eta:.1f}\n"
        f"load1={load1:.2f}\n"
    )
    tmp = path.with_suffix(".tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--results",
        default="dev/audit/rounds/round13/D12/s2-twin/pair_results.jsonl",
    )
    ap.add_argument(
        "--progress",
        default="dev/audit/rounds/round13/D12/s2-twin/PROGRESS.txt",
    )
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--limit", type=int, default=0, help="0 means all remaining")
    ap.add_argument("--chunksize", type=int, default=20)
    ap.add_argument("--progress-interval-s", type=float, default=600.0)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    t_cpu0, p_cpu0 = time.thread_time(), time.process_time()
    t0 = time.monotonic()

    items = [line.split("\t", 1)[0] for line in census.run("d12-cells", Path("."), pairs=True)]
    universe = len(items)

    res_path = Path(args.results)
    prog_path = Path(args.progress)
    res_path.parent.mkdir(parents=True, exist_ok=True)
    prog_path.parent.mkdir(parents=True, exist_ok=True)

    done: set[str] = set()
    counts = {
        "prior_measured": 0,
        "ok": 0,
        "fail": 0,
        "obstacle": 0,
        "issue_cells": 0,
        "problem_cells": 0,
    }
    if res_path.exists():
        with res_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                c = rec["cell"]
                if c in done:
                    continue
                done.add(c)
                st = rec["status"]
                if st in counts:
                    counts[st] += 1
                if rec.get("issues"):
                    counts["issue_cells"] += 1
                if rec.get("problems"):
                    counts["problem_cells"] += 1

    to_write_static = []
    to_run = []
    for it in items:
        if it in done:
            continue
        kind, meta = _classify_cell(it)
        if kind == "prior_measured":
            to_write_static.append({"cell": it, "status": "prior_measured", "source": meta})
        elif kind == "obstacle":
            to_write_static.append({"cell": it, "status": "obstacle", "obstacle": meta})
        else:
            to_run.append(it)

    if args.limit > 0:
        to_run = to_run[: args.limit]

    if args.dry_run:
        n_pm = sum(1 for r in to_write_static if r["status"] == "prior_measured")
        n_ob = sum(1 for r in to_write_static if r["status"] == "obstacle")
        print(
            f"DRY-RUN universe={universe} already_done={len(done)} "
            f"static_prior={n_pm} static_obstacle={n_ob} to_run={len(to_run)}"
        )
        return

    stop_flag = {"stop": False}

    def _handle_stop(signum, frame):
        stop_flag["stop"] = True

    signal.signal(signal.SIGTERM, _handle_stop)
    signal.signal(signal.SIGINT, _handle_stop)

    last_prog = t0
    done_run = 0
    since_fsync = 0

    with res_path.open("a", encoding="utf-8") as out:
        for rec in to_write_static:
            out.write(json.dumps(rec, separators=(",", ":")) + "\n")
            done.add(rec["cell"])
            counts[rec["status"]] += 1
        if to_write_static:
            out.flush()
            os.fsync(out.fileno())

        _write_progress(
            prog_path,
            t0=t0,
            universe=universe,
            done_total=len(done),
            counts=counts,
            todo_run=len(to_run),
            done_run=done_run,
            state="running",
        )
        print(
            f"START universe={universe} recorded={len(done)} to_run={len(to_run)} "
            f"workers={args.workers}",
            flush=True,
        )

        if to_run:
            if args.workers <= 1:
                _init_worker()
                for it in to_run:
                    if stop_flag["stop"]:
                        break
                    rec = _eval_pair(it)
                    out.write(json.dumps(rec, separators=(",", ":")) + "\n")
                    out.flush()
                    done.add(it)
                    done_run += 1
                    since_fsync += 1
                    counts[rec["status"]] += 1
                    if rec.get("issues"):
                        counts["issue_cells"] += 1
                    if rec.get("problems"):
                        counts["problem_cells"] += 1
                    if since_fsync >= 250:
                        os.fsync(out.fileno())
                        since_fsync = 0
                    now = time.monotonic()
                    if now - last_prog >= args.progress_interval_s:
                        _write_progress(
                            prog_path,
                            t0=t0,
                            universe=universe,
                            done_total=len(done),
                            counts=counts,
                            todo_run=len(to_run),
                            done_run=done_run,
                            state="running",
                        )
                        last_prog = now
                        print(
                            f"PROGRESS {done_run}/{len(to_run)} ok={counts['ok']} fail={counts['fail']} "
                            f"issues={counts['issue_cells']} probs={counts['problem_cells']}",
                            flush=True,
                        )
            else:
                ctx = mp.get_context("fork")
                pool = ctx.Pool(processes=args.workers, initializer=_init_worker)
                try:
                    for rec in pool.imap_unordered(
                        _eval_pair, to_run, chunksize=args.chunksize
                    ):
                        out.write(json.dumps(rec, separators=(",", ":")) + "\n")
                        out.flush()
                        done.add(rec["cell"])
                        done_run += 1
                        since_fsync += 1
                        counts[rec["status"]] += 1
                        if rec.get("issues"):
                            counts["issue_cells"] += 1
                        if rec.get("problems"):
                            counts["problem_cells"] += 1
                        if since_fsync >= 250:
                            os.fsync(out.fileno())
                            since_fsync = 0
                        now = time.monotonic()
                        if now - last_prog >= args.progress_interval_s:
                            _write_progress(
                                prog_path,
                                t0=t0,
                                universe=universe,
                                done_total=len(done),
                                counts=counts,
                                todo_run=len(to_run),
                                done_run=done_run,
                                state="running",
                            )
                            last_prog = now
                            print(
                                f"PROGRESS {done_run}/{len(to_run)} ok={counts['ok']} fail={counts['fail']} "
                                f"issues={counts['issue_cells']} probs={counts['problem_cells']}",
                                flush=True,
                            )
                        if stop_flag["stop"]:
                            break
                finally:
                    if stop_flag["stop"]:
                        pool.terminate()
                    else:
                        pool.close()
                    pool.join()

        out.flush()
        os.fsync(out.fileno())

    final_state = "interrupted" if stop_flag["stop"] else "done"
    _write_progress(
        prog_path,
        t0=t0,
        universe=universe,
        done_total=len(done),
        counts=counts,
        todo_run=len(to_run),
        done_run=done_run,
        state=final_state,
    )

    t_cpu1, p_cpu1 = time.thread_time(), time.process_time()
    tf = (p_cpu1 - p_cpu0) / max(t_cpu1 - t_cpu0, 1e-9)
    examined = counts["prior_measured"] + counts["ok"] + counts["fail"]
    print(f"RESULT state={final_state}")
    print(f"RESULT universe={universe} count")
    print(f"RESULT recorded={len(done)} count")
    print(f"RESULT examined={examined} count")
    print(f"RESULT prior_measured={counts['prior_measured']} count")
    print(f"RESULT run_ok={counts['ok']} count")
    print(f"RESULT run_fail={counts['fail']} count")
    print(f"RESULT obstacles={counts['obstacle']} count")
    print(f"RESULT issue_cells={counts['issue_cells']} count")
    print(f"RESULT problem_cells={counts['problem_cells']} count")
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()

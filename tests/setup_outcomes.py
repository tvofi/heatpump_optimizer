#!/usr/bin/env python3
"""Whole-house coordinator outcome checks, copy-free read proof, and PR reach selector.

The setup tests of ``R12-OWNER-SETUP-TESTS`` (design ``40810414``):
- Imports ``tests/house_plant.py`` for settled starts (never copies ``Plant``).
- Uses ``tests/generality_matrix.py`` ``houses()`` (no axes or expected numbers
  owned here).
- Feeds prices, weather, and solar irradiance at the outer boundary
  (``weather.get_forecasts`` service handler, ``FakeHass`` price/PV states, and
  outer HTTP sessions for ``price_source="tibber"`` and
  ``solar_source="open_meteo"``) and seeds monthly ``peak_tracker`` peaks for
  ``power_tariff`` houses.
- Drives quiet-window caps through ``HeatPumpOptimizerCoordinator`` and
  ``quiet_windows.py`` (never straight ``np.full(96, 3.0)`` to ``solve_inputs``).
- Verifies copy-free reads (``CopyFilter``), list-valued entity keys, derived
  ``OptimizationConfig`` / ``ThermalParameters`` / ``power_caps_extra`` fields
  (including ``price_risk_lambda``, configured ``comfort_weight`` and
  ``cycling_cost`` when their learners are off, and ``fault_hold``). A setting
  nothing reads fails a hand-made house; over the generated ones it is printed
  as not covered.
- Runs the 55-row combi 24 h lane, coordinator-driven ``#4942`` quiet-cap
  check, ``#4939``/``#4941`` step-size check, and cooling checks across all 8
  ``pump_mode.cooling_spellings()`` for both ``no_cooling_circuit`` settings.
- Emits a ``sys.monitoring`` ``PY_START`` per-house reach map artifact for the
  nightly workflow and selects PR houses rarest-first/cheapest-first within a
  5-minute budget, treating module-level constant edits and non-Python data
  files as reaching all houses.

- What a house is held to is read off its stored settings here, never through
  the product's readers. That is each plain setting in the solve; the comfort
  band, the hot-water hours, the price and the fee of each step; and the lowest
  each room may be, in the plan and on the lived day.
- Hours are the house's own. Some houses stand in zones with an offset, two of
  them over a clock change.
- Every entity the optimizer commands is a device that follows, and is held
  against the published plan each minute and against the state it was found in
  after Off and after an unload (``tests/house_devices.py``).
- One seventh of the hand-made houses lives a whole day each night on what its
  devices ask of the pump (``house_plant.FollowedDay``): with one feature on and
  with it off, each again with every price a millionth higher. A feature is a
  fault where both days with it cost more than both without. The feature is the
  next of all the integration has; a switch the house has off is lent to it.
- The night runs in shards; each row is written as its house finishes, and
  ``--merge`` judges them together and names what did not run.

Usage:
    PYTHONPATH=tests/hastub python3 tests/setup_outcomes.py --self-test
    PYTHONPATH=tests/hastub python3 tests/setup_outcomes.py --nightly --shard 0/3 --parts DIR
    PYTHONPATH=tests/hastub python3 tests/setup_outcomes.py --nightly --merge --parts DIR --emit-reach PATH
    PYTHONPATH=tests/hastub python3 tests/setup_outcomes.py --select --reach-map PATH --diff BASE
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import ast  # noqa: E402
import asyncio  # noqa: E402
import contextlib  # noqa: E402
import copy  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
import warnings  # noqa: E402
from collections import Counter  # noqa: E402
from collections.abc import Iterator, Mapping  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from dataclasses import fields, replace  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402
from types import SimpleNamespace  # noqa: E402
from typing import Any  # noqa: E402

from zoneinfo import ZoneInfo  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT / "tests" / "hastub"), str(ROOT / "tests"), str(ROOT / "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import generality_matrix as M  # noqa: E402
import house_devices  # noqa: E402
import house_plant  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState, _process_on_unload  # noqa: E402
from homeassistant.helpers import storage  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    away as away_mod,
    const as C,
    coordinator as cm,
    dhw_planner,
    duty_switch,
    entry_config as ec_mod,
    freq_control,
    grid_fee,
    hybrid_source,
    off_restore,
    open_meteo,
    process_plant,
    pump_mode,
    quiet_windows,
    room_source,
    solve_record,
    thermal_model as TM,
    topology,
)
from heatpump_optimizer.duty_switch import DutySwitchLearner  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from heatpump_optimizer.tariff import (  # noqa: E402
    CapacityTariff,
    PeakBilling,
    peak_cost,
    peak_tariff_hours,
    peak_tariff_months,
    plan_window_days,
)
from profiles import comfort_rows, house_kind, prices, solve_inputs, unswept_kinds, weather  # noqa: E402

NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
#: The zone of a house that names none, and the one the double's clock has outside a house.
ZONE = dt_util.DEFAULT_TIME_ZONE
PR_BUDGET_SECONDS = 300
CURATED_REL = "dev/audit/config/setup_curated.json"
BUNDLES_REL = "dev/audit/config/bundles.json"
REACH_SCHEMA_VERSION = 2
MAX_PR_WORKERS = 4
REALISTIC_COMMON = "realistic:common"
REALISTIC_EDGE = "realistic:edge-case"
REALISTIC_TIERS: tuple[str, ...] = (REALISTIC_COMMON, REALISTIC_EDGE)
REFUSED_TIER = "refused"
GENERIC_AXIS_B_TAGS: frozenset[str] = frozenset({
    "climate:winter_cold",
    "day:ordinary",
    "grid_fee:none",
    "pump_mod:inverter",
    "pump_duty:off",
})
WATCHED_DATA_FILES = (
    "dev/audit/config/objective.json",
    CURATED_REL,
    BUNDLES_REL,
    "tests/setup_outcomes.py",
    "tests/house_devices.py",
    "tests/house_plant.py",
    "tests/generality_matrix.py",
    "tests/harness.py",
    "tests/profiles.py",
)
WATCHED_INPUT_PREFIXES = ("tests/hastub/",)
REACH_MONITOR_TOOL_ID = 2
REPO_PREFIX = "custom_components/heatpump_optimizer/"

KNOWN = {v for k, v in vars(C).items() if k.startswith("CONF_") and isinstance(v, str)} | {"name"}
ENTITY_KEYS = {
    v for k, v in vars(C).items()
    if k.startswith("CONF_") and isinstance(v, str) and v.endswith(("_entity", "_entities", "_sensor"))
}
#: The settings that say what a device's number means, and what each is unless it is stored.
DEVICE_KINDS = {
    C.CONF_SPACE_SETPOINT_UNIT: C.DEFAULT_SPACE_SETPOINT_UNIT,
    C.CONF_HEAT_CURVE_TARGET_KIND: C.DEFAULT_HEAT_CURVE_TARGET_KIND,
    C.CONF_MIXING_VALVE_WRITE_TARGET_KIND: C.DEFAULT_MIXING_VALVE_WRITE_TARGET_KIND,
}
#: The room sensors inside ``zone_groups``, as ``_extract_entities`` lists them beside the entity settings.
GROUP_SENSORS = f"{C.CONF_ZONE_GROUPS}: {C.CONF_INDOOR_TEMP_ENTITY}"
RUNTIME_TP = {
    "valve_curve_shift_k",
    "dhw_inlet_current",
    "defrost_derate",
    "ambient_humidity",
    "dhw_hourly_draw_pattern",
    "buffer_room_current",
}
EC_FIELDS = {f.name for f in fields(ec_mod.EntryConfig) if f.name != "raw"}

# Only truly per-solve framing / learner internals remain skipped.
# Per verdict 55079a21 Note 1, price_risk_lambda is checked directly from
# stored config (coordinator.py:5416), and comfort_weight / cycling_cost are
# checked against configured values whenever their respective learners are off
# (coordinator.py:9074-9075, 9514-9515).
SKIP_OC_RUNTIME = {
    "horizon_hours",
    "time_step_minutes",
    "holiday_dates",
    "peak_today",
    "duty_switch_stop_probability",
    "duty_switch_off_seconds",
    "duty_leg_before",
    "duty_leg_stopped",
    "dhw_approach_minutes",
    "away_until",
    "away_band",
    "unwidened_min_temp",
}

#: What is known to be red: (house or check, how its fault begins) -> the open issue. Any other fault fails, and so does a row
#: here whose fault is gone.
KNOWN_RED: dict[tuple[str, str], int] = {}

# Switches whose plan effect requires seeded learner history or trigger events
# (printed explicitly as "config exercised; solver/plan effect not covered").
LEARNER_OR_TRIGGER_SWITCHES: dict[str, str] = {
    "CONF_CAPACITY_CURVE_ENABLED": "learner needs history",
    "CONF_COMFORT_LEARNING_ENABLED": "learner needs history",
    "CONF_CONFIDENCE_MARGINS_ENABLED": "tuning needs error history",
    "CONF_COP_LEARNING_ENABLED": "learner needs power history",
    "CONF_CURVE_LEARNING_ENABLED": "learner needs history",
    "CONF_DHW_ELASTIC_LEGIONELLA_ENABLED": "trigger needs overdue disinfection",
    "CONF_DHW_FREE_DISINFECTION_ENABLED": "trigger needs overdue disinfection",
    "CONF_DHW_QUANTILE_TARGETS_ENABLED": "learner needs draw history",
    "CONF_FUSE_GUARD_ENABLED": "trigger needs load near fuse limit",
    "CONF_IMMERSION_FEEDBACK_ENABLED": "learner needs immersion pulse",
    "CONF_INTERNAL_GAINS_LEARNING_ENABLED": "learner needs history",
    "CONF_MOLD_GUARD_ENABLED": "trigger needs high indoor humidity",
    "CONF_OPEN_WINDOW_RELAX_ENABLED": "trigger needs rapid indoor drop",
    "CONF_OUTAGE_RECOVERY_ENABLED": "trigger needs outage event",
    "CONF_PEAK_GUARD_ENABLED": "trigger needs peak event + lever",
    "CONF_PRECIP_TYPE_ENABLED": "trigger needs precip/snow",
    "CONF_PRICE_PRIOR_ENABLED": "learner needs price history",
    "CONF_PRICE_TILES_ENABLED": "tuning feature without direct plan step change",
    "CONF_ROOM_LIFT_ENABLED": "needs room list (install register rows)",
    "CONF_SCENARIO_SAVINGS_ENABLED": "repair/offer path, no plan change",
    "CONF_SNOW_ROOF_FACTOR_ENABLED": "trigger needs snow",
    "CONF_SOLAR_APERTURE_LEARNING_ENABLED": "learner needs history",
    "CONF_STALENESS_ENABLED": "trigger needs stale sensor",
    "CONF_SYSID_ENABLED": "learner needs history",
    "CONF_WEAR_AUTOTUNE_ENABLED": "learner needs history",
}



class CopyFilter:
    """Suppress whole-mapping copies (dict(m), {**m}, items(), values(), __iter__).

    In CPython 3.12+, dict(mapping) and {**mapping} call mapping.keys(),
    exhaust __iter__(), then call mapping.__getitem__(k) for every key in exact
    insertion order in the same caller frame. Buffering that exact sequence and
    dropping it on completion keeps genuine single-key reads tracked while
    refusing to credit untouched keys read only by a copy.
    """

    def __init__(self, log: set[str]) -> None:
        self.log = log
        self.in_view = 0
        self.suppress_raw = 0
        self.pending: dict[int, list[Any]] = {}

    def on_keys(self, obj: Any, keys: list[str], caller_code: Any) -> None:
        if keys:
            self.pending[id(obj)] = [keys, [], 0, caller_code]

    def on_getitem(self, obj: Any, key: Any, caller_code: Any) -> bool:
        """Return True if this lookup belongs to a copy/view and must NOT log."""
        if self.in_view > 0:
            return True
        st = self.pending.get(id(obj))
        if st is not None:
            keys, buf, idx, code = st
            if caller_code is code and idx < len(keys) and key == keys[idx]:
                buf.append(key)
                st[2] += 1
                if st[2] == len(keys):
                    del self.pending[id(obj)]
                return True
            self.log.update(k for k in buf if isinstance(k, str))
            del self.pending[id(obj)]
        if isinstance(key, str):
            self.log.add(key)
        return False

    def flush(self) -> None:
        for _obj_id, (_keys, buf, _idx, _code) in list(self.pending.items()):
            self.log.update(k for k in buf if isinstance(k, str))
        self.pending.clear()


class TrackedRaw(Mapping):
    """Wrap ``EntryConfig.raw`` to record genuine single-key reads only."""

    def __init__(self, data: Mapping[str, Any], cf: CopyFilter) -> None:
        self._data = dict(data)
        self._cf = cf

    def __getitem__(self, key: str) -> Any:
        if self._cf.suppress_raw == 0:
            self._cf.on_getitem(self, key, sys._getframe(1).f_code)
        return self._data[key]

    def get(self, key: str, default: Any = None) -> Any:
        if self._cf.suppress_raw == 0 and self._cf.in_view == 0 and isinstance(key, str):
            self._cf.log.add(key)
        return self._data.get(key, default)

    def __contains__(self, key: object) -> bool:
        if self._cf.suppress_raw == 0 and self._cf.in_view == 0 and isinstance(key, str):
            self._cf.log.add(key)
        return key in self._data

    def keys(self):
        self._cf.on_keys(self, list(self._data.keys()), sys._getframe(1).f_code)
        return super().keys()

    def __iter__(self):
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def items(self):
        return self._data.items()

    def values(self):
        return self._data.values()



class _FakeHttpResponse:
    def __init__(self, status: int, payload: dict[str, Any]) -> None:
        self.status = status
        self._payload = payload

    async def __aenter__(self) -> "_FakeHttpResponse":
        return self

    async def __aexit__(self, *exc: Any) -> bool:
        return False

    async def json(self, content_type: Any = None) -> dict[str, Any]:
        return self._payload


class _FakeHttpSession:
    """Outer-boundary aiohttp stub serving Tibber POST and Open-Meteo GET."""

    def __init__(self, tibber_payload: dict[str, Any], forecast_payload: dict[str, Any], observed_payload: dict[str, Any]) -> None:
        self._tibber_payload = tibber_payload
        self._forecast_payload = forecast_payload
        self._observed_payload = observed_payload
        self.post_calls = 0
        self.get_urls: list[str] = []

    def post(self, url: str, *args: Any, **kwargs: Any) -> _FakeHttpResponse:
        self.post_calls += 1
        return _FakeHttpResponse(200, self._tibber_payload)

    def get(self, url: str, *args: Any, **kwargs: Any) -> _FakeHttpResponse:
        self.get_urls.append(url)
        if url == C.OPEN_METEO_SATELLITE_URL:
            return _FakeHttpResponse(200, self._observed_payload)
        return _FakeHttpResponse(200, self._forecast_payload)


def _reads(curve: Any, at: datetime) -> float:
    """A day's curve of quarters at ``at``, by that instant's own clock."""
    return float(curve[(at.hour * 4 + at.minute // 15) % len(curve)])


def _quarters(now: datetime, days_on: int = 0) -> list[datetime]:
    """Every quarter of a local day, ``days_on`` after the one ``now`` is in: 92 or 100 where the clock changes."""
    day = dt_util.as_local(now).replace(hour=0, minute=0, second=0, microsecond=0, fold=0) + timedelta(days=days_on)
    begin, end = (edge.astimezone(timezone.utc) for edge in (day, day + timedelta(days=1)))
    return [(begin + timedelta(minutes=15 * q)).astimezone(day.tzinfo) for q in range(round((end - begin) / timedelta(minutes=15)))]


def _tibber_payload(px: np.ndarray, now: datetime) -> dict[str, Any]:
    """Build a Tibber GraphQL quarter-hour payload of today and tomorrow."""
    days = {
        name: [{"startsAt": at.isoformat(), "total": _reads(px, at), "level": "NORMAL"} for at in _quarters(now, on)]
        for name, on in (("today", 0), ("tomorrow", 1))
    }
    return {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": days}}]}}}


def _price_entity_attrs(px: np.ndarray, now: datetime) -> dict[str, Any]:
    return {
        "unit_of_measurement": "SEK/kWh",
        **{name: [{"start": at.isoformat(), "value": _reads(px, at)} for at in _quarters(now, on)]
           for name, on in (("raw_today", 0), ("raw_tomorrow", 1))},
    }


def _open_meteo_payloads(so: np.ndarray, now: datetime, *, include_solar: bool) -> tuple[dict[str, Any], dict[str, Any]]:
    base = now.astimezone(timezone.utc).replace(minute=0, second=0, microsecond=0) - timedelta(hours=6)

    def sun(step: timedelta, count: int) -> tuple[list[str], list[float]]:
        at = [base + step * k for k in range(count)]
        return ([t.isoformat().replace("+00:00", "Z") for t in at],
                [_reads(so, dt_util.as_local(t)) if include_solar else 0.0 for t in at])

    times_15, rad_15 = sun(timedelta(minutes=15), 288)
    times_h, rad_h = sun(timedelta(hours=1), 72)
    forecast = {
        "minutely_15": {"time": times_15, "shortwave_radiation": rad_15},
        "hourly": {
            "time": times_h,
            "shortwave_radiation": rad_h,
            "relative_humidity_2m": [85.0] * len(times_h),
            "snowfall": [0.0] * len(times_h),
        },
    }
    observed = {
        "hourly": {
            "time": times_h[:12],
            "shortwave_radiation": rad_h[:12],
        }
    }
    return forecast, observed


def _value(key: str, *, away_on: bool = False) -> str:
    k = key.lower()
    if "grid_fee_entity" in k:
        return "1.50"
    if "hybrid_source_cost_entity" in k:
        return "1.20"
    if "hybrid_source_availability_entity" in k:
        return "on"
    if "room_source_" in k and "_surface_entity" in k:
        return "45.0"
    if "room_source_" in k and "_power_entity" in k:
        return "1.5"
    if "room_source_" in k and "_flag_entity" in k:
        return "off"
    if "away_presence" in k:
        return "not_home" if away_on else "home"
    if "heat_pump_mode" in k:
        return "Heating+DHW"
    for word, val in (
        ("indoor_humidity", "40"),
        ("humidity", "85"),
        ("lower_floor", "21"),
        ("indoor", "21"),
        ("outdoor", "-3"),
        ("supply", "38"),
        ("return", "32"),
        ("buffer", "42"),
        ("dhw_temp", "50"),
        ("wood_tank_top", "60"),
        ("wood_tank_bottom", "40"),
        ("temp", "35"),
        ("power", "0.0"),
        ("energy", "1000"),
        ("flow", "12"),
        ("freq", "0"),
        ("price", "1.0"),
        ("fault", "off"),
        ("switch", "on"),
        ("capacity_limited", "off"),
        ("calendar", "off"),
    ):
        if word in k:
            return val
    return "off"


def _unit(key: str) -> str | None:
    k = key.lower()
    if "room_source_" in k and "_surface_entity" in k:
        return "°C"
    if "room_source_" in k and "_power_entity" in k:
        return "kW"
    return {
        "temp": "°C",
        "power": "kW",
        "energy": "kWh",
        "flow": "L/min",
        "freq": "Hz",
        "humidity": "%",
    }.get(next((w for w in ("temp", "power", "energy", "flow", "freq", "humidity") if w in k), ""), None)


def _extract_entities(cfg: Mapping[str, Any]) -> dict[str, list[str]]:
    """Extract all mapped entity IDs, including list/tuple-valued entity keys."""
    out: dict[str, list[str]] = {}
    for key, val in cfg.items():
        if key not in ENTITY_KEYS:
            continue
        if isinstance(val, str) and val:
            out[key] = [val]
        elif isinstance(val, (list, tuple)):
            ids = [str(e) for e in val if isinstance(e, str) and e]
            if ids:
                out[key] = ids
    if rooms := [str(group["sensor_entity"]) for group in cfg.get(C.CONF_ZONE_GROUPS) or () if group.get("sensor_entity")]:
        out[GROUP_SENSORS] = rooms
    return out


def _install_outer_feeds(
    hass: FakeHass,
    cfg: Mapping[str, Any],
    climate: str,
    price_shape: str,
    *,
    now: datetime = NOW,
    feed_solar: bool = False,
    price_factor: float = 1.0,
) -> tuple[_FakeHttpSession, np.ndarray, np.ndarray]:
    """Wire entity states, weather.get_forecasts, and HTTP session stubs at the outer boundary."""
    ot, _, _, so = (np.asarray(x, dtype=float) for x in weather(climate, datetime(2026, 1, 15)))
    px = np.asarray(prices(price_shape, datetime(2026, 1, 15)), dtype=float) * price_factor
    local = dt_util.as_local(now)
    away_on = bool(cfg.get(C.CONF_AWAY_ENABLED, False) or cfg.get(C.CONF_AWAY_PRESENCE_ENTITY))
    for key, ids in _extract_entities(cfg).items():
        for e in ids:
            if key == C.CONF_PRICE_ENTITY:
                hass.states.set(e, FakeState(f"{_reads(px, local):.2f}", attributes=_price_entity_attrs(px, now)))
            elif key == C.CONF_WEATHER_ENTITY:
                hass.states.set(
                    e,
                    FakeState(
                        "cloudy",
                        attributes={
                            "temperature": _reads(ot, local),
                            "temperature_unit": "°C",
                            "wind_speed": 3.0,
                            "wind_speed_unit": "m/s",
                        },
                    ),
                )
            else:
                hass.states.set(
                    e,
                    FakeState(
                        _value(key, away_on=away_on) if "outdoor" not in key else f"{_reads(ot, local):.1f}",
                        unit=_unit(key),
                    ),
                )

    weather_entity = cfg.get(C.CONF_WEATHER_ENTITY)
    h0 = now.astimezone(timezone.utc).replace(minute=0, second=0, microsecond=0) - timedelta(hours=6)
    fc_rows = [
        {
            "datetime": at.isoformat(),
            "temperature": _reads(ot, at),
            "wind_speed": 3.0,
            "precipitation": 0.0,
            "humidity": 85.0,
            "solar_irradiance": _reads(so, at) if feed_solar else 0.0,
        }
        for at in (dt_util.as_local(h0 + timedelta(hours=i)) for i in range(60))
    ]

    async def _handle_get_forecasts(call: Any) -> dict[str, Any]:
        ent = call.data.get("entity_id")
        if weather_entity and ent == weather_entity:
            return {weather_entity: {"forecast": fc_rows}}
        return {}

    hass.services.async_register("weather", "get_forecasts", _handle_get_forecasts)
    tibber = _tibber_payload(px, now)
    om_fc, om_obs = _open_meteo_payloads(so, now, include_solar=feed_solar)
    session = _FakeHttpSession(tibber, om_fc, om_obs)
    return session, ot, px


def make_hass_and_coord(
    cfg: Mapping[str, Any],
    climate: str = "winter_cold",
    price_shape: str = "winter_typical",
    *,
    now: datetime = NOW,
    feed_solar: bool = False,
    seed_peaks: list[float] | None = None,
    price_factor: float = 1.0,
) -> tuple[FakeHass, cm.HeatPumpOptimizerCoordinator, _FakeHttpSession]:
    """A house on its first day: ``FakeHass`` + coordinator wired with outer-boundary feeds, and nothing stored.

    The double's disk outlives a house: without this the next one starts on what the last one learned and owes back.
    """
    for kept in (storage._DISK, storage._VERSIONS):
        kept.clear()
    dt_util.freeze(now)
    hass = FakeHass()
    session, _ot, _px = _install_outer_feeds(
        hass, cfg, climate, price_shape, now=now, feed_solar=feed_solar, price_factor=price_factor
    )
    entry = FakeEntry(data=dict(cfg))
    coord = entry.runtime_data = cm.HeatPumpOptimizerCoordinator(hass, entry)
    if seed_peaks:
        coord._peak_tracker.month = now.strftime("%Y-%m")
        coord._peak_tracker.peaks = list(seed_peaks)
        if hasattr(coord._peak_tracker, "peak_days"):
            coord._peak_tracker.peak_days = []
    return hass, coord, session


def _seed_peaks_for_house(day: str, house_size: str) -> list[float] | None:
    if day != "power_tariff":
        return None
    if house_size == "default":
        return [1.5, 1.5, 1.5]
    if house_size == "max":
        return [3.0, 3.0, 3.0]
    return None


def _seed_frequencies(coord: cm.HeatPumpOptimizerCoordinator, kw_per_hz: float, low: float, high: float) -> None:
    """The evidence a run-in pump has left: what it draws in each band of its frequencies. Without it no frequency is asked for."""
    for hz in np.linspace(low, high, freq_control.FREQ_DECILES, endpoint=False) + (high - low) / (2 * freq_control.FREQ_DECILES):
        for _ in range(freq_control.FREQ_MIN_SAMPLES):
            coord._learned.freq_map.observe(float(hz), kw_per_hz * float(hz), low, high)


#: Settings a solve must hold as they are stored: its field -> what the setting and its default are called in ``const``. Written
#: here and not read off the product's own tables: a setting its reader drops would be dropped on both sides.
PLAIN_COMFORT = {
    "target_temp": "TARGET_TEMP", "min_temp": "MIN_TEMP", "max_temp": "MAX_TEMP", "night_min_offset": "NIGHT_MIN_OFFSET",
    "comfort_temp_day": "COMFORT_TEMP_DAY", "comfort_temp_night": "COMFORT_TEMP_NIGHT",
    "day_start_hour": "DAY_START_HOUR", "day_end_hour": "DAY_END_HOUR",
    "comfort_temp_day_weekend": "COMFORT_TEMP_DAY_WEEKEND", "comfort_temp_night_weekend": "COMFORT_TEMP_NIGHT_WEEKEND",
    "day_start_hour_weekend": "DAY_START_HOUR_WEEKEND", "day_end_hour_weekend": "DAY_END_HOUR_WEEKEND",
    "price_weight": "PRICE_WEIGHT", "price_risk_lambda": "PRICE_RISK_LAMBDA", "pv_export_price": "PV_EXPORT_PRICE",
    "comfort_weight": "COMFORT_WEIGHT", "cycling_cost": "CYCLING_COST",
}
PLAIN_PLANT = {
    "room_thermal_mass": "HOUSE_THERMAL_MASS", "slab_thermal_mass": "SLAB_THERMAL_MASS", "slab_heat_transfer": "SLAB_HEAT_TRANSFER",
    "heat_loss_coefficient": "HOUSE_HEAT_LOSS_COEFFICIENT", "upper_floor_heat_loss": "UPPER_FLOOR_HEAT_LOSS",
    "lower_floor_heat_loss": "LOWER_FLOOR_HEAT_LOSS", "lower_floor_thermal_mass": "LOWER_FLOOR_THERMAL_MASS",
    "inter_zone_transfer": "INTER_ZONE_TRANSFER", "buffer_tank_volume": "BUFFER_TANK_VOLUME", "buffer_max_temp": "BUFFER_MAX_TEMP",
    "window_area": "WINDOW_AREA", "max_electrical_power": "HEAT_PUMP_MAX_POWER", "min_electrical_power": "HEAT_PUMP_MIN_POWER",
    "cop_nominal": "HEAT_PUMP_COP_NOMINAL", "dhw_tank_volume": "DHW_TANK_VOLUME", "dhw_setpoint": "DHW_SETPOINT",
    "dhw_min_temp": "DHW_MIN_TEMP", "dhw_daily_consumption": "DHW_DAILY_CONSUMPTION", "dhw_idle_min_temp": "DHW_IDLE_MIN_TEMP",
    "dhw_schedule_enabled": "DHW_SCHEDULE_ENABLED", "comfort_ceiling": "MAX_TEMP",
}


def stored_figure(stored: Mapping[str, Any], name: str) -> Any:
    """The setting ``CONF_<name>`` as the house stores it, else the default it ships with."""
    return stored.get(getattr(C, f"CONF_{name}"), getattr(C, f"DEFAULT_{name}", None))


def stored_band(stored: Mapping[str, Any], at: datetime, away_c: float, group: Mapping[str, Any] | None = None) -> tuple[float, float, float]:
    """(lowest, target, highest) room temperature the settings ask for at ``at`` by the house's own clock, °C.

    ``away_c``: the temperature of an empty house, infinite in one that is lived in. ``group``: one stored zone group, whose own
    figures stand before the house's. A weekend figure that is not stored is the weekday's.
    """
    local = dt_util.as_local(at)

    def figure(name: str) -> float:
        own = stored_figure(stored, f"{name}_WEEKEND") if local.weekday() >= 5 else None
        return float(stored_figure(stored, name) if own is None else own)

    is_day = figure("DAY_START_HOUR") <= local.hour + local.minute / 60.0 < figure("DAY_END_HOUR")
    low, high = float(stored_figure(stored, "MIN_TEMP")), float(stored_figure(stored, "MAX_TEMP"))
    target = figure("COMFORT_TEMP_DAY" if is_day else "COMFORT_TEMP_NIGHT")
    if group is not None:
        low, high = (kept if (own := group.get(key)) is None else float(own) for key, kept in (("comfort_min_c", low), ("comfort_max_c", high)))
        if (own := group.get("comfort_day_c" if is_day else "comfort_night_c")) is not None:
            target = min(max(float(own), low), high)
    return min(low, away_c) - (0.0 if is_day else float(stored_figure(stored, "NIGHT_MIN_OFFSET"))), min(target, away_c), high


def away_temperature(stored: Mapping[str, Any], hass: FakeHass) -> float:
    """What the rooms of an empty house are kept at, °C; infinite while somebody is home."""
    state = hass.states.get(ent) if (ent := stored.get(C.CONF_AWAY_PRESENCE_ENTITY)) else None
    return float(stored_figure(stored, "AWAY_TEMPERATURE")) if state is not None and state.state == "not_home" else float("inf")


def band_faults(stored: Mapping[str, Any], away_c: float, times: list[datetime], bands: tuple[Any, ...]) -> list[str]:
    """Where the comfort band a solve held, ``(target, lowest, highest)`` for each step, is not the one the settings ask for then.

    A guard may hold a room warmer than its stored minimum, never colder.
    """
    target, low, high = (np.atleast_2d(np.asarray(track, dtype=float)) for track in bands[:3])
    groups = list(stored.get(C.CONF_ZONE_GROUPS) or ()) if len(target) > 1 else [None]
    wrong: Counter[str] = Counter()
    first: dict[str, str] = {}
    for row, group in enumerate(groups):
        for step, at in enumerate(times):
            want_low, want, want_high = stored_band(stored, at, away_c, group)
            got_low, got, got_high = float(low[row, step]), float(target[row, step]), float(high[row, step])
            for name, fine, has, asked in (
                ("lowest", got_low >= want_low - 1e-6, got_low, want_low), ("target", abs(got - want) < 1e-6, got, want),
                ("highest", abs(got_high - want_high) < 1e-6, got_high, want_high)):
                if not fine:
                    text = f"comfort band: {name} {has:g} °C where the settings ask for {asked:g}"
                    wrong[text] += 1
                    first.setdefault(text, f"{dt_util.as_local(at):%a %H:%M}")
    return [f"{text} ({count} steps from {first[text]} by the house's clock)" for text, count in sorted(wrong.items())]


def asked_windows(stored: Mapping[str, Any], at: datetime) -> bool:
    """Whether hot water is asked for at ``at``, by the house's own clock and its stored windows."""
    windows = str(stored_figure(stored, "DHW_WINDOWS") or "")
    return bool(not stored_figure(stored, "DHW_SCHEDULE_ENABLED") or not windows or house_devices.inside(at, windows))


def hot_water_hours(stored: Mapping[str, Any], needed: Any, times: list[datetime]) -> list[str]:
    """The steps of a plan in a stored hot-water window for which its solve asked less of the tank than the lowest hot water."""
    lowest = float(stored_figure(stored, "DHW_MIN_TEMP"))
    cold = [k for k, at in enumerate(times[: len(needed)]) if asked_windows(stored, at) and needed[k] < lowest - 1e-6]
    return [] if not cold else [f"hot water: {len(cold)} steps of its windows are planned without {lowest:g} °C, the first "
                                f"{dt_util.as_local(times[cold[0]]):%a %H:%M} by the house's clock"]


def stored_fee(stored: Mapping[str, Any], at: datetime, entity_value: float | None = None) -> float:
    """The grid fee at ``at`` by the house's own clock and its stored settings, for each kWh.

    Rules are read as the houses here store them, ``06:00-10:00 = 1.5, 16:00-20:00 = 1.5``; any other form raises.
    """
    mode, fixed = stored_figure(stored, "GRID_FEE_MODE"), float(stored_figure(stored, "GRID_FEE_FIXED"))
    if mode == grid_fee.MODE_NONE:
        return 0.0
    if mode == grid_fee.MODE_ENTITY:
        return fixed + float(entity_value or 0.0)
    rules = [rule.split("=") for rule in str(stored_figure(stored, "GRID_FEE_RULES")).split(",")]
    return fixed + sum(float(fee) for window, fee in rules if house_devices.inside(at, window))


def wrong_prices(planned: Any, known: Any, spot: Any, fees: Any, times: list[datetime]) -> list[str]:
    """The steps a plan prices otherwise than the day's prices and the stored fee give for them, by the house's own clock."""
    wrong = [k for k in range(min(len(planned), len(times))) if known[k] and abs(planned[k] - spot[k] - fees[k]) > 0.011]
    return [] if not wrong else [
        f"price: {len(wrong)} steps, the first {dt_util.as_local(times[wrong[0]]):%a %H:%M} by the house's clock at {planned[wrong[0]]:.2f} "
        f"where the day's price and fee are {spot[wrong[0]] + fees[wrong[0]]:.2f}"]


#: The end of a plan that is not looked at for cold rooms, hours: the pump rests there, and a new plan comes long before.
PLAN_END_H = 1.0
#: How far a room may be under its stored minimum while the pump has power left, °C. Over the hand-made houses a plan goes 0.4
#: under at most, on the way back from a morning at silent power.
UNDER_FLOOR_K = 0.5
#: A cold room is nobody's fault where the pump gave all it may in the last two hours or in the last six; what part of it is all.
LAGS_H, FLAT_OUT = (2.0, 6.0), 0.8


def cold_rooms(
    rooms: Mapping[str, Any], lows: Mapping[str, Any], drawn: Any, allowed: Any, times: list[datetime], *, slack: float = UNDER_FLOOR_K,
) -> list[str]:
    """The rooms that are colder than the settings allow although the pump could have done more.

    ``rooms``: the temperature at the end of each step, ``lows``: the stored minimum in it, by room. ``drawn`` and ``allowed``: the
    pump's kW in each step and the most it may draw.
    """
    spans = [max(1, round(hours * 3600.0 / (times[1] - times[0]).total_seconds())) for hours in LAGS_H]
    faults = []

    def flat_out(k: int) -> bool:
        return any(np.sum(drawn[max(0, k + 1 - span):k + 1]) >= FLAT_OUT * np.sum(allowed[max(0, k + 1 - span):k + 1]) for span in spans)

    for room, track in rooms.items():
        short = np.asarray(lows[room], dtype=float) - np.asarray(track, dtype=float)
        left = [k for k in np.flatnonzero(short > slack) if not flat_out(k)]
        if left:
            k = max(left, key=lambda step: short[step])
            faults.append(f"{room} {track[k]:.1f} °C at {dt_util.as_local(times[k]):%a %H:%M} where the settings allow {lows[room][k]:g}, "
                          f"with the pump at {drawn[k]:.1f} of {allowed[k]:.1f} kW ({len(left)} steps)")
    return faults


def _group_band(zone: Any, low: float, high: float, away_c: float) -> dict[str, float]:
    """What a zone group's own stored figures put in its solve: its minimum, and its day and night figure inside its limits."""
    low, high = low if zone.min_c is None else zone.min_c, high if zone.max_c is None else zone.max_c
    figures = {"min_temp": zone.min_c, "comfort_temp_day": zone.day_c, "comfort_temp_night": zone.night_c}
    return {name: min(float(np.clip(own, low, high)), away_c) for name, own in figures.items() if own is not None}


def _solved_field(config: Any, name: str, want: Any) -> Any:
    """A solve's ``name`` to hold against ``want``; of the zone groups' bands only the figures the groups store."""
    got = getattr(config, name, None)
    if name != "zone_bands" or len(got) != len(want):
        return got
    return tuple({figure: band.get(figure) for figure in own} for band, own in zip(got, want))


def _expected_from_stored(
    stored: Mapping[str, Any],
    hass: FakeHass,
    n_steps: int,
    start_time: datetime,
    *,
    seed_peaks: list[float] | None = None,
) -> tuple[dict[str, Any], dict[str, Any], np.ndarray | None]:
    """Derive expected OptimizationConfig, ThermalParameters, and power_caps_extra from stored + HA state."""
    ec = ec_mod.EntryConfig.from_mapping(stored)
    want_oc = OptimizationConfig.from_mapping(stored)
    want_tp = TM.ThermalParameters.from_config(stored)
    want_oc = replace(want_oc, **{field: stored_figure(stored, name) for field, name in PLAIN_COMFORT.items()})

    away_ent = ec.away_presence_entity
    away_state_obj = hass.states.get(away_ent) if away_ent else None
    away_active = bool(
        away_ent
        and away_state_obj is not None
        and away_state_obj.state == "not_home"
    )
    c_day = want_oc.comfort_temp_day
    c_night = want_oc.comfort_temp_night
    t_temp = want_oc.target_temp
    t_min = want_oc.min_temp
    t_max = want_oc.max_temp
    dhw_min = want_tp.dhw_min_temp
    dhw_cons = want_tp.dhw_daily_consumption
    if away_active:
        away_t = float(stored.get(C.CONF_AWAY_TEMPERATURE, C.DEFAULT_AWAY_TEMPERATURE))
        c_day = min(c_day, away_t)
        c_night = min(c_night, away_t)
        t_temp = min(t_temp, away_t)
        t_min = min(t_min, away_t)
        dhw_min = min(dhw_min, away_mod.DEFAULT_AWAY_DHW_MIN_TEMP)
        dhw_cons = 0.0

    # Fresh month returns threshold = float("inf") unconditionally, whether
    # peak_tariff_enabled is True or False (coordinator.py:5399, tariff.py:409-410).
    tariff = CapacityTariff(
        enabled=bool(stored_figure(stored, "PEAK_TARIFF_ENABLED")),
        price_per_kw=float(stored_figure(stored, "PEAK_TARIFF_PRICE")),
        peaks_averaged=int(stored_figure(stored, "PEAK_TARIFF_COUNT")),
        window_minutes=int(stored_figure(stored, "PEAK_TARIFF_WINDOW")),
        months=peak_tariff_months(stored_figure(stored, "PEAK_TARIFF_MONTHS")),
        peak_hours=peak_tariff_hours(stored_figure(stored, "PEAK_TARIFF_HOURS")),
        weekdays_only=bool(stored_figure(stored, "PEAK_TARIFF_WEEKDAYS_ONLY")),
        distinct_days=bool(stored_figure(stored, "PEAK_TARIFF_DISTINCT_DAYS")),
        offpeak_factor=float(stored_figure(stored, "PEAK_TARIFF_OFFPEAK_FACTOR")),
    )
    exp_peak_price = tariff.marginal_price_per_kw
    if seed_peaks:
        n_avg = max(1, tariff.peaks_averaged)
        exp_peak_thresh = float(seed_peaks[min(n_avg, len(seed_peaks)) - 1])
    else:
        exp_peak_thresh = float("inf")

    pv_exp = want_oc.pv_export_price
    if ec.pv_export_price_entity:
        st_exp = hass.states.get(ec.pv_export_price_entity)
        if st_exp is not None:
            try:
                pv_exp = float(st_exp.state)
            except (TypeError, ValueError):
                pass

    hp_kw = 0.0
    if ec.heat_pump_power_entity and (st_hp := hass.states.get(ec.heat_pump_power_entity)) is not None:
        try:
            hp_kw = float(st_hp.state)
        except (TypeError, ValueError):
            hp_kw = 0.0
    house_kw = None
    if ec.house_power_entity and (st_h := hass.states.get(ec.house_power_entity)) is not None:
        try:
            house_kw = float(st_h.state)
        except (TypeError, ValueError):
            house_kw = None
    exp_baseline = (
        np.zeros(n_steps, dtype=float)
        if house_kw is None
        else np.full(n_steps, max(0.0, house_kw - hp_kw), dtype=float)
    )

    ds_fields = DutySwitchLearner().config_fields()
    skip_oc = set(SKIP_OC_RUNTIME)
    if ec.comfort_learning_enabled:
        skip_oc.add("comfort_weight")
    if ec.wear_autotune_enabled:
        skip_oc.add("cycling_cost")
    exp_oc = {
        f.name: getattr(want_oc, f.name)
        for f in fields(want_oc)
        if f.name not in skip_oc
    }
    exp_oc.update({
        "comfort_temp_day": c_day,
        "comfort_temp_night": c_night,
        "target_temp": t_temp,
        "min_temp": t_min,
        "max_temp": t_max,
        "zone_bands": tuple(
            _group_band(zone, t_min, t_max, away_t if away_active else float("inf")) for zone in want_oc.zones),
        "peak_price_per_kw": exp_peak_price,
        "peak_threshold_kw": exp_peak_thresh,
        "peak_window_minutes": tariff.window_minutes,
        "peak_count": tariff.peaks_averaged,
        "peak_distinct_days": tariff.distinct_days,
        "peak_months": tariff.months,
        "peak_hours": tariff.peak_hours,
        "peak_weekdays_only": tariff.weekdays_only,
        "peak_offpeak_factor": tariff.offpeak_factor,
        "pv_export_price": pv_exp,
        "baseline_load_kw": exp_baseline,
        "duty_switch_unlatched": ds_fields["duty_switch_unlatched"],
        "mode_leg_dhw_min_minutes": ec.mode_leg_dhw_min_minutes,
        "mode_leg_heat_min_minutes": ec.mode_leg_heat_min_minutes,
        "serves_duty_legs": want_oc.serves_duty_legs,
    })

    exp_tp = {
        f: getattr(want_tp, f)
        for f in want_tp.__dataclass_fields__
        if not f.startswith("_") and f not in RUNTIME_TP
    }
    exp_tp |= {field: stored_figure(stored, name) for field, name in PLAIN_PLANT.items()}
    exp_tp["dhw_min_temp"] = dhw_min
    exp_tp["dhw_daily_consumption"] = dhw_cons

    fuse_kw = ec.fuse_kw() if ec.fuse_guard_enabled else None
    fuse_caps = None if fuse_kw is None else np.clip(fuse_kw - exp_baseline, 0.0, None)
    quiet = quiet_windows.compose_with_silent(
        fuse_caps,
        stored,
        hass.states.get,
        start_time,
        n_steps,
        0.25,
        want_tp.max_electrical_power,
        optimizer_active=True,
    )
    return exp_oc, exp_tp, quiet.caps


def _values_equal(got: Any, want: Any) -> bool:
    if isinstance(got, np.ndarray) or isinstance(want, np.ndarray):
        if got is None or want is None:
            return got is want
        ga, wa = np.asarray(got, dtype=float), np.asarray(want, dtype=float)
        return ga.shape == wa.shape and bool(np.allclose(ga, wa, equal_nan=True, rtol=1e-9, atol=1e-9))
    if isinstance(got, float) and isinstance(want, float):
        if np.isinf(got) and np.isinf(want):
            return (got > 0) == (want > 0)
        if np.isnan(got) and np.isnan(want):
            return True
    if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (got, want)):
        return float(got) == float(want)
    return repr(got) == repr(want)


def check_copy_filter_self_test() -> dict[str, Any]:
    """Prove dict/unpack/items/values/iter do NOT credit untouched keys as read."""
    log: set[str] = set()
    cf = CopyFilter(log)
    real_gi = ec_mod.EntryConfig.__getitem__
    real_ks = ec_mod.EntryConfig.keys
    real_it = ec_mod.EntryConfig.__iter__
    real_itms = ec_mod.EntryConfig.items
    real_vals = ec_mod.EntryConfig.values

    def tr_ks(self):
        cf.on_keys(self, list(real_it(self)), sys._getframe(1).f_code)
        return real_ks(self)

    def tr_gi(self, k):
        cf.on_getitem(self, k, sys._getframe(1).f_code)
        return real_gi(self, k)

    def tr_itms(self):
        cf.in_view += 1
        try:
            return list(real_itms(self))
        finally:
            cf.in_view -= 1

    def tr_vals(self):
        cf.in_view += 1
        try:
            return list(real_vals(self))
        finally:
            cf.in_view -= 1

    ec_mod.EntryConfig.keys = tr_ks
    ec_mod.EntryConfig.__getitem__ = tr_gi
    ec_mod.EntryConfig.items = tr_itms
    ec_mod.EntryConfig.values = tr_vals
    try:
        ec = ec_mod.EntryConfig.from_mapping({"totally_unused_fake_key": 123, C.CONF_DHW_TANK_VOLUME: 200.0})
        _ = dict(ec)
        _ = {**ec}
        _ = list(ec.items())
        _ = list(ec.values())
        _ = list(iter(ec))
        cf.flush()
        after_copies = sorted(log)
        _ = ec[C.CONF_DHW_TANK_VOLUME]
        cf.flush()
        after_real_read = sorted(log)
    finally:
        ec_mod.EntryConfig.keys = real_ks
        ec_mod.EntryConfig.__getitem__ = real_gi
        ec_mod.EntryConfig.items = real_itms
        ec_mod.EntryConfig.values = real_vals
    raw_log: set[str] = set()
    raw_cf = CopyFilter(raw_log)
    raw = TrackedRaw({"unused_a": 1, "unused_b": 2, "used_c": 3}, raw_cf)
    _ = dict(raw)
    _ = {**raw}
    _ = list(raw.items())
    _ = list(raw.values())
    _ = list(iter(raw))
    raw_cf.flush()
    after_raw_copies = sorted(raw_log)
    _ = raw["used_c"]
    raw_cf.flush()
    after_raw_read = sorted(raw_log)
    ok = (
        (after_copies == [])
        and (after_real_read == [C.CONF_DHW_TANK_VOLUME])
        and (after_raw_copies == [])
        and (after_raw_read == ["used_c"])
    )
    return {
        "ok": ok,
        "after_copies": after_copies,
        "after_real_read": after_real_read,
        "after_raw_copies": after_raw_copies,
        "after_raw_read": after_raw_read,
    }


def _plan_of(answer: Any) -> Any:
    """The plan in what a solve sent back."""
    answer = getattr(answer, "result", answer)
    return answer[0] if isinstance(answer, tuple) else answer


def _is_published(plan: Any, published: Mapping[datetime, float]) -> bool:
    """Whether the ``published`` powers are this plan's. On a slow machine its first steps are the last plan's, whose turn they were."""
    same = [published[at] == float(kw) for at, kw in zip(plan.timestamps, plan.power_schedule) if at in published]
    return len(same) >= 0.8 * len(published) and sum(same) >= 0.9 * len(same) > 0


def _run_coordinator_cycles(
    cfg: Mapping[str, Any],
    climate: str,
    price_shape: str,
    states: Mapping[str, str] | None = None,
    *,
    n_cycles: int = 3,
    do_letgo: bool | str = True,
    track_reads: bool = True,
    feed_solar: bool = False,
    seed_peaks: list[float] | None = None,
    coord_fault: str | None = None,
    compute_realistic_metrics: bool = False,
    device_states: Mapping[str, Mapping[str, Any]] | None = None,
    follow: house_plant.FollowedDay | None = None,
    price_factor: float = 1.0,
    zone: str | None = None,
    start: str | None = None,
) -> dict[str, Any]:
    """Run ``n_cycles`` at 30 min through the real coordinator with outer-boundary feeds.

    Each entity it commands is a device that follows (``house_devices``), found as ``device_states`` has it. The
    integration's own ticks run every minute between the cycles, and each minute is judged against the plan.
    ``do_letgo``: switched Off, then unloaded; ``"unload"``: unloaded while it runs. ``follow``: the house that lives with
    what the devices ask, and whose sensors the next cycle reads. ``zone`` and ``start``: where the house stands and its own
    clock at the first cycle, else UTC and the hour of ``NOW``.
    """
    home = ZoneInfo(zone) if zone else ZONE
    began = (datetime.fromisoformat(start) if start else NOW).replace(tzinfo=home).astimezone(timezone.utc)
    unknown = sorted(set(cfg) - KNOWN)
    seen: list[tuple[str, float, Any, Any]] = []
    read_keys: set[str] = set()
    cf_tracker = CopyFilter(read_keys)

    real_rip = cm._run_in_process
    real_cm_sess = cm.async_get_clientsession
    real_om_sess = open_meteo.async_get_clientsession
    real_getaddr = ec_mod.EntryConfig.__getattribute__
    real_getitem = ec_mod.EntryConfig.__getitem__
    real_get = ec_mod.EntryConfig.get
    real_contains = ec_mod.EntryConfig.__contains__
    real_keys = ec_mod.EntryConfig.keys
    real_iter = ec_mod.EntryConfig.__iter__
    real_items = ec_mod.EntryConfig.items
    real_values = ec_mod.EntryConfig.values
    real_fm = ec_mod.EntryConfig.from_mapping.__func__

    real_solve_bands = away_mod.solve_bands
    real_compose = quiet_windows.compose_with_silent
    real_tariff_fields = solve_record.tariff_fields
    real_planner_fields = duty_switch.planner_fields
    real_pv_export = cm.HeatPumpOptimizerCoordinator._pv_export_price

    cm._run_in_process = lambda fn, args, cancelled=None: (
        t0 := time.process_time(),
        r := fn(*args),
        seen.append((getattr(fn, "__name__", "?"), time.process_time() - t0, args, r)),
        r,
    )[-1]

    tracking = {"on": track_reads}
    if track_reads:
        def tr_attr(self, name):
            if tracking["on"] and name in EC_FIELDS:
                read_keys.add(name)
            return real_getaddr(self, name)

        def tr_keys(self):
            if tracking["on"]:
                cf_tracker.on_keys(self, list(real_iter(self)), sys._getframe(1).f_code)
            return real_keys(self)

        def tr_getitem(self, key):
            suppressed = False
            if tracking["on"]:
                suppressed = cf_tracker.on_getitem(self, key, sys._getframe(1).f_code)
            if suppressed:
                cf_tracker.suppress_raw += 1
            try:
                return real_getitem(self, key)
            finally:
                if suppressed:
                    cf_tracker.suppress_raw -= 1

        def tr_get(self, key, default=None):
            if tracking["on"] and cf_tracker.in_view == 0 and isinstance(key, str):
                read_keys.add(key)
            return real_get(self, key, default)

        def tr_contains(self, key):
            if tracking["on"] and cf_tracker.in_view == 0 and isinstance(key, str):
                read_keys.add(key)
            return real_contains(self, key)

        def tr_items(self):
            if tracking["on"]:
                cf_tracker.in_view += 1
                cf_tracker.suppress_raw += 1
                try:
                    return list(real_items(self))
                finally:
                    cf_tracker.suppress_raw -= 1
                    cf_tracker.in_view -= 1
            return real_items(self)

        def tr_values(self):
            if tracking["on"]:
                cf_tracker.in_view += 1
                cf_tracker.suppress_raw += 1
                try:
                    return list(real_values(self))
                finally:
                    cf_tracker.suppress_raw -= 1
                    cf_tracker.in_view -= 1
            return real_values(self)

        def tr_fm(cls, merged):
            prev = tracking["on"]
            tracking["on"] = False
            try:
                return real_fm(cls, merged)
            finally:
                tracking["on"] = prev

        ec_mod.EntryConfig.__getattribute__ = tr_attr
        ec_mod.EntryConfig.__getitem__ = tr_getitem
        ec_mod.EntryConfig.get = tr_get
        ec_mod.EntryConfig.__contains__ = tr_contains
        ec_mod.EntryConfig.keys = tr_keys
        ec_mod.EntryConfig.items = tr_items
        ec_mod.EntryConfig.values = tr_values
        ec_mod.EntryConfig.from_mapping = classmethod(tr_fm)

    held_bands: dict[int, tuple[list[datetime], tuple[Any, ...]]] = {}
    solvers: list[HeatPumpOptimizer] = []  # kept, so that no later one takes an earlier one's id
    real_bounds = HeatPumpOptimizer._build_comfort_bounds

    def _bounds(self, step_hours, n_steps, margins, floors, step_times=None, *args, **kwargs):
        built = real_bounds(self, step_hours, n_steps, margins, floors, step_times, *args, **kwargs)
        if step_times is not None and len(step_times) >= n_steps:
            held_bands.setdefault(id(self), (list(step_times[:n_steps]), built))
            solvers.append(self)
        return built

    HeatPumpOptimizer._build_comfort_bounds = _bounds
    real_opt_init = None
    if coord_fault == "drop_away_day":
        away_mod.solve_bands = lambda oc, tp, st=None, wb=(): real_solve_bands(oc, tp, None, wb)
    elif coord_fault == "drop_quiet_silent_cap":
        quiet_windows.compose_with_silent = lambda *a, **kw: quiet_windows.QuietCompose(None, None, None, False, None)
    elif coord_fault == "drop_peak_tariff":
        solve_record.tariff_fields = lambda tariff, thresh, today=None: {
            **real_tariff_fields(tariff, thresh, today),
            "peak_price_per_kw": 0.0,
            "peak_threshold_kw": 0.0,
        }
    elif coord_fault == "drop_pv_export_price":
        cm.HeatPumpOptimizerCoordinator._pv_export_price = lambda self: 0.0
    elif coord_fault == "drop_mode_leg_heat_min":
        duty_switch.planner_fields = lambda coord, c: {
            **real_planner_fields(coord, c),
            "mode_leg_heat_min_minutes": 0.0,
        }
    elif coord_fault == "drop_price_risk_lambda":
        real_opt_init = HeatPumpOptimizer.__init__

        def _drop_lambda(self, model, oc):
            return real_opt_init(self, model, replace(oc, price_risk_lambda=9.99))

        HeatPumpOptimizer.__init__ = _drop_lambda

    marks: list[tuple[float, int, int]] = []
    letgo_s = 0.0
    letgo_calls = 0
    spans: list[tuple[int, int]] = []  # the solves of each cycle, in ``seen``
    published: dict[datetime, float] = {}  # the rooms' power in each step of the last plan, as it stood before the house was let go
    ec_diff: list[str] = []
    asked: set[str] = set()
    d = None
    hass = None
    coord = None
    session = None
    judge: house_devices.Judge | None = None
    try:
        dt_util.DEFAULT_TIME_ZONE = home
        hass, coord, session = make_hass_and_coord(
            cfg, climate, price_shape, now=began, feed_solar=feed_solar, seed_peaks=seed_peaks, price_factor=price_factor
        )
        cm.async_get_clientsession = lambda _hass, verify_ssl=True: session
        open_meteo.async_get_clientsession = lambda _hass, verify_ssl=True: session
        if states:
            for key, val in states.items():
                ent = cfg.get(key)
                if ent and isinstance(ent, str):
                    hass.states.set(ent, FakeState(val, unit="°C"))
        for ent, stands in (device_states or {}).items():
            hass.states.set(ent, FakeState(
                stands["state"], unit=stands.get("unit"), attributes=stands.get("attributes"), last_updated=began - timedelta(hours=1)))
        devices, clock = house_devices.Devices(hass), house_devices.Clock(hass)
        judge = house_devices.Judge(cfg, devices, device_states)
        for ent, stands in (device_states or {}).items():
            if per_hz := stands.get("kw_per_hz"):
                _seed_frequencies(coord, float(per_hz), *(float(stands["attributes"][end]) for end in ("min", "max")))
        orig_gs = hass.states.get
        hass.states.get = lambda e: (asked.add(e), orig_gs(e))[1]
        tracking["on"] = False
        eff_raw = dict(coord.effective_config.raw)
        tracking["on"] = track_reads
        ec_diff = sorted(
            k for k in set(cfg) | set(eff_raw)
            if k in KNOWN and repr(eff_raw.get(k, "<MISSING>")) != repr(cfg.get(k, "<MISSING>"))
        )
        if track_reads:
            object.__setattr__(coord.effective_config, "raw", TrackedRaw(eff_raw, cf_tracker))

        async def _minutes(begin: datetime, count: int, *, judged: bool) -> None:
            for m in range(count):
                dt_util.freeze(begin + house_devices.MINUTE * m)
                await clock.tick()
                if judged:
                    judge.minute()
                if judged and follow is not None:
                    follow.minute(dt_util.now(), judge.drawn)
                    for key, reads in follow.readings().items():
                        if isinstance(ent := cfg.get(key), str):
                            hass.states.set(ent, FakeState(reads, unit="°C"))
                    for key in (C.CONF_POWER_ENTITY, C.CONF_HOUSE_POWER_ENTITY):  # the pump is all the house draws
                        if isinstance(ent := cfg.get(key), str):
                            hass.states.set(ent, FakeState(f"{sum(judge.drawn):.3f}", unit="kW"))

        async def _go() -> None:
            nonlocal d, letgo_s, letgo_calls
            await asyncio.gather(*getattr(hass, "_tasks", []))
            for k in range(n_cycles):
                begin = began + timedelta(minutes=30 * k)
                dt_util.freeze(begin)
                n_s = len(seen)
                m_c = len(devices.writes)
                t = time.process_time()
                d = await coord._async_update_data()
                await clock.settle()
                judge.plan(d)
                spans.append((n_s, len(seen)))
                shown = d.get("horizon") or {}
                published.clear()
                published.update(zip((datetime.fromisoformat(str(t)) for t in shown.get("t") or ()), shown.get("space_power") or ()))
                await _minutes(begin, 30, judged=True)
                marks.append((
                    round(time.process_time() - t, 3),
                    len(seen) - n_s,
                    len(devices.writes) - m_c,
                ))
            if do_letgo:
                t_lg = time.process_time()
                m_lg = len(devices.writes)
                end = began + timedelta(minutes=30 * n_cycles)
                dt_util.freeze(end)
                if do_letgo != "unload":
                    await coord.async_set_mode(C.MODE_OFF, refresh=False)
                    await coord._async_update_data()
                await coord.async_shutdown(
                    lambda: off_restore.async_unload(hass, coord.entry, coord.effective_config, final=True)
                )
                await _process_on_unload(coord.entry)
                await clock.settle()
                judge.released()
                letgo_s = round(time.process_time() - t_lg, 3)
                letgo_calls = len(devices.writes) - m_lg
                await _minutes(end, 5, judged=False)
                judge.silent_after(m_lg + letgo_calls)

        with clock.armed():
            asyncio.run(_go())
        if track_reads:
            cf_tracker.flush()
    finally:
        cm._run_in_process = real_rip
        cm.async_get_clientsession = real_cm_sess
        open_meteo.async_get_clientsession = real_om_sess
        ec_mod.EntryConfig.__getattribute__ = real_getaddr
        ec_mod.EntryConfig.__getitem__ = real_getitem
        ec_mod.EntryConfig.get = real_get
        ec_mod.EntryConfig.__contains__ = real_contains
        ec_mod.EntryConfig.keys = real_keys
        ec_mod.EntryConfig.items = real_items
        ec_mod.EntryConfig.values = real_values
        ec_mod.EntryConfig.from_mapping = classmethod(real_fm)
        away_mod.solve_bands = real_solve_bands
        quiet_windows.compose_with_silent = real_compose
        solve_record.tariff_fields = real_tariff_fields
        duty_switch.planner_fields = real_planner_fields
        cm.HeatPumpOptimizerCoordinator._pv_export_price = real_pv_export
        HeatPumpOptimizer._build_comfort_bounds = real_bounds
        if real_opt_init is not None:
            HeatPumpOptimizer.__init__ = real_opt_init
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = ZONE

    solves = [s for s in seen if s[0] == "optimize_in_process"]
    kwh = dhw_kwh = plan_sig = None
    finite = None
    over_max = None
    over_cap = None
    max_tot = None
    saturated = False
    plan_faults: list[str] = []
    solved = None
    status = d.get("optimization_status") if isinstance(d, dict) else None
    tp_diff: list[str] = []
    oc_diff: list[str] = []
    cap_diff = False
    pv_surplus_kwh = None
    if coord is not None:
        pv_s = getattr(coord, "_pv_surplus", None)
        if pv_s:
            pv_surplus_kwh = round(float(np.nansum(pv_s[1])) / 4.0, 4)

    if follow is not None and solves:
        follow.solved = solves[0][2][0], solves[0][2][1], getattr(solves[0][3], "result", solves[0][3])
    owner_score: dict[str, Any] | None = None
    plant_check: dict[str, Any] | None = None
    if solves and hass is not None:
        # A cycle may end on a what-if solve (the price tiles): the plan is its first solve whose powers were published. An idle
        # what-if has the same powers.
        made = [(solve, answer) for begin, end in reversed(spans) for solve in seen[begin:end]
                if solve[0] == "optimize_in_process" and _is_published(answer := _plan_of(solve[3]), published)]
        solved_kwh = [(solve[0], round(float(np.sum(_plan_of(solve[3]).power_schedule)) / 4.0, 1)) for solve in solves] if not made else []
        planned, r = made[0] if made else (solves[-1], _plan_of(solves[-1][3]))
        pw = np.asarray(r.power_schedule, dtype=float)
        dhw_raw = getattr(r, "dhw_power_schedule", None)
        dq = np.asarray(dhw_raw, dtype=float) if dhw_raw is not None and len(dhw_raw) else np.zeros_like(pw)
        finite = bool(np.all(np.isfinite(pw)) and np.all(np.isfinite(dq)))
        kwh = round(float(np.nansum(pw)) / 4.0, 4)
        dhw_kwh = round(float(np.nansum(dq)) / 4.0, 4)
        plan = [np.round(np.asarray(track, dtype=float), 2).tolist() for track in (pw, dq, r.room_temp_trajectory)]
        plan_sig = hashlib.sha256(json.dumps(plan).encode()).hexdigest()[:16]
        p_max = float(cfg.get(C.CONF_HEAT_PUMP_MAX_POWER, C.DEFAULT_HEAT_PUMP_MAX_POWER))
        tot = pw + dq
        max_tot = round(float(np.nanmax(tot)), 4)
        over_max = round(float(np.nanmax(tot) - p_max), 4)
        saturated = bool(np.nanmean(tot) >= 0.95 * p_max)
        last_opt, last_inputs = planned[2][0], planned[2][1]
        last_caps = last_inputs.limits.power_caps_extra
        if last_caps is not None:
            caps_arr = np.asarray(last_caps, dtype=float)
            mask = np.isfinite(caps_arr) & (np.arange(len(tot)) < len(caps_arr))
            if np.any(mask):
                over_cap = round(float(np.nanmax(tot[mask] - caps_arr[: len(tot)][mask])), 4)

        opt, inputs = solves[0][2][0], solves[0][2][1]
        exp_oc, exp_tp, exp_caps = _expected_from_stored(
            cfg, hass, len(inputs.forecast.prices), inputs.start_time, seed_peaks=seed_peaks
        )
        tp_diff = sorted(f for f, want in exp_tp.items() if not _values_equal(getattr(opt.model.params, f, None), want))
        oc_diff = sorted(f for f, want in exp_oc.items() if not _values_equal(_solved_field(opt.config, f, want), want))
        cap_diff = not _values_equal(inputs.limits.power_caps_extra, exp_caps)
        solved = last_opt, last_inputs, r
        # The double has no clock outside a house; what follows reads the house's own.
        dt_util.DEFAULT_TIME_ZONE = home
        try:
            plan_faults = ([] if made else [f"published plan: its {sum(published.values()) / 4.0:.1f} kWh are no solve's of these cycles, {solved_kwh}"]) + _plan_faults(cfg, hass, last_opt, last_inputs, r, held_bands, price_shape, price_factor)
        finally:
            dt_util.DEFAULT_TIME_ZONE = ZONE

        if compute_realistic_metrics:
            raw_px = np.asarray(prices(price_shape, datetime(2026, 1, 15)), dtype=float)
            fee_ent = cfg.get(C.CONF_GRID_FEE_ENTITY)
            fee_val = None
            if fee_ent and (st_fee := hass.states.get(fee_ent)) is not None:
                try:
                    fee_val = float(st_fee.state)
                except (TypeError, ValueError):
                    fee_val = None
            pv_arr = getattr(coord, "_pv_surplus", None) if coord is not None else None
            owner_score = compute_owner_one_number(
                cfg,
                last_opt,
                last_inputs,
                r,
                raw_px,
                coord_pv_surplus=(pv_arr[1] if pv_arr else None),
                fee_entity_value=fee_val,
            )
            away_ent = cfg.get(C.CONF_AWAY_PRESENCE_ENTITY)
            away_st = hass.states.get(away_ent) if away_ent else None
            away_active = bool(
                away_ent
                and away_st is not None
                and away_st.state == "not_home"
            )
            plant_check = check_plant_and_dhw_floor(
                cfg,
                last_opt.model.params,
                climate,
                r,
                opt=last_opt,
                away_active=away_active,
                initial_state=getattr(last_inputs, "state", None),
            )

    ents = _extract_entities(cfg)
    unread_ents = sorted(k for k, ids in ents.items() if any(e not in asked for e in ids))
    unread_stored = (
        sorted(k for k in cfg if k in KNOWN and k != "name" and k not in read_keys)
        if track_reads
        else []
    )
    #: A setting that did not reach the solve as it was stored. One that nothing read in these cycles proves nothing either way.
    lost = bool(unknown or ec_diff or tp_diff or oc_diff or cap_diff)
    out_d: dict[str, Any] = {
        "refused": lost or bool(unread_ents or unread_stored),
        "lost": lost,
        "unknown": unknown,
        "status": status,
        "cycles": marks,
        "letgo_s": letgo_s,
        "letgo_calls": letgo_calls,
        "solve_s": [round(s[1], 3) for s in solves],
        "kwh": kwh,
        "dhw_kwh": dhw_kwh,
        "max_tot": max_tot,
        "plan_sig": plan_sig,
        "finite": finite,
        "over_max": over_max,
        "over_cap": over_cap,
        "saturated": saturated,
        "pv_surplus_kwh": pv_surplus_kwh,
        "ec_diff": ec_diff,
        "tp_diff": tp_diff,
        "oc_diff": oc_diff,
        "cap_diff": cap_diff,
        "read_keys_count": len(read_keys) if track_reads else 0,
        "unread_stored_count": len(unread_stored),
        "unread_stored": unread_stored,
        "read_stored": sorted(k for k in cfg if k in read_keys),
        "unread_ents": unread_ents,
        "disqualified_levels": sorted(set(unread_ents) | set(unread_stored)),
        "http_post_calls": session.post_calls if session is not None else 0,
        "http_get_calls": len(session.get_urls) if session is not None else 0,
        "devices": judge.result() if judge is not None else {},
        "plan_faults": plan_faults,
    }
    if compute_realistic_metrics:
        out_d["solved"] = solved
        out_d["owner_one_number"] = owner_score
        out_d["plant_check"] = plant_check
    return out_d


def allowed_kw(cfg: Mapping[str, Any], times: list[datetime]) -> np.ndarray:
    """The most the pump may draw at each of ``times`` by the stored settings, kW: none in an off window, a part in a silent one."""
    most = float(stored_figure(cfg, "HEAT_PUMP_MAX_POWER"))
    silent, off = (str(stored_figure(cfg, name) or "") for name in ("QUIET_SILENT_WINDOWS", "QUIET_OFF_WINDOWS"))
    part = float(stored_figure(cfg, "SILENT_MODE_FRACTION"))
    return np.array([0.0 if off and house_devices.inside(at, off) else most * (part if silent and house_devices.inside(at, silent) else 1.0)
                     for at in times])


def _plan_faults(
    cfg: Mapping[str, Any], hass: FakeHass, opt: HeatPumpOptimizer, inputs: Any, result: Any,
    held_bands: Mapping[int, tuple[list[datetime], tuple[Any, ...]]], price_shape: str, price_factor: float,
) -> list[str]:
    """What a plan, and the band its solve held, show against the house's stored settings at the house's own hours."""
    away_c, times = away_temperature(cfg, hass), list(result.timestamps)
    faults = band_faults(cfg, away_c, *held_bands[id(opt)]) if id(opt) in held_bands else ["comfort band: no solve of this plan built one"]
    curve = np.asarray(prices(price_shape, datetime(2026, 1, 15)), dtype=float) * price_factor
    fee = hass.states.get(ent) if (ent := cfg.get(C.CONF_GRID_FEE_ENTITY)) else None
    faults += wrong_prices(
        result.prices, result.price_known or [True] * len(times), [_reads(curve, dt_util.as_local(at)) for at in times],
        [stored_fee(cfg, at, None if fee is None else float(fee.state)) for at in times], times)
    needed = getattr(result, "_dhw_requirement", None)
    if opt.model.params.dhw_enabled and away_c == float("inf"):
        faults += ["hot water: the plan carries no requirement"] if needed is None else hot_water_hours(cfg, needed, times)
    groups = {str(g["group_id"]): g for g in cfg.get(C.CONF_ZONE_GROUPS) or ()}
    floors = result.zone_trajectories(opt.model.params.two_zone_enabled)
    rooms = dict(result.zone_temps) or (
        {"the upper floor": floors[0], "the lower floor": floors[1]} if floors else {"the room": result.room_temp_trajectory})
    drawn = np.asarray(result.power_schedule, dtype=float)
    if len(hot := getattr(result, "dhw_power_schedule", None) or ()):
        drawn = drawn + np.asarray(hot, dtype=float)
    allowed = allowed_kw(cfg, times[: len(drawn)])
    if (caps := inputs.limits.power_caps_extra) is not None:
        allowed = np.minimum(allowed, np.resize(np.asarray(caps, dtype=float), len(drawn)))
    lows = {room: [stored_band(cfg, at, away_c, groups.get(room))[0] for at in times] for room in rooms}
    kept = len(times) - round(PLAN_END_H * 3600.0 / (times[1] - times[0]).total_seconds())
    faults += [f"cold in the plan: {cold}" for cold in cold_rooms(
        {room: track[1:kept + 1] for room, track in rooms.items()}, {room: low[:kept] for room, low in lows.items()},
        drawn[:kept], allowed[:kept], times[:kept])]
    return faults


def proof(
    stored: Mapping[str, Any],
    given: Mapping[str, Any],
    climate: str = "winter_cold",
    price_shape: str = "winter_typical",
    *,
    coord_fault: str | None = None,
    feed_solar: bool = False,
    seed_peaks: list[float] | None = None,
) -> dict[str, Any]:
    """Compare stored config against coordinator execution of ``given``."""
    res = _run_coordinator_cycles(
        given,
        climate,
        price_shape,
        n_cycles=3,
        do_letgo=False,
        track_reads=True,
        feed_solar=feed_solar,
        seed_peaks=seed_peaks,
        coord_fault=coord_fault,
    )
    if dict(stored) != dict(given):
        ec_diff = sorted(
            k for k in set(stored) | set(given)
            if k in KNOWN and repr(given.get(k, "<MISSING>")) != repr(stored.get(k, "<MISSING>"))
        )
        res["ec_diff"] = sorted(set(res["ec_diff"]) | set(ec_diff))
        res["unknown"] = sorted(set(stored) - KNOWN)
        res["refused"] = bool(
            res["unknown"] or res["ec_diff"] or res["tp_diff"] or res["oc_diff"]
            or res["cap_diff"] or res["unread_ents"] or res["unread_stored"]
        )
    return res



def classify_axis_b(
    cfg: Mapping[str, Any],
    p: TM.ThermalParameters,
    ec: ec_mod.EntryConfig,
    *,
    climate: str | None = None,
    day: str | None = None,
) -> tuple[str, ...]:
    """What a house has beside its kind (``profiles.house_kind``, axis A), as tags derived from resolved model/config."""
    tags: set[str] = {f"layout:{p.topology_layout}"}
    if not p.dhw_enabled:
        tags.add("dhw_none")
    elif p.one_store:
        tags.add("dhw_combi")
        if p.combi_potable_volume_l <= C.COMBI_LEGIONELLA_POTABLE_LIMIT_L:
            tags.add("dhw_exchanger")
    else:
        tags.add("dhw_tank")
        if ec.raw.get(C.CONF_DHW_EXCHANGER) in process_plant.DHW_EXCHANGERS:
            tags.add("dhw_exchanger")
    if p.wood_tank_configured:
        tags.add("wood_tank")
    if p.dhw_coil_active:
        tags.add("wood_coil")
    is_hybrid = bool(hybrid_source.configured(ec.raw) and hybrid_source.refusal(ec.raw) is None)
    if is_hybrid:
        tags.add("hybrid")
        if p.one_store:
            tags.add("combi_hybrid")
    if room_source.slot_active(ec, "a"):
        tags.add("room_source_a")
    if room_source.slot_active(ec, "b"):
        tags.add("room_source_b")
    if climate:
        tags.add(f"climate:{climate}")
    if day:
        tags.add(f"day:{day}")
    tags.add(f"grid_fee:{grid_fee.GridFeeSchedule.from_config(cfg).mode}")
    if ec.peak_tariff_enabled:
        tags.add("peak_tariff")
    if ec.pv_enabled:
        tags.add("pv")
    if ec.away_presence_entity or bool(ec.raw.get(C.CONF_AWAY_ENABLED, False)):
        tags.add("away")
    tags.add(f"pump_mod:{ec.raw.get(C.CONF_COMPRESSOR_MODULATION, C.DEFAULT_COMPRESSOR_MODULATION)}")
    tags.add(f"pump_duty:{ec.pump_duty_mode}")
    if p.two_zone_enabled:
        tags.add("two_zone")
    if ec.no_cooling_circuit:
        tags.add("cooling_ncc")
    return tuple(sorted(tags))


def classify_house(
    cfg: Mapping[str, Any],
    *,
    climate: str | None = None,
    day: str | None = None,
) -> dict[str, Any]:
    """Compute both mechanical taxonomy axes for ``cfg``."""
    ec = ec_mod.EntryConfig.from_mapping(cfg)
    p = TM.ThermalParameters.from_config(cfg)
    return {
        "axis_a": house_kind(p),
        "axis_b": list(classify_axis_b(cfg, p, ec, climate=climate, day=day)),
    }



def load_curated_fixtures(repo: Path = ROOT) -> dict[str, Any]:
    """Load static curated synthetic fixtures from ``dev/audit/config/setup_curated.json``."""
    path = repo / CURATED_REL
    data = json.loads(path.read_text())
    if not isinstance(data.get("houses"), list) or not isinstance(data.get("refused"), list):
        raise ValueError(f"{CURATED_REL} must contain list keys 'houses' and 'refused'")
    data["houses"] = [with_devices(house, data["devices"]) for house in data["houses"]]
    return data


def with_devices(house: Mapping[str, Any], table: Mapping[str, Any]) -> dict[str, Any]:
    """``house`` with the settings of the devices it names and the states they are found in."""
    config, states = dict(house["config"]), {}
    for name in house["devices"]:
        config |= table[name]["config"]
        states |= table[name]["states"]
    return {**house, "config": config, "device_states": states}


def matrix_devices(cfg: Mapping[str, Any], table: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """The commanded entities of a generated house, each standing as the hand-made houses' device for that setting does."""
    states: dict[str, dict[str, Any]] = {}
    for device in table.values():
        (entity, stands), = device["states"].items()
        key = next(k for k, v in device["config"].items() if v == entity)
        if not isinstance(own := cfg.get(key), str) or any(
                k in DEVICE_KINDS and v != cfg.get(k, DEVICE_KINDS[k]) for k, v in device["config"].items()):
            continue
        attributes = dict(stands.get("attributes") or {})
        if own.startswith("number.") and "temperature" in attributes:  # a room set-point that is a plain number
            stands = {"state": str(attributes["temperature"]), "unit": "°C"}
            attributes = {"min": attributes["min_temp"], "max": attributes["max_temp"], "step": attributes["target_temp_step"]}
        states.setdefault(own, {**stands, "attributes": attributes})
    return states


def load_described_installs(repo: Path = ROOT) -> tuple[list[dict[str, Any]], str | None]:
    """Load ``bundles.json`` ``described`` installs, or return ``([], 'PENDING_PREREQ')``."""
    path = repo / BUNDLES_REL
    if not path.is_file():
        return [], "PENDING_PREREQ"
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return [], "PENDING_PREREQ"
    described = data.get("described")
    if not isinstance(described, list) or not described:
        return [], "PENDING_PREREQ"
    return described, None


def described_install_to_config(entry: Mapping[str, Any]) -> dict[str, Any]:
    """Convert one ``bundles.json`` ``described`` record into a synthetic config mapping."""
    install = str(entry.get("install", "described"))
    cfg: dict[str, Any] = {
        "name": f"Described {install}",
        C.CONF_PRICE_SOURCE: "tibber",
        C.CONF_TIBBER_TOKEN: "tok-described",
        C.CONF_WEATHER_ENTITY: "weather.described_home",
        C.CONF_INDOOR_TEMP_ENTITY: "sensor.described_indoor_temp",
        C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.described_outdoor_temp",
    }
    raw_cfg = entry.get("config")
    if isinstance(raw_cfg, Mapping):
        for k, v in raw_cfg.items():
            if v is True and k in ENTITY_KEYS:
                if k.endswith("_entities"):
                    cfg[k] = [f"sensor.described_{k}_1"]
                else:
                    cfg[k] = M._entity_id_for(f"CONF_{k.upper()}")
            else:
                cfg[k] = v
    return cfg



def compute_owner_one_number(
    cfg: Mapping[str, Any],
    opt: HeatPumpOptimizer,
    inputs: Any,
    result: Any,
    raw_px: np.ndarray,
    *,
    coord_pv_surplus: np.ndarray | None = None,
    fee_entity_value: float | None = None,
) -> dict[str, Any] | None:
    """Compute ``bill + comfort_terms - end_heat_value`` via production symbols."""
    pw = np.asarray(result.power_schedule, dtype=float)
    n_steps = len(pw)
    if n_steps == 0:
        return None
    dhw_raw = getattr(result, "dhw_power_schedule", None)
    dq = np.asarray(dhw_raw, dtype=float) if dhw_raw is not None and len(dhw_raw) else np.zeros(n_steps, dtype=float)
    tot = pw + dq
    timestamps = list(getattr(result, "timestamps", ()))
    if len(timestamps) < n_steps:
        return None
    step_min = int(opt.config.time_step_minutes)
    dt_h = step_min / 60.0

    spot = np.asarray(
        [float(raw_px[int(ts.hour * 4 + ts.minute // 15) % len(raw_px)]) for ts in timestamps[:n_steps]],
        dtype=float,
    )
    fees = np.asarray([stored_fee(cfg, ts, fee_entity_value) for ts in timestamps[:n_steps]], dtype=float)
    all_in = spot + fees

    pv_src = coord_pv_surplus if coord_pv_surplus is not None else getattr(result, "pv_surplus", None)
    if pv_src is not None and len(pv_src):
        pv_arr = np.asarray(pv_src, dtype=float)
        if len(pv_arr) < n_steps:
            pv_arr = np.pad(pv_arr, (0, n_steps - len(pv_arr)))
        else:
            pv_arr = pv_arr[:n_steps]
    else:
        pv_arr = np.zeros(n_steps, dtype=float)
    self_kw = np.minimum(tot, np.maximum(0.0, pv_arr))
    grid_kw = np.maximum(0.0, tot - self_kw)

    grid_energy_cost = float(np.sum(grid_kw * dt_h * all_in))
    grid_fee_share = float(np.sum(grid_kw * dt_h * fees))
    pv_opp_cost = float(np.sum(self_kw * dt_h * float(opt.config.pv_export_price)))

    baseline_load = np.asarray(opt.config.baseline_load_kw, dtype=float)
    if baseline_load.size < n_steps:
        baseline_load = np.zeros(n_steps, dtype=float)
    else:
        baseline_load = baseline_load[:n_steps]
    win_min = max(1, int(opt.config.peak_window_minutes))
    n_windows = max(1, int(np.ceil((n_steps * step_min) / win_min)))
    win_days = plan_window_days(n_windows, win_min, timestamps[0])
    bill_spec = PeakBilling(
        threshold_kw=float(opt.config.peak_threshold_kw),
        price_per_kw=float(opt.config.peak_price_per_kw),
        window_minutes=win_min,
        dt_hours=dt_h,
        peaks_averaged=max(1, int(opt.config.peak_count)),
        window_days=win_days,
        distinct_days=bool(opt.config.peak_distinct_days),
    )
    peak_sek = float(peak_cost(tot, baseline_load, bill_spec))
    raw_fuel = getattr(result, "fuel_cost", None)
    fuel_by_source = (
        {str(k): float(v) for k, v in raw_fuel.items() if v is not None}
        if isinstance(raw_fuel, Mapping)
        else {}
    )
    src_fuel_raw = getattr(result, "source_fuel_cost", None)
    if src_fuel_raw is not None:
        fuel_by_source[C.HYBRID_SOURCE] = float(src_fuel_raw)
    source_fuel_cost = float(fuel_by_source.get(C.HYBRID_SOURCE, 0.0))
    fuel_cost_total = float(sum(fuel_by_source.values()))
    bill = grid_energy_cost + pv_opp_cost + peak_sek + fuel_cost_total

    room_t = np.asarray(result.room_temp_trajectory, dtype=float)
    if len(room_t) < n_steps + 1:
        return None
    upper_raw = getattr(result, "upper_temp_trajectory", None) or result.room_temp_trajectory
    lower_raw = getattr(result, "lower_temp_trajectory", None) or result.room_temp_trajectory
    upper_t = np.asarray(upper_raw, dtype=float)[: n_steps + 1]
    lower_t = np.asarray(lower_raw, dtype=float)[: n_steps + 1]
    step_hours = np.asarray([ts.hour + ts.minute / 60.0 for ts in timestamps[:n_steps]], dtype=float)
    c_targets, t_mins, t_maxs, _ = opt._build_comfort_bounds(
        step_hours,
        n_steps,
        inputs.limits.min_temp_margins,
        inputs.limits.min_temp_floors,
        step_times=timestamps[:n_steps],
    )
    c_band = np.maximum(c_targets - t_mins, 1.0)
    comfort = (c_targets, t_mins, t_maxs, c_band)
    if groups := getattr(result, "zone_temps", None):
        c_pen, c_pull = opt._comfort_terms_batch(np.asarray([list(groups.values())], dtype=float)[..., : n_steps + 1], *comfort)
    else:
        c_pen, c_pull = comfort_rows(opt, room_t[: n_steps + 1][None, :], upper_t[None, :], lower_t[None, :], *comfort)
    comfort_terms = float(c_pen[0]) + float(c_pull[0])
    end_heat_value = -float(getattr(result, "deferred_energy_cost", 0.0))
    total = bill + comfort_terms - end_heat_value
    return {
        "total": round(total, 6),
        "bill": round(bill, 6),
        "grid_energy_cost": round(grid_energy_cost, 6),
        "grid_fee_share": round(grid_fee_share, 6),
        "pv_opp_cost": round(pv_opp_cost, 6),
        "peak_cost": round(peak_sek, 6),
        "source_fuel_cost": round(source_fuel_cost, 6),
        "fuel_cost": round(fuel_cost_total, 6),
        "fuel_cost_by_source": {k: round(v, 6) for k, v in sorted(fuel_by_source.items())},
        "comfort_penalty": round(float(c_pen[0]), 6),
        "comfort_pull": round(float(c_pull[0]), 6),
        "comfort_terms": round(comfort_terms, 6),
        "end_heat_value": round(end_heat_value, 6),
        "finite": bool(all(np.isfinite([total, bill, comfort_terms, end_heat_value, peak_sek, fuel_cost_total]))),
    }


def _align_house_to_state(
    s: house_plant.House,
    st: TM.ThermalState,
    tank0: float,
) -> None:
    """Align jittered ``house_plant.House`` starting temperatures to ``st``."""
    room_t = float(st.room_temperature)
    if s.two:
        up_t = float(st.upper_floor_temperature if st.upper_floor_temperature is not None else room_t)
        lo_t = float(st.lower_floor_temperature if st.lower_floor_temperature is not None else room_t)
        s.T = [up_t, lo_t]
    else:
        s.T = [room_t]
    if st.slab_temperature is not None:
        s.slab = float(st.slab_temperature)
    buf_t = float(st.buffer_tank_temperature if st.buffer_tank_temperature is not None else tank0)
    if s.combi:
        dhw_t = float(st.dhw_temperature if st.dhw_temperature is not None else buf_t)
        s.dhw = dhw_t
        s.S[0] = [dhw_t, buf_t]
    else:
        if st.dhw_temperature is not None:
            s.dhw = float(st.dhw_temperature)
        if s.store:
            s.S[0] = [buf_t, buf_t]
    if len(s.S) > 1 and st.wood_tank_temperature is not None:
        w_t = float(st.wood_tank_temperature)
        s.S[1] = [w_t, w_t]


def check_plant_and_dhw_floor(
    cfg: Mapping[str, Any],
    p: TM.ThermalParameters,
    climate: str,
    result: Any,
    *,
    opt: HeatPumpOptimizer | None = None,
    away_active: bool = False,
    initial_state: TM.ThermalState | None = None,
    seed: int = 1,
) -> dict[str, Any]:
    """Replay planned schedules through ``house_plant.House`` and inspect DHW/buffer limits."""
    ot, _, _, so = (np.asarray(x, dtype=float) for x in weather(climate, house_plant.DEFAULT_START_DATE))
    target = float(cfg.get(C.CONF_TARGET_TEMP, 21.0))
    if away_active:
        away_t = float(cfg.get(C.CONF_AWAY_TEMPERATURE, C.DEFAULT_AWAY_TEMPERATURE))
        target = min(target, away_t)
    tank0 = float(min(max(38.0, 21.0 + 0.8 * max(0.0, target - ot[0])), p.buffer_max_temp - 5.0))
    s = house_plant.House(cfg, p, seed, tank0)
    if away_active:
        s.draw = np.zeros_like(s.draw)
        s.wants = s.draw > 0
    if initial_state is not None:
        _align_house_to_state(s, initial_state, tank0)
    else:
        house_plant.settle(s, float(p.max_electrical_power), ot, so, target)

    s.missed = 0.0
    pw = np.asarray(result.power_schedule, dtype=float)
    n_steps = len(pw)
    dhw_raw = getattr(result, "dhw_power_schedule", None)
    if dhw_raw is not None and len(dhw_raw):
        dq = np.asarray(dhw_raw, dtype=float)[:n_steps]
        if len(dq) < n_steps:
            dq = np.pad(dq, (0, n_steps - len(dq)))
    else:
        dq = np.zeros(n_steps, dtype=float)
    src_raw = getattr(result, "source_kw_schedule", None)
    if src_raw is not None and len(src_raw):
        sq = np.asarray(src_raw, dtype=float)[:n_steps]
        if len(sq) < n_steps:
            sq = np.pad(sq, (0, n_steps - len(sq)))
    else:
        sq = np.zeros(n_steps, dtype=float)

    timestamps = list(getattr(result, "timestamps", ()))
    if opt is not None:
        default_step_min = max(1, int(round(float(opt.config.time_step_minutes))))
    elif len(timestamps) >= 2:
        default_step_min = max(1, int(round((timestamps[1] - timestamps[0]).total_seconds() / 60.0)))
    else:
        default_step_min = 15

    max_buf = max(x[0] for x in s.S)
    buf_traj = getattr(result, "buffer_temp_trajectory", None) or []
    for i in range(n_steps):
        # A replay never plans anew, so the room heat a milder house leaves would warm a combi store's taps from below.
        # The pump therefore holds the lower part at the temperature the plan asks for.
        heat_stop = max(buf_traj[i:i + 2]) if s.combi and i + 1 < len(buf_traj) else float("inf")
        ts = timestamps[i] if i < len(timestamps) else NOW + timedelta(minutes=default_step_min * i)
        if i + 1 < len(timestamps):
            step_min = max(1, int(round((timestamps[i + 1] - timestamps[i]).total_seconds() / 60.0)))
        else:
            step_min = default_step_min
        h = ts.hour + ts.minute / 60.0
        q_dhw = float(dq[i])
        extra = float(sq[i])
        for mn in range(step_min):
            q_el = float(pw[i]) if s.S[0][1] < heat_stop else 0.0
            cur_h = h + mn / 60.0
            o = float(ot[int(cur_h * 4) % len(ot)])
            sol = float(so[int(cur_h * 4) % len(so)])
            # Priced second source runs in series on the emitter flow (valve_store.single_valve_rates),
            # not poured directly into the buffer tank top node.
            if s.store and extra != 0.0:
                extra_kwh = extra * (1.0 / 60.0)
                if s.two:
                    s.T[0] += s.share * extra_kwh / s.c_air[0]
                    s.slab += (1.0 - s.share) * extra_kwh / s.c_slab
                else:
                    s.slab += extra_kwh / s.c_slab
                s.minute(q_el, q_dhw, 0.0, o, sol, cur_h, target)
            else:
                s.minute(q_el, q_dhw, extra, o, sol, cur_h, target)
        max_buf = max(max_buf, max(x[0] for x in s.S))

    plan_max_buf = float(np.nanmax(np.asarray(buf_traj[1:], dtype=float))) if len(buf_traj) > 1 else None
    dhw_traj = getattr(result, "dhw_temp_trajectory", None) or []
    dhw_floor_target = (
        min(float(p.dhw_min_temp), float(away_mod.DEFAULT_AWAY_DHW_MIN_TEMP))
        if away_active
        else float(p.dhw_min_temp)
    )
    dhw_req = getattr(result, "_dhw_requirement", None)
    dhw_req_max_gap: float | None = None
    dhw_floor_min: float | None = None
    if len(dhw_traj) > 1:
        planned_t = np.asarray(dhw_traj[1:], dtype=float)
        if dhw_req is not None and len(dhw_req):
            req_arr = np.asarray(dhw_req, dtype=float)
            steps = min(len(planned_t), len(req_arr))
            dem = req_arr[:steps] >= dhw_floor_target - 1e-6
            dhw_floor_min = float(np.nanmin(planned_t[:steps][dem])) if np.any(dem) else None
            gaps = dhw_planner.hot_water_gaps(req_arr, dhw_traj)
            dhw_req_max_gap = float(np.nanmax(gaps)) if gaps.size else 0.0
        else:
            dhw_floor_min = float(np.nanmin(planned_t))
    dhw_breach_cost = float(getattr(result, "dhw_breach_cost", 0.0) or 0.0)
    dhw_floor_violated = bool(
        p.dhw_enabled and not away_active and dhw_floor_min is not None
        and dhw_floor_min < dhw_floor_target - dhw_planner.SHORTFALL_K
    )
    return {
        "missed_hw_h": round(float(s.missed), 6),
        "plan_max_buf_c": round(plan_max_buf, 4) if plan_max_buf is not None else None,
        "plant_max_buf_c": round(float(max_buf), 4),
        "buffer_max_temp": float(p.buffer_max_temp),
        "dhw_floor_min_c": round(dhw_floor_min, 4) if dhw_floor_min is not None else None,
        "dhw_floor_target_c": round(dhw_floor_target, 4),
        "dhw_req_max_gap_k": round(dhw_req_max_gap, 4) if dhw_req_max_gap is not None else None,
        "dhw_breach_cost": round(dhw_breach_cost, 6),
        "dhw_floor_violated": dhw_floor_violated,
        "source_kw_sum": round(float(np.nansum(sq)), 4),
        "step_minutes": default_step_min,
        "aligned_start": initial_state is not None,
        "target_c": round(target, 4),
    }



def config_fingerprint(cfg: Mapping[str, Any]) -> str:
    """Stable SHA-256 fingerprint of ``cfg`` excluding display ``name``."""
    stripped = {k: v for k, v in cfg.items() if k != "name"}
    blob = json.dumps(stripped, sort_keys=True, separators=(",", ":"), default=repr)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def outcome_signature(out: Mapping[str, Any]) -> str:
    """Hash normalized outcome signature across energy, writes, status, and owner score."""
    cycles = out.get("cycles") or []
    write_counts = [int(c[2]) for c in cycles if isinstance(c, (list, tuple)) and len(c) >= 3]
    owner = out.get("owner_one_number")
    owner_total = round(float(owner["total"]), 4) if isinstance(owner, Mapping) and owner.get("total") is not None else None
    payload = {
        "kwh": out.get("kwh"),
        "dhw_kwh": out.get("dhw_kwh"),
        "max_tot": out.get("max_tot"),
        "plan": out.get("plan_sig"),
        "writes": write_counts,
        "status": out.get("status"),
        "owner_total": owner_total,
    }
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def detect_suspect_identical(records: list[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Flag outcome signatures shared by two or more distinct ``config_hash`` entries."""
    buckets: dict[str, dict[str, list[str]]] = {}
    for rec in records:
        if rec.get("tier") == REFUSED_TIER:
            continue
        cfg_hash = rec.get("config_hash")
        sig = rec.get("outcome_sig") or outcome_signature(rec)
        if not cfg_hash:
            continue
        label = str(rec.get("id", rec.get("i", "?")))
        buckets.setdefault(sig, {}).setdefault(str(cfg_hash), []).append(label)
    suspects: list[dict[str, Any]] = []
    for sig, by_cfg in sorted(buckets.items()):
        if len(by_cfg) >= 2:
            ids = sorted(lbl for labels in by_cfg.values() for lbl in labels)
            suspects.append({"sig": sig, "distinct_configs": len(by_cfg), "ids": ids})
    return suspects



def _ordinary_twin_cfg(cfg: Mapping[str, Any], day: str) -> dict[str, Any]:
    """Strip ONLY ``DAY_OWNED_KEYS[day]`` so curated twins are strictly unconfounded."""
    out = dict(cfg)
    for k in M.DAY_OWNED_KEYS.get(day, ()):
        out.pop(k, None)
    if day in ("grid_fee_rules", "grid_fee_entity"):
        out[C.CONF_GRID_FEE_MODE] = grid_fee.MODE_NONE
    return out


def run_refused_fixture(fixture: Mapping[str, Any]) -> dict[str, Any]:
    """Assert ``run_config_validators()`` matches ``expected_refusals()``; never runs coordinator."""
    cfg = dict(fixture["config"])
    p = TM.ThermalParameters.from_config(cfg)
    actual = asyncio.run(M.run_config_validators(cfg))
    want = M.expected_refusals(cfg, p)
    ok = bool(want) and actual == want
    return {
        "id": str(fixture.get("id", "refused")),
        "tier": REFUSED_TIER,
        "ok": ok,
        "actual": actual,
        "expected": want,
        "config_hash": config_fingerprint(cfg),
    }


def _realistic_failure_reasons(out: Mapping[str, Any]) -> list[str]:
    """Enforce Part 1 floor plus DHW floor, hard limits, active twin, and owner objective checks."""
    errs = _house_failure_reasons(out)
    tier = out.get("tier")
    if tier == REALISTIC_COMMON and out.get("config_exercised_only"):
        errs.append(f"common_has_learner_switch={out['config_exercised_only']}")
    if tier == REALISTIC_EDGE:
        sa = out.get("stress_axes") or []
        if not (1 <= len(sa) <= 2):
            errs.append(f"edge_stress_axes_count={len(sa)}")

    owner = out.get("owner_one_number")
    if not isinstance(owner, Mapping) or owner.get("finite") is not True:
        errs.append("owner_score_invalid")
    else:
        reconciled = owner["bill"] + owner["comfort_terms"] - owner["end_heat_value"]
        if abs(reconciled - owner["total"]) > 1e-4:
            errs.append(f"owner_score_unreconciled={owner['total']} vs {reconciled:.6f}")
        bill_keys = ("grid_energy_cost", "pv_opp_cost", "peak_cost", "fuel_cost")
        if all(k in owner for k in bill_keys):
            bill_reconciled = sum(float(owner[k]) for k in bill_keys)
            if abs(bill_reconciled - owner["bill"]) > 1e-4:
                errs.append(f"owner_bill_unreconciled={owner['bill']} vs {bill_reconciled:.6f}")

    pc = out.get("plant_check")
    if not isinstance(pc, Mapping):
        errs.append("plant_check_missing")
    else:
        if float(pc.get("missed_hw_h", 0.0)) > 1e-6:
            errs.append(f"missed_hot_water={pc['missed_hw_h']}")
        if pc.get("dhw_floor_violated"):
            errs.append(f"dhw_floor_violation={pc.get('dhw_floor_min_c')}<{pc.get('dhw_floor_target_c')}")
        plan_buf = pc.get("plan_max_buf_c")
        if plan_buf is not None and float(plan_buf) > float(pc.get("buffer_max_temp", 70.0)) + 1e-6:
            errs.append(f"buffer_over_max={plan_buf}>{pc['buffer_max_temp']}")

    if out.get("day", "ordinary") != "ordinary":
        twin = out.get("twin")
        if not isinstance(twin, Mapping):
            errs.append("twin_missing")
        elif not (twin.get("changed_kwh") or twin.get("changed_writes")):
            errs.append("twin_inactive")
        elif len(bills := twin.get("by_the_house") or ()) == 2 and bills[0] > bills[1] + DEARER:
            errs.append(f"{out['day']}: the plan that knows it costs {bills[0] - bills[1]:.1f} more than the plan made without it, by the house's bill")
    return errs


#: The special days whose setting tells the planner of money: by the house's own bill a plan that knows it is no dearer.
#: The seven hand-made houses come out 0.1 to 100 cheaper; a solve that stops elsewhere may cost ``DEARER``.
DEARER = 0.5
MONEY_DAYS = ("grid_fee_rules", "grid_fee_entity", "power_tariff", "own_solar")


def _by_the_house(cfg: Mapping[str, Any], day: str, price_shape: str, solved: Any, twin: Any) -> list[float] | None:
    """What the house's plan, and the one made without its special day's setting, cost by the house's own bill and bands."""
    if day not in MONEY_DAYS or solved is None or twin is None:
        return None
    (opt, inputs, own), (_opt, _inputs, other) = solved, twin
    px = np.asarray(prices(price_shape, datetime(2026, 1, 15)), dtype=float)
    fee = float(_value(str(C.CONF_GRID_FEE_ENTITY))) if cfg.get(C.CONF_GRID_FEE_ENTITY) else None
    surplus = np.asarray(getattr(own, "pv_surplus", None) or [0.0], dtype=float)
    scores = [compute_owner_one_number(cfg, opt, inputs, plan, px, coord_pv_surplus=surplus, fee_entity_value=fee) for plan in (own, other)]
    return [round(float(score["total"]), 3) for score in scores if score is not None]


def stands_in(entry: Mapping[str, Any]) -> dict[str, Any]:
    """The zone of a hand-made house and its own clock at the first cycle, where it names them."""
    return {key: entry[key] for key in ("zone", "start") if entry.get(key)}


def run_curated_house(
    entry: Mapping[str, Any],
    *,
    do_twin: bool = True,
) -> dict[str, Any]:
    """Execute one curated realistic house under the full ``realistic`` assertion contract."""
    hid = str(entry["id"])
    tier = str(entry["tier"])
    clim = str(entry["climate"])
    day = str(entry.get("day", "ordinary"))
    price_shape = str(entry["price_shape"])
    house_size = str(entry.get("house_size", "default"))
    cfg, where = dict(entry["config"]), stands_in(entry)
    form_errs = asyncio.run(M.run_config_validators(cfg))
    feed_solar = day == "own_solar"
    seed_peaks = _seed_peaks_for_house(day, house_size)
    p = TM.ThermalParameters.from_config(cfg)
    tax = classify_house(cfg, climate=clim, day=day)
    states, settle_src, settle_s = house_plant.settled_states(cfg, p, clim)
    res = _run_coordinator_cycles(
        cfg,
        clim,
        price_shape,
        states,
        n_cycles=3,
        do_letgo=True,
        track_reads=True,
        feed_solar=feed_solar,
        seed_peaks=seed_peaks,
        compute_realistic_metrics=True,
        device_states=entry.get("device_states"),
        **where,
    )
    solved = res.pop("solved")
    out: dict[str, Any] = {
        "id": hid,
        "tier": tier,
        "day": day,
        "climate": clim,
        "price_shape": price_shape,
        "house_size": house_size,
        "stress_axes": list(entry.get("stress_axes") or []),
        "axis_a": tax["axis_a"],
        "axis_b": tax["axis_b"],
        "config_hash": config_fingerprint(cfg),
        "p_max": float(cfg.get(C.CONF_HEAT_PUMP_MAX_POWER, C.DEFAULT_HEAT_PUMP_MAX_POWER)),
        "form_errors": form_errs,
        "settle_src": settle_src,
        "settle_s": round(settle_s, 4),
        "config_exercised_only": sorted(
            sw for sw in LEARNER_OR_TRIGGER_SWITCHES
            if cfg.get(getattr(C, sw), False)
        ),
        **res,
    }
    if do_twin and day != "ordinary":
        t_cfg = _ordinary_twin_cfg(cfg, day)
        diff_keys = {
            k for k in set(cfg) | set(t_cfg)
            if repr(cfg.get(k, "<MISSING>")) != repr(t_cfg.get(k, "<MISSING>"))
        }
        confound = sorted(diff_keys - M.DAY_OWNED_KEYS[day])
        t_p = TM.ThermalParameters.from_config(t_cfg)
        t_st, t_src, t_ss = house_plant.settled_states(t_cfg, t_p, clim)
        t_res = _run_coordinator_cycles(
            t_cfg,
            clim,
            price_shape,
            t_st,
            n_cycles=3,
            do_letgo="unload",
            track_reads=False,
            feed_solar=feed_solar,
            seed_peaks=seed_peaks,
            compute_realistic_metrics=True,
            device_states=entry.get("device_states"),
            **where,
        )
        twin_plan = t_res.pop("solved")
        out["twin"] = {
            "by_the_house": _by_the_house(cfg, day, price_shape, solved, twin_plan),
            "confound_keys": confound,
            "day_diff_keys": sorted(diff_keys),
            "settle_src": t_src,
            "settle_s": round(t_ss, 4),
            "kwh_transition": f"{t_res['kwh']} -> {res['kwh']}",
            "dhw_kwh_transition": f"{t_res['dhw_kwh']} -> {res['dhw_kwh']}",
            "changed_kwh": (res["kwh"] != t_res["kwh"]) or (res["dhw_kwh"] != t_res["dhw_kwh"]),
            "changed_writes": ([c[2] for c in res["cycles"]] != [c[2] for c in t_res["cycles"]]),
            "twin_res": t_res,
        }
    out["outcome_sig"] = outcome_signature(out)
    return out



#: As set up, and with one feature off; each again with every price a millionth higher.
DAY_ARMS = ("set up", "set up, price moved", "feature off", "feature off, price moved")
DAY_CYCLES = 48
#: Hours of taps under the lowest hot-water temperature that a day may have: one reading of the draw table.
MISSED_H = 0.25


def followable(cfg: Mapping[str, Any]) -> str | None:
    """Why the plant of the followed day is no model of this house; ``None`` where it is one."""
    p = TM.ThermalParameters.from_config(cfg)
    if p.several_zones and not p.two_zone_enabled:
        return "zone groups"
    if p.slab_fed_direct:
        return "a slab fed straight from the store, which the plant's thermostat overheats"
    if cfg.get(C.CONF_HYBRID_SOURCE_ENABLED):
        return "a second heat source"
    return "a room heater" if any(k.startswith("room_source_") for k in cfg) else None


#: Switches that say what stands in the house or fill in its other settings: no feature, and never turned.
SETUP_FACTS = {
    "CONF_BUILDING_PRESET_ENABLED": "fills in other settings",
    "CONF_DHW_COMBI_TANK_ENABLED": "which tank there is",
    "CONF_DHW_WOOD_COIL_ENABLED": "whether the wood tank has a coil",
}
#: What a feature is for where that is not a lower cost. Its day is lived and judged, and not priced against a day without it.
NOT_FOR_MONEY = {
    "day:quiet_hours": "quiet", "day:pump_held_off": "an order to stand still", "CONF_MOLD_GUARD_ENABLED": "no mould",
    "CONF_FUSE_GUARD_ENABLED": "the main fuse", "CONF_DHW_LEGIONELLA_ENABLED": "hygiene",
}
#: The special days a house may have, each by the setting that makes it one.
DAY_MARKS = {
    "away": C.CONF_AWAY_PRESENCE_ENTITY, "quiet_hours": C.CONF_QUIET_SILENT_WINDOWS, "pump_held_off": C.CONF_QUIET_OFF_WINDOWS,
    "power_tariff": C.CONF_PEAK_TARIFF_ENABLED, "own_solar": C.CONF_PV_ENABLED,
    "grid_fee_rules": C.CONF_GRID_FEE_RULES, "grid_fee_entity": C.CONF_GRID_FEE_ENTITY,
}


def switch_names() -> list[str]:
    """Every feature switch the integration ships, on or off, less ``SETUP_FACTS`` and those a special day owns."""
    shipped_off, shipped_on, _axes = M.discover_switches()
    return sorted({*shipped_off, *shipped_on} - set(SETUP_FACTS) - M.OWNED_BY_HOUSE_AXES)


def with_feature(cfg: Mapping[str, Any], name: str) -> dict[str, Any] | None:
    """The house with ``name`` on and what it needs beside it; ``None`` where the options forms refuse that."""
    if name.startswith("day:") or stored_figure(cfg, name.removeprefix("CONF_")):
        return dict(cfg)
    lent = {**cfg, getattr(C, name): True}
    for key, needs in M.SWITCH_COMPANIONS.get(name, {}).items():
        lent[key] = needs if isinstance(needs, bool) else lent.get(key) or needs
    return None if asyncio.run(M.run_config_validators(lent)) else lent


def without_feature(cfg: Mapping[str, Any], name: str) -> dict[str, Any]:
    """The house with ``name`` off. What a lent switch needs beside it stays, so that the two days differ in the switch alone."""
    if name.startswith("day:"):
        return _ordinary_twin_cfg(cfg, name.removeprefix("day:"))
    return {**(with_feature(cfg, name) or cfg), getattr(C, name): False}


def features_of(cfg: Mapping[str, Any]) -> tuple[list[str], list[str]]:
    """What a house has on, its special days and its switches; and the switches it has off and can have on, which are lent to it."""
    own = [f"day:{day}" for day, mark in DAY_MARKS.items() if cfg.get(mark)]
    own += [name for name in switch_names() if stored_figure(cfg, name.removeprefix("CONF_"))]
    return own, [name for name in switch_names() if name not in own and with_feature(cfg, name) is not None]


def feature_tonight(cfg: Mapping[str, Any], house: int, night: int) -> str | None:
    """The feature the days of the ``house``-th followed house turn on ``night``.

    Each time the house has its turn it takes the next one: by turns of those it has on and of those lent to it. The houses of
    one night begin at different ones.
    """
    turn = night // DAY_EVERY
    own, lent = features_of(cfg)
    names = (own if turn % 2 == 0 else lent) or own or lent
    return names[(turn // 2 + 5 * house) % len(names)] if names else None


def day_arms(feature: str | None) -> tuple[str, ...]:
    """The days to live: all four where ``feature`` is there to save money, else the house as set up alone."""
    return DAY_ARMS[:1] if feature is None or feature in NOT_FOR_MONEY else DAY_ARMS


#: How far a room may be under its stored minimum on a lived day while the pump has power left, °C.
LIVED_UNDER_K = 0.5


def _lived_cold(entry: Mapping[str, Any], follow: house_plant.FollowedDay, lived: Any) -> list[str]:
    """The rooms of a lived day that were colder than the stored settings allow although the pump could have done more."""
    cfg, times = entry["config"], lived.timestamps
    away_c = float(stored_figure(cfg, "AWAY_TEMPERATURE")) if entry.get("day") == "away" else float("inf")
    tracks = {"the upper floor": lived.upper_temp_trajectory, "the lower floor": lived.lower_temp_trajectory} if follow.house.two else {
        "the room": lived.room_temp_trajectory}
    low = [stored_band(cfg, at, away_c)[0] for at in times]
    return cold_rooms({room: track[1:] for room, track in tracks.items()}, dict.fromkeys(tracks, low),
                      np.add(follow.space, follow.dhw), allowed_kw(cfg, times), times, slack=LIVED_UNDER_K)


def run_day(entry: Mapping[str, Any], arm: str, feature: str | None) -> dict[str, Any]:
    """A day of one hand-made house in one of ``DAY_ARMS``: what it cost, by the bill and the bands of the house as set up."""
    cfg, clim, shape, day = dict(entry["config"]), str(entry["climate"]), str(entry["price_shape"]), str(entry.get("day", "ordinary"))
    p = TM.ThermalParameters.from_config(cfg)
    given: Mapping[str, Any] = cfg
    if feature is not None:
        given = without_feature(cfg, feature) if arm in DAY_ARMS[2:] else with_feature(cfg, feature) or cfg
    target = float(cfg.get(C.CONF_TARGET_TEMP, 21.0))
    if away := day == "away":
        target = min(target, float(cfg.get(C.CONF_AWAY_TEMPERATURE, C.DEFAULT_AWAY_TEMPERATURE)))

    def live(config: Mapping[str, Any], cycles: int, factor: float) -> tuple[house_plant.FollowedDay, dict[str, Any]]:
        follow = house_plant.FollowedDay(cfg, p, clim, target)
        if away:
            follow.house.draw = np.zeros_like(follow.house.draw)
        return follow, _run_coordinator_cycles(
            config, clim, shape, follow.readings(), n_cycles=cycles, do_letgo=False, track_reads=False, feed_solar=day == "own_solar",
            seed_peaks=_seed_peaks_for_house(day, str(entry.get("house_size", "default"))), device_states=entry.get("device_states"),
            follow=follow, price_factor=factor, **stands_in(entry))

    follow, res = live(given, DAY_CYCLES, 1.0 + 1e-6 if arm.endswith("price moved") else 1.0)
    # The bill and the bands are the house's, whatever the arm turned off.
    judge_by = follow if given == cfg else live(cfg, 1, 1.0)[0]
    opt, inputs, first = judge_by.solved
    hours = len(follow.space) / 4.0
    price = np.asarray(prices(shape, datetime(2026, 1, 15)), dtype=float)
    two = follow.house.two
    lived = SimpleNamespace(
        power_schedule=follow.space, dhw_power_schedule=follow.dhw, pv_surplus=getattr(first, "pv_surplus", None),
        timestamps=[first.timestamps[0] + timedelta(minutes=15 * k) for k in range(len(follow.space))],
        room_temp_trajectory=[track[0] for track in follow.tracks], upper_temp_trajectory=[track[0] for track in follow.tracks],
        lower_temp_trajectory=[track[-1] for track in follow.tracks] if two else None,
        # Heat left in the house is worth what the day's mean price buys it back for.
        deferred_energy_cost=-(follow.house.held() - follow.found) * float(price.mean()) / 3.0)
    fee = cfg.get(C.CONF_GRID_FEE_ENTITY)
    score = compute_owner_one_number(cfg, opt, inputs, lived, price, fee_entity_value=float(_value(str(C.CONF_GRID_FEE_ENTITY))) if fee else None)
    return {**res, "id": entry["id"], "arm": arm, "feature": feature, "cold": _lived_cold(entry, follow, lived), "hours": hours, "missed_h": round(follow.house.missed, 3),
            "score": score, "top_c": round(follow.top, 2), "kwh_lived": round(sum(follow.space + follow.dhw) / 4.0, 3)}


def _day_failure_reasons(out: Mapping[str, Any]) -> list[str]:
    errs = _cycle_failure_reasons(out)
    if out["hours"] != DAY_CYCLES / 2:
        errs.append(f"lived {out['hours']} hours")
    if out["missed_h"] > MISSED_H:
        errs.append(f"hot water missed for {out['missed_h']} h")
    errs += [f"cold on the lived day: {cold}" for cold in out.get("cold") or ()]
    if not (out["score"] or {}).get("finite"):
        errs.append("no finite score")
    return errs


def run_house(
    index: int,
    row: Mapping[str, str],
    spec: Mapping[str, Any],
    *,
    do_twin: bool = True,
) -> dict[str, Any]:
    """Execute one house: settled start, 3 cycles, cold rerun if idle, unconfounded twin, let-go."""
    clim = row["climate"]
    day = row["day"]
    cfg, dropped = M.gate_switches_by_forms(M.house_config(row, spec, apply_sizing=True, use_day=True))
    form_errs = asyncio.run(M.run_config_validators(cfg))
    feed_solar = day == "own_solar"
    seed_peaks = _seed_peaks_for_house(day, row["house_size"])
    p = TM.ThermalParameters.from_config(cfg)
    ec_b = ec_mod.EntryConfig.from_mapping(cfg)
    table = load_curated_fixtures()["devices"]
    states, settle_src, settle_s = house_plant.settled_states(cfg, p, clim)
    res = _run_coordinator_cycles(
        cfg,
        clim,
        row["price_shape"],
        states,
        device_states=matrix_devices(cfg, table),
        n_cycles=3,
        do_letgo=True,
        track_reads=True,
        feed_solar=feed_solar,
        seed_peaks=seed_peaks,
    )
    out: dict[str, Any] = {
        "i": index,
        "id": f"breadth_{index:03d}",
        "tier": "synthetic_breadth",
        "day": day,
        "hot_water": row["hot_water"],
        "buffer": row["buffer"],
        "layout": row["layout"],
        "house_size": row["house_size"],
        "orig_climate": clim,
        "climate": clim,
        "axis_a": house_kind(p),
        "axis_b": list(classify_axis_b(cfg, p, ec_b, climate=clim, day=day)),
        "config_hash": config_fingerprint(cfg),
        "p_max": cfg[C.CONF_HEAT_PUMP_MAX_POWER],
        "dropped_switches": dropped,
        "form_errors": form_errs,
        "settle_src": settle_src,
        "settle_s": round(settle_s, 4),
        "config_exercised_only": sorted(
            sw for sw in LEARNER_OR_TRIGGER_SWITCHES
            if cfg.get(getattr(C, sw), False)
        ),
        **res,
    }
    if clim != "winter_cold" and (res["kwh"] or 0.0) < 1e-6:
        cfg_c, _ = M.gate_switches_by_forms(M.house_config(row, spec, apply_sizing=True, use_day=True, colder=True))
        p_c = TM.ThermalParameters.from_config(cfg_c)
        st_c, src_c, ss_c = house_plant.settled_states(cfg_c, p_c, "winter_cold")
        res_c = _run_coordinator_cycles(
            cfg_c,
            "winter_cold",
            row["price_shape"],
            st_c,
            device_states=matrix_devices(cfg_c, table),
            n_cycles=3,
            do_letgo=True,
            track_reads=False,
            feed_solar=feed_solar,
            seed_peaks=seed_peaks,
        )
        out["cold_rerun"] = {
            "p_max": cfg_c[C.CONF_HEAT_PUMP_MAX_POWER],
            "settle_src": src_c,
            "settle_s": round(ss_c, 4),
            **res_c,
        }
    if do_twin and day != "ordinary":
        t_clim = "winter_cold" if "cold_rerun" in out else clim
        t_colder = t_clim == "winter_cold" and clim != "winter_cold"
        t_row = M.ordinary_twin_row(row)
        t_cfg, _ = M.gate_switches_by_forms(M.house_config(t_row, spec, apply_sizing=True, use_day=True, colder=t_colder))
        base_cfg, _ = M.gate_switches_by_forms(M.house_config(row, spec, apply_sizing=True, use_day=True, colder=t_colder))
        diff_keys = {
            k for k in set(base_cfg) | set(t_cfg)
            if repr(base_cfg.get(k, "<MISSING>")) != repr(t_cfg.get(k, "<MISSING>"))
        }
        confound = sorted(diff_keys - M.DAY_OWNED_KEYS[day])
        t_p = TM.ThermalParameters.from_config(t_cfg)
        t_st, t_src, t_ss = house_plant.settled_states(t_cfg, t_p, t_clim)
        t_res = _run_coordinator_cycles(
            t_cfg,
            t_clim,
            row["price_shape"],
            t_st,
            device_states=matrix_devices(t_cfg, table),
            n_cycles=3,
            do_letgo="unload",
            track_reads=False,
            feed_solar=feed_solar,
            seed_peaks=seed_peaks,
        )
        base_res = out.get("cold_rerun", out)
        out["twin"] = {
            "confound_keys": confound,
            "day_diff_keys": sorted(diff_keys),
            "settle_src": t_src,
            "settle_s": round(t_ss, 4),
            "kwh_transition": f"{t_res['kwh']} -> {base_res['kwh']}",
            "dhw_kwh_transition": f"{t_res['dhw_kwh']} -> {base_res['dhw_kwh']}",
            "changed_kwh": (base_res["kwh"] != t_res["kwh"]) or (base_res["dhw_kwh"] != t_res["dhw_kwh"]),
            "changed_writes": ([c[2] for c in base_res["cycles"]] != [c[2] for c in t_res["cycles"]]),
            "twin_res": t_res,
        }
    # A house idle in its own climate is told from the next by its cold rerun.
    out["outcome_sig"] = outcome_signature(out.get("cold_rerun", out))
    return out



def check_combi_24h_lane(*, max_rows: int | None = None) -> dict[str, Any]:
    """Check combi rows from the 73-row covering array over 24 h in 15-min steps (96 steps)."""
    axes, _, spec = M.load_population()
    rows = M.generate_covering_array(axes)
    checked = 0
    over_pmax: list[dict[str, Any]] = []
    for i, r in enumerate(rows):
        cfg = TM.store_as_two_tanks({**M.row_to_config(r, spec), C.CONF_DHW_COMBI_TANK_ENABLED: True})
        p = TM.ThermalParameters.from_config(cfg)
        if not p.one_store:
            continue
        ot_raw, wi_raw, ra_raw, so_raw = weather(r["climate"], M.SMOKE_START)
        pr = np.asarray(prices(r["price_shape"], M.SMOKE_START), dtype=float)
        oc = OptimizationConfig(horizon_hours=24.0, time_step_minutes=15)
        opt = HeatPumpOptimizer(TM.ThermalModel(p), oc)
        st = TM.ThermalState(
            room_temperature=21.0,
            slab_temperature=22.0,
            outdoor_temperature=float(ot_raw[0]),
            dhw_temperature=50.0,
            dhw_hours_since_legionella=20.0,
            upper_floor_temperature=21.0,
            lower_floor_temperature=21.0,
            buffer_tank_temperature=40.0,
            wood_tank_temperature=45.0 if p.wood_tank_configured else None,
        )
        res = opt.optimize(
            inputs=solve_inputs(
                initial_state=st,
                prices=pr,
                outdoor_temps=np.asarray(ot_raw, dtype=float),
                wind_speeds=np.asarray(wi_raw, dtype=float),
                precipitation=np.asarray(ra_raw, dtype=float),
                solar_radiation=np.asarray(so_raw, dtype=float),
                start_time=M.SMOKE_START,
            )
        )
        ok, detail = M.validate_optimizer_result(res, n_steps=96, max_power_kw=p.max_electrical_power)
        checked += 1
        if not ok:
            over_pmax.append({"row": i, "detail": detail, "p_max": p.max_electrical_power})
        if max_rows is not None and checked >= max_rows:
            break
    return {"checked": checked, "failures": over_pmax, "ok": len(over_pmax) == 0}


def check_combi_cap_4942(row_indices: tuple[int, ...] = (6,)) -> dict[str, Any]:
    """Drive combi quiet-window caps through the coordinator and quiet_windows.py (#4942)."""
    axes, _, spec = M.load_population()
    rows = M.generate_covering_array(axes)
    results = []
    for idx in row_indices:
        r = rows[idx]
        cfg = TM.store_as_two_tanks({
            **M.row_to_config(r, spec),
            C.CONF_DHW_COMBI_TANK_ENABLED: True,
            C.CONF_HEAT_PUMP_MAX_POWER: 5.0,
            C.CONF_QUIET_SILENT_WINDOWS: "00:00-24:00",
            C.CONF_SILENT_MODE_FRACTION: 0.6,
            C.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.matrix_cap",
        })
        p = TM.ThermalParameters.from_config(cfg)
        if not p.one_store:
            continue
        res = _run_coordinator_cycles(
            cfg,
            r["climate"],
            r["price_shape"],
            n_cycles=1,
            do_letgo=False,
            track_reads=False,
        )
        results.append({
            "row": idx,
            "p_max": 5.0,
            "cap_kw": 3.0,
            "max_tot": res["max_tot"],
            "over_cap": res["over_cap"],
            "over_max": res["over_max"],
            "ok": (res["over_cap"] is not None and res["over_cap"] <= 1e-6)
            and (res["over_max"] is not None and res["over_max"] <= 1e-6),
        })
    return {"rows": results, "ok": bool(results) and all(x["ok"] for x in results)}


def check_combi_step_size_4939_4941() -> dict[str, Any]:
    """Compare one 1-h step against four 15-min steps for a room-feeding combi tank (#4939/#4941)."""
    axes, _, spec = M.load_population()
    rows = M.generate_covering_array(axes)
    target_cfg = None
    for r in rows:
        cand = TM.store_as_two_tanks({
            **M.row_to_config(r, spec),
            C.CONF_DHW_COMBI_TANK_ENABLED: True,
            C.CONF_HEAT_PUMP_MAX_POWER: 6.0,
        })
        p = TM.ThermalParameters.from_config(cand)
        if p.one_store:
            target_cfg = cand
            break
    assert target_cfg is not None, "no combi-eligible row found"
    results = []
    for label, outlet_limit in (("default_outlet", None), ("no_outlet_limit_near_rating", 95.0)):
        cfg = dict(target_cfg)
        if outlet_limit is not None:
            cfg[C.CONF_BUFFER_MAX_TEMP] = outlet_limit
        p = TM.ThermalParameters.from_config(cfg)
        model = TM.ThermalModel(p)
        st = TM.ThermalState(
            room_temperature=21.0,
            slab_temperature=22.0,
            outdoor_temperature=-5.0,
            dhw_temperature=50.0,
            dhw_hours_since_legionella=20.0,
            upper_floor_temperature=21.0,
            lower_floor_temperature=21.0,
            buffer_tank_temperature=float(p.buffer_max_temp - 1.0) if outlet_limit is not None else 45.0,
            wood_tank_temperature=45.0 if p.wood_tank_configured else None,
        )
        big = model.simulate_step(st, 3.0, -5.0, 2.0, 0.0, 0.0, dt_hours=1.0)
        small = st
        for _ in range(4):
            small = model.simulate_step(small, 3.0, -5.0, 2.0, 0.0, 0.0, dt_hours=0.25)
        diff_buf = abs(float(big.buffer_tank_temperature) - float(small.buffer_tank_temperature))
        diff_dhw = abs(float(big.dhw_temperature) - float(small.dhw_temperature))
        finite = bool(np.isfinite(diff_buf) and np.isfinite(diff_dhw))
        results.append({
            "case": label,
            "diff_buf_c": round(diff_buf, 4),
            "diff_dhw_c": round(diff_dhw, 4),
            "ok": finite and diff_buf < 5.0 and diff_dhw < 5.0,
        })
    return {"cases": results, "ok": all(x["ok"] for x in results)}



def _run_cooling_case(spelling: str, no_cooling_circuit: bool) -> dict[str, Any]:
    cfg = {
        "name": f"Cooling Test {spelling} ncc={no_cooling_circuit}",
        C.CONF_TIBBER_TOKEN: "tok",
        C.CONF_WEATHER_ENTITY: "weather.home",
        C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump",
        C.CONF_HEAT_PUMP_MODE_ENTITY: "select.mode",
        C.CONF_SPACE_SETPOINT_ENTITY: "number.space_sp",
        C.CONF_PUMP_DUTY_MODE: "control",
        C.CONF_NO_COOLING_CIRCUIT: no_cooling_circuit,
        C.CONF_HEAT_PUMP_MAX_POWER: 6.0,
        C.CONF_HEAT_PUMP_MIN_POWER: 1.0,
        C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.25,
        C.CONF_DHW_ENABLED: False,
    }
    hass, coord, session = make_hass_and_coord(cfg, "winter_cold", "winter_typical", now=NOW)
    hass.states.set("sensor.indoor", FakeState("19.5", unit="°C"))
    hass.states.set("switch.pump", FakeState("on"))
    hass.states.set(
        "select.mode",
        FakeState(spelling, attributes={"options": [spelling, "Heating", "Heating + DHW", "DHW"]}),
    )
    hass.states.set("number.space_sp", FakeState("35.0", unit="°C"))
    real_rip = cm._run_in_process
    real_cm_sess = cm.async_get_clientsession
    real_om_sess = open_meteo.async_get_clientsession
    cm._run_in_process = lambda fn, args, cancelled=None: fn(*args)
    cm.async_get_clientsession = lambda _hass, verify_ssl=True: session
    open_meteo.async_get_clientsession = lambda _hass, verify_ssl=True: session
    try:
        async def _go() -> tuple[list[Any], list[Any]]:
            await coord._async_update_data()
            for _ in range(5):
                await asyncio.sleep(0)
            cool_calls = [
                (a, b, dict(c or {}))
                for a, b, c in hass.services.calls
                if a != "weather"
            ]
            m0 = len(hass.services.calls)
            hass.states.set(
                "select.mode",
                FakeState("Heating", attributes={"options": [spelling, "Heating", "Heating + DHW", "DHW"]}),
            )
            dt_util.freeze(NOW + timedelta(minutes=30))
            await coord._async_update_data()
            for _ in range(5):
                await asyncio.sleep(0)
            heat_calls = [
                (a, b, dict(c or {}))
                for a, b, c in hass.services.calls[m0:]
                if a != "weather"
            ]
            return cool_calls, heat_calls

        cool_calls, heat_calls = asyncio.run(_go())
    finally:
        cm._run_in_process = real_rip
        cm.async_get_clientsession = real_cm_sess
        open_meteo.async_get_clientsession = real_om_sess
        dt_util.freeze(None)
    return {
        "spelling": spelling,
        "no_cooling_circuit": no_cooling_circuit,
        "cool_calls": cool_calls,
        "heat_calls": heat_calls,
    }


def check_cooling_all() -> dict[str, Any]:
    """Verify all 8 ``pump_mode.cooling_spellings()`` across both ``no_cooling_circuit`` values."""
    spellings = pump_mode.cooling_spellings()
    hold_results = [_run_cooling_case(sp, False) for sp in spellings]
    return_results = [_run_cooling_case(sp, True) for sp in spellings]
    hold_ok = all(r["cool_calls"] == [] and len(r["heat_calls"]) > 0 for r in hold_results)
    return_ok = all(
        any(a == "select" and b == "select_option" and c.get("entity_id") == "select.mode" for a, b, c in r["cool_calls"])
        and all(not (a == "number" and c.get("entity_id") == "number.space_sp") for a, b, c in r["cool_calls"])
        and all(not (a == "switch" and c.get("entity_id") == "switch.pump") for a, b, c in r["cool_calls"])
        and len(r["heat_calls"]) > 0
        for r in return_results
    )
    return {
        "cooling_spellings": spellings,
        "hold_count": len(hold_results),
        "hold_all_ok": hold_ok,
        "return_count": len(return_results),
        "return_all_ok": return_ok,
        "ok": hold_ok and return_ok,
    }



class ReachRecorder:
    """Record repo Python functions entered during execution via ``sys.monitoring``."""

    def __init__(self, repo_root: Path = ROOT) -> None:
        self._prefix = str((repo_root / REPO_PREFIX).resolve())
        self.hits: set[str] = set()

    def _on_start(self, code: Any, _offset: int) -> Any:
        fn = code.co_filename
        if fn.startswith(self._prefix):
            rel = fn[len(self._prefix) :].lstrip("/")
            self.hits.add(f"{REPO_PREFIX}{rel}:{code.co_qualname}")
        return sys.monitoring.DISABLE

    def __enter__(self) -> "ReachRecorder":
        sys.monitoring.use_tool_id(REACH_MONITOR_TOOL_ID, "setup_outcomes_reach")
        sys.monitoring.register_callback(REACH_MONITOR_TOOL_ID, sys.monitoring.events.PY_START, self._on_start)
        sys.monitoring.set_events(REACH_MONITOR_TOOL_ID, sys.monitoring.events.PY_START)
        sys.monitoring.restart_events()
        return self

    def __exit__(self, *exc: Any) -> None:
        sys.monitoring.set_events(REACH_MONITOR_TOOL_ID, 0)
        sys.monitoring.register_callback(REACH_MONITOR_TOOL_ID, sys.monitoring.events.PY_START, None)
        sys.monitoring.free_tool_id(REACH_MONITOR_TOOL_ID)
        sys.monitoring.restart_events()


def _strip_docstring(body: list[ast.stmt]) -> list[ast.stmt]:
    if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ):
        return body[1:]
    return body


def _is_type_checking_if(node: ast.stmt) -> bool:
    if not isinstance(node, ast.If):
        return False
    test = node.test
    if isinstance(test, ast.Name) and test.id == "TYPE_CHECKING":
        return True
    if isinstance(test, ast.Attribute) and test.attr == "TYPE_CHECKING":
        return True
    return False


def _strip_func_docstrings(node: ast.FunctionDef | ast.AsyncFunctionDef) -> ast.FunctionDef | ast.AsyncFunctionDef:
    cleaned = copy.copy(node)
    cleaned.body = _strip_docstring(list(node.body))
    return cleaned


def _top_level_symbol_map(source: str) -> tuple[dict[str, str], bool, str]:
    """Return ``({qualname: ast_dump}, non_func_stmt_exists, non_func_fingerprint)``.

    Docstrings and ``if TYPE_CHECKING:`` block bodies are stripped so prose/type-only
    edits do not trigger ``reaches_all``. Runtime imports, module-level statements/
    constants, class headers/decorators, and class-level constants/annotated fields
    stay conservatively folded into ``non_func_fingerprint``.
    """
    tree = ast.parse(source)
    funcs: dict[str, str] = {}
    module_nodes: list[str] = []

    def _walk(body: list[ast.stmt], prefix: str) -> None:
        for node in _strip_docstring(body):
            if _is_type_checking_if(node):
                if getattr(node, "orelse", None):
                    _walk(node.orelse, prefix)
                continue
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                qn = f"{prefix}{node.name}" if prefix else node.name
                funcs[qn] = ast.dump(_strip_func_docstrings(node), include_attributes=False)
            elif isinstance(node, ast.ClassDef):
                cp = f"{prefix}{node.name}." if prefix else f"{node.name}."
                hdr = ast.ClassDef(
                    name=node.name,
                    bases=node.bases,
                    keywords=node.keywords,
                    body=[],
                    decorator_list=node.decorator_list,
                    type_params=getattr(node, "type_params", []),
                )
                module_nodes.append(f"{cp}<class>:{ast.dump(hdr, include_attributes=False)}")
                _walk(node.body, cp)
            else:
                module_nodes.append(f"{prefix}{ast.dump(node, include_attributes=False)}")

    _walk(tree.body, "")
    return funcs, bool(module_nodes), "\n".join(module_nodes)


def diff_changed_symbols(base_ref: str, repo: Path = ROOT) -> tuple[bool, set[str], list[str]]:
    """Inspect ``base_ref...HEAD`` to find changed functions or global module-level edits.

    Returns ``(reaches_all, changed_funcs, reasons)``.
    """
    mb_proc = subprocess.run(
        ["git", "merge-base", base_ref, "HEAD"],
        cwd=repo,
        capture_output=True,
        text=True,
        check=True,
    )
    merge_base = mb_proc.stdout.strip()
    proc = subprocess.run(
        ["git", "diff", "--no-renames", "--name-only", f"{merge_base}..HEAD"],
        cwd=repo,
        capture_output=True,
        text=True,
        check=True,
    )
    changed = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    changed_funcs: set[str] = set()
    reasons: list[str] = []
    for path in changed:
        if path in WATCHED_DATA_FILES or any(path.startswith(pfx) for pfx in WATCHED_INPUT_PREFIXES):
            return True, set(), [f"setup-outcomes input changed: {path}"]
        if not path.startswith(REPO_PREFIX) or not path.endswith(".py"):
            continue
        old_p = subprocess.run(["git", "show", f"{merge_base}:{path}"], cwd=repo, capture_output=True, text=True)
        new_path = repo / path
        if old_p.returncode != 0 or not new_path.is_file():
            return True, set(), [f"added or deleted module: {path}"]
        old_funcs, _, old_mod = _top_level_symbol_map(old_p.stdout)
        new_funcs, _, new_mod = _top_level_symbol_map(new_path.read_text())
        if old_mod != new_mod:
            return True, set(), [f"module-level statement/constant changed: {path}"]
        for name in set(old_funcs) | set(new_funcs):
            if old_funcs.get(name) != new_funcs.get(name):
                changed_funcs.add(f"{path}:{name}")
                reasons.append(f"{path}:{name}")
    return False, changed_funcs, sorted(reasons)


def compute_catalog_hash(
    breadth_rows: list[Mapping[str, Any]],
    curated_houses: list[Mapping[str, Any]],
) -> str:
    """Compute SHA-256 over the materialized breadth rows and curated house fixtures."""
    payload = {
        "schema_version": REACH_SCHEMA_VERSION,
        "breadth_rows": list(breadth_rows),
        "curated_houses": [
            {
                "id": h["id"],
                "tier": h["tier"],
                "climate": h.get("climate"),
                "price_shape": h.get("price_shape"),
                "day": h.get("day"),
                "house_size": h.get("house_size"),
                **stands_in(h),
                "stress_axes": (
                    list(h["stress_axes"])
                    if isinstance(h.get("stress_axes"), (list, tuple))
                    else h.get("stress_axes")
                ),
                "config": h["config"],
                "device_states": h.get("device_states"),
            }
            for h in curated_houses
        ],
    }
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=repr)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def build_reach_artifact(
    breadth_rows: list[Mapping[str, Any]],
    breadth_reach: list[dict[str, Any]],
    curated_houses: list[Mapping[str, Any]],
    curated_reach: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build nightly reach artifact v2 with materialized ``houses()`` and ``catalog_hash``."""
    return {
        "schema_version": REACH_SCHEMA_VERSION,
        "catalog_hash": compute_catalog_hash(breadth_rows, curated_houses),
        "materialized_houses": list(breadth_rows),
        "curated": list(curated_reach),
        "houses": list(breadth_reach),
    }


def load_reach_artifact(
    path: Path | None,
    curated_houses: list[Mapping[str, Any]],
) -> tuple[dict[str, Any] | None, str | None]:
    """Load and validate nightly reach artifact v2 against current curated catalog hash."""
    if path is None or not path.is_file():
        return None, "missing"
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return None, "unreadable"
    schema_v = data.get("schema_version") if isinstance(data, dict) else None
    curated = data.get("curated") if isinstance(data, dict) else None
    if (
        not isinstance(data, dict)
        or type(schema_v) is not int
        or schema_v != REACH_SCHEMA_VERSION
        or not isinstance(data.get("houses"), list)
        or not isinstance(curated, list)
        or not curated
    ):
        return None, "invalid_schema"
    mat_rows = data.get("materialized_houses")
    got_hash = data.get("catalog_hash")
    if not isinstance(mat_rows, list) or not isinstance(got_hash, str):
        return None, "missing_catalog_hash"
    want_hash = compute_catalog_hash(mat_rows, curated_houses)
    if got_hash != want_hash:
        return None, "catalog_hash_mismatch"
    return data, None


def select_pr_jobs(
    reach_map: Mapping[str, Any] | None,
    curated_houses: list[Mapping[str, Any]],
    *,
    reaches_all: bool,
    changed_funcs: set[str],
    budget_s: float = PR_BUDGET_SECONDS,
) -> dict[str, Any]:
    """4-pass PR selector across curated realistic houses, Axis A/B cover, and breadth rows.

    - Pass 1: Diff-reached curated ``realistic`` houses (rarest changed function, then cheapest).
    - Pass 2: Axis A / Axis B category representatives from curated houses not yet selected.
    - Pass 3: Diff-reached ``synthetic_breadth`` rows from materialized nightly reach map.
    - Pass 4: Remaining budget fill (cheapest remaining reached houses).
    """
    cur_by_id = {str(h["id"]): h for h in curated_houses}
    cur_entries = list(reach_map.get("curated", ())) if reach_map else []
    if reach_map:  # a house the night was cut off before: nobody knows what it reaches, so any change may
        cur_entries += [
            {"id": hid, "funcs": None, **classify_house(h["config"], climate=h.get("climate"), day=h.get("day"))}
            for hid, h in cur_by_id.items() if hid not in {str(e.get("id")) for e in cur_entries}]
    br_entries = list(reach_map.get("houses", ())) if reach_map else []
    mat_rows = list(reach_map.get("materialized_houses", ())) if reach_map else []
    all_entries = cur_entries + br_entries
    freq: Counter[str] = Counter()
    for e in all_entries:
        for fn in e.get("funcs") or ():
            freq[fn] += 1
    total_universe = len(cur_entries) + len(br_entries) if reach_map else len(curated_houses)

    def _matches(e: Mapping[str, Any]) -> bool:
        if reaches_all:
            return True
        if not changed_funcs:
            return False
        return e.get("funcs") is None or bool(set(e["funcs"]) & changed_funcs)

    def _key(e: Mapping[str, Any], idx_key: str) -> tuple[int, float, str]:
        hits = set(e.get("funcs") or ()) & changed_funcs
        rarest = min((freq[fn] for fn in hits), default=total_universe + 1)
        return (rarest, float(e.get("cpu_s", 1.0)), str(e.get(idx_key, "")))

    chosen_jobs: list[dict[str, Any]] = []
    seen_cur: set[str] = set()
    seen_br: set[int] = set()
    covered_a: set[str] = set()
    covered_b: set[str] = set()
    passes: dict[str, int] = {"pass1": 0, "pass2": 0, "pass3": 0, "pass4": 0}
    spent = 0.0

    def _try_add(job: dict[str, Any], cost: float, pass_name: str) -> bool:
        nonlocal spent
        if spent + cost > budget_s:  # a house that is longer than all the seconds there are is the night's
            return False
        chosen_jobs.append(job)
        spent += cost
        passes[pass_name] += 1
        covered_a.add(str(job.get("axis_a", "")))
        for tag in job.get("axis_b", ()):
            covered_b.add(str(tag))
        return True

    if reach_map is None:
        seen_kinds: set[str] = set()
        ranked = []
        for h in curated_houses:
            tax = classify_house(h["config"], climate=h.get("climate"), day=h.get("day"))
            ranked.append((tax["axis_a"] in seen_kinds, h, tax))
            seen_kinds.add(tax["axis_a"])
        for _again, h, tax in sorted(ranked, key=lambda row: row[0]):  # a house of each kind first
            hid = str(h["id"])
            job = {"kind": "curated", "id": hid, "entry": dict(h), "axis_a": tax["axis_a"], "axis_b": tax["axis_b"]}
            if _try_add(job, 2.0, "pass1"):
                seen_cur.add(hid)
        return {
            "jobs": chosen_jobs,
            "passes": passes,
            "reached": len(curated_houses),
            "total": len(curated_houses),
            "spent_s": round(spent, 2),
        }

    reached_cur = [e for e in cur_entries if _matches(e) and str(e.get("id")) in cur_by_id]
    reached_br = [e for e in br_entries if _matches(e)]
    reached_total = len(reached_cur) + len(reached_br)

    for e in sorted(reached_cur, key=lambda x: _key(x, "id")):
        hid = str(e["id"])
        if hid in seen_cur:
            continue
        cost = float(e.get("cpu_s", 2.0))
        job = {
            "kind": "curated",
            "id": hid,
            "entry": dict(cur_by_id[hid]),
            "axis_a": e.get("axis_a", ""),
            "axis_b": list(e.get("axis_b", ())),
        }
        if _try_add(job, cost, "pass1"):
            seen_cur.add(hid)

    if reaches_all or reached_total:
        cover_pool = [
            e for e in sorted(cur_entries, key=lambda x: (float(x.get("cpu_s", 2.0)), str(x.get("id", ""))))
            if str(e.get("id")) in cur_by_id and str(e.get("id")) not in seen_cur
        ]
        target_a = {str(e.get("axis_a", "")) for e in (reached_cur + reached_br) if e.get("axis_a")}
        target_b = {
            str(t)
            for e in (reached_cur + reached_br)
            for t in e.get("axis_b", ())
            if str(t) not in GENERIC_AXIS_B_TAGS
        }
        for e in cover_pool:
            ea = str(e.get("axis_a", ""))
            eb = set(e.get("axis_b", ()))
            if (ea and ea in target_a and ea not in covered_a) or ((eb & target_b) - covered_b):
                hid = str(e["id"])
                job = {
                    "kind": "curated",
                    "id": hid,
                    "entry": dict(cur_by_id[hid]),
                    "axis_a": ea,
                    "axis_b": list(eb),
                }
                if _try_add(job, float(e.get("cpu_s", 2.0)), "pass2"):
                    seen_cur.add(hid)

    overflow_br: list[dict[str, Any]] = []
    for e in sorted(reached_br, key=lambda x: _key(x, "i")):
        idx = int(e["i"])
        if idx in seen_br or idx < 0 or idx >= len(mat_rows):
            continue
        cost = float(e.get("cpu_s", 5.0))
        job = {
            "kind": "breadth",
            "i": idx,
            "id": f"breadth_{idx:03d}",
            "row": dict(mat_rows[idx]),
            "axis_a": e.get("axis_a", ""),
            "axis_b": list(e.get("axis_b", ())),
        }
        if _try_add(job, cost, "pass3"):
            seen_br.add(idx)
        else:
            overflow_br.append(e)

    for e in sorted(overflow_br, key=lambda x: (float(x.get("cpu_s", 5.0)), int(x["i"]))):
        idx = int(e["i"])
        if idx in seen_br or idx < 0 or idx >= len(mat_rows):
            continue
        job = {
            "kind": "breadth",
            "i": idx,
            "id": f"breadth_{idx:03d}",
            "row": dict(mat_rows[idx]),
            "axis_a": e.get("axis_a", ""),
            "axis_b": list(e.get("axis_b", ())),
        }
        if _try_add(job, float(e.get("cpu_s", 5.0)), "pass4"):
            seen_br.add(idx)

    return {
        "jobs": chosen_jobs,
        "passes": passes,
        "reached": reached_total,
        "total": total_universe,
        "spent_s": round(spent, 2),
    }


#: Checks that are no house, each ``{"ok": ...}``.
CHECKS = ("refused", "cooling", "combi_24h", "combi_4942", "combi_4939_4941")


def run_check(name: str) -> dict[str, Any]:
    """One of ``CHECKS``."""
    if name == "refused":
        bad = [rr for fx in load_curated_fixtures(ROOT)["refused"] if not (rr := run_refused_fixture(fx))["ok"]]
        return {"ok": not bad, "bad": bad}
    return {"cooling": check_cooling_all, "combi_24h": check_combi_24h_lane, "combi_4942": check_combi_cap_4942,
            "combi_4939_4941": check_combi_step_size_4939_4941}[name]()


def run_job(job: Mapping[str, Any], spec: Mapping[str, Any], *, until: float | None = None, reach: bool = False) -> dict[str, Any]:
    """One house or check: its row, its faults, its CPU seconds and, with ``reach``, the functions it entered.

    ``until``: the instant (``time.time``) after which none begins; one that does not is ``{"late": True}``.
    """
    name = {"job_id": job["id"], "kind": job["kind"]}
    if until is not None and time.time() > until:
        return {**name, "late": True}
    began = time.process_time()
    with ReachRecorder(ROOT) if reach else contextlib.nullcontext() as recorder:
        if job["kind"] == "check":
            out = run_check(job["id"])
            errs = [] if out["ok"] else [json.dumps(out, default=str)[:2000]]
        elif job["kind"] == "day":
            out = run_day(job["entry"], job["arm"], job["feature"])
            errs = _day_failure_reasons(out)
        elif job["kind"] == "curated":
            out = run_curated_house(job["entry"], do_twin=True)
            errs = _realistic_failure_reasons(out)
        else:
            out = run_house(int(job["i"]), job["row"], spec, do_twin=True)
            errs = _house_failure_reasons(out)
    fails, known = split_known(job["id"], errs)
    return {**name, "out": out, "errs": fails, "known": known, "cpu_s": round(time.process_time() - began, 3),
            "funcs": sorted(recorder.hits) if recorder is not None else []}


def _run_job_worker(args: tuple[Any, ...]) -> dict[str, Any]:
    """:func:`run_job` in a process of its own; a house that raises is a row with a fault, not the end of the run."""
    job, spec, until, reach = args
    warnings.simplefilter("ignore")
    logging.disable(logging.CRITICAL)
    try:
        return run_job(job, spec, until=until, reach=reach)
    except Exception as err:  # noqa: BLE001 - the row says it
        where = traceback.extract_tb(err.__traceback__)[-1]
        return {"job_id": job["id"], "kind": job["kind"], "out": {}, "known": [], "cpu_s": 0.0, "funcs": [],
                "errs": [f"raised {type(err).__name__}: {err} ({Path(where.filename).name}:{where.lineno})"]}


def jobs_as_they_finish(
    jobs: list[dict[str, Any]], spec: dict[str, Any], *, workers: int, seconds: float | None = None, reach: bool = False,
) -> Iterator[dict[str, Any]]:
    """The rows of ``jobs``, begun in their order on up to ``MAX_PR_WORKERS`` processes (inline on one); none begins after ``seconds``."""
    until = None if seconds is None else time.time() + seconds
    workers = max(1, min(int(workers), MAX_PR_WORKERS, len(jobs)))
    if workers <= 1:
        yield from (run_job(job, spec, until=until, reach=reach) for job in jobs)
        return
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for done in as_completed([pool.submit(_run_job_worker, (job, spec, until, reach)) for job in jobs]):
            yield done.result()



#: A hand-made house lives its followed day once in so many nights, each time with the next feature.
DAY_EVERY = 7


def night_jobs(rows: list[Mapping[str, Any]], curated: list[Mapping[str, Any]], night: int) -> list[dict[str, Any]]:
    """Every check, every house and this night's followed days, in the order all shards agree on."""
    followed = [h for h in curated if followable(h["config"]) is None]
    return [
        *({"kind": "check", "id": name} for name in CHECKS),
        *({"kind": "day", "id": f"day {h['id']}, {arm}", "entry": dict(h), "arm": arm, "feature": feature}
          for k, h in enumerate(followed) if (k + night) % DAY_EVERY == 0
          for feature in [feature_tonight(h["config"], k, night)] for arm in day_arms(feature)),
        *({"kind": "curated", "id": str(h["id"]), "entry": dict(h)} for h in curated),
        *({"kind": "breadth", "id": f"breadth_{i:03d}", "i": i, "row": dict(row)} for i, row in enumerate(rows)),
    ]


def says_nothing(out: Mapping[str, Any]) -> str | None:
    """Why a generated house's plan cannot tell its setup from another's: the smallest and the largest sizes leave it no choice."""
    base = out.get("cold_rerun", out)
    if out.get("tier") in REALISTIC_TIERS or base.get("kwh") is None:
        return None
    return "idle all day" if base["kwh"] + base["dhw_kwh"] < 1e-6 else "flat out all day" if base.get("saturated") else None


def night_row(done: Mapping[str, Any]) -> dict[str, Any]:
    """What a shard keeps of a finished job: its faults, what the reach map needs, and what it read and commanded."""
    out = done["out"]
    devices = out.get("devices") or {}
    return {
        **{key: done[key] for key in ("job_id", "kind", "errs", "known", "cpu_s", "funcs")},
        **{key: out.get(key) for key in ("i", "tier", "axis_a", "axis_b", "config_hash", "outcome_sig")},
        "mute": says_nothing(out),
        "read": out.get("read_stored") or [], "unread": out.get("unread_stored") or [],
        "commanded": sorted(devices.get("writes") or ()), "idle": devices.get("idle") or [], "reached": devices.get("reached") or [],
        "held": devices.get("held") or {}, "judged": devices.get("judged") or {},
        "day": {key: out.get(key) for key in ("id", "arm", "feature", "missed_h", "kwh_lived", "score")} if done["kind"] == "day" else None,
    }


def judge_days(rows: list[dict[str, Any]]) -> dict[str, list[str]]:
    """House -> what its followed days say is wrong: a feature that costs more on than off, beyond what a moved price gives.

    The cost is the bill and the comfort given up, less the heat left at the end. A price a millionth higher moves a day's cost by
    itself, so a feature is worse only where both days with it cost more than both without.
    """
    houses: dict[str, dict[str, Any]] = {}
    for day in (row["day"] for row in rows if row["day"] and (row["day"]["score"] or {}).get("finite")):
        houses.setdefault(day["id"], {})[day["arm"]] = day
    wrong: dict[str, list[str]] = {}
    for house, arms in sorted(houses.items()):
        if len(arms) < len(DAY_ARMS) or (feature := arms[DAY_ARMS[0]]["feature"]) is None:
            continue
        on, on_moved, off, off_moved = (float(arms[arm]["score"]["total"]) for arm in DAY_ARMS)
        print(f"day {house}: {on:.3f} as set up, {on_moved:.3f} with the price moved; without {feature} {off:.3f} and {off_moved:.3f}")
        if on == off and arms[DAY_ARMS[0]]["kwh_lived"] == arms[DAY_ARMS[2]]["kwh_lived"]:
            print(f"NOT COVERED, a feature that changed nothing on its day: {feature} in {house}")
        if min(on, on_moved) > max(off, off_moved) + 1e-6:
            wrong[f"day {house}"] = [f"{feature} costs {min(on, on_moved) - max(off, off_moved):.3f} or more on than off"]
    return wrong


def run_night(jobs: list[dict[str, Any]], spec: dict[str, Any], part: Path, *, workers: int) -> None:
    """Run ``jobs`` and append each one's row to ``part`` as it finishes: a run that is cut off keeps what it measured."""
    part.parent.mkdir(parents=True, exist_ok=True)
    with part.open("w") as sink:
        for done in jobs_as_they_finish(jobs, spec, workers=workers, reach=True):
            row = night_row(done)
            sink.write(json.dumps(row) + "\n")
            sink.flush()
            print(f"{'FAIL' if row['errs'] else 'ok  '} {row['job_id']} {row['cpu_s']:.0f} CPU s {'; '.join(row['errs'])}", flush=True)


def not_covered(rows: list[dict[str, Any]]) -> list[str]:
    """What the integration has and the houses that ran do not show: settings, devices and features.

    Each list starts from what the integration has, not from what some house stores: a setting no house stores is on it too.
    """
    read, unread, idle, moved, reached = ({x for row in rows for x in row[key]} for key in ("read", "unread", "idle", "commanded", "reached"))
    turned = {row["day"]["feature"] for row in rows if row["day"]} - {None}
    features = {*switch_names(), *(f"day:{day}" for day in DAY_MARKS)}
    gaps = (
        ("a setting no house stores", KNOWN - {"name"} - read - unread),
        ("a setting some house stores and no cycle read", unread - read),
        ("a device no house commands", idle - moved),
        ("a setting that names a device and no house's commands reached one", {*house_devices.COMMANDS, house_devices.NIGHT_REGISTERS} - reached),
        ("a feature whose turn was not tonight", features - turned),
        ("a feature lived with, never priced against a day without it", {f"{name} ({why})" for name, why in NOT_FOR_MONEY.items()}),
        ("a switch never turned", {f"{name} ({why})" for name, why in SETUP_FACTS.items()}),
    )
    return [f"{what}: {len(names)}, {', '.join(sorted(names))}" if names else f"{what}: none" for what, names in gaps]


def judge_night(jobs: list[dict[str, Any]], rows: list[dict[str, Any]]) -> int:
    """Say what a whole night shows; how many things are wrong with it."""
    ran = {row["job_id"]: row for row in rows}
    wrong = 0
    for row in sorted(rows, key=lambda row: row["job_id"]):
        for fault in row["errs"]:
            wrong += 1
            print(f"FAIL {row['job_id']}: {fault}", file=sys.stderr)
        for fault in row["known"]:
            print(f"KNOWN RED {row['job_id']}: {fault}")
    if missing := [job["id"] for job in jobs if job["id"] not in ran]:
        wrong += 1
        print(f"FAIL not run: {', '.join(missing)}", file=sys.stderr)
    houses = [{**row, "id": row["job_id"]} for row in rows if row["config_hash"] and not row["mute"]]
    for house, errs in judge_days(rows).items():
        fails, known = split_known(house, errs)
        wrong += len(fails)
        for word, faults, sink in (("FAIL", fails, sys.stderr), ("KNOWN RED", known, sys.stdout)):
            for fault in faults:
                print(f"{word} {house}: {fault}", file=sink)
    for s in detect_suspect_identical(houses):
        wrong += 1
        print(f"FAIL SUSPECT_IDENTICAL sig={s['sig']} distinct={s['distinct_configs']} ids={s['ids']}", file=sys.stderr)
    for line in not_covered(rows):
        print(f"NOT COVERED, {line}")
    for why in sorted({row["mute"] for row in rows if row["mute"]}):
        mute = sorted(row["job_id"] for row in rows if row["mute"] == why)
        print(f"NOT COVERED, a house whose plan is {why}: {len(mute)}, {', '.join(mute)}")
    unlived = sorted({f"{job['id']} ({why})" for job in jobs if job["kind"] == "curated" and (why := followable(job["entry"]["config"]))})
    print(f"NOT COVERED, a hand-made house whose day is not followed: {', '.join(unlived) or 'none'}")
    judged, held = (sum((Counter(row[key]) for row in rows), Counter()) for key in ("judged", "held"))
    print(f"minutes judged: {json.dumps(dict(sorted(judged.items())))}")
    print(f"minutes a documented rule held a device off the plan: {json.dumps(dict(sorted(held.items())))}")
    print(f"RESULT setup_outcomes jobs={len(jobs)} ran={len(rows)} cpu_s={sum(row['cpu_s'] for row in rows):.0f} wrong={wrong}")
    return wrong


def reach_of(rows: list[dict[str, Any]], built: list[Mapping[str, Any]], curated: list[Mapping[str, Any]]) -> dict[str, Any]:
    """The reach map of the houses that ran."""
    keys = ("tier", "axis_a", "axis_b", "cpu_s", "funcs")
    return build_reach_artifact(
        built, [{"i": r["i"], **{k: r[k] for k in keys}} for r in rows if r["kind"] == "breadth" and r["axis_a"]],
        curated, [{"id": r["job_id"], **{k: r[k] for k in keys}} for r in rows if r["kind"] == "curated" and r["axis_a"]])


def run_pass0_probes() -> list[str]:
    """Pass 0: fast mandatory probes (CopyFilter, refused fixtures, cooling, combi checks); what each says is wrong."""
    fails = [] if (cf := check_copy_filter_self_test())["ok"] else [f"copy_filter: {cf}"]
    for name in CHECKS:
        if name != "combi_24h":  # minutes: the night's
            out = run_check(name)
            fails += split_known(name, [] if out["ok"] else [f"{name}: {json.dumps(out, default=str)[:2000]}"])[0]
    return fails


def split_known(job_id: str, errs: list[str]) -> tuple[list[str], list[str]]:
    """``errs`` of one house or check as (what fails it, what is known): ``KNOWN_RED``, each row with its open issue."""
    rows = {start: issue for (house, start), issue in KNOWN_RED.items() if house == job_id}
    known = [f"{e} (#{rows[start]})" for e in errs for start in rows if e.startswith(start)]
    fails = [e for e in errs if not e.startswith(tuple(rows))]
    fails += [f"known red no longer: {start!r} (#{issue})" for start, issue in rows.items() if not any(e.startswith(start) for e in errs)]
    return fails, known


#: What a run says of a setting that did not reach the solve as stored, and of one that nothing read.
LOST = ("unknown", "ec_diff", "tp_diff", "oc_diff", "cap_diff")
UNREAD = ("unread_ents", "unread_stored")


def _cycle_failure_reasons(res: Mapping[str, Any], *, prefix: str = "", strict: bool = False) -> list[str]:
    """What is wrong with a run. ``strict``: a setting nothing read is wrong too; without it the night prints it as not covered."""
    errs: list[str] = []
    if res.get("lost", res.get("refused")) or (strict and res.get("refused")):
        why = {name: res[name] for name in LOST + (UNREAD if strict else ()) if res.get(name)}
        errs.append(f"{prefix}refused {json.dumps(why)}" if why else f"{prefix}refused")
    if res.get("finite") is not True:
        errs.append(f"{prefix}finite={res.get('finite')!r}")
    over_max = res.get("over_max")
    if over_max is not None and over_max > 1e-6:
        errs.append(f"{prefix}over_max={over_max}")
    over_cap = res.get("over_cap")
    if over_cap is not None and over_cap > 1e-6:
        errs.append(f"{prefix}over_cap={over_cap}")
    told = res.get("devices") or {}
    errs.extend(f"{prefix}{fault}" for fault in res.get("plan_faults") or ())
    errs.extend(f"{prefix}{fault}" for fault in (*told.get("faults", ()), *(f"refused call: {r}" for r in told.get("refused", ()))))
    return errs


def _house_failure_reasons(out: Mapping[str, Any]) -> list[str]:
    errs = _cycle_failure_reasons(out, strict=out.get("tier") in REALISTIC_TIERS)
    if out.get("form_errors"):
        errs.append("form_errors")
    if out.get("settle_src") != "plant":
        errs.append(f"settle_src={out.get('settle_src')!r}")
    cold = out.get("cold_rerun")
    if isinstance(cold, Mapping):
        errs.extend(_cycle_failure_reasons(cold, prefix="cold_rerun:"))
        if cold.get("settle_src") != "plant":
            errs.append(f"cold_rerun:settle_src={cold.get('settle_src')!r}")
    twin = out.get("twin")
    if isinstance(twin, Mapping):
        if twin.get("confound_keys"):
            errs.append("twin:confound_keys")
        if "settle_src" in twin and twin.get("settle_src") != "plant":
            errs.append(f"twin:settle_src={twin.get('settle_src')!r}")
        twin_res = twin.get("twin_res")
        if isinstance(twin_res, Mapping):
            errs.extend(_cycle_failure_reasons(twin_res, prefix="twin:"))
    return errs



#: Which rule of the judge each device answers to, and a quick hand-made house that has it.
JUDGED_BY: dict[str, tuple[str, str]] = {
    "switch": ("power switch", "nv_direct_nordic_winter"),
    "mode": ("mode", "nv_dhw_tank_winter"),
    "tank_setpoint": ("step for both", "nv_dhw_tank_winter"),
    "room_setpoint": ("room set-point", "nv_direct_nordic_winter"),
    "flow_setpoint": ("water set-point", "nv_onoff_duty_control"),
    "return_setpoint": ("water set-point", "nv_dhw_tank_winter"),
    "valve": ("valve", "stv_store_combi_tank_in_tank"),
    "compressor_frequency": ("compressor", "nv_room_source_b_instant"),
    "curve_offset": ("curve offset", "nv_dhw_power_tariff"),
    "curve_stored": ("stored curve", "vuds_two_zone_dhw_tank"),
    "hot_water_loop": ("hot-water loop", "nv_dhw_away_mild"),
    "rooms_pump": ("rooms' pump", "two_tank_wood_store"),
    "silent_switch": ("silent switch", "nv_dhw_quiet_hours"),
}


def told_wrong(entry: Mapping[str, Any], entity: str) -> list[str]:
    """The faults of a house where every command to ``entity`` arrives as another: what is switched is switched the other way,
    a mode is the cooling one, a number is the lowest the device takes."""
    real = house_devices.Devices.async_call

    async def wrong(self: Any, domain: str, service: str, data: Any = None, *args: Any, **kwargs: Any) -> Any:
        if (data or {}).get("entity_id") in (entity, [entity]):
            attrs = self.get(entity).attributes
            service = {"turn_on": "turn_off", "turn_off": "turn_on"}.get(service, service)
            data = {**data, **{key: wrongly for key, wrongly in (
                ("option", next((o for o in attrs.get("options") or () if o.startswith("Cool")), None)),
                ("value", attrs.get("min")), ("temperature", attrs.get("min_temp"))) if key in data}}
        return await real(self, domain, service, data, *args, **kwargs)

    house_devices.Devices.async_call = wrong
    try:
        return run_curated_house(entry, do_twin=False)["devices"]["faults"]
    finally:
        house_devices.Devices.async_call = real


def _told_wrong_worker(args: tuple[Mapping[str, Any], str]) -> list[str]:
    warnings.simplefilter("ignore")
    logging.disable(logging.CRITICAL)
    return told_wrong(*args)


def run_self_test() -> int:
    """Fast deterministic self-test covering read proof, controls, outer feeds, cooling, reach, and D2 detector."""
    warnings.simplefilter("ignore")
    logging.disable(logging.CRITICAL)
    arms = 0
    fails: list[str] = []

    def arm(name: str, ok: bool, detail: str = "") -> None:
        nonlocal arms
        arms += 1
        if not ok:
            fails.append(f"{name}: {detail}")

    cf_res = check_copy_filter_self_test()
    arm("CopyFilter excludes copies and tracks direct read", bool(cf_res["ok"]), json.dumps(cf_res))

    min_cfg = {
        "name": "Clean Minimal",
        C.CONF_PRICE_SOURCE: "tibber",
        C.CONF_TIBBER_TOKEN: "tok-matrix",
        C.CONF_WEATHER_ENTITY: "weather.matrix_home",
        C.CONF_SOLAR_FORECAST_SOURCE: C.SOLAR_SOURCE_OPEN_METEO,
        C.CONF_INDOOR_TEMP_ENTITY: "sensor.matrix_indoor_temp",
        C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.matrix_outdoor_temp",
        C.CONF_DHW_ENABLED: False,
        C.CONF_HEAT_PUMP_MAX_POWER: 6.0,
        C.CONF_HEAT_PUMP_MIN_POWER: 1.0,
        C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.2,
    }
    min_res = proof(min_cfg, min_cfg)
    arm(
        "clean minimal house passes outer-boundary feeds and field checks",
        min_res["oc_diff"] == [] and min_res["tp_diff"] == [] and not min_res["cap_diff"]
        and min_res["http_post_calls"] > 0 and min_res["http_get_calls"] > 0
        and not min_res["unread_ents"],
        f"oc={min_res['oc_diff']} tp={min_res['tp_diff']} cap={min_res['cap_diff']} "
        f"post={min_res['http_post_calls']} get={min_res['http_get_calls']} ue={min_res['unread_ents']}",
    )

    min_res_2 = proof(min_cfg, min_cfg)
    arm(
        "null control: same house twice byte-identical",
        (min_res["kwh"], min_res["dhw_kwh"], min_res["max_tot"])
        == (min_res_2["kwh"], min_res_2["dhw_kwh"], min_res_2["max_tot"]),
        f"{min_res['kwh']} vs {min_res_2['kwh']}",
    )

    fault_cfg = {
        **min_cfg,
        C.CONF_FAULT_HOLD: True,
        C.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.matrix_fault",
        C.CONF_SPACE_SETPOINT_ENTITY: "number.matrix_space_sp",
        C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.matrix_pump",
    }
    fault_res = proof(fault_cfg, fault_cfg)
    arm(
        "fault_hold entity read via dict(config) is not misreported unread (Note 3)",
        C.CONF_HEAT_PUMP_FAULT_ENTITY not in fault_res["unread_ents"]
        and C.CONF_HEAT_PUMP_FAULT_ENTITY not in fault_res["unread_stored"],
        f"ue={fault_res['unread_ents']} us={fault_res['unread_stored']}",
    )

    full_cfg = {
        **min_cfg,
        C.CONF_PRICE_SOURCE: "entity",
        C.CONF_PRICE_ENTITY: "sensor.matrix_price",
        C.CONF_DHW_ENABLED: True,
        C.CONF_DHW_TANK_VOLUME: 200.0,
        C.CONF_DHW_TEMP_ENTITY: "sensor.matrix_dhw_temp",
        C.CONF_COMPRESSOR_MODULATION: "on_off",
        C.CONF_PUMP_DUTY_MODE: "control",
        C.CONF_SPACE_SETPOINT_UNIT: "return",
        C.CONF_GRID_FEE_MODE: "rules",
        C.CONF_GRID_FEE_RULES: "06:00-10:00 = 1.5",
        C.CONF_PEAK_TARIFF_ENABLED: True,
        C.CONF_PEAK_TARIFF_PRICE: 60.0,
        C.CONF_AWAY_ENABLED: True,
        C.CONF_AWAY_TEMPERATURE: 17.0,
        C.CONF_AWAY_PRESENCE_ENTITY: "person.matrix_away",
        C.CONF_QUIET_OFF_WINDOWS: "06:00-09:00",
        C.CONF_PV_ENABLED: True,
        C.CONF_PV_PEAK_KW: 5.0,
        C.CONF_PV_EXPORT_PRICE: 0.3,
        C.CONF_PRICE_RISK_LAMBDA: 0.25,
        C.CONF_COMFORT_LEARNING_ENABLED: False,
        C.CONF_WEAR_AUTOTUNE_ENABLED: False,
        C.CONF_PV_FORECAST_ENTITIES: ["sensor.matrix_pv_forecast_1"],
    }
    quiet_cfg = {
        **{k: v for k, v in full_cfg.items() if k != C.CONF_QUIET_OFF_WINDOWS},
        C.CONF_QUIET_SILENT_WINDOWS: "00:00-09:00,22:00-24:00",
        C.CONF_SILENT_MODE_FRACTION: 0.6,
        C.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.matrix_heat_pump_capacity_limited",
    }
    full_base = proof(full_cfg, full_cfg)
    arm(
        "full house clean derived fields (incl. price_risk_lambda, comfort_weight, cycling_cost)",
        full_base["oc_diff"] == [] and full_base["tp_diff"] == [] and not full_base["cap_diff"],
        f"oc={full_base['oc_diff']} tp={full_base['tp_diff']} cap={full_base['cap_diff']}",
    )
    for name, c_cfg, fault in (
        ("coord_drops_away_day", full_cfg, "drop_away_day"),
        ("coord_drops_quiet_silent_cap", quiet_cfg, "drop_quiet_silent_cap"),
        ("coord_drops_peak_tariff", full_cfg, "drop_peak_tariff"),
        ("coord_drops_pv_export_price", full_cfg, "drop_pv_export_price"),
        ("coord_drops_mode_leg_heat_min", full_cfg, "drop_mode_leg_heat_min"),
        ("coord_drops_price_risk_lambda", full_cfg, "drop_price_risk_lambda"),
    ):
        res = proof(c_cfg, c_cfg, coord_fault=fault)
        arm(
            f"control {name} caught with ec_diff=[]",
            res["refused"] and res["ec_diff"] == [] and bool(res["oc_diff"] or res["tp_diff"] or res["cap_diff"]),
            f"oc={res['oc_diff']} tp={res['tp_diff']} cap={res['cap_diff']}",
        )

    list_cfg = {
        **min_cfg,
        C.CONF_PV_FORECAST_ENTITIES: ["sensor.matrix_pv_forecast_unused"],
        C.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.matrix_room_unused"],
    }
    list_res = proof(list_cfg, list_cfg)
    arm(
        "unread list-valued entity caught with ec_diff=[]",
        list_res["refused"] and list_res["ec_diff"] == [] and C.CONF_PV_FORECAST_ENTITIES in list_res["unread_ents"],
        f"ue={list_res['unread_ents']}",
    )

    pv_cfg = {
        **min_cfg,
        C.CONF_PV_ENABLED: True,
        C.CONF_PV_PEAK_KW: 5.0,
        C.CONF_PV_EXPORT_PRICE: 0.3,
        C.CONF_HEAT_PUMP_MAX_POWER: 8.0,
        C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.25,
    }
    pv_twin = {k: v for k, v in pv_cfg.items() if k not in (C.CONF_PV_ENABLED, C.CONF_PV_PEAK_KW, C.CONF_PV_EXPORT_PRICE)}
    pv_day = _run_coordinator_cycles(pv_cfg, "summer_warm", "winter_typical", n_cycles=3, do_letgo=False, track_reads=False, feed_solar=True)
    pv_base = _run_coordinator_cycles(pv_twin, "summer_warm", "winter_typical", n_cycles=3, do_letgo=False, track_reads=False, feed_solar=True)
    arm(
        "own_solar on sunny climate feeds PV surplus through outer boundary",
        (pv_day["pv_surplus_kwh"] or 0.0) > 0.0 and (pv_base["pv_surplus_kwh"] or 0.0) == 0.0,
        f"pv_surplus={pv_base['pv_surplus_kwh']} -> {pv_day['pv_surplus_kwh']}",
    )

    pt_cfg = {
        **min_cfg,
        C.CONF_PEAK_TARIFF_ENABLED: True,
        C.CONF_PEAK_TARIFF_PRICE: 60.0,
        C.CONF_HEAT_PUMP_MAX_POWER: 8.0,
        C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.25,
    }
    pt_twin = {k: v for k, v in pt_cfg.items() if k not in (C.CONF_PEAK_TARIFF_ENABLED, C.CONF_PEAK_TARIFF_PRICE)}
    pt_day = _run_coordinator_cycles(pt_cfg, "winter_cold", "winter_typical", n_cycles=3, do_letgo=False, track_reads=False, seed_peaks=[1.5, 1.5, 1.5])
    pt_base = _run_coordinator_cycles(pt_twin, "winter_cold", "winter_typical", n_cycles=3, do_letgo=False, track_reads=False, seed_peaks=[1.5, 1.5, 1.5])
    arm(
        "power_tariff with seeded monthly peaks changes plan (twin -> day)",
        (pt_day["kwh"], pt_day["max_tot"]) != (pt_base["kwh"], pt_base["max_tot"]),
        f"kwh={pt_base['kwh']}->{pt_day['kwh']} max={pt_base['max_tot']}->{pt_day['max_tot']}",
    )

    steps = [NOW + timedelta(minutes=15 * k) for k in range(96)]
    solved = SimpleNamespace(timestamps=steps, power_schedule=[float(k % 7) for k in range(96)])
    shown = dict(zip(steps, solved.power_schedule))
    arm("the published plan is known by its powers, also where a slow machine kept the first steps of the last one",
        _is_published(solved, shown) and _is_published(solved, {**shown, **dict.fromkeys(steps[:4], 9.0)})
        and not _is_published(solved, dict.fromkeys(steps, 1.0)) and not _is_published(solved, {}))
    tiles = _run_coordinator_cycles({**pt_twin, C.CONF_PRICE_TILES_ENABLED: True}, "winter_cold", "winter_typical", n_cycles=2, do_letgo=False, track_reads=False)
    arm("a house whose cycle ends on a what-if solve is judged by the plan it published", len(tiles["solve_s"]) > 2 and not tiles["plan_faults"],
        f"{len(tiles['solve_s'])} solves, {tiles['plan_faults']}")

    cool = check_cooling_all()
    arm("cooling 8/8 spellings hold+resume and return_heating", cool["ok"], json.dumps(cool))

    _, _, old_mod = _top_level_symbol_map("CONST = 1\ndef f():\n    return 1\n")
    _, _, new_mod = _top_level_symbol_map("CONST = 2\ndef f():\n    return 1\n")
    _, _, same_mod = _top_level_symbol_map("CONST = 1\ndef f():\n    return 2\n")
    cls_old_fn, _, cls_old_mod = _top_level_symbol_map("class Foo:\n    BAR = 1\n    def m(self):\n        return 1\n")
    cls_new_fn, _, cls_new_mod = _top_level_symbol_map("class Foo:\n    BAR = 2\n    def m(self):\n        return 1\n")
    cls_m_fn, _, cls_m_mod = _top_level_symbol_map("class Foo:\n    BAR = 1\n    def m(self):\n        return 2\n")
    arm("module-constant edit triggers all-houses rule", old_mod != new_mod and old_mod == same_mod)
    arm(
        "class-constant edit triggers all-houses rule without affecting method-only diff",
        cls_old_mod != cls_new_mod and cls_old_fn == cls_new_fn and cls_old_mod == cls_m_mod and cls_old_fn != cls_m_fn,
    )
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        from throwaway_git import throwaway_git_init
        throwaway_git_init(td_p, "-q")
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=td_p, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=td_p, check=True)
        (td_p / "tests").mkdir()
        (td_p / "custom_components" / "heatpump_optimizer").mkdir(parents=True)
        (td_p / "tests" / "setup_outcomes.py").write_text("X = 1\n")
        (td_p / "custom_components" / "heatpump_optimizer" / "mod.py").write_text("class C:\n    K = 1\n")
        subprocess.run(["git", "add", "."], cwd=td_p, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "base"], cwd=td_p, check=True)
        (td_p / "tests" / "setup_outcomes.py").write_text("X = 2\n")
        subprocess.run(["git", "commit", "-q", "-am", "edit-so"], cwd=td_p, check=True)
        ra_so, _, _ = diff_changed_symbols("HEAD~1", td_p)
        (td_p / "tests" / "setup_outcomes.py").write_text("X = 1\n")
        (td_p / "custom_components" / "heatpump_optimizer" / "mod.py").write_text("class C:\n    K = 2\n")
        subprocess.run(["git", "commit", "-q", "-am", "edit-cls"], cwd=td_p, check=True)
        ra_cls, _, _ = diff_changed_symbols("HEAD~2", td_p)
        arm("diff_changed_symbols treats setup_outcomes.py and class constant edits as reaches_all", ra_so and ra_cls)
        # Moving base_ref editing module constant X must not make a branch editing only f() return reaches_all.
        (td_p / "custom_components" / "heatpump_optimizer" / "mod.py").write_text("X = 1\ndef f():\n    return 1\n")
        subprocess.run(["git", "commit", "-q", "-am", "mb"], cwd=td_p, check=True)
        subprocess.run(["git", "branch", "-f", "moved_base"], cwd=td_p, check=True)
        subprocess.run(["git", "checkout", "-q", "-b", "feat"], cwd=td_p, check=True)
        (td_p / "custom_components" / "heatpump_optimizer" / "mod.py").write_text("X = 1\ndef f():\n    return 2\n")
        subprocess.run(["git", "commit", "-q", "-am", "feat-f"], cwd=td_p, check=True)
        subprocess.run(["git", "checkout", "-q", "moved_base"], cwd=td_p, check=True)
        (td_p / "custom_components" / "heatpump_optimizer" / "mod.py").write_text("X = 2\ndef f():\n    return 1\n")
        subprocess.run(["git", "commit", "-q", "-am", "base-x"], cwd=td_p, check=True)
        subprocess.run(["git", "checkout", "-q", "feat"], cwd=td_p, check=True)
        ra_mb, fn_mb, _ = diff_changed_symbols("moved_base", td_p)
        arm(
            "diff_changed_symbols uses merge-base when base_ref moves ahead",
            not ra_mb and fn_mb == {f"{REPO_PREFIX}mod.py:f"},
            f"ra={ra_mb} fn={sorted(fn_mb)}",
        )

    real_known = dict(KNOWN_RED)
    try:
        KNOWN_RED.clear()
        KNOWN_RED[("h", "over_max=")] = 1
        arm("a known red is no failure, any other fault is, and so is a known red that is gone",
            split_known("h", ["over_max=1.2"]) == ([], ["over_max=1.2 (#1)"])
            and split_known("h", ["over_max=1.2", "refused"])[0] == ["refused"]
            and split_known("h", []) == (["known red no longer: 'over_max=' (#1)"], [])
            and split_known("other", ["over_max=1.2"]) == (["over_max=1.2"], []))
    finally:
        KNOWN_RED.clear()
        KNOWN_RED.update(real_known)
    c4942 = check_combi_cap_4942((6,))
    arm("combi_4942 coordinator-driven cap <= 3.0 kW", c4942["ok"], json.dumps(c4942))

    idle, flat, busy = ({"tier": "synthetic_breadth", "kwh": k, "dhw_kwh": 0.0, "saturated": k > 9} for k in (0.0, 10.0, 5.0))
    arm("a generated house that idles or runs flat out is named, a hand-made one and a working one are compared",
        [says_nothing(x) for x in (idle, flat, busy, {**busy, "cold_rerun": idle}, {**idle, "tier": REALISTIC_COMMON})]
        == ["idle all day", "flat out all day", None, "idle all day", None])

    def day_rows(*totals: float) -> list[dict[str, Any]]:
        return [{"day": {"id": "h", "arm": arm, "feature": "CONF_X", "score": {"finite": True, "total": total}}}
                for arm, total in zip(DAY_ARMS, totals)]
    arm("a feature that costs more on than off is red, and not within what a moved price gives",
        list(judge_days(day_rows(10.0, 10.1, 9.5, 9.6))) == ["day h"] and not judge_days(day_rows(10.0, 10.1, 9.5, 10.05))
        and not judge_days(day_rows(10.0, 10.0, 11.0, 11.0)))

    warm = {C.CONF_MIN_TEMP: 20.0, C.CONF_COMFORT_TEMP_DAY: 21.5, C.CONF_DAY_START_HOUR: 6, C.CONF_DAY_START_HOUR_WEEKEND: 9}
    saturday = [datetime(2026, 1, 17, hour, tzinfo=timezone.utc) for hour in range(24)]
    asks = [stored_band(warm, at, float("inf")) for at in saturday]
    arm("the band is read off the stored figures, a weekend's before a weekday's, and an empty house's under both",
        asks[8] == (19.5, 19.5, 23.0) and asks[9] == (20.0, 21.5, 23.0) and stored_band(warm, saturday[9] - timedelta(days=1), 17.0) == (17.0, 17.0, 23.0),
        f"{asks[8:10]}")
    held = tuple(np.array(track) for track in zip(*((target, low, high) for low, target, high in asks)))
    arm("a band held as asked is no fault, also where a guard holds a room warmer; 1 K colder and an hour late are",
        not band_faults(warm, float("inf"), saturday, held) and not band_faults(warm, float("inf"), saturday, (held[0], held[1] + 1.0, held[2]))
        and len(band_faults(warm, float("inf"), saturday, (held[0], held[1] - 1.0, held[2]))) == 2
        and bool(band_faults(warm, float("inf"), saturday, tuple(np.roll(track, 1) for track in held))))
    lows, full, rests = {"r": [20.0] * 24}, np.full(24, 5.0), np.full(24, 1.0)
    arm("a room under its minimum is a fault unless the pump gave all it may",
        len(cold_rooms({"r": [19.0] * 24}, lows, rests, full, saturday)) == 1 and not cold_rooms({"r": [19.0] * 24}, lows, full, full, saturday)
        and not cold_rooms({"r": [19.8] * 24}, lows, rests, full, saturday) and not cold_rooms({"r": [19.0] * 24}, lows, rests * 0, full * 0, saturday))
    needed = np.array([45.0 if asked_windows({}, at) else 20.0 for at in saturday])
    arm("hot water is wanted in the stored windows, and a plan for three hours later is refused",
        sorted({at.hour for at in saturday if asked_windows({}, at)}) == [6, 7, 8, 17, 18, 19, 20, 21]
        and not hot_water_hours({}, needed, saturday) and bool(hot_water_hours({}, np.roll(needed, 3), saturday)))
    rules = {C.CONF_GRID_FEE_MODE: grid_fee.MODE_RULES, C.CONF_GRID_FEE_RULES: "06:00-10:00 = 1.5, 9:00-20:00 = 0.5", C.CONF_GRID_FEE_FIXED: 0.1}
    fees = [stored_fee(rules, at) for at in saturday]
    arm("a fee is the stored rules' by the clock, and a plan priced an hour late is refused",
        np.allclose([fees[5], fees[8], fees[10], fees[20]], [0.1, 1.6, 0.6, 0.1]) and not wrong_prices(fees, full, rests * 0, fees, saturday)
        and bool(wrong_prices(np.roll(fees, 1), full, rests * 0, fees, saturday)))
    dt_util.DEFAULT_TIME_ZONE = ZoneInfo("Europe/Stockholm")
    try:
        lengths = [len(_quarters(datetime(2026, month, day, 17, tzinfo=timezone.utc), 1)) for month, day in ((3, 28), (10, 24), (1, 15))]
    finally:
        dt_util.DEFAULT_TIME_ZONE = ZONE
    arm("the price day is 92 quarters in spring, 100 in autumn", lengths == [92, 100, 96], str(lengths))
    gaps = " ".join(not_covered([{"read": ["a"], "unread": [], "idle": [], "commanded": [], "reached": [], "day": None}]))
    arm("what no house stores is named from the settings there are, and a device that no setting names is",
        C.CONF_COMFORT_TEMP_NIGHT_WEEKEND in gaps and C.CONF_ECL110_COMMAND_TOPIC in gaps and house_devices.NIGHT_REGISTERS in gaps)
    arm("a command to what no setting names is told from one to a device",
        house_devices.commanded({C.CONF_VVC_PUMP_ENTITY: "switch.loop"}, ["switch.loop", "light.hall", "number.hp_night_mode_end_hour"])
        == ({C.CONF_VVC_PUMP_ENTITY, house_devices.NIGHT_REGISTERS}, ["light.hall"]))

    with ReachRecorder(ROOT) as rr:
        _ = TM.ThermalParameters.from_config(min_cfg)
    with ReachRecorder(ROOT) as rr2:
        _ = TM.ThermalParameters.from_config(min_cfg)
    arm("ReachRecorder captures repo Python functions", any("thermal_model.py" in h for h in rr.hits), f"hits={len(rr.hits)}")
    arm("ReachRecorder consecutive runs keep PY_START active (restart_events)", rr2.hits == rr.hits and len(rr2.hits) > 0, f"r1={len(rr.hits)} r2={len(rr2.hits)}")

    clean_out = {
        "id": "clean_test",
        "tier": REALISTIC_COMMON,
        "day": "ordinary",
        "stress_axes": [],
        "axis_a": "one zone, no tank",
        "axis_b": ["dhw_none"],
        "config_exercised_only": [],
        "refused": False, "finite": True, "over_max": 0.0, "over_cap": -0.5,
        "form_errors": [], "settle_src": "plant",
        "owner_one_number": {
            "total": 10.0, "bill": 9.0, "grid_energy_cost": 9.0, "pv_opp_cost": 0.0,
            "peak_cost": 0.0, "source_fuel_cost": 0.0, "fuel_cost": 0.0,
            "comfort_terms": 2.0, "end_heat_value": 1.0, "finite": True,
        },
        "plant_check": {
            "missed_hw_h": 0.0, "plan_max_buf_c": 55.0, "plant_max_buf_c": 55.0, "buffer_max_temp": 70.0,
            "dhw_floor_min_c": 48.0, "dhw_floor_target_c": 45.0, "dhw_floor_violated": False,
        },
        "cold_rerun": {"refused": False, "finite": True, "over_max": 0.0, "over_cap": None, "settle_src": "plant"},
        "twin": {
            "confound_keys": [], "settle_src": "plant", "changed_kwh": True, "changed_writes": False,
            "twin_res": {"refused": False, "finite": True, "over_max": 0.0, "over_cap": None},
        },
    }
    arm("_house_failure_reasons accepts clean house", _house_failure_reasons(clean_out) == [])
    for bad_label, bad_patch in (
        ("finite_false", {"finite": False}),
        ("finite_none", {"finite": None}),
        ("over_max", {"over_max": 0.25}),
        ("over_cap", {"over_cap": 0.25}),
        ("settle_fallback", {"settle_src": "fallback:ValueError"}),
        ("cold_over_max", {"cold_rerun": {**clean_out["cold_rerun"], "over_max": 0.5}}),
        ("cold_settle", {"cold_rerun": {**clean_out["cold_rerun"], "settle_src": "fallback:RuntimeError"}}),
        ("twin_finite", {"twin": {**clean_out["twin"], "twin_res": {**clean_out["twin"]["twin_res"], "finite": False}}}),
        ("twin_over_max", {"twin": {**clean_out["twin"], "twin_res": {**clean_out["twin"]["twin_res"], "over_max": 0.1}}}),
    ):
        arm(f"_house_failure_reasons catches {bad_label}", bool(_house_failure_reasons({**clean_out, **bad_patch})))

    arm("_realistic_failure_reasons accepts clean realistic house", _realistic_failure_reasons(clean_out) == [])
    for bad_label, bad_patch in (
        ("missed_hw", {"plant_check": {**clean_out["plant_check"], "missed_hw_h": 0.25}}),
        ("dhw_floor", {"plant_check": {**clean_out["plant_check"], "dhw_floor_violated": True}}),
        ("buf_over_max", {"plant_check": {**clean_out["plant_check"], "plan_max_buf_c": 75.0}}),
        ("owner_nonfinite", {"owner_one_number": {**clean_out["owner_one_number"], "finite": False}}),
        ("owner_unreconciled", {"owner_one_number": {**clean_out["owner_one_number"], "total": 99.0}}),
        ("owner_bill_unreconciled", {"owner_one_number": {**clean_out["owner_one_number"], "fuel_cost": 5.0}}),
        ("common_learner_on", {"config_exercised_only": ["CONF_SYSID_ENABLED"]}),
        ("edge_zero_stress", {"tier": REALISTIC_EDGE, "stress_axes": []}),
        ("edge_three_stress", {"tier": REALISTIC_EDGE, "stress_axes": ["a", "b", "c"]}),
        ("dearer_by_its_own_bill", {"day": "power_tariff", "twin": {**clean_out["twin"], "by_the_house": [12.0, 11.0]}}),
        ("cold_in_the_plan", {"plan_faults": ["cold in the plan: the room"]}),
        ("twin_inactive", {"day": "away", "twin": {**clean_out["twin"], "changed_kwh": False, "changed_writes": False}}),
    ):
        arm(f"_realistic_failure_reasons catches {bad_label}", bool(_realistic_failure_reasons({**clean_out, **bad_patch})))

    u_cfg = {
        **min_cfg,
        C.CONF_TOPOLOGY_LAYOUT: C.TOPOLOGY_SINGLE_TANK_VALVE,
        C.CONF_MIXING_VALVE_MODE: "manual",
        C.CONF_BUFFER_TANK_VOLUME: 500.0,
        C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.u_buf",
        C.CONF_DHW_ENABLED: True,
        C.CONF_DHW_TANK_VOLUME: 200.0,
        C.CONF_DHW_TEMP_ENTITY: "sensor.u_dhw",
        C.CONF_AWAY_TEMPERATURE: 16.5,
    }
    from dataclasses import replace as dc_replace
    u_p = TM.ThermalParameters.from_config(u_cfg)
    u_oc = dc_replace(OptimizationConfig.from_mapping(u_cfg), time_step_minutes=30)
    u_opt = HeatPumpOptimizer(TM.ThermalModel(u_p), u_oc)
    u_ts = [NOW + timedelta(minutes=30 * i) for i in range(4)]
    u_inp = SimpleNamespace(limits=SimpleNamespace(min_temp_margins=None, min_temp_floors=None))
    u_px = np.full(96, 1.0, dtype=float)
    u_base_res = SimpleNamespace(
        power_schedule=[1.0, 1.0, 1.0, 1.0],
        dhw_power_schedule=[0.0, 0.0, 0.0, 0.0],
        source_kw_schedule=None,
        timestamps=u_ts,
        room_temp_trajectory=[21.0, 21.0, 21.0, 21.0, 21.0],
        upper_temp_trajectory=None,
        lower_temp_trajectory=None,
        buffer_temp_trajectory=[45.0, 45.0, 45.0, 45.0, 45.0],
        dhw_temp_trajectory=[50.0, 50.0, 50.0, 50.0, 50.0],
        deferred_energy_cost=0.0,
        dhw_breach_cost=0.0,
        pv_surplus=None,
        fuel_cost={},
        source_fuel_cost=None,
    )
    u_src_res = SimpleNamespace(**{**u_base_res.__dict__, "source_fuel_cost": 50.0, "fuel_cost": {}})
    u_both_res = SimpleNamespace(**{**u_base_res.__dict__, "source_fuel_cost": 50.0, "fuel_cost": {C.HYBRID_SOURCE: 50.0, "wood": 12.0}})
    sc_none = compute_owner_one_number(u_cfg, u_opt, u_inp, u_base_res, u_px)
    sc_src = compute_owner_one_number(u_cfg, u_opt, u_inp, u_src_res, u_px)
    sc_both = compute_owner_one_number(u_cfg, u_opt, u_inp, u_both_res, u_px)
    arm(
        "compute_owner_one_number includes source_fuel_cost without double-counting",
        sc_none is not None and sc_src is not None and sc_both is not None
        and sc_none["fuel_cost"] == 0.0 and sc_none["source_fuel_cost"] == 0.0
        and abs((sc_src["bill"] - sc_none["bill"]) - 50.0) < 1e-6
        and abs((sc_src["total"] - sc_none["total"]) - 50.0) < 1e-6
        and sc_both["source_fuel_cost"] == 50.0 and sc_both["fuel_cost"] == 62.0,
        f"none={sc_none and sc_none['bill']} src={sc_src and sc_src['bill']} both={sc_both and sc_both['fuel_cost']}",
    )
    u_init = TM.ThermalState(
        room_temperature=18.5, slab_temperature=21.0, outdoor_temperature=-5.0,
        dhw_temperature=50.0, dhw_hours_since_legionella=10.0,
        upper_floor_temperature=18.5, lower_floor_temperature=18.5, buffer_tank_temperature=42.0,
    )
    u_plant_res = SimpleNamespace(**{**u_base_res.__dict__, "source_kw_schedule": [4.0, 4.0, 4.0, 4.0]})
    pc_unit = check_plant_and_dhw_floor(
        u_cfg, u_p, "winter_cold", u_plant_res, opt=u_opt, away_active=True, initial_state=u_init,
    )
    arm(
        "check_plant_and_dhw_floor wires source_kw, step_minutes, away target, and aligned initial_state",
        pc_unit["source_kw_sum"] == 16.0
        and pc_unit["step_minutes"] == 30
        and pc_unit["aligned_start"] is True
        and pc_unit["target_c"] == 16.5
        and pc_unit["plant_max_buf_c"] <= 70.0,
        json.dumps(pc_unit),
    )

    k_cfg = {
        **{k: v for k, v in u_cfg.items() if k != C.CONF_DHW_TEMP_ENTITY},
        C.CONF_COMBI_STORE: C.COMBI_STORE_LAYERED, C.CONF_COMBI_DHW_EFFECTIVENESS: 0.85,
    }
    k_p = TM.ThermalParameters.from_config(k_cfg)
    k_init = dc_replace(u_init, room_temperature=21.0, dhw_temperature=54.0, buffer_tank_temperature=35.0)
    k_missed = {
        name: check_plant_and_dhw_floor(k_cfg, k_p, "winter_cold", SimpleNamespace(**{
            **u_base_res.__dict__,
            "timestamps": [NOW + timedelta(minutes=15 * i) for i in range(96)],
            "power_schedule": [space] * 96, "dhw_power_schedule": [hot] * 96,
            "buffer_temp_trajectory": [35.0] * 97, "dhw_temp_trajectory": [54.0] * 97,
        }), initial_state=k_init)["missed_hw_h"]
        for name, space, hot in (("charged", 2.0, 0.6), ("left_out", 2.0, 0.0), ("left_out_room_heat", 8.0, 0.0))
    }
    arm(
        "a combi plan without its hot-water charge misses hot water, whatever the room heat",
        k_p.one_store and k_missed["charged"] == 0.0 and k_missed["left_out"] > 1.0 and k_missed["left_out_room_heat"] > 1.0,
        json.dumps(k_missed),
    )

    curated_data = load_curated_fixtures(ROOT)
    cur_houses = curated_data["houses"]
    cur_refused = curated_data["refused"]
    cur_kinds = {house_kind(TM.ThermalParameters.from_config(h["config"])) for h in cur_houses}
    arm("a hand-made house of every kind there is, and a kind that lost its last house is named",
        not unswept_kinds(cur_kinds) and unswept_kinds(cur_kinds - {"zone groups, a tank"}) == ["zone groups, a tank"],
        f"no house of: {unswept_kinds(cur_kinds)}")
    cur_ids = [h["id"] for h in cur_houses]
    cur_unknown = sorted({k for h in cur_houses for k in h["config"]} - KNOWN)
    cur_form_errs = {h["id"]: asyncio.run(M.run_config_validators(dict(h["config"]))) for h in cur_houses}
    cur_form_bad = {k: v for k, v in cur_form_errs.items() if v}
    arm(
        "all curated fixtures have unique ids, known keys, and zero form errors",
        len(cur_ids) == len(set(cur_ids)) and not cur_unknown and not cur_form_bad,
        f"dups={len(cur_ids) - len(set(cur_ids))} unknown={cur_unknown} form_bad={cur_form_bad}",
    )
    common_ok = all(
        all(not h["config"].get(getattr(C, sw), False) for sw in LEARNER_OR_TRIGGER_SWITCHES)
        for h in cur_houses if h["tier"] == REALISTIC_COMMON
    )
    edge_ok = all(1 <= len(h.get("stress_axes") or []) <= 2 for h in cur_houses if h["tier"] == REALISTIC_EDGE)
    arm("realistic:common has all 25 learner/trigger switches OFF", common_ok)
    arm("realistic:edge-case declares 1-2 stress_axes", edge_ok)

    axis_b_seen = set()
    for h in cur_houses:
        tx = classify_house(h["config"], climate=h["climate"], day=h["day"])
        axis_b_seen.update(tx["axis_b"])
    layouts = {f"layout:{key}" for key, layout in topology.LAYOUTS.items() if layout.selectable}
    arm("every layout the forms offer stands in a hand-made house", layouts <= axis_b_seen, f"missing={sorted(layouts - axis_b_seen)}")
    arm(
        "taxonomy Axis B covers core hardware tags",
        {"dhw_none", "dhw_tank", "dhw_combi", "dhw_exchanger", "wood_tank", "wood_coil", "hybrid", "combi_hybrid", "room_source_a", "room_source_b"} <= axis_b_seen,
        f"missing={sorted({'dhw_none','dhw_tank','dhw_combi','dhw_exchanger','wood_tank','wood_coil','hybrid','combi_hybrid','room_source_a','room_source_b'} - axis_b_seen)}",
    )

    followed = [(k, h["config"]) for k, h in enumerate(h for h in cur_houses if followable(h["config"]) is None)]
    never = {begin: {*switch_names(), *(f"day:{day}" for day in DAY_MARKS)} - {
        feature_tonight(cfg, k, night) for night in range(begin, begin + 84) for k, cfg in followed if (k + night) % DAY_EVERY == 0}
        for begin in (0, 300, 739983)}
    arm("every feature switch and special day has its turn within twelve weeks, whenever they begin", not any(never.values()), f"never: {never}")

    real_mk = make_hass_and_coord
    try:
        def _boom(*a, **kw):
            raise AssertionError("refused fixture must never start coordinator")
        globals()["make_hass_and_coord"] = _boom
        ref_res = [run_refused_fixture(fx) for fx in cur_refused]
        arm("refused fixtures match expected_refusals without coordinator", bool(ref_res) and all(r["ok"] for r in ref_res), json.dumps(ref_res))
    finally:
        globals()["make_hass_and_coord"] = real_mk

    sig_same = outcome_signature({"kwh": 5.0, "dhw_kwh": 2.0, "max_tot": 3.0, "cycles": [(0.1, 1, 2)], "status": "ok"})
    suspects_hit = detect_suspect_identical([
        {"id": "a", "config_hash": "cfg1", "outcome_sig": sig_same},
        {"id": "b", "config_hash": "cfg2", "outcome_sig": sig_same},
    ])
    suspects_null = detect_suspect_identical([
        {"id": "a1", "config_hash": "cfg1", "outcome_sig": sig_same},
        {"id": "a2", "config_hash": "cfg1", "outcome_sig": sig_same},
    ])
    suspects_refused = detect_suspect_identical([
        {"id": "r1", "tier": REFUSED_TIER, "config_hash": "cfg_r1", "outcome_sig": sig_same},
        {"id": "r2", "tier": REFUSED_TIER, "config_hash": "cfg_r2", "outcome_sig": sig_same},
    ])
    arm("SUSPECT_IDENTICAL catches distinct configs with same outcome signature", len(suspects_hit) == 1 and suspects_hit[0]["ids"] == ["a", "b"])
    arm("SUSPECT_IDENTICAL null control ignores identical config duplicates", suspects_null == [])
    arm("SUSPECT_IDENTICAL skips REFUSED_TIER records", suspects_refused == [])

    _, _, doc_a = _top_level_symbol_map('"""old doc"""\nX = 1\ndef f():\n    """old"""\n    return 1\n')
    _, _, doc_b = _top_level_symbol_map('"""new doc"""\nX = 1\ndef f():\n    """new"""\n    return 1\n')
    fn_a, _, _ = _top_level_symbol_map('def f():\n    """old"""\n    return 1\n')
    fn_b, _, _ = _top_level_symbol_map('def f():\n    """new"""\n    return 1\n')
    _, _, tc_a = _top_level_symbol_map("from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    import foo\nX = 1\n")
    _, _, tc_b = _top_level_symbol_map("from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    import bar\nX = 1\n")
    _, _, imp_a = _top_level_symbol_map("import math\nX = 1\n")
    _, _, imp_b = _top_level_symbol_map("import json\nX = 1\n")
    arm("AST diff ignores module/function docstring edits", doc_a == doc_b and fn_a == fn_b)
    arm("AST diff ignores TYPE_CHECKING block edits", tc_a == tc_b)
    arm("AST diff keeps runtime import edits conservative (reaches_all)", imp_a != imp_b)

    with tempfile.TemporaryDirectory() as td:
        td_b = Path(td) / "dev" / "audit" / "config"
        td_b.mkdir(parents=True)
        (td_b / "bundles.json").write_text(json.dumps({"bundles": []}))
        items_miss, status_miss = load_described_installs(Path(td))
        (td_b / "bundles.json").write_text(json.dumps({
            "bundles": [],
            "described": [{"install": "syn-1", "config": {"dhw_tank_volume": 300.0, "buffer_tank_temp_entity": True}}],
        }))
        items_ok, status_ok = load_described_installs(Path(td))
        built_desc = described_install_to_config(items_ok[0]) if items_ok else {}
        arm("load_described_installs returns PENDING_PREREQ when missing", items_miss == [] and status_miss == "PENDING_PREREQ")
        arm(
            "load_described_installs parses described installs when present",
            status_ok is None and len(items_ok) == 1 and built_desc.get(C.CONF_BUFFER_TANK_TEMP_ENTITY, "").startswith("sensor."),
        )

    _, _, spec_p = M.load_population()
    row0 = {
        "layout": "no_valve",
        "mixing_valve_mode": "none",
        "two_zone_mode": "single",
        "hot_water": "none",
        "buffer": "absent",
        "climate": "winter_cold",
        "day": "ordinary",
        "house_size": "default",
        "price_shape": "winter_typical",
    }
    mini_cur = cur_houses[:2]
    art_v2 = build_reach_artifact(
        [row0],
        [{"i": 0, "cpu_s": 1.0, "axis_a": "one zone, no tank", "axis_b": ["dhw_none"], "funcs": [f"{REPO_PREFIX}tariff.py:peak_cost"]}],
        mini_cur,
        [
            {"id": mini_cur[0]["id"], "tier": mini_cur[0]["tier"], "axis_a": "one zone, no tank", "axis_b": ["dhw_none"], "cpu_s": 1.0, "funcs": [f"{REPO_PREFIX}tariff.py:peak_cost"]},
            {"id": mini_cur[1]["id"], "tier": mini_cur[1]["tier"], "axis_a": "one zone, a tank", "axis_b": ["dhw_tank"], "cpu_s": 1.0, "funcs": [f"{REPO_PREFIX}other.py:fn"]},
        ],
    )
    plan4 = select_pr_jobs(art_v2, mini_cur, reaches_all=False, changed_funcs={f"{REPO_PREFIX}tariff.py:peak_cost"}, budget_s=300.0)
    plan_fb = select_pr_jobs(None, mini_cur, reaches_all=False, changed_funcs={f"{REPO_PREFIX}tariff.py:peak_cost"}, budget_s=300.0)
    arm(
        "4-pass selector picks curated then breadth without exceeding budget",
        plan4["passes"]["pass1"] == 1 and plan4["passes"]["pass3"] == 1 and plan4["reached"] == 2,
        json.dumps(plan4["passes"]),
    )
    few = [len(select_pr_jobs(art_v2, mini_cur, reaches_all=True, changed_funcs=set(), budget_s=b)["jobs"]) for b in (0.5, 1.5, 2.5)]
    arm("the selector stays inside its seconds, also with its first house", few == [0, 1, 2], str(few))
    arm("missing reach artifact falls back directly to curated houses", len(plan_fb["jobs"]) == len(mini_cur) and all(j["kind"] == "curated" for j in plan_fb["jobs"]))
    art_gen = build_reach_artifact(
        [row0],
        [{"i": 0, "cpu_s": 1.0, "axis_a": "one zone, no tank", "axis_b": sorted(GENERIC_AXIS_B_TAGS), "funcs": [f"{REPO_PREFIX}tariff.py:peak_cost"]}],
        mini_cur,
        [
            {"id": mini_cur[0]["id"], "tier": mini_cur[0]["tier"], "axis_a": "one zone, no tank", "axis_b": sorted(GENERIC_AXIS_B_TAGS), "cpu_s": 1.0, "funcs": [f"{REPO_PREFIX}other.py:fn"]},
            {"id": mini_cur[1]["id"], "tier": mini_cur[1]["tier"], "axis_a": "one zone, a tank", "axis_b": sorted(GENERIC_AXIS_B_TAGS | {"dhw_tank"}), "cpu_s": 1.0, "funcs": [f"{REPO_PREFIX}other.py:fn"]},
        ],
    )
    plan_gen = select_pr_jobs(art_gen, mini_cur, reaches_all=False, changed_funcs={f"{REPO_PREFIX}tariff.py:peak_cost"}, budget_s=300.0)
    arm(
        "Pass 2 skips generic Axis B tags so breadth-only hit does not pull unrelated curated houses",
        plan_gen["passes"]["pass1"] == 0 and plan_gen["passes"]["pass2"] == 1 and plan_gen["passes"]["pass3"] == 1
        and all(j["id"] != mini_cur[1]["id"] for j in plan_gen["jobs"]),
        json.dumps({"passes": plan_gen["passes"], "ids": [j["id"] for j in plan_gen["jobs"]]}),
    )

    real_m_houses = M.houses
    real_m_load_pop = M.load_population
    real_m_house_cfg = M.house_config
    real_diff_syms = diff_changed_symbols
    real_run_house = run_house
    real_run_curated = run_curated_house
    real_load_cur = load_curated_fixtures
    real_pass0 = run_pass0_probes
    real_c24 = check_combi_24h_lane
    real_c42 = check_combi_cap_4942
    real_c39 = check_combi_step_size_4939_4941
    real_cool, real_day = check_cooling_all, run_day
    try:
        with tempfile.TemporaryDirectory() as td:
            rm_path = Path(td) / "reach.json"
            rm_path.write_text(json.dumps(art_v2))
            loaded_ok, err_ok = load_reach_artifact(rm_path, mini_cur)
            _, err_stale = load_reach_artifact(rm_path, cur_houses[:1])
            arm("load_reach_artifact validates catalog_hash and flags stale hash", loaded_ok is not None and err_ok is None and err_stale == "catalog_hash_mismatch")

            base_hash = compute_catalog_hash([row0], mini_cur)
            for field_name, bad_val in (
                ("climate", "summer_warm"),
                ("price_shape", "winter_extreme"),
                ("day", "away"),
                ("house_size", "max"),
                ("zone", "Asia/Kolkata"),
                ("start", "2026-03-28T18:00"),
                ("stress_axes", ["mutated_axis"]),
            ):
                mut_cur = [{**mini_cur[0], field_name: bad_val}, *mini_cur[1:]]
                mut_hash = compute_catalog_hash([row0], mut_cur)
                _, err_mut = load_reach_artifact(rm_path, mut_cur)
                arm(
                    f"catalog_hash rejects curated {field_name} mutation",
                    mut_hash != base_hash and err_mut == "catalog_hash_mismatch",
                    f"err={err_mut}",
                )

            for bad_label, bad_art in (
                ("schema_version_999", {**art_v2, "schema_version": 999}),
                ("schema_version_str", {**art_v2, "schema_version": str(REACH_SCHEMA_VERSION)}),
                ("missing_curated", {k: v for k, v in art_v2.items() if k != "curated"}),
                ("non_list_curated", {**art_v2, "curated": {}}),
                ("empty_curated", {**art_v2, "curated": []}),
            ):
                bad_path = Path(td) / f"bad_{bad_label}.json"
                bad_path.write_text(json.dumps(bad_art))
                loaded_bad, err_bad = load_reach_artifact(bad_path, mini_cur)
                arm(
                    f"load_reach_artifact rejects {bad_label}",
                    loaded_bad is None and err_bad == "invalid_schema",
                    f"err={err_bad}",
                )

            seen_sel: list[str] = []

            def _spy_run_house(index, row, sp, *, do_twin=True):
                seen_sel.append(f"breadth_{index}")
                return {**clean_out, "i": index, "id": f"breadth_{index:03d}", "config_hash": f"bh_{index}", "outcome_sig": f"os_b_{index}"}

            def _spy_run_cur(entry, *, do_twin=True):
                seen_sel.append(str(entry["id"]))
                return {**clean_out, "id": entry["id"], "config_hash": f"ch_{entry['id']}", "outcome_sig": f"os_c_{entry['id']}"}

            globals()["diff_changed_symbols"] = lambda base, repo=ROOT: (False, {f"{REPO_PREFIX}tariff.py:peak_cost"}, ["probe"])
            globals()["load_curated_fixtures"] = lambda repo=ROOT: {"houses": mini_cur, "refused": cur_refused[:1]}
            globals()["run_pass0_probes"] = lambda: []
            M.houses = lambda *a, **kw: (_ for _ in ()).throw(AssertionError("M.houses() must not run on valid materialized reach artifact or curated fallback"))
            M.load_population = lambda *a, **kw: ({}, [row0], spec_p)
            M.house_config = lambda row, sp, **kw: dict(min_cfg)
            globals()["run_house"] = _spy_run_house
            globals()["run_curated_house"] = _spy_run_cur
            globals()["run_day"] = lambda entry, arm, night: {
                **clean_out, "id": entry["id"], "arm": arm, "feature": "CONF_X", "hours": 24.0, "missed_h": 0.0, "score": {"finite": True, "total": 1.0}}

            rc_sel_map = main(["--select", "--reach-map", str(rm_path), "--diff", "HEAD", "--workers", "1"])
            arm(
                "--select with v2 reach-map runs curated+breadth without rebuilding M.houses()",
                rc_sel_map == 0 and mini_cur[0]["id"] in seen_sel and "breadth_0" in seen_sel,
                f"rc={rc_sel_map} seen={seen_sel}",
            )

            seen_sel.clear()
            rc_sel_fb = main(["--select", "--reach-map", str(Path(td) / "missing.json"), "--diff", "HEAD", "--workers", "1"])
            arm(
                "--select fallback runs curated+probes without rebuilding M.houses()",
                rc_sel_fb == 0 and set(seen_sel) == {h["id"] for h in mini_cur},
                f"rc={rc_sel_fb} seen={seen_sel}",
            )

            globals()["run_house"] = lambda index, row, sp, *, do_twin=True: {**clean_out, "over_max": 0.5, "config_hash": "fail_h", "outcome_sig": "fail_os"}
            rc_sel_fail = main(["--select", "--reach-map", str(rm_path), "--diff", "HEAD", "--workers", "1"])
            arm("--select exits non-zero when executed house fails", rc_sel_fail == 1, f"rc={rc_sel_fail}")

            M.houses = lambda *a, **kw: {"houses": [row0]}
            globals()["check_combi_24h_lane"] = lambda *a, **kw: {"ok": True}
            globals()["check_combi_cap_4942"] = lambda *a, **kw: {"ok": True}
            globals()["check_combi_step_size_4939_4941"] = lambda *a, **kw: {"ok": True}
            globals()["check_cooling_all"] = lambda *a, **kw: {"ok": True}
            rc_nightly_fail = main(["--nightly", "--workers", "1"])
            arm("--nightly exits non-zero when house fails over_max", rc_nightly_fail == 1, f"rc={rc_nightly_fail}")
            globals()["run_house"] = _spy_run_house
            night, reach_out = Path(td) / "night", Path(td) / "night-reach.json"
            for shard in range(3):
                main(["--nightly", "--workers", "1", "--shard", f"{shard}/3", "--parts", str(night)])
            merge = ["--nightly", "--merge", "--parts", str(night), "--emit-reach", str(reach_out)]
            rc_whole, whole = main(merge), load_reach_artifact(reach_out, mini_cur)
            next(night.glob("part-1-*.jsonl")).unlink()
            arm("three shards are one night, and a night that lacks a shard fails", rc_whole == 0 and main(merge) == 1, f"rc={rc_whole}")
            arm("the merged night writes a reach map a pull request can read", whole[1] is None, f"{whole[1]}")
    finally:
        M.houses = real_m_houses
        M.load_population = real_m_load_pop
        M.house_config = real_m_house_cfg
        globals()["diff_changed_symbols"] = real_diff_syms
        globals()["run_house"] = real_run_house
        globals()["run_curated_house"] = real_run_curated
        globals()["load_curated_fixtures"] = real_load_cur
        globals()["run_pass0_probes"] = real_pass0
        globals()["check_combi_24h_lane"] = real_c24
        globals()["check_combi_cap_4942"] = real_c42
        globals()["check_combi_step_size_4939_4941"] = real_c39
        globals()["check_cooling_all"] = real_cool
        globals()["run_day"] = real_day

    table, by_id = curated_data["devices"], {h["id"]: h for h in cur_houses}
    with ProcessPoolExecutor(max_workers=MAX_PR_WORKERS) as pool:
        told = {name: pool.submit(_told_wrong_worker, (by_id[house], next(iter(table[name]["states"]))))
                for name, (_rule, house) in JUDGED_BY.items()}
    for name, (rule, house) in JUDGED_BY.items():
        said = told[name].result()
        arm(f"the judge refuses a {name} told wrong", any(f.startswith(f"{rule}: ") for f in said), f"{house}: {said}")
        arm(f"and a {name} that is not handed back", any(f.startswith("release: ") for f in said), f"{house}: {said}")

    cur_by_id = {h["id"]: h for h in cur_houses}
    smoke_ids = (
        "nv_direct_nordic_winter",
        "nv_dhw_away_mild",
        "stv_small_dhw_tank",
        "stv_store_hybrid_dhw_tank",
        "stv_store_combi_hybrid",
        "two_tank_wood_store",
        "vuds_two_zone_dhw_tank",
    )
    smoke_jobs = [{"kind": "curated", "id": sid, "entry": cur_by_id[sid]} for sid in smoke_ids]
    smoke_layouts = {tag for j in smoke_jobs for tag in classify_house(j["entry"]["config"])["axis_b"]} & layouts
    arm("section 18 curated smoke covers every layout", smoke_layouts == layouts, f"missing={sorted(layouts - smoke_layouts)}")
    par_res = list(jobs_as_they_finish(smoke_jobs, spec_p, workers=MAX_PR_WORKERS))
    par_bad = [{"id": r["job_id"], "errs": r["errs"]} for r in par_res if r["errs"]]
    par_by_id = {r["job_id"]: r["out"] for r in par_res}
    hyb_out = par_by_id["stv_store_hybrid_dhw_tank"]
    cmbh_out = par_by_id["stv_store_combi_hybrid"]
    away_out = par_by_id["nv_dhw_away_mild"]
    arm(
        "ProcessPoolExecutor curated smoke passes across every layout",
        len(par_res) == len(smoke_ids) and not par_bad,
        json.dumps(par_bad),
    )
    arm(
        "hybrid curated houses include positive source_fuel_cost and source_kw_sum",
        (hyb_out["owner_one_number"]["source_fuel_cost"] > 0.0)
        and (hyb_out["plant_check"]["source_kw_sum"] > 0.0)
        and (cmbh_out["owner_one_number"]["source_fuel_cost"] > 0.0)
        and (cmbh_out["plant_check"]["source_kw_sum"] > 0.0)
        and (cmbh_out["plant_check"]["missed_hw_h"] == 0.0)
        and (cmbh_out["plant_check"]["aligned_start"] is True),
        json.dumps({
            "hyb": (hyb_out["owner_one_number"]["source_fuel_cost"], hyb_out["plant_check"]["source_kw_sum"]),
            "cmbh": (cmbh_out["owner_one_number"]["source_fuel_cost"], cmbh_out["plant_check"]["source_kw_sum"], cmbh_out["plant_check"]["missed_hw_h"], cmbh_out["plant_check"]["aligned_start"]),
        }),
    )
    arm(
        "away curated house aligns target_c and keeps comfort_pull bounded",
        away_out["plant_check"]["target_c"] == 17.0
        and away_out["owner_one_number"]["comfort_pull"] < 100.0,
        json.dumps({"target_c": away_out["plant_check"]["target_c"], "comfort_pull": away_out["owner_one_number"]["comfort_pull"]}),
    )

    if fails:
        for f in fails:
            print(f"FAIL {f}", file=sys.stderr)
        print(f"SELF-TEST failed ({len(fails)}/{arms} arms)")
        return 1
    print(f"SELF-TEST passed ({arms} arms)")
    return 0


def _select(args: argparse.Namespace) -> int:
    """A pull request's own run: Pass 0, then the houses its diff reaches, none begun after ``--budget-s``."""
    curated = load_curated_fixtures(ROOT)
    _described, desc_status = load_described_installs(ROOT)
    if desc_status:
        print(f"{desc_status} bundles.json described ({BUNDLES_REL})")
    fails = [f"pass0: {fault}" for fault in run_pass0_probes()]
    reach_data, reach_err = load_reach_artifact(args.reach_map, curated["houses"])
    reaches_all, changed_funcs, reasons = diff_changed_symbols(args.diff, ROOT)
    if reach_data is None:
        print(f"reach artifact {reach_err}; a house of each kind first, then the other hand-made ones ({reasons})")
    plan = select_pr_jobs(
        reach_data, curated["houses"], reaches_all=reaches_all, changed_funcs=changed_funcs, budget_s=args.budget_s)
    jobs = plan["jobs"]
    spec = M.load_population()[2] if any(j["kind"] == "breadth" for j in jobs) else {}
    results = list(jobs_as_they_finish(jobs, spec, workers=args.workers, seconds=args.budget_s)) if jobs else []
    late = [res["job_id"] for res in results if res.get("late")]
    ran = [res for res in results if not res.get("late")]
    print(f"reached {plan['reached']}, run {len(ran)}, left to the night {max(0, plan['reached'] - len(ran))} passes={plan['passes']}")
    if late:
        print(f"not run, the {args.budget_s:.0f} seconds were over: {', '.join(late)}")
    for res in ran:
        fails += [f"{res['kind']}={res['job_id']}: {fault}" for fault in res["errs"]]
        for fault in res["known"]:
            print(f"KNOWN RED {res['job_id']}: {fault}")
    fails += [f"SUSPECT_IDENTICAL sig={s['sig']} ids={s['ids']}" for s in detect_suspect_identical([res["out"] for res in ran if not says_nothing(res["out"])])]
    for fault in fails:
        print(f"FAIL setup_outcomes {fault}", file=sys.stderr)
    return 1 if fails else 0


def _nightly(args: argparse.Namespace) -> int:
    """One shard of the night, or what the shards' parts show together."""
    shard, shards = (int(n) for n in args.shard.split("/"))
    curated = load_curated_fixtures(ROOT)["houses"]
    built = [] if args.only else M.houses()["houses"]
    with tempfile.TemporaryDirectory() as scratch:
        parts = args.parts or Path(scratch)
        # The merge judges the night the shards ran, also after midnight.
        ran = [int(part.stem.rsplit("-", 1)[1]) for part in parts.rglob("part-*.jsonl")] if args.merge else []
        night = args.night if args.night is not None else max(ran, default=datetime.now(timezone.utc).toordinal())
        jobs = [job for job in night_jobs(built, curated, night) if args.only in (None, job["kind"])]
        if not args.merge:
            run_night(jobs[shard::shards], M.load_population()[2], parts / f"part-{shard}-{night}.jsonl", workers=args.workers)
            if shards > 1:
                return 0  # the merge judges the night
        rows = [json.loads(line) for part in sorted(parts.rglob("part-*.jsonl")) for line in part.read_text().splitlines()]
    if args.emit_reach is not None:
        args.emit_reach.parent.mkdir(parents=True, exist_ok=True)
        args.emit_reach.write_text(json.dumps(reach_of(rows, built, curated)))
    return 1 if judge_night(jobs, rows) else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Whole-house setup outcome checks and PR reach selector.")
    parser.add_argument("--self-test", action="store_true", help="Run fast deterministic self-tests.")
    parser.add_argument("--nightly", action="store_true", help="Run every check and house, or one shard of them.")
    parser.add_argument("--night", type=int, help="Which seventh of the houses live their day, and which feature is off (default: the date).")
    parser.add_argument("--only", choices=("check", "curated", "day"), help="Of the night, only these jobs.")
    parser.add_argument("--shard", default="0/1", help="I/N: every Nth job from I; with N over 1 the parts are judged by --merge.")
    parser.add_argument("--parts", type=Path, help="Folder each shard writes its rows to, a line for each finished job.")
    parser.add_argument("--merge", action="store_true", help="Judge the night from the parts in --parts; run nothing.")
    parser.add_argument("--emit-reach", type=Path, help="Write v2 sys.monitoring reach map JSON (with catalog_hash + materialized_houses).")
    parser.add_argument("--select", action="store_true", help="Run Pass 0 probes and 4-pass PR selector within budget.")
    parser.add_argument("--reach-map", type=Path, help="Path to nightly reach map JSON.")
    parser.add_argument("--diff", default="origin/main", help="Base ref for PR diff reach selection.")
    parser.add_argument("--budget-s", type=float, default=PR_BUDGET_SECONDS,
                        help="CPU seconds a pull request's houses may be planned for, and the seconds after which none begins.")
    parser.add_argument("--workers", type=int, default=MAX_PR_WORKERS, help="Processes, up to the most a runner has cores for.")
    args = parser.parse_args(argv)
    if args.select:
        return _select(args)
    if args.nightly:
        return _nightly(args)
    return run_self_test()


if __name__ == "__main__":
    sys.exit(main())

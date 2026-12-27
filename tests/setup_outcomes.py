#!/usr/bin/env python3
"""Whole-house coordinator outcome checks, copy-free read proof, and PR reach selector.

Implements Part 1 (p1) of ``R12-OWNER-SETUP-TESTS`` (design ``40810414``,
verdict ``55079a21``):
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
  ``cycling_cost`` when their learners are off, and ``fault_hold``), and
  refuses non-empty ``unread_ents`` or ``unread_stored``.
- Runs the 55-row combi 24 h lane, coordinator-driven ``#4942`` quiet-cap
  check, ``#4939``/``#4941`` step-size check, and cooling checks across all 8
  ``pump_mode.cooling_spellings()`` for both ``no_cooling_circuit`` settings.
- Emits a ``sys.monitoring`` ``PY_START`` per-house reach map artifact for the
  nightly workflow and selects PR houses rarest-first/cheapest-first within a
  5-minute budget, treating module-level constant edits and non-Python data
  files as reaching all houses.

Provisional / owed in p2 (post-D2 quiet-box measurement, verdict Notes 6, 7, 8, 11):
- Shard rule ``(house, arm, interval)`` with provisional ``120 min`` cap and
  Option A ``1/7`` nightly share (max 25 weeks rotation on ``rows3.json``) are
  NOT locked in p1; post-D2 quiet-box measurement of all 163 houses locks them.
- Timing convention for ``two_tank_4way, absent`` max single cycle uses
  ``live`` (post-cold-rerun) across all 12 ``(layout, buffer)`` cells.
- Referenced handoff refs at build time: ``handoff/r12-owner-install-replay``
  ``58a1c10d``; ``handoff/r12-owner-circulation-planning`` ``430315d2``
  (verdict ``55079a21`` cited ``c1ed98e9`` before the branch merged ``60032bc8``).
- ``house 23`` (``no_valve``, ``store``, ``hot_water=none``, ``day=quiet_hours``,
  ``CONF_HEAT_PUMP_SWITCH_ENTITY=present``, ``pump_duty_mode=off``, switch on
  in 24/48 idle cycles) stays first to inspect in p2 / post-D2.

Usage:
    PYTHONPATH=tests/hastub python3 tests/setup_outcomes.py --self-test
    PYTHONPATH=tests/hastub python3 tests/setup_outcomes.py --nightly --emit-reach PATH
    PYTHONPATH=tests/hastub python3 tests/setup_outcomes.py --select --reach-map PATH --diff BASE
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import ast  # noqa: E402
import asyncio  # noqa: E402
import copy  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import math  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
import warnings  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from collections.abc import Mapping  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import fields  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
for _p in (str(ROOT / "tests" / "hastub"), str(ROOT / "tests"), str(ROOT / "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import generality_matrix as M  # noqa: E402
import house_plant  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    away as away_mod,
    const as C,
    coordinator as cm,
    dhw_planner,
    duty_switch,
    entry_config as ec_mod,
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
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig, _dhw_shortfall_k  # noqa: E402
from heatpump_optimizer.tariff import CapacityTariff, peak_cost, peak_tariff_hours, peak_tariff_months  # noqa: E402
from profiles import prices, solve_inputs, weather  # noqa: E402

NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
PR_BUDGET_SECONDS = 300
DEFAULT_PR_WORKERS = 4
PROVISIONAL_SHARD_CAP_MINUTES = 120
NIGHTLY_SHARE = (1, 7)
CURATED_PATH = ROOT / "dev" / "audit" / "config" / "setup_curated.json"
BUNDLES_PATH = ROOT / "dev" / "audit" / "config" / "bundles.json"
WATCHED_DATA_FILES = (
    "dev/audit/config/objective.json",
    "dev/audit/config/setup_curated.json",
    "tests/setup_outcomes.py",
    "tests/house_plant.py",
    "tests/generality_matrix.py",
    "tests/harness.py",
    "tests/profiles.py",
)
WATCHED_INPUT_PREFIXES = ("tests/hastub/",)
REACH_MONITOR_TOOL_ID = 2
REPO_PREFIX = "custom_components/heatpump_optimizer/"

AXIS_A_PARTITIONS: tuple[str, ...] = (
    "no_valve",
    "single_tank_valve_small_buffer",
    "single_tank_valve_store",
    "two_tank_4way",
    "valve_upper_direct_slab",
)
REALISTIC_TIERS: tuple[str, ...] = ("realistic:common", "realistic:edge-case")
CONTRACT_REFUSED = "refused"
CONTRACT_REALISTIC = "realistic"
CONTRACT_SYNTHETIC_BREADTH = "synthetic_breadth"

KNOWN = {v for k, v in vars(C).items() if k.startswith("CONF_") and isinstance(v, str)} | {"name"}
ENTITY_KEYS = {
    v for k, v in vars(C).items()
    if k.startswith("CONF_") and isinstance(v, str) and v.endswith(("_entity", "_entities", "_sensor"))
}
RUNTIME_TP = {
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

# Known-red registry: (label, open_issue). An entry without an issue fails,
# and an entry whose check passes fails as stale.
KNOWN_RED: dict[str, int] = {}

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


# ---------------------------------------------------------------------------
# Copy-free read tracking (CopyFilter + TrackedRaw)
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Outer-boundary feeds (verdict 55079a21 Note 9)
# ---------------------------------------------------------------------------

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


def _tibber_payload(px: np.ndarray, now: datetime) -> dict[str, Any]:
    """Build a Tibber GraphQL quarter-hour payload covering yesterday..tomorrow."""
    base = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_rows = [
        {
            "startsAt": (base + timedelta(minutes=15 * q)).isoformat(),
            "total": float(px[q % len(px)]),
            "level": "NORMAL",
        }
        for q in range(96)
    ]
    tomorrow_rows = [
        {
            "startsAt": (base + timedelta(days=1, minutes=15 * q)).isoformat(),
            "total": float(px[q % len(px)]),
            "level": "NORMAL",
        }
        for q in range(96)
    ]
    return {
        "data": {
            "viewer": {
                "homes": [
                    {"currentSubscription": {"priceInfo": {"today": today_rows, "tomorrow": tomorrow_rows}}}
                ]
            }
        }
    }


def _price_entity_attrs(px: np.ndarray, now: datetime) -> dict[str, Any]:
    base = now.replace(hour=0, minute=0, second=0, microsecond=0)
    return {
        "unit_of_measurement": "SEK/kWh",
        "raw_today": [
            {"start": (base + timedelta(minutes=15 * q)).isoformat(), "value": float(px[q % len(px)])}
            for q in range(96)
        ],
        "raw_tomorrow": [
            {"start": (base + timedelta(days=1, minutes=15 * q)).isoformat(), "value": float(px[q % len(px)])}
            for q in range(96)
        ],
    }


def _open_meteo_payloads(so: np.ndarray, now: datetime, *, include_solar: bool) -> tuple[dict[str, Any], dict[str, Any]]:
    base = now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=6)
    times_15 = [(base + timedelta(minutes=15 * q)).isoformat().replace("+00:00", "Z") for q in range(288)]
    rad_15 = [float(so[q % len(so)]) if include_solar else 0.0 for q in range(288)]
    times_h = [(base + timedelta(hours=h)).isoformat().replace("+00:00", "Z") for h in range(72)]
    rad_h = [float(so[(h * 4) % len(so)]) if include_solar else 0.0 for h in range(72)]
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
    if "away_presence" in k:
        return "not_home" if away_on else "home"
    if "hybrid_source_avail" in k or "hybrid_avail" in k:
        return "on"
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
        ("stove_surf", "45"),
        ("surface", "45"),
        ("panel_power", "1.0"),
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
    return out


def _install_outer_feeds(
    hass: FakeHass,
    cfg: Mapping[str, Any],
    climate: str,
    price_shape: str,
    *,
    now: datetime = NOW,
    feed_solar: bool = False,
    away_on: bool | None = None,
) -> tuple[_FakeHttpSession, np.ndarray, np.ndarray]:
    """Wire entity states, weather.get_forecasts, and HTTP session stubs at the outer boundary."""
    ot, _, _, so = (np.asarray(x, dtype=float) for x in weather(climate, datetime(2026, 1, 15)))
    px = np.asarray(prices(price_shape, datetime(2026, 1, 15)), dtype=float)
    is_away = bool(cfg.get(C.CONF_AWAY_ENABLED, False)) if away_on is None else bool(away_on)
    for key, ids in _extract_entities(cfg).items():
        for e in ids:
            if key == C.CONF_PRICE_ENTITY:
                hass.states.set(e, FakeState(f"{px[24]:.2f}", attributes=_price_entity_attrs(px, now)))
            elif key == C.CONF_WEATHER_ENTITY:
                hass.states.set(
                    e,
                    FakeState(
                        "cloudy",
                        attributes={
                            "temperature": float(ot[24]),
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
                        _value(key, away_on=is_away) if "outdoor" not in key else f"{ot[24]:.1f}",
                        unit=_unit(key),
                    ),
                )

    weather_entity = cfg.get(C.CONF_WEATHER_ENTITY)
    h0 = now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=6)
    fc_rows = [
        {
            "datetime": (h0 + timedelta(hours=i)).isoformat(),
            "temperature": float(ot[(i * 4) % len(ot)]),
            "wind_speed": 3.0,
            "precipitation": 0.0,
            "humidity": 85.0,
            "solar_irradiance": float(so[(i * 4) % len(so)]) if feed_solar else 0.0,
        }
        for i in range(60)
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
    away_on: bool | None = None,
) -> tuple[FakeHass, cm.HeatPumpOptimizerCoordinator, _FakeHttpSession]:
    """Create ``FakeHass`` + coordinator wired with outer-boundary feeds."""
    dt_util.freeze(now)
    hass = FakeHass()
    session, _ot, _px = _install_outer_feeds(
        hass, cfg, climate, price_shape, now=now, feed_solar=feed_solar, away_on=away_on
    )
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=dict(cfg)))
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

    away_ent = ec.away_presence_entity
    away_state_obj = hass.states.get(away_ent) if away_ent else None
    away_active = bool(away_state_obj is not None and away_state_obj.state == "not_home")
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
        enabled=ec.peak_tariff_enabled,
        price_per_kw=ec.peak_tariff_price_per_kw,
        peaks_averaged=int(ec.peak_tariff_peaks_averaged),
        window_minutes=int(ec.peak_tariff_window_minutes),
        months=peak_tariff_months(ec.peak_tariff_months),
        peak_hours=peak_tariff_hours(ec.peak_tariff_hours),
        weekdays_only=ec.peak_tariff_weekdays_only,
        distinct_days=ec.peak_tariff_distinct_days,
        offpeak_factor=ec.peak_tariff_offpeak_factor,
    )
    exp_peak_price = tariff.marginal_price_per_kw
    if seed_peaks:
        n_avg = max(1, tariff.peaks_averaged)
        exp_peak_thresh = float(seed_peaks[min(n_avg, len(seed_peaks)) - 1])
    else:
        exp_peak_thresh = float("inf")

    pv_exp = ec.pv_export_price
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
        # Verdict 55079a21 Note 1: price_risk_lambda passes directly from EntryConfig.
        "price_risk_lambda": ec.price_risk_lambda,
    })
    if not ec.comfort_learning_enabled:
        exp_oc["comfort_weight"] = ec.comfort_weight
    if not ec.wear_autotune_enabled:
        exp_oc["cycling_cost"] = ec.compressor_cycling_cost

    exp_tp = {
        f: getattr(want_tp, f)
        for f in want_tp.__dataclass_fields__
        if not f.startswith("_") and f not in RUNTIME_TP
    }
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


def _run_coordinator_cycles(
    cfg: Mapping[str, Any],
    climate: str,
    price_shape: str,
    states: Mapping[str, str] | None = None,
    *,
    n_cycles: int = 3,
    do_letgo: bool = True,
    track_reads: bool = True,
    feed_solar: bool = False,
    seed_peaks: list[float] | None = None,
    coord_fault: str | None = None,
    away_on: bool | None = None,
) -> dict[str, Any]:
    """Run ``n_cycles`` at 30 min through the real coordinator with outer-boundary feeds."""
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
            from dataclasses import replace

            return real_opt_init(self, model, replace(oc, price_risk_lambda=9.99))

        HeatPumpOptimizer.__init__ = _drop_lambda

    marks: list[tuple[float, int, int]] = []
    letgo_s = 0.0
    letgo_calls = 0
    ec_diff: list[str] = []
    asked: set[str] = set()
    d = None
    hass = None
    coord = None
    session = None
    try:
        hass, coord, session = make_hass_and_coord(
            cfg, climate, price_shape, now=NOW, feed_solar=feed_solar, seed_peaks=seed_peaks, away_on=away_on
        )
        cm.async_get_clientsession = lambda _hass, verify_ssl=True: session
        open_meteo.async_get_clientsession = lambda _hass, verify_ssl=True: session
        if states:
            for key, val in states.items():
                ent = cfg.get(key)
                if ent and isinstance(ent, str):
                    hass.states.set(ent, FakeState(val, unit="°C"))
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

        async def _go() -> None:
            nonlocal d, letgo_s, letgo_calls
            await asyncio.gather(*getattr(hass, "_tasks", []))
            for k in range(n_cycles):
                dt_util.freeze(NOW + timedelta(minutes=30 * k))
                n_s = len(seen)
                m_c = len(hass.services.calls)
                t = time.process_time()
                d = await coord._async_update_data()
                for _ in range(5):
                    await asyncio.sleep(0)
                marks.append((
                    round(time.process_time() - t, 3),
                    len(seen) - n_s,
                    len(hass.services.calls) - m_c,
                ))
            if do_letgo:
                t_lg = time.process_time()
                m_lg = len(hass.services.calls)
                await coord.async_set_mode(C.MODE_OFF, refresh=False)
                await coord._async_update_data()
                await coord.async_shutdown(
                    lambda: off_restore.async_unload(hass, coord.entry, coord.effective_config, final=True)
                )
                for _ in range(5):
                    await asyncio.sleep(0)
                letgo_s = round(time.process_time() - t_lg, 3)
                letgo_calls = len(hass.services.calls) - m_lg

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
        if real_opt_init is not None:
            HeatPumpOptimizer.__init__ = real_opt_init
        dt_util.freeze(None)

    solves = [s for s in seen if s[0] == "optimize_in_process"]
    kwh = dhw_kwh = None
    finite = None
    over_max = None
    over_cap = None
    max_tot = None
    saturated = False
    status = d.get("optimization_status") if isinstance(d, dict) else None
    tp_diff: list[str] = []
    oc_diff: list[str] = []
    cap_diff = False
    pv_surplus_kwh = None
    one_number: dict[str, Any] | None = None
    dhw_shortfall_k: float | None = None
    dhw_req_shortfall_k: float | None = None
    hard_limit_errors: list[str] = []
    if coord is not None:
        pv_s = getattr(coord, "_pv_surplus", None)
        if pv_s:
            pv_surplus_kwh = round(float(np.nansum(pv_s[1])) / 4.0, 4)

    if solves and hass is not None:
        r = solves[-1][3]
        r = getattr(r, "result", r)
        r = r[0] if isinstance(r, tuple) else r
        pw = np.asarray(r.power_schedule, dtype=float)
        dhw_raw = getattr(r, "dhw_power_schedule", None)
        dq = np.asarray(dhw_raw, dtype=float) if dhw_raw is not None and len(dhw_raw) else np.zeros_like(pw)
        finite = bool(np.all(np.isfinite(pw)) and np.all(np.isfinite(dq)))
        kwh = round(float(np.nansum(pw)) / 4.0, 4)
        dhw_kwh = round(float(np.nansum(dq)) / 4.0, 4)
        p_max = float(cfg.get(C.CONF_HEAT_PUMP_MAX_POWER, C.DEFAULT_HEAT_PUMP_MAX_POWER))
        tot = pw + dq
        max_tot = round(float(np.nanmax(tot)), 4)
        over_max = round(float(np.nanmax(tot) - p_max), 4)
        saturated = bool(np.nanmean(tot) >= 0.95 * p_max)
        # Check coordinator-supplied quiet caps across every capped step (no hard-coded row index).
        last_opt, last_inputs = solves[-1][2][0], solves[-1][2][1]
        last_caps = last_inputs.limits.power_caps_extra
        if last_caps is not None:
            caps_arr = np.asarray(last_caps, dtype=float)
            mask = np.isfinite(caps_arr) & (np.arange(len(tot)) < len(caps_arr))
            if np.any(mask):
                over_cap = round(float(np.nanmax(tot[mask] - caps_arr[: len(tot)][mask])), 4)

        dhw_shortfall_k, dhw_req_shortfall_k = _evaluate_dhw_shortfall(last_opt, r)
        hard_limit_errors = _evaluate_hard_limits(last_opt, r, pw, dq, p_max, over_cap)
        one_number = compute_one_number(last_opt, last_inputs, r, cfg, hass)

        opt, inputs = solves[0][2][0], solves[0][2][1]
        exp_oc, exp_tp, exp_caps = _expected_from_stored(
            cfg, hass, len(inputs.forecast.prices), inputs.start_time, seed_peaks=seed_peaks
        )
        tp_diff = sorted(f for f, want in exp_tp.items() if not _values_equal(getattr(opt.model.params, f, None), want))
        oc_diff = sorted(f for f, want in exp_oc.items() if not _values_equal(getattr(opt.config, f, None), want))
        cap_diff = not _values_equal(inputs.limits.power_caps_extra, exp_caps)

    verified_diagram = _verified_diagram_keys(cfg)
    effective_read = read_keys | verified_diagram
    ents = _extract_entities(cfg)
    unread_ents = sorted(k for k, ids in ents.items() if any(e not in asked for e in ids))
    unread_stored = (
        sorted(k for k in cfg if k in KNOWN and k != "name" and k not in effective_read)
        if track_reads
        else []
    )
    refused = bool(
        unknown or ec_diff or tp_diff or oc_diff or cap_diff or unread_ents or unread_stored
    )
    return {
        "refused": refused,
        "unknown": unknown,
        "status": status,
        "cycles": marks,
        "letgo_s": letgo_s,
        "letgo_calls": letgo_calls,
        "solve_s": [round(s[1], 3) for s in solves],
        "kwh": kwh,
        "dhw_kwh": dhw_kwh,
        "max_tot": max_tot,
        "finite": finite,
        "over_max": over_max,
        "over_cap": over_cap,
        "saturated": saturated,
        "pv_surplus_kwh": pv_surplus_kwh,
        "one_number": one_number,
        "dhw_shortfall_k": dhw_shortfall_k,
        "dhw_req_shortfall_k": dhw_req_shortfall_k,
        "hard_limit_errors": hard_limit_errors,
        "ec_diff": ec_diff,
        "tp_diff": tp_diff,
        "oc_diff": oc_diff,
        "cap_diff": cap_diff,
        "read_keys_count": len(effective_read) if track_reads else 0,
        "verified_diagram_keys": sorted(verified_diagram),
        "unread_stored_count": len(unread_stored),
        "unread_stored": unread_stored,
        "unread_ents": unread_ents,
        "disqualified_levels": sorted(set(unread_ents) | set(unread_stored)),
        "http_post_calls": session.post_calls if session is not None else 0,
        "http_get_calls": len(session.get_urls) if session is not None else 0,
    }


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
    states, settle_src, settle_s = house_plant.settled_states(cfg, p, clim)
    res = _run_coordinator_cycles(
        cfg,
        clim,
        row["price_shape"],
        states,
        n_cycles=3,
        do_letgo=True,
        track_reads=True,
        feed_solar=feed_solar,
        seed_peaks=seed_peaks,
    )
    out: dict[str, Any] = {
        "i": index,
        "day": day,
        "hot_water": row["hot_water"],
        "buffer": row["buffer"],
        "layout": row["layout"],
        "house_size": row["house_size"],
        "orig_climate": clim,
        "climate": clim,
        "p_max": cfg[C.CONF_HEAT_PUMP_MAX_POWER],
        "dropped_switches": dropped,
        "form_errors": form_errs,
        "settle_src": settle_src,
        "settle_s": round(settle_s, 4),
        "config_hash": config_hash(cfg),
        "taxonomy": classify_house(cfg, climate=clim, day=day, params=p),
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
            n_cycles=3,
            do_letgo=False,
            track_reads=False,
            feed_solar=feed_solar,
            seed_peaks=seed_peaks,
        )
        base_res = out.get("cold_rerun", out)
        # Format comparison twin -> day (verdict 55079a21 Note 5).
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
    return out


# ---------------------------------------------------------------------------
# Combi 24 h lane (#4938), #4942 coordinator-driven cap, #4939/#4941 step-size
# ---------------------------------------------------------------------------

def check_combi_24h_lane(*, max_rows: int | None = None) -> dict[str, Any]:
    """Check combi rows from the 73-row covering array over 24 h in 15-min steps (96 steps)."""
    axes, _, spec = M.load_population()
    rows = M.generate_covering_array(axes)
    checked = 0
    over_pmax: list[dict[str, Any]] = []
    for i, r in enumerate(rows):
        cfg = {**M.row_to_config(r, spec), C.CONF_DHW_COMBI_TANK_ENABLED: True}
        p = TM.ThermalParameters.from_config(cfg)
        if not p.combi_tank_active:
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
        cfg = {
            **M.row_to_config(r, spec),
            C.CONF_DHW_COMBI_TANK_ENABLED: True,
            C.CONF_HEAT_PUMP_MAX_POWER: 5.0,
            C.CONF_QUIET_SILENT_WINDOWS: "00:00-24:00",
            C.CONF_SILENT_MODE_FRACTION: 0.6,
            C.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.matrix_cap",
        }
        p = TM.ThermalParameters.from_config(cfg)
        if not p.combi_tank_active:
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
        cand = {
            **M.row_to_config(r, spec),
            C.CONF_DHW_COMBI_TANK_ENABLED: True,
            C.CONF_HEAT_PUMP_MAX_POWER: 6.0,
        }
        p = TM.ThermalParameters.from_config(cand)
        if p.combi_tank_active:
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


# ---------------------------------------------------------------------------
# Cooling house (all 8 pump_mode.cooling_spellings() x both no_cooling_circuit)
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Nightly function-reach map (sys.monitoring PY_START) & PR selector
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Part 2: Diagram verification, DHW shortfall, hard limits, one-number objective
# ---------------------------------------------------------------------------

def _verified_diagram_keys(cfg: Mapping[str, Any]) -> set[str]:
    """Return diagram-answered keys verified as reflected by ``topology.describe_setup``."""
    check_keys = (C.CONF_DHW_EXCHANGER, C.CONF_DHW_COMBI_TANK_TYPE)
    if not any(k in cfg for k in check_keys):
        return set()
    setup = topology.describe_setup(dict(cfg))
    parts = [pt for pt in setup.get("plant", {}).get("parts", []) if pt.get("kind") == "dhw_tank"]
    if not parts:
        return set()
    tank = parts[0]
    verified: set[str] = set()
    if C.CONF_DHW_EXCHANGER in cfg:
        want = cfg[C.CONF_DHW_EXCHANGER]
        if tank.get("exchanger") == want and tank.get("typical") is False:
            verified.add(C.CONF_DHW_EXCHANGER)
    if C.CONF_DHW_COMBI_TANK_TYPE in cfg:
        want = cfg[C.CONF_DHW_COMBI_TANK_TYPE]
        if tank.get("variant") == want:
            verified.add(C.CONF_DHW_COMBI_TANK_TYPE)
    return verified


def _evaluate_dhw_shortfall(opt: Any, res: Any) -> tuple[float | None, float | None]:
    """Return ``(floor_gap_k, req_shortfall_k)`` using ``dhw_planner.hot_water_gaps`` / ``_dhw_shortfall_k``.

    ``floor_gap_k`` caps per-step requirements at ``params.dhw_min_temp`` so a
    soft preheat target (e.g. 55 C just before a 17:00 window) is reported in
    ``req_shortfall_k`` without masking as a demand-window floor breach (45 C).
    """
    if not opt.model.params.dhw_enabled:
        return 0.0, 0.0
    traj = getattr(res, "dhw_temp_trajectory", None)
    if not traj:
        return None, None
    req = getattr(opt, "_dhw_requirement", None)
    if req is None:
        return None, None
    req_arr = np.asarray(req, dtype=float)
    floor_req = np.minimum(req_arr, float(opt.model.params.dhw_min_temp))
    floor_gap = float(np.max(dhw_planner.hot_water_gaps(floor_req, traj), initial=0.0))
    req_gap = float(_dhw_shortfall_k(req_arr, traj))
    return round(floor_gap, 4), round(req_gap, 4)


def _evaluate_hard_limits(
    opt: Any,
    res: Any,
    pw: np.ndarray,
    dq: np.ndarray,
    p_max: float,
    over_cap: float | None,
) -> list[str]:
    """Check schedule and tank/buffer hard limits on a solved plan."""
    errs: list[str] = []
    if not (np.all(np.isfinite(pw)) and np.all(np.isfinite(dq))):
        errs.append("non_finite_power")
        return errs
    if float(pw.min()) < -1e-6:
        errs.append(f"neg_space_power={float(pw.min()):.4f}")
    if float(dq.min()) < -1e-6:
        errs.append(f"neg_dhw_power={float(dq.min()):.4f}")
    if float((pw + dq).max()) > p_max + 1e-6:
        errs.append(f"over_p_max={float((pw + dq).max()) - p_max:.4f}")
    if over_cap is not None and over_cap > 1e-6:
        errs.append(f"over_quiet_cap={over_cap:.4f}")
    buf_traj = getattr(res, "buffer_temp_trajectory", None)
    if buf_traj:
        buf_arr = np.asarray(buf_traj, dtype=float)
        if not np.all(np.isfinite(buf_arr)):
            errs.append("non_finite_buffer_temp")
        elif float(np.max(buf_arr)) > float(opt.model.params.buffer_max_temp) + 0.5:
            errs.append(f"buffer_over_max={float(np.max(buf_arr)):.2f}")
    dhw_traj = getattr(res, "dhw_temp_trajectory", None)
    if opt.model.params.dhw_enabled and dhw_traj:
        dhw_arr = np.asarray(dhw_traj, dtype=float)
        dhw_ceil = (
            max(70.5, float(opt.model.params.dhw_legionella_temp) + 1.0)
            if opt.model.params.dhw_legionella_enabled
            else 70.5
        )
        if not np.all(np.isfinite(dhw_arr)):
            errs.append("non_finite_dhw_temp")
        elif float(np.max(dhw_arr)) > dhw_ceil:
            errs.append(f"dhw_over_max={float(np.max(dhw_arr)):.2f}")
    return errs


def compute_one_number(
    opt: Any,
    inputs: Any,
    res: Any,
    cfg: Mapping[str, Any],
    hass: Any,
) -> dict[str, Any]:
    """Compute the owner one-number objective: ``bill + comfort_terms - end_heat_value``.

    Reuses ``GridFeeSchedule.interval_fee``, ``pv_export_price`` on the
    self-consumed share ``min(total_kw, pv_kw[i])``, ``tariff.peak_cost``,
    ``opt._comfort_terms_batch``, and ``opt._terminal_cost``. Because
    ``coordinator.py`` already folds ``GridFeeSchedule`` into
    ``inputs.forecast.prices``, ``interval_fee`` is evaluated as a diagnostic
    component and never double-counted into ``energy_bill``.
    """
    dt = float(opt.config.dt_hours)
    pw = np.asarray(res.power_schedule, dtype=float)
    dhw_raw = getattr(res, "dhw_power_schedule", None)
    dq = np.asarray(dhw_raw, dtype=float) if dhw_raw is not None and len(dhw_raw) else np.zeros_like(pw)
    tot = pw + dq
    n = len(tot)
    prices_arr = np.asarray(inputs.forecast.prices, dtype=float)[:n]

    ec = ec_mod.EntryConfig.from_mapping(cfg)
    fee_sched = grid_fee.GridFeeSchedule.from_config(dict(cfg))
    fee_val: float | None = None
    if ec.grid_fee_entity and hass is not None:
        st_fee = hass.states.get(ec.grid_fee_entity)
        if st_fee is not None:
            try:
                fee_val = float(st_fee.state)
            except (TypeError, ValueError):
                fee_val = None
    start_time = inputs.start_time or NOW
    step_starts = [start_time + timedelta(hours=dt * i) for i in range(n)]
    step_fees = np.asarray(
        [
            0.0 if (fv := fee_sched.interval_fee(t, t + timedelta(hours=dt), fee_val)) is None else float(fv)
            for t in step_starts
        ],
        dtype=float,
    )
    fee_diag_total = float(np.sum(tot * step_fees * dt))

    pv_raw = getattr(res, "pv_surplus", None)
    if pv_raw is not None and len(pv_raw):
        pv_arr = np.asarray(pv_raw, dtype=float)
        pv_kw = np.pad(pv_arr, (0, max(0, n - len(pv_arr))))[:n]
    else:
        pv_kw = np.zeros(n, dtype=float)
    self_consumed = np.minimum(np.maximum(tot, 0.0), np.maximum(pv_kw, 0.0))
    imported = np.maximum(tot - self_consumed, 0.0)
    export_price = float(opt.config.pv_export_price)
    energy_bill = float(np.sum((imported * prices_arr + self_consumed * export_price) * dt))

    bill_obj = opt._peak_billing(n, dt, start_time)
    base_raw = getattr(opt.config, "baseline_load_kw", None)
    if base_raw is not None and len(base_raw):
        base_arr = np.asarray(base_raw, dtype=float)
        baseline = np.pad(base_arr, (0, max(0, n - len(base_arr))))[:n]
    else:
        baseline = np.zeros(n, dtype=float)
    pk_cost = float(peak_cost(tot, baseline, bill_obj))
    bill = energy_bill + pk_cost

    room_t = np.asarray(res.room_temp_trajectory, dtype=float)
    upper_t = np.asarray(res.upper_temp_trajectory or res.room_temp_trajectory, dtype=float)
    lower_t = np.asarray(res.lower_temp_trajectory or res.room_temp_trajectory, dtype=float)
    slab_t = np.asarray(res.slab_temp_trajectory or res.room_temp_trajectory, dtype=float)
    buf_raw = getattr(res, "buffer_temp_trajectory", None)
    buf_t = np.asarray(buf_raw, dtype=float) if buf_raw else None

    targets = np.empty(n, dtype=float)
    t_min = np.empty(n, dtype=float)
    t_max = np.empty(n, dtype=float)
    for i, when in enumerate(step_starts):
        hour = when.hour + when.minute / 60.0
        targets[i] = opt.config.get_comfort_temp(hour, when)
        lo, hi = opt.config.get_temp_bounds(hour, when)
        t_min[i] = lo
        t_max[i] = hi
    band = np.maximum(targets - t_min, 1.0)
    pen_arr, pull_arr = opt._comfort_terms_batch(
        room_t[None, :],
        upper_t[None, :],
        lower_t[None, :],
        targets,
        t_min,
        t_max,
        band,
    )
    comfort_penalty = float(pen_arr[0])
    comfort_pull = float(pull_arr[0])
    comfort_terms = comfort_penalty + comfort_pull

    out_arr = np.asarray(inputs.forecast.outdoor_temps, dtype=float)[:n]
    sol_raw = inputs.forecast.solar_radiation
    sol_arr = None if sol_raw is None else np.asarray(sol_raw, dtype=float)[:n]
    hum_raw = inputs.forecast.humidity
    hum_arr = None if hum_raw is None else np.asarray(hum_raw, dtype=float)[:n]
    room_heat_raw = getattr(inputs.forecast, "room_heat_kw", None)
    room_heat_arr = None if room_heat_raw is None else np.asarray(room_heat_raw, dtype=float)[:n]
    term_fn, _ = opt._terminal_cost(
        prices_arr, out_arr, sol_arr, hum_arr, room_heat_kw=room_heat_arr
    )
    end_deficit = float(term_fn(room_t, slab_t, upper_t, lower_t, buf_t))
    end_heat_value = -end_deficit
    one_num = bill + comfort_terms - end_heat_value
    vals = (bill, energy_bill, fee_diag_total, pk_cost, comfort_penalty, comfort_pull, end_deficit, one_num)
    return {
        "bill": round(bill, 4),
        "energy_bill": round(energy_bill, 4),
        "fee_component_diag": round(fee_diag_total, 4),
        "peak_cost": round(pk_cost, 4),
        "comfort_penalty": round(comfort_penalty, 4),
        "comfort_pull": round(comfort_pull, 4),
        "end_deficit": round(end_deficit, 4),
        "end_heat_value": round(end_heat_value, 4),
        "one_number": round(one_num, 4),
        "finite": all(math.isfinite(v) for v in vals),
    }


# ---------------------------------------------------------------------------
# Two-axis mechanical taxonomy (Axis A partition, Axis B orthogonal tags)
# ---------------------------------------------------------------------------

def classify_house(
    cfg: Mapping[str, Any],
    *,
    climate: str | None = None,
    day: str | None = None,
    params: TM.ThermalParameters | None = None,
    ec: ec_mod.EntryConfig | None = None,
    setup: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Classify a house mechanically from resolved production objects."""
    cfg_dict = dict(cfg)
    p = params if params is not None else TM.ThermalParameters.from_config(cfg_dict)
    entry = ec if ec is not None else ec_mod.EntryConfig.from_mapping(cfg_dict)
    desc = setup if setup is not None else topology.describe_setup(cfg_dict)
    layout = p.topology_layout
    buf_store = bool(p.buffer_is_store)

    if layout == C.TOPOLOGY_NO_VALVE:
        axis_a = "no_valve"
    elif layout == C.TOPOLOGY_SINGLE_TANK_VALVE:
        axis_a = "single_tank_valve_store" if buf_store else "single_tank_valve_small_buffer"
    elif layout == C.TOPOLOGY_TWO_TANK_4WAY:
        axis_a = "two_tank_4way"
    elif layout == C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB:
        axis_a = "valve_upper_direct_slab"
    else:
        raise ValueError(f"unclassified topology_layout={layout!r} buffer_is_store={buf_store!r}")

    tags: set[str] = set()
    hybrid_active = bool(hybrid_source.configured(cfg_dict) and hybrid_source.refusal(cfg_dict) is None)
    if not p.dhw_enabled:
        tags.add("dhw_none")
    elif p.combi_tank_active:
        tags.add("dhw_combi")
        if hybrid_active:
            tags.add("combi_hybrid")
    else:
        tags.add("dhw_tank")
        if cfg_dict.get(C.CONF_DHW_EXCHANGER) in process_plant.DHW_EXCHANGERS:
            tags.add("dhw_exchanger")

    if p.wood_tank_configured:
        tags.add("wood_tank")
    if p.dhw_coil_active:
        tags.add("wood_coil")
    if hybrid_active:
        tags.add("hybrid")
    if room_source.slot_active(cfg_dict, "a"):
        tags.add("room_source_a")
    if room_source.slot_active(cfg_dict, "b"):
        tags.add("room_source_b")

    if climate:
        tags.add(f"climate_{climate}")
    fee = grid_fee.GridFeeSchedule.from_config(cfg_dict)
    if fee.mode == grid_fee.MODE_RULES:
        tags.add("tariff_grid_fee_rules")
    elif fee.mode == grid_fee.MODE_ENTITY:
        tags.add("tariff_grid_fee_entity")
    if entry.peak_tariff_enabled:
        tags.add("tariff_power_tariff")
    if entry.pv_enabled:
        tags.add("tariff_own_solar")
    tags.add("price_entity" if entry.price_source == C.PRICE_SOURCE_ENTITY else f"price_{entry.price_source}")
    if cfg_dict.get(C.CONF_AWAY_ENABLED, False) or day == "away":
        tags.add("day_away")
    if cfg_dict.get(C.CONF_QUIET_SILENT_WINDOWS):
        tags.add("day_quiet_hours")
    if cfg_dict.get(C.CONF_QUIET_OFF_WINDOWS):
        tags.add("day_pump_held_off")

    mod = str(cfg_dict.get(C.CONF_COMPRESSOR_MODULATION, C.DEFAULT_COMPRESSOR_MODULATION))
    tags.add(f"pump_{mod}")
    tags.add(f"pump_duty_{entry.pump_duty_mode}")
    if entry.heat_pump_switch_entity:
        tags.add("pump_switch")
    if entry.heat_pump_mode_entity:
        tags.add("pump_mode_select")
    if entry.space_setpoint_entity:
        tags.add("pump_space_setpoint")
    if p.two_zone_enabled:
        tags.add("two_zone")

    return {
        "axis_a": axis_a,
        "axis_b": sorted(tags),
        "topology_layout": layout,
        "buffer_is_store": buf_store,
        "setup_layout": desc.get("layout"),
    }


# ---------------------------------------------------------------------------
# Curated fixture & bundles.json `described` loaders
# ---------------------------------------------------------------------------

def validate_curated_fixture(data: Mapping[str, Any]) -> list[str]:
    """Validate structural invariants of ``dev/audit/config/setup_curated.json``."""
    errs: list[str] = []
    houses = data.get("houses")
    if not isinstance(houses, list) or not (24 <= len(houses) <= 36):
        errs.append(f"houses count must be in [24, 36], got {len(houses) if isinstance(houses, list) else type(houses).__name__}")
        return errs
    learner_specs = [
        (getattr(C, k), bool(getattr(C, "DEFAULT_" + k.removeprefix("CONF_"))))
        for k in sorted(LEARNER_OR_TRIGGER_SWITCHES)
    ]
    seen_names: set[str] = set()
    for entry in houses:
        name = entry.get("name")
        if not isinstance(name, str) or not name:
            errs.append("house entry missing non-empty name")
            continue
        if name in seen_names:
            errs.append(f"duplicate house name: {name}")
        seen_names.add(name)
        tier = entry.get("tier")
        stress = entry.get("stress_axes")
        cfg = entry.get("config")
        if not isinstance(cfg, Mapping):
            errs.append(f"{name}: config must be a mapping")
            continue
        unk = sorted(set(cfg) - KNOWN)
        if unk:
            errs.append(f"{name}: unknown config keys {unk}")
        if tier == "realistic:common":
            if stress != []:
                errs.append(f"{name}: realistic:common must have stress_axes=[], got {stress!r}")
            on_sw = sorted(
                key for key, default_val in learner_specs
                if (default_val and cfg.get(key) is not False) or bool(cfg.get(key, default_val))
            )
            if on_sw:
                errs.append(f"{name}: realistic:common must keep all 25 learner/trigger switches off, bad={on_sw}")
        elif tier == "realistic:edge-case":
            if not isinstance(stress, list) or not (1 <= len(stress) <= 2) or not all(isinstance(s, str) and s for s in stress):
                errs.append(f"{name}: realistic:edge-case must name 1-2 non-empty stress_axes, got {stress!r}")
        else:
            errs.append(f"{name}: invalid tier {tier!r}")
        if entry.get("day") not in M.DAYS:
            errs.append(f"{name}: invalid day {entry.get('day')!r}")
    refused = data.get("refused", [])
    if not isinstance(refused, list):
        errs.append("refused must be a list")
    else:
        for r_entry in refused:
            rname = r_entry.get("name")
            if not isinstance(rname, str) or not rname or rname in seen_names:
                errs.append(f"refused entry invalid or duplicate name: {rname!r}")
            seen_names.add(str(rname))
            if not isinstance(r_entry.get("config"), Mapping):
                errs.append(f"{rname}: refused config must be a mapping")
            if not isinstance(r_entry.get("expected_refusals"), Mapping) or not r_entry["expected_refusals"]:
                errs.append(f"{rname}: expected_refusals must be a non-empty mapping")
    return errs


def load_curated_fixture(path: Path = CURATED_PATH) -> dict[str, Any]:
    """Load and validate ``dev/audit/config/setup_curated.json``."""
    data = json.loads(path.read_text())
    errs = validate_curated_fixture(data)
    if errs:
        raise ValueError("invalid curated fixture: " + "; ".join(errs))
    return data


def load_described_installs(path: Path = BUNDLES_PATH) -> tuple[list[dict[str, Any]], str]:
    """Load ``bundles.json`` ``described`` installs, or return ``([], 'PENDING_PREREQ')`` when absent."""
    if not path.is_file():
        return [], "PENDING_PREREQ"
    data = json.loads(path.read_text())
    described = data.get("described")
    if not isinstance(described, list) or not described:
        return [], "PENDING_PREREQ"
    return [dict(item) for item in described if isinstance(item, Mapping)], "OK"


# ---------------------------------------------------------------------------
# Cross-run SUSPECT_IDENTICAL detector & catalog hash
# ---------------------------------------------------------------------------

def config_hash(cfg: Mapping[str, Any]) -> str:
    """Stable SHA-256 hash of a canonicalized config mapping."""
    payload = json.dumps(dict(cfg), sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def outcome_signature(out: Mapping[str, Any]) -> str:
    """Normalized SHA-256 hash of a run's observable outcome."""
    cycles = out.get("cycles") or []
    one_num = out.get("one_number")
    norm = {
        "kwh": None if out.get("kwh") is None else round(float(out["kwh"]), 3),
        "dhw_kwh": None if out.get("dhw_kwh") is None else round(float(out["dhw_kwh"]), 3),
        "max_tot": None if out.get("max_tot") is None else round(float(out["max_tot"]), 3),
        "status": out.get("status"),
        "writes": [int(c[2]) for c in cycles if len(c) >= 3],
        "pv_surplus_kwh": None if out.get("pv_surplus_kwh") is None else round(float(out["pv_surplus_kwh"]), 3),
        "one_number": (
            None
            if not isinstance(one_num, Mapping) or one_num.get("one_number") is None
            else round(float(one_num["one_number"]), 3)
        ),
    }
    raw = json.dumps(norm, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def detect_suspect_identical(records: list[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Flag distinct configs that produce identical normalized outcome signatures."""
    buckets: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    for rec in records:
        sig = rec.get("outcome_signature") or outcome_signature(rec)
        buckets[str(sig)].append(rec)
    suspects: list[dict[str, Any]] = []
    for sig, group in sorted(buckets.items()):
        cfg_hashes = {str(r.get("config_hash", "")) for r in group}
        if len(group) >= 2 and len(cfg_hashes) >= 2:
            suspects.append({
                "status": "SUSPECT_IDENTICAL",
                "outcome_signature": sig,
                "names": [str(r.get("name", f"i={r.get('i')}")) for r in group],
                "config_hashes": sorted(cfg_hashes),
            })
    return suspects


def compute_catalog_hash(
    rows: list[Mapping[str, Any]],
    curated_houses: list[Mapping[str, Any]],
    *,
    gm_path: Path = ROOT / "tests" / "generality_matrix.py",
) -> str:
    """Compute a deterministic hash binding the reach artifact to ``houses()``, curated catalog, and generator."""
    gm_sha = hashlib.sha256(gm_path.read_bytes()).hexdigest()[:16] if gm_path.is_file() else ""
    payload = {
        "rows": [dict(r) for r in rows],
        "curated": [
            {"name": h["name"], "tier": h["tier"], "day": h["day"], "config_hash": config_hash(h["config"])}
            for h in curated_houses
        ],
        "gm_sha": gm_sha,
        "provisional_shard_cap_min": PROVISIONAL_SHARD_CAP_MINUTES,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()[:16]


# ---------------------------------------------------------------------------
# Three operational assertion contracts & curated runner
# ---------------------------------------------------------------------------

def assert_refused_contract(
    cfg: Mapping[str, Any],
    expected: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """``refused`` contract: assert validator refusals match ``expected_refusals``; never runs coordinator."""
    params = TM.ThermalParameters.from_config(dict(cfg))
    want = dict(expected) if expected is not None else M.expected_refusals(cfg, params)
    actual = asyncio.run(M.run_config_validators(cfg))
    ok = bool(want) and actual == want
    return {
        "contract": CONTRACT_REFUSED,
        "ok": ok,
        "actual": actual,
        "expected": want,
    }


def run_refused_contract(entries: list[Mapping[str, Any]]) -> dict[str, Any]:
    """Execute all ``refused`` fixtures without touching the coordinator."""
    results = []
    for entry in entries:
        chk = assert_refused_contract(entry["config"], entry.get("expected_refusals"))
        chk["name"] = entry.get("name", "?")
        results.append(chk)
    return {
        "checked": len(results),
        "failed": sum(1 for r in results if not r["ok"]),
        "results": results,
        "ok": all(r["ok"] for r in results),
    }


def run_curated_house(entry: Mapping[str, Any], *, do_twin: bool = True) -> dict[str, Any]:
    """Run one curated realistic house (``realistic:common`` or ``realistic:edge-case``)."""
    name = str(entry["name"])
    tier = str(entry["tier"])
    clim = str(entry["climate"])
    day = str(entry["day"])
    price_shape = str(entry["price_shape"])
    house_size = str(entry.get("house_size", "default"))
    cfg = dict(entry["config"])
    form_errs = asyncio.run(M.run_config_validators(cfg))
    feed_solar = day == "own_solar"
    seed_peaks = _seed_peaks_for_house(day, house_size)
    p = TM.ThermalParameters.from_config(cfg)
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
        away_on=(day == "away"),
    )
    out: dict[str, Any] = {
        "name": name,
        "tier": tier,
        "contract": CONTRACT_REALISTIC,
        "day": day,
        "climate": clim,
        "price_shape": price_shape,
        "house_size": house_size,
        "stress_axes": list(entry.get("stress_axes", ())),
        "config_hash": config_hash(cfg),
        "taxonomy": classify_house(cfg, climate=clim, day=day, params=p),
        "form_errors": form_errs,
        "settle_src": settle_src,
        "settle_s": round(settle_s, 4),
        **res,
    }
    if do_twin and day != "ordinary":
        owned = M.DAY_OWNED_KEYS[day]
        t_cfg = {k: v for k, v in cfg.items() if k not in owned}
        if C.CONF_GRID_FEE_MODE in owned:
            t_cfg[C.CONF_GRID_FEE_MODE] = grid_fee.MODE_NONE
        diff_keys = {
            k for k in set(cfg) | set(t_cfg)
            if repr(cfg.get(k, "<MISSING>")) != repr(t_cfg.get(k, "<MISSING>"))
        }
        confound = sorted(diff_keys - owned)
        t_p = TM.ThermalParameters.from_config(t_cfg)
        t_st, t_src, t_ss = house_plant.settled_states(t_cfg, t_p, clim)
        t_res = _run_coordinator_cycles(
            t_cfg,
            clim,
            price_shape,
            t_st,
            n_cycles=3,
            do_letgo=False,
            track_reads=False,
            feed_solar=feed_solar,
            seed_peaks=seed_peaks,
            away_on=False,
        )
        out["twin"] = {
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
    out["outcome_signature"] = outcome_signature(out)
    return out


# ---------------------------------------------------------------------------
# AST symbol mapping (docstrings & TYPE_CHECKING stripped; imports/consts kept)
# ---------------------------------------------------------------------------

def _is_docstring_expr(node: ast.stmt) -> bool:
    return (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, str)
    )


def _is_type_checking_if(node: ast.stmt) -> bool:
    if not isinstance(node, ast.If):
        return False
    test = node.test
    if isinstance(test, ast.Name) and test.id == "TYPE_CHECKING":
        return True
    if (
        isinstance(test, ast.Attribute)
        and isinstance(test.value, ast.Name)
        and test.value.id == "typing"
        and test.attr == "TYPE_CHECKING"
    ):
        return True
    return False


def _strip_docstrings_recursive(node: ast.AST) -> ast.AST:
    cloned = copy.deepcopy(node)
    for sub in ast.walk(cloned):
        if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
            if sub.body and _is_docstring_expr(sub.body[0]):
                sub.body = sub.body[1:] or [ast.Pass()]
    return cloned


def _top_level_symbol_map(source: str) -> tuple[dict[str, str], bool, str]:
    """Return ``({qualname: ast_dump}, non_func_stmt_exists, non_func_fingerprint)``.

    Strips module/class/function docstrings and ``if TYPE_CHECKING:`` blocks so
    docs-only edits do not trigger ``reaches_all``, while keeping imports and
    runtime module/class statements/constants conservative (``reaches_all=True``).
    """
    tree = ast.parse(source)
    funcs: dict[str, str] = {}
    module_nodes: list[str] = []

    def _walk(body: list[ast.stmt], prefix: str) -> None:
        start_idx = 1 if body and _is_docstring_expr(body[0]) else 0
        for node in body[start_idx:]:
            if _is_type_checking_if(node):
                if node.orelse:
                    _walk(node.orelse, prefix)
                continue
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                qn = f"{prefix}{node.name}" if prefix else node.name
                funcs[qn] = ast.dump(_strip_docstrings_recursive(node), include_attributes=False)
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
    proc = subprocess.run(
        ["git", "diff", "--no-renames", "--name-only", f"{base_ref}...HEAD"],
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
        old_p = subprocess.run(["git", "show", f"{base_ref}:{path}"], cwd=repo, capture_output=True, text=True)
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


def select_pr_houses(
    reach_map: Mapping[str, Any] | None,
    *,
    reaches_all: bool,
    changed_funcs: set[str],
    budget_s: float = PR_BUDGET_SECONDS,
) -> tuple[list[int], int, int]:
    """Select breadth houses rarest-first, then cheapest-first, within ``budget_s``."""
    if not reach_map or not isinstance(reach_map.get("houses"), list):
        return [], 0, 0
    entries: list[dict[str, Any]] = reach_map["houses"]
    total = len(entries)
    if reaches_all:
        candidates = list(entries)
    elif changed_funcs:
        candidates = [e for e in entries if set(e.get("funcs", ())) & changed_funcs]
    else:
        candidates = []

    freq: Counter[str] = Counter()
    for e in entries:
        for fn in e.get("funcs", ()):
            freq[fn] += 1

    def _rarity_cost(e: dict[str, Any]) -> tuple[int, float, int]:
        hits = set(e.get("funcs", ())) & changed_funcs
        rarest = min((freq[fn] for fn in hits), default=total + 1)
        return (rarest, float(e.get("cpu_s", 1.0)), int(e["i"]))

    ordered = sorted(candidates, key=_rarity_cost)
    chosen: list[int] = []
    spent = 0.0
    for e in ordered:
        cost = float(e.get("cpu_s", 1.0))
        if chosen and spent + cost > budget_s:
            continue
        chosen.append(int(e["i"]))
        spent += cost
    return chosen, len(candidates), total


def select_pr_plan(
    reach_map: Mapping[str, Any] | None,
    curated_houses: list[Mapping[str, Any]],
    *,
    reaches_all: bool,
    changed_funcs: set[str],
    budget_s: float = PR_BUDGET_SECONDS,
) -> dict[str, Any]:
    """Pass 0 (probes) + 4-pass bounded PR selector across curated and breadth tiers.

    - Pass 0: fast deterministic probes (``refused`` validator contract,
      ``CopyFilter``, taxonomy partition check). Always scheduled.
    - Pass 1: curated ``realistic`` Axis-A partition cover (rarest, then cheapest).
    - Pass 2: curated ``realistic`` Axis-B tag cover (cheapest uncovering new tag).
    - Pass 3: remaining reached curated ``realistic`` houses (rarest, then cheapest).
    - Pass 4: reached ``synthetic_breadth`` houses (rarest, then cheapest).
    """
    cur_reach_by_name = {
        str(c["name"]): c
        for c in (reach_map.get("curated", []) if reach_map and isinstance(reach_map.get("curated"), list) else [])
        if isinstance(c, Mapping) and "name" in c
    }
    breadth_entries: list[dict[str, Any]] = [
        dict(e)
        for e in (reach_map.get("houses", []) if reach_map and isinstance(reach_map.get("houses"), list) else [])
        if isinstance(e, Mapping)
    ]

    cur_items: list[dict[str, Any]] = []
    for h in curated_houses:
        nm = str(h["name"])
        rec = cur_reach_by_name.get(nm, {})
        tax = rec.get("taxonomy") or classify_house(h["config"], climate=h.get("climate"), day=h.get("day"))
        cur_items.append({
            "kind": "curated",
            "pass_tag": None,
            "name": nm,
            "tier": h["tier"],
            "entry": dict(h),
            "cpu_s": float(rec.get("cpu_s", 1.0)),
            "funcs": list(rec.get("funcs", ())),
            "axis_a": str(tax["axis_a"]),
            "axis_b": list(tax["axis_b"]),
        })

    if reaches_all:
        cur_cands = list(cur_items)
        br_cands = list(breadth_entries)
    elif changed_funcs:
        cur_cands = [c for c in cur_items if not c["funcs"] or (set(c["funcs"]) & changed_funcs)]
        br_cands = [e for e in breadth_entries if set(e.get("funcs", ())) & changed_funcs]
    else:
        cur_cands = []
        br_cands = []

    freq: Counter[str] = Counter()
    for item in cur_items:
        for fn in item["funcs"]:
            freq[fn] += 1
    for e in breadth_entries:
        for fn in e.get("funcs", ()):
            freq[fn] += 1

    def _cur_key(item: dict[str, Any]) -> tuple[int, float, str]:
        hits = set(item["funcs"]) & changed_funcs
        rarest = min((freq[fn] for fn in hits), default=len(cur_items) + len(breadth_entries) + 1)
        return (rarest, float(item["cpu_s"]), str(item["name"]))

    def _br_key(e: dict[str, Any]) -> tuple[int, float, int]:
        hits = set(e.get("funcs", ())) & changed_funcs
        rarest = min((freq[fn] for fn in hits), default=len(cur_items) + len(breadth_entries) + 1)
        return (rarest, float(e.get("cpu_s", 1.0)), int(e["i"]))

    selected: list[dict[str, Any]] = []
    chosen_cur: set[str] = set()
    spent = 0.0
    covered_a: set[str] = set()
    covered_b: set[str] = set()

    def _try_take_cur(item: dict[str, Any], pass_num: int) -> bool:
        nonlocal spent
        nm = str(item["name"])
        if nm in chosen_cur:
            return False
        cost = float(item["cpu_s"])
        if selected and spent + cost > budget_s:
            return False
        chosen_cur.add(nm)
        spent += cost
        covered_a.add(item["axis_a"])
        covered_b.update(item["axis_b"])
        selected.append({"kind": "curated", "pass": pass_num, "name": nm, "cpu_s": cost, "entry": item["entry"]})
        return True

    # Pass 1: curated Axis-A cover.
    for item in sorted(cur_cands, key=_cur_key):
        if item["axis_a"] not in covered_a:
            _try_take_cur(item, 1)

    # Pass 2: curated Axis-B tag cover.
    remaining_b = True
    while remaining_b:
        remaining_b = False
        best_item = None
        best_key = None
        for item in cur_cands:
            if item["name"] in chosen_cur:
                continue
            gain = len(set(item["axis_b"]) - covered_b)
            if gain <= 0:
                continue
            key = (-gain, float(item["cpu_s"]), str(item["name"]))
            if best_key is None or key < best_key:
                best_key = key
                best_item = item
        if best_item is not None and _try_take_cur(best_item, 2):
            remaining_b = True

    # Pass 3: remaining reached curated realistic houses.
    for item in sorted(cur_cands, key=_cur_key):
        _try_take_cur(item, 3)

    # Pass 4: reached synthetic breadth houses.
    for e in sorted(br_cands, key=_br_key):
        cost = float(e.get("cpu_s", 1.0))
        if selected and spent + cost > budget_s:
            continue
        spent += cost
        selected.append({"kind": "breadth", "pass": 4, "i": int(e["i"]), "cpu_s": cost})

    total = len(cur_items) + len(breadth_entries)
    reached = len(cur_cands) + len(br_cands)
    return {
        "pass0_probes": ["refused_contract", "copy_filter", "taxonomy_partitions"],
        "selected": selected,
        "reached": reached,
        "total": total,
        "spent_s": round(spent, 3),
        "covered_axis_a": sorted(covered_a),
        "covered_axis_b": sorted(covered_b),
    }


def _worker_run_task(task: dict[str, Any]) -> dict[str, Any]:
    """Top-level picklable worker executing one curated or breadth task."""
    if task["kind"] == "curated":
        return run_curated_house(task["entry"], do_twin=True)
    return run_house(int(task["i"]), task["row"], task["spec"], do_twin=True)


def run_selected_tasks(
    tasks: list[dict[str, Any]],
    *,
    workers: int = DEFAULT_PR_WORKERS,
) -> list[dict[str, Any]]:
    """Run selected tasks using a bounded ``ProcessPoolExecutor`` (inline when ``workers <= 1`` or ``len <= 1``)."""
    if not tasks:
        return []
    bound = max(1, min(int(workers), len(tasks), os.cpu_count() or 1))
    if bound <= 1:
        return [_worker_run_task(t) for t in tasks]
    with ProcessPoolExecutor(max_workers=bound) as pool:
        return list(pool.map(_worker_run_task, tasks))


def select_fallback_axis_cover(rows: list[Mapping[str, str]], costs: list[float] | None = None) -> list[int]:
    """Fallback when no reach artifact is readable: cheapest houses covering every plant axis level."""
    plant_axes = ("layout", "mixing_valve_mode", "two_zone_mode", "hot_water", "buffer")
    need = {(a, r[a]) for r in rows for a in plant_axes if a in r}
    idx_order = sorted(range(len(rows)), key=lambda i: (costs[i] if costs else 0.0, i))
    chosen: list[int] = []
    for i in idx_order:
        got = {(a, rows[i][a]) for a in plant_axes if a in rows[i]} & need
        if got:
            chosen.append(i)
            need -= got
        if not need:
            break
    return chosen


def _verify_known_red(checks: Mapping[str, bool]) -> list[str]:
    errs: list[str] = []
    for name, issue in KNOWN_RED.items():
        if not isinstance(issue, int) or issue <= 0:
            errs.append(f"known-red entry {name!r} lacks open issue number")
        elif checks.get(name) is True:
            errs.append(f"stale known-red entry {name!r} (#{issue}) now passes")
    return errs


def _cycle_failure_reasons(res: Mapping[str, Any], *, prefix: str = "") -> list[str]:
    errs: list[str] = []
    if res.get("refused"):
        errs.append(f"{prefix}refused")
    if res.get("finite") is not True:
        errs.append(f"{prefix}finite={res.get('finite')!r}")
    over_max = res.get("over_max")
    if over_max is not None and over_max > 1e-6:
        errs.append(f"{prefix}over_max={over_max}")
    over_cap = res.get("over_cap")
    if over_cap is not None and over_cap > 1e-6:
        errs.append(f"{prefix}over_cap={over_cap}")
    return errs


def _house_failure_reasons(out: Mapping[str, Any]) -> list[str]:
    """``synthetic_breadth`` contract: Part 1 floor + clamp finiteness + unread/cap/confound checks only."""
    errs = _cycle_failure_reasons(out)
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


_synthetic_breadth_failure_reasons = _house_failure_reasons


def _realistic_failure_reasons(out: Mapping[str, Any], *, allow_known_d2_red: bool = False) -> list[str]:
    """``realistic`` contract: Part 1 floor + DHW floor + hard limits + active twin + one-number objective."""
    errs = _house_failure_reasons(out)
    is_combi = bool((out.get("taxonomy") or {}).get("axis_b") and "dhw_combi" in out["taxonomy"]["axis_b"])
    if allow_known_d2_red and is_combi:
        errs = [e for e in errs if not e.startswith("over_max=") and not e.startswith("cold_rerun:over_max=") and not e.startswith("twin:over_max=")]
    for hl_err in out.get("hard_limit_errors") or ():
        if allow_known_d2_red and is_combi and str(hl_err).startswith("over_p_max="):
            continue
        errs.append(f"hard_limit:{hl_err}")
    dhw_gap = out.get("dhw_shortfall_k")
    if dhw_gap is not None and float(dhw_gap) > dhw_planner.SHORTFALL_K:
        errs.append(f"dhw_shortfall_k={float(dhw_gap):.3f}")
    one_num = out.get("one_number")
    if not isinstance(one_num, Mapping) or one_num.get("finite") is not True:
        errs.append("one_number_invalid")
    twin = out.get("twin")
    if out.get("day") not in (None, "ordinary") and isinstance(twin, Mapping):
        if not (twin.get("changed_kwh") or twin.get("changed_writes")):
            errs.append("twin:inactive_unchanged")
    return errs


# ---------------------------------------------------------------------------
# Self-test & CLI
# ---------------------------------------------------------------------------

def run_self_test(*, allow_known_d2_red: bool = False) -> int:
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

    # 1. CopyFilter self-test.
    cf_res = check_copy_filter_self_test()
    arm("CopyFilter excludes copies and tracks direct read", bool(cf_res["ok"]), json.dumps(cf_res))

    # 2. Clean minimal house with outer-boundary Tibber + weather + Open-Meteo feeds.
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

    # 3. Null control: same house twice is byte-identical on plan metrics.
    min_res_2 = proof(min_cfg, min_cfg)
    arm(
        "null control: same house twice byte-identical",
        (min_res["kwh"], min_res["dhw_kwh"], min_res["max_tot"])
        == (min_res_2["kwh"], min_res_2["dhw_kwh"], min_res_2["max_tot"]),
        f"{min_res['kwh']} vs {min_res_2['kwh']}",
    )

    # 4. Note 3 check: fault_hold.py reads CONF_HEAT_PUMP_FAULT_ENTITY via dict(config);
    # verify EntryConfig attr tracking + HA state read does NOT misreport it unread.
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

    # 5. Full feature house + coordinator-internal drop controls (ec_diff == []).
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

    # 6. Unread list-valued entity control.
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

    # 7. Special-day alive proofs via outer-boundary feeds (own_solar + seeded peak_tracker).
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

    # 8. Cooling house: all 8 spellings x both no_cooling_circuit values.
    cool = check_cooling_all()
    arm("cooling 8/8 spellings hold+resume and return_heating", cool["ok"], json.dumps(cool))

    # 9. PR reach selector + module-constant rule + missing-artifact fallback.
    fake_map = {
        "houses": [
            {"i": 0, "cpu_s": 5.0, "funcs": [f"{REPO_PREFIX}optimizer.py:HeatPumpOptimizer.optimize"]},
            {"i": 1, "cpu_s": 2.0, "funcs": [f"{REPO_PREFIX}optimizer.py:HeatPumpOptimizer.optimize", f"{REPO_PREFIX}tariff.py:peak_cost"]},
            {"i": 2, "cpu_s": 1.0, "funcs": [f"{REPO_PREFIX}valve_store.py:valve_ua"]},
        ]
    }
    sel_fn, r_fn, t_fn = select_pr_houses(fake_map, reaches_all=False, changed_funcs={f"{REPO_PREFIX}tariff.py:peak_cost"}, budget_s=300)
    sel_all, r_all, t_all = select_pr_houses(fake_map, reaches_all=True, changed_funcs=set(), budget_s=3.5)
    _, _, old_mod = _top_level_symbol_map("CONST = 1\ndef f():\n    return 1\n")
    _, _, new_mod = _top_level_symbol_map("CONST = 2\ndef f():\n    return 1\n")
    _, _, same_mod = _top_level_symbol_map("CONST = 1\ndef f():\n    return 2\n")
    cls_old_fn, _, cls_old_mod = _top_level_symbol_map("class Foo:\n    BAR = 1\n    def m(self):\n        return 1\n")
    cls_new_fn, _, cls_new_mod = _top_level_symbol_map("class Foo:\n    BAR = 2\n    def m(self):\n        return 1\n")
    cls_m_fn, _, cls_m_mod = _top_level_symbol_map("class Foo:\n    BAR = 1\n    def m(self):\n        return 2\n")
    arm("reach selector picks exact matching house", sel_fn == [1] and r_fn == 1 and t_fn == 3)
    arm("module-constant edit triggers all-houses rule", old_mod != new_mod and old_mod == same_mod)
    arm(
        "class-constant edit triggers all-houses rule without affecting method-only diff",
        cls_old_mod != cls_new_mod and cls_old_fn == cls_new_fn and cls_old_mod == cls_m_mod and cls_old_fn != cls_m_fn,
    )
    arm("reach selector respects budget cap", r_all == 3 and t_all == 3 and len(sel_all) == 2, f"sel_all={sel_all}")
    arm("fallback axis cover works with missing artifact", len(select_fallback_axis_cover([{"layout": "a"}, {"layout": "b"}, {"layout": "a"}])) == 2)
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        subprocess.run(["git", "init", "-q"], cwd=td_p, check=True)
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

    # 10. Known-red guard + #4942 / #4939 / #4941 D2 detector check.
    arm("known-red guard clean", not _verify_known_red({}))
    c4942 = check_combi_cap_4942((6,))
    if allow_known_d2_red:
        print(f"EXPECTED_RED_D2 combi_4942={json.dumps(c4942)}")
        arm("combi_4942 detector executes through coordinator", bool(c4942["rows"]))
    else:
        arm("combi_4942 coordinator-driven cap <= 3.0 kW", c4942["ok"], json.dumps(c4942))

    # 11. ReachRecorder smoke test via sys.monitoring PY_START (consecutive runs).
    with ReachRecorder(ROOT) as rr:
        _ = TM.ThermalParameters.from_config(min_cfg)
    with ReachRecorder(ROOT) as rr2:
        _ = TM.ThermalParameters.from_config(min_cfg)
    arm("ReachRecorder captures repo Python functions", any("thermal_model.py" in h for h in rr.hits), f"hits={len(rr.hits)}")
    arm("ReachRecorder consecutive runs keep PY_START active (restart_events)", rr2.hits == rr.hits and len(rr2.hits) > 0, f"r1={len(rr.hits)} r2={len(rr2.hits)}")

    # 12. House failure detection (_house_failure_reasons) & CLI --select / --nightly integration.
    clean_out = {
        "refused": False, "finite": True, "over_max": 0.0, "over_cap": -0.5,
        "form_errors": [], "settle_src": "plant",
        "cold_rerun": {"refused": False, "finite": True, "over_max": 0.0, "over_cap": None, "settle_src": "plant"},
        "twin": {"confound_keys": [], "settle_src": "plant", "twin_res": {"refused": False, "finite": True, "over_max": 0.0, "over_cap": None}},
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
    real_m_houses = M.houses
    real_m_load_pop = M.load_population
    real_m_house_cfg = M.house_config
    real_diff_syms = diff_changed_symbols
    real_run_house = run_house
    real_run_curated = run_curated_house
    real_load_curated = load_curated_fixture
    real_c24 = check_combi_24h_lane
    real_c42 = check_combi_cap_4942
    real_c39 = check_combi_step_size_4939_4941
    real_cool = check_cooling_all
    curated_data = real_load_curated()
    curated_houses = curated_data["houses"]
    refused_entries = curated_data["refused"]
    mini_curated = {
        "houses": [curated_houses[0]],
        "refused": [refused_entries[0]],
    }
    try:
        with tempfile.TemporaryDirectory() as td:
            rm_path = Path(td) / "reach.json"
            cat_hash = compute_catalog_hash([row0], mini_curated["houses"])
            rm_path.write_text(json.dumps({
                "catalog_hash": cat_hash,
                "rows": [row0],
                "curated": [
                    {
                        "name": curated_houses[0]["name"],
                        "cpu_s": 1.0,
                        "funcs": [f"{REPO_PREFIX}other.py:other_fn"],
                        "taxonomy": classify_house(curated_houses[0]["config"], climate=curated_houses[0]["climate"], day=curated_houses[0]["day"]),
                    }
                ],
                "houses": [{"i": 0, "cpu_s": 1.0, "funcs": [f"{REPO_PREFIX}tariff.py:peak_cost"]}],
            }))
            seen_sel: list[int] = []
            seen_cur: list[str] = []

            def _spy_run_house(index, row, sp, *, do_twin=True):
                seen_sel.append(index)
                return real_run_house(index, row, sp, do_twin=do_twin)

            def _spy_run_curated(entry, *, do_twin=True):
                seen_cur.append(str(entry["name"]))
                return {
                    **clean_out,
                    "name": entry["name"],
                    "tier": entry["tier"],
                    "day": entry["day"],
                    "config_hash": config_hash(entry["config"]),
                    "taxonomy": classify_house(entry["config"], climate=entry["climate"], day=entry["day"]),
                    "one_number": {"one_number": 10.0, "finite": True},
                    "dhw_shortfall_k": 0.0,
                    "hard_limit_errors": [],
                    "outcome_signature": f"sig-{entry['name']}",
                }

            globals()["diff_changed_symbols"] = lambda base, repo=ROOT: (False, {f"{REPO_PREFIX}tariff.py:peak_cost"}, ["probe"])
            globals()["load_curated_fixture"] = lambda path=CURATED_PATH: mini_curated
            M.houses = lambda *a, **kw: (_ for _ in ()).throw(AssertionError("M.houses() must not be called when rows materialized or direct fallback active"))
            M.load_population = lambda *a, **kw: ({}, [row0], spec_p)
            M.house_config = lambda row, sp, **kw: dict(min_cfg)
            globals()["run_house"] = _spy_run_house
            globals()["run_curated_house"] = _spy_run_curated

            rc_sel_map = main(["--select", "--reach-map", str(rm_path), "--diff", "HEAD", "--workers", "1"])
            arm("--select with matching catalog_hash executes materialized breadth house without M.houses()", rc_sel_map == 0 and seen_sel == [0] and seen_cur == [], f"rc={rc_sel_map} seen={seen_sel} cur={seen_cur}")

            seen_sel.clear()
            seen_cur.clear()
            rc_sel_fb = main(["--select", "--reach-map", str(Path(td) / "missing.json"), "--diff", "HEAD", "--workers", "1"])
            arm("--select missing-artifact fallback runs curated+probes directly without M.houses()", rc_sel_fb == 0 and seen_sel == [] and seen_cur == [curated_houses[0]["name"]], f"rc={rc_sel_fb} seen={seen_sel} cur={seen_cur}")

            stale_rm = Path(td) / "stale_reach.json"
            stale_rm.write_text(json.dumps({
                "catalog_hash": "deadbeef00000000",
                "rows": [row0],
                "curated": [],
                "houses": [{"i": 0, "cpu_s": 1.0, "funcs": [f"{REPO_PREFIX}tariff.py:peak_cost"]}],
            }))
            seen_sel.clear()
            seen_cur.clear()
            rc_sel_stale = main(["--select", "--reach-map", str(stale_rm), "--diff", "HEAD", "--workers", "1"])
            arm("--select catalog_hash mismatch triggers direct curated+probe fallback", rc_sel_stale == 0 and seen_sel == [] and seen_cur == [curated_houses[0]["name"]], f"rc={rc_sel_stale} seen={seen_sel} cur={seen_cur}")

            globals()["run_house"] = lambda index, row, sp, *, do_twin=True: {**clean_out, "over_max": 0.5}
            rc_sel_fail = main(["--select", "--reach-map", str(rm_path), "--diff", "HEAD", "--workers", "1"])
            arm("--select exits non-zero when executed house fails", rc_sel_fail == 1, f"rc={rc_sel_fail}")

            M.houses = lambda *a, **kw: {"houses": [row0]}
            globals()["check_combi_24h_lane"] = lambda *a, **kw: {"ok": True}
            globals()["check_combi_cap_4942"] = lambda *a, **kw: {"ok": True}
            globals()["check_combi_step_size_4939_4941"] = lambda *a, **kw: {"ok": True}
            globals()["check_cooling_all"] = lambda *a, **kw: {"ok": True}
            emit_p = Path(td) / "emitted_reach.json"
            rc_nightly_fail = main(["--nightly", "--allow-known-d2-red", "--emit-reach", str(emit_p)])
            emitted = json.loads(emit_p.read_text()) if emit_p.is_file() else {}
            arm("--nightly exits non-zero when house fails over_max", rc_nightly_fail == 1, f"rc={rc_nightly_fail}")
            arm("--nightly --emit-reach materializes rows, curated, probes, and catalog_hash", bool(emitted.get("catalog_hash")) and emitted.get("rows") == [row0] and isinstance(emitted.get("curated"), list) and isinstance(emitted.get("probes"), list))
    finally:
        M.houses = real_m_houses
        M.load_population = real_m_load_pop
        M.house_config = real_m_house_cfg
        globals()["diff_changed_symbols"] = real_diff_syms
        globals()["run_house"] = real_run_house
        globals()["run_curated_house"] = real_run_curated
        globals()["load_curated_fixture"] = real_load_curated
        globals()["check_combi_24h_lane"] = real_c24
        globals()["check_combi_cap_4942"] = real_c42
        globals()["check_combi_step_size_4939_4941"] = real_c39
        globals()["check_cooling_all"] = real_cool

    # 13. Part 2: curated fixture invariants, two-axis taxonomy, and bundles.json PENDING_PREREQ.
    cur_errs = validate_curated_fixture(curated_data)
    arm("setup_curated.json passes structural validation", cur_errs == [], "; ".join(cur_errs))
    tax_list = [classify_house(h["config"], climate=h["climate"], day=h["day"]) for h in curated_houses]
    seen_axis_a = {t["axis_a"] for t in tax_list}
    seen_axis_b = {tag for t in tax_list for tag in t["axis_b"]}
    want_axis_b = {"dhw_none", "dhw_tank", "dhw_combi", "dhw_exchanger", "wood_tank", "wood_coil", "hybrid", "combi_hybrid", "room_source_a", "room_source_b"}
    arm("curated houses cover all 5 Axis-A partitions", seen_axis_a == set(AXIS_A_PARTITIONS), f"got={sorted(seen_axis_a)}")
    arm("curated houses cover core Axis-B tags", want_axis_b.issubset(seen_axis_b), f"missing={sorted(want_axis_b - seen_axis_b)}")
    bad_cur = {
        **curated_data,
        "houses": [
            {**curated_houses[0], "config": {**curated_houses[0]["config"], "cop_learning_enabled": True}},
            *curated_houses[1:],
        ],
    }
    arm("null control: validate_curated_fixture rejects learner switch ON in realistic:common", bool(validate_curated_fixture(bad_cur)))
    # bundles.json described / PENDING_PREREQ.
    with tempfile.TemporaryDirectory() as td:
        b_missing = Path(td) / "b_missing.json"
        b_missing.write_text(json.dumps({"bundles": []}))
        d_miss, st_miss = load_described_installs(b_missing)
        b_ok = Path(td) / "b_ok.json"
        b_ok.write_text(json.dumps({"bundles": [], "described": [{"install": "issue-4239", "config": {}}]}))
        d_ok, st_ok = load_described_installs(b_ok)
        arm("bundles.json missing described returns PENDING_PREREQ", d_miss == [] and st_miss == "PENDING_PREREQ")
        arm("bundles.json present described parses cleanly", len(d_ok) == 1 and st_ok == "OK")

    # 14. Part 2: three operational contracts (refused never touches coordinator; realistic vs synthetic_breadth).
    real_coord_cls = cm.HeatPumpOptimizerCoordinator
    try:
        cm.HeatPumpOptimizerCoordinator = lambda *a, **kw: (_ for _ in ()).throw(AssertionError("coordinator called during refused contract"))
        ref_res = run_refused_contract(refused_entries)
        arm("refused contract passes all fixtures without invoking coordinator", bool(ref_res["ok"]) and ref_res["checked"] == len(refused_entries), json.dumps(ref_res))
    finally:
        cm.HeatPumpOptimizerCoordinator = real_coord_cls

    real_clean = {
        **clean_out,
        "day": "power_tariff",
        "taxonomy": {"axis_a": "no_valve", "axis_b": ["dhw_tank"]},
        "dhw_shortfall_k": 0.0,
        "hard_limit_errors": [],
        "one_number": {"one_number": 42.0, "finite": True},
        "twin": {**clean_out["twin"], "changed_kwh": True, "changed_writes": False},
    }
    arm("realistic contract accepts clean active-twin house", _realistic_failure_reasons(real_clean) == [])
    arm("realistic contract catches DHW shortfall", any("dhw_shortfall_k" in e for e in _realistic_failure_reasons({**real_clean, "dhw_shortfall_k": 0.5})))
    arm("realistic contract catches broken hard limit", any("hard_limit:" in e for e in _realistic_failure_reasons({**real_clean, "hard_limit_errors": ["dhw_over_max=74.0"]})))
    arm("realistic contract catches inactive unchanged twin", "twin:inactive_unchanged" in _realistic_failure_reasons({**real_clean, "twin": {**real_clean["twin"], "changed_kwh": False, "changed_writes": False}}))
    arm("realistic contract catches invalid one_number", "one_number_invalid" in _realistic_failure_reasons({**real_clean, "one_number": {"one_number": float("nan"), "finite": False}}))
    arm("synthetic_breadth ignores DHW shortfall and unchanged twin", _synthetic_breadth_failure_reasons({**real_clean, "dhw_shortfall_k": 1.2, "twin": {**real_clean["twin"], "changed_kwh": False, "changed_writes": False}}) == [])

    # 15. Part 2: SUSPECT_IDENTICAL cross-run detector.
    rec_a = {**real_clean, "name": "house-a", "config_hash": "aaa1", "kwh": 10.0, "dhw_kwh": 2.0, "max_tot": 3.0, "status": "optimal", "cycles": [[0.1, 1, 1]], "pv_surplus_kwh": 0.0}
    rec_b = {**rec_a, "name": "house-b", "config_hash": "bbb2"}
    rec_dup_cfg = {**rec_a, "name": "house-a-dup", "config_hash": "aaa1"}
    sus_hit = detect_suspect_identical([rec_a, rec_b])
    sus_same_cfg = detect_suspect_identical([rec_a, rec_dup_cfg])
    arm("SUSPECT_IDENTICAL flags distinct configs with identical outcomes", len(sus_hit) == 1 and sus_hit[0]["status"] == "SUSPECT_IDENTICAL")
    arm("null control: SUSPECT_IDENTICAL ignores identical config rerun", sus_same_cfg == [])

    # 16. Part 2: docstring & TYPE_CHECKING stripping while keeping imports/runtime constants conservative.
    doc_a = '"""mod a"""\nfrom typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    from . import foo\nC = 1\ndef f():\n    """doc a"""\n    return 1\n'
    doc_b = '"""mod b"""\nfrom typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    from . import bar\nC = 1\ndef f():\n    """doc b"""\n    return 1\n'
    imp_b = '"""mod b"""\nimport os\nfrom typing import TYPE_CHECKING\nC = 1\ndef f():\n    return 1\n'
    fa, _, ma = _top_level_symbol_map(doc_a)
    fb, _, mb = _top_level_symbol_map(doc_b)
    _, _, mimp = _top_level_symbol_map(imp_b)
    arm("docstring and TYPE_CHECKING edits do not move symbol map", fa == fb and ma == mb)
    arm("runtime import edit still triggers reaches_all fingerprint change", ma != mimp)

    # 17. Part 2: Pass 0 + 4-pass ordering + bounded ProcessPoolExecutor smoke test.
    plan = select_pr_plan(
        {
            "curated": [
                {"name": curated_houses[0]["name"], "cpu_s": 1.0, "funcs": [f"{REPO_PREFIX}a.py:f"], "taxonomy": tax_list[0]},
                {"name": curated_houses[1]["name"], "cpu_s": 1.0, "funcs": [f"{REPO_PREFIX}a.py:f"], "taxonomy": tax_list[1]},
                {"name": curated_houses[11]["name"], "cpu_s": 1.0, "funcs": [f"{REPO_PREFIX}a.py:f"], "taxonomy": tax_list[11]},
            ],
            "houses": [{"i": 7, "cpu_s": 1.0, "funcs": [f"{REPO_PREFIX}a.py:f"]}],
        },
        [curated_houses[0], curated_houses[1], curated_houses[11]],
        reaches_all=False,
        changed_funcs={f"{REPO_PREFIX}a.py:f"},
        budget_s=10.0,
    )
    passes = [s["pass"] for s in plan["selected"]]
    arm("Pass 0 + 4-pass selector orders Pass 1 before Pass 4", bool(plan["pass0_probes"]) and passes[0] == 1 and passes[-1] == 4, f"passes={passes}")
    pool_out = run_selected_tasks(
        [
            {"kind": "curated", "entry": curated_houses[0]},
            {"kind": "curated", "entry": curated_houses[1]},
        ],
        workers=2,
    )
    arm("bounded ProcessPoolExecutor executes curated houses in parallel", len(pool_out) == 2 and all(_realistic_failure_reasons(o) == [] for o in pool_out), f"errs={[(_realistic_failure_reasons(o)) for o in pool_out]}")

    if fails:
        for f in fails:
            print(f"FAIL {f}", file=sys.stderr)
        print(f"SELF-TEST failed ({len(fails)}/{arms} arms)")
        return 1
    print(f"SELF-TEST passed ({arms} arms)")
    return 0


def _report_suspects(records: list[Mapping[str, Any]]) -> list[dict[str, Any]]:
    suspects = detect_suspect_identical(records)
    for sus in suspects:
        print(f"SUSPECT_IDENTICAL sig={sus['outcome_signature']} names={sus['names']}")
    return suspects


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Whole-house setup outcome checks and PR reach selector.")
    parser.add_argument("--self-test", action="store_true", help="Run fast deterministic self-tests.")
    parser.add_argument("--allow-known-d2-red", action="store_true", help="Document pre-D2 combi #4942/#4938 red instead of failing.")
    parser.add_argument("--curated", action="store_true", help="Run all curated realistic houses and refused contract fixtures.")
    parser.add_argument("--nightly", action="store_true", help="Run full nightly suite (163 houses + curated + refused + 55 combi + cooling).")
    parser.add_argument("--emit-reach", type=Path, help="Write per-house sys.monitoring reach map JSON to PATH.")
    parser.add_argument("--select", action="store_true", help="Select PR houses from reach artifact and git diff.")
    parser.add_argument("--reach-map", type=Path, help="Path to nightly reach map JSON.")
    parser.add_argument("--diff", default="origin/main", help="Base ref for PR diff reach selection.")
    parser.add_argument("--budget-s", type=float, default=PR_BUDGET_SECONDS, help="PR selection CPU budget in seconds.")
    parser.add_argument("--workers", type=int, default=DEFAULT_PR_WORKERS, help="Max ProcessPoolExecutor workers for PR selector.")
    parser.add_argument("--probe-combi", action="store_true", help="Run 55 combi 24 h lane + #4942 + #4939/#4941 checks.")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test(allow_known_d2_red=args.allow_known_d2_red)

    if args.curated:
        curated = load_curated_fixture()
        ref_res = run_refused_contract(curated["refused"])
        described, desc_status = load_described_installs()
        if desc_status == "PENDING_PREREQ":
            print(f"PENDING_PREREQ: {BUNDLES_PATH.relative_to(ROOT)} has no 'described' list")
        tasks = [{"kind": "curated", "entry": h} for h in curated["houses"]]
        outs = run_selected_tasks(tasks, workers=args.workers)
        failed = ref_res["failed"]
        for r in ref_res["results"]:
            if not r["ok"]:
                print(f"FAIL refused {r['name']}: actual={r['actual']} expected={r['expected']}", file=sys.stderr)
        for out in outs:
            errs = _realistic_failure_reasons(out, allow_known_d2_red=args.allow_known_d2_red)
            if errs:
                failed += 1
                print(f"FAIL curated {out['name']}: {', '.join(errs)}", file=sys.stderr)
        suspects = _report_suspects(outs)
        print(
            f"RESULT setup_curated houses={len(outs)} refused_checked={ref_res['checked']} "
            f"described={len(described)} ({desc_status}) failed={failed} suspects={len(suspects)}"
        )
        return 0 if failed == 0 else 1

    if args.select:
        curated = load_curated_fixture()
        curated_houses = curated["houses"]
        ref_res = run_refused_contract(curated["refused"])
        cf_probe = check_copy_filter_self_test()
        probe_failed = int(not ref_res["ok"]) + int(not cf_probe["ok"])
        if not ref_res["ok"]:
            print(f"FAIL pass0 refused_contract: {ref_res['results']}", file=sys.stderr)
        if not cf_probe["ok"]:
            print(f"FAIL pass0 copy_filter: {cf_probe}", file=sys.stderr)

        reach_data = None
        if args.reach_map and args.reach_map.is_file():
            try:
                reach_data = json.loads(args.reach_map.read_text())
            except (OSError, ValueError):
                reach_data = None
        reaches_all, changed_funcs, reasons = diff_changed_symbols(args.diff, ROOT)

        artifact_ok = (
            isinstance(reach_data, Mapping)
            and isinstance(reach_data.get("houses"), list)
            and bool(reach_data["houses"])
            and isinstance(reach_data.get("rows"), list)
            and bool(reach_data["rows"])
            and reach_data.get("catalog_hash") == compute_catalog_hash(reach_data["rows"], curated_houses)
        )
        if not artifact_ok:
            plan = select_pr_plan(
                None,
                curated_houses,
                reaches_all=True,
                changed_funcs=set(),
                budget_s=args.budget_s,
            )
            rows: list[Mapping[str, Any]] = []
            print(f"reach artifact missing/unreadable/stale; direct curated+probe fallback ({reasons})")
        else:
            assert isinstance(reach_data, Mapping)
            rows = reach_data["rows"]
            plan = select_pr_plan(
                reach_data,
                curated_houses,
                reaches_all=reaches_all,
                changed_funcs=changed_funcs,
                budget_s=args.budget_s,
            )
        chosen = plan["selected"]
        reached = int(plan["reached"])
        left = max(0, reached - len(chosen))
        print(f"reached {reached}, run {len(chosen)}, left to the night {left}")
        if not chosen:
            return 0 if probe_failed == 0 else 1

        spec = M.load_population()[2] if any(s["kind"] == "breadth" for s in chosen) else {}
        tasks: list[dict[str, Any]] = []
        failed = probe_failed
        for item in chosen:
            if item["kind"] == "curated":
                tasks.append({"kind": "curated", "entry": item["entry"]})
            else:
                idx = int(item["i"])
                if idx < 0 or idx >= len(rows):
                    failed += 1
                    print(f"FAIL setup_outcomes house={idx}: index out of range (total={len(rows)})", file=sys.stderr)
                    continue
                tasks.append({"kind": "breadth", "i": idx, "row": rows[idx], "spec": spec})

        outs = run_selected_tasks(tasks, workers=args.workers)
        for out in outs:
            if out.get("contract") == CONTRACT_REALISTIC:
                errs = _realistic_failure_reasons(out, allow_known_d2_red=args.allow_known_d2_red)
                label = f"curated {out.get('name')}"
            else:
                errs = _synthetic_breadth_failure_reasons(out)
                label = f"house={out.get('i')}"
            if errs:
                failed += 1
                print(f"FAIL setup_outcomes {label}: {', '.join(errs)}", file=sys.stderr)
        _report_suspects(outs)
        return 0 if failed == 0 else 1

    if args.probe_combi:
        c24 = check_combi_24h_lane()
        c42 = check_combi_cap_4942((6,))
        c39 = check_combi_step_size_4939_4941()
        print(json.dumps({"combi_24h": c24, "combi_4942": c42, "combi_4939_4941": c39}))
        return 0 if (c24["ok"] and c42["ok"] and c39["ok"]) else 1

    if args.nightly:
        curated = load_curated_fixture()
        curated_houses = curated["houses"]
        ref_res = run_refused_contract(curated["refused"])
        described, desc_status = load_described_installs()
        if desc_status == "PENDING_PREREQ":
            print(f"PENDING_PREREQ: {BUNDLES_PATH.relative_to(ROOT)} has no 'described' list")
        built = M.houses()
        rows = built["houses"]
        _, _, spec = M.load_population()
        reach_entries: list[dict[str, Any]] = []
        curated_reach: list[dict[str, Any]] = []
        all_outs: list[dict[str, Any]] = []
        failed = ref_res["failed"]
        for h in curated_houses:
            t0 = time.process_time()
            with ReachRecorder(ROOT) as rr:
                out_c = run_curated_house(h, do_twin=True)
            cpu_s = round(time.process_time() - t0, 3)
            curated_reach.append({
                "name": h["name"],
                "tier": h["tier"],
                "cpu_s": cpu_s,
                "taxonomy": out_c["taxonomy"],
                "funcs": sorted(rr.hits),
            })
            all_outs.append(out_c)
            errs = _realistic_failure_reasons(out_c, allow_known_d2_red=args.allow_known_d2_red)
            if errs:
                failed += 1
                print(f"FAIL setup_outcomes curated {h['name']}: {', '.join(errs)}", file=sys.stderr)
        for i, row in enumerate(rows):
            t0 = time.process_time()
            with ReachRecorder(ROOT) as rr:
                out = run_house(i, row, spec, do_twin=True)
            cpu_s = round(time.process_time() - t0, 3)
            reach_entries.append({
                "i": i,
                "cpu_s": cpu_s,
                "taxonomy": out.get("taxonomy"),
                "funcs": sorted(rr.hits),
            })
            all_outs.append(out)
            errs = _synthetic_breadth_failure_reasons(out)
            if errs:
                failed += 1
                print(f"FAIL setup_outcomes house={i}: {', '.join(errs)}", file=sys.stderr)
        suspects = _report_suspects(all_outs)
        if args.emit_reach is not None:
            args.emit_reach.parent.mkdir(parents=True, exist_ok=True)
            args.emit_reach.write_text(json.dumps({
                "catalog_hash": compute_catalog_hash(rows, curated_houses),
                "provisional_shard_cap_min": PROVISIONAL_SHARD_CAP_MINUTES,
                "nightly_share": list(NIGHTLY_SHARE),
                "probes": ["refused_contract", "copy_filter", "taxonomy_partitions"],
                "rows": rows,
                "curated": curated_reach,
                "houses": reach_entries,
            }))
        c24 = check_combi_24h_lane()
        c42 = check_combi_cap_4942((6,))
        c39 = check_combi_step_size_4939_4941()
        cool = check_cooling_all()
        print(
            f"RESULT setup_outcomes houses={len(rows)} curated={len(curated_houses)} "
            f"refused_checked={ref_res['checked']} described={len(described)} ({desc_status}) "
            f"failed={failed} suspects={len(suspects)} "
            f"combi24_ok={c24['ok']} combi4942_ok={c42['ok']} combi39_41_ok={c39['ok']} "
            f"cooling_ok={cool['ok']}"
        )
        ok_all = failed == 0 and cool["ok"] and c39["ok"]
        if not args.allow_known_d2_red:
            ok_all = ok_all and c24["ok"] and c42["ok"]
        return 0 if ok_all else 1

    return run_self_test(allow_known_d2_red=args.allow_known_d2_red)


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# Metric: count of service end-to-end oracle failures across all 18 services (exact).
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3-twin/h2_services_e2e.py
# Expected: failures >= 0; perturbation flips service behaviour in-memory and moves failure count.
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64 (4 vCPU container)
from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "custom_components"))
sys.path.insert(0, str(ROOT / "tests"))

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import SupportsResponse
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.util import dt as dt_util

from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import (
    assistant_flow,
    away as away_mode,
    boost,
    const,
    coordinator as coord_mod,
    debugger,
    services,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.thermal_model import ThermalParameters, dhw_enabled_from_config, two_zone_from_config

try:
    from homeassistant.helpers import storage as ha_storage
except ImportError:
    ha_storage = None


class _RecordingServices:
    def __init__(self):
        self.handlers = {}
        self.schemas = {}
        self.supports_response = {}
        self.calls = []

    def async_register(self, domain, name, handler, schema=None, supports_response=SupportsResponse.NONE):
        self.handlers[name] = handler
        self.schemas[name] = schema
        self.supports_response[name] = supports_response

    async def async_call(self, domain, service, service_data=None, blocking=False, **kwargs):
        self.calls.append((domain, service, service_data))


def _seed_prices(hass, entity_id="sensor.prices", hours=48, base=0.5):
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set(
        entity_id,
        FakeState(
            str(base),
            attributes={
                "raw_today": [
                    {"start": (now + timedelta(hours=h)).isoformat(), "value": round(base + 0.25 * (h % 4), 3)}
                    for h in range(hours)
                ]
            },
        ),
    )


def _seed_weather(hass, entity_id="weather.home", hours=48, temp=2.0):
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set(
        entity_id,
        FakeState("cloudy", attributes={"temperature": temp}),
    )
    return [
        {"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": temp + 0.5 * (h % 3), "condition": "cloudy"}
        for h in range(hours)
    ]


def _make_env(extra_data=None, extra_options=None, entry_id="entry_1", states=None, dhw=True):
    hass = FakeHass()
    rec = _RecordingServices()
    hass.services = rec
    services.async_register_services(hass)
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("2.0"))
    hass.states.set("sensor.dhw_temp", FakeState("52.0"))
    hass.states.set("sensor.buffer_temp", FakeState("40.0"))
    hass.states.set("sensor.power", FakeState("1.5"))
    hass.states.set("sensor.valve_target", FakeState("21.0"))
    hass.states.set("sensor.lower_floor", FakeState("20.8"))
    hass.states.set("switch.hp_supply", FakeState("on"))
    hass.states.set("binary_sensor.stove", FakeState("off"))
    hass.states.set("calendar.holidays", FakeState("off"))
    hass.states.set("person.alice", FakeState("home"))
    _seed_prices(hass)
    forecast = _seed_weather(hass)
    for eid, st in (states or {}).items():
        hass.states.set(eid, st)

    data = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_PRICE_SOURCE: "entity",
        const.CONF_PRICE_ENTITY: "sensor.prices",
        const.CONF_AWAY_PRESENCE_ENTITY: "person.alice",
        const.CONF_HOLIDAY_CALENDAR_ENTITY: "calendar.holidays",
    }
    if dhw:
        data[const.CONF_DHW_TANK_VOLUME] = 180.0
        data[const.CONF_DHW_ENABLED] = True
    else:
        data[const.CONF_DHW_ENABLED] = False
    data.update(extra_data or {})
    options = dict(extra_options or {})
    entry = FakeEntry(data=data, options=options, entry_id=entry_id)
    entry.state = ConfigEntryState.LOADED
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    coord._weather_forecast = forecast
    entry.runtime_data = coord
    hass.config_entries.entries.append(entry)
    asyncio.run(boost.restore_session(coord, coord._adopt_away_override, coord.effective_config, lambda eid: (None, {})))
    return hass, entry, coord, rec


def _attach_entry(hass, entry_id, data, options=None, dhw=True):
    d = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_PRICE_SOURCE: "entity",
        const.CONF_PRICE_ENTITY: "sensor.prices",
    }
    if dhw:
        d[const.CONF_DHW_TANK_VOLUME] = 180.0
        d[const.CONF_DHW_ENABLED] = True
    else:
        d[const.CONF_DHW_ENABLED] = False
    d.update(data)
    e = FakeEntry(data=d, options=dict(options or {}), entry_id=entry_id)
    e.state = ConfigEntryState.LOADED
    c = HeatPumpOptimizerCoordinator(hass, e)
    c._weather_forecast = _seed_weather(hass)
    e.runtime_data = c
    hass.config_entries.entries.append(e)
    return e, c


def _restart(hass, entry):
    """Build a fresh coordinator over the same entry and persisted FakeHass storage."""
    c2 = HeatPumpOptimizerCoordinator(hass, entry)
    c2._weather_forecast = _seed_weather(hass)
    entry.runtime_data = c2
    asyncio.run(c2._async_load_accuracy())
    asyncio.run(c2._async_load_manual_plan())
    asyncio.run(c2._learned.async_load())
    asyncio.run(c2._dhw_learner.async_load_profile())
    asyncio.run(boost.restore_session(c2, c2._adopt_away_override, c2.effective_config, lambda eid: (None, {})))
    asyncio.run(c2._update_current_state())
    return c2


def _call(rec, name, data):
    validated = rec.schemas[name](data) if rec.schemas[name] is not None else data
    call = SimpleNamespace(domain=const.DOMAIN, service=name, data=validated, context=SimpleNamespace(user_id=None))
    return asyncio.run(rec.handlers[name](call))


def _flush(hass):
    async def _go():
        for _ in range(3):
            await asyncio.sleep(0)
    asyncio.run(_go())


def _run_suite(perturb_manual_clear=False):
    failures = []
    passed = []
    notes = []

    def check(label, ok, detail=""):
        if ok:
            passed.append(f"{label}: {detail}" if detail else label)
        else:
            failures.append(f"{label}: {detail}" if detail else label)

    # ---- 1. run_optimization ----
    hass, entry, coord, rec = _make_env()
    asyncio.run(coord._update_current_state())
    # Mock fetch_prices failure -> must raise HomeAssistantError
    with mock.patch.object(services, "async_optimize_now", return_value="no_prices"):
        try:
            _call(rec, "run_optimization", {})
            check("run_optimization.no_prices_raises", False, "returned cleanly")
        except HomeAssistantError as err:
            check("run_optimization.no_prices_raises", err.translation_key == "run_optimization_no_prices", err.translation_key)
    # Real run_optimization call against FakeHass prices + weather
    try:
        _call(rec, "run_optimization", {})
        check("run_optimization.live_solve", coord.data is not None and coord.data.get("optimization_status") is not None,
              f"status={coord.data.get('optimization_status') if coord.data else None}")
    except Exception as err:
        check("run_optimization.live_solve", False, f"{type(err).__name__}: {err}")

    # ---- 2. set_away + restart + state interactions ----
    hass, entry, coord, rec = _make_env()
    asyncio.run(coord._update_current_state())
    future = (dt_util.now() + timedelta(hours=12)).replace(microsecond=0).isoformat()
    # Set return_time while away is off -> stores without turning away on
    _call(rec, "set_away", {"return_time": future})
    check("set_away.return_while_off", (not coord.away_state.override_active) and coord.away_state.override_return_iso is not None,
          f"active={coord.away_state.override_active} ret={coord.away_state.override_return_iso}")
    # Turn away on (keep return_time)
    _call(rec, "set_away", {"active": True})
    check("set_away.activate_keeps_return", coord.away_state.override_active and coord.away_state.override_return_iso is not None,
          f"active={coord.away_state.override_active} ret={coord.away_state.override_return_iso}")
    # Restart persists away + return_time
    coord2 = _restart(hass, entry)
    check("set_away.restart_persists", coord2.away_state.override_active and coord2.away_state.override_return_iso is not None,
          f"active={coord2.away_state.override_active} ret={coord2.away_state.override_return_iso}")
    # Past return_time while active=True: observe behaviour!
    past = (dt_util.now() - timedelta(hours=2)).replace(microsecond=0).isoformat()
    _call(rec, "set_away", {"active": True, "return_time": past})
    notes.append(f"set_away.past_return_with_active_true -> active={coord2.away_state.override_active} ret={coord2.away_state.override_return_iso}")
    # Invalid return_time refused
    try:
        _call(rec, "set_away", {"return_time": "not-a-date"})
        check("set_away.invalid_return_refused", False, "accepted")
    except ServiceValidationError as err:
        check("set_away.invalid_return_refused", err.translation_key == "away_invalid_return_time", err.translation_key)
    # Turning active=False clears return_time even if return_time is also passed
    _call(rec, "set_away", {"active": True, "return_time": future})
    _call(rec, "set_away", {"active": False, "return_time": future})
    check("set_away.off_clears_return", (not coord2.away_state.override_active) and coord2.away_state.override_return_iso is None,
          f"active={coord2.away_state.override_active} ret={coord2.away_state.override_return_iso}")
    # Holiday calendar + presence interaction: set away via presence=not_home while override off
    hass.states.set("person.alice", FakeState("not_home"))
    hass.states.set("calendar.holidays", FakeState("on", attributes={
        "start_time": dt_util.now().isoformat(),
        "end_time": (dt_util.now() + timedelta(days=2)).isoformat(),
    }))
    asyncio.run(coord2._update_current_state())
    _call(rec, "set_away", {"active": False})
    notes.append(f"set_away.presence_not_home_override_off -> override={coord2.away_state.override_active} away_active={coord2.away_state.active}")

    # ---- 3. set_mode + multi-entry + restart ----
    hass, entry, coord, rec = _make_env()
    e2, c2 = _attach_entry(hass, "entry_2", {})
    for m in ("comfort", "economy", "boost", "off", "auto"):
        _call(rec, "set_mode", {"mode": m})
        check(f"set_mode.{m}_both_entries", coord._mode == m and c2._mode == m, f"c1={coord._mode} c2={c2._mode}")
    _call(rec, "set_mode", {"mode": "economy"})
    c1_r = _restart(hass, entry)
    check("set_mode.restart_persists", c1_r._mode == "economy", f"mode={c1_r._mode}")

    # ---- 4. set_boost (boost + block + all + extend + tankless + restart) ----
    hass, entry, coord, rec = _make_env()
    et, ct = _attach_entry(hass, "entry_tankless", {}, dhw=False)
    # DHW boost refused when targeting tankless entry
    try:
        _call(rec, "set_boost", {"channel": "dhw", "active": True, "entry_id": "entry_tankless"})
        check("set_boost.dhw_tankless_refused", False, "accepted")
    except ServiceValidationError as err:
        check("set_boost.dhw_tankless_refused", err.translation_key == "boost_no_hot_water", err.translation_key)
    # Single-channel block with duration refused
    try:
        _call(rec, "set_boost", {"channel": "dhw", "block": True, "duration": 60, "entry_id": "entry_1"})
        check("set_boost.single_block_duration_refused", False, "accepted")
    except ServiceValidationError as err:
        check("set_boost.single_block_duration_refused", err.translation_key == "block_length_needs_all", err.translation_key)
    # channel=all without block refused
    try:
        _call(rec, "set_boost", {"channel": "all", "block": False, "entry_id": "entry_1"})
        check("set_boost.all_without_block_refused", False, "accepted")
    except ServiceValidationError as err:
        check("set_boost.all_without_block_refused", err.translation_key == "boost_all_needs_block", err.translation_key)
    # duration=14 and duration=481 refused
    for bad_d in (14, 481, float("nan"), float("inf")):
        try:
            _call(rec, "set_boost", {"channel": "space", "duration": bad_d, "entry_id": "entry_1"})
            check(f"set_boost.bad_duration_{bad_d}", False, "accepted")
        except ServiceValidationError as err:
            check(f"set_boost.bad_duration_{bad_d}", err.translation_key == "boost_invalid_duration", err.translation_key)
    # duration + extend together refused
    try:
        _call(rec, "set_boost", {"channel": "space", "duration": 60, "extend": 30, "entry_id": "entry_1"})
        check("set_boost.duration_and_extend_refused", False, "accepted")
    except Exception:
        check("set_boost.duration_and_extend_refused", True, "rejected by vol.Exclusive")
    # Valid space boost, extend capped at 8h, restart persists
    _call(rec, "set_boost", {"channel": "space", "duration": 300, "entry_id": "entry_1"})
    _call(rec, "set_boost", {"channel": "space", "extend": 300, "entry_id": "entry_1"})
    held = boost.held_for(coord)
    len_h = held.length_of("space").total_seconds() / 3600.0
    check("set_boost.extend_capped_8h", abs(len_h - 8.0) < 0.05, f"length_h={len_h:.2f}")
    # Extend on stopped dhw starts boost of that length
    _call(rec, "set_boost", {"channel": "dhw", "extend": 45, "entry_id": "entry_1"})
    check("set_boost.extend_stopped_starts", abs(held.length_of("dhw").total_seconds() / 60.0 - 45.0) < 1.0,
          f"dhw_min={held.length_of('dhw').total_seconds()/60:.1f}")
    # Block all with duration + extend + tankless all-block
    _call(rec, "set_boost", {"channel": "all", "block": True, "duration": 90, "entry_id": "entry_1"})
    check("set_boost.block_all_sets_both", held.block_active("space", dt_util.now()) and held.block_active("dhw", dt_util.now()),
          f"blocked={list(held.blocked)}")
    # Verify block_all clears boosts on both channels
    check("set_boost.block_clears_boost", "space" not in held.until and "dhw" not in held.until,
          f"until={list(held.until)}")
    _call(rec, "set_boost", {"channel": "all", "block": True, "duration": 60, "entry_id": "entry_tankless"})
    check("set_boost.block_all_tankless", boost.held_for(ct).block_active("space", dt_util.now()) and "dhw" not in boost.held_for(ct).blocked,
          f"blocked={list(boost.held_for(ct).blocked)}")
    # Restart persists block_all duration
    c1_r = _restart(hass, entry)
    hr = boost.held_for(c1_r)
    check("set_boost.block_restart_persists", hr.block_active("space", dt_util.now()) and abs(hr.length_of("space", block=True).total_seconds()/60 - 90) < 1.0,
          f"space_min={hr.length_of('space', block=True).total_seconds()/60:.1f}")
    # Wait: what about active=False block=True channel=all?
    _call(rec, "set_boost", {"channel": "all", "block": True, "active": False, "entry_id": "entry_1"})
    check("set_boost.block_all_clear", not hr.blocked, f"blocked={list(hr.blocked)}")
    # CHECK: what if channel="dhw", active=False, block=False on tankless?
    try:
        _call(rec, "set_boost", {"channel": "dhw", "active": False, "entry_id": "entry_tankless"})
        check("set_boost.dhw_stop_tankless_allowed", True, "ok")
    except Exception as err:
        check("set_boost.dhw_stop_tankless_allowed", False, f"{type(err).__name__}: {err}")
    # CHECK: what if duration is passed to channel="space", active=False?
    # Note: services.yaml says duration is start length, active=False stops; check it stops!
    _call(rec, "set_boost", {"channel": "space", "duration": 120, "entry_id": "entry_1"})
    _call(rec, "set_boost", {"channel": "space", "active": False, "duration": 60, "entry_id": "entry_1"})
    check("set_boost.inactive_stops_even_with_duration", not hr.active("space", dt_util.now()), f"until={list(hr.until)}")
    # CHECK: boost with channel="all", block=True, extend=60 when only space is blocked (dhw was cleared):
    _call(rec, "set_boost", {"channel": "space", "block": True, "entry_id": "entry_1"})
    _call(rec, "set_boost", {"channel": "all", "block": True, "extend": 60, "entry_id": "entry_1"})
    check("set_boost.block_all_extend_only_live", hr.block_active("space", dt_util.now()) and not hr.block_active("dhw", dt_util.now()),
          f"blocked={list(hr.blocked)}")

    # ---- 5. set_thermal_parameters ----
    hass, entry, coord, rec = _make_env()
    et, ct = _attach_entry(hass, "entry_tankless", {}, dhw=False)
    e2z, c2z = _attach_entry(hass, "entry_2z", {
        const.CONF_TWO_ZONE_MODE: "on",
        const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower_floor",
        const.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0,
        const.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0,
    })
    # Tankless refuses dhw_windows and dhw_tank_volume
    for k, v in (("dhw_windows", "06:00-08:00"), ("dhw_tank_volume", 200)):
        try:
            _call(rec, "set_thermal_parameters", {k: v, "entry_id": "entry_tankless"})
            check(f"set_thermal_parameters.tankless_refuses_{k}", False, "accepted")
        except ServiceValidationError as err:
            check(f"set_thermal_parameters.tankless_refuses_{k}", err.translation_key == "set_thermal_params_no_hot_water", err.translation_key)
    # Multi-entry atomic refusal: omit entry_id with dhw_tank_volume -> must NOT write entry_1 either!
    old_vol = coord.thermal_params.dhw_tank_volume
    try:
        _call(rec, "set_thermal_parameters", {"dhw_tank_volume": 300, "window_area": 19.0})
        check("set_thermal_parameters.multi_atomic_refusal", False, "accepted")
    except ServiceValidationError:
        check("set_thermal_parameters.multi_atomic_refusal", coord.thermal_params.dhw_tank_volume == old_vol and "window_area" not in entry.options,
              f"vol={coord.thermal_params.dhw_tank_volume} opt={entry.options}")
    # One-zone refuses zone fields
    try:
        _call(rec, "set_thermal_parameters", {"upper_floor_thermal_mass": 4.0, "entry_id": "entry_1"})
        # Wait: in auto mode, does upper_floor_thermal_mass turn it two-zone?!
        notes.append(f"set_thermal_parameters.auto_1z_with_upper_mass -> two_zone_before={two_zone_from_config(coord.effective_config)} options_has={ 'upper_floor_thermal_mass' in entry.options }")
    except ServiceValidationError as err:
        check("set_thermal_parameters.1z_refuses_zone_field", True, err.translation_key)
    # Explicit two_zone_mode='off' refuses zone fields
    e1z, c1z = _attach_entry(hass, "entry_1z_off", {const.CONF_TWO_ZONE_MODE: "off"})
    try:
        _call(rec, "set_thermal_parameters", {"upper_floor_thermal_mass": 4.0, "entry_id": "entry_1z_off"})
        check("set_thermal_parameters.1z_off_refuses_zone_field", False, "accepted")
    except ServiceValidationError as err:
        check("set_thermal_parameters.1z_off_refuses_zone_field", err.translation_key == "set_thermal_params_zone_field_one_zone", err.translation_key)
    # Two-zone refuses single-zone house fields
    for k, v in (("house_thermal_mass", 12.0), ("house_heat_loss_coefficient", 0.2)):
        try:
            _call(rec, "set_thermal_parameters", {k: v, "entry_id": "entry_2z"})
            check(f"set_thermal_parameters.2z_refuses_{k}", False, "accepted")
        except ServiceValidationError as err:
            check(f"set_thermal_parameters.2z_refuses_{k}", err.translation_key == "set_thermal_params_house_field_two_zone", err.translation_key)
    # PROBE: auto one-zone receiving BOTH house_thermal_mass AND upper_floor_thermal_mass!
    eauto, cauto = _attach_entry(hass, "entry_auto_both", {})
    was_2z = two_zone_from_config(cauto.effective_config)
    try:
        _call(rec, "set_thermal_parameters", {"house_thermal_mass": 12.0, "upper_floor_thermal_mass": 4.0, "entry_id": "entry_auto_both"})
        now_2z = two_zone_from_config({**eauto.data, **eauto.options})
        check("set_thermal_parameters.auto_mixed_house_and_zone_refused", not (not was_2z and now_2z and "house_thermal_mass" in eauto.options),
              f"was_2z={was_2z} now_2z={now_2z} wrote_house={'house_thermal_mass' in eauto.options} wrote_upper={'upper_floor_thermal_mass' in eauto.options}")
    except ServiceValidationError as err:
        check("set_thermal_parameters.auto_mixed_house_and_zone_refused", True, err.translation_key)
    # Quiet off window overlapping dhw_windows refused
    try:
        _call(rec, "set_thermal_parameters", {"dhw_windows": "06:00-08:00", "quiet_off_windows": "07:00-09:00", "entry_id": "entry_1"})
        check("set_thermal_parameters.overlap_refused", False, "accepted")
    except ServiceValidationError as err:
        check("set_thermal_parameters.overlap_refused", "quiet_windows_overlap" in err.translation_key, err.translation_key)
    # Invalid dhw_windows refused
    try:
        _call(rec, "set_thermal_parameters", {"dhw_windows": "25:99-26:00", "entry_id": "entry_1"})
        check("set_thermal_parameters.invalid_dhw_windows_refused", False, "accepted")
    except ServiceValidationError as err:
        check("set_thermal_parameters.invalid_dhw_windows_refused", err.translation_key.startswith("windows_"), err.translation_key)
    # Deadband violation refused
    try:
        _call(rec, "set_thermal_parameters", {"dhw_setpoint": 50, "dhw_min_temperature": 49, "entry_id": "entry_1"})
        check("set_thermal_parameters.deadband_refused", False, "accepted")
    except ServiceValidationError as err:
        check("set_thermal_parameters.deadband_refused", err.translation_key == "set_thermal_params_dhw_min_no_deadband", err.translation_key)
    # Valid write of buffer_cooling_rate (in-bounds 2.0 vs clipped 4.2), dhw_cooling_rate, weekly dhw_windows, quiet windows, ecl110
    _call(rec, "set_thermal_parameters", {
        "buffer_cooling_rate": 2.0,
        "dhw_cooling_rate": 0.45,
        "dhw_windows": "weekdays 06:00-08:00, weekend 08:00-10:00",
        "quiet_silent_windows": "14:00-18:00",
        "quiet_off_windows": "weekend 23:00-06:00",
        "silent_mode_power_fraction": 0.75,
        "ecl110_pid_time_constant_hours": 2.5,
        "ecl110_displace_min": -15,
        "ecl110_displace_max": 12,
        "entry_id": "entry_1",
    })
    check("set_thermal_parameters.buffer_rate_reseeds", abs(coord._learned.buffer_cooling_rate - 2.0) < 1e-6 and coord._learned.buffer_cooling_samples == 0,
          f"rate={coord._learned.buffer_cooling_rate} n={coord._learned.buffer_cooling_samples}")
    check("set_thermal_parameters.dhw_rate_reseeds", abs(coord._dhw_learner.standby.rate - 0.45) < 1e-6,
          f"rate={coord._dhw_learner.standby.rate}")
    check("set_thermal_parameters.ecl110_applied", coord.thermal_params.ecl110_pid_time_constant_hours == 2.5 and coord._ecl110_displace_min == -15 and coord._ecl110_displace_max == 12,
          f"tau={coord.thermal_params.ecl110_pid_time_constant_hours}")
    # Wait: check whether buffer_cooling_rate / dhw_cooling_rate persist across restart!
    c1_r = _restart(hass, entry)
    check("set_thermal_parameters.restart_buffer_rate", abs(c1_r._learned.buffer_cooling_rate - 2.0) < 1e-6,
          f"rate={c1_r._learned.buffer_cooling_rate}")
    check("set_thermal_parameters.restart_dhw_rate", abs(c1_r._dhw_learner.standby.rate - 0.45) < 1e-6,
          f"rate={c1_r._dhw_learner.standby.rate}")
    check("set_thermal_parameters.restart_quiet", c1_r.effective_config.get("quiet_silent_windows") == "14:00-18:00" and c1_r.effective_config.get("silent_mode_power_fraction") == 0.75,
          f"silent={c1_r.effective_config.get('quiet_silent_windows')} frac={c1_r.effective_config.get('silent_mode_power_fraction')}")
    # Check silent clipping when buffer_cooling_rate=6.0 (services.yaml's own example) on default 35L tank
    _call(rec, "set_thermal_parameters", {"buffer_cooling_rate": 6.0, "entry_id": "entry_1"})
    notes.append(f"set_thermal_parameters.buffer_cooling_rate=6.0 (services.yaml example) -> opt={entry.options.get('buffer_cooling_rate')} learner={c1_r._learned.buffer_cooling_rate:.3f}")

    # ---- 6. simulate_plan ----
    hass, entry, coord, rec = _make_env()
    asyncio.run(coord._update_current_state())
    # Before first plan -> must raise simulate_plan_no_plan
    try:
        _call(rec, "simulate_plan", {"target_temp": 22.0})
        check("simulate_plan.no_plan_refused", False, "accepted")
    except HomeAssistantError as err:
        check("simulate_plan.no_plan_refused", err.translation_key == "simulate_plan_no_plan", err.translation_key)
    # Run one real solve so a live plan exists
    _call(rec, "run_optimization", {})
    # Test valid simulate_plan
    res = _call(rec, "simulate_plan", {"target_temp": 22.0})
    check("simulate_plan.valid_response", "results" in res and "entry_1" in res["results"] and "error" not in res["results"]["entry_1"],
          f"keys={list(res.get('results', {}).get('entry_1', {}).keys())[:8]}")
    # Test quiet_off_windows overlap with dhw_windows refused
    try:
        _call(rec, "simulate_plan", {"dhw_windows": "06:00-08:00", "quiet_off_windows": "07:00-09:00"})
        check("simulate_plan.overlap_refused", False, "accepted")
    except ServiceValidationError as err:
        check("simulate_plan.overlap_refused", "quiet_windows_overlap" in err.translation_key, err.translation_key)
    # Test wood_price_sek_m3=0 accepted by schema (contrast with services.yaml min: 1)
    try:
        _call(rec, "simulate_plan", {"wood_price_sek_m3": 0})
        notes.append("simulate_plan.wood_price_0 accepted by schema & handler (services.yaml min=1)")
    except Exception as err:
        notes.append(f"simulate_plan.wood_price_0 raised {type(err).__name__}: {err}")
    # Test empty dhw_windows=""
    res_empty_dw = _call(rec, "simulate_plan", {"dhw_windows": ""})
    check("simulate_plan.empty_dhw_windows", "results" in res_empty_dw and "entry_1" in res_empty_dw["results"],
          f"keys={list(res_empty_dw.get('results', {}).get('entry_1', {}).keys())[:6]}")
    # Test multi-entry simulate_plan where entry 1 succeeds and entry 2 fails quiet overlap
    entry.options[const.CONF_DHW_WINDOWS] = ""
    coord._ctx = coord._ctx.__class__(
        _config=coord_mod.EntryConfig.from_mapping({**entry.data, **entry.options}),
        _thermal_params=coord._ctx._thermal_params, hass=coord._ctx.hass,
        _current_state=coord._ctx._current_state, _opt_config=coord._ctx._opt_config, tanks=coord._ctx.tanks,
    )
    e2, c2 = _attach_entry(hass, "entry_2", {const.CONF_DHW_WINDOWS: "06:00-08:00"})
    calls = []
    async def spy_sim(ov, steady=True):
        calls.append("entry_1")
        return {"ok": True}
    with mock.patch.object(coord, "async_simulate", side_effect=spy_sim), \
         mock.patch.object(c2, "async_simulate", return_value={"ok": True}):
        try:
            _call(rec, "simulate_plan", {"quiet_off_windows": "07:00-08:00"})
            check("simulate_plan.multi_entry_prevalidate_overlap", False, "should have raised")
        except ServiceValidationError:
            check("simulate_plan.multi_entry_prevalidate_overlap", len(calls) == 0,
                  f"entry_1 async_simulate ran {len(calls)} time(s) before entry_2 overlap check refused the call")

    # ---- 7. apply_schedule ----
    hass, entry, coord, rec = _make_env()
    et, ct = _attach_entry(hass, "entry_tankless", {}, dhw=False)
    res = _call(rec, "apply_schedule", {
        "day_start_hour": 6, "day_end_hour": 22,
        "dhw_windows": "weekdays 06:00-08:00, weekend 08:00-10:00",
        "quiet_silent_windows": "14:00-18:00",
        "quiet_off_windows": "weekend 23:00-07:00",
        "silent_mode_power_fraction": 0.7,
        "dhw_setpoint": 56, "dhw_min_temperature": 46,
        "comfort_temp_day": 21.5, "target_temperature": 21.0,
        "entry_id": "entry_1",
    })
    check("apply_schedule.stores_fields", "entry_1" in res.get("updated", {}) and entry.options.get("silent_mode_power_fraction") == 0.7,
          f"updated_keys={sorted(entry.options.keys())}")
    # Tankless: validates but does NOT store dhw_windows / dhw_min_temperature / dhw_setpoint
    res_tl = _call(rec, "apply_schedule", {
        "dhw_windows": "06:00-08:00", "dhw_min_temperature": 45, "dhw_setpoint": 55,
        "entry_id": "entry_tankless",
    })
    check("apply_schedule.tankless_drops_dhw", res_tl.get("updated") == {} and "dhw_windows" not in et.options and "dhw_setpoint" not in et.options,
          f"res={res_tl} opts={et.options}")
    # Explicit silent_mode_power_fraction=1.0 overwrites stored 0.7
    _call(rec, "apply_schedule", {"silent_mode_power_fraction": 1.0, "entry_id": "entry_1"})
    check("apply_schedule.fraction_1_0_overwrites", entry.options.get("silent_mode_power_fraction") == 1.0,
          f"got={entry.options.get('silent_mode_power_fraction')}")
    # Deadband violation refused
    try:
        _call(rec, "apply_schedule", {"dhw_min_temperature": 55, "dhw_setpoint": 56, "entry_id": "entry_1"})
        check("apply_schedule.deadband_refused", False, "accepted")
    except ServiceValidationError as err:
        check("apply_schedule.deadband_refused", err.translation_key == "apply_schedule_dhw_min_no_deadband", err.translation_key)
    # Day window that never opens refused (day_start_hour=22, day_end_hour=22)
    try:
        _call(rec, "apply_schedule", {"day_start_hour": 22, "day_end_hour": 22, "entry_id": "entry_1"})
        check("apply_schedule.closed_day_window_refused", False, "accepted")
    except ServiceValidationError as err:
        check("apply_schedule.closed_day_window_refused", err.translation_key.startswith("comfort_band_"), err.translation_key)
    # Empty quiet_silent_windows="" removes stored rows
    _call(rec, "apply_schedule", {"quiet_silent_windows": "", "entry_id": "entry_1"})
    check("apply_schedule.empty_quiet_clears", entry.options.get("quiet_silent_windows") == "", f"got={entry.options.get('quiet_silent_windows')!r}")

    # ---- 8. assign_entity ----
    hass, entry, coord, rec = _make_env()
    res = _call(rec, "assign_entity", {"key": "buffer_tank_temp_entity", "entity_id": "sensor.buffer_temp", "entry_id": "entry_1"})
    check("assign_entity.assigns", res == {"key": "buffer_tank_temp_entity", "entity_id": "sensor.buffer_temp"} and entry.options.get("buffer_tank_temp_entity") == "sensor.buffer_temp", str(res))
    # Clear slot
    res = _call(rec, "assign_entity", {"key": "buffer_tank_temp_entity", "entity_id": "", "entry_id": "entry_1"})
    check("assign_entity.clears_to_none", res["entity_id"] is None and entry.options.get("buffer_tank_temp_entity") is None, str(res))
    # Missing entity refused
    try:
        _call(rec, "assign_entity", {"key": "buffer_tank_temp_entity", "entity_id": "sensor.does_not_exist", "entry_id": "entry_1"})
        check("assign_entity.missing_refused", False, "accepted")
    except ServiceValidationError as err:
        check("assign_entity.missing_refused", err.translation_key == "assign_entity_missing", err.translation_key)
    # Wrong domain refused
    try:
        _call(rec, "assign_entity", {"key": "buffer_tank_temp_entity", "entity_id": "switch.hp_supply", "entry_id": "entry_1"})
        check("assign_entity.wrong_domain_refused", False, "accepted")
    except ServiceValidationError as err:
        check("assign_entity.wrong_domain_refused", err.translation_key == "assign_entity_wrong_domain", err.translation_key)
    # manual_setpoint stored for mixing_valve_target_entity, ignored for others
    res = _call(rec, "assign_entity", {"key": "mixing_valve_target_entity", "entity_id": "sensor.valve_target", "manual_setpoint": 22.5, "entry_id": "entry_1"})
    check("assign_entity.manual_setpoint_valve", res.get("manual_setpoint") == 22.5 and entry.options.get(const.CONF_MIXING_VALVE_TARGET) == 22.5, str(res))
    res2 = _call(rec, "assign_entity", {"key": "buffer_tank_temp_entity", "entity_id": "sensor.buffer_temp", "manual_setpoint": 19.0, "entry_id": "entry_1"})
    check("assign_entity.manual_setpoint_ignored_other", "manual_setpoint" not in res2 and entry.options.get(const.CONF_MIXING_VALVE_TARGET) == 22.5, str(res2))
    # Duplicate identity across two entries refused (fresh pair with identical base config)
    from heatpump_optimizer import config_flow as cf_mod
    hd, ea, ca, recd = _make_env(entry_id="ea")
    eb, cb = _attach_entry(hd, "eb", {const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp_supply"})
    eb.unique_id = cf_mod.entry_identity({**eb.data, **eb.options})
    try:
        _call(recd, "assign_entity", {"key": "heat_pump_switch_entity", "entity_id": "switch.hp_supply", "entry_id": "ea"})
        check("assign_entity.duplicate_identity_refused", False, "accepted")
    except ServiceValidationError as err:
        check("assign_entity.duplicate_identity_refused", err.translation_key == "assign_entity_duplicate", err.translation_key)

    # ---- 9. apply_topology ----
    hass, entry, coord, rec = _make_env()
    # two_tank_4way refused without wood probe
    try:
        _call(rec, "apply_topology", {"layout": "two_tank_4way", "entry_id": "entry_1"})
        check("apply_topology.two_tank_needs_wood_probe", False, "accepted")
    except ServiceValidationError as err:
        check("apply_topology.two_tank_needs_wood_probe", err.translation_key == "apply_topology_unsupported", err.translation_key)
    # tank_coupling refused on non-two-tank layout
    try:
        _call(rec, "apply_topology", {"layout": "no_valve", "tank_coupling": "joined", "entry_id": "entry_1"})
        check("apply_topology.coupling_wrong_layout_refused", False, "accepted")
    except ServiceValidationError as err:
        check("apply_topology.coupling_wrong_layout_refused", err.translation_key == "apply_topology_plumbing_layout", err.translation_key)
    # dhw=True seeds default tank volume on tankless entry
    et, ct = _attach_entry(hass, "entry_tankless", {}, dhw=False)
    et.data.pop(const.CONF_DHW_TANK_VOLUME, None)
    _call(rec, "apply_topology", {"dhw": True, "entry_id": "entry_tankless"})
    check("apply_topology.dhw_seeds_volume", et.options.get(const.CONF_DHW_ENABLED) is True and et.options.get(const.CONF_DHW_TANK_VOLUME) == const.DEFAULT_DHW_TANK_VOLUME,
          f"opts={et.options}")
    # dhw_exchanger refused when dhw=False
    try:
        _call(rec, "apply_topology", {"dhw": False, "dhw_exchanger": "jacket", "entry_id": "entry_1"})
        check("apply_topology.exchanger_no_dhw_refused", False, "accepted")
    except ServiceValidationError as err:
        check("apply_topology.exchanger_no_dhw_refused", err.translation_key == "apply_topology_exchanger_tank", err.translation_key)
    # Positions saved
    _call(rec, "apply_topology", {"layout": "no_valve", "positions": {"outdoor": [10, 20]}, "entry_id": "entry_1"})
    check("apply_topology.positions_saved", entry.options.get(const.CONF_TOPOLOGY_POSITIONS) == {"outdoor": [10.0, 20.0]}, str(entry.options.get(const.CONF_TOPOLOGY_POSITIONS)))
    # Empty call returns nothing to apply
    res_empty = _call(rec, "apply_topology", {"entry_id": "entry_1"})
    check("apply_topology.empty_returns_reason", res_empty == {"layout": None, "reason": "nothing to apply"}, str(res_empty))
    # PROBE: wood_tank_top_entity set + wood=True + two_tank_4way works
    hass.states.set("sensor.wood_top", FakeState("65.0"))
    ew, cw = _attach_entry(hass, "entry_wood", {
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
        const.CONF_WOOD_FURNACE_ENABLED: True,
        const.CONF_MIXING_VALVE_MODE: "manual",
        const.CONF_TWO_ZONE_MODE: "on",
        const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower_floor",
    })
    _call(rec, "apply_topology", {"layout": "two_tank_4way", "tank_coupling": "joined", "pump_inlet": "joining_pipe", "entry_id": "entry_wood"})
    check("apply_topology.two_tank_valid", ew.options.get(const.CONF_TOPOLOGY_LAYOUT) == "two_tank_4way" and ew.options.get("tank_coupling") == "joined",
          str(ew.options))

    # ---- 10 & 11. apply_manual_plan + clear_manual_plan + restart ----
    hass, entry, coord, rec = _make_env()
    et, ct = _attach_entry(hass, "entry_tankless", {}, dhw=False)
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    s0 = (now + timedelta(hours=1)).isoformat()
    s1 = (now + timedelta(hours=3)).isoformat()
    # Non-empty dhw_slots refused on tankless
    try:
        _call(rec, "apply_manual_plan", {"dhw_slots": [{"start": s0, "end": s1}], "entry_id": "entry_tankless"})
        check("apply_manual_plan.dhw_tankless_refused", False, "accepted")
    except ServiceValidationError as err:
        check("apply_manual_plan.dhw_tankless_refused", err.translation_key == "manual_plan_no_hot_water", err.translation_key)
    # Empty dhw_slots=[] on tankless: check what happens
    res_tl_empty = _call(rec, "apply_manual_plan", {"dhw_slots": [], "entry_id": "entry_tankless"})
    notes.append(f"apply_manual_plan.tankless_empty_dhw_slots -> {res_tl_empty.get('applied', {}).get('entry_tankless', {}).get('dhw_slots')}")
    # expires_at > 20h clamped and returns requested_expires_at
    far = (now + timedelta(hours=30)).isoformat()
    res_mp = _call(rec, "apply_manual_plan", {"space_slots": [{"start": s0, "end": s1}], "expires_at": far, "entry_id": "entry_1"})
    info = res_mp["applied"]["entry_1"]
    check("apply_manual_plan.caps_20h_requested_expires", "requested_expires_at" in info, f"keys={sorted(info.keys())}")
    # Restart persists manual override
    c1_r = _restart(hass, entry)
    check("apply_manual_plan.restart_persists", c1_r._manual_override is not None and c1_r._manual_plan_state() is not None,
          f"override={c1_r._manual_override is not None}")
    # Mode=off reports no active override
    _call(rec, "set_mode", {"mode": "off"})
    check("apply_manual_plan.off_reports_none", c1_r._manual_plan_state() is None, f"state={c1_r._manual_plan_state()}")
    # Rejected call leaves existing pin untouched
    try:
        _call(rec, "apply_manual_plan", {"space_slots": [{"start": s1, "end": s0}], "entry_id": "entry_1"})
        check("apply_manual_plan.bad_slot_keeps_existing", False, "accepted")
    except ServiceValidationError:
        check("apply_manual_plan.bad_slot_keeps_existing", c1_r._manual_override is not None, "preserved")
    # clear_manual_plan drops override across restart (with perturbation check!)
    if not perturb_manual_clear:
        res_cl = _call(rec, "clear_manual_plan", {"entry_id": "entry_1"})
    else:
        res_cl = {"cleared": []}
    c1_r2 = _restart(hass, entry)
    check("clear_manual_plan.clears_across_restart", res_cl.get("cleared") == ["entry_1"] and c1_r2._manual_override is None,
          f"cleared={res_cl} override={c1_r2._manual_override}")

    # ---- 12. restore_learned_snapshot ----
    hass, entry, coord, rec = _make_env()
    try:
        _call(rec, "restore_learned_snapshot", {"entry_id": "entry_1"})
        check("restore_learned_snapshot.empty_ring_refused", False, "accepted")
    except HomeAssistantError as err:
        check("restore_learned_snapshot.empty_ring_refused", err.translation_key == "restore_learned_snapshot_no_snapshot", err.translation_key)
    try:
        _call(rec, "restore_learned_snapshot", {"source": "refit", "entry_id": "entry_1"})
        check("restore_learned_snapshot.no_refit_refused", False, "accepted")
    except HomeAssistantError as err:
        check("restore_learned_snapshot.no_refit_refused", err.translation_key == "restore_learned_snapshot_no_refit", err.translation_key)

    # ---- 13. reset_heat_loss_learners ----
    from heatpump_optimizer import thermal_learning as tl_mod
    hass, entry, coord, rec = _make_env()
    asyncio.run(coord._learned.async_load())
    coord._learned.house_heat_loss_scale = 1.42
    coord._learned._apply_split(tl_mod.LOWER, coord._learned.splits[tl_mod.LOWER]._replace(ratio=0.77, samples=5))
    coord._learned.buffer_cooling_rate = 9.5
    coord._comfort_learner.learned_weight = 7.7
    res_rhl = _call(rec, "reset_heat_loss_learners", {"learners": ["house_heat_loss_scale"], "entry_id": "entry_1"})
    check("reset_heat_loss_learners.single_keeps_other",
          abs(coord._learned.house_heat_loss_scale - 1.0) < 1e-6
          and abs(coord._learned.splits[tl_mod.LOWER].ratio - 0.77) < 1e-6
          and abs(coord._learned.buffer_cooling_rate - 9.5) < 1e-6
          and abs(coord._comfort_learner.effective_weight - 7.7) < 1e-6,
          f"house={coord._learned.house_heat_loss_scale} lower={coord._learned.splits[tl_mod.LOWER].ratio} buf={coord._learned.buffer_cooling_rate} comfort={coord._comfort_learner.effective_weight}")
    res_rhl2 = _call(rec, "reset_heat_loss_learners", {"entry_id": "entry_1"})
    check("reset_heat_loss_learners.empty_resets_both",
          abs(coord._learned.splits[tl_mod.LOWER].ratio - 1.0) < 1e-6 and res_rhl2["learners"] == list(const.HEAT_LOSS_LEARNERS),
          f"lower={coord._learned.splits[tl_mod.LOWER].ratio} res={res_rhl2}")

    # ---- 14. factory_reset + restore undo ----
    hass, entry, coord, rec = _make_env(extra_options={const.CONF_TARGET_TEMP: 22.5})
    asyncio.run(coord._update_current_state())
    # Ensure stores read landed
    for st in (*coord_mod._restored_stores(coord), coord._snapshot_store):
        asyncio.run(st.async_load())
    # Wait: verify fake unload/setup works cleanly for factory_reset
    entry.options[const.CONF_MAIN_FUSE_A] = 25
    coord._mode = "economy"
    coord._learned.house_heat_loss_scale = 1.35
    async def _unload_ok(_eid):
        return True
    async def _setup_ok(_eid):
        return True
    async def _unload_refuse(_eid):
        return False
    with mock.patch.object(hass.config_entries, "async_unload", side_effect=_unload_ok), \
         mock.patch.object(hass.config_entries, "async_setup", side_effect=_setup_ok):
        try:
            res_fr = _call(rec, "factory_reset", {"entry_id": "entry_1", "scope": "settings"})
            check("factory_reset.settings_keeps_fuse_and_mode",
                  res_fr == {"reset": "entry_1", "scope": "settings"} and entry.options.get(const.CONF_MAIN_FUSE_A) == 25 and coord._mode == "economy" and const.CONF_TARGET_TEMP not in entry.options,
                  f"res={res_fr} opts={entry.options}")
            # Undo via restore_learned_snapshot!
            res_undo = _call(rec, "restore_learned_snapshot", {"entry_id": "entry_1"})
            check("factory_reset.undo_via_restore",
                  res_undo == {"restored": ["entry_1"]} and entry.options.get(const.CONF_TARGET_TEMP) == 22.5,
                  f"res={res_undo} opts={entry.options}")
        except Exception as err:
            check("factory_reset.settings_keeps_fuse_and_mode", False, f"{type(err).__name__}: {err}")
    # Refused unload leaves state unchanged
    with mock.patch.object(hass.config_entries, "async_unload", side_effect=_unload_refuse):
        try:
            _call(rec, "factory_reset", {"entry_id": "entry_1", "scope": "both"})
            check("factory_reset.unload_refused_raises", False, "accepted")
        except HomeAssistantError as err:
            check("factory_reset.unload_refused_raises", err.translation_key == "factory_reset_not_applied", err.translation_key)

    # ---- 15. diagnose_interval ----
    hass, entry, coord, rec = _make_env()
    res_diag = _call(rec, "diagnose_interval", {"entry_id": "entry_1"})
    check("diagnose_interval.returns_diagnosis", "diagnosis" in res_diag and "entry_1" in res_diag["diagnosis"], f"res={res_diag}")
    with mock.patch.object(coord, "async_diagnose_interval", side_effect=coord_mod.ProcessWorkerUnavailable("worker dead")):
        try:
            _call(rec, "diagnose_interval", {"entry_id": "entry_1"})
            check("diagnose_interval.worker_error_translated", False, "accepted")
        except HomeAssistantError as err:
            check("diagnose_interval.worker_error_translated", err.translation_key == "diagnose_interval_failed", err.translation_key)

    # ---- 16. debug_collect ----
    hass, entry, coord, rec = _make_env()
    res_st = _call(rec, "debug_collect", {"action": "status", "entry_id": "entry_1"})
    check("debug_collect.status_idle", res_st["debug"]["entry_1"]["active"] is False and res_st["debug"]["entry_1"]["rows"] == 0, str(res_st))
    res_start = _call(rec, "debug_collect", {"action": "start", "entry_id": "entry_1"})
    check("debug_collect.start_sets_option", entry.options.get(const.CONF_DEBUG_COLLECT) is True, f"res={res_start} opt={entry.options.get(const.CONF_DEBUG_COLLECT)}")
    # Simulate active collector and stop it
    collector = debugger.DebugCollector(hass, entry, lambda coro: coro.close())
    debugger._COLLECTORS[coord] = collector
    try:
        res_stop = _call(rec, "debug_collect", {"action": "stop", "entry_id": "entry_1"})
        check("debug_collect.stop_finalizes", collector.final is True and res_stop["debug"]["entry_1"]["final"] is True, str(res_stop))
    finally:
        debugger._COLLECTORS.pop(coord, None)

    # ---- 17. export_tuning_brief ----
    hass, entry, coord, rec = _make_env()
    opts_before = dict(entry.options)
    res_brief = _call(rec, "export_tuning_brief", {})
    check("export_tuning_brief.returns_triple_readonly",
          set(res_brief) == {"entry_id", "brief", "prompt"} and dict(entry.options) == opts_before,
          f"keys={sorted(res_brief)}")
    e2, c2 = _attach_entry(hass, "entry_2", {})
    try:
        _call(rec, "export_tuning_brief", {})
        check("export_tuning_brief.multi_requires_entry_id", False, "accepted")
    except ServiceValidationError as err:
        check("export_tuning_brief.multi_requires_entry_id", err.translation_key == "assistant_entry_id_required", err.translation_key)

    # ---- 18. suggest_settings ----
    hass, entry, coord, rec = _make_env()
    # Neither answer nor ai_task_entity
    try:
        _call(rec, "suggest_settings", {})
        check("suggest_settings.neither_refused", False, "accepted")
    except ServiceValidationError as err:
        check("suggest_settings.neither_refused", err.translation_key == "assistant_one_source", err.translation_key)
    # Both answer and ai_task_entity
    try:
        _call(rec, "suggest_settings", {"answer": "{}", "ai_task_entity": "ai_task.local"})
        check("suggest_settings.both_refused", False, "accepted")
    except ServiceValidationError as err:
        check("suggest_settings.both_refused", err.translation_key == "assistant_one_source", err.translation_key)
    # Malformed answer
    try:
        _call(rec, "suggest_settings", {"answer": "not json"})
        check("suggest_settings.bad_format_refused", False, "accepted")
    except ServiceValidationError as err:
        check("suggest_settings.bad_format_refused", err.translation_key == "assistant_bad_format", err.translation_key)
    # Valid hpo-suggest/1 with stage=True holds in memory without modifying options
    opts_before = dict(entry.options)
    valid_ans = json.dumps({"format": "hpo-suggest/1", "items": [{"key": "comfort_weight", "value": 3.0, "reason": "test"}]})
    res_sug = _call(rec, "suggest_settings", {"answer": valid_ans, "stage": True})
    check("suggest_settings.stage_readonly",
          dict(entry.options) == opts_before and res_sug["staged"] is True and len(res_sug["accepted"]) == 1,
          f"staged={res_sug.get('staged')} acc={len(res_sug.get('accepted', []))} ref={res_sug.get('refused')}")
    # Single-use pop clears staged proposal
    popped = assistant_flow._pop_staged_proposal(entry)
    popped2 = assistant_flow._pop_staged_proposal(entry)
    check("suggest_settings.stage_single_use", popped is not None and popped2 is None, f"p1={popped is not None} p2={popped2 is not None}")
    # >12 items refused
    too_many = json.dumps({"format": "hpo-suggest/1", "items": [{"key": "comfort_weight", "value": 2.0, "reason": "x"}] * 13})
    try:
        _call(rec, "suggest_settings", {"answer": too_many})
        check("suggest_settings.too_many_refused", False, "accepted")
    except ServiceValidationError as err:
        check("suggest_settings.too_many_refused", err.translation_key == "assistant_too_many", err.translation_key)

    return passed, failures, notes


def main():
    t0 = time.thread_time()
    p0 = time.process_time()
    passed, failures, notes = _run_suite(perturb_manual_clear=False)
    _, pf, _ = _run_suite(perturb_manual_clear=True)
    dt = max(time.thread_time() - t0, 1e-9)
    dp = time.process_time() - p0
    load1 = os.getloadavg()[0]
    swapins = 0
    if Path("/proc/vmstat").exists():
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])

    for f in failures:
        print(f"FAIL: {f}")
    for n in notes:
        print(f"NOTE: {n}")
    print(f"RESULT services_examined=18 count")
    print(f"RESULT checks_passed={len(passed)} count")
    print(f"RESULT failures={len(failures)} count")
    print(f"RESULT perturbed_failures={len(pf)} count")
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()

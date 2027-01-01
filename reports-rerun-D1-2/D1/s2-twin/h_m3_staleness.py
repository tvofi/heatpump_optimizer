"""D1.M3 staleness, watchdog, age-sensor, clock-jump, DST, and feed-outage harness.

Metric: counts of inputs violating staleness/recovery/clear contracts, stuck
published params after input loss, clock-skew misreports, and un-injected clock
readers across all 71 inputs of `python3 tools/audit/enumerate.py d1-inputs`.
Command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D1/s2-twin/h_m3_staleness.py
Expected (baseline): prints RESULT counts; perturbation --perturb swaps guard
or disables watchdog/clock injection and moves the target count.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-core container, Python 3.14, single-threaded BLAS.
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
import logging
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from unittest.mock import patch
from zoneinfo import ZoneInfo

_TMP = tempfile.mkdtemp(prefix="hpo_d1_m3_")
os.environ.setdefault("HPO_PLANDATA", os.path.join(_TMP, "plandata"))
os.makedirs(os.environ["HPO_PLANDATA"], exist_ok=True)

_ROOT = Path(__file__).resolve().parents[6]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / "tests"))
sys.path.insert(0, str(_ROOT / "custom_components"))

import harness  # noqa: E402
from homeassistant.helpers.update_coordinator import UpdateFailed  # noqa: E402
from homeassistant.helpers import storage as ha_storage  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from heatpump_optimizer import (  # noqa: E402
    away,
    const as c,
    diagnostics,
    inputs as inp,
    pump_arbiter,
    pump_signals,
    quiet_windows,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from heatpump_optimizer.price_model import PriceFailure  # noqa: E402

START = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
DST_FALL = datetime(2026, 10, 25, 0, 45, tzinfo=timezone.utc)  # 02:45 CEST -> 01:45 CET
DST_SPRING = datetime(2026, 3, 29, 0, 45, tzinfo=timezone.utc)  # 01:45 CET -> 03:45 CEST
STHLM = ZoneInfo("Europe/Stockholm")


@contextmanager
def _freeze(when: datetime, tz: Any = None):
    old_tz = dt_util.DEFAULT_TIME_ZONE
    if tz is not None:
        dt_util.DEFAULT_TIME_ZONE = tz
    dt_util.freeze(when)
    try:
        yield
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = old_tz


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def _enum_inputs() -> list[str]:
    lines = subprocess.check_output(["python3", "tools/audit/enumerate.py", "d1-inputs"], text=True).splitlines()
    return [ln.split()[1] for ln in lines if ln.startswith("input ")]


_BOOL_KEYS = {
    "CONF_AWAY_PRESENCE_ENTITY",
    "CONF_DHW_DISINFECTION_SWITCH_ENTITY",
    "CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY",
    "CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY",
    "CONF_HEAT_PUMP_DEFROST_ENTITY",
    "CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY",
    "CONF_HEAT_PUMP_FAULT_ENTITY",
    "CONF_HEAT_PUMP_ONLINE_ENTITY",
    "CONF_HEAT_PUMP_SWITCH_ENTITY",
    "CONF_HOLIDAY_CALENDAR_ENTITY",
    "CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY",
    "CONF_LOWER_FAN_ENTITY",
    "CONF_ROOM_SOURCE_A_FLAG_ENTITY",
    "CONF_ROOM_SOURCE_B_FLAG_ENTITY",
    "CONF_SPACE_PUMP_ENTITY",
    "CONF_UPPER_FAN_ENTITY",
    "CONF_VVC_PUMP_ENTITY",
}
_POWER_KEYS = {"CONF_POWER_ENTITY", "CONF_HOUSE_POWER_ENTITY", "CONF_THERMAL_POWER_ENTITY", "CONF_PV_PRODUCTION_ENTITY"}
_FLOW_KEYS = {"CONF_FLOW_METER_ENTITY", "CONF_HOUSE_FLOW_METER_ENTITY"}
_TEXT_KEYS = {"CONF_HEAT_PUMP_MODE_ENTITY", "CONF_SCENARIO_ENTITY", "CONF_WEATHER_ENTITY", "CONF_AWAY_RETURN_ENTITY"}
_LIST_KEYS = {"CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES", "CONF_PV_FORECAST_ENTITIES", "CONF_ROOM_TEMPERATURE_ENTITIES"}


def _sample_entity_and_state(const_name: str, now: datetime) -> tuple[str, harness.FakeState]:
    key = getattr(c, const_name)
    if const_name in _BOOL_KEYS:
        eid = f"binary_sensor.{key}"
        return eid, harness.FakeState("on", last_updated=now, last_reported=now)
    if const_name in _POWER_KEYS:
        eid = f"sensor.{key}"
        return eid, harness.FakeState("1.5", last_updated=now, last_reported=now, unit="kW")
    if const_name in _FLOW_KEYS:
        eid = f"sensor.{key}"
        return eid, harness.FakeState("0.2", last_updated=now, last_reported=now, unit="kg/s")
    if const_name in _TEXT_KEYS:
        if const_name == "CONF_WEATHER_ENTITY":
            return f"weather.{key}", harness.FakeState("cloudy", last_updated=now, last_reported=now, attributes={"temperature": 2.0})
        if const_name == "CONF_AWAY_RETURN_ENTITY":
            return f"datetime.{key}", harness.FakeState((now + timedelta(hours=4)).isoformat(), last_updated=now, last_reported=now)
        return f"sensor.{key}", harness.FakeState("heat", last_updated=now, last_reported=now)
    if const_name == "CONF_PRICE_ENTITY":
        return f"sensor.{key}", harness.FakeState("1.2", last_updated=now, last_reported=now, unit="SEK/kWh")
    if const_name == "CONF_INDOOR_HUMIDITY_ENTITY":
        return f"sensor.{key}", harness.FakeState("65", last_updated=now, last_reported=now, unit="%")
    if const_name == "CONF_SOLAR_RADIATION_ENTITY":
        return f"sensor.{key}", harness.FakeState("120", last_updated=now, last_reported=now, unit="W/m²")
    if const_name in ("CONF_ENERGY_ENTITY", "CONF_HEAT_ENERGY_ENTITY"):
        return f"sensor.{key}", harness.FakeState("100.0", last_updated=now, last_reported=now, unit="kWh")
    if const_name in ("CONF_COMPRESSOR_FREQ_ENTITY", "CONF_COMPRESSOR_FREQ_SENSOR"):
        return f"sensor.{key}", harness.FakeState("50.0", last_updated=now, last_reported=now, unit="Hz")
    if const_name == "CONF_COP_ENTITY":
        return f"sensor.{key}", harness.FakeState("3.5", last_updated=now, last_reported=now)
    return f"sensor.{key}", harness.FakeState("25.0", last_updated=now, last_reported=now, unit="°C")


def _read_key(reader: inp.InputReader, const_name: str, eid: str) -> inp.InputReading:
    key = getattr(c, const_name)
    if const_name in _BOOL_KEYS:
        return reader.read_bool(key, entity_id=eid)
    if const_name in _POWER_KEYS:
        return reader.read_power_kw(key)
    if const_name in _FLOW_KEYS:
        return reader.read_flow_kg_s(key)
    if const_name in _TEXT_KEYS:
        return reader.read_state(key, entity_id=eid)
    return reader.read(key, entity_id=eid)


def _sweep_all_inputs(perturb: str) -> dict[str, Any]:
    input_names = _enum_inputs()
    examined: list[str] = []
    no_max_age: list[str] = []
    future_not_stale: list[str] = []
    unknown_ok: list[str] = []
    unavailable_ok: list[str] = []
    stale_ok: list[str] = []
    return_watch_misses: list[str] = []
    dst_mismatches: list[str] = []
    future_warn_repeats: list[str] = []
    quiet_suppressed: list[str] = []

    watchdog_enabled = perturb != "disable_watchdog"

    for const_name in input_names:
        examined.append(const_name)
        key = getattr(c, const_name)
        eid, fresh_state = _sample_entity_and_state(const_name, START)
        cfg = {key: [eid] if const_name in _LIST_KEYS else eid}

        with _freeze(START):
            # 1) Fresh + Unknown + Unavailable + Future + Stale
            hass = harness.FakeHass({eid: fresh_state})
            # Check max_age table presence
            max_poll = inp.max_age_for(key, on_change=False)
            max_onch = inp.max_age_for(key, on_change=True)
            if max_poll is None and max_onch is None:
                no_max_age.append(const_name)

            # Unknown & Unavailable
            for bad_label, bucket in (("unknown", unknown_ok), ("unavailable", unavailable_ok)):
                hass.states.set(eid, harness.FakeState(bad_label, last_updated=START, last_reported=START))
                r = inp.InputReader(hass, cfg, enabled=watchdog_enabled, now=dt_util.now)
                rd = _read_key(r, const_name, eid)
                if rd.ok:
                    bucket.append(const_name)

            # InputReturnWatch: missing/unavailable -> return inside one interval -> flap inside spacing
            if const_name not in _LIST_KEYS:
                hass.states.set(eid, harness.FakeState("unavailable", last_updated=START, last_reported=START))
                r_unav = inp.InputReader(hass, cfg, enabled=watchdog_enabled, now=dt_util.now)
                _read_key(r_unav, const_name, eid)
                callbacks: list[Any] = []
                reqs: list[int] = []
                now_mono = [100.0]
                watch = inp.InputReturnWatch(
                    track=lambda eids, cb: (callbacks.append((eids, cb)), lambda: None)[1],
                    request=lambda: reqs.append(1),
                    spacing_s=900.0,
                    clock=lambda: now_mono[0],
                )
                watch.arm(r_unav.health)
                if not callbacks:
                    return_watch_misses.append(const_name)
                else:
                    cb = callbacks[-1][1]
                    ev = type("Ev", (), {"data": {"entity_id": eid, "new_state": fresh_state}})()
                    cb(ev)
                    if len(reqs) != 1:
                        return_watch_misses.append(f"{const_name}:no_request")
                    # Re-read settles pending; flap inside spacing must be suppressed
                    watch.arm(r_unav.health)
                    now_mono[0] += 60.0
                    cb(ev)
                    if len(reqs) != 1:
                        return_watch_misses.append(f"{const_name}:flap_not_suppressed")

            # Future last_reported (+10 min ahead) & warn-once check
            fut_ts = START + timedelta(minutes=10)
            fut_state = harness.FakeState(fresh_state.state, last_updated=fut_ts, last_reported=fut_ts, attributes=fresh_state.attributes)
            hass.states.set(eid, fut_state)
            warns: list[str] = []
            h_log = logging.Handler(level=logging.WARNING)
            h_log.emit = lambda rec: warns.append(rec.getMessage())  # type: ignore[method-assign]
            inp_log = logging.getLogger("heatpump_optimizer.inputs")
            old_prop = inp_log.propagate
            inp_log.propagate = False
            inp_log.addHandler(h_log)
            try:
                r1 = inp.InputReader(hass, cfg, enabled=watchdog_enabled, now=dt_util.now)
                rd1 = _read_key(r1, const_name, eid)
                r2 = inp.InputReader(hass, cfg, enabled=watchdog_enabled, now=dt_util.now)
                _read_key(r2, const_name, eid)
            finally:
                inp_log.removeHandler(h_log)
                inp_log.propagate = old_prop
            if rd1.problem != "stale":
                future_not_stale.append(const_name)
            if len(warns) > 1:
                future_warn_repeats.append(f"{const_name}:{len(warns)}")

            # Stale (past max_age + 10 min, or 7 days for unbounded)
            limit = max_onch or max_poll or 7 * 24 * 60.0
            old_ts = START - timedelta(minutes=limit + 10.0)
            if max_poll is not None and max_onch is None:
                # Test as a polling source (last_reported > last_updated) against polling limit
                old_poll_ts = START - timedelta(minutes=max_poll + 10.0)
                old_state = harness.FakeState(fresh_state.state, last_updated=old_poll_ts - timedelta(seconds=30), last_reported=old_poll_ts, attributes=fresh_state.attributes)
            else:
                old_state = harness.FakeState(fresh_state.state, last_updated=old_ts, last_reported=old_ts, attributes=fresh_state.attributes)
            hass.states.set(eid, old_state)
            rs = inp.InputReader(hass, cfg, enabled=watchdog_enabled, now=dt_util.now)
            rds = _read_key(rs, const_name, eid)
            if rds.quiet:
                quiet_suppressed.append(const_name)
            if rds.ok and (max_poll is not None or max_onch is not None):
                stale_ok.append(const_name)

        # DST check (autumn fall-back: stamp 30 true min before now across fold)
        for label, dst_now in (("fall", DST_FALL + timedelta(minutes=45)), ("spring", DST_SPRING + timedelta(minutes=45))):
            true_before = dst_now - timedelta(minutes=30)
            local_stamp = true_before.astimezone(STHLM)
            with _freeze(dst_now, STHLM):
                st = harness.FakeState(fresh_state.state, last_updated=local_stamp, last_reported=local_stamp, attributes=fresh_state.attributes)
                age = inp.age_of(st, dt_util.now())
                if age is None or abs(age.total_seconds() - 1800.0) > 1.0:
                    dst_mismatches.append(f"{const_name}:{label}:{age}")

    return {
        "inputs_examined": examined,
        "no_max_age": no_max_age,
        "unknown_ok": unknown_ok,
        "unavailable_ok": unavailable_ok,
        "future_not_stale": future_not_stale,
        "future_warn_repeats": future_warn_repeats,
        "stale_ok_with_limit": stale_ok,
        "quiet_suppressed": quiet_suppressed,
        "return_watch_misses": return_watch_misses,
        "dst_mismatches": dst_mismatches,
    }


def _make_coord_m3(entry_id: str = "m3e") -> tuple[harness.FakeHass, harness.FakeEntry, HeatPumpOptimizerCoordinator]:
    now = dt_util.now()
    states = {
        "sensor.indoor": harness.FakeState("21.0", last_updated=now, last_reported=now, unit="°C"),
        "sensor.outdoor": harness.FakeState("2.0", last_updated=now, last_reported=now, unit="°C"),
        "sensor.dhw": harness.FakeState("50.0", last_updated=now, last_reported=now, unit="°C"),
        "sensor.buffer": harness.FakeState("35.0", last_updated=now, last_reported=now, unit="°C"),
        "sensor.floor_ret": harness.FakeState("28.0", last_updated=now, last_reported=now, unit="°C"),
        "sensor.valve_tgt": harness.FakeState("22.5", last_updated=now, last_reported=now, unit="°C"),
        "sensor.power": harness.FakeState("1.5", last_updated=now, last_reported=now, unit="kW"),
        "sensor.house_power": harness.FakeState("2.5", last_updated=now, last_reported=now, unit="kW"),
        "sensor.energy": harness.FakeState("10.0", last_updated=now, last_reported=now, unit="kWh"),
        "sensor.solar": harness.FakeState("250.0", last_updated=now, last_reported=now, unit="W/m²"),
        "sensor.prices": harness.FakeState(
            "1.0",
            last_updated=now,
            last_reported=now,
            unit="SEK/kWh",
            attributes={
                "raw_today": [
                    {"start": (now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=h)).isoformat(), "value": 1.0}
                    for h in range(24)
                ],
                "raw_tomorrow": [],
            },
        ),
        "weather.home": harness.FakeState(
            "cloudy",
            last_updated=now,
            last_reported=now,
            attributes={"temperature": 2.0, "humidity": 75, "wind_speed": 5.0},
        ),
        "person.owner": harness.FakeState("home", last_updated=now, last_reported=now),
    }
    data = {
        "price_source": "entity",
        "price_entity": "sensor.prices",
        "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor",
        "dhw_temp_entity": "sensor.dhw",
        "buffer_tank_temp_entity": "sensor.buffer",
        "floor_return_temp_entity": "sensor.floor_ret",
        "mixing_valve_target_entity": "sensor.valve_tgt",
        "power_entity": "sensor.power",
        "house_power_entity": "sensor.house_power",
        "energy_entity": "sensor.energy",
        "solar_radiation_entity": "sensor.solar",
        "away_presence_entity": "person.owner",
        "dhw_enabled": True,
        "mixing_valve_enabled": True,
        "mixing_valve_mode": "smart_read",
        "frost_hold": False,
        "optimization_interval": 15,
    }
    hass = harness.FakeHass(states)
    entry = harness.FakeEntry(entry_id=entry_id, data=data, options={})
    hass.config_entries.entries.append(entry)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    return hass, entry, coord


async def _probe_coordinator_staleness(perturb: str) -> dict[str, Any]:
    results: dict[str, Any] = {}
    ha_storage._reset_store_disk()

    # 1) Input loss pinning check (mixing_valve_target, floor_return, solar, power, dhw, outdoor)
    with _freeze(START):
        hass, entry, coord = _make_coord_m3("pin1")
        # Cycle 1: all fresh
        await coord._update_current_state()
        c1_valve = coord._ctx._thermal_params.mixing_valve_target
        c1_floor = coord._floor_return_temp
        c1_solar = coord._solar_radiation
        c1_power = coord._measured_power
        c1_dhw_attr = coord._dhw_temperature
        c1_dhw_probe = coord._dhw_probe_temperature()

        # Cycle 2: all flip to unavailable (and no weather forecast)
        t2 = START + timedelta(minutes=15)
        dt_util.freeze(t2)
        for eid in ("sensor.valve_tgt", "sensor.floor_ret", "sensor.solar", "sensor.power", "sensor.house_power", "sensor.energy", "sensor.dhw", "sensor.outdoor", "sensor.indoor"):
            hass.states.set(eid, harness.FakeState("unavailable", last_updated=t2, last_reported=t2))
        if perturb == "clear_valve_target":
            from heatpump_optimizer import coordinator as coord_mod
            orig_pub = coord_mod._publish_params
            async def _run_c2():
                orig_read = inp.InputReader.read
                def _pat_read(self_r, key, *a, **kw):
                    rd = orig_read(self_r, key, *a, **kw)
                    if key == c.CONF_MIXING_VALVE_TARGET_ENTITY and not rd.ok:
                        orig_pub(coord, mixing_valve_target=0.0)
                    return rd
                with patch.object(inp.InputReader, "read", _pat_read):
                    await coord._update_current_state()
            await _run_c2()
        else:
            await coord._update_current_state()
        c2_valve = coord._ctx._thermal_params.mixing_valve_target
        c2_floor = coord._floor_return_temp
        c2_solar = coord._solar_radiation
        c2_power = coord._measured_power
        c2_dhw_attr = coord._dhw_temperature
        c2_dhw_probe = coord._dhw_probe_temperature()
        payload = coord._build_data_dict()

        stuck_after_loss: list[str] = []
        if c2_valve == c1_valve and c1_valve != 0.0:
            stuck_after_loss.append(f"mixing_valve_target={c2_valve}")
        if c2_floor is not None:
            stuck_after_loss.append(f"floor_return={c2_floor}")
        if c2_solar is not None:
            stuck_after_loss.append(f"solar_radiation={c2_solar}")
        if c2_power is not None:
            stuck_after_loss.append(f"measured_power={c2_power}")
        if c2_dhw_probe is not None:
            stuck_after_loss.append(f"dhw_probe_temperature={c2_dhw_probe}")
        results["cycle1_valve_target"] = c1_valve
        results["cycle2_valve_target"] = c2_valve
        results["cycle2_published_valve_configured_target"] = (payload.get("valve_target_recommendation") or {}).get("configured_target")
        results["cycle2_dhw_temperature_attr"] = c2_dhw_attr
        results["cycle2_published_dhw_temperature"] = payload.get("dhw_temperature")
        results["cycle2_reading_ok_dhw"] = (payload.get("reading_ok") or {}).get("dhw_temperature")
        results["stuck_after_loss"] = stuck_after_loss

        # 2) Presence entity change between two scheduled updates via watch_away_inputs listener
        refreshed = [0]
        async def _fake_refresh():
            refreshed[0] += 1
        fake_entry = harness.FakeEntry(entry_id="aw1", data={"away_presence_entity": "person.owner"})
        old_sl = len(getattr(hass, "state_listeners", []))
        away.watch_away_inputs(hass, fake_entry, EntryConfig.from_mapping(fake_entry.data), _fake_refresh)
        before_away = coord._away_state.active
        old_st = harness.FakeState("home", last_updated=t2, last_reported=t2)
        new_st = harness.FakeState("not_home", last_updated=t2 + timedelta(minutes=2), last_reported=t2 + timedelta(minutes=2))
        hass.states.set("person.owner", new_st)
        new_listeners = getattr(hass, "state_listeners", [])[old_sl:]
        for eids, cb in new_listeners:
            if "person.owner" in eids:
                cb(type("Ev", (), {"data": {"entity_id": "person.owner", "old_state": old_st, "new_state": new_st}})())
        # Drain any background coroutine scheduled via fake_entry.async_create_background_task
        await asyncio.sleep(0)
        results["presence_change_before"] = before_away
        results["presence_listener_registered"] = any("person.owner" in eids for eids, _ in new_listeners)
        results["presence_refresh_count"] = refreshed[0]

    # 3) Price fetch raises while last prices still cover now vs stopped updating vs after coverage ends
    with _freeze(START):
        hass, entry, coord = _make_coord_m3("pr1")
        # Seed good prices covering [START, START + 6h]
        base = START.replace(minute=0, second=0, microsecond=0)
        hass.states.set("sensor.prices", harness.FakeState(
            "1.0", last_updated=START, last_reported=START, unit="SEK/kWh",
            attributes={"raw_today": [{"start": (base + timedelta(hours=h)).isoformat(), "value": 1.0 + 0.1 * h} for h in range(6)]},
        ))
        await coord._fetch_tibber_prices()
        results["price_initial_count"] = len(coord._prices)

        # Raise while prices still cover now
        with patch("heatpump_optimizer.coordinator.pull_prices", side_effect=RuntimeError("boom")):
            raised_while_covered = False
            try:
                await coord._fetch_tibber_prices()
            except UpdateFailed:
                raised_while_covered = True
        results["price_raised_while_covered"] = raised_while_covered
        results["price_outage_cycles_while_covered"] = coord._tibber_outage_cycles

        # Non-empty price list that stopped updating (all hours in the past)
        past_base = (START - timedelta(hours=12)).replace(minute=0, second=0, microsecond=0)
        hass.states.set("sensor.prices", harness.FakeState(
            "1.0", last_updated=START - timedelta(hours=10), last_reported=START - timedelta(hours=10), unit="SEK/kWh",
            attributes={"raw_today": [{"start": (past_base + timedelta(hours=h)).isoformat(), "value": 1.0} for h in range(4)]},
        ))
        stopped_ok = False
        try:
            await coord._fetch_tibber_prices()
            stopped_ok = True
        except UpdateFailed:
            stopped_ok = False
        results["price_stopped_kept_old_coverage"] = stopped_ok

        # Advance clock past coverage (+8h) and raise again
        dt_util.freeze(START + timedelta(hours=8))
        with patch("heatpump_optimizer.coordinator.pull_prices", side_effect=RuntimeError("boom")):
            raised_after_expiry = False
            try:
                await coord._fetch_tibber_prices()
            except UpdateFailed:
                raised_after_expiry = True
        results["price_raised_after_expiry"] = raised_after_expiry

    # 4) Weather forecast: first raise, first empty, good->empty, good->all-past, recovery
    with _freeze(START):
        hass, entry, coord = _make_coord_m3("wx1")

        async def _wx_raise(*a, **k):
            raise RuntimeError("weather down")

        hass.services.async_call = _wx_raise
        await coord._fetch_weather_forecast()
        results["wx_first_raise_len"] = len(coord._weather_forecast)
        results["wx_first_raise_stale_h"] = coord.weather_stale_hours()

        # First empty (fresh coord)
        hass2, entry2, coord2 = _make_coord_m3("wx2")
        async def _wx_empty(*a, **k):
            return {"weather.home": {"forecast": []}}
        hass2.services.async_call = _wx_empty
        await coord2._fetch_weather_forecast()
        results["wx_first_empty_len"] = len(coord2._weather_forecast)
        results["wx_first_empty_stale_h"] = coord2.weather_stale_hours()

        # Good -> all-past
        hass3, entry3, coord3 = _make_coord_m3("wx3")
        async def _wx_good(*a, **k):
            return {"weather.home": {"forecast": [
                {"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": 1.0 + h * 0.5, "humidity": 70, "wind_speed": 3.0}
                for h in range(12)
            ]}}
        hass3.services.async_call = _wx_good
        await coord3._fetch_weather_forecast()
        results["wx_good_stale_h"] = coord3.weather_stale_hours()
        async def _wx_past(*a, **k):
            return {"weather.home": {"forecast": [
                {"datetime": (START - timedelta(hours=h + 2)).isoformat(), "temperature": -5.0, "humidity": 80, "wind_speed": 2.0}
                for h in range(4)
            ]}}
        hass3.services.async_call = _wx_past
        await coord3._fetch_weather_forecast()
        results["wx_all_past_stale_h"] = coord3.weather_stale_hours()
        results["wx_all_past_kept_len"] = len(coord3._weather_forecast)

    # 5) Age sensors & diagnostics under clock jump forward/back
    with _freeze(START):
        hass, entry, coord = _make_coord_m3("clk1")
        await coord._update_current_state()
        coord._pipeline.hub.solved_at = START
        coord._weather_stale_since = START
        coord._legionella.last_cycle = START
        coord._pump_mode_last_good_at = START
        coord._pump_mode_last_good = pump_signals.MODE_HEAT if hasattr(pump_signals, "MODE_HEAT") else None
        pub = coord._build_data_dict()
        pub["input_problems"] = [{"input": "indoor_temp_entity", "entity_id": "sensor.indoor", "problem": "ok_test", "age_minutes": 10.0, "max_age_minutes": 30.0}]
        pub["input_ages_minutes"] = {"indoor_temp_entity": 10.0}
        pub["input_ages_at"] = START

        # Jump forward +4 h
        fwd = START + timedelta(hours=4)
        dt_util.freeze(fwd)
        results["fwd_plan_age_min"] = coord._plan_age_minutes()
        results["fwd_plan_stale"] = coord._plan_is_stale()
        results["fwd_weather_stale_h"] = coord.weather_stale_hours()
        results["fwd_legionella_h"] = coord._legionella.hours_since()
        diag_fwd_inp = diagnostics._inputs_at(pub, fwd)
        diag_fwd_plan = diagnostics._plan_summary(pub, fwd, 90.0)
        results["fwd_diag_input_age"] = diag_fwd_inp.get("input_ages_minutes", {}).get("indoor_temp_entity")
        results["fwd_diag_input_stale"] = "indoor_temp_entity" in (diag_fwd_inp.get("stale_inputs") or [])
        results["fwd_diag_plan_age"] = diag_fwd_plan.get("plan_age_minutes")
        results["fwd_diag_plan_stale"] = diag_fwd_plan.get("plan_stale")

        # Jump backward -2 h (all recorded stamps are now +2 h in the future!)
        bwd = START - timedelta(hours=2)
        dt_util.freeze(bwd)
        if perturb == "bwd_age_none":
            from heatpump_optimizer import coordinator as coord_mod, legionella as leg_mod
            def _neg_raises(a: datetime, b: datetime) -> float:
                d = (dt_util.as_utc(a) - dt_util.as_utc(b)).total_seconds()
                if d < 0:
                    raise ValueError("future")
                return d
            with patch.object(coord_mod, "_utc_age_seconds", side_effect=_neg_raises), patch.object(leg_mod, "utc_elapsed_seconds", side_effect=_neg_raises):
                try:
                    results["bwd_plan_age_min"] = coord._plan_age_minutes()
                except ValueError:
                    results["bwd_plan_age_min"] = None
                try:
                    results["bwd_weather_stale_h"] = coord.weather_stale_hours()
                except ValueError:
                    results["bwd_weather_stale_h"] = None
                try:
                    results["bwd_legionella_h"] = coord._legionella.hours_since()
                except ValueError:
                    results["bwd_legionella_h"] = None
        else:
            results["bwd_plan_age_min"] = coord._plan_age_minutes()
            results["bwd_weather_stale_h"] = coord.weather_stale_hours()
            results["bwd_legionella_h"] = coord._legionella.hours_since()
        results["bwd_plan_stale"] = coord._plan_is_stale() if perturb != "bwd_age_none" else None
        diag_bwd_inp = diagnostics._inputs_at(pub, bwd)
        diag_bwd_plan = diagnostics._plan_summary(pub, bwd, 90.0)
        results["bwd_diag_input_age"] = diag_bwd_inp.get("input_ages_minutes", {}).get("indoor_temp_entity")
        results["bwd_diag_plan_age"] = diag_bwd_plan.get("plan_age_minutes")
        bwd_future_clamped_zero = (
            int(results["bwd_plan_age_min"] == 0.0)
            + int(results["bwd_weather_stale_h"] == 0.0)
            + int(results["bwd_legionella_h"] == 0.0)
        )
        results["bwd_future_clamped_zero"] = bwd_future_clamped_zero

    # 6) Un-injected clock check: pump_arbiter._reader & quiet_windows.measured_ceiling_kw
    with _freeze(START):
        st_fresh = harness.FakeState("2.0", last_updated=START - timedelta(minutes=1), last_reported=START - timedelta(minutes=1), unit="°C")
        st_pwr = harness.FakeState("1.5", last_updated=START - timedelta(minutes=2), last_reported=START - timedelta(minutes=1), unit="kW")
        hass_ck = harness.FakeHass({"sensor.power": st_pwr, "sensor.outdoor": st_fresh})
        cfg_ck = {c.CONF_POWER_ENTITY: "sensor.power", c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}
        if perturb == "inject_arbiter_clock":
            with patch.object(pump_arbiter, "InputReader", lambda h, cfg, **kw: inp.InputReader(h, cfg, now=dt_util.now, **kw)):
                r_pa = pump_arbiter._reader(hass_ck, cfg_ck).read_power_kw(c.CONF_POWER_ENTITY)
        else:
            r_pa = pump_arbiter._reader(hass_ck, cfg_ck).read_power_kw(c.CONF_POWER_ENTITY)
        hass_ck.states.set("binary_sensor.cap", harness.FakeState("on", last_updated=START - timedelta(minutes=2), last_reported=START - timedelta(minutes=1)))
        cfg_qw = {c.CONF_POWER_ENTITY: "sensor.power", c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "binary_sensor.cap"}
        ceil_qw = quiet_windows.measured_ceiling_kw(cfg_qw, hass_ck.states.get, 5.0)
        results["arbiter_reader_problem_under_frozen_dt"] = r_pa.problem
        results["arbiter_reader_age_min_under_frozen_dt"] = r_pa.age_minutes
        results["quiet_windows_ceiling_under_frozen_dt"] = ceil_qw
        uninjected_clock_readers = int(r_pa.problem == "stale") + int(ceil_qw is None)
        results["uninjected_clock_readers"] = uninjected_clock_readers

    return results


async def _main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", choices=["none", "disable_watchdog", "inject_arbiter_clock", "clear_valve_target", "bwd_age_none"], default="none")
    parser.add_argument("--out-json", type=str, default="")
    args = parser.parse_args()

    t0_wall = time.perf_counter()
    t0_proc = time.process_time()
    t0_thread = time.thread_time()
    sw0 = _swapins()

    sweep = _sweep_all_inputs(args.perturb)
    coord_res = await _probe_coordinator_staleness(args.perturb)

    wall = time.perf_counter() - t0_wall
    proc_cpu = time.process_time() - t0_proc
    thr_cpu = time.thread_time() - t0_thread
    tf = proc_cpu / max(thr_cpu, 1e-9)

    summary = {"sweep": sweep, "coordinator": coord_res}
    if args.out_json:
        Path(args.out_json).write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")

    print(f"RESULT inputs_examined={len(sweep['inputs_examined'])} count")
    print(f"RESULT inputs_no_max_age={len(sweep['no_max_age'])} count")
    print(f"RESULT inputs_unknown_ok={len(sweep['unknown_ok'])} count")
    print(f"RESULT inputs_unavailable_ok={len(sweep['unavailable_ok'])} count")
    print(f"RESULT inputs_future_not_stale={len(sweep['future_not_stale'])} count")
    print(f"RESULT inputs_future_warn_repeats={len(sweep['future_warn_repeats'])} count")
    print(f"RESULT inputs_stale_ok_with_limit={len(sweep['stale_ok_with_limit'])} count")
    print(f"RESULT inputs_quiet_suppressed={len(sweep['quiet_suppressed'])} count")
    print(f"RESULT return_watch_misses={len(sweep['return_watch_misses'])} count")
    print(f"RESULT dst_mismatches={len(sweep['dst_mismatches'])} count")
    print(f"RESULT stuck_after_loss={len(coord_res['stuck_after_loss'])} count")
    print(f"RESULT valve_target_after_loss={coord_res['cycle2_valve_target']} degC")
    print(f"RESULT bwd_future_clamped_zero={coord_res['bwd_future_clamped_zero']} count")
    print(f"RESULT bwd_weather_stale_h={coord_res['bwd_weather_stale_h']} h")
    print(f"RESULT bwd_plan_age_min={coord_res['bwd_plan_age_min']} min")
    print(f"RESULT bwd_legionella_h={coord_res['bwd_legionella_h']} h")
    print(f"RESULT uninjected_clock_readers={coord_res['uninjected_clock_readers']} count")
    print(f"RESULT price_raised_while_covered={int(coord_res['price_raised_while_covered'])} flag")
    print(f"RESULT price_stopped_kept_old_coverage={int(coord_res['price_stopped_kept_old_coverage'])} flag")
    print(f"RESULT price_raised_after_expiry={int(coord_res['price_raised_after_expiry'])} flag")
    print(f"RESULT wx_first_empty_len={coord_res['wx_first_empty_len']} count")
    print(f"RESULT wall_s={wall:.3f} s")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))

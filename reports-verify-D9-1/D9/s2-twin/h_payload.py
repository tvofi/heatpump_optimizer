#!/usr/bin/env python3
"""Measure JSON payload bytes of _build_data_dict and all entity attributes (d9-attributes).

Metric: compact JSON bytes (and orjson bytes where available) of _build_data_dict and every
entity's extra_state_attributes, split by _unrecorded_attributes, per cycle and per day at the
shortest supported interval (10 min = 144 cycles/day), compared against B6 (16,384 B/entity
and 5,000,000 B/day).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2-twin/h_payload.py --mode full --months 24 --rooms 32
Expected: every entity <= 16384 B and total <= 5000000 B/day (B6); exact byte counts.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, 15 GiB RAM (shared cloud container).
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
import importlib
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

for _p in ("tests/hastub", "tests", "custom_components"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

CYCLES_PER_DAY_MIN_INTERVAL = 144  # 10-minute shortest interval


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return 0.0


def _compact_bytes(obj: Any) -> int:
    return len(json.dumps(obj, separators=(",", ":"), default=str).encode("utf-8"))


def _default_bytes(obj: Any) -> int:
    return len(json.dumps(obj, default=str).encode("utf-8"))


def _orjson_bytes(obj: Any) -> int | None:
    try:
        import orjson  # type: ignore[import-not-found]
    except ImportError:
        return None
    try:
        return len(orjson.dumps(obj, default=str))
    except Exception:  # noqa: BLE001
        return None


def _entity_audit(ents: list[Any], *, exclude_savings_months: bool = False) -> dict[str, Any]:
    total_all = total_rec = total_unrec = total_rec_default = 0
    total_en_rec = total_en_rec_default = 0
    max_rec = (0, "")
    max_all = (0, "")
    rows: list[tuple[int, int, int, int, bool, str, str]] = []
    seen_classes: set[str] = set()
    for e in ents:
        cls = type(e).__name__
        seen_classes.add(cls)
        en = bool(getattr(e, "_attr_entity_registry_enabled_default", True))
        attrs = getattr(e, "extra_state_attributes", None) or {}
        unrec = set(getattr(e, "_unrecorded_attributes", frozenset()) or frozenset())
        if exclude_savings_months and cls == "MonthlySavingsSensor":
            unrec.add("savings_months")
        rec_attrs = {k: v for k, v in attrs.items() if k not in unrec}
        unrec_attrs = {k: v for k, v in attrs.items() if k in unrec}
        b_all = _compact_bytes(attrs)
        b_rec = _compact_bytes(rec_attrs)
        b_rec_def = _default_bytes(rec_attrs)
        b_unrec = _compact_bytes(unrec_attrs)
        total_all += b_all
        total_rec += b_rec
        total_rec_default += b_rec_def
        total_unrec += b_unrec
        if en:
            total_en_rec += b_rec
            total_en_rec_default += b_rec_def
        eid = getattr(e, "entity_id", None) or getattr(e, "_key", cls)
        if b_rec > max_rec[0]:
            max_rec = (b_rec, f"{cls}({eid})")
        if b_all > max_all[0]:
            max_all = (b_all, f"{cls}({eid})")
        rows.append((b_rec, b_rec_def, b_all, b_unrec, en, cls, str(eid)))
    rows.sort(reverse=True)
    return {
        "count": len(ents),
        "classes": sorted(seen_classes),
        "total_all": total_all,
        "total_rec": total_rec,
        "total_rec_default": total_rec_default,
        "total_en_rec": total_en_rec,
        "total_en_rec_default": total_en_rec_default,
        "total_unrec": total_unrec,
        "max_rec": max_rec,
        "max_all": max_all,
        "top": rows[:15],
    }


def _run_scenarios() -> None:
    import golden
    from harness import FakeEntry, FakeHass
    from homeassistant.util import dt as dt_util
    import heatpump_optimizer as integration
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _with_sensor_advisor

    for name, cfg in golden.coordinator_scenarios().items():
        dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE
        dt_util.freeze(golden.START)
        try:
            hass = FakeHass()
            entry = FakeEntry(data=cfg)
            coord = HeatPumpOptimizerCoordinator(hass, entry)
            entry.runtime_data = coord
            coord._prices = [
                {
                    "total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
                    "starts_at": (golden.START + timedelta(hours=h)).isoformat(),
                    "level": "NORMAL",
                }
                for h in range(48)
            ]
            coord._weather_forecast = [
                {
                    "datetime": (golden.START + timedelta(hours=h)).isoformat(),
                    "temperature": -5.0 + 3.0 * (h % 24) / 24.0,
                    "wind_speed": 3.0,
                    "precipitation": 0.0,
                    "humidity": 85.0,
                }
                for h in range(48)
            ]
            coord._solar_radiation_forecast = [
                max(0.0, 200.0 * (1 - abs(12 - (h % 24)) / 12.0)) for h in range(48)
            ]
            coord._forecast_arrays()
            data = coord._build_data_dict()
            coord.data = asyncio.run(_with_sensor_advisor(coord, dict(data)))
            data_b = _compact_bytes(coord.data)
            ents: list[Any] = []
            for pl in integration.PLATFORM_LIST:
                mod = importlib.import_module(f"heatpump_optimizer.{str(pl)}")
                asyncio.run(mod.async_setup_entry(hass, entry, ents.extend))
            rep = _entity_audit(ents)
            print(f"RESULT scen_{name}_data_bytes={data_b} B")
            print(f"RESULT scen_{name}_rec_bytes={rep['total_rec']} B")
            print(f"RESULT scen_{name}_unrec_bytes={rep['total_unrec']} B")
            print(f"RESULT scen_{name}_day10m_bytes={rep['total_rec'] * CYCLES_PER_DAY_MIN_INTERVAL} B")
            print(f"RESULT scen_{name}_max_entity_rec={rep['max_rec'][0]} B")
        finally:
            dt_util.freeze(None)


def _run_full(args: argparse.Namespace) -> None:
    import golden
    import replay as rp
    from harness import FakeEntry, FakeHass, FakeState
    from homeassistant.util import dt as dt_util
    import heatpump_optimizer as integration
    from heatpump_optimizer import (
        const,
        coordinator as cm,
        ledger as lm,
        price_tiles,
        pv_forecast,
        room_history,
        room_record,
        rooms as rooms_mod,
    )
    from heatpump_optimizer.open_meteo import OpenMeteoSolar, _parse_block

    _worker = rp.InProcessWorker()
    cm._ensure_worker = lambda: _worker
    n_rooms = min(args.rooms, rooms_mod.ROOMS_MAX)
    room_ids = [f"climate.heating_zone_{i:02d}_room_thermostat" for i in range(n_rooms)]
    fault_ids = [f"sensor.heat_pump_fault_description_{i}" for i in range(const.FAULT_TEXT_ENTITIES_MAX)]
    pvf_ids = [f"sensor.solar_pv_forecast_plane_{i}" for i in range(pv_forecast.MAX_PV_FORECAST_ENTITIES)]
    cfg: dict[str, Any] = {
        **golden.coordinator_scenarios()["coord_all_features"],
        "indoor_temp_entity": "sensor.heat_pump_indoor_temperature",
        "outdoor_temp_entity": "sensor.heat_pump_outdoor_temperature",
        "dhw_temp_entity": "sensor.heat_pump_dhw_tank_temperature",
        "house_power_entity": "sensor.house_main_meter_active_power",
        "power_entity": "sensor.heat_pump_electrical_power",
        "peak_guard_enabled": True,
        "vvc_pump_entity": "switch.hot_water_circulation_pump",
        "space_circulation_pump_entity": "switch.space_heating_circulation_pump",
        "dhw_windows": "06:00-08:30, 17:00-22:00",
        "dhw_windows_by_day": {
            d: "06:00-08:30, 17:00-22:00" for d in ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
        },
        "solar_forecast_source": "open_meteo",
        "heat_pump_supply_temp_entity": "sensor.heat_pump_supply_water_temperature",
        "heat_pump_return_temp_entity": "sensor.heat_pump_return_water_temperature",
        "floor_return_temp_entity": "sensor.floor_heating_return_temperature",
        "buffer_tank_temp_entity": "sensor.buffer_tank_water_temperature",
        "buffer_tank_volume": 500.0,
        "wood_furnace_enabled": True,
        "wood_tank_top_entity": "sensor.wood_accumulator_top_temperature",
        "wood_tank_bottom_entity": "sensor.wood_accumulator_bottom_temperature",
        "upper_floor_thermal_mass": 3.0,
        "lower_floor_thermal_mass": 8.0,
        "upper_floor_heat_loss": 0.08,
        "lower_floor_heat_loss": 0.07,
        "lower_floor_temp_entity": "sensor.lower_floor_indoor_temperature",
        "ecl110_command_topic": "ecl/cmd",
        "ecl110_state_topic": "ecl/state",
        "optimization_interval": 10,
        "contract_fixed_price": 1.25,
        "quiet_silent_windows": "22:00-06:00",
        "quiet_off_windows": "23:00-05:00",
        "heat_pump_fault_text_entities": fault_ids,
        "pv_forecast_entities": pvf_ids,
        "pv_production_entity": "sensor.solar_pv_production_power",
        "pv_export_price_entity": "sensor.solar_pv_export_price",
        "pv_enabled": True,
        "hybrid_source_enabled": True,
        "hybrid_price_kwh": 1.1,
        "compressor_freq_sensor": "sensor.heat_pump_compressor_frequency",
        "heat_pump_mode_entity": "select.heat_pump_operating_mode",
        "heat_pump_duty_entity": "sensor.heat_pump_current_duty",
        "heat_pump_defrost_entity": "binary_sensor.heat_pump_defrosting",
        "heat_pump_backup_heater_entity": "binary_sensor.heat_pump_backup_heater",
        "heat_pump_dhw_booster_entity": "binary_sensor.heat_pump_dhw_booster",
        "heat_pump_fault_entity": "binary_sensor.heat_pump_fault_alarm",
        "heat_pump_flow_entity": "sensor.heat_pump_water_flow_rate",
        "heat_pump_heat_power_entity": "sensor.heat_pump_thermal_power",
        "heat_pump_heat_energy_entity": "sensor.heat_pump_thermal_energy",
        "energy_entity": "sensor.heat_pump_electrical_energy",
        "external_heat_entity": "sensor.fireplace_flue_temperature",
        "mixing_valve_entity": "number.heating_mixing_valve_position",
    }
    if room_ids:
        cfg["room_temperature_entities"] = room_ids

    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    now = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
    dt_util.freeze(now)
    orig_rep = room_record.report_of
    try:
        hass = FakeHass()
        sample_ts = now - timedelta(days=2) if args.stale_inputs else now
        room_ts = sample_ts if args.rooms_stale else now
        for i, r in enumerate(room_ids):
            hass.states.set(
                r,
                FakeState(
                    "heat",
                    last_updated=room_ts,
                    attributes={
                        "current_temperature": 19.5 + (i % 5) * 0.1,
                        "temperature": 21.0,
                        "hvac_action": "heating" if i % 2 == 0 else "idle",
                        "temperature_unit": "°C",
                    },
                ),
            )
        for key, val, unit in (
            ("indoor_temp_entity", "20.5", "°C"),
            ("lower_floor_temp_entity", "20.0", "°C"),
            ("outdoor_temp_entity", "-5.0", "°C"),
            ("dhw_temp_entity", "52.0", "°C"),
            ("house_power_entity", "3.5", "kW"),
            ("power_entity", "1.5", "kW"),
            ("heat_pump_supply_temp_entity", "38.0", "°C"),
            ("heat_pump_return_temp_entity", "33.0", "°C"),
            ("floor_return_temp_entity", "30.0", "°C"),
            ("buffer_tank_temp_entity", "40.0", "°C"),
            ("wood_tank_top_entity", "65.0", "°C"),
            ("wood_tank_bottom_entity", "45.0", "°C"),
            ("compressor_freq_sensor", "45", "Hz"),
            ("heat_pump_flow_entity", "18", "L/min"),
            ("heat_pump_heat_power_entity", "5.0", "kW"),
            ("heat_pump_heat_energy_entity", "100", "kWh"),
            ("energy_entity", "50", "kWh"),
            ("external_heat_entity", "30", "°C"),
            ("pv_production_entity", "2.5", "kW"),
            ("pv_export_price_entity", "0.5", "SEK/kWh"),
        ):
            hass.states.set(cfg[key], FakeState(val, last_updated=sample_ts, attributes={"unit_of_measurement": unit}))
        for key in (
            "vvc_pump_entity",
            "space_circulation_pump_entity",
            "heat_pump_defrost_entity",
            "heat_pump_backup_heater_entity",
            "heat_pump_dhw_booster_entity",
            "heat_pump_fault_entity",
        ):
            hass.states.set(cfg[key], FakeState("off", last_updated=sample_ts))
        hass.states.set(cfg["heat_pump_mode_entity"], FakeState("heat_dhw", last_updated=sample_ts))
        hass.states.set(cfg["heat_pump_duty_entity"], FakeState("space", last_updated=sample_ts))
        hass.states.set(cfg["mixing_valve_entity"], FakeState("50", last_updated=sample_ts))
        for fid in fault_ids:
            hass.states.set(fid, FakeState("OK", last_updated=sample_ts))
        for pid in pvf_ids:
            hass.states.set(pid, FakeState("1.2", last_updated=sample_ts, attributes={"unit_of_measurement": "kW"}))

        entry = FakeEntry(data=cfg)
        coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
        entry.runtime_data = coord
        coord._prices = [
            {
                "total": round(0.6 + 0.8 * ((h % 12) / 12.0), 4),
                "starts_at": (now + timedelta(hours=h)).isoformat(),
                "level": "NORMAL",
            }
            for h in range(48)
        ]
        coord._weather_forecast = [
            {
                "datetime": (now + timedelta(hours=h)).isoformat(),
                "temperature": -5.0 + 3.0 * (h % 24) / 24.0,
                "wind_speed": 3.0,
                "precipitation": 0.0,
                "humidity": 85.0,
            }
            for h in range(48)
        ]
        coord._solar_radiation_forecast = [
            max(0.0, 200.0 * (1 - abs(12 - (h % 24)) / 12.0)) for h in range(48)
        ]
        om = OpenMeteoSolar(hass, 59.33, 18.07)
        om._forecast = _parse_block(
            {"time": [(now + timedelta(minutes=15 * i)).isoformat() for i in range(192)], "shortwave_radiation": [100.0] * 192},
            "shortwave_radiation",
        )
        om._observed = _parse_block(
            {"time": [(now - timedelta(minutes=10 * i)).isoformat() for i in range(12, 0, -1)], "shortwave_radiation": [80.0] * 12},
            "shortwave_radiation",
        )
        om._humidity = _parse_block(
            {"time": [(now + timedelta(hours=i)).isoformat() for i in range(72)], "relative_humidity_2m": [80.0] * 72},
            "relative_humidity_2m",
            100.0,
        )
        om._snowfall = _parse_block(
            {"time": [(now + timedelta(hours=i)).isoformat() for i in range(72)], "snowfall": [0.1] * 72},
            "snowfall",
            50.0,
        )
        om._last_success = now
        coord._open_meteo = om

        for m_idx in range(args.months):
            yr = 2024 + (m_idx // 12) + (0 if args.months > 12 else 2)
            mo = (m_idx % 12) + 1
            if yr > 2026 or (yr == 2026 and mo > 1):
                yr = 2025
            d = now.replace(year=yr, month=mo, day=15)
            if args.months == 1:
                d = now
            coord._ledger.add(d, "space", kwh=420.5, sek=395.3)
            coord._ledger.add(d, "dhw", kwh=145.2, sek=130.1)
            coord._ledger.add(d, "spot", kwh=565.7, sek=525.4)
            coord._ledger.add(d, "savings_fuel_wood", kwh=200.0, sek=120.0)
            coord._ledger.add(d, "savings_fuel_hybrid", kwh=150.0, sek=165.0)
            coord._ledger.add(d, "savings_baseline", kwh=600.0, sek=650.0)
            coord._ledger.add(d, "savings_actual", kwh=480.0, sek=470.0)
            coord._ledger.add(d, "reference", kwh=590.0, sek=610.0)
            coord._ledger.add(d, "fixed_grid", kwh=0.0, sek=45.0)
            coord._ledger.add(d, "capacity", kwh=0.0, sek=180.0)
            coord._ledger.add(d, "reason:spot_cheap", kwh=200.0, sek=120.0)
            coord._ledger.add(d, "reason:dhw_scheduled", kwh=145.2, sek=130.1)
            coord._ledger.add(d, "reason:comfort_hold", kwh=220.5, sek=275.3)
            mk = f"{d.year:04d}-{d.month:02d}"
            meta = coord._ledger.months[mk].setdefault("meta", {})
            meta["reference_basis"] = [2.0, 1.0]
            meta["fuel_account"] = [1.0, 1.0]
            meta["fuel_basis"] = [1.0, 1.0]
            meta["hybrid_fuel_basis"] = [1.0, 1.0]
            meta["coverage_hours"] = [360.0, 1.0]
            meta["spot_price"] = [0.95, 1.0]
            meta["capacity_peak_kw"] = [5.2, 1.0]
            coord._month_reports[mk] = lm.freeze_month_report(
                coord._ledger,
                mk,
                compressor_starts=120,
                contract_comparison={
                    "month": mk,
                    "spot_sek": 525.4,
                    "monthly_average_sek": 580.0,
                    "fixed_sek": 707.1,
                    "load_profile_value_per_kwh": 0.097,
                    "cheapest": "spot",
                },
            )

        if room_ids:
            hist = room_history.History()
            for step in range(200):
                t_min = int((now - timedelta(minutes=30 * (200 - step))).timestamp() // 60)
                p = room_history.Period(start=t_min)
                for i, r in enumerate(room_ids):
                    p.rooms[r] = [2000 + (i % 5) * 10 + (step % 5), 2100, (step + i) % 2, 1]
                p.outdoor = -500
                p.floor_return = 3000
                p.power = [150]
                p.space = 1
                p.cycles = 1
                room_history._close_period(hist, p)
            rep_hist = room_history.identifiability_report(hist)
            room_record.report_of = lambda _c: rep_hist

        book = price_tiles.book(coord)
        for tn in price_tiles.TILE_NAMES:
            book[tn] = {
                "overrides": {"min_temperature": 18.0},
                "days": [{"day": now.date().isoformat(), "sum": 120.5, "count": 4}],
                "min_room_temperature": 19.2,
                "computed_at": now.isoformat(timespec="seconds"),
            }

        async def _noop(*_a: Any, **_k: Any) -> None:
            return None

        coord._fetch_tibber_prices = _noop
        coord._fetch_weather_forecast = _noop
        coord._fetch_solar_forecast = _noop
        data = asyncio.run(coord._async_update_data())
        coord.data = data

        ents: list[Any] = []
        for pl in integration.PLATFORM_LIST:
            mod = importlib.import_module(f"heatpump_optimizer.{str(pl)}")
            asyncio.run(mod.async_setup_entry(hass, entry, ents.extend))

        rep = _entity_audit(ents, exclude_savings_months=args.exclude_savings_months)
        data_compact = _compact_bytes(data)
        data_orjson = _orjson_bytes(data)
        print(f"RESULT mode=full name")
        print(f"RESULT months={args.months} count")
        print(f"RESULT rooms={n_rooms} count")
        print(f"RESULT stale_inputs={int(bool(args.stale_inputs))} flag")
        print(f"RESULT rooms_stale={int(bool(args.rooms_stale))} flag")
        print(f"RESULT exclude_savings_months={int(bool(args.exclude_savings_months))} flag")
        print(f"RESULT entities={rep['count']} count")
        print(f"RESULT data_dict_compact={data_compact} B")
        if data_orjson is not None:
            print(f"RESULT data_dict_orjson={data_orjson} B")
        print(f"RESULT all_attrs_compact={rep['total_all']} B")
        print(f"RESULT rec_attrs_compact={rep['total_rec']} B")
        print(f"RESULT rec_enabled_attrs_compact={rep['total_en_rec']} B")
        print(f"RESULT rec_attrs_default_json={rep['total_rec_default']} B")
        print(f"RESULT unrec_attrs_compact={rep['total_unrec']} B")
        print(f"RESULT rec_day_at_10m_compact={rep['total_rec'] * CYCLES_PER_DAY_MIN_INTERVAL} B")
        print(f"RESULT rec_day_at_10m_enabled_compact={rep['total_en_rec'] * CYCLES_PER_DAY_MIN_INTERVAL} B")
        print(f"RESULT rec_day_at_10m_default_json={rep['total_rec_default'] * CYCLES_PER_DAY_MIN_INTERVAL} B")
        print(f"RESULT max_entity_rec_compact={rep['max_rec'][0]} B")
        print(f"RESULT max_entity_rec_name={rep['max_rec'][1]} id")
        print(f"RESULT max_entity_all_compact={rep['max_all'][0]} B")
        print(f"RESULT max_entity_all_name={rep['max_all'][1]} id")
        for b_rec, b_def, b_all, b_unrec, en, cls, eid in rep["top"][:10]:
            print(f"RESULT top_{cls}_rec={b_rec} B")
            print(f"RESULT top_{cls}_rec_default={b_def} B")
            print(f"RESULT top_{cls}_all={b_all} B")
    finally:
        room_record.report_of = orig_rep
        dt_util.freeze(None)


def _run_fixture(args: argparse.Namespace) -> None:
    import replay as rp
    from harness import FakeEntry, FakeHass, FakeState
    from homeassistant.util import dt as dt_util
    import heatpump_optimizer as integration
    from heatpump_optimizer import const, coordinator as cm
    from heatpump_optimizer.price_model import entity_priced

    fixture_map = {
        "synthetic": Path("tests/replay/synthetic-dhw-only.json"),
        "owner": Path("tests/replay/install-away.json"),
    }
    path = fixture_map[args.fixture]
    fixture = json.loads(path.read_text())
    rec = rp.Recording(fixture["states"])
    entry_data = dict(fixture["entry"]["data"])
    entry_options = dict(fixture["entry"]["options"])
    config = {**entry_data, **entry_options}
    start = dt_util.as_utc(rp._ts(fixture["window"]["start"]))
    end = dt_util.as_utc(rp._ts(fixture["window"]["end"]))
    span_s = max(1.0, (end - start).total_seconds())
    step = timedelta(
        minutes=int(config.get(const.CONF_OPTIMIZATION_INTERVAL, const.DEFAULT_OPTIMIZATION_INTERVAL))
    )
    _worker = rp.InProcessWorker()
    cm._ensure_worker = lambda: _worker
    hass = FakeHass()
    weather_id = config.get(const.CONF_WEATHER_ENTITY)

    async def forecasts(call: Any) -> dict[str, Any]:
        now = dt_util.now()
        rows = rec.after(weather_id, now)
        out = []
        for h in range(48):
            t = dt_util.as_utc(now) + timedelta(hours=h)
            row = next((r for r in reversed(rows) if r[0] <= t), rows[0] if rows else None)
            if row is None:
                break
            attrs = row[2]
            out.append(
                {
                    "datetime": t.isoformat(),
                    "temperature": attrs.get("temperature"),
                    "wind_speed": attrs.get("wind_speed", 0.0),
                    "precipitation": attrs.get("precipitation", 0.0),
                    "condition": row[1],
                }
            )
        return {weather_id: {"forecast": out}} if out else {}

    if weather_id:
        hass.services.async_register("weather", "get_forecasts", forecasts)

    entry = FakeEntry(data=entry_data, options=entry_options)
    coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    price_series = fixture.get("price_series_entity")

    async def no_solar() -> None:
        coord._open_meteo = None

    coord._fetch_solar_forecast = no_solar
    if not entity_priced(config):

        async def recorded_prices() -> None:
            now = dt_util.now()
            day0 = now.replace(hour=0, minute=0, second=0, microsecond=0)
            span = 2 if now.hour >= 13 else 1
            rows = []
            t = dt_util.as_utc(day0)
            while t < day0 + timedelta(days=span):
                ref_t = start + timedelta(seconds=(t - start).total_seconds() % span_s)
                row = rec.at(price_series, ref_t) if price_series else None
                value = rp._num(row[1]) if row else None
                if value is not None:
                    rows.append({"total": value, "starts_at": dt_util.as_local(t).isoformat(), "level": "NORMAL"})
                t += timedelta(minutes=15)
            if rows:
                coord._prices = rows

        coord._fetch_tibber_prices = recorded_prices

    ents: list[Any] = []
    for pl in integration.PLATFORM_LIST:
        mod = importlib.import_module(f"heatpump_optimizer.{str(pl)}")
        asyncio.run(mod.async_setup_entry(hass, entry, ents.extend))

    max_rec_cycle = 0
    max_data_cycle = 0
    max_ent = (0, "")
    last_rep: dict[str, Any] = {}
    for i in range(args.cycles):
        now = start + step * i
        ref_now = start + timedelta(seconds=(now - start).total_seconds() % span_s)
        dt_util.freeze(now)
        for entity_id in fixture["inputs"]:
            row = rec.at(entity_id, ref_now)
            if row is None:
                continue
            updated, state, attrs, reported = row
            delta = now - ref_now
            if delta and isinstance(attrs, dict) and ("raw_today" in attrs or "raw_tomorrow" in attrs):
                shifted = dict(attrs)
                for rk in ("raw_today", "raw_tomorrow"):
                    rows_p = attrs.get(rk)
                    if isinstance(rows_p, list):
                        out_p = []
                        for item in rows_p:
                            if isinstance(item, dict):
                                ni = dict(item)
                                for tk in ("start", "end"):
                                    tv = ni.get(tk)
                                    if isinstance(tv, str):
                                        try:
                                            ni[tk] = (rp._ts(tv) + delta).isoformat()
                                        except Exception:  # noqa: BLE001
                                            pass
                                out_p.append(ni)
                            else:
                                out_p.append(item)
                        shifted[rk] = out_p
                attrs = shifted
            hass.states.set(
                entity_id,
                FakeState(
                    state,
                    last_updated=updated + delta,
                    last_reported=min(now, (reported + delta) if reported else (updated + delta)),
                    attributes=attrs,
                ),
            )
        data = asyncio.run(coord._async_update_data())
        coord.data = data
        db = _compact_bytes(data)
        max_data_cycle = max(max_data_cycle, db)
        if i == 0 or i == args.cycles - 1 or i % 20 == 0:
            rep = _entity_audit(ents)
            last_rep = rep
            max_rec_cycle = max(max_rec_cycle, rep["total_rec"])
            if rep["max_rec"][0] > max_ent[0]:
                max_ent = rep["max_rec"]
    dt_util.freeze(None)
    cpd = int(round(1440.0 / (step.total_seconds() / 60.0)))
    print(f"RESULT fixture={args.fixture} name")
    print(f"RESULT cycles={args.cycles} cycles")
    print(f"RESULT step_minutes={int(step.total_seconds() // 60)} min")
    print(f"RESULT data_dict_max_compact={max_data_cycle} B")
    print(f"RESULT rec_attrs_max_compact={max_rec_cycle} B")
    print(f"RESULT rec_attrs_final_compact={last_rep.get('total_rec', 0)} B")
    print(f"RESULT unrec_attrs_final_compact={last_rep.get('total_unrec', 0)} B")
    print(f"RESULT rec_day_at_fixture_step={max_rec_cycle * cpd} B")
    print(f"RESULT rec_day_at_10m={max_rec_cycle * CYCLES_PER_DAY_MIN_INTERVAL} B")
    print(f"RESULT max_entity_rec_compact={max_ent[0]} B")
    print(f"RESULT max_entity_rec_name={max_ent[1]} id")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("scenarios", "full", "fixture"), default="full")
    ap.add_argument("--fixture", choices=("synthetic", "owner"), default="synthetic")
    ap.add_argument("--cycles", type=int, default=160)
    ap.add_argument("--months", type=int, default=24)
    ap.add_argument("--rooms", type=int, default=32)
    ap.add_argument("--stale-inputs", action="store_true")
    ap.add_argument("--rooms-stale", action="store_true")
    ap.add_argument("--exclude-savings-months", action="store_true")
    args = ap.parse_args()

    p0, t0, sw0 = time.process_time(), time.thread_time(), _swapins()
    if args.mode == "scenarios":
        _run_scenarios()
    elif args.mode == "full":
        _run_full(args)
    else:
        _run_fixture(args)
    p_cpu, t_cpu = time.process_time() - p0, time.thread_time() - t0
    tf = p_cpu / t_cpu if t_cpu > 0 else 0.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

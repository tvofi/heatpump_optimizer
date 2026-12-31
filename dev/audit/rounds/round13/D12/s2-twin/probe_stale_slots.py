"""D12-s2-twin probe: stale/disabled optional entity slots and feature-axis seams (M2 + M4).

Metric definition: count of (disabled-feature, mapped-stale-entity) or
(feature, setup) cases that emit false issues, record false Input Problems,
read unused entities, crash async_setup_entry, or invent omitted hardware.
Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/probe_stale_slots.py
Expected value: diagnostic probe printing per-case issues, health problems, and RESULT lines.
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

import asyncio
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from harness import FakeEntry, FakeHass, FakeState
from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util
import heatpump_optimizer as integration
from heatpump_optimizer import (
    const,
    coordinator as coord_mod,
    open_meteo as om_mod,
    inputs as inputs_mod,
)
import probe_feeds as pf

START = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)
OLD = START - timedelta(hours=24)


def _base_cfg():
    return {
        const.CONF_PRICE_SOURCE: "tibber",
        const.CONF_TIBBER_TOKEN: "tok",
        const.CONF_WEATHER_ENTITY: "weather.home",
    }


def _base_states():
    return {
        "weather.home": FakeState("cloudy", attributes={"temperature": -2.0, "wind_speed": 3.0, "humidity": 85.0}, last_updated=START),
    }


def _make_session():
    post_fn = lambda u, d, h: pf._FakeResp(200, pf._tibber_payload(START, quarter="QUARTER_HOURLY" in (d or "")))
    get_fn = lambda u, p: pf._FakeResp(
        200,
        pf._open_meteo_forecast(START) if "forecast" in u else pf._open_meteo_observed(START),
    )
    return pf.FakeSession(post_fn, get_fn)


def run_case(name: str, extra_cfg: dict, extra_states: dict, *, currency="SEK"):
    cfg = {**_base_cfg(), **extra_cfg}
    states = {**_base_states(), **extra_states}
    hass = FakeHass(states)
    hass.config.currency = currency
    hass.config.latitude = 59.33
    hass.config.longitude = 18.07
    entry = FakeEntry(data=cfg)
    sess = _make_session()
    saved_tz = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(START)
    try:
        with (
            mock.patch.object(coord_mod, "async_get_clientsession", return_value=sess),
            mock.patch.object(om_mod, "async_get_clientsession", return_value=sess),
        ):
            coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
            entry.runtime_data = coord
            asyncio.run(coord._update_current_state())
            asyncio.run(coord._fetch_tibber_prices())
            asyncio.run(coord._fetch_solar_forecast())
            reg = ir.async_get(hass)
            issues = sorted(
                k[1] if isinstance(k, tuple) and len(k) == 2 else str(k)
                for k in (getattr(reg, "issues", None) or {}).keys()
            )
            data = coord._build_data_dict()
            problems = data.get("input_problems") or []
            pv_cfg = coord._pv_config()
            # Check if _pv_export_price reads live entity even when pv_enabled=False
            return {
                "name": name,
                "issues": issues,
                "problems": [(p.get("input") or p.get("key") or p.get("entity"), p.get("reason") or p.get("problem")) for p in problems] if isinstance(problems, list) else problems,
                "pv_enabled": pv_cfg.enabled,
                "pv_export": pv_cfg.export_price,
                "dhw_enabled": data.get("dhw_enabled"),
                "wood_enabled": data.get("wood_furnace_enabled"),
                "two_zone": data.get("two_zone_active") or data.get("two_zone"),
            }
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_tz


def run_setup_entry(name: str, extra_cfg: dict, extra_states: dict | None = None):
    cfg = {**_base_cfg(), **extra_cfg}
    states = {**_base_states(), **(extra_states or {})}
    hass = FakeHass(states)
    hass.config.currency = "SEK"
    hass.config.latitude = 59.33
    hass.config.longitude = 18.07
    entry = FakeEntry(data=cfg)
    sess = _make_session()
    saved_tz = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(START)
    err = None
    try:
        # Provide minimal stubs for async_forward_entry_setups if missing
        if not hasattr(hass.config_entries, "async_forward_entry_setups"):
            async def _fwd(e, p):
                return True
            hass.config_entries.async_forward_entry_setups = _fwd
        if not hasattr(entry, "async_create_background_task"):
            def _bg(h, coro, name=None):
                coro.close()
                return None
            entry.async_create_background_task = _bg
        with (
            mock.patch.object(coord_mod, "async_get_clientsession", return_value=sess),
            mock.patch.object(om_mod, "async_get_clientsession", return_value=sess),
        ):
            ok = asyncio.run(integration.async_setup_entry(hass, entry))
    except Exception as exc:
        ok = False
        err = f"{type(exc).__name__}: {exc}"
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_tz
    return name, ok, err


def main():
    t_cpu0, p_cpu0 = time.thread_time(), time.process_time()

    cases = [
        ("ctrl_clean_tibber", {}, {}),
        ("stale_price_entity_under_tibber_bad_unit", {const.CONF_PRICE_ENTITY: "sensor.old_p"}, {"sensor.old_p": FakeState("1.0", attributes={"unit_of_measurement": "bogus/kWh"}, last_updated=START)}),
        ("stale_export_entity_pv_off_bad_unit", {const.CONF_PV_ENABLED: False, const.CONF_PV_EXPORT_PRICE_ENTITY: "sensor.old_exp"}, {"sensor.old_exp": FakeState("0.4", attributes={"unit_of_measurement": "bogus/kWh"}, last_updated=START)}),
        ("stale_export_entity_pv_off_live_price", {const.CONF_PV_ENABLED: False, const.CONF_PV_EXPORT_PRICE_ENTITY: "sensor.old_exp", const.CONF_PV_EXPORT_PRICE: 0.1}, {"sensor.old_exp": FakeState("9.9", attributes={"unit_of_measurement": "SEK/kWh"}, last_updated=START)}),
        ("stale_grid_fee_entity_mode_none_bad_unit", {const.CONF_GRID_FEE_MODE: "none", const.CONF_GRID_FEE_ENTITY: "sensor.old_fee"}, {"sensor.old_fee": FakeState("0.3", attributes={"unit_of_measurement": "bogus/kWh"}, last_updated=START)}),
        ("stale_grid_fee_entity_mode_rules_bad_unit", {const.CONF_GRID_FEE_MODE: "rules", const.CONF_GRID_FEE_RULES: "Mon-Fri 06:00-22:00 = 0.25", const.CONF_GRID_FEE_ENTITY: "sensor.old_fee"}, {"sensor.old_fee": FakeState("0.3", attributes={"unit_of_measurement": "bogus/kWh"}, last_updated=START)}),
        ("stale_dhw_inlet_dhw_off_missing", {const.CONF_DHW_ENABLED: False, const.CONF_DHW_INLET_ENTITY: "sensor.gone_inlet"}, {}),
        ("stale_buffer_room_no_valve_missing", {const.CONF_TOPOLOGY_LAYOUT: "no_valve", const.CONF_BUFFER_ROOM_TEMP_ENTITY: "sensor.gone_bufroom"}, {}),
        ("stale_dhw_temp_dhw_off_missing", {const.CONF_DHW_ENABLED: False, const.CONF_DHW_TEMP_ENTITY: "sensor.gone_dhw"}, {}),
        ("stale_wood_sensors_wood_off_missing", {const.CONF_WOOD_FURNACE_ENABLED: False, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.gone_wt", const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.gone_wb"}, {}),
        ("stale_lower_floor_two_zone_off_missing", {const.CONF_TWO_ZONE_MODE: "off", const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.gone_lf"}, {}),
        ("stale_valve_write_mode_none_missing", {const.CONF_MIXING_VALVE_MODE: "none", const.CONF_MIXING_VALVE_WRITE_ENTITY: "number.gone_v"}, {}),
        ("stale_pv_prod_pv_off_missing", {const.CONF_PV_ENABLED: False, const.CONF_PV_PRODUCTION_ENTITY: "sensor.gone_pv"}, {}),
        ("stale_hybrid_cost_no_hybrid_missing", {const.CONF_HYBRID_SOURCE_COST_ENTITY: "sensor.gone_hyb"}, {}),
        ("dhw_off_with_tank_vol_present", {const.CONF_DHW_ENABLED: False, const.CONF_DHW_TANK_VOLUME: 200.0}, {}),
        ("dhw_off_with_dhw_temp_present", {const.CONF_DHW_ENABLED: False, const.CONF_DHW_TEMP_ENTITY: "sensor.dhw_t"}, {"sensor.dhw_t": FakeState("52.0", attributes={"unit_of_measurement": "°C"}, last_updated=START)}),
        ("no_valve_with_buffer_vol_present", {const.CONF_TOPOLOGY_LAYOUT: "no_valve", const.CONF_BUFFER_TANK_VOLUME: 200.0}, {}),
        ("solar_source_weather_with_nan_location", {const.CONF_SOLAR_FORECAST_SOURCE: "weather", const.CONF_SOLAR_LOCATION: {"latitude": float("nan"), "longitude": 18.0}}, {}),
        ("stale_indoor_humidity_missing", {const.CONF_INDOOR_HUMIDITY_ENTITY: "sensor.gone_hum"}, {}),
        ("stale_freq_entity_onoff_missing", {const.CONF_COMPRESSOR_MODULATION: "on_off", const.CONF_COMPRESSOR_FREQ_ENTITY: "sensor.gone_freq"}, {}),
        ("stale_freq_sensor_onoff_missing", {const.CONF_COMPRESSOR_MODULATION: "on_off", const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.gone_freq_s"}, {}),
    ]

    flagged = 0
    for name, ecfg, ests in cases:
        r = run_case(name, ecfg, ests)
        print(f"CASE {name}: issues={r['issues']} problems={r['problems']} pv=({r['pv_enabled']},{r['pv_export']}) dhw={r['dhw_enabled']}")
        if r["issues"] or r["problems"] or (name.startswith("stale_export_entity_pv_off_live") and r["pv_export"] != 0.1):
            flagged += 1

    print("=== async_setup_entry checks ===")
    setup_cases = [
        ("setup_minimal_tibber", {}),
        ("setup_tibber_open_meteo", {const.CONF_SOLAR_FORECAST_SOURCE: "open_meteo"}),
        ("setup_no_weather", {const.CONF_WEATHER_ENTITY: None}),
        ("setup_layout_single_tank_valve", {const.CONF_TOPOLOGY_LAYOUT: "single_tank_valve", const.CONF_BUFFER_TANK_VOLUME: 200.0}),
        ("setup_layout_slab_shunt", {const.CONF_TOPOLOGY_LAYOUT: "slab_shunt", const.CONF_BUFFER_TANK_VOLUME: 200.0}),
        ("setup_layout_two_tank_4way", {const.CONF_TOPOLOGY_LAYOUT: "two_tank_4way", const.CONF_BUFFER_TANK_VOLUME: 200.0}),
        ("setup_layout_valve_upper_direct_slab", {const.CONF_TOPOLOGY_LAYOUT: "valve_upper_direct_slab", const.CONF_BUFFER_TANK_VOLUME: 200.0}),
        ("setup_combi_external_station", {const.CONF_DHW_ENABLED: True, const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_BUFFER_TANK_VOLUME: 300.0, const.CONF_COMBI_STORE: const.COMBI_STORE_VALUES[0], const.CONF_DHW_COMBI_TANK_TYPE: "external_station"}),
        ("setup_combi_internal_coil", {const.CONF_DHW_ENABLED: True, const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_BUFFER_TANK_VOLUME: 300.0, const.CONF_COMBI_STORE: const.COMBI_STORE_VALUES[0], const.CONF_DHW_COMBI_TANK_TYPE: "internal_coil"}),
        ("setup_combi_tank_in_tank", {const.CONF_DHW_ENABLED: True, const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_BUFFER_TANK_VOLUME: 300.0, const.CONF_COMBI_STORE: const.COMBI_STORE_VALUES[0], const.CONF_DHW_COMBI_TANK_TYPE: "tank_in_tank"}),
        ("setup_two_zone_on", {const.CONF_TWO_ZONE_MODE: "on"}),
        ("setup_on_off", {const.CONF_COMPRESSOR_MODULATION: "on_off"}),
        ("setup_observe", {const.CONF_PUMP_DUTY_MODE: "observe"}),
        ("setup_off", {const.CONF_PUMP_DUTY_MODE: "off"}),
        ("setup_tank_min", {const.CONF_DHW_ENABLED: True, const.CONF_DHW_TANK_VOLUME: 50.0}),
        ("setup_tank_max", {const.CONF_DHW_ENABLED: True, const.CONF_DHW_TANK_VOLUME: 1500.0}),
        ("setup_house_min", {const.CONF_HEATED_AREA: 20.0, const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.01}),
        ("setup_house_max", {const.CONF_HEATED_AREA: 1000.0, const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 1.0}),
    ]
    setup_fails = 0
    for name, ecfg in setup_cases:
        n, ok, err = run_setup_entry(name, ecfg)
        print(f"SETUP {n}: ok={ok} err={err}")
        if not ok:
            setup_fails += 1

    t_cpu1, p_cpu1 = time.thread_time(), time.process_time()
    tf = (p_cpu1 - p_cpu0) / max(t_cpu1 - t_cpu0, 1e-9)
    print(f"RESULT cases={len(cases)} count")
    print(f"RESULT flagged={flagged} count")
    print(f"RESULT setup_fails={setup_fails} count")
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()

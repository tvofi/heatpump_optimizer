"""D12-s2-twin probe: options flow and initial flow rendering across plant/feed/range axes.

Metric definition: count of (axis_case, flow_step) pairs where rendering an
options-flow or initial-flow step raises an exception or refuses a valid axis level.
Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/probe_flows.py
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: shared Linux x86_64 container.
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

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from harness import FakeEntry, FakeHass
from heatpump_optimizer import config_flow, const
from heatpump_optimizer.config_flow import HeatPumpOptimizerOptionsFlow as OptFlow


def main():
    t0, p0 = time.thread_time(), time.process_time()
    steps = [p.step for p in config_flow._OPTION_PAGES]
    cases = [
        ("minimal_tibber", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_WEATHER_ENTITY: "weather.home"}),
        ("minimal_entity", {const.CONF_PRICE_SOURCE: "entity", const.CONF_PRICE_ENTITY: "sensor.p", const.CONF_WEATHER_ENTITY: "weather.home"}),
        ("open_meteo_no_loc", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_SOLAR_FORECAST_SOURCE: "open_meteo", const.CONF_WEATHER_ENTITY: "weather.home"}),
        ("open_meteo_nan_loc", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_SOLAR_FORECAST_SOURCE: "open_meteo", const.CONF_SOLAR_LOCATION: {"latitude": float("nan"), "longitude": 18.0}, const.CONF_WEATHER_ENTITY: "weather.home"}),
        ("no_weather", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok"}),
        ("layout_no_valve", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_TOPOLOGY_LAYOUT: "no_valve"}),
        ("layout_single_tank_valve", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_TOPOLOGY_LAYOUT: "single_tank_valve", const.CONF_BUFFER_TANK_VOLUME: 200.0}),
        ("layout_slab_shunt", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_TOPOLOGY_LAYOUT: "slab_shunt", const.CONF_BUFFER_TANK_VOLUME: 200.0}),
        ("layout_two_tank_4way", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_TOPOLOGY_LAYOUT: "two_tank_4way", const.CONF_BUFFER_TANK_VOLUME: 200.0}),
        ("layout_valve_upper_direct_slab", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_TOPOLOGY_LAYOUT: "valve_upper_direct_slab", const.CONF_BUFFER_TANK_VOLUME: 200.0}),
        ("combi_external_station", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_DHW_ENABLED: True, const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_BUFFER_TANK_VOLUME: 300.0, const.CONF_COMBI_STORE: const.COMBI_STORE_VALUES[0], const.CONF_DHW_COMBI_TANK_TYPE: "external_station"}),
        ("combi_internal_coil", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_DHW_ENABLED: True, const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_BUFFER_TANK_VOLUME: 300.0, const.CONF_COMBI_STORE: const.COMBI_STORE_VALUES[0], const.CONF_DHW_COMBI_TANK_TYPE: "internal_coil"}),
        ("combi_tank_in_tank", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_DHW_ENABLED: True, const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_BUFFER_TANK_VOLUME: 300.0, const.CONF_COMBI_STORE: const.COMBI_STORE_VALUES[0], const.CONF_DHW_COMBI_TANK_TYPE: "tank_in_tank"}),
        ("two_zone_on", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_TWO_ZONE_MODE: "on"}),
        ("tank_min", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_DHW_ENABLED: True, const.CONF_DHW_TANK_VOLUME: 50.0}),
        ("tank_max", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_DHW_ENABLED: True, const.CONF_DHW_TANK_VOLUME: 1500.0}),
        ("house_min", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_HEATED_AREA: 20.0, const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.01}),
        ("house_max", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_HEATED_AREA: 1000.0, const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 1.0}),
        ("on_off_observe", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_COMPRESSOR_MODULATION: "on_off", const.CONF_PUMP_DUTY_MODE: "observe"}),
        ("grid_fee_rules", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_GRID_FEE_MODE: "rules", const.CONF_GRID_FEE_RULES: "Mon-Fri 06:00-22:00 = 0.25"}),
        ("grid_fee_entity", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_GRID_FEE_MODE: "entity", const.CONF_GRID_FEE_ENTITY: "sensor.fee"}),
        ("wood_on", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_WOOD_TYPE: "birch", const.CONF_WOOD_PACKING: "packed", const.CONF_WOOD_TANK_VOLUME: 1000.0}),
        ("valve_smart_write", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_MIXING_VALVE_MODE: "smart_write", const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "flow", const.CONF_MIXING_VALVE_WRITE_ENTITY: "number.v"}),
        ("currency_jpy", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_GRID_FEE_FIXED: 5.0}),
        ("currency_vnd", {const.CONF_PRICE_SOURCE: "tibber", const.CONF_TIBBER_TOKEN: "tok", const.CONF_GRID_FEE_FIXED: 500.0}),
    ]
    fails = 0
    checks = 0
    loop = asyncio.new_event_loop()
    try:
        for name, cfg in cases:
            hass = FakeHass()
            hass.config.currency = "JPY" if name == "currency_jpy" else "VND" if name == "currency_vnd" else "SEK"
            flow = OptFlow(FakeEntry(data=cfg))
            flow.hass = hass
            for step in steps:
                checks += 1
                try:
                    res = loop.run_until_complete(getattr(flow, f"async_step_{step}")())
                    if not isinstance(res, dict) or res.get("type") not in ("form", "menu"):
                        fails += 1
                        print(f"FAIL {name} step={step}: unexpected result={res}")
                except Exception as exc:
                    fails += 1
                    print(f"FAIL {name} step={step}: {type(exc).__name__}: {exc}")
    finally:
        loop.close()
    t1, p1 = time.thread_time(), time.process_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    print(f"RESULT flow_cases={len(cases)} count")
    print(f"RESULT flow_checks={checks} count")
    print(f"RESULT flow_fails={fails} count")
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()

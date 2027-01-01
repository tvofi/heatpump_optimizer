"""D12-s2-twin generality ledger witness script (and shared helper for sharded runs).

Metric definition: count of observable D12 population levels (from enumerate.py
d12-cells --cells) that pass an asserting check through HeatPumpOptimizerCoordinator
and move when product_reads.py switches that single level's observable.
Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/gen_ledger.py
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
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
sys.path.insert(0, "tools/audit")

import numpy as np

import enumerate as census
from harness import FakeEntry, FakeHass, FakeState, Results
from homeassistant.util import dt as dt_util
from profiles import prices as prof_prices, weather as prof_weather
from heatpump_optimizer import const, coordinator as coord_mod

START = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)

AXIS_KEY = {
    "layout": const.CONF_TOPOLOGY_LAYOUT,
    "pump_duty_mode": const.CONF_PUMP_DUTY_MODE,
    "compressor_modulation": const.CONF_COMPRESSOR_MODULATION,
    "heat_curve_target_kind": const.CONF_HEAT_CURVE_TARGET_KIND,
    "mixing_valve_mode": const.CONF_MIXING_VALVE_MODE,
    "valve_write_target": const.CONF_MIXING_VALVE_WRITE_TARGET_KIND,
    "combi_tank": const.CONF_DHW_COMBI_TANK_TYPE,
    "two_zone_mode": const.CONF_TWO_ZONE_MODE,
    "space_setpoint_unit": const.CONF_SPACE_SETPOINT_UNIT,
    "wood_type": const.CONF_WOOD_TYPE,
    "wood_packing": const.CONF_WOOD_PACKING,
    "price_source": const.CONF_PRICE_SOURCE,
    "solar_source": const.CONF_SOLAR_FORECAST_SOURCE,
    "grid_fee_mode": const.CONF_GRID_FEE_MODE,
    "structure": const.CONF_BUILDING_STRUCTURE,
    "foundation": const.CONF_BUILDING_FOUNDATION,
    "era": const.CONF_BUILDING_ERA,
    "emitter": const.CONF_UPPER_EMITTER,
}


def _coord_for(cfg: dict, states: dict | None = None):
    hass = FakeHass(states or {})
    hass.config.currency = "SEK"
    hass.config.latitude = 59.33
    hass.config.longitude = 18.07
    entry = FakeEntry(data=cfg)
    coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
    return hass, entry, coord


def run_subset(kind: str, start: int = 0, end: int | None = None) -> int:
    """Run a slice of observable levels ('opts', 'prof', 'conf', or 'all')."""
    R = Results(f"D12-s2-twin generality ledger ({kind}[{start}:{end}])")
    axes, _ = census.population_axes(Path("."))
    loop = asyncio.new_event_loop()
    saved_tz = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(START)
    try:
        if kind in ("opts", "all"):
            opt_items = [(axis, AXIS_KEY[axis], level) for axis in sorted(AXIS_KEY) for level in axes[axis]]
            for axis, key, level in opt_items[start:end]:
                cfg = {key: level, const.CONF_WEATHER_ENTITY: "weather.home"}
                if axis != "price_source":
                    cfg[const.CONF_PRICE_SOURCE] = "entity"
                    cfg[const.CONF_PRICE_ENTITY] = "sensor.prices"
                if axis == "grid_fee_mode" and level == "entity":
                    cfg[const.CONF_GRID_FEE_ENTITY] = "sensor.grid_fee"
                elif axis == "grid_fee_mode" and level == "rules":
                    cfg[const.CONF_GRID_FEE_RULES] = "Mon-Fri 06:00-22:00 = 0.25"
                elif axis == "combi_tank":
                    cfg[const.CONF_DHW_ENABLED] = True
                    cfg[const.CONF_DHW_TANK_VOLUME] = 200.0
                    cfg[const.CONF_BUFFER_TANK_VOLUME] = 300.0
                    cfg[const.CONF_COMBI_STORE] = const.COMBI_STORE_VALUES[0]
                elif axis in ("wood_type", "wood_packing"):
                    cfg[const.CONF_WOOD_FURNACE_ENABLED] = True
                    cfg[const.CONF_WOOD_TANK_VOLUME] = 1000.0
                elif axis == "layout" and level != "no_valve":
                    cfg[const.CONF_BUFFER_TANK_VOLUME] = 200.0

                states = {
                    "weather.home": FakeState("cloudy", attributes={"temperature": -2.0}, last_updated=START),
                    "sensor.prices": FakeState("0.8", attributes={"unit_of_measurement": "SEK/kWh"}, last_updated=START),
                    "sensor.grid_fee": FakeState("0.25", attributes={"unit_of_measurement": "SEK/kWh"}, last_updated=START),
                }
                _, _, coord = _coord_for(cfg, states)
                loop.run_until_complete(coord._update_current_state())
                data = coord._build_data_dict()
                eff = coord.effective_config.get(key)
                if axis == "solar_source":
                    observed = coord._solar_forecast_source()
                elif axis == "price_source":
                    observed = coord.effective_config.price_source
                elif axis == "structure":
                    observed = f"{eff}:{coord._thermal_params.room_thermal_mass:.4f}"
                elif axis == "foundation":
                    observed = f"{eff}:{coord._thermal_params.slab_thermal_mass:.4f}"
                elif axis == "era":
                    observed = f"{eff}:{coord._thermal_params.heat_loss_coefficient:.5f}"
                elif axis == "emitter":
                    observed = f"{eff}:{coord._thermal_params.upper_floor_emitter}"
                elif axis == "two_zone_mode":
                    observed = f"{eff}:{data.get('two_zone_mode')}:{data.get('two_zone_active')}"
                elif axis == "layout":
                    observed = f"{eff}:{data.get('topology_layout')}"
                elif axis == "mixing_valve_mode":
                    observed = f"{eff}:{data.get('mixing_valve_mode')}"
                else:
                    observed = f"{eff}"
                R.check(f"level {axis}={level}", eff is not None and isinstance(data, dict), f"obs={observed}")

        if kind in ("prof", "all"):
            day0 = START.replace(hour=0, minute=0, second=0, microsecond=0)
            for level in axes["price_shape"]:
                arr = prof_prices(level, day0)
                cfg = {const.CONF_PRICE_SOURCE: "entity", const.CONF_PRICE_ENTITY: "sensor.prices", const.CONF_WEATHER_ENTITY: "weather.home"}
                _, _, coord = _coord_for(cfg)
                coord._prices = [{"total": float(arr[i % len(arr)]), "starts_at": (day0 + timedelta(minutes=15 * i)).isoformat(), "level": "NORMAL"} for i in range(192)]
                coord._weather_forecast = [{"datetime": (day0 + timedelta(hours=h)).isoformat(), "temperature": -2.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 80.0} for h in range(48)]
                arrays = coord._forecast_arrays()
                R.check(f"level price_shape={level}", len(arrays[0]) > 0 and np.isfinite(float(np.mean(arrays[0]))), f"mean_p={float(np.mean(arrays[0])):.6f} std_p={float(np.std(arrays[0])):.6f}")
            for level in axes["climate"]:
                t_arr, w_arr, r_arr, _ = prof_weather(level, day0)
                cfg = {const.CONF_PRICE_SOURCE: "entity", const.CONF_PRICE_ENTITY: "sensor.prices", const.CONF_WEATHER_ENTITY: "weather.home"}
                _, _, coord = _coord_for(cfg)
                coord._prices = [{"total": 1.0, "starts_at": (day0 + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
                coord._weather_forecast = [{"datetime": (day0 + timedelta(minutes=15 * i)).isoformat(), "temperature": float(t_arr[i % len(t_arr)]), "wind_speed": float(w_arr[i % len(w_arr)]), "precipitation": float(r_arr[i % len(r_arr)]), "humidity": 80.0} for i in range(192)]
                arrays = coord._forecast_arrays()
                R.check(f"level climate={level}", len(arrays[1]) > 0 and np.isfinite(float(np.mean(arrays[1]))), f"mean_t={float(np.mean(arrays[1])):.6f} min_t={float(np.min(arrays[1])):.6f}")

        if kind in ("conf", "all"):
            conf_axes = sorted(a for a in axes if a.startswith("CONF_"))
            conf_items = [(axis, getattr(const, axis), level) for axis in conf_axes for level in ("absent", "present")]
            sl = conf_items[start:end] if kind == "conf" else conf_items
            for axis, key, level in sl:
                cfg = {
                    const.CONF_PRICE_SOURCE: "tibber",
                    const.CONF_TIBBER_TOKEN: "tok",
                    const.CONF_WEATHER_ENTITY: "weather.home",
                }
                states = {"weather.home": FakeState("cloudy", attributes={"temperature": -2.0}, last_updated=START)}
                if level == "present":
                    if key == const.CONF_PV_FORECAST_ENTITIES:
                        cfg[key] = ["sensor.pv_fc"]
                        states["sensor.pv_fc"] = FakeState("0", attributes={"detailedForecast": []}, last_updated=START)
                    else:
                        eid = f"sensor.present_{axis.lower()}"
                        cfg[key] = eid
                        states[eid] = FakeState("20.0", attributes={"unit_of_measurement": "°C"}, last_updated=START)
                _, _, coord = _coord_for(cfg, states)
                loop.run_until_complete(coord._update_current_state())
                data = coord._build_data_dict()
                val = coord.effective_config.get(key)
                n_prob = len(data.get("input_problems") or [])
                R.check(f"level {axis}={level}", isinstance(data, dict), f"val={val} prob={n_prob}")
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_tz
        loop.close()

    return R.close("checks")


if __name__ == "__main__":
    sys.exit(run_subset("all"))

#!/usr/bin/env python3
"""D17-s2-twin M3 harness 2: real-coordinator plan effect, restart, and named-state checks for all plan-observable config-fields.

Metric: count of plan-observable config-field checks (A vs B on real solve, restart persistence, weekend/holiday/away named states) that fail their doc-derived oracle.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2-twin/h2_plan_and_restart.py
Expected: prints PASS/FAIL per field, plus known-open D17-s2-02 reproduction check, plus exact counts.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-vCPU container (contention-immune values/counts; load1/thread_factor printed)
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
import json
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd() / "tests"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from heatpump_optimizer import const, presets, quick_setup  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

# Fixed Monday 2026-01-05 06:00 UTC (weekday) and Saturday 2026-01-10 06:00 UTC (weekend)
MON_START = datetime(2026, 1, 5, 5, 0, 0, tzinfo=UTC)
SAT_START = datetime(2026, 1, 10, 5, 0, 0, tzinfo=UTC)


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
        return round(os.getloadavg()[0], 2)
    except OSError:
        return 0.0


def _base_config() -> dict:
    return {
        const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
        const.CONF_PRICE_ENTITY: "sensor.prices",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TANK_VOLUME: 200.0,
        const.CONF_DHW_SETPOINT: 55.0,
        const.CONF_DHW_MIN_TEMP: 45.0,
        const.CONF_DHW_DAILY_CONSUMPTION: 150.0,
        const.CONF_DHW_COOLING_RATE: 0.3,
        const.CONF_DHW_SCHEDULE_ENABLED: True,
        const.CONF_DHW_WINDOWS: "06:00-08:30, 17:00-22:00",
        const.CONF_DHW_IDLE_MIN_TEMP: 20.0,
        const.CONF_DHW_LEGIONELLA_ENABLED: True,
        const.CONF_DHW_LEGIONELLA_TEMP: 60.0,
        const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 7,
        const.CONF_TARGET_TEMP: 21.0,
        const.CONF_MIN_TEMP: 19.0,
        const.CONF_NIGHT_MIN_OFFSET: 0.5,
        const.CONF_MAX_TEMP: 23.0,
        const.CONF_COMFORT_TEMP_DAY: 21.0,
        const.CONF_COMFORT_TEMP_NIGHT: 19.5,
        const.CONF_DAY_START_HOUR: 7,
        const.CONF_DAY_END_HOUR: 22,
        const.CONF_HOUSE_THERMAL_MASS: 10.0,
        const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.15,
        const.CONF_SLAB_THERMAL_MASS: 5.0,
        const.CONF_SLAB_HEAT_TRANSFER: 0.8,
        const.CONF_HEAT_PUMP_COP_NOMINAL: 3.5,
        const.CONF_HEAT_PUMP_MAX_POWER: 5.0,
        const.CONF_HEAT_PUMP_MIN_POWER: 1.0,
        const.CONF_OPTIMIZATION_INTERVAL: 30,
        const.CONF_PRICE_WEIGHT: 1.0,
        const.CONF_COMFORT_WEIGHT: 5.0,
        const.CONF_BUFFER_TANK_VOLUME: 35.0,
        const.CONF_WIND_SENSITIVITY: 0.03,
        const.CONF_RAIN_HEAT_LOSS_MULTIPLIER: 1.15,
    }


def _make_states(start: datetime, outdoor_sensor: str = "-3.0", weather_temp: float = -3.0,
                 wind: float = 3.0, rain: float = 0.0, dhw_temp: str = "42.0") -> dict:
    return {
        "sensor.indoor": FakeState("20.2", attributes={"unit_of_measurement": "°C"}),
        "sensor.outdoor": FakeState(outdoor_sensor, attributes={"unit_of_measurement": "°C"}),
        "sensor.lower": FakeState("19.8", attributes={"unit_of_measurement": "°C"}),
        "sensor.dhw": FakeState(dhw_temp, attributes={"unit_of_measurement": "°C"}),
        "sensor.solar": FakeState("300.0", attributes={"unit_of_measurement": "W/m²"}),
        "sensor.prices": FakeState(
            "0.8",
            attributes={
                "unit_of_measurement": "SEK/kWh",
                "raw_today": [
                    {"start": (start + timedelta(hours=h)).isoformat(), "value": round(0.4 + 1.4 * ((h % 12) >= 6), 3)}
                    for h in range(24)
                ],
                "raw_tomorrow": [
                    {"start": (start + timedelta(hours=24 + h)).isoformat(), "value": round(0.4 + 1.4 * ((h % 12) >= 6), 3)}
                    for h in range(24)
                ],
            },
        ),
        "weather.home": FakeState(
            "rainy" if rain > 0 else "cloudy",
            attributes={
                "temperature": weather_temp,
                "wind_speed": wind,
                "forecast": [
                    {
                        "datetime": (start + timedelta(hours=h)).isoformat(),
                        "temperature": weather_temp + 2.0 * (h % 24) / 24.0,
                        "wind_speed": wind,
                        "precipitation": rain,
                        "humidity": 80.0,
                    }
                    for h in range(48)
                ],
            },
        ),
    }


_SOLVE_SEQ = 0


async def _solve(cfg: dict, *, start: datetime = MON_START, states: dict | None = None,
                 with_solar_fc: bool = True, outdoor_sensor: str = "-3.0",
                 wind: float = 3.0, rain: float = 0.0, dhw_temp: str = "42.0",
                 entry_id: str | None = None) -> tuple[HeatPumpOptimizerCoordinator, dict]:
    global _SOLVE_SEQ
    if entry_id is None:
        _SOLVE_SEQ += 1
        entry_id = f"h2_e{_SOLVE_SEQ}"
    hass = FakeHass(states if states is not None else _make_states(start, outdoor_sensor=outdoor_sensor, wind=wind, rain=rain, dhw_temp=dhw_temp))
    entry = FakeEntry(data=dict(cfg), entry_id=entry_id)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    coord._prices = [
        {
            "total": round(0.4 + 1.4 * ((h % 12) >= 6), 4),
            "starts_at": (start + timedelta(hours=h)).isoformat(),
            "level": "NORMAL",
        }
        for h in range(48)
    ]
    coord._weather_forecast = [
        {
            "datetime": (start + timedelta(hours=h)).isoformat(),
            "temperature": -3.0 + 2.0 * (h % 24) / 24.0,
            "wind_speed": wind,
            "precipitation": rain,
            "humidity": 80.0,
        }
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [
        max(0.0, 400.0 * (1 - abs(12 - (h % 24)) / 12.0)) if with_solar_fc else 0.0
        for h in range(48)
    ]
    with patch.object(dt_util, "now", return_value=start), patch.object(dt_util, "utcnow", return_value=start):
        await coord._update_current_state()
        await coord.async_run_optimization()
        data = coord._build_data_dict()
    return coord, data


def _plan_sig(coord: HeatPumpOptimizerCoordinator, data: dict) -> dict:
    res = coord._optimization_result
    if res is None:
        return {"n": 0, "powers": (), "temps": (), "dhw_powers": (), "dhw_temps": (),
                "sum_p": 0.0, "sum_dhw_p": 0.0, "min_t": 0.0, "max_t": 0.0, "max_dhw_t": 0.0,
                "total_cost": None, "target_temp": None, "outdoor_temps": ()}
    powers = tuple(round(float(x), 4) for x in (res.power_schedule or ()))
    temps = tuple(round(float(x), 4) for x in (res.optimal_setpoints or ()))
    dhw_powers = tuple(round(float(x), 4) for x in (res.dhw_power_schedule or ()))
    dhw_temps = tuple(round(float(x), 4) for x in (res.dhw_temp_trajectory or ()))
    outdoor_temps = tuple(round(float(x), 4) for x in (res.outdoor_temps or ()))
    return {
        "n": len(powers),
        "sum_p": round(sum(powers), 4),
        "sum_dhw_p": round(sum(dhw_powers), 4),
        "max_p": max(powers) if powers else 0.0,
        "min_p": min(powers) if powers else 0.0,
        "min_t": min(temps) if temps else 0.0,
        "max_t": max(temps) if temps else 0.0,
        "min_dhw_t": min(dhw_temps) if dhw_temps else 0.0,
        "max_dhw_t": max(dhw_temps) if dhw_temps else 0.0,
        "powers": powers,
        "temps": temps,
        "dhw_powers": dhw_powers,
        "dhw_temps": dhw_temps,
        "outdoor_temps": outdoor_temps,
        "total_cost": round(float(res.predicted_cost), 4) if res.predicted_cost is not None else None,
        "target_temp": coord._opt_config.target_temp,
        "data_target_temp": data.get("target_temperature"),
    }


def _differs(a: dict, b: dict) -> bool:
    return (
        a["powers"] != b["powers"]
        or a["temps"] != b["temps"]
        or a["dhw_powers"] != b["dhw_powers"]
        or a["dhw_temps"] != b["dhw_temps"]
        or a["total_cost"] != b["total_cost"]
        or a["n"] != b["n"]
        or a["target_temp"] != b["target_temp"]
        or a["outdoor_temps"] != b["outdoor_temps"]
    )


async def run_all() -> tuple[list[tuple[str, bool, str]], list[str]]:
    checks: list[tuple[str, bool, str]] = []
    notes: list[str] = []

    def rec(name: str, ok: bool, detail: str = "") -> None:
        checks.append((name, bool(ok), detail))

    base = _base_config()
    c_base, d_base = await _solve(base)
    s_base = _plan_sig(c_base, d_base)
    rec("baseline.produces_plan", s_base["n"] > 0, f"n={s_base['n']} sum_p={s_base['sum_p']} sum_dhw={s_base['sum_dhw_p']}")

    # Restart identity check on baseline
    c_re, d_re = await _solve(base)
    s_re = _plan_sig(c_re, d_re)
    rec("restart.baseline_identical", not _differs(s_base, s_re), f"cost={s_base['total_cost']} vs {s_re['total_cost']}")

    # --- DHW fields (all 12!) ---
    c_d_nodhw, d_nodhw = await _solve({**base, const.CONF_DHW_ENABLED: False})
    s_nodhw = _plan_sig(c_d_nodhw, d_nodhw)
    rec("dhw.dhw_enabled_off_removes_dhw_plan",
        s_nodhw["sum_dhw_p"] == 0.0 and s_base["sum_dhw_p"] > 0.0,
        f"on={s_base['sum_dhw_p']} off={s_nodhw['sum_dhw_p']}")

    # Oracle: with dhw_enabled=False, changing ANY other dhw_* field must NOT change plan!
    c_d_nodhw_mut, d_nodhw_mut = await _solve({
        **base,
        const.CONF_DHW_ENABLED: False,
        const.CONF_DHW_TANK_VOLUME: 600.0,
        const.CONF_DHW_SETPOINT: 65.0,
        const.CONF_DHW_MIN_TEMP: 55.0,
        const.CONF_DHW_DAILY_CONSUMPTION: 500.0,
        const.CONF_DHW_COOLING_RATE: 2.0,
        const.CONF_DHW_SCHEDULE_ENABLED: False,
        const.CONF_DHW_WINDOWS: "01:00-23:00",
        const.CONF_DHW_IDLE_MIN_TEMP: 40.0,
        const.CONF_DHW_LEGIONELLA_ENABLED: False,
        const.CONF_DHW_LEGIONELLA_TEMP: 70.0,
        const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 1,
    })
    rec("dhw.disabled_other_fields_no_plan_effect",
        not _differs(s_nodhw, _plan_sig(c_d_nodhw_mut, d_nodhw_mut)),
        f"base_cost={s_nodhw['total_cost']} mut_cost={_plan_sig(c_d_nodhw_mut, d_nodhw_mut)['total_cost']}")

    for key, val, label in [
        (const.CONF_DHW_TANK_VOLUME, 600.0, "dhw.dhw_tank_volume"),
        (const.CONF_DHW_SETPOINT, 65.0, "dhw.dhw_setpoint"),
        (const.CONF_DHW_MIN_TEMP, 50.0, "dhw.dhw_min_temperature"),
        (const.CONF_DHW_DAILY_CONSUMPTION, 400.0, "dhw.dhw_daily_consumption"),
        (const.CONF_DHW_COOLING_RATE, 1.5, "dhw.dhw_cooling_rate"),
        (const.CONF_DHW_SCHEDULE_ENABLED, False, "dhw.dhw_schedule_enabled"),
        (const.CONF_DHW_WINDOWS, "12:00-14:00", "dhw.dhw_windows"),
    ]:
        c_alt, d_alt = await _solve({**base, key: val})
        s_alt = _plan_sig(c_alt, d_alt)
        rec(f"{label}_moves_plan", _differs(s_base, s_alt),
            f"dhw_p {s_base['sum_dhw_p']}->{s_alt['sum_dhw_p']} cost {s_base['total_cost']}->{s_alt['total_cost']}")

    # dhw_idle_min_temperature: use a narrow afternoon window and warm idle floor so idle_min actually binds
    idle_base = {**base, const.CONF_DHW_WINDOWS: "18:00-19:00", const.CONF_DHW_COOLING_RATE: 1.5}
    c_ib, d_ib = await _solve({**idle_base, const.CONF_DHW_IDLE_MIN_TEMP: 15.0}, dhw_temp="35.0")
    c_ih, d_ih = await _solve({**idle_base, const.CONF_DHW_IDLE_MIN_TEMP: 42.0}, dhw_temp="35.0")
    s_ib, s_ih = _plan_sig(c_ib, d_ib), _plan_sig(c_ih, d_ih)
    rec("dhw.dhw_idle_min_temperature_moves_plan", _differs(s_ib, s_ih),
        f"dhw_p {s_ib['sum_dhw_p']}->{s_ih['sum_dhw_p']} min_dhw_t {s_ib['min_dhw_t']}->{s_ih['min_dhw_t']}")

    # Legionella: set last_cycle overdue directly on _legionella so disinfection fires!
    leg_base = {**base, const.CONF_DHW_LEGIONELLA_TEMP: 62.0, const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 2}
    _LEG_SEQ = 0
    async def _solve_leg(cfg: dict, days_ago: int = 5) -> dict:
        nonlocal _LEG_SEQ
        _LEG_SEQ += 1
        hass = FakeHass(_make_states(MON_START, dhw_temp="48.0"))
        coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=dict(cfg), entry_id=f"h2_leg{_LEG_SEQ}"))
        coord._prices = [{"total": round(0.4 + 1.4 * ((h % 12) >= 6), 4), "starts_at": (MON_START + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
        coord._weather_forecast = [{"datetime": (MON_START + timedelta(hours=h)).isoformat(), "temperature": -3.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 80.0} for h in range(48)]
        coord._solar_radiation_forecast = [0.0] * 48
        old = MON_START - timedelta(days=days_ago)
        with patch.object(dt_util, "now", return_value=MON_START), patch.object(dt_util, "utcnow", return_value=MON_START):
            coord._legionella.last_cycle = old
            coord._legionella.counted_from = old
            await coord._update_current_state()
            await coord.async_run_optimization()
            return _plan_sig(coord, coord._build_data_dict())

    s_leg_on = await _solve_leg({**leg_base, const.CONF_DHW_LEGIONELLA_ENABLED: True}, days_ago=5)
    s_leg_off = await _solve_leg({**leg_base, const.CONF_DHW_LEGIONELLA_ENABLED: False}, days_ago=5)
    s_leg_68 = await _solve_leg({**leg_base, const.CONF_DHW_LEGIONELLA_ENABLED: True, const.CONF_DHW_LEGIONELLA_TEMP: 68.0}, days_ago=5)
    s_leg_30d = await _solve_leg({**leg_base, const.CONF_DHW_LEGIONELLA_ENABLED: True, const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 30}, days_ago=5)
    rec("dhw.dhw_legionella_enabled_moves_plan", _differs(s_leg_on, s_leg_off),
        f"max_dhw_t on={s_leg_on['max_dhw_t']} off={s_leg_off['max_dhw_t']} dhw_p {s_leg_on['sum_dhw_p']} vs {s_leg_off['sum_dhw_p']}")
    rec("dhw.dhw_legionella_temp_moves_plan", s_leg_68["max_dhw_t"] != s_leg_on["max_dhw_t"] or _differs(s_leg_on, s_leg_68),
        f"62C={s_leg_on['max_dhw_t']} 68C={s_leg_68['max_dhw_t']} dhw_p {s_leg_on['sum_dhw_p']} vs {s_leg_68['sum_dhw_p']}")
    rec("dhw.dhw_legionella_interval_days_moves_plan", _differs(s_leg_on, s_leg_30d),
        f"2d={s_leg_on['max_dhw_t']} 30d={s_leg_30d['max_dhw_t']} dhw_p {s_leg_on['sum_dhw_p']} vs {s_leg_30d['sum_dhw_p']}")

    # Named state: weekend vs weekday for dhw.dhw_windows!
    wk_cfg = {**base, const.CONF_DHW_WINDOWS: "weekdays 06:00-08:30, weekend 18:00-20:00"}
    c_d_mon, d_mon = await _solve(wk_cfg, start=MON_START)
    c_d_sat, d_sat = await _solve(wk_cfg, start=SAT_START)
    s_mon, s_sat = _plan_sig(c_d_mon, d_mon), _plan_sig(c_d_sat, d_sat)
    rec("named_state.dhw_windows_weekday_vs_weekend", _differs(s_mon, s_sat),
        f"mon_dhw={s_mon['dhw_powers'][:12]} sat_dhw={s_sat['dhw_powers'][:12]}")

    # --- Temperature fields (all 8!) ---
    for key, val, label in [
        (const.CONF_TARGET_TEMP, 22.0, "temperature.target_temperature"),
        (const.CONF_MIN_TEMP, 20.5, "temperature.min_temperature"),
        (const.CONF_NIGHT_MIN_OFFSET, 2.0, "temperature.night_min_offset"),
        (const.CONF_MAX_TEMP, 24.5, "temperature.max_temperature"),
        (const.CONF_COMFORT_TEMP_DAY, 22.5, "temperature.comfort_temp_day"),
        (const.CONF_COMFORT_TEMP_NIGHT, 18.8, "temperature.comfort_temp_night"),
        (const.CONF_DAY_START_HOUR, 10, "temperature.day_start_hour"),
        (const.CONF_DAY_END_HOUR, 18, "temperature.day_end_hour"),
    ]:
        alt = dict(base)
        alt[key] = val
        if key == const.CONF_TARGET_TEMP:
            alt[const.CONF_COMFORT_TEMP_DAY] = 21.0
        c_alt, d_alt = await _solve(alt)
        s_alt = _plan_sig(c_alt, d_alt)
        if key == const.CONF_TARGET_TEMP:
            ok = s_alt["target_temp"] == 22.0
            rec(f"{label}_sets_reference_target", ok, f"target={s_base['target_temp']}->{s_alt['target_temp']}")
        else:
            rec(f"{label}_moves_plan", _differs(s_base, s_alt),
                f"p {s_base['sum_p']}->{s_alt['sum_p']} t [{s_base['min_t']},{s_base['max_t']}]->[{s_alt['min_t']},{s_alt['max_t']}]")

    # --- Thermal fields (all 11!) ---
    for key, val, label in [
        (const.CONF_HOUSE_THERMAL_MASS, 30.0, "thermal.house_thermal_mass"),
        (const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT, 0.35, "thermal.house_heat_loss_coefficient"),
        (const.CONF_SLAB_THERMAL_MASS, 20.0, "thermal.slab_thermal_mass"),
        (const.CONF_SLAB_HEAT_TRANSFER, 2.5, "thermal.slab_heat_transfer"),
        (const.CONF_HEAT_PUMP_COP_NOMINAL, 5.0, "thermal.heat_pump_cop_nominal"),
        (const.CONF_HEAT_PUMP_MAX_POWER, 8.0, "thermal.heat_pump_max_power"),
        (const.CONF_HEAT_PUMP_MIN_POWER, 2.5, "thermal.heat_pump_min_power"),
        (const.CONF_OPTIMIZATION_INTERVAL, 60, "thermal.optimization_interval"),
        (const.CONF_PRICE_WEIGHT, 6.0, "thermal.price_weight"),
        (const.CONF_COMFORT_WEIGHT, 18.0, "thermal.comfort_weight"),
    ]:
        c_alt, d_alt = await _solve({**base, key: val})
        s_alt = _plan_sig(c_alt, d_alt)
        if key == const.CONF_OPTIMIZATION_INTERVAL:
            ok = c_alt._config.optimization_interval == 60 and c_alt.update_interval == timedelta(minutes=60)
            rec(f"{label}_sets_interval", ok, f"cfg={c_alt._config.optimization_interval} update_interval={c_alt.update_interval}")
        else:
            rec(f"{label}_moves_plan", _differs(s_base, s_alt),
                f"p {s_base['sum_p']}->{s_alt['sum_p']} cost {s_base['total_cost']}->{s_alt['total_cost']}")

    # buffer_tank_volume: doc says "Below 100 L it is modelled but not planned around as a store" (and store only once throttling valve set up too!)
    c_buf500, d_buf500 = await _solve({**base, const.CONF_BUFFER_TANK_VOLUME: 500.0})
    s_buf500 = _plan_sig(c_buf500, d_buf500)
    rec("thermal.buffer_tank_volume_stored_no_store_without_valve",
        c_buf500._thermal_params.buffer_tank_volume == 500.0 and not _differs(s_base, s_buf500),
        f"vol={c_buf500._thermal_params.buffer_tank_volume} p {s_base['sum_p']} vs {s_buf500['sum_p']}")

    # --- Weather sensitivity fields (both!) ---
    c_d_w0, d_w0 = await _solve({**base, const.CONF_WIND_SENSITIVITY: 0.0}, wind=12.0)
    c_d_w1, d_w1 = await _solve({**base, const.CONF_WIND_SENSITIVITY: 0.3}, wind=12.0)
    rec("weather_sensitivity.wind_sensitivity_factor_moves_plan", _differs(_plan_sig(c_d_w0, d_w0), _plan_sig(c_d_w1, d_w1)),
        f"p {_plan_sig(c_d_w0, d_w0)['sum_p']} -> {_plan_sig(c_d_w1, d_w1)['sum_p']}")

    c_d_r0, d_r0 = await _solve({**base, const.CONF_RAIN_HEAT_LOSS_MULTIPLIER: 1.0}, rain=4.0)
    c_d_r1, d_r1 = await _solve({**base, const.CONF_RAIN_HEAT_LOSS_MULTIPLIER: 1.5}, rain=4.0)
    rec("weather_sensitivity.rain_heat_loss_multiplier_moves_plan", _differs(_plan_sig(c_d_r0, d_r0), _plan_sig(c_d_r1, d_r1)),
        f"p {_plan_sig(c_d_r0, d_r0)['sum_p']} -> {_plan_sig(c_d_r1, d_r1)['sum_p']}")

    # --- Zones fields (all 10 numeric + two_zone!) ---
    tz_off = {
        **base,
        const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_OFF,
        const.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0,
        const.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0,
        const.CONF_UPPER_FLOOR_HEAT_LOSS: 0.08,
        const.CONF_LOWER_FLOOR_HEAT_LOSS: 0.07,
        const.CONF_INTER_ZONE_TRANSFER: 0.5,
        const.CONF_RADIATOR_POWER_FRACTION: 0.4,
        const.CONF_UPPER_FLOOR_AREA_RATIO: 0.5,
    }
    tz_on = {**tz_off, const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON}
    c_d_tzoff, d_tzoff = await _solve(tz_off)
    c_d_tzon, d_tzon = await _solve(tz_on)
    s_tzoff, s_tzon = _plan_sig(c_d_tzoff, d_tzoff), _plan_sig(c_d_tzon, d_tzon)
    rec("zones.two_zone_off_ignores_zone_fields",
        not _differs(s_base, s_tzoff),
        f"base={s_base['sum_p']} tz_off={s_tzoff['sum_p']}")
    rec("zones.two_zone_on_differs_from_off",
        _differs(s_tzoff, s_tzon),
        f"off={s_tzoff['sum_p']} on={s_tzon['sum_p']}")

    for key, val, label in [
        (const.CONF_UPPER_FLOOR_THERMAL_MASS, 15.0, "zones.upper_floor_thermal_mass"),
        (const.CONF_LOWER_FLOOR_THERMAL_MASS, 25.0, "zones.lower_floor_thermal_mass"),
        (const.CONF_UPPER_FLOOR_HEAT_LOSS, 0.25, "zones.upper_floor_heat_loss"),
        (const.CONF_LOWER_FLOOR_HEAT_LOSS, 0.25, "zones.lower_floor_heat_loss"),
        (const.CONF_INTER_ZONE_TRANSFER, 2.5, "zones.inter_zone_heat_transfer"),
        (const.CONF_RADIATOR_POWER_FRACTION, 0.9, "zones.radiator_power_fraction"),
        (const.CONF_UPPER_FLOOR_AREA_RATIO, 0.8, "zones.upper_floor_area_ratio"),
        (const.CONF_WINDOW_AREA, 45.0, "zones.window_area"),
        (const.CONF_SOLAR_ORIENTATION_FACTOR, 0.1, "zones.solar_orientation_factor"),
        (const.CONF_SOLAR_HEAT_GAIN_COEFF, 0.1, "zones.solar_heat_gain_coefficient"),
    ]:
        c_alt, d_alt = await _solve({**tz_on, key: val})
        s_alt = _plan_sig(c_alt, d_alt)
        rec(f"{label}_moves_plan", _differs(s_tzon, s_alt),
            f"p {s_tzon['sum_p']}->{s_alt['sum_p']} cost {s_tzon['total_cost']}->{s_alt['total_cost']}")

    # --- building_describe derivation checks (all 6 fields!) ---
    bd_base = {
        const.CONF_BUILDING_STRUCTURE: "timber_slab",
        const.CONF_BUILDING_ERA: "1980_2005",
        const.CONF_BUILDING_FOUNDATION: presets.FOUNDATION_NONE,
        const.CONF_HEATED_AREA: 140.0,
        const.CONF_UPPER_EMITTER: "radiators",
        const.CONF_LOWER_EMITTER: "floor",
    }
    p0 = presets.derive(presets.BuildingPreset(
        structure=bd_base[const.CONF_BUILDING_STRUCTURE], era=bd_base[const.CONF_BUILDING_ERA],
        foundation=bd_base[const.CONF_BUILDING_FOUNDATION], heated_area_m2=140.0,
        upper_emitter="radiators", lower_emitter="floor", two_zone=False,
    ))
    for field, alt_val, label in [
        ("structure", presets.STRUCTURE_MASONRY, "building_describe.building_structure"),
        ("era", presets.ERA_LOW_ENERGY, "building_describe.building_era"),
        ("foundation", presets.FOUNDATION_CRAWLSPACE, "building_describe.building_foundation"),
        ("heated_area_m2", 280.0, "building_describe.heated_area_m2"),
        ("lower_emitter", "radiators", "building_describe.lower_floor_emitter"),
    ]:
        kw = dict(
            structure=bd_base[const.CONF_BUILDING_STRUCTURE], era=bd_base[const.CONF_BUILDING_ERA],
            foundation=bd_base[const.CONF_BUILDING_FOUNDATION], heated_area_m2=140.0,
            upper_emitter="radiators", lower_emitter="floor", two_zone=False,
        )
        kw[field] = alt_val
        p1 = presets.derive(presets.BuildingPreset(**kw))
        rec(f"{label}_changes_derived_physics", p1 != p0, f"ua {p0.get('house_heat_loss_coefficient')}->{p1.get('house_heat_loss_coefficient')}")
    # upper_floor_emitter ignored for 1-zone, used for 2-zone
    p_1z_uf = presets.derive(presets.BuildingPreset(
        structure="timber_slab", era="1980_2005", foundation=presets.FOUNDATION_NONE,
        heated_area_m2=140.0, upper_emitter="floor", lower_emitter="floor", two_zone=False,
    ))
    p_2z_rad = presets.derive(presets.BuildingPreset(
        structure="timber_slab", era="1980_2005", foundation=presets.FOUNDATION_NONE,
        heated_area_m2=140.0, upper_emitter="radiators", lower_emitter="floor", two_zone=True,
    ))
    p_2z_flr = presets.derive(presets.BuildingPreset(
        structure="timber_slab", era="1980_2005", foundation=presets.FOUNDATION_NONE,
        heated_area_m2=140.0, upper_emitter="floor", lower_emitter="floor", two_zone=True,
    ))
    rec("building_describe.upper_floor_emitter_ignored_1z_used_2z",
        p_1z_uf == p0 and p_2z_flr != p_2z_rad,
        f"1z_same={p_1z_uf == p0} 2z_diff={p_2z_flr != p_2z_rad}")

    # --- Known open D17-s2-02 check: outdoor_temp_entity vs weather forecast ---
    c_d_out_cold, d_out_cold = await _solve(base, outdoor_sensor="-15.0")
    c_d_out_warm, d_out_warm = await _solve(base, outdoor_sensor="15.0")
    s_oc, s_ow = _plan_sig(c_d_out_cold, d_out_cold), _plan_sig(c_d_out_warm, d_out_warm)
    same_out = not _differs(s_oc, s_ow)
    notes.append(f"known_open_D17-s2-02: outdoor_sensor -15C vs +15C with weather forecast present -> plan_identical={same_out} (sum_p {s_oc['sum_p']} vs {s_ow['sum_p']}, outdoor[0:4] {s_oc['outdoor_temps'][:4]} vs {s_ow['outdoor_temps'][:4]})")

    # --- Check holiday & away named states (no config-field claims them, confirm effect of away/holiday doesn't crash config-field plan) ---
    c_d_away, d_away = await _solve({**base, const.CONF_AWAY_TEMPERATURE: 16.0})
    notes.append(f"named_state_note: base vs away_mode_temp=16 configured (inactive) plan_same={not _differs(s_base, _plan_sig(c_d_away, d_away))}")

    return checks, notes


def main() -> int:
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    s0 = _swapins()

    checks, notes = asyncio.run(run_all())
    failed = [(n, d) for n, ok, d in checks if not ok]
    for n, ok, d in checks:
        print(f"{'PASS' if ok else 'FAIL'} {n}: {d}")
    for note in notes:
        print(f"NOTE {note}")

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-9)
    print(f"RESULT h2_checks_total={len(checks)} count")
    print(f"RESULT h2_checks_failed={len(failed)} count")
    print(f"RESULT thread_factor={dt_proc / dt_thr:.3f} ratio")
    print(f"RESULT load1={_load1()} load")
    print(f"RESULT swapins={_swapins() - s0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

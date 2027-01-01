#!/usr/bin/env python3
"""D17-s1-twin continuation harness (h10): end-to-end verification of the 5
building wood/external-heat options:
  - building.external_heat_detection_enabled
  - building.external_heat_min_rise
  - building.external_heat_decay_minutes
  - building.wood_furnace_efficiency
  - building.wood_lighting_lead_minutes

Metric: counts of options whose documented observable moves as promised in
strings.json on a coordinator driven through multi-cycle observation, solving,
and payload generation.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/h10_wood_and_external_heat.py
Expected: every option moves its documented observable; any mismatch is printed.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64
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
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

for _p in (".", "tests"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import harness
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const, external_heat, wood_fuel
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util

T0 = datetime(2026, 1, 12, 10, 0, tzinfo=timezone.utc)


def _base_wood_cfg(**extra) -> dict:
    return {
        const.CONF_PRICE_SOURCE: "entity",
        const.CONF_PRICE_ENTITY: "sensor.price",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_POWER_ENTITY: "sensor.hp_power",
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TANK_VOLUME: 200.0,
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
        const.CONF_DHW_SETPOINT: 55.0,
        const.CONF_DHW_MIN_TEMP: 45.0,
        const.CONF_BUFFER_TANK_VOLUME: 500.0,
        const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer",
        const.CONF_WOOD_FURNACE_ENABLED: True,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
        const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bot",
        const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.valve_out",
        const.CONF_WOOD_TYPE: "birch",
        const.CONF_WOOD_PACKING: "packed",
        const.CONF_WOOD_PRICE_SEK_M3: 900.0,
        const.CONF_WOOD_FURNACE_EFFICIENCY: 75.0,
        const.CONF_WOOD_LIGHTING_LEAD_MINUTES: 60.0,
        const.CONF_EXTERNAL_HEAT_ENABLED: True,
        const.CONF_EXTERNAL_HEAT_MIN_RISE: 1.5,
        const.CONF_EXTERNAL_HEAT_DECAY_MINUTES: 90.0,
        "target_temperature": 21.0,
        "min_temperature": 18.0,
        "max_temperature": 24.0,
        const.CONF_HEAT_PUMP_MAX_POWER: 5.0,
        const.CONF_HEAT_PUMP_MIN_POWER: 1.0,
        **extra,
    }


def _make_setup(cfg: dict, entry_id: str, *, dhw_c: float = 40.0, hp_power: float = 0.05,
                price_curve: list[float] | None = None):
    now = T0
    prices = price_curve or [0.4 if h < 4 else 3.5 for h in range(24)]
    raw_today = [
        {"start": (now + timedelta(hours=h)).isoformat(), "end": (now + timedelta(hours=h + 1)).isoformat(), "value": prices[h % len(prices)]}
        for h in range(24)
    ]
    states = {
        "sensor.price": FakeState(str(prices[0]), attributes={"raw_today": raw_today, "raw_tomorrow": raw_today, "currency": "SEK"}, last_updated=now),
        "weather.home": FakeState("cloudy", attributes={"temperature": -5.0, "humidity": 80.0}, last_updated=now),
        "sensor.indoor": FakeState("20.0", attributes={"unit_of_measurement": "°C"}, last_updated=now),
        "sensor.outdoor": FakeState("-5.0", attributes={"unit_of_measurement": "°C"}, last_updated=now),
        "sensor.hp_power": FakeState(str(hp_power), attributes={"unit_of_measurement": "kW"}, last_updated=now),
        "sensor.dhw": FakeState(str(dhw_c), attributes={"unit_of_measurement": "°C"}, last_updated=now),
        "sensor.buffer": FakeState("40.0", attributes={"unit_of_measurement": "°C"}, last_updated=now),
        "sensor.wood_top": FakeState("70.0", attributes={"unit_of_measurement": "°C"}, last_updated=now),
        "sensor.wood_bot": FakeState("55.0", attributes={"unit_of_measurement": "°C"}, last_updated=now),
        "sensor.valve_out": FakeState("42.0", attributes={"unit_of_measurement": "°C"}, last_updated=now),
    }
    hass = FakeHass(states)
    hass.config.language = "en"
    hass.config.currency = "SEK"
    hass.config.latitude = 59.33
    hass.config.longitude = 18.07
    entry = FakeEntry(data=dict(cfg), entry_id=entry_id)
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._prices = [
        {"total": prices[h % len(prices)], "starts_at": (now + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = [
        {"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0}
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [0.0] * 48
    return hass, entry, coord


async def _step(hass: FakeHass, coord: HeatPumpOptimizerCoordinator, now: datetime, dhw_c: float, buf_c: float = 40.0, hp_power: float = 0.05):
    hass.states.set("sensor.dhw", FakeState(str(dhw_c), attributes={"unit_of_measurement": "°C"}, last_updated=now))
    hass.states.set("sensor.buffer", FakeState(str(buf_c), attributes={"unit_of_measurement": "°C"}, last_updated=now))
    hass.states.set("sensor.hp_power", FakeState(str(hp_power), attributes={"unit_of_measurement": "kW"}, last_updated=now))
    hass.states.set("sensor.indoor", FakeState("20.0", attributes={"unit_of_measurement": "°C"}, last_updated=now))
    hass.states.set("sensor.outdoor", FakeState("-5.0", attributes={"unit_of_measurement": "°C"}, last_updated=now))
    hass.states.set("sensor.wood_top", FakeState("70.0", attributes={"unit_of_measurement": "°C"}, last_updated=now))
    hass.states.set("sensor.wood_bot", FakeState("55.0", attributes={"unit_of_measurement": "°C"}, last_updated=now))
    hass.states.set("sensor.valve_out", FakeState("42.0", attributes={"unit_of_measurement": "°C"}, last_updated=now))
    with mock.patch.object(dt_util, "now", return_value=now), mock.patch.object(dt_util, "utcnow", return_value=now):
        await coord._update_current_state()


async def _run() -> tuple[dict[str, bool], dict[str, str]]:
    res: dict[str, bool] = {}
    obs: dict[str, str] = {}

    # 1. external_heat_detection_enabled (off vs on with pump idle and DHW rising 2.0 C per 30 min = 4.0 C/h)
    async def _drive_rise(enabled: bool, min_rise: float, decay_min: float, eid: str, *, also_decay: bool = False):
        cfg = _base_wood_cfg(**{
            const.CONF_EXTERNAL_HEAT_ENABLED: enabled,
            const.CONF_EXTERNAL_HEAT_MIN_RISE: min_rise,
            const.CONF_EXTERNAL_HEAT_DECAY_MINUTES: decay_min,
        })
        hass, _, coord = _make_setup(cfg, eid)
        await _step(hass, coord, T0, 40.0)
        await _step(hass, coord, T0 + timedelta(minutes=30), 42.0)  # +4.0 C/h
        await _step(hass, coord, T0 + timedelta(minutes=60), 44.0)  # +4.0 C/h
        await _step(hass, coord, T0 + timedelta(minutes=90), 46.0)  # +4.0 C/h (confirmed)
        active = bool(coord._external_heat.state.active)
        suppressing = bool(external_heat.blocking(coord._external_heat, False))
        with mock.patch.object(dt_util, "now", return_value=T0 + timedelta(minutes=90)), mock.patch.object(dt_util, "utcnow", return_value=T0 + timedelta(minutes=90)):
            await coord._pipeline.run_solve()
            dhw_sum = sum(coord._pipeline.hub.result.dhw_power_schedule[:4]) if coord._pipeline.hub.result else None
        fade_at_120 = None
        if also_decay:
            # Release: 2 flat samples then check fading confidence 45 min after release
            await _step(hass, coord, T0 + timedelta(minutes=120), 46.0)
            await _step(hass, coord, T0 + timedelta(minutes=150), 46.0)
            await _step(hass, coord, T0 + timedelta(minutes=195), 46.0)
            fade_at_120 = (bool(coord._external_heat.state.active), bool(coord._external_heat.state.fading), round(coord._external_heat.state.confidence, 4))
        return active, suppressing, dhw_sum, fade_at_120

    act_off, sup_off, dhw_off, _ = await _drive_rise(False, 1.5, 90.0, "eh_off")
    act_on, sup_on, dhw_on, _ = await _drive_rise(True, 1.5, 90.0, "eh_on")
    res["building.external_heat_detection_enabled"] = (not act_off and not sup_off and act_on and sup_on)
    obs["ext_enabled"] = f"off=({act_off},{sup_off},dhw={dhw_off}) on=({act_on},{sup_on},dhw={dhw_on})"

    # 2. external_heat_min_rise (4.0 C/h rise: triggers at 1.5, does NOT trigger at 6.0)
    act_lo, sup_lo, _, _ = await _drive_rise(True, 1.5, 90.0, "eh_mr_lo")
    act_hi, sup_hi, _, _ = await _drive_rise(True, 6.0, 90.0, "eh_mr_hi")
    res["building.external_heat_min_rise"] = act_lo and sup_lo and not act_hi and not sup_hi
    obs["ext_min_rise"] = f"mr1.5=({act_lo},{sup_lo}) mr6.0=({act_hi},{sup_hi})"

    # 3. external_heat_decay_minutes (after release at t=120, check at t=165: decay=15m expired, decay=180m still active/higher confidence)
    _, _, _, fade_15 = await _drive_rise(True, 1.5, 15.0, "eh_dec_15", also_decay=True)
    _, _, _, fade_180 = await _drive_rise(True, 1.5, 180.0, "eh_dec_180", also_decay=True)
    res["building.external_heat_decay_minutes"] = fade_180[2] > fade_15[2]
    obs["ext_decay"] = f"d15={fade_15} d180={fade_180}"

    # 4. wood_furnace_efficiency & 5. wood_lighting_lead_minutes (end-to-end via coordinator wood_fuel_from_parts)
    async def _wood_view(eff: float, lead_min: float, eid: str):
        cfg = _base_wood_cfg(**{
            const.CONF_WOOD_FURNACE_EFFICIENCY: eff,
            const.CONF_WOOD_LIGHTING_LEAD_MINUTES: lead_min,
        })
        hass, _, coord = _make_setup(cfg, eid, price_curve=[0.4, 0.4, 0.4, 0.4, 4.0, 4.0, 4.0, 4.0])
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            await coord._update_current_state()
            await coord._pipeline.run_solve()
            ctx = getattr(coord, "_ctx", coord)
            wf = wood_fuel.wood_fuel_from_parts(
                ctx._config, external_heat=coord._external_heat, opt_config=ctx._opt_config,
                thermal_params=ctx._thermal_params, current_state=ctx._current_state,
                result=coord._pipeline.hub.result, local_tz=dt_util.DEFAULT_TIME_ZONE,
            )
        return wf

    wf_e50 = await _wood_view(50.0, 60.0, "wf_e50")
    wf_e90 = await _wood_view(90.0, 60.0, "wf_e90")
    wf_l30 = await _wood_view(75.0, 30.0, "wf_l30")
    wf_l120 = await _wood_view(75.0, 120.0, "wf_l120")

    res["building.wood_furnace_efficiency"] = (
        wf_e50.get("sek_per_kwh") is not None and wf_e90.get("sek_per_kwh") is not None
        and wf_e90["sek_per_kwh"] < wf_e50["sek_per_kwh"]
        and wf_e50.get("efficiency") == 50.0 and wf_e90.get("efficiency") == 90.0
    )
    res["building.wood_lighting_lead_minutes"] = (
        wf_l30.get("lighting_start") is not None and wf_l120.get("lighting_start") is not None
        and wf_l120["lighting_start"] < wf_l30["lighting_start"]
    )
    obs["wood_eff"] = f"e50={wf_e50.get('sek_per_kwh')} e90={wf_e90.get('sek_per_kwh')}"
    obs["wood_lead"] = f"l30={wf_l30.get('lighting_start')}..{wf_l30.get('lighting_end')} l120={wf_l120.get('lighting_start')}..{wf_l120.get('lighting_end')} win={wf_l30.get('cheaper_windows')}"
    return res, obs


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    res, obs = asyncio.run(_run())
    for k, v in sorted(obs.items()):
        print(f"INFO {k}: {v}")
    for k, v in sorted(res.items()):
        print(f"RESULT {k}={1 if v else 0} count")
    passed = sum(1 for v in res.values() if v)
    failed = [k for k, v in sorted(res.items()) if not v]
    print(f"RESULT h10_total={len(res)} count")
    print(f"RESULT h10_passed={passed} count")
    print(f"RESULT h10_failed={len(failed)} count")
    if failed:
        print(f"INFO failed={failed}")
    cpu = time.process_time() - t0
    thr = max(time.thread_time() - th0, 1e-9)
    print(f"RESULT thread_factor={cpu / thr:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

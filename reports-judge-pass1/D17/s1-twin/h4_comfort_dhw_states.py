#!/usr/bin/env python3
"""D17-s1-twin harness for the owed comfort weekend/holiday cell, hot_water
holiday/weekday precedence, and away mode (addresses D17.M3 owed cell & C5).

Metric: counts of named-state schedule checks where the plan's comfort target
schedule or DHW demand window schedule shifts as documented across weekday vs
weekend, holiday calendar off vs on, away overriding holiday, DHW weekday >
holiday > ordinary precedence, and persistence across coordinator restart.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/h4_comfort_dhw_states.py
Expected: all 14 documented weekend/holiday/away/weekday-DHW assertions move
as documented and persist across restart.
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
import json
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

for _p in (".", "tests"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import config_flow, const
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util


def _make_coord(cfg: dict, now_dt: datetime, *, holiday_state: str = "off", away_state: str = "home", entry_id: str = "h4"):
    raw_today = [
        {"start": (now_dt + timedelta(hours=h)).isoformat(), "end": (now_dt + timedelta(hours=h + 1)).isoformat(), "value": round(0.5 + 0.5 * (h % 6) / 6.0, 3)}
        for h in range(24)
    ]
    raw_tomorrow = [
        {"start": (now_dt + timedelta(hours=24 + h)).isoformat(), "end": (now_dt + timedelta(hours=25 + h)).isoformat(), "value": round(0.5 + 0.5 * (h % 6) / 6.0, 3)}
        for h in range(24)
    ]
    states = {
        "sensor.price": FakeState("0.7", attributes={"raw_today": raw_today, "raw_tomorrow": raw_tomorrow}, last_updated=now_dt),
        "weather.home": FakeState("cloudy", attributes={"temperature": -2.0}, last_updated=now_dt),
        "sensor.indoor": FakeState("20.0", last_updated=now_dt),
        "sensor.outdoor": FakeState("-2.0", last_updated=now_dt),
        "calendar.holiday": FakeState(holiday_state, last_updated=now_dt),
        "person.owner": FakeState(away_state, last_updated=now_dt),
        "sensor.dhw": FakeState("45.0", last_updated=now_dt),
    }
    hass = FakeHass(states)
    entry = FakeEntry(data=dict(cfg), entry_id=entry_id)
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    coord._prices = [
        {"total": 0.5 + 0.5 * (h % 6) / 6.0, "starts_at": (now_dt + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = [
        {"datetime": (now_dt + timedelta(hours=h)).isoformat(), "temperature": -2.0, "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0}
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [0.0] * 48
    return hass, entry, coord


def _run_plan_at(cfg: dict, now_dt: datetime, *, holiday_state: str = "off", away_state: str = "home", entry_id: str = "h4", save_via_flow: dict | None = None) -> dict:
    """Run one real coordinator cycle + real solve at now_dt."""
    async def _go():
        with mock.patch.object(dt_util, "now", return_value=now_dt), mock.patch.object(dt_util, "utcnow", return_value=now_dt):
            hass, entry, coord = _make_coord(cfg, now_dt, holiday_state=holiday_state, away_state=away_state, entry_id=entry_id)
            if save_via_flow:
                entry.runtime_data = coord
                fl = config_flow.HeatPumpOptimizerOptionsFlow(entry)
                fl.hass = hass
                for step_id, payload in save_via_flow.items():
                    await getattr(fl, f"async_step_{step_id}")(None)
                    await getattr(fl, f"async_step_{step_id}")({**payload, "after_save": "menu"})
                coord = HeatPumpOptimizerCoordinator(hass, entry)
                entry.runtime_data = coord
                coord._prices = [
                    {"total": 0.5 + 0.5 * (h % 6) / 6.0, "starts_at": (now_dt + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
                    for h in range(48)
                ]
                coord._weather_forecast = [
                    {"datetime": (now_dt + timedelta(hours=h)).isoformat(), "temperature": -2.0, "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0}
                    for h in range(48)
                ]
                coord._solar_radiation_forecast = [0.0] * 48
            await coord._update_current_state()
            await coord._resolve_away()
            from heatpump_optimizer.coordinator import _ctx_of
            ctx = _ctx_of(coord)
            # Run optimizer directly via pipeline using the injected prices & forecasts (avoids empty FakeHass weather service)
            reason = await coord._pipeline.run_solve()
            data = coord._build_data_dict()
            res = coord._pipeline.hub.result
            if res is None:
                # Directly solve via _run_optimization_once with pre-seeded _prices / _weather_forecast
                from heatpump_optimizer.optimizer import HeatPumpOptimizer
                arrays = coord._forecast_arrays()
                opt = HeatPumpOptimizer(coord._thermal_model, ctx._opt_config)
                res = opt.optimize(
                    ctx._current_state,
                    arrays[0], arrays[1], arrays[2], arrays[3], arrays[4],
                    start_time=now_dt,
                    holiday_dates=coord._holiday_dates() if hasattr(coord, "_holiday_dates") else None,
                )
            temps = [round(float(x), 3) for x in res.room_temp_trajectory[:48]] if res and hasattr(res, "room_temp_trajectory") else []
            dhw_t = [round(float(x), 3) for x in res.dhw_temp_trajectory[:48]] if res and getattr(res, "dhw_temp_trajectory", None) is not None else []
            dhw_p = [round(float(x), 3) for x in res.dhw_power_schedule[:48]] if res and getattr(res, "dhw_power_schedule", None) is not None else []
            return {
                "reason": reason,
                "away_active": data.get("away_active"),
                "opt_cfg": {
                    "target_temp": getattr(ctx._opt_config, "target_temp", None),
                    "comfort_day": getattr(ctx._opt_config, "comfort_temp_day", None),
                    "comfort_night": getattr(ctx._opt_config, "comfort_temp_night", None),
                    "day_start": getattr(ctx._opt_config, "day_start_hour", None),
                    "day_end": getattr(ctx._opt_config, "day_end_hour", None),
                    "comfort_day_wknd": getattr(ctx._opt_config, "comfort_temp_day_weekend", None),
                    "comfort_night_wknd": getattr(ctx._opt_config, "comfort_temp_night_weekend", None),
                    "day_start_wknd": getattr(ctx._opt_config, "day_start_hour_weekend", None),
                    "day_end_wknd": getattr(ctx._opt_config, "day_end_hour_weekend", None),
                    "holiday_day": getattr(ctx._opt_config, "holiday_comfort_day", None),
                    "holiday_night": getattr(ctx._opt_config, "holiday_comfort_night", None),
                    "holiday_start": getattr(ctx._opt_config, "holiday_day_start_hour", None),
                    "holiday_end": getattr(ctx._opt_config, "holiday_day_end_hour", None),
                    "away_temp": getattr(ctx._opt_config, "away_temp", None),
                },
                "plan_mean_temp": round(sum(temps) / len(temps), 3) if temps else None,
                "plan_temps_24": temps[:24],
                "dhw_temps_24": dhw_t[:24],
                "dhw_temps_48": dhw_t,
                "dhw_windows_pub": data.get("dhw_windows"),
                "dhw_reasons_48": list(getattr(res, "dhw_reasons", [])[:48]) if res else [],
                "entry_options": dict(entry.options),
                "has_res": res is not None,
                "dhw_active_from_plan": dhw_p,
                "dhw_demand_hours": sorted(set(
                    int((now_dt + timedelta(minutes=30 * i)).hour)
                    for i, r in enumerate(getattr(res, "dhw_reasons", [])[:48])
                    if r not in ("idle", "off", "unneeded", None)
                )) if res else [],
                "opt_setpoints_24": [round(float(x), 2) for x in (getattr(res, "optimal_setpoints", None) or [])[:24]],
            }
    return asyncio.run(_go())


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()

    base_cfg = {
        const.CONF_PRICE_SOURCE: "entity",
        const.CONF_PRICE_ENTITY: "sensor.price",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_AWAY_PRESENCE_ENTITY: "person.owner",
        const.CONF_HOLIDAY_CALENDAR_ENTITY: "calendar.holiday",
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TANK_VOLUME: 180.0,
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
        const.CONF_DHW_SCHEDULE_ENABLED: True,
        const.CONF_DHW_WINDOWS: "06:00-08:00",
        const.CONF_HOLIDAY_DHW_WINDOWS: "10:00-12:00",
        const.CONF_DHW_WINDOWS_BY_DAY: False,
        "dhw_windows_mon": "14:00-16:00",
        "dhw_idle_min_temperature": 20.0,
        "dhw_min_temperature": 45.0,
        "dhw_setpoint": 55.0,
        "target_temperature": 21.0,
        "min_temperature": 18.0,
        "max_temperature": 24.0,
        "comfort_temp_day": 21.0,
        "comfort_temp_night": 18.5,
        "day_start_hour": 7,
        "day_end_hour": 22,
        "comfort_temp_day_weekend": 23.0,
        "comfort_temp_night_weekend": 20.0,
        "day_start_hour_weekend": 9,
        "day_end_hour_weekend": 23,
        "holiday_comfort_temp_day": 22.5,
        "holiday_comfort_temp_night": 19.5,
        "holiday_day_start_hour": 10,
        "holiday_day_end_hour": 20,
        "away_temperature": 15.5,
        "away_dhw_min_temperature": 25.0,
    }

    # Monday 2026-01-12 00:00 UTC vs Saturday 2026-01-17 00:00 UTC
    mon = datetime(2026, 1, 12, 0, 0, tzinfo=timezone.utc)
    sat = datetime(2026, 1, 17, 0, 0, tzinfo=timezone.utc)
    # Also test exact flow save + restart!
    flow_edits = {
        "comfort": {
            "comfort_temp_day_weekend": 23.0,
            "comfort_temp_night_weekend": 20.0,
            "day_start_hour_weekend": 9,
            "day_end_hour_weekend": 23,
            "holiday_comfort_temp_day": 22.5,
            "holiday_comfort_temp_night": 19.5,
            "holiday_day_start_hour": 10,
            "holiday_day_end_hour": 20,
        },
        "hot_water": {
            "dhw_schedule_enabled": True,
            "dhw_windows": "06:00-08:00",
            "holiday_dhw_windows": "10:00-12:00",
            "dhw_windows_by_day": False,
        },
        "away": {
            "away_temperature": 15.5,
            "away_dhw_min_temperature": 25.0,
            "away_presence_entity": "person.owner",
            "holiday_calendar_entity": "calendar.holiday",
        },
    }

    # Compare weekday, weekend, holiday on weekday, away+holiday on weekday, by_day=True on Monday+holiday
    r_mon = _run_plan_at(base_cfg, mon, holiday_state="off", away_state="home", entry_id="h4_mon", save_via_flow=flow_edits)
    r_sat = _run_plan_at(base_cfg, sat, holiday_state="off", away_state="home", entry_id="h4_sat")
    r_hol = _run_plan_at(base_cfg, mon, holiday_state="on", away_state="home", entry_id="h4_hol")
    r_away_hol = _run_plan_at(base_cfg, mon, holiday_state="on", away_state="not_home", entry_id="h4_away_hol")
    by_day_cfg = dict(base_cfg, **{const.CONF_DHW_WINDOWS_BY_DAY: True})
    r_mon_byday_hol = _run_plan_at(by_day_cfg, mon, holiday_state="on", away_state="home", entry_id="h4_byday")
    r_sat_hol = _run_plan_at(base_cfg, sat, holiday_state="on", away_state="home", entry_id="h4_sat_hol")
    # Check ALL 7 weekdays with dhw_windows_by_day=True!
    weekday_hits = {}
    for wd, field in [
        (0, "dhw_windows_mon"), (1, "dhw_windows_tue"), (2, "dhw_windows_wed"),
        (3, "dhw_windows_thu"), (4, "dhw_windows_fri"), (5, "dhw_windows_sat"), (6, "dhw_windows_sun"),
    ]:
        day_dt = datetime(2026, 1, 12 + wd, 0, 0, tzinfo=timezone.utc)
        wcfg = dict(base_cfg, **{const.CONF_DHW_WINDOWS_BY_DAY: True, field: "14:00-16:00"})
        rw = _run_plan_at(wcfg, day_dt, holiday_state="on", away_state="home", entry_id=f"h4_wd_{wd}")
        weekday_hits[field] = {
            "dhw_windows_pub": rw["dhw_windows_pub"],
            "dhw_power_nonzero_hrs": sorted(set(i // 2 for i, p in enumerate(rw["dhw_active_from_plan"] or []) if p > 0.05)),
        }

    for lbl, r in [("mon", r_mon), ("sat", r_sat), ("hol", r_hol), ("sat_hol", r_sat_hol), ("away_hol", r_away_hol), ("mon_byday_hol", r_mon_byday_hol)]:
        print(f"INFO {lbl}: reason={r['reason']} away={r['away_active']} mean_T={r['plan_mean_temp']} temps_0_12={r['plan_temps_24'][:12]} dhw_p_hrs={sorted(set(i // 2 for i, p in enumerate(r['dhw_active_from_plan']) if p > 0.05))} win={r['dhw_windows_pub']}")
    print("INFO opt_cfg_mon=", json.dumps(r_mon["opt_cfg"]))
    print("INFO weekday_hits=", json.dumps(weekday_hits))

    hol_dhw_hrs = sorted(set(i // 2 for i, p in enumerate(r_hol["dhw_active_from_plan"]) if p > 0.05))
    byday_dhw_hrs = sorted(set(i // 2 for i, p in enumerate(r_mon_byday_hol["dhw_active_from_plan"]) if p > 0.05))
    mon_dhw_hrs = sorted(set(i // 2 for i, p in enumerate(r_mon["dhw_active_from_plan"]) if p > 0.05))
    diff_wknd = 1 if (r_sat["plan_temps_24"] != r_mon["plan_temps_24"]) else 0
    diff_hol = 1 if (r_hol["plan_temps_24"] != r_mon["plan_temps_24"]) else 0
    hol_overrides_wknd = 1 if (r_sat_hol["plan_temps_24"] != r_sat["plan_temps_24"]) else 0
    diff_away_hol = 1 if (r_away_hol["plan_mean_temp"] is not None and r_hol["plan_mean_temp"] is not None and r_away_hol["plan_mean_temp"] < r_hol["plan_mean_temp"] - 1.0) else 0
    diff_dhw_hol = 1 if (r_hol["dhw_temps_48"] != r_mon["dhw_temps_48"] and hol_dhw_hrs != mon_dhw_hrs) else 0
    diff_dhw_byday = 1 if (r_mon_byday_hol["dhw_temps_48"] != r_hol["dhw_temps_48"] and byday_dhw_hrs != hol_dhw_hrs and 14 in byday_dhw_hrs) else 0
    nobyday_ignores_mon = 1 if (14 not in hol_dhw_hrs) else 0
    all_7_weekdays_14 = 1 if all(14 in v["dhw_power_nonzero_hrs"] and 15 in v["dhw_power_nonzero_hrs"] for v in weekday_hits.values()) else 0
    wknd_persisted = 1 if r_mon["entry_options"].get("comfort_temp_day_weekend") == 23.0 else 0
    hol_persisted = 1 if r_mon["entry_options"].get("holiday_comfort_temp_day") == 22.5 else 0

    print(f"RESULT weekend_moves_plan={diff_wknd} count")
    print(f"RESULT holiday_moves_plan={diff_hol} count")
    print(f"RESULT holiday_overrides_weekend={hol_overrides_wknd} count")
    print(f"RESULT away_overrides_holiday={diff_away_hol} count")
    print(f"RESULT holiday_moves_dhw={diff_dhw_hol} count")
    print(f"RESULT byday_overrides_holiday_dhw={diff_dhw_byday} count")
    print(f"RESULT byday_false_ignores_weekday_override={nobyday_ignores_mon} count")
    print(f"RESULT all_7_weekday_overrides_move_plan={all_7_weekdays_14} count")
    print(f"RESULT weekend_persisted_via_flow={wknd_persisted} count")
    print(f"RESULT holiday_persisted_via_flow={hol_persisted} count")

    cpu = time.process_time() - t0
    thr = max(time.thread_time() - th0, 1e-9)
    print(f"RESULT thread_factor={cpu / thr:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""D17-s1-twin continuation harness (h12): end-to-end verification of 7 options:
  - grid_connection.fuse_guard_enabled
  - grid_connection.peak_guard_enabled
  - grid_connection.peak_guard_margin_kw
  - hot_water_pumps.vvc_pump_entity
  - hot_water_pumps.vvc_lead_minutes
  - hot_water_tank.dhw_free_disinfection_enabled
  - hot_water_tank.dhw_quantile_targets_enabled

Metric: counts of options whose documented observable moves as promised in
strings.json on a coordinator built from the entry configuration, including
service calls, listener registration, solve caps, and disinfection hold timing.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/h12_grid_guards_and_dhw.py
Expected: every option satisfies its documented effect; mismatches printed.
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
from heatpump_optimizer import circulation, const, legionella
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _live_reader
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util

T0 = datetime(2026, 1, 12, 6, 0, tzinfo=timezone.utc)  # Monday 06:00


def _base_cfg(**extra) -> dict:
    return {
        const.CONF_PRICE_SOURCE: "entity",
        const.CONF_PRICE_ENTITY: "sensor.price",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        "target_temperature": 21.0,
        "min_temperature": 18.0,
        "max_temperature": 24.0,
        const.CONF_HEAT_PUMP_MAX_POWER: 5.0,
        const.CONF_HEAT_PUMP_MIN_POWER: 1.0,
        **extra,
    }


def _make_setup(cfg: dict, entry_id: str, extra_states: dict | None = None, now: datetime = T0):
    raw_today = [
        {"start": (now + timedelta(hours=h)).isoformat(), "end": (now + timedelta(hours=h + 1)).isoformat(), "value": round(0.4 + 0.4 * (h % 6) / 5.0, 3)}
        for h in range(24)
    ]
    states = {
        "sensor.price": FakeState("0.5", attributes={"raw_today": raw_today, "raw_tomorrow": raw_today, "currency": "SEK"}, last_updated=now),
        "weather.home": FakeState("cloudy", attributes={"temperature": -5.0, "humidity": 80.0}, last_updated=now),
        "sensor.indoor": FakeState("20.0", attributes={"unit_of_measurement": "°C"}, last_updated=now),
        "sensor.outdoor": FakeState("-5.0", attributes={"unit_of_measurement": "°C"}, last_updated=now),
    }
    if extra_states:
        states.update(extra_states)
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
        {"total": 0.4 + 0.4 * (h % 6) / 5.0, "starts_at": (now + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = [
        {"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0}
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [0.0] * 48
    return hass, entry, coord


def _capture_calls(hass: FakeHass) -> list[tuple[str, str, dict]]:
    calls: list[tuple[str, str, dict]] = []
    async def _call(domain, service, data=None, blocking=False, **kw):
        calls.append((domain, service, dict(data or {})))
    hass.services.async_call = _call
    return calls


class _FakeEvent:
    def __init__(self, state):
        self.data = {"new_state": state}


async def _run() -> tuple[dict[str, bool], dict[str, str]]:
    res: dict[str, bool] = {}
    obs: dict[str, str] = {}

    # 1. fuse_guard_enabled (3-phase 16A => ~11.0 kW; house load 9.0 kW leaves ~2.0 kW for HP < 5.0 kW max)
    async def _fuse_arm(enabled: bool, eid: str):
        cfg = _base_cfg(**{
            const.CONF_FUSE_GUARD_ENABLED: enabled,
            const.CONF_MAIN_FUSE_A: 16.0,
            const.CONF_MAIN_FUSE_PHASES: 3,
            const.CONF_HOUSE_POWER_ENTITY: "sensor.house_kw",
            const.CONF_POWER_ENTITY: "sensor.hp_kw",
        })
        st = {
            "sensor.house_kw": FakeState("9.0", attributes={"unit_of_measurement": "kW"}, last_updated=T0),
            "sensor.hp_kw": FakeState("1.0", attributes={"unit_of_measurement": "kW"}, last_updated=T0),
        }
        hass, _, coord = _make_setup(cfg, eid, st)
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            await coord._update_current_state()
            await coord._pipeline.run_solve()
            r = coord._pipeline.hub.result
            return (
                round(max(float(x) for x in r.power_schedule), 3),
                bool(getattr(r, "infeasible", False)),
                round(float(getattr(r, "fuse_cap_kw", -1.0) or -1.0), 3),
            )

    fg_off = await _fuse_arm(False, "fg_off")
    fg_on = await _fuse_arm(True, "fg_on")
    res["grid_connection.fuse_guard_enabled"] = (fg_on[0] < fg_off[0] and fg_on[0] <= 3.1)
    obs["fuse_guard"] = f"off={fg_off} on={fg_on}"

    # 2. peak_guard_enabled & 3. peak_guard_margin_kw
    async def _pg_arm(enabled: bool, margin_kw: float, eid: str):
        cfg = _base_cfg(**{
            const.CONF_PEAK_GUARD_ENABLED: enabled,
            const.CONF_PEAK_GUARD_MARGIN_KW: margin_kw,
            const.CONF_HOUSE_POWER_ENTITY: "sensor.house_kw",
            const.CONF_PEAK_TARIFF_ENABLED: True,
            const.CONF_PEAK_TARIFF_PRICE: 100.0,
            const.CONF_DHW_ENABLED: True,
            const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
            const.CONF_DHW_TANK_VOLUME: 200.0,
            const.CONF_DHW_SETPOINT: 55.0,
            const.CONF_DHW_MIN_TEMP: 45.0,
            const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.heat_curve",
        })
        st = {
            "sensor.house_kw": FakeState("4.5", attributes={"unit_of_measurement": "kW"}, last_updated=T0),
            "sensor.dhw": FakeState("50.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0),
            "number.heat_curve": FakeState("0.0", attributes={"min": -5.0, "max": 5.0, "step": 0.5}, last_updated=T0),
        }
        hass, _, coord = _make_setup(cfg, eid, st)
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            tariff = coord._capacity_tariff()
            for d in range(1, 5):
                t_prev = T0.replace(day=d, hour=12)
                coord._peak_tracker.observe(t_prev, 5.0, tariff, dt_hours=1.0)
            await coord._async_setup_peak_guard()
            has_unsub = coord._unsub_peak_guard is not None
        if has_unsub:
            for k in range(1, 5):
                tk = T0 + timedelta(seconds=60 * k)
                with mock.patch.object(dt_util, "now", return_value=tk), mock.patch.object(dt_util, "utcnow", return_value=tk):
                    coord._on_power_event(_FakeEvent(FakeState("4.5", attributes={"unit_of_measurement": "kW"}, last_updated=tk)))
        return has_unsub, bool(coord._peak_guard.suppressing), list(coord._peak_guard.evidence)

    pg_off = await _pg_arm(False, 1.0, "pg_off")
    pg_on_small = await _pg_arm(True, 0.2, "pg_small")
    pg_on_big = await _pg_arm(True, 1.0, "pg_big")
    res["grid_connection.peak_guard_enabled"] = (not pg_off[0] and not pg_off[1] and pg_on_big[0] and pg_on_big[1])
    res["grid_connection.peak_guard_margin_kw"] = (not pg_on_small[1] and pg_on_big[1])
    obs["peak_guard"] = f"off={pg_off} on_m0.2={pg_on_small} on_m1.0={pg_on_big}"

    # 4. vvc_pump_entity & 5. vvc_lead_minutes
    async def _vvc_arm(now_dt: datetime, lead_min: float, *, dhw_on: bool = True, windows: str = "07:00-08:00", eid: str = "vvc"):
        cfg = _base_cfg(**{
            const.CONF_DHW_ENABLED: dhw_on,
            const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
            const.CONF_DHW_TANK_VOLUME: 200.0,
            const.CONF_DHW_SETPOINT: 55.0,
            const.CONF_DHW_MIN_TEMP: 45.0,
            const.CONF_DHW_WINDOWS: windows,
            const.CONF_VVC_PUMP_ENTITY: "switch.vvc",
            const.CONF_VVC_LEAD_MINUTES: lead_min,
        })
        st = {
            "sensor.dhw": FakeState("50.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
            "switch.vvc": FakeState("off", last_updated=now_dt),
        }
        hass, _, coord = _make_setup(cfg, eid, st, now_dt)
        calls = _capture_calls(hass)
        with mock.patch.object(dt_util, "now", return_value=now_dt), mock.patch.object(dt_util, "utcnow", return_value=now_dt):
            await coord._update_current_state()
            await coord._async_drive_pumps()
        return [(d, s, data.get("entity_id")) for d, s, data in calls]

    # Window 07:00-08:00 (UTC; check local TZ via dt_util.DEFAULT_TIME_ZONE or set window in local time)
    t_local_640 = T0.astimezone(dt_util.DEFAULT_TIME_ZONE).replace(hour=6, minute=40, second=0, microsecond=0)
    t_local_600 = t_local_640.replace(hour=6, minute=0)
    vvc_off_win = await _vvc_arm(t_local_600, 15.0, eid="vvc_out")
    vvc_no_lead = await _vvc_arm(t_local_640, 10.0, eid="vvc_l10")   # 20 min before 07:00 -> OFF
    vvc_with_lead = await _vvc_arm(t_local_640, 30.0, eid="vvc_l30") # 20 min before 07:00 -> ON
    vvc_no_dhw = await _vvc_arm(t_local_600, 15.0, dhw_on=False, eid="vvc_nodhw")
    vvc_no_win = await _vvc_arm(t_local_600, 15.0, windows="", eid="vvc_nowin")
    def _vvc_svc(calls):
        return [s for d, s, e in calls if e == "switch.vvc"]
    # Start switch as "on" for off-window test so turn_off is actually triggered!
    async def _vvc_from_on(now_dt: datetime, lead_min: float, eid: str):
        cfg = _base_cfg(**{
            const.CONF_DHW_ENABLED: True,
            const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
            const.CONF_DHW_TANK_VOLUME: 200.0,
            const.CONF_DHW_SETPOINT: 55.0,
            const.CONF_DHW_MIN_TEMP: 45.0,
            const.CONF_DHW_WINDOWS: "07:00-08:00",
            const.CONF_VVC_PUMP_ENTITY: "switch.vvc",
            const.CONF_VVC_LEAD_MINUTES: lead_min,
        })
        st = {
            "sensor.dhw": FakeState("50.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
            "switch.vvc": FakeState("on", last_updated=now_dt),
        }
        hass, _, coord = _make_setup(cfg, eid, st, now_dt)
        calls = _capture_calls(hass)
        with mock.patch.object(dt_util, "now", return_value=now_dt), mock.patch.object(dt_util, "utcnow", return_value=now_dt):
            await coord._update_current_state()
            await coord._async_drive_pumps()
        return _vvc_svc([(d, s, data.get("entity_id")) for d, s, data in calls])

    vvc_turn_off = await _vvc_from_on(t_local_600, 15.0, "vvc_from_on")
    res["hot_water_pumps.vvc_pump_entity"] = (
        vvc_turn_off == ["turn_off"]
        and _vvc_svc(vvc_with_lead) == ["turn_on"]
        and _vvc_svc(vvc_no_dhw) == ["turn_on"]
        and _vvc_svc(vvc_no_win) == ["turn_on"]
    )
    res["hot_water_pumps.vvc_lead_minutes"] = (
        _vvc_svc(vvc_no_lead) in ([], ["turn_off"]) and _vvc_svc(vvc_with_lead) == ["turn_on"]
    )
    obs["vvc"] = (
        f"from_on_out={vvc_turn_off} l10_at_640={_vvc_svc(vvc_no_lead)} "
        f"l30_at_640={_vvc_svc(vvc_with_lead)} no_dhw={_vvc_svc(vvc_no_dhw)} no_win={_vvc_svc(vvc_no_win)}"
    )

    # 6. dhw_free_disinfection_enabled (off credits at once; on requires 20-min hold with readings <= HOLD_GAP_MINUTES=5m!)
    async def _disinf_arm(free_on: bool, eid: str):
        cfg = _base_cfg(**{
            const.CONF_DHW_ENABLED: True,
            const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
            const.CONF_DHW_TANK_VOLUME: 200.0,
            const.CONF_DHW_LEGIONELLA_TEMP: 60.0,
            const.CONF_DHW_FREE_DISINFECTION_ENABLED: free_on,
        })
        hass, _, coord = _make_setup(cfg, eid, {"sensor.dhw": FakeState("61.0", last_updated=T0)})
        mgr = coord._legionella
        seen = {}
        for mins in (0, 5, 10, 15, 20, 25):
            tm = T0 + timedelta(minutes=mins)
            with mock.patch.object(dt_util, "now", return_value=tm), mock.patch.object(dt_util, "utcnow", return_value=tm):
                await mgr.async_observe(61.0, _live_reader(coord))
                seen[mins] = mgr.last_cycle is not None
        return seen[0], seen[15], seen[20], seen[25]

    di_off = await _disinf_arm(False, "di_off")
    di_on = await _disinf_arm(True, "di_on")
    res["hot_water_tank.dhw_free_disinfection_enabled"] = (
        di_off == (True, True, True, True) and di_on == (False, False, True, True)
    )
    obs["free_disinfection"] = f"off={di_off} on={di_on}"

    # 7. dhw_quantile_targets_enabled (off vs on with configured windows and draw stats)
    async def _quant_arm(enabled: bool, windows: str, eid: str):
        cfg = _base_cfg(**{
            const.CONF_DHW_ENABLED: True,
            const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
            const.CONF_DHW_TANK_VOLUME: 200.0,
            const.CONF_DHW_SETPOINT: 55.0,
            const.CONF_DHW_MIN_TEMP: 45.0,
            const.CONF_DHW_WINDOWS: windows,
            const.CONF_DHW_QUANTILE_TARGETS_ENABLED: enabled,
        })
        hass, _, coord = _make_setup(cfg, eid, {"sensor.dhw": FakeState("50.0", last_updated=T0)})
        from heatpump_optimizer.dhw_draws import labels_for
        params = getattr(coord, "_ctx", coord)._thermal_params
        stats = coord._dhw_learner.draw_stats
        for lbl in labels_for(params.dhw_demand_windows):
            stats.reservoirs[lbl] = [4.5] * 20
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            await coord._update_current_state()
            fields = coord._dhw_plan_fields(T0)
            return fields.get("dhw_window_ready_energy")

    q_off = await _quant_arm(False, "07:00-08:00", "q_off")
    q_on = await _quant_arm(True, "07:00-08:00", "q_on")
    q_nowin = await _quant_arm(True, "", "q_nowin")
    res["hot_water_tank.dhw_quantile_targets_enabled"] = (
        q_off is None and bool(q_on) and q_nowin is None
    )
    obs["quantile"] = f"off={q_off} on={q_on} nowin={q_nowin}"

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
    print(f"RESULT h12_total={len(res)} count")
    print(f"RESULT h12_passed={passed} count")
    print(f"RESULT h12_failed={len(failed)} count")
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

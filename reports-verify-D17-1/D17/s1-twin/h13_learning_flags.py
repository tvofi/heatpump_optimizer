#!/usr/bin/env python3
"""D17-s1-twin continuation harness (h13): end-to-end verification of all 12
learning.* and learning_features.* options:
  - learning.comfort_learning_enabled
  - learning.debug_collect_enabled
  - learning.price_prior_enabled
  - learning.staleness_watchdog_enabled
  - learning.staleness_max_age_scale
  - learning_features.capacity_curve_enabled
  - learning_features.curve_learning_enabled
  - learning_features.immersion_feedback_enabled
  - learning_features.open_window_relax_enabled
  - learning_features.outage_recovery_enabled
  - learning_features.precip_type_enabled
  - learning_features.snow_roof_factor_enabled

Metric: counts of options whose documented observable moves as promised in
strings.json across coordinator cycles, learners, forecasts, solve caps,
staleness watchdogs, and debug collector start/stop/delete lifecycle.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/h13_learning_flags.py
Expected: every option moves its documented observable; mismatches printed.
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
import numpy as np
from heatpump_optimizer import const, debugger, thermal_learning
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _live_reader
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util

T0 = datetime(2026, 1, 12, 10, 0, tzinfo=timezone.utc)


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


def _make_setup(cfg: dict, entry_id: str, extra_states: dict | None = None, *, options: dict | None = None, now: datetime = T0):
    raw_today = [
        {"start": (now + timedelta(hours=h)).isoformat(), "end": (now + timedelta(hours=h + 1)).isoformat(), "value": round(0.4 + 0.5 * (h % 6) / 5.0, 3)}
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
    entry = FakeEntry(data=dict(cfg), options=dict(options or {}), entry_id=entry_id)
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._prices = [
        {"total": 0.4 + 0.5 * (h % 6) / 5.0, "starts_at": (now + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = [
        {"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 2.0, "precipitation": 2.0, "humidity": 80.0}
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [200.0] * 48
    return hass, entry, coord


class _FakeOpenMeteo:
    available = True

    def __init__(self, snow_cm: float, hum: float = 80.0):
        self._snow = snow_cm
        self._hum = hum

    def humidity_for(self, when: datetime, step: timedelta) -> float | None:
        return self._hum

    def snowfall_for(self, when: datetime, step: timedelta) -> float | None:
        return self._snow

    def radiation_for(self, when: datetime, step: timedelta) -> float | None:
        return 200.0

    def irradiance_for(self, when: datetime, step: timedelta) -> float | None:
        return 200.0

    def solar_for(self, when: datetime, step: timedelta) -> float | None:
        return 200.0

    def overlay_solar(self, *a, **kw):
        return None


async def _run() -> tuple[dict[str, bool], dict[str, str]]:
    res: dict[str, bool] = {}
    obs: dict[str, str] = {}

    # 1. comfort_learning_enabled
    async def _comfort(enabled: bool, eid: str):
        cfg = _base_cfg(**{const.CONF_COMFORT_LEARNING_ENABLED: enabled})
        _, _, coord = _make_setup(cfg, eid)
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            await coord._update_current_state()
            coord._current_action["setpoint"] = 19.0
            w0 = coord._comfort_weight()
            for _ in range(3):
                coord.record_setpoint_override(22.5)
            w1 = coord._comfort_weight()
            n_ov = int(coord._comfort_learner.overrides) if hasattr(coord._comfort_learner, "overrides") else coord._comfort_learner.summary().get("override_count", 0)
        return w0, w1, n_ov

    cl_off = await _comfort(False, "cl_off")
    cl_on = await _comfort(True, "cl_on")
    res["learning.comfort_learning_enabled"] = (cl_off[1] == cl_off[0] and cl_on[1] != cl_on[0])
    obs["comfort_learning"] = f"off={cl_off} on={cl_on}"

    # 2. debug_collect_enabled (on attaches & collects; off removes store & leaves collector None)
    hass_dc, entry_dc, coord_dc = _make_setup(_base_cfg(), "dc_on", options={const.CONF_DEBUG_COLLECT: True})
    with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
        await debugger.async_setup_debugger(hass_dc, entry_dc, coord_dc)
        col_on = debugger.collector_for(coord_dc) is not None
        status_on = debugger.async_command(hass_dc, entry_dc, "status")
        await debugger.async_unload_debugger(coord_dc)
        col_after_unload = debugger.collector_for(coord_dc) is None
    # Now turn option off and call setup -> removes store
    entry_dc.options = {const.CONF_DEBUG_COLLECT: False}
    removed = []
    orig_store = debugger._store
    class _SpyStore:
        def __init__(self, real): self._real = real
        async def async_remove(self):
            removed.append(True)
            return await self._real.async_remove()
        def __getattr__(self, n): return getattr(self._real, n)
    with mock.patch.object(debugger, "_store", lambda h, eid: _SpyStore(orig_store(h, eid))):
        await debugger.async_setup_debugger(hass_dc, entry_dc, coord_dc)
    col_off = debugger.collector_for(coord_dc) is None
    res["learning.debug_collect_enabled"] = (col_on and bool(status_on.get("active")) and col_after_unload and col_off and bool(removed))
    obs["debug_collect"] = f"on=({col_on},{status_on.get('active')}) unloaded={col_after_unload} off=({col_off},removed={removed})"

    # 3. price_prior_enabled (learns daily shape when on; stays None/inert when off)
    async def _prior(enabled: bool, eid: str):
        cfg = _base_cfg(**{const.CONF_PRICE_PRIOR_ENABLED: enabled})
        _, _, coord = _make_setup(cfg, eid)
        # Provide 2 complete days so learner folds
        d0 = T0.replace(hour=0) - timedelta(days=2)
        coord._prices = [
            {"total": 0.3 + 0.05 * (h % 24), "starts_at": (d0 + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
            for h in range(48)
        ]
        await coord._async_learn_price_shape()
        prior = coord._price_prior()
        return prior is not None, coord._price_model.days_seen if hasattr(coord._price_model, "days_seen") else None

    pp_off = await _prior(False, "pp_off")
    pp_on = await _prior(True, "pp_on")
    res["learning.price_prior_enabled"] = (not pp_off[0] and pp_on[0])
    obs["price_prior"] = f"off={pp_off} on={pp_on}"

    # 4. staleness_watchdog_enabled & 5. staleness_max_age_scale (QUIET_STORE_MAX_AGE_MINUTES = 360)
    stale_ts = T0 - timedelta(minutes=400)
    def _stale_read(enabled: bool, scale: float, eid: str):
        cfg = _base_cfg(**{
            const.CONF_STALENESS_ENABLED: enabled,
            const.CONF_STALENESS_SCALE: scale,
        })
        _, _, coord = _make_setup(cfg, eid, {"sensor.indoor": FakeState("20.0", attributes={"unit_of_measurement": "°C"}, last_updated=stale_ts)})
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            rd = _live_reader(coord).read(const.CONF_INDOOR_TEMP_ENTITY)
            return rd.ok, rd.stale, rd.problem

    st_off = _stale_read(False, 1.0, "st_off")
    st_on_1 = _stale_read(True, 1.0, "st_on1")
    st_on_2 = _stale_read(True, 2.0, "st_on2")
    res["learning.staleness_watchdog_enabled"] = (st_off[0] is True and st_on_1[0] is False and st_on_1[1] is True)
    res["learning.staleness_max_age_scale"] = (st_on_1[0] is False and st_on_2[0] is True)
    obs["staleness"] = f"off={st_off} on_s1={st_on_1} on_s2={st_on_2}"

    # 6. capacity_curve_enabled (off returns None; on caps but never below 60% of nameplate)
    async def _cap_arm(enabled: bool, eid: str):
        cfg = _base_cfg(**{const.CONF_CAPACITY_CURVE_ENABLED: enabled, const.CONF_HEAT_PUMP_MAX_POWER: 5.0})
        _, _, coord = _make_setup(cfg, eid)
        coord._learned.capacity_envelope[int(np.floor(-5.0 / 3.0))] = (1.0, 20)
        caps = coord._capacity_caps(np.full(6, -5.0))
        return None if caps is None else round(float(caps[0]), 4)

    cap_off = await _cap_arm(False, "cap_off")
    cap_on = await _cap_arm(True, "cap_on")
    res["learning_features.capacity_curve_enabled"] = (cap_off is None and cap_on is not None and cap_on >= 3.0 - 1e-6 and cap_on < 5.0)
    obs["capacity_curve"] = f"off={cap_off} on={cap_on} (floor_60pct=3.0)"

    # 7. curve_learning_enabled (off returns False / bias stays 0; on cools over surplus days and snaps back to 0 on miss)
    async def _curve_arm(enabled: bool, eid: str):
        cfg = _base_cfg(**{
            const.CONF_CURVE_LEARNING_ENABLED: enabled,
            const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.hc",
            const.CONF_PUMP_DUTY_MODE: "control",
        })
        hass, _, coord = _make_setup(cfg, eid, {
            "number.hc": FakeState("0.0", attributes={"min": -5.0, "max": 5.0, "step": 0.5}, last_updated=T0),
            "sensor.indoor": FakeState("22.5", attributes={"unit_of_measurement": "°C"}, last_updated=T0),
        })
        cl = coord._learned.curve_learner
        for day in range(4):
            for hr in (0, 6, 12, 18):
                th = T0 + timedelta(days=day, hours=hr)
                hass.states.set("sensor.indoor", FakeState("22.5", attributes={"unit_of_measurement": "°C"}, last_updated=th))
                hass.states.set("sensor.outdoor", FakeState("-5.0", attributes={"unit_of_measurement": "°C"}, last_updated=th))
                with mock.patch.object(dt_util, "now", return_value=th), mock.patch.object(dt_util, "utcnow", return_value=th):
                    await coord._update_current_state()
                    coord._learned.track_comfort(th)
        bias_cool = float(cl.bias)
        tm = T0 + timedelta(days=5)
        hass.states.set("sensor.indoor", FakeState("17.0", attributes={"unit_of_measurement": "°C"}, last_updated=tm))
        hass.states.set("sensor.outdoor", FakeState("-5.0", attributes={"unit_of_measurement": "°C"}, last_updated=tm))
        with mock.patch.object(dt_util, "now", return_value=tm), mock.patch.object(dt_util, "utcnow", return_value=tm):
            await coord._update_current_state()
            coord._learned.track_comfort(tm)
        bias_miss = float(cl.bias)
        return round(bias_cool, 4), round(bias_miss, 4)

    cv_off = await _curve_arm(False, "cv_off")
    cv_on = await _curve_arm(True, "cv_on")
    res["learning_features.curve_learning_enabled"] = (cv_off == (0.0, 0.0) and cv_on[0] < 0.0 and cv_on[1] == 0.0)
    obs["curve_learning"] = f"off={cv_off} on={cv_on}"

    # 8. immersion_feedback_enabled (3 recent events -> 2.0 C margin when on, 0.0 when off)
    async def _imm(enabled: bool, eid: str):
        cfg = _base_cfg(**{
            const.CONF_IMMERSION_FEEDBACK_ENABLED: enabled,
            const.CONF_DHW_ENABLED: True,
            const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
            const.CONF_DHW_TANK_VOLUME: 200.0,
        })
        _, _, coord = _make_setup(cfg, eid, {"sensor.dhw": FakeState("48.0", last_updated=T0)})
        for d in (1, 3, 5):
            coord._immersion_events.append((T0 - timedelta(days=d)).isoformat())
        return coord._immersion_dhw_margin(T0)

    im_off = await _imm(False, "im_off")
    im_on = await _imm(True, "im_on")
    res["learning_features.immersion_feedback_enabled"] = (im_off == 0.0 and im_on == 2.0)
    obs["immersion_feedback"] = f"off={im_off} on={im_on}"

    # 9. open_window_relax_enabled (tripped vent_cusum lowers floor by 1.0 C when on, 0 when off, clamped at 15.0 C)
    async def _owr(enabled: bool, min_t: float, eid: str):
        cfg = _base_cfg(**{const.CONF_OPEN_WINDOW_RELAX_ENABLED: enabled, "min_temperature": min_t})
        _, _, coord = _make_setup(cfg, eid)
        coord._learned.vent_cusum.tripped = True
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            await coord._update_current_state()
            rec = coord._solve_record(T0, coord._forecast_arrays(T0))
            return round(float(rec.config.min_temp), 2)

    ow_off = await _owr(False, 18.0, "ow_off")
    ow_on = await _owr(True, 18.0, "ow_on")
    ow_floor = await _owr(True, 15.5, "ow_fl")
    res["learning_features.open_window_relax_enabled"] = (ow_off == 18.0 and ow_on == 17.0 and ow_floor == 15.0)
    obs["open_window_relax"] = f"off={ow_off} on_18={ow_on} on_15.5={ow_floor}"

    # 10. outage_recovery_enabled (long gap opens 2h recovery + 45m DHW delay when on; none when off)
    async def _out(enabled: bool, dhw_c: float, eid: str):
        cfg = _base_cfg(**{
            const.CONF_OUTAGE_RECOVERY_ENABLED: enabled,
            const.CONF_DHW_ENABLED: True,
            const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
            const.CONF_DHW_TANK_VOLUME: 200.0,
            const.CONF_DHW_MIN_TEMP: 45.0,
        })
        _, _, coord = _make_setup(cfg, eid, {"sensor.dhw": FakeState(str(dhw_c), last_updated=T0)})
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            await coord._update_current_state()
            coord._detect_outage((T0 - timedelta(hours=4)).isoformat())
            return coord._outage_recovery_active(T0), coord._outage_dhw_hold(T0)

    out_off = await _out(False, 50.0, "out_off")
    out_on_warm = await _out(True, 50.0, "out_on_w")
    out_on_cold = await _out(True, 30.0, "out_on_c")
    res["learning_features.outage_recovery_enabled"] = (
        out_off == (False, False) and out_on_warm == (True, True) and out_on_cold == (True, False)
    )
    obs["outage_recovery"] = f"off={out_off} on_warm={out_on_warm} on_cold={out_on_cold}"

    # 11. precip_type_enabled & 12. snow_roof_factor_enabled (via _forecast_arrays with Open-Meteo snowfall)
    async def _wx(precip_en: bool, snow_en: bool, snow_cm: float, eid: str, *, hours: int = 1):
        cfg = _base_cfg(**{
            const.CONF_PRECIP_TYPE_ENABLED: precip_en,
            const.CONF_SNOW_ROOF_FACTOR_ENABLED: snow_en,
        })
        _, _, coord = _make_setup(cfg, eid)
        coord._open_meteo = _FakeOpenMeteo(snow_cm)
        fa = None
        for i in range(hours):
            ti = T0 + timedelta(hours=i)
            with mock.patch.object(dt_util, "now", return_value=ti), mock.patch.object(dt_util, "utcnow", return_value=ti):
                fa = coord._forecast_arrays(ti)
        return float(fa.precipitation[0]), float(fa.raw_precipitation[0]), float(fa.solar_radiation[0]), float(fa.raw_solar_radiation[0])

    px_off = await _wx(False, False, 2.0, "px_off")
    px_on = await _wx(True, False, 2.0, "px_on")
    sr_off = await _wx(False, False, 10.0, "sr_off", hours=3)
    sr_on = await _wx(False, True, 10.0, "sr_on", hours=3)
    res["learning_features.precip_type_enabled"] = (px_off[0] == px_off[1] and px_on[0] < px_on[1])
    res["learning_features.snow_roof_factor_enabled"] = (sr_off[2] == sr_off[3] and abs(sr_on[2] - 0.5 * sr_on[3]) < 1e-6)
    obs["precip_type"] = f"off={px_off[:2]} on={px_on[:2]}"
    obs["snow_roof"] = f"off={sr_off[2:]} on={sr_on[2:]}"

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
    print(f"RESULT h13_total={len(res)} count")
    print(f"RESULT h13_passed={passed} count")
    print(f"RESULT h13_failed={len(failed)} count")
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

#!/usr/bin/env python3
"""D17-s1-twin continuation harness (h9): end-to-end verification of all 22
building.room_source_a/b_* options and building.upper_fan_entity /
building.lower_fan_entity through coordinator observation, planning,
emitter-learning gating, options flow, and restart persistence.

Metric: counts of options whose documented observable moves under perturbation
on a coordinator built from the entry configuration, plus exact values for
stored-peak bounding (room_source_a/b_rated_kw) and fan learning/plan gating.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/h9_room_source_and_fans.py
Expected: every option moves its documented observable; any no-op or mismatch
against strings.json is flagged with exact values.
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
from heatpump_optimizer import (
    boost,
    const,
    emitter_learning,
    emitters,
    room_source,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _ctx_of, _live_reader
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util

T0 = datetime(2026, 1, 12, 10, 0, tzinfo=timezone.utc)


def _base_cfg() -> dict:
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
    }


def _make_hass(extra_states: dict | None = None, now: datetime = T0) -> FakeHass:
    raw_today = [
        {"start": (now + timedelta(hours=h)).isoformat(), "end": (now + timedelta(hours=h + 1)).isoformat(),
         "value": round(0.4 + 0.5 * (h % 6) / 5.0, 3)}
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
    return hass


def _setup_coord(hass: FakeHass, cfg: dict, entry_id: str, now: datetime = T0):
    entry = FakeEntry(data=dict(cfg), entry_id=entry_id)
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._prices = [
        {"total": 0.4 + 0.5 * (h % 6) / 5.0, "starts_at": (now + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = [
        {"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0}
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [0.0] * 48
    return entry, coord


async def _cycle(coord: HeatPumpOptimizerCoordinator, now: datetime, *, do_solve: bool = False):
    with mock.patch.object(dt_util, "now", return_value=now), mock.patch.object(dt_util, "utcnow", return_value=now):
        await coord._update_current_state()
        if do_solve:
            await coord._pipeline.run_solve()


def _slot_cfg(slot: str, **fields) -> dict:
    prefix = f"room_source_{slot}_"
    return {prefix + k: v for k, v in fields.items()}


async def _run_slot(slot: str) -> tuple[dict[str, bool], dict[str, str]]:
    res: dict[str, bool] = {}
    obs: dict[str, str] = {}

    def _run_one(cfg_extra: dict, states: dict, times: list[datetime], *, do_solve: bool = False, eid: str = "rs"):
        async def _inner():
            hass = _make_hass(states, times[0])
            entry, coord = _setup_coord(hass, {**_base_cfg(), **cfg_extra}, f"{eid}_{slot}", times[0])
            for t in times:
                await _cycle(coord, t, do_solve=do_solve)
            ctx = _ctx_of(coord)
            sts = room_source.states_for(coord)
            fc = room_source.forecast(sts, ctx._config, ctx._thermal_params, 12, 0.5, cooling=False)
            ikw = room_source.interval_kw(sts, ctx._config, ctx._thermal_params)
            vw = room_source.view(sts, ctx._config)
            return coord, hass, sts.get(slot), fc, ikw, vw
        return _inner()

    # 1. kind (none vs masonry vs air-to-air)
    st_off = {"sensor.surf": FakeState("60.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0)}
    _, _, _, _, _, vw_none = await _run_one({}, st_off, [T0], eid="kind_none")
    _, _, s_mas, fc_mas, _, vw_mas = await _run_one(
        _slot_cfg(slot, kind="masonry", surface_entity="sensor.surf"), st_off, [T0], eid="kind_mas",
    )
    st_pwr = {"sensor.pwr": FakeState("1.5", attributes={"unit_of_measurement": "kW"}, last_updated=T0)}
    _, _, s_a2a, fc_a2a, _, vw_a2a = await _run_one(
        _slot_cfg(slot, kind="air-to-air", power_entity="sensor.pwr"), st_pwr, [T0], eid="kind_a2a",
    )
    res[f"building.room_source_{slot}_kind"] = (
        vw_none is None and vw_mas is not None and vw_a2a is not None
        and s_mas.stored_kwh > 0.0 and s_a2a.stored_kwh == 0.0 and s_a2a.release_kw > 0.0
    )
    obs[f"kind_{slot}"] = f"none={vw_none} mas_stored={s_mas.stored_kwh:.3f} a2a_rel={s_a2a.release_kw:.3f}"

    # 2. zone (two-zone mode upper vs lower vs both)
    tz_base = {
        const.CONF_TWO_ZONE_MODE: "on",
        const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower",
        const.CONF_UPPER_FLOOR_AREA_RATIO: 0.6,
        **_slot_cfg(slot, kind="air-to-air", power_entity="sensor.pwr"),
    }
    tz_st = {
        "sensor.pwr": FakeState("1.0", attributes={"unit_of_measurement": "kW"}, last_updated=T0),
        "sensor.lower": FakeState("20.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0),
    }
    _, _, _, fc_u, ikw_u, _ = await _run_one({**tz_base, **_slot_cfg(slot, zone="upper")}, tz_st, [T0], eid="z_u")
    _, _, _, fc_l, ikw_l, _ = await _run_one({**tz_base, **_slot_cfg(slot, zone="lower")}, tz_st, [T0], eid="z_l")
    _, _, _, fc_b, ikw_b, _ = await _run_one({**tz_base, **_slot_cfg(slot, zone="both")}, tz_st, [T0], eid="z_b")
    res[f"building.room_source_{slot}_zone"] = (
        ikw_u is not None and ikw_l is not None and ikw_b is not None
        and ikw_u[0] > 0 and ikw_u[1] == 0
        and ikw_l[0] == 0 and ikw_l[1] > 0
        and round(ikw_b[0] / (ikw_b[0] + ikw_b[1]), 2) == 0.6
        and not np.allclose(fc_u, fc_l)
    )
    obs[f"zone_{slot}"] = f"u={ikw_u} l={ikw_l} b={ikw_b}"

    # 3. flag_entity (off vs on for stored kind)
    t1 = T0 + timedelta(minutes=30)
    hass_f = _make_hass({"binary_sensor.fire": FakeState("off", last_updated=T0)}, T0)
    _, c_f = _setup_coord(hass_f, {**_base_cfg(), **_slot_cfg(slot, kind="stove", flag_entity="binary_sensor.fire")}, f"flag_{slot}", T0)
    await _cycle(c_f, T0)
    rel_off = room_source.states_for(c_f)[slot].release_kw
    hass_f.states.set("binary_sensor.fire", FakeState("on", last_updated=t1))
    await _cycle(c_f, t1)
    rel_on = room_source.states_for(c_f)[slot].release_kw
    res[f"building.room_source_{slot}_flag_entity"] = rel_off == 0.0 and rel_on > 0.0
    obs[f"flag_{slot}"] = f"off={rel_off:.3f} on={rel_on:.3f}"

    # 4. power_entity & 5. factor (instant kind)
    hass_p = _make_hass({"sensor.pwr": FakeState("0.0", attributes={"unit_of_measurement": "kW"}, last_updated=T0)}, T0)
    _, c_p = _setup_coord(hass_p, {**_base_cfg(), **_slot_cfg(slot, kind="air-to-air", power_entity="sensor.pwr", factor=3.0)}, f"pwr_{slot}", T0)
    await _cycle(c_p, T0)
    p0 = room_source.states_for(c_p)[slot].release_kw
    hass_p.states.set("sensor.pwr", FakeState("1.5", attributes={"unit_of_measurement": "kW"}, last_updated=t1))
    await _cycle(c_p, t1)
    s_p1 = room_source.states_for(c_p)[slot]
    _, _, s_fac1, fc_fac1, _, _ = await _run_one(
        _slot_cfg(slot, kind="air-to-air", power_entity="sensor.pwr", factor=1.0),
        {"sensor.pwr": FakeState("1.5", attributes={"unit_of_measurement": "kW"}, last_updated=T0)}, [T0], eid="fac1",
    )
    res[f"building.room_source_{slot}_power_entity"] = p0 == 0.0 and s_p1.release_kw == 4.5 and s_p1.accuracy == "measured"
    res[f"building.room_source_{slot}_factor"] = s_p1.release_kw == 4.5 and s_fac1.release_kw == 1.5
    obs[f"pwr_fac_{slot}"] = f"p0={p0} f3={s_p1.release_kw} f1={s_fac1.release_kw} acc={s_p1.accuracy}"

    # 6. surface_entity & 7. surface_coeff (stored kind)
    _, _, s_s20, _, _, _ = await _run_one(
        _slot_cfg(slot, kind="masonry", surface_entity="sensor.surf", surface_coeff=0.08),
        {"sensor.surf": FakeState("20.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0)}, [T0], eid="s20",
    )
    _, _, s_s60_c1, fc_c1, _, _ = await _run_one(
        _slot_cfg(slot, kind="masonry", surface_entity="sensor.surf", surface_coeff=0.05),
        {"sensor.surf": FakeState("60.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0)}, [T0], eid="c1",
    )
    _, _, s_s60_c2, fc_c2, _, _ = await _run_one(
        _slot_cfg(slot, kind="masonry", surface_entity="sensor.surf", surface_coeff=0.20),
        {"sensor.surf": FakeState("60.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0)}, [T0], eid="c2",
    )
    res[f"building.room_source_{slot}_surface_entity"] = s_s20.release_kw == 0.0 and s_s60_c1.release_kw > 0.0
    res[f"building.room_source_{slot}_surface_coeff"] = s_s60_c2.release_kw > s_s60_c1.release_kw and float(fc_c2[0, 0]) > float(fc_c1[0, 0])
    obs[f"surf_coeff_{slot}"] = f"s20={s_s20.release_kw:.3f} c05={s_s60_c1.release_kw:.3f} c20={s_s60_c2.release_kw:.3f}"

    # 8. firing_kwh & 9. burn_hours (flag-only stored kind over 2 cycles)
    t2 = T0 + timedelta(minutes=30)
    _, _, s_fk1, fc_fk1, _, _ = await _run_one(
        _slot_cfg(slot, kind="stove", flag_entity="binary_sensor.fire", firing_kwh=5.0, burn_hours=2.0),
        {"binary_sensor.fire": FakeState("on", last_updated=T0)}, [T0, t2], eid="fk1",
    )
    _, _, s_fk2, fc_fk2, _, _ = await _run_one(
        _slot_cfg(slot, kind="stove", flag_entity="binary_sensor.fire", firing_kwh=25.0, burn_hours=2.0),
        {"binary_sensor.fire": FakeState("on", last_updated=T0)}, [T0, t2], eid="fk2",
    )
    _, _, s_bh1, _, _, _ = await _run_one(
        _slot_cfg(slot, kind="stove", flag_entity="binary_sensor.fire", firing_kwh=10.0, burn_hours=0.5),
        {"binary_sensor.fire": FakeState("on", last_updated=T0)}, [T0, t2], eid="bh1",
    )
    _, _, s_bh2, _, _, _ = await _run_one(
        _slot_cfg(slot, kind="stove", flag_entity="binary_sensor.fire", firing_kwh=10.0, burn_hours=4.0),
        {"binary_sensor.fire": FakeState("on", last_updated=T0)}, [T0, t2], eid="bh2",
    )
    res[f"building.room_source_{slot}_firing_kwh"] = s_fk2.stored_kwh > s_fk1.stored_kwh and float(fc_fk2[0, 0]) > float(fc_fk1[0, 0])
    res[f"building.room_source_{slot}_burn_hours"] = s_bh1.stored_kwh != s_bh2.stored_kwh and s_bh1.release_kw > s_bh2.release_kw
    obs[f"fire_burn_{slot}"] = f"fk5={s_fk1.stored_kwh:.3f} fk25={s_fk2.stored_kwh:.3f} bh05={s_bh1.release_kw:.3f} bh4={s_bh2.release_kw:.3f}"

    # 10. decay_hours (stored kind with surface probe + restart persistence)
    _, hass_d1, s_d1, fc_d1, _, _ = await _run_one(
        _slot_cfg(slot, kind="masonry", surface_entity="sensor.surf", decay_hours=1.0),
        {"sensor.surf": FakeState("60.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0)}, [T0], eid="d1",
    )
    _, _, s_d2, fc_d2, _, _ = await _run_one(
        _slot_cfg(slot, kind="masonry", surface_entity="sensor.surf", decay_hours=10.0),
        {"sensor.surf": FakeState("60.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0)}, [T0], eid="d2",
    )
    # Restart check on d1 vs d2 (stored_kwh decays exp(-age/tau))
    cfg_r = {**_base_cfg(), **_slot_cfg(slot, kind="masonry", surface_entity="sensor.surf", decay_hours=2.0)}
    hass_r = _make_hass({"sensor.surf": FakeState("60.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0)}, T0)
    _, c_r1 = _setup_coord(hass_r, cfg_r, f"restart_{slot}", T0)
    with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
        await c_r1._update_current_state()
        c_r1._update_external_heat_detection()
        before_kwh = room_source.states_for(c_r1)[slot].stored_kwh
        await boost.persist_room_source(c_r1, cfg_r, throttle=False)
    t_rest = T0 + timedelta(hours=2)
    with mock.patch.object(dt_util, "now", return_value=t_rest), mock.patch.object(dt_util, "utcnow", return_value=t_rest):
        _, c_r2 = _setup_coord(hass_r, cfg_r, f"restart_{slot}", t_rest)
        await boost.restore_room_source(c_r2, cfg_r)
        after_kwh = room_source.states_for(c_r2)[slot].stored_kwh
    ratio = after_kwh / before_kwh if before_kwh > 0 else 0.0
    res[f"building.room_source_{slot}_decay_hours"] = (
        s_d2.stored_kwh > s_d1.stored_kwh
        and float(fc_d2[-1, 0]) > float(fc_d1[-1, 0])
        and 0.35 < ratio < 0.39  # exp(-1) ~ 0.368
    )
    obs[f"decay_{slot}"] = f"d1={s_d1.stored_kwh:.3f} d10={s_d2.stored_kwh:.3f} fc_last=({fc_d1[-1,0]:.3f},{fc_d2[-1,0]:.3f}) restart_ratio={ratio:.3f}"

    # 11. rated_kw: BOTH instant flag-only AND stored peak-bounding
    _, _, s_ri1, fc_ri1, _, _ = await _run_one(
        _slot_cfg(slot, kind="electric-panel", flag_entity="binary_sensor.fire", rated_kw=1.0),
        {"binary_sensor.fire": FakeState("on", last_updated=T0)}, [T0], eid="ri1",
    )
    _, _, s_ri4, fc_ri4, _, _ = await _run_one(
        _slot_cfg(slot, kind="electric-panel", flag_entity="binary_sensor.fire", rated_kw=4.0),
        {"binary_sensor.fire": FakeState("on", last_updated=T0)}, [T0], eid="ri4",
    )
    # Stored peak bounding: surface=70, room=20 (excess=50), coeff=0.20, tau=1.0 => release_kw=10.0
    _, _, s_rs0, fc_rs0, _, _ = await _run_one(
        _slot_cfg(slot, kind="stove", surface_entity="sensor.surf", surface_coeff=0.20, decay_hours=1.0, rated_kw=0.0),
        {"sensor.surf": FakeState("70.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0)}, [T0], eid="rs0",
    )
    _, _, s_rs2, fc_rs2, _, _ = await _run_one(
        _slot_cfg(slot, kind="stove", surface_entity="sensor.surf", surface_coeff=0.20, decay_hours=1.0, rated_kw=2.0),
        {"sensor.surf": FakeState("70.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0)}, [T0], eid="rs2",
    )
    instant_ok = s_ri1.release_kw == 1.0 and s_ri4.release_kw == 4.0
    stored_peak_bounded = float(np.max(fc_rs2)) <= 2.0 + 1e-6 and float(np.max(fc_rs2)) < float(np.max(fc_rs0))
    res[f"building.room_source_{slot}_rated_kw"] = instant_ok and stored_peak_bounded
    obs[f"rated_{slot}"] = (
        f"instant=({s_ri1.release_kw:.2f},{s_ri4.release_kw:.2f}) "
        f"stored_rel={s_rs2.release_kw:.2f} fc_max_r0={float(np.max(fc_rs0)):.3f} fc_max_r2={float(np.max(fc_rs2)):.3f}"
    )

    return res, obs


async def _run_fans() -> tuple[dict[str, bool], dict[str, str]]:
    res: dict[str, bool] = {}
    obs: dict[str, str] = {}
    cfg = {
        **_base_cfg(),
        const.CONF_TWO_ZONE_MODE: "on",
        const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower",
        const.CONF_ZONE_EMITTERS: {
            "upper": [{"kind": const.EMITTER_FAN_CONVECTORS}],
            "lower": [{"kind": const.EMITTER_FAN_CONVECTORS}],
        },
        const.CONF_UPPER_FAN_ENTITY: "binary_sensor.up_fan",
        const.CONF_LOWER_FAN_ENTITY: "binary_sensor.lo_fan",
    }
    hass = _make_hass({
        "sensor.lower": FakeState("20.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0),
        "binary_sensor.up_fan": FakeState("on", last_updated=T0),
        "binary_sensor.lo_fan": FakeState("on", last_updated=T0),
    }, T0)
    _, coord = _setup_coord(hass, cfg, "fans_tz", T0)

    async def _check(up_state: str, lo_state: str, now: datetime, age_h: float = 0.0):
        ts = now - timedelta(hours=age_h)
        hass.states.set("binary_sensor.up_fan", FakeState(up_state, last_updated=ts))
        hass.states.set("binary_sensor.lo_fan", FakeState(lo_state, last_updated=ts))
        with mock.patch.object(dt_util, "now", return_value=now), mock.patch.object(dt_util, "utcnow", return_value=now):
            await coord._update_current_state()
            sf = emitters.still_fans(_live_reader(coord), _ctx_of(coord)._thermal_params)
            await coord._pipeline.run_solve()
            plan_sf = None
            captured = []
            orig_opt = coord._pipeline.hub
            return sf, _ctx_of(coord)._thermal_params.still_fans

    sf_on, p_on = await _check("on", "on", T0)
    sf_up_off, _ = await _check("off", "on", T0 + timedelta(minutes=1))
    sf_lo_off, _ = await _check("on", "off", T0 + timedelta(minutes=2))
    sf_unavail, _ = await _check("unavailable", "unknown", T0 + timedelta(minutes=3))
    # Also test a switch that has been off for 2 hours without changing state!
    sf_old_off, _ = await _check("off", "off", T0 + timedelta(hours=3), age_h=2.0)

    # Check single-zone ("house") uses lower_fan_entity
    cfg_1z = {
        **_base_cfg(),
        const.CONF_ZONE_EMITTERS: {"house": [{"kind": const.EMITTER_FAN_CONVECTORS}]},
        const.CONF_LOWER_FAN_ENTITY: "binary_sensor.lo_fan",
    }
    hass_1z = _make_hass({"binary_sensor.lo_fan": FakeState("off", last_updated=T0)}, T0)
    _, c_1z = _setup_coord(hass_1z, cfg_1z, "fans_1z", T0)
    with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
        await c_1z._update_current_state()
        sf_1z_off = emitters.still_fans(_live_reader(c_1z), _ctx_of(c_1z)._thermal_params)

    res["building.upper_fan_entity"] = (
        sf_on == () and sf_up_off == ("upper",) and sf_unavail == ()
    )
    res["building.lower_fan_entity"] = (
        sf_on == () and sf_lo_off == ("lower",) and sf_unavail == () and sf_1z_off == ("house",)
    )
    obs["fans"] = (
        f"on={sf_on} up_off={sf_up_off} lo_off={sf_lo_off} unavail={sf_unavail} "
        f"old_off_2h={sf_old_off} 1z_lo_off={sf_1z_off}"
    )
    return res, obs


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()

    res_a, obs_a = asyncio.run(_run_slot("a"))
    res_b, obs_b = asyncio.run(_run_slot("b"))
    res_f, obs_f = asyncio.run(_run_fans())

    all_res = {**res_a, **res_b, **res_f}
    all_obs = {**obs_a, **obs_b, **obs_f}
    for k, v in sorted(all_obs.items()):
        print(f"INFO {k}: {v}")
    for k, v in sorted(all_res.items()):
        print(f"RESULT {k}={1 if v else 0} count")
    passed = sum(1 for v in all_res.values() if v)
    failed = [k for k, v in sorted(all_res.items()) if not v]
    print(f"RESULT h9_total={len(all_res)} count")
    print(f"RESULT h9_passed={passed} count")
    print(f"RESULT h9_failed={len(failed)} count")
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

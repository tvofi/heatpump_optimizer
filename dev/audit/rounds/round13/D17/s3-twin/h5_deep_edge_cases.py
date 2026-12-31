#!/usr/bin/env python3
# Metric: count of deep edge-case oracle failures across D17-s3 services/entities (exact).
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3-twin/h5_deep_edge_cases.py
# Expected: failures >= 0; perturbation restores reading_ok gate on dhw block / checks yaml bounds and moves count.
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64 (4 vCPU container)
from __future__ import annotations

import asyncio
import os
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "custom_components"))
sys.path.insert(0, str(ROOT / "tests"))

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import SupportsResponse
from homeassistant.util import dt as dt_util

from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import (
    away as away_mode,
    boost,
    button as btn_mod,
    const,
    coordinator as coord_mod,
    services,
    switch as sw_mod,
    sysid,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.manual_plan import build_override


class _RecSvc:
    def __init__(self):
        self.handlers = {}
        self.schemas = {}

    def async_register(self, domain, name, handler, schema=None, supports_response=SupportsResponse.NONE):
        self.handlers[name] = handler
        self.schemas[name] = schema

    async def async_call(self, domain, service, service_data=None, blocking=False, **kwargs):
        return None


def _call(rec, name, data):
    validated = rec.schemas[name](data) if rec.schemas[name] is not None else data
    call = SimpleNamespace(domain=const.DOMAIN, service=name, data=validated, context=SimpleNamespace(user_id=None))
    return asyncio.run(rec.handlers[name](call))


def _make(extra_data=None, extra_options=None, states=None, dhw=True, eid="e1"):
    hass = FakeHass()
    rec = _RecSvc()
    hass.services = rec
    services.async_register_services(hass)
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("6.0"))
    hass.states.set("sensor.power", FakeState("1.5"))
    hass.states.set("number.flow_sp", FakeState("35.0", attributes={"min": 25.0, "max": 55.0}))
    hass.states.set("calendar.holidays", FakeState("off"))
    for k, v in (states or {}).items():
        hass.states.set(k, v)
    data = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_HOLIDAY_CALENDAR_ENTITY: "calendar.holidays",
    }
    if dhw:
        data[const.CONF_DHW_TANK_VOLUME] = 180.0
        data[const.CONF_DHW_ENABLED] = True
    else:
        data[const.CONF_DHW_ENABLED] = False
    data.update(extra_data or {})
    entry = FakeEntry(data=data, options=dict(extra_options or {}), entry_id=eid)
    entry.state = ConfigEntryState.LOADED
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    hass.config_entries.entries.append(entry)
    asyncio.run(boost.restore_session(coord, coord._adopt_away_override, coord.effective_config, lambda _: (None, {})))
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    return hass, entry, coord, rec


def _run(perturb_guard_dhw=False):
    passed, failures, notes = [], [], []

    def check(label, ok, detail=""):
        (passed if ok else failures).append(f"{label}: {detail}" if detail else label)

    # 1. set_boost(channel="all", block=True) on DHW install with NO dhw_temp_entity vs WITH dhw_temp_entity=52C
    for label, extra, exp_full in [
        ("no_sensor", {}, True),
        ("sensor_52C", {const.CONF_DHW_TEMP_ENTITY: "sensor.dhw"}, True),
        ("sensor_44C", {const.CONF_DHW_TEMP_ENTITY: "sensor.dhw"}, False),
        ("sensor_unavail", {const.CONF_DHW_TEMP_ENTITY: "sensor.dhw"}, True),
    ]:
        st = {}
        if label == "sensor_52C":
            st["sensor.dhw"] = FakeState("52.0")
        elif label == "sensor_44C":
            st["sensor.dhw"] = FakeState("44.0")
        elif label == "sensor_unavail":
            st["sensor.dhw"] = FakeState("unavailable")
        hass, entry, coord, rec = _make(extra_data=extra, states=st)
        boost.adopt_plan(coord, {"power": 1.0, "power_normalized": 0.4, "heat_pump_on": True, "mode": "heating", "dhw_power": 0.5, "dhw_heating_active": True})
        _call(rec, "set_boost", {"channel": "all", "block": True, "duration": 120, "entry_id": "e1"})
        if perturb_guard_dhw and label in ("no_sensor", "sensor_unavail"):
            # Perturbation simulating reading_ok gate on _dhw_floor
            held = boost.held_for(coord)
            held.held_off.pop("dhw", None)
            boost.overlay(coord._current_action, held, max_power=4.0, max_temp=24.0, ecl_max=10.0, ecl_min=-10.0)
        else:
            boost.apply(coord, boost.BoostOverlay(max_power=4.0, max_temp=24.0, ecl_max=10.0, ecl_min=-10.0))
        hp_on = coord._current_action.get("heat_pump_on")
        reason = boost.held_for(coord).held_off.get("dhw")
        ok = (hp_on is False) if exp_full else (hp_on is True)
        check(f"set_boost.block_all.{label}", ok, f"heat_pump_on={hp_on} dhw_held_off={reason}")

    # 2. block_dhw outside demand window vs inside demand window (no sensor)
    hass, entry, coord, rec = _make(extra_options={
        const.CONF_DHW_SCHEDULE_ENABLED: True,
        const.CONF_DHW_WINDOWS: "06:00-07:00",
    })
    now_local = dt_util.as_local(dt_util.now())
    if now_local.hour != 6:
        check("block_dhw.no_sensor_outside_window_allowed",
              boost.block_release_reason(coord, "dhw") is None,
              f"hour={now_local.hour} release={boost.block_release_reason(coord, 'dhw')}")

    # 3. block_dhw with anti-legionella due inside horizon (with live warm tank 52C)
    hass, entry, coord, rec = _make(extra_data={const.CONF_DHW_TEMP_ENTITY: "sensor.dhw"}, states={"sensor.dhw": FakeState("52.0")})
    coord.data = {**coord.data, "dhw_legionella_due_in_hours": 5.0, "horizon_hours": 24.0}
    check("block_dhw.legionella_due_holds_off", boost.block_release_reason(coord, "dhw") == boost.RELEASE_LEGIONELLA,
          str(boost.block_release_reason(coord, "dhw")))

    # 4. ALL 31 fields of set_thermal_parameters actually update coordinator state or options!
    hass, entry, coord, rec = _make(extra_data={const.CONF_DHW_TEMP_ENTITY: "sensor.dhw"}, states={"sensor.dhw": FakeState("52.0")})
    all_31 = {
        "house_thermal_mass": 12.0, "house_heat_loss_coefficient": 0.18,
        "slab_thermal_mass": 6.5, "slab_heat_transfer": 0.9,
        "heat_pump_cop_nominal": 3.8, "window_area": 14.0,
        "solar_heat_gain_coefficient": 0.55, "dhw_tank_volume": 240.0,
        "dhw_setpoint": 58.0, "dhw_min_temperature": 47.0,
        "dhw_daily_consumption": 180.0, "dhw_cooling_rate": 0.4,
        "buffer_cooling_rate": 4.5, "dhw_schedule_enabled": True,
        "dhw_windows": "06:00-08:00", "quiet_silent_windows": "14:00-16:00",
        "quiet_off_windows": "weekend 23:00-05:00", "silent_mode_power_fraction": 0.8,
        "dhw_idle_min_temperature": 25.0, "dhw_legionella_enabled": True,
        "dhw_legionella_temperature": 62.0, "dhw_legionella_interval_days": 10.0,
        "wind_sensitivity_factor": 0.04, "rain_heat_loss_multiplier": 1.2,
        "ecl110_pid_time_constant_hours": 2.0, "ecl110_displace_min": -12.0,
        "ecl110_displace_max": 14.0,
    }
    _call(rec, "set_thermal_parameters", {**all_31, "entry_id": "e1"})
    missing_opts = [k for k in all_31 if k not in entry.options]
    check("set_thermal_parameters.all_27_1z_persisted", not missing_opts, f"missing={missing_opts}")
    # Also check the 4 two-zone fields on a two-zone entry
    hass2, entry2, coord2, rec2 = _make(extra_data={
        const.CONF_TWO_ZONE_MODE: "on", const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lf",
    }, states={"sensor.lf": FakeState("20.5")})
    tz_4 = {"upper_floor_thermal_mass": 4.5, "lower_floor_thermal_mass": 9.0, "inter_zone_heat_transfer": 0.7, "radiator_power_fraction": 0.35}
    _call(rec2, "set_thermal_parameters", {**tz_4, "entry_id": "e1"})
    missing_tz = [k for k in tz_4 if k not in entry2.options]
    check("set_thermal_parameters.all_4_2z_persisted", not missing_tz, f"missing={missing_tz}")
    # Verify actual thermal_params attributes moved for the 27 + 4 fields
    tp = coord.thermal_params
    check("set_thermal_parameters.tp_1z_applied",
          tp.room_thermal_mass == 12.0 and tp.heat_loss_coefficient == 0.18
          and tp.slab_thermal_mass == 6.5 and tp.slab_heat_transfer == 0.9
          and tp.cop_nominal == 3.8 and tp.window_area == 14.0
          and tp.solar_heat_gain_coefficient == 0.55 and tp.dhw_tank_volume == 240.0
          and tp.dhw_setpoint == 58.0 and tp.dhw_min_temp == 47.0
          and tp.dhw_daily_consumption == 180.0 and tp.dhw_schedule_enabled is True
          and tp.dhw_idle_min_temp == 25.0 and tp.dhw_legionella_enabled is True
          and tp.dhw_legionella_temp == 62.0 and tp.dhw_legionella_interval_days == 10.0
          and tp.wind_sensitivity == 0.04 and tp.rain_heat_loss_multiplier == 1.2
          and tp.ecl110_pid_time_constant_hours == 2.0
          and tp.ecl110_displace_min == -12.0 and tp.ecl110_displace_max == 14.0,
          f"tp_check")
    # CHECK: does coord.thermal_params.dhw_cooling_rate or buffer_cooling_rate change?
    notes.append(f"set_thermal_parameters: tp.dhw_cooling_rate={getattr(tp, 'dhw_cooling_rate', 'N/A')} learner.dhw_standby={coord._dhw_learner.standby.rate} learner.buffer={coord._learned.buffer_cooling_rate}")

    # 5. set_thermal_parameters with dhw_windows="weekdays 06:00-08:00" vs apply_schedule
    _call(rec, "set_thermal_parameters", {"dhw_windows": "weekdays 06:00-08:00", "entry_id": "e1"})
    check("set_thermal_parameters.weekly_windows_parsed",
          bool(coord.thermal_params.dhw_weekly_windows) and len(coord.thermal_params.dhw_weekly_windows[0]) == 1 and len(coord.thermal_params.dhw_weekly_windows[5]) == 0,
          str(coord.thermal_params.dhw_weekly_windows))

    # 6. Check buffer_cooling_rate=0.05 (below YAML min 0.5) and 40.0 (above YAML max 30.0) accepted by schema!
    for val in (0.05, 40.0):
        _call(rec, "set_thermal_parameters", {"buffer_cooling_rate": val, "entry_id": "e1"})
        notes.append(f"set_thermal_parameters.buffer_cooling_rate={val} accepted by schema (yaml rejects outside 0.5..30.0); learner={coord._learned.buffer_cooling_rate:.3f}")

    # 7. Check sysid & power-response sweep button arming & step planning on a mild cheap night (01:00 UTC, 6 C, cheap price)!
    night = datetime(2026, 12, 31, 1, 0, tzinfo=UTC)
    hass_s, entry_s, coord_s, _ = _make(extra_options={
        const.CONF_SYSID_ENABLED: True,
        const.CONF_PUMP_DUTY_MODE: "control",
        const.CONF_SPACE_SETPOINT_ENTITY: "number.flow_sp",
        const.CONF_SPACE_SETPOINT_UNIT: "flow",
        const.CONF_POWER_ENTITY: "sensor.power",
        const.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 55.0,
        const.CONF_HEAT_PUMP_MAX_POWER: 4.0,
    })
    with mock.patch("homeassistant.util.dt.now", return_value=night), \
         mock.patch("homeassistant.util.dt.utcnow", return_value=night):
        btns = []
        asyncio.run(btn_mod.async_setup_entry(hass_s, entry_s, btns.extend))
        by_k = {b._attr_translation_key: b for b in btns}
        # Test system identification step test arm + evaluate tick on mild cheap night
        asyncio.run(by_k["learning_run_system_identification"].async_press())
        check("sysid.button_arms_at_night", coord_s.system_identification_active is True, f"phase={coord_s._sysid.phase}")
        # Check sysid.tick/command planning with sawtooth cheap price at night
        prices = [0.2 if i < 6 else 1.5 for i in range(24)]
        out = coord_s._sysid.tick(
            now=night,
            outdoor_temp=6.0,
            indoor_temp=21.4,
            prices=prices,
            dt_hours=1.0,
            config=coord_s._config,
            plant=coord_s._thermal_params,
            house_samples=0,
            draw=coord_s._accuracy.draw,
        ) if hasattr(coord_s._sysid, "tick") else "no_tick_method"
        notes.append(f"sysid.phase_after_arm={coord_s._sysid.phase} kind={getattr(coord_s._sysid, 'kind', None)} tick={out}")
        # Test power response sweep button on a fresh coord
        hass_p, entry_p, coord_p, _ = _make(extra_options={
            const.CONF_SYSID_ENABLED: True,
            const.CONF_PUMP_DUTY_MODE: "control",
            const.CONF_SPACE_SETPOINT_ENTITY: "number.flow_sp",
            const.CONF_SPACE_SETPOINT_UNIT: "flow",
            const.CONF_POWER_ENTITY: "sensor.power",
            const.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 55.0,
            const.CONF_HEAT_PUMP_MAX_POWER: 4.0,
        })
        btns_p = []
        asyncio.run(btn_mod.async_setup_entry(hass_p, entry_p, btns_p.extend))
        by_kp = {b._attr_translation_key: b for b in btns_p}
        asyncio.run(by_kp["learning_measure_power_response"].async_press())
        check("sweep.button_arms_with_valid_setup", coord_p.system_identification_active is True, f"phase={coord_p._sysid.phase} kind={getattr(coord_p._sysid, 'kind', None)}")

    # 8. Weekend / holiday state change affecting away recovery target (comfort_at)
    hass_w, entry_w, coord_w, rec_w = _make(extra_options={
        const.CONF_TARGET_TEMP: 21.0,
        const.CONF_COMFORT_TEMP_DAY: 21.0,
        const.CONF_COMFORT_TEMP_NIGHT: 19.0,
        const.CONF_HOLIDAY_COMFORT_DAY: 18.0,
        const.CONF_HOLIDAY_COMFORT_NIGHT: 17.0,
    }, states={"calendar.holidays": FakeState("on", attributes={
        "start_time": "2026-12-31T00:00:00+00:00",
        "end_time": "2027-01-02T00:00:00+00:00",
    })})
    hols = away_mode.holiday_dates(hass_w, "calendar.holidays", datetime(2026, 12, 31, 12, 0, tzinfo=UTC))
    lookup = away_mode.comfort_lookup(coord_w._opt_config, hass_w, "calendar.holidays", datetime(2026, 12, 31, 12, 0, tzinfo=UTC))
    t_hol = lookup(datetime(2026, 12, 31, 12, 0, tzinfo=UTC))
    t_norm = lookup(datetime(2027, 1, 5, 12, 0, tzinfo=UTC))
    check("away.holiday_changes_recovery_target", t_hol == 18.0 and t_norm == 21.0, f"hol={t_hol} norm={t_norm} dates={sorted(str(d) for d in hols)}")

    # 9. factory_reset scopes "learners" and "both" + restore undo
    hass_f, entry_f, coord_f, rec_f = _make(extra_options={const.CONF_TARGET_TEMP: 22.0, const.CONF_MAIN_FUSE_A: 25})
    for st in (*coord_mod._restored_stores(coord_f), coord_f._snapshot_store):
        asyncio.run(st.async_load())
    coord_f._learned.house_heat_loss_scale = 1.4
    coord_f._mode = "economy"
    async def _ok(_eid): return True
    with mock.patch.object(hass_f.config_entries, "async_unload", side_effect=_ok), \
         mock.patch.object(hass_f.config_entries, "async_setup", side_effect=_ok):
        _call(rec_f, "factory_reset", {"entry_id": "e1", "scope": "learners"})
        check("factory_reset.learners_keeps_settings_and_mode",
              entry_f.options.get(const.CONF_TARGET_TEMP) == 22.0
              and coord_f._mode == "economy"
              and abs(coord_f._learned.house_heat_loss_scale - 1.0) < 1e-6,
              f"target={entry_f.options.get(const.CONF_TARGET_TEMP)} mode={coord_f._mode} scale={coord_f._learned.house_heat_loss_scale}")
        # Undo learners reset via restore_learned_snapshot!
        _call(rec_f, "restore_learned_snapshot", {"entry_id": "e1"})
        # Check if restore_learned_snapshot restored house_heat_loss_scale in store
        tl_store = coord_f._learned.store
        tl_doc = asyncio.run(tl_store.async_peek())
        check("factory_reset.learners_undo_restores_scale",
              abs((tl_doc or {}).get("house_heat_loss_scale", 0) - 1.4) < 1e-6,
              f"tl_doc_scale={(tl_doc or {}).get('house_heat_loss_scale')}")

    # 10. Verify manual_plan_released in MODE_OFF -> MODE_AUTO re-fires event
    from heatpump_optimizer import notifier
    hass_m, entry_m, coord_m, rec_m = _make()
    fired = []
    hass_m.bus = SimpleNamespace(async_fire=lambda ev, d: fired.append((ev, d)))
    n = notifier.Notifier(hass_m, "e1", lambda c: c.close())
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    ov = build_override(dhw_slots=None, space_slots=[], expires_at=now + timedelta(hours=10), now=now)
    coord_m._manual_override = ov
    # Simulate a release annotation directly matching manual_plan payload
    p_auto = {"manual_plan": {"expires_at": ov.expires_at.isoformat(), "released_space": [{"step": 1, "reason": "comfort_floor"}], "released_dhw": []}}
    n.handle(p_auto)
    c1 = sum(1 for e, _ in fired if e == notifier.EVENT_MANUAL_PLAN_RELEASED)
    # Flip mode to off -> coordinator._build_data_dict() omits "manual_plan"
    coord_m._mode = "off"
    p_off = coord_m._build_data_dict()
    assert "manual_plan" not in p_off
    n.handle(p_off)
    # Flip mode back to auto -> same override, same released slot
    n.handle(p_auto)
    c2 = sum(1 for e, _ in fired if e == notifier.EVENT_MANUAL_PLAN_RELEASED)
    notes.append(f"manual_plan_released mode_auto->off->auto count: before={c1} after={c2}")

    return passed, failures, notes


def main():
    t0 = time.thread_time()
    p0 = time.process_time()
    passed, failures, notes = _run(perturb_guard_dhw=False)
    _, pf, _ = _run(perturb_guard_dhw=True)
    dt = max(time.thread_time() - t0, 1e-9)
    dp = time.process_time() - p0
    load1 = os.getloadavg()[0]
    swapins = 0
    if Path("/proc/vmstat").exists():
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])

    for f in failures:
        print(f"FAIL: {f}")
    for n in notes:
        print(f"NOTE: {n}")
    print(f"RESULT checks_passed={len(passed)} count")
    print(f"RESULT failures={len(failures)} count")
    print(f"RESULT perturbed_failures={len(pf)} count")
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()

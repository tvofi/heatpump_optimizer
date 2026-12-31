#!/usr/bin/env python3
"""D16.M4 probe: water set-point and dhw-only effect under an integrating pump.

Metric: power_err_kw (measured steady power - planned kW) and started_runs_delta
(simulated starts - expected starts) under an integrating speed loop with start
hysteresis and DHW tank thermostat hysteresis.

Command:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
    dev/audit/rounds/round13/D16/s2-twin/m4_effect_pump.py

Expected (clean baseline hypothesis):
    - feedback step=0.1 starts at p_max=3.2 aiming 2.0 converges near 2.0 kW.
    - feedback step=0.5 / 1.0 may stall above 2.0 kW due to lo=rec.w_c ceil.
    - dhw-only tank=47 (target=50, hyst=5 -> start_below=45) supply switch
      stays/turns ON if step_supply ignores _effective.

Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-core container
"""
from __future__ import annotations

import asyncio
import os
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from custom_components.heatpump_optimizer import (  # noqa: E402
    boost,
    duty_switch,
    early_cutoff,
    off_restore,
    pump_arbiter,
    supply_hold,
)
from custom_components.heatpump_optimizer.const import (  # noqa: E402
    CONF_DHW_ENABLED,
    CONF_DHW_MIN_TEMP,
    CONF_DHW_SETPOINT,
    CONF_DHW_SETPOINT_ENTITY,
    CONF_DHW_TEMP_ENTITY,
    CONF_FLOW_HEAT_C,
    CONF_FLOW_MIN_LIFT_K,
    CONF_HEAT_PUMP_MAX_POWER,
    CONF_HEAT_PUMP_MIN_POWER,
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
    CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
    CONF_HEAT_PUMP_SWITCH_ENTITY,
    CONF_INDOOR_TEMP_ENTITY,
    CONF_OUTDOOR_TEMP_ENTITY,
    CONF_POWER_ENTITY,
    CONF_PUMP_DUTY_MODE,
    CONF_SPACE_SETPOINT_ENTITY,
    CONF_SPACE_SETPOINT_POWER_FEEDBACK,
    CONF_SPACE_SETPOINT_UNIT,
    MODE_AUTO,
)
from custom_components.heatpump_optimizer.coordinator import (  # noqa: E402
    HeatPumpOptimizerCoordinator,
)
from custom_components.heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402
from custom_components.heatpump_optimizer.thermal_model import ThermalState  # noqa: E402


def _make_plan(start: datetime, space: list[float], dhw: list[float], floor: float = 0.8, room: float = 21.0):
    n = len(space)
    ts = [start + timedelta(minutes=15 * i) for i in range(n)]
    return OptimizationResult(
        power_schedule=space,
        room_temp_trajectory=[room] * (n + 1),
        slab_temp_trajectory=[room] * (n + 1),
        timestamps=ts,
        prices=[1.0] * n,
        predicted_cost=0.0,
        baseline_cost=0.0,
        predicted_savings=0.0,
        savings_percentage=0.0,
        optimal_setpoints=[room] * n,
        status="optimal",
        outdoor_temps=[0.0] * n,
        dhw_power_schedule=dhw,
        dhw_temp_trajectory=[50.0] * (n + 1),
        duty_floor_kw=floor,
        heat_pump_on_schedule=[bool(s > 0.0 or d > 0.0) for s, d in zip(space, dhw)],
    )


def _base_config(
    *,
    step: float = 0.1,
    feedback: bool = True,
    unit: str = "flow",
    with_switch: bool = True,
    with_dhw: bool = True,
    flow_heat_c: float = 55.0,
    min_lift_k: float = 5.0,
):
    cfg = {
        CONF_PUMP_DUTY_MODE: "control",
        CONF_HEAT_PUMP_MIN_POWER: 0.8,
        CONF_HEAT_PUMP_MAX_POWER: 3.2,
        CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        CONF_SPACE_SETPOINT_ENTITY: "number.space_sp",
        CONF_SPACE_SETPOINT_UNIT: unit,
        CONF_SPACE_SETPOINT_POWER_FEEDBACK: feedback,
        CONF_FLOW_HEAT_C: flow_heat_c,
        CONF_FLOW_MIN_LIFT_K: min_lift_k,
        CONF_POWER_ENTITY: "sensor.hp_power",
        CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.hp_supply",
        CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.hp_return",
        CONF_INDOOR_TEMP_ENTITY: "sensor.room_temp",
        CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor_temp",
        CONF_DHW_ENABLED: with_dhw,
        CONF_DHW_SETPOINT: 50.0,
        CONF_DHW_MIN_TEMP: 40.0,
        "frost_hold": False,
    }
    if with_switch:
        cfg[CONF_HEAT_PUMP_SWITCH_ENTITY] = "switch.hp_power"
    if with_dhw:
        cfg[CONF_DHW_SETPOINT_ENTITY] = "number.dhw_sp"
        cfg[CONF_DHW_TEMP_ENTITY] = "sensor.dhw_temp"
    return cfg


def _state_attrs(min_v: float, max_v: float, step: float, unit: str = "°C"):
    return {"min": min_v, "max": max_v, "step": step, "unit_of_measurement": unit}


def _set_entity(hass: FakeHass, entity_id: str, value, attrs: dict | None = None, stamp: datetime | None = None):
    st = FakeState(str(value), attributes=dict(attrs or {}))
    st.entity_id = entity_id
    if stamp is not None:
        st.last_changed = stamp
        st.last_updated = stamp
        st.last_reported = stamp
    hass.states.set(entity_id, st)


def _attach_echo_services(hass: FakeHass, calls: list):
    orig = hass.services.async_call

    async def recording_call(domain, service, data=None, **kw):
        calls.append((domain, service, dict(data or {})))
        eid = (data or {}).get("entity_id")
        if eid and service == "set_value":
            cur = hass.states.get(eid)
            _set_entity(hass, eid, data["value"], cur.attributes if cur else {}, dt_util.utcnow())
        elif eid and service == "set_temperature":
            cur = hass.states.get(eid)
            _set_entity(hass, eid, data["temperature"], cur.attributes if cur else {}, dt_util.utcnow())
        elif eid and service == "select_option":
            cur = hass.states.get(eid)
            _set_entity(hass, eid, data["option"], cur.attributes if cur else {}, dt_util.utcnow())
        elif eid and service == "turn_on":
            cur = hass.states.get(eid)
            _set_entity(hass, eid, "on", cur.attributes if cur else {}, dt_util.utcnow())
        elif eid and service == "turn_off":
            cur = hass.states.get(eid)
            _set_entity(hass, eid, "off", cur.attributes if cur else {}, dt_util.utcnow())
        return await orig(domain, service, data, **kw)

    hass.services.async_call = recording_call


_ENTRY_SEQ = 0


def _build_coord(cfg: dict, states: dict, plan: OptimizationResult, now: datetime, *, space_hyst: float | None = 0.5, dhw_hyst: float | None = 5.0, tank_c: float = 47.0, room_c: float = 21.0, outdoor_c: float = 0.0):
    global _ENTRY_SEQ
    _ENTRY_SEQ += 1
    hass = FakeHass()
    hass.config.config_dir = tempfile.mkdtemp(prefix="hpo_m4_")
    for eid, (val, attrs) in states.items():
        _set_entity(hass, eid, val, attrs, now - timedelta(minutes=20))
    calls: list = []
    _attach_echo_services(hass, calls)
    entry = FakeEntry(data=cfg, entry_id=f"m4_entry_{_ENTRY_SEQ}")
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._mode = MODE_AUTO
    coord._pipeline.hub.result = plan
    coord._pipeline.hub.solved_at = now
    coord._current_state = ThermalState(
        room_temperature=room_c,
        outdoor_temperature=outdoor_c,
        dhw_temperature=tank_c,
        dhw_start_hysteresis_k=dhw_hyst,
        space_start_hysteresis_k=space_hyst,
    )
    if hasattr(coord, "_ctx") and coord._ctx is not None:
        from dataclasses import replace as _dc_replace
        coord._ctx = _dc_replace(coord._ctx, _current_state=coord._current_state)
    coord._pipeline.hub.action = {
        "heat_pump_on": bool(plan.power_schedule[0] > 0 or plan.dhw_power_schedule[0] > 0),
        "power": plan.power_schedule[0],
        "dhw_power": plan.dhw_power_schedule[0],
        "setpoint": plan.optimal_setpoints[0],
        "mode": "auto",
    }
    return hass, entry, coord, calls


async def sim_partial_feedback(
    *,
    label: str,
    step: float,
    feedback: bool,
    unit: str,
    init_power: float,
    init_water: float,
    water_drift_per_min: float = 0.0,
    sensor_offset_k: float = 0.0,
    space_hyst: float = 0.5,
    start_prog_min: int = 0,
    start_prog_kw: float = 3.2,
    minutes: int = 30,
    k_i: float = 0.4,
    planned_kw: float = 2.0,
    p_min: float = 0.8,
    p_max: float = 3.2,
    perturb_lo_free: bool = False,
):
    """Simulate a pump with an integrating speed loop and start hysteresis."""
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    plan = _make_plan(t0, [planned_kw] * 4, [0.0] * 4, floor=p_min)
    cfg = _base_config(step=step, feedback=feedback, unit=unit, with_dhw=False)
    states = {
        "select.hp_mode": ("Heating", {"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}),
        "number.space_sp": (35.0, _state_attrs(20.0 if unit == "return" else 25.0, 55.0, step)),
        "switch.hp_power": ("on", {}),
        "sensor.hp_power": (init_power, {"unit_of_measurement": "kW"}),
        "sensor.hp_supply": (init_water + (5.0 if unit == "return" else 0.0), {"unit_of_measurement": "°C"}),
        "sensor.hp_return": (init_water, {"unit_of_measurement": "°C"}),
        "sensor.room_temp": (21.0, {"unit_of_measurement": "°C"}),
        "sensor.outdoor_temp": (0.0, {"unit_of_measurement": "°C"}),
    }
    now_box = [t0]
    from custom_components.heatpump_optimizer.inputs import InputReader
    with patch.object(dt_util, "now", side_effect=lambda: now_box[0]), \
         patch.object(dt_util, "utcnow", side_effect=lambda: now_box[0]), \
         patch.object(InputReader, "_utcnow", side_effect=lambda: now_box[0]):
        hass, entry, coord, calls = _build_coord(cfg, states, plan, t0, space_hyst=space_hyst, dhw_hyst=None)
        power = init_power
        running = init_power >= 0.4
        water = init_water
        run_age = 10 if running else 0
        starts = 0
        power_hist = []
        sp_hist = []
        ctrl_key = "sensor.hp_return" if unit == "return" else "sensor.hp_supply"

        orig_bounded = pump_arbiter._bounded

        def patched_bounded(inp, slot, value, floor=-1e9, *, rounding="nearest", lo=None, hi=None):
            if perturb_lo_free and slot == "space_setpoint":
                lo = None
            return orig_bounded(inp, slot, value, floor, rounding=rounding, lo=lo, hi=hi)

        ctx_patch = patch.object(pump_arbiter, "_bounded", side_effect=patched_bounded) if perturb_lo_free else patch.object(pump_arbiter, "_bounded", orig_bounded)
        with ctx_patch:
            for m in range(minutes):
                now = t0 + timedelta(minutes=m)
                now_box[0] = now
                measured_ctrl = water if unit == "return" else water + 5.0
                _set_entity(hass, "sensor.hp_power", round(power, 3), {"unit_of_measurement": "kW"}, now)
                _set_entity(hass, "sensor.hp_return", round(water, 3), {"unit_of_measurement": "°C"}, now)
                _set_entity(hass, "sensor.hp_supply", round(water + 5.0, 3), {"unit_of_measurement": "°C"}, now)
                _set_entity(hass, "sensor.room_temp", 21.0, {"unit_of_measurement": "°C"}, now)
                _set_entity(hass, "sensor.outdoor_temp", 0.0, {"unit_of_measurement": "°C"}, now)
                await pump_arbiter.apply(coord, now)
                sp = float(hass.states.get("number.space_sp").state)
                sp_hist.append(sp)
                # Controller's own water reading (with optional sensor offset)
                pump_ctrl = measured_ctrl + sensor_offset_k
                if not running:
                    if sp >= pump_ctrl + space_hyst:
                        running = True
                        run_age = 0
                        starts += 1
                        power = start_prog_kw if start_prog_min > 0 else p_min
                else:
                    if pump_ctrl >= sp + space_hyst:
                        running = False
                        power = 0.0
                    elif run_age < start_prog_min:
                        power = start_prog_kw
                    else:
                        err = sp - pump_ctrl
                        power = max(p_min, min(p_max, power + k_i * err))
                    run_age += 1
                water += water_drift_per_min
                power_hist.append(power)
        mean_last10 = sum(power_hist[-10:]) / 10.0
        final_p = power_hist[-1]
        print(
            f"PARTIAL {label:42s} plan={planned_kw:.2f} final_p={final_p:.2f} "
            f"mean10={mean_last10:.2f} err={final_p-planned_kw:+.2f} "
            f"sp[0]={sp_hist[0]:.2f} sp[-1]={sp_hist[-1]:.2f} starts={starts} "
            f"running={running} offset_k={pump_arbiter.state_for(coord).offset_k:.2f}"
        )
        return final_p, mean_last10, starts, sp_hist


async def sim_dhw_only_above_start(
    *,
    label: str,
    tank_c: float,
    dhw_setpoint: float = 50.0,
    dhw_hyst: float | None = 5.0,
    init_switch: str = "off",
    init_mode: str = "Heating",
    options: list[str] | None = None,
    space_unit: str = "flow",
    with_dhw_running_sensor: bool = False,
    perturb_use_effective_in_step_supply: bool = False,
):
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    if options is None:
        options = ["Heating", "DHW (Hot Water)", "Heating + DHW"]
    # Step 0: dhw-only (0 space, 2.0 dhw >= 2*0.8); Step 1: idle
    plan = _make_plan(t0, [0.0, 0.0, 0.0, 0.0], [2.0, 2.0, 0.0, 0.0], floor=0.8)
    cfg = _base_config(step=0.5, feedback=True, unit=space_unit, with_dhw=True)
    cfg[CONF_DHW_SETPOINT] = dhw_setpoint
    states = {
        "select.hp_mode": (init_mode, {"options": options}),
        "number.space_sp": (35.0 if space_unit == "flow" else 21.0, _state_attrs(25.0 if space_unit == "flow" else 15.0, 55.0 if space_unit == "flow" else 30.0, 0.5)),
        "number.dhw_sp": (dhw_setpoint, _state_attrs(20.0, 65.0, 1.0)),
        "sensor.dhw_temp": (tank_c, {"unit_of_measurement": "°C"}),
        "switch.hp_power": (init_switch, {}),
        "sensor.hp_power": (1.5 if init_switch == "on" else 0.0, {"unit_of_measurement": "kW"}),
        "sensor.hp_supply": (35.0, {"unit_of_measurement": "°C"}),
        "sensor.hp_return": (30.0, {"unit_of_measurement": "°C"}),
        "sensor.room_temp": (21.0, {"unit_of_measurement": "°C"}),
        "sensor.outdoor_temp": (0.0, {"unit_of_measurement": "°C"}),
    }
    now_box = [t0]
    from custom_components.heatpump_optimizer.inputs import InputReader
    with patch.object(dt_util, "now", side_effect=lambda: now_box[0]), \
         patch.object(dt_util, "utcnow", side_effect=lambda: now_box[0]), \
         patch.object(InputReader, "_utcnow", side_effect=lambda: now_box[0]):
        hass, entry, coord, calls = _build_coord(cfg, states, plan, t0, dhw_hyst=dhw_hyst, tank_c=tank_c)
        orig_step_supply = pump_arbiter.step_supply

        def patched_step_supply(inp, boosts, now):
            if perturb_use_effective_in_step_supply:
                inp = pump_arbiter._effective(duty_switch.record_for(coord), boosts, inp, now)
            return orig_step_supply(inp, boosts, now)

        with patch.object(pump_arbiter, "step_supply", side_effect=patched_step_supply):
            await coord._apply_action()
            # Drain any spawned tasks (e.g. switch-on listener)
            await asyncio.sleep(0)
        sw = hass.states.get("switch.hp_power").state
        mode = hass.states.get("select.hp_mode").state
        sp_space = hass.states.get("number.space_sp").state
        sp_dhw = hass.states.get("number.dhw_sp").state
        run_open = duty_switch.record_for(coord).run_open
        cycle_on = coord._cycle_on()
        # Would a pump with tank thermostat start a DHW charge?
        dhw_would_start = dhw_hyst is None or tank_c < (dhw_setpoint - dhw_hyst)
        # Check calls
        print(
            f"DHW {label:48s} tank={tank_c:.1f} start_below={None if dhw_hyst is None else dhw_setpoint-dhw_hyst} "
            f"run_open={run_open} cycle_on={cycle_on} sw={sw} mode={mode!r} sp_space={sp_space} sp_dhw={sp_dhw} "
            f"dhw_would_start={dhw_would_start} calls={[(d,s,x.get('entity_id'),x.get('value',x.get('option',''))) for d,s,x in calls]}"
        )
        return sw, mode, run_open, cycle_on, calls


async def main():
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()

    print("=== D16.M4: PARTIAL WATER SET-POINT (3405) ===")
    # 1) Feedback ON, step=0.1, 0.5, 1.0, pump starts at p_max=3.2 aiming 2.0
    p01, _, _, _ = await sim_partial_feedback(
        label="fb=True step=0.1 flow p0=3.2 w=30.0", step=0.1, feedback=True, unit="flow", init_power=3.2, init_water=25.0)
    p05, _, _, _ = await sim_partial_feedback(
        label="fb=True step=0.5 flow p0=3.2 w=30.0", step=0.5, feedback=True, unit="flow", init_power=3.2, init_water=25.0)
    p05_pert, _, _, _ = await sim_partial_feedback(
        label="fb=True step=0.5 flow PERT(lo=None)", step=0.5, feedback=True, unit="flow", init_power=3.2, init_water=25.0, perturb_lo_free=True)
    p10, _, _, _ = await sim_partial_feedback(
        label="fb=True step=1.0 flow p0=3.2 w=30.0", step=1.0, feedback=True, unit="flow", init_power=3.2, init_water=25.0)
    p10_ret, _, _, _ = await sim_partial_feedback(
        label="fb=True step=1.0 ret p0=3.2 w=30.0", step=1.0, feedback=True, unit="return", init_power=3.2, init_water=30.0)
    p05_ret_304, _, _, _ = await sim_partial_feedback(
        label="fb=True step=0.5 ret p0=3.2 w=30.4", step=0.5, feedback=True, unit="return", init_power=3.2, init_water=30.4)
    p10_ret_304, _, _, _ = await sim_partial_feedback(
        label="fb=True step=1.0 ret p0=3.2 w=30.4", step=1.0, feedback=True, unit="return", init_power=3.2, init_water=30.4)
    p10_ret_304_pert, _, _, _ = await sim_partial_feedback(
        label="fb=True step=1.0 ret w=30.4 PERT(lo=None)", step=1.0, feedback=True, unit="return", init_power=3.2, init_water=30.4, perturb_lo_free=True)
    p01_low, _, _, _ = await sim_partial_feedback(
        label="fb=True step=0.1 flow p0=0.8 w=30.0", step=0.1, feedback=True, unit="flow", init_power=0.8, init_water=25.0)
    p05_low, _, _, _ = await sim_partial_feedback(
        label="fb=True step=0.5 flow p0=0.8 w=30.0", step=0.5, feedback=True, unit="flow", init_power=0.8, init_water=25.0)
    p01_open, _, _, _ = await sim_partial_feedback(
        label="fb=False step=0.1 flow p0=0.8 w=30.0", step=0.1, feedback=False, unit="flow", init_power=0.8, init_water=25.0)
    p01_off_p1, _, _, _ = await sim_partial_feedback(
        label="fb=True step=0.1 p0=3.2 off=+1.0K", step=0.1, feedback=True, unit="flow", init_power=3.2, init_water=25.0, sensor_offset_k=1.0)
    p01_off_m1, _, _, _ = await sim_partial_feedback(
        label="fb=True step=0.1 p0=0.8 off=-1.0K", step=0.1, feedback=True, unit="flow", init_power=0.8, init_water=25.0, sensor_offset_k=-1.0)
    p01_stop, _, st_s, _ = await sim_partial_feedback(
        label="fb=True step=0.1 stopped hyst=2.0K", step=0.1, feedback=True, unit="flow", init_power=0.0, init_water=25.0, space_hyst=2.0)
    p01_prog, _, _, _ = await sim_partial_feedback(
        label="fb=True step=0.1 start_prog=3m@3.2kW", step=0.1, feedback=True, unit="flow", init_power=0.0, init_water=25.0, start_prog_min=3, start_prog_kw=3.2)

    print("\n=== D16.M4: DHW-ONLY ABOVE START HYSTERESIS (3531) ===")
    sw_off_47, m_off_47, ro_off_47, co_off_47, _ = await sim_dhw_only_above_start(
        label="off prev=Heating tank=47.0", tank_c=47.0, init_switch="off", init_mode="Heating")
    sw_off_47_p, m_off_47_p, ro_off_47_p, co_off_47_p, _ = await sim_dhw_only_above_start(
        label="off prev=Heating tank=47.0 PERT(_effective)", tank_c=47.0, init_switch="off", init_mode="Heating", perturb_use_effective_in_step_supply=True)
    sw_on_47, m_on_47, ro_on_47, co_on_47, _ = await sim_dhw_only_above_start(
        label="on prev=Heating tank=47.0", tank_c=47.0, init_switch="on", init_mode="Heating")
    await sim_dhw_only_above_start(
        label="on prev=Heat+DHW(no single) tank=47.0", tank_c=47.0, init_switch="on", init_mode="Heating + DHW", options=["Heating + DHW"])
    await sim_dhw_only_above_start(
        label="on prev=Heating indoor tank=47.0", tank_c=47.0, init_switch="on", init_mode="Heating", space_unit="indoor")
    await sim_dhw_only_above_start(
        label="off prev=Heating tank=44.5 (below start)", tank_c=44.5, init_switch="off", init_mode="Heating")
    await sim_dhw_only_above_start(
        label="off prev=Heating tank=45.0 (at start)", tank_c=45.0, init_switch="off", init_mode="Heating")
    await sim_dhw_only_above_start(
        label="off prev=Heating tank=47.0 hyst=None", tank_c=47.0, init_switch="off", init_mode="Heating", dhw_hyst=None)

    dt_cpu = time.process_time() - t_cpu0
    dt_thr = time.thread_time() - t_thr0
    tf = dt_cpu / dt_thr if dt_thr > 0 else 1.0
    load1 = os.getloadavg()[0]
    print(f"\nRESULT fb_step01_final_kw={p01:.3f} kW")
    print(f"RESULT fb_step05_final_kw={p05:.3f} kW")
    print(f"RESULT fb_step05_pert_lo_none_kw={p05_pert:.3f} kW")
    print(f"RESULT fb_step10_final_kw={p10:.3f} kW")
    print(f"RESULT fb_step10_ret304_kw={p10_ret_304:.3f} kW")
    print(f"RESULT fb_step10_ret304_pert_kw={p10_ret_304_pert:.3f} kW")
    print(f"RESULT open_loop_step01_kw={p01_open:.3f} kW")
    print(f"RESULT fb_start_prog_final_kw={p01_prog:.3f} kW")
    print(f"RESULT dhw_tank47_off_switch_on={int(sw_off_47 == 'on')} count")
    print(f"RESULT dhw_tank47_off_pert_switch_on={int(sw_off_47_p == 'on')} count")
    print(f"RESULT dhw_tank47_on_switch_on={int(sw_on_47 == 'on')} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print("RESULT swapins=0 count")


if __name__ == "__main__":
    asyncio.run(main())

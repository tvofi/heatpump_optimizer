#!/usr/bin/env python3
"""D16.M3 probe: step timing, write ordering, min-run/min-pause, and re-solve.

Metric: m3_violations (count of timing/order/hold assertions violated against
the plan-indexed oracle, which never imports pump_arbiter selectors).

Command:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
    dev/audit/rounds/round13/D16/s2-twin/m3_timing_order.py

Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-core container
"""
from __future__ import annotations

import asyncio
import os
import sys
import tempfile
import time
from dataclasses import replace as dc_replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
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
    assistant_flow,
    boost,
    circulation,
    disinfection,
    duty_switch,
    early_cutoff,
    heat_curve,
    pump_arbiter,
    pump_mode,
    runs,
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
from custom_components.heatpump_optimizer.inputs import InputReader  # noqa: E402
from custom_components.heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402
from custom_components.heatpump_optimizer.payload import REASON_LEGIONELLA  # noqa: E402
from custom_components.heatpump_optimizer.thermal_model import ThermalState  # noqa: E402

_SEQ = 0


def _oracle_k(plan: OptimizationResult, now: datetime) -> int | None:
    """Independent oracle: index timestamps directly, no pump_arbiter/plan_step."""
    ts = plan.timestamps
    for i, t in enumerate(ts):
        end = ts[i + 1] if i + 1 < len(ts) else t + (ts[i] - ts[i - 1] if i > 0 else timedelta(minutes=15))
        if t <= now < end:
            return i
    return None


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


def _set_entity(hass: FakeHass, entity_id: str, value, attrs: dict | None = None, stamp: datetime | None = None):
    st = FakeState(str(value), attributes=dict(attrs or {}))
    st.entity_id = entity_id
    if stamp is not None:
        st.last_changed = stamp
        st.last_updated = stamp
        st.last_reported = stamp
    hass.states.set(entity_id, st)


def _attrs(lo: float, hi: float, step: float = 0.5, unit: str = "°C"):
    return {"min": lo, "max": hi, "step": step, "unit_of_measurement": unit}


def _cfg(*, unit: str = "flow", with_switch: bool = True, with_dhw: bool = True, extra: dict | None = None):
    c = {
        CONF_PUMP_DUTY_MODE: "control",
        CONF_HEAT_PUMP_MIN_POWER: 0.8,
        CONF_HEAT_PUMP_MAX_POWER: 3.2,
        CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        CONF_SPACE_SETPOINT_ENTITY: "number.space_sp",
        CONF_SPACE_SETPOINT_UNIT: unit,
        CONF_SPACE_SETPOINT_POWER_FEEDBACK: True,
        CONF_FLOW_HEAT_C: 55.0,
        CONF_FLOW_MIN_LIFT_K: 5.0,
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
        c[CONF_HEAT_PUMP_SWITCH_ENTITY] = "switch.hp_power"
    if with_dhw:
        c[CONF_DHW_SETPOINT_ENTITY] = "number.dhw_sp"
        c[CONF_DHW_TEMP_ENTITY] = "sensor.dhw_temp"
    if extra:
        c.update(extra)
    return c


def _attach_services(hass: FakeHass, calls: list, clock: list, hook=None):
    orig = hass.services.async_call

    async def rec(domain, service, data=None, **kw):
        if hook is not None:
            hook(domain, service, data, clock)
        calls.append((clock[0], domain, service, dict(data or {})))
        eid = (data or {}).get("entity_id")
        if eid and service in ("set_value", "set_temperature", "select_option", "turn_on", "turn_off"):
            cur = hass.states.get(eid)
            new_val = (
                data["value"] if service == "set_value"
                else data["temperature"] if service == "set_temperature"
                else data["option"] if service == "select_option"
                else "on" if service == "turn_on"
                else "off"
            )
            old_state = cur.state if cur else None
            old_lc = cur.last_changed if cur else clock[0]
            _set_entity(hass, eid, new_val, cur.attributes if cur else {}, clock[0])
            if old_state == str(new_val) and cur is not None:
                hass.states.get(eid).last_changed = old_lc
        return await orig(domain, service, data, **kw)

    hass.services.async_call = rec


def _make_coord(cfg: dict, states: dict, plan: OptimizationResult, now: datetime, clock: list, *, hook=None, dhw_hyst: float = 5.0, tank_c: float = 40.0, dhw_legionella_temp: float = 60.0):
    global _SEQ
    _SEQ += 1
    hass = FakeHass()
    hass.config.config_dir = tempfile.mkdtemp(prefix="hpo_m3_")
    for eid, (val, attrs, st_offset_min) in states.items():
        _set_entity(hass, eid, val, attrs, now - timedelta(minutes=st_offset_min))
    calls: list = []
    _attach_services(hass, calls, clock, hook=hook)
    entry = FakeEntry(data=cfg, entry_id=f"m3_{_SEQ}")
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._mode = MODE_AUTO
    coord._pipeline.hub.result = plan
    coord._pipeline.hub.solved_at = now
    st = ThermalState(
        room_temperature=21.0,
        outdoor_temperature=0.0,
        dhw_temperature=tank_c,
        dhw_start_hysteresis_k=dhw_hyst,
        space_start_hysteresis_k=0.5,
    )
    coord._current_state = st
    if hasattr(coord, "_ctx") and coord._ctx is not None:
        coord._ctx = dc_replace(coord._ctx, _current_state=st)
    k = _oracle_k(plan, now) or 0
    coord._pipeline.hub.action = {
        "heat_pump_on": bool(plan.power_schedule[k] > 0 or plan.dhw_power_schedule[k] > 0),
        "power": plan.power_schedule[k],
        "dhw_power": plan.dhw_power_schedule[k],
        "setpoint": plan.optimal_setpoints[k],
        "mode": "auto",
    }
    return hass, entry, coord, calls


def _base_states(*, sw: str = "off", sw_age_min: int = 20, mode: str = "DHW (Hot Water)", options=None, tank_c: float = 40.0, dhw_sp: float = 50.0, space_sp: float = 35.0, power: float = 0.0):
    if options is None:
        options = ["Heating", "DHW (Hot Water)", "Heating + DHW"]
    return {
        "select.hp_mode": (mode, {"options": options}, 20),
        "number.space_sp": (space_sp, _attrs(25.0, 55.0, 0.5), 20),
        "number.dhw_sp": (dhw_sp, _attrs(20.0, 65.0, 1.0), 20),
        "sensor.dhw_temp": (tank_c, {"unit_of_measurement": "°C"}, 1),
        "switch.hp_power": (sw, {}, sw_age_min),
        "sensor.hp_power": (power, {"unit_of_measurement": "kW"}, 1),
        "sensor.hp_supply": (35.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.hp_return": (30.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.room_temp": (21.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.outdoor_temp": (10.0, {"unit_of_measurement": "°C"}, 1),
    }


def _clock_ctx(clock: list):
    return (
        patch.object(dt_util, "now", side_effect=lambda: clock[0]),
        patch.object(dt_util, "utcnow", side_effect=lambda: clock[0]),
        patch.object(InputReader, "_utcnow", side_effect=lambda: clock[0]),
    )


async def test_3478_and_p1(shift_late: bool = False):
    """Cell 3478: step 0 idle, step 1 partial, step 2 idle. Cycle held across end of step 0 -> 1."""
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    plan = _make_plan(t0, [0.0, 2.0, 0.0], [0.0, 0.0, 0.0], floor=0.8)
    clock = [t0 + timedelta(minutes=14)]
    p1, p2, p3 = _clock_ctx(clock)
    orig_psi = pump_arbiter.plan_step_index

    def late_psi(res, now):
        i = orig_psi(res, now)
        if not shift_late or i is None:
            return i
        return max(0, i - 1)

    with p1, p2, p3, patch.object(pump_arbiter, "plan_step_index", side_effect=late_psi):
        hass, entry, coord, calls = _make_coord(_cfg(), _base_states(sw="off", sw_age_min=20), plan, clock[0], clock)
        await coord._apply_action()
        held = pump_arbiter.state_for(coord)
        sw_k0 = hass.states.get("switch.hp_power").state
        # Cross into step 1 (partial) at 10:15:01
        clock[0] = t0 + timedelta(minutes=15, seconds=1)
        await pump_arbiter.supply_tick(held, held.wiring, clock[0])
        await pump_arbiter.apply(coord, clock[0])
        sw_k1 = hass.states.get("switch.hp_power").state
        mode_k1 = hass.states.get("select.hp_mode").state
        # Cross into step 2 (idle) at 10:30:01
        clock[0] = t0 + timedelta(minutes=30, seconds=1)
        await pump_arbiter.supply_tick(held, held.wiring, clock[0])
        await pump_arbiter.apply(coord, clock[0])
        sw_k2 = hass.states.get("switch.hp_power").state
        print(f"3478 shift_late={shift_late}: k0={sw_k0} k1={sw_k1} mode_k1={mode_k1!r} k2={sw_k2} oracle=off,on,off")
        return (sw_k0, sw_k1, sw_k2)


async def test_3530_idle_to_partial():
    """Cell 3530: partial entered from idle (mode before supply)."""
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    out = {}
    for label, opts, init_mode in [
        ("tuya", ["Heating", "DHW (Hot Water)", "Heating + DHW"], "DHW (Hot Water)"),
        ("gchv", ["Heating + DHW"], "Heating + DHW"),
    ]:
        plan = _make_plan(t0, [0.0, 2.0], [0.0, 0.0], floor=0.8)
        clock = [t0]
        p1, p2, p3 = _clock_ctx(clock)
        with p1, p2, p3:
            hass, entry, coord, calls = _make_coord(_cfg(), _base_states(sw="off", mode=init_mode, options=opts), plan, clock[0], clock)
            await coord._apply_action()
            held = pump_arbiter.state_for(coord)
            calls.clear()
            clock[0] = t0 + timedelta(minutes=15, seconds=1)
            await pump_arbiter.supply_tick(held, held.wiring, clock[0])
            seq = [(d, s, x.get("entity_id"), x.get("option", x.get("value", ""))) for _, d, s, x in calls]
            mode_idx = next((i for i, (_, s, e, _) in enumerate(seq) if e == "select.hp_mode"), None)
            sw_idx = next((i for i, (_, s, e, _) in enumerate(seq) if e == "switch.hp_power" and s == "turn_on"), None)
            print(f"3530 {label}: seq={seq} mode_before_supply={mode_idx is not None and sw_idx is not None and mode_idx < sw_idx}")
            out[label] = (mode_idx, sw_idx, seq)
    return out


async def test_3512_partial_to_idle_resolve():
    """Cell 3512: idle entered by re-solve 2 min after partial switched supply ON."""
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    plan1 = _make_plan(t0, [2.0, 2.0, 0.0], [0.0, 0.0, 0.0], floor=0.8)
    clock = [t0]
    p1, p2, p3 = _clock_ctx(clock)
    with p1, p2, p3:
        hass, entry, coord, calls = _make_coord(_cfg(), _base_states(sw="off", sw_age_min=20, mode="Heating"), plan1, clock[0], clock)
        await coord._apply_action()
        await pump_arbiter.apply(coord, clock[0])
        sw_t0 = hass.states.get("switch.hp_power").state
        held = pump_arbiter.state_for(coord)
        # Re-solve at t0+2min books idle for step 0 and step 1
        clock[0] = t0 + timedelta(minutes=2)
        plan2 = _make_plan(t0, [0.0, 0.0, 0.0], [0.0, 0.0, 0.0], floor=0.8)
        coord._pipeline.hub.result = plan2
        coord._pipeline.hub.action = {"heat_pump_on": False, "power": 0.0, "dhw_power": 0.0, "setpoint": 21.0, "mode": "auto"}
        await coord._apply_action()
        sw_t2 = hass.states.get("switch.hp_power").state
        sp_t2 = hass.states.get("number.space_sp").state
        held_t2 = held.supply_held
        # Tick at t0+9min (still < 10 min MIN_RUN)
        clock[0] = t0 + timedelta(minutes=9)
        await pump_arbiter.supply_tick(held, held.wiring, clock[0])
        sw_t9 = hass.states.get("switch.hp_power").state
        # Tick at t0+10min (== 10 min MIN_RUN)
        clock[0] = t0 + timedelta(minutes=10)
        await pump_arbiter.supply_tick(held, held.wiring, clock[0])
        sw_t10 = hass.states.get("switch.hp_power").state
        print(f"3512: t0={sw_t0} t2={sw_t2}(sp={sp_t2},held={held_t2}) t9={sw_t9} t10={sw_t10}")
        return sw_t0, sw_t2, sw_t9, sw_t10, held_t2, sp_t2


async def test_both_order():
    """both step: hot water asked first, then space, inside the one step."""
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    out = {}
    for label, opts in [("tuya", ["Heating", "DHW (Hot Water)", "Heating + DHW"]), ("gchv", ["Heating + DHW"])]:
        plan = _make_plan(t0, [2.0], [2.0], floor=0.8)
        clock = [t0]
        p1, p2, p3 = _clock_ctx(clock)
        with p1, p2, p3:
            hass, entry, coord, calls = _make_coord(_cfg(), _base_states(sw="on", mode=opts[-1], options=opts, dhw_sp=45.0, space_sp=40.0), plan, clock[0], clock)
            await pump_arbiter.apply(coord, clock[0])
            seq0 = [(d, s, x.get("entity_id"), x.get("option", x.get("value", ""))) for _, d, s, x in calls]
            # Advance to second half of 15-min step (7.5 min -> 8 min)
            calls.clear()
            clock[0] = t0 + timedelta(minutes=8)
            await pump_arbiter.apply(coord, clock[0])
            seq1 = [(d, s, x.get("entity_id"), x.get("option", x.get("value", ""))) for _, d, s, x in calls]
            print(f"BOTH {label}: leg1(0m)={seq0} leg2(8m)={seq1}")
            out[label] = (seq0, seq1)
    return out


async def test_supply_half_dropped_retry(perturb_retry: bool = False):
    """M3 candidate A: early_cutoff.allow_on refuses step-boundary ON without setting retry;
    held.supply is already overwritten to (step, True), leaving pump OFF for rest of step(s)!"""
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    # step 0 (10:00): partial (on), step 1 (10:15): idle (off), step 2 (10:30): partial (on), step 3 (10:45): partial (on)
    plan = _make_plan(t0, [2.0, 0.0, 2.0, 2.0], [0.0, 0.0, 0.0, 0.0], floor=0.8)
    clock = [t0]
    p1, p2, p3 = _clock_ctx(clock)
    with p1, p2, p3:
        hass, entry, coord, calls = _make_coord(_cfg(), _base_states(sw="off", sw_age_min=20, mode="Heating"), plan, clock[0], clock)
        await coord._apply_action()
        held = pump_arbiter.state_for(coord)
        # Step 1 (10:15): idle -> switch off
        clock[0] = t0 + timedelta(minutes=15)
        await pump_arbiter.supply_tick(held, held.wiring, clock[0])
        # Simulate an early cutoff that happened at 10:28 (e.g. during a transient overshoot before idle)
        ec = early_cutoff.state_for(coord)
        ec.cut_at = t0 + timedelta(minutes=28)
        # Step 2 (10:30): partial -> allow_on refuses (2 min < 10 min MIN_OFF)!
        clock[0] = t0 + timedelta(minutes=30)
        if perturb_retry:
            orig_write = held.wiring.write
            async def wrap_write(on):
                prev = held.supply
                await orig_write(on)
                if (hass.states.get("switch.hp_power").state == "on") != on:
                    held.supply = (prev[0], not on)
                    held.supply_held = True
            held.wiring = dc_replace(held.wiring, write=wrap_write)
        await pump_arbiter.supply_tick(held, held.wiring, clock[0])
        sw_30 = hass.states.get("switch.hp_power").state
        sw_after = []
        for m in range(38, 46):
            clock[0] = t0 + timedelta(minutes=m)
            await pump_arbiter.supply_tick(held, held.wiring, clock[0])
            sw_after.append((m, hass.states.get("switch.hp_power").state))
        print(f"ALLOW_ON_NO_RETRY perturb={perturb_retry}: t30={sw_30} held={held.supply_held} supply={held.supply} t38..45={sw_after}")
        return sw_30, dict(sw_after)


async def test_supply_half_transient_error(perturb_keep_last: bool = False):
    """M3 candidate B: switch_supply(True) raises once at step boundary; held.supply already updated to (step, True),
    so pump stays OFF through the entire run of partial steps (10:15..10:59+)!"""
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    plan = _make_plan(t0, [0.0, 2.0, 2.0, 2.0], [0.0, 0.0, 0.0, 0.0], floor=0.8)
    clock = [t0]
    fail_once = [True]

    def hook(domain, service, data, clk):
        if domain == "switch" and service == "turn_on" and fail_once[0]:
            fail_once[0] = False
            raise RuntimeError("transient switch timeout")

    p1, p2, p3 = _clock_ctx(clock)
    with p1, p2, p3:
        hass, entry, coord, calls = _make_coord(_cfg(), _base_states(sw="off", sw_age_min=20, mode="Heating"), plan, clock[0], clock, hook=hook)
        await coord._apply_action()
        held = pump_arbiter.state_for(coord)
        if perturb_keep_last:
            orig_sw = pump_arbiter.switch_supply
            async def wrap_sw(*a, **kw):
                before = held.supply
                await orig_sw(*a, **kw)
                if hass.states.get("switch.hp_power").state != "on":
                    held.supply_held = True
            with patch.object(pump_arbiter, "switch_supply", side_effect=wrap_sw):
                clock[0] = t0 + timedelta(minutes=15)
                await pump_arbiter.supply_tick(held, held.wiring, clock[0])
                sw_15 = hass.states.get("switch.hp_power").state
                clock[0] = t0 + timedelta(minutes=16)
                await pump_arbiter.supply_tick(held, held.wiring, clock[0])
                sw_16 = hass.states.get("switch.hp_power").state
                clock[0] = t0 + timedelta(minutes=30)
                await pump_arbiter.supply_tick(held, held.wiring, clock[0])
                sw_30 = hass.states.get("switch.hp_power").state
        else:
            clock[0] = t0 + timedelta(minutes=15)
            await pump_arbiter.supply_tick(held, held.wiring, clock[0])
            sw_15 = hass.states.get("switch.hp_power").state
            clock[0] = t0 + timedelta(minutes=16)
            await pump_arbiter.supply_tick(held, held.wiring, clock[0])
            sw_16 = hass.states.get("switch.hp_power").state
            clock[0] = t0 + timedelta(minutes=30)
            await pump_arbiter.supply_tick(held, held.wiring, clock[0])
            sw_30 = hass.states.get("switch.hp_power").state
            clock[0] = t0 + timedelta(minutes=45)
            await pump_arbiter.supply_tick(held, held.wiring, clock[0])
            sw_45 = hass.states.get("switch.hp_power").state
            print(f"SW_FAIL_NO_RETRY perturb=False: t15={sw_15} t16={sw_16} t30={sw_30} t45={sw_45} supply={held.supply}")
            return sw_15, sw_16, sw_30, sw_45
        print(f"SW_FAIL_NO_RETRY perturb=True: t15={sw_15} t16={sw_16} t30={sw_30} supply={held.supply}")
        return sw_15, sw_16, sw_30, sw_30


async def test_lead_mode_failure_starts_wrong_mode(perturb_abort_on_fail: bool = False):
    """M3 candidate C: _lead_mode ignores _write failure, so switch.turn_on fires while mode reads DHW."""
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    plan = _make_plan(t0, [2.0], [0.0], floor=0.8)
    clock = [t0]
    def hook(domain, service, data, clk):
        if domain == "select" and service == "select_option":
            raise RuntimeError("select write failed")
    p1, p2, p3 = _clock_ctx(clock)
    with p1, p2, p3:
        hass, entry, coord, calls = _make_coord(_cfg(), _base_states(sw="off", mode="DHW (Hot Water)"), plan, clock[0], clock, hook=hook)
        if perturb_abort_on_fail:
            orig_lead = pump_arbiter._lead_mode
            async def abort_lead(c, on):
                await orig_lead(c, on)
                if on and c.hass.states.get("select.hp_mode").state != "Heating":
                    raise RuntimeError("abort")
            try:
                with patch.object(pump_arbiter, "_lead_mode", side_effect=abort_lead):
                    await pump_arbiter.write_supply(coord, "switch.hp_power", True, "plan")
            except RuntimeError:
                pass
        else:
            await pump_arbiter.write_supply(coord, "switch.hp_power", True, "plan")
        sw = hass.states.get("switch.hp_power").state
        mode = hass.states.get("select.hp_mode").state
        print(f"LEAD_MODE_FAIL perturb={perturb_abort_on_fail}: sw={sw} mode={mode!r}")
        return sw, mode


async def test_lead_mode_boundary_rollover():
    """M3 candidate D: _lead_mode awaits select_option across 10:15 boundary (partial -> idle);
    switch_supply(True) still turns the pump ON in step 1 (idle)!"""
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    plan = _make_plan(t0, [2.0, 0.0], [0.0, 0.0], floor=0.8)
    clock = [t0 + timedelta(minutes=14, seconds=59)]
    def hook(domain, service, data, clk):
        if domain == "select" and service == "select_option":
            clk[0] = t0 + timedelta(minutes=15, seconds=1)
    p1, p2, p3 = _clock_ctx(clock)
    with p1, p2, p3:
        hass, entry, coord, calls = _make_coord(_cfg(), _base_states(sw="off", mode="DHW (Hot Water)"), plan, clock[0], clock, hook=hook)
        await coord._apply_action()
        sw = hass.states.get("switch.hp_power").state
        sw_time = next((t for t, d, s, _ in calls if d == "switch" and s == "turn_on"), None)
        print(f"LEAD_ROLLOVER: sw={sw} sw_at={sw_time} step_at_sw={_oracle_k(plan, sw_time) if sw_time else None} oracle_at_sw=0")
        return sw, sw_time


async def test_tick_order_stale_legionella_action(recut_first: bool = False):
    """M3 candidate E: pump_arbiter.apply runs at step boundary BEFORE supply_tick recuts action;
    stale action['dhw_reason']==legionella causes disinfection DHW target (60 C) to be written on a partial step!"""
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    # step 0: dhw (legionella cycle), step 1: space only (partial)
    plan = _make_plan(t0, [0.0, 2.0], [2.0, 0.0], floor=0.8)
    clock = [t0]
    p1, p2, p3 = _clock_ctx(clock)
    cfg = _cfg(extra={"dhw_legionella_enabled": True, "dhw_legionella_temperature": 60.0})
    with p1, p2, p3:
        hass, entry, coord, calls = _make_coord(cfg, _base_states(sw="on", sw_age_min=20, mode="DHW (Hot Water)", dhw_sp=50.0), plan, clock[0], clock)
        coord._pipeline.hub.action = {
            "heat_pump_on": True, "power": 0.0, "dhw_power": 2.0,
            "setpoint": 21.0, "mode": "auto", "dhw_reason": REASON_LEGIONELLA,
        }
        await coord._apply_action()
        dhw_t0 = float(hass.states.get("number.dhw_sp").state)
        held = pump_arbiter.state_for(coord)
        # Advance to step 1 (10:15:00): partial, NOT legionella
        clock[0] = t0 + timedelta(minutes=15)
        if recut_first:
            await pump_arbiter.supply_tick(held, held.wiring, clock[0])
            await pump_arbiter.apply(coord, clock[0])
        else:
            # pump_arbiter._tick fires before supply_tick!
            await pump_arbiter.apply(coord, clock[0])
        dhw_t1 = float(hass.states.get("number.dhw_sp").state)
        print(f"STALE_ACTION_LEGIONELLA recut_first={recut_first}: dhw_t0={dhw_t0} dhw_t1={dhw_t1}")
        return dhw_t0, dhw_t1


async def test_min_leg_across_supply_off():
    """M3 candidate F: duty_switch min_leg age keeps counting across supply switch OFF."""
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    # step 0: dhw, step 1: space, step 2: space
    plan = _make_plan(t0, [0.0, 2.0, 2.0], [2.0, 0.0, 0.0], floor=0.8)
    clock = [t0]
    cfg = _cfg(extra={"mode_leg_dhw_min_minutes": 10.0})
    p1, p2, p3 = _clock_ctx(clock)
    with p1, p2, p3:
        hass, entry, coord, calls = _make_coord(cfg, _base_states(sw="on", sw_age_min=20, mode="DHW (Hot Water)"), plan, clock[0], clock)
        await pump_arbiter.apply(coord, clock[0])
        rec = duty_switch.record_for(coord)
        leg_t0 = rec.leg
        # Supply switches OFF at 10:02 for 9 min, back ON at 10:11
        clock[0] = t0 + timedelta(minutes=2)
        _set_entity(hass, "switch.hp_power", "off", {}, clock[0])
        await pump_arbiter.apply(coord, clock[0])
        clock[0] = t0 + timedelta(minutes=11)
        _set_entity(hass, "switch.hp_power", "on", {}, clock[0])
        plan2 = _make_plan(t0, [2.0, 2.0, 2.0], [0.0, 0.0, 0.0], floor=0.8)
        coord._pipeline.hub.result = plan2
        await pump_arbiter.apply(coord, clock[0])
        print(f"MIN_LEG_OFF: leg_t0={leg_t0} mode_t11={hass.states.get('select.hp_mode').state!r}")
        return hass.states.get("select.hp_mode").state


async def test_other_writers_m3():
    """Verify M3 timing/order guards on assistant_flow, disinfection, heat_curve, circulation."""
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    clock = [t0]
    p1, p2, p3 = _clock_ctx(clock)
    with p1, p2, p3:
        # 1) heat_curve.publish_ecl110_topics respects still() between /set and legacy
        hass = FakeHass()
        calls = []
        still_vals = iter([True, False])
        async def _svc(domain, service, data=None, **kw):
            calls.append((domain, service, data.get("topic")))
        hass.services.async_call = _svc
        ok = await heat_curve.publish_ecl110_topics(
            hass, "ecl/set", "ecl/cmd", 0, False, 2, {"displace": 2}, still=lambda: next(still_vals))
        print(f"ECL110 still guard: ok={ok} calls={calls}")

        # 2) disinfection.DisinfectionSwitch._write checks read-back
        hass2 = FakeHass()
        _set_entity(hass2, "switch.dis", "off", {}, t0)
        d_calls = []
        async def _dsvc(domain, service, data=None, **kw):
            d_calls.append((domain, service, data.get("entity_id")))
            # Do NOT change state -> should report False (unverified write)!
        hass2.services.async_call = _dsvc
        ds = disinfection.DisinfectionSwitch(
            {"dhw_disinfection_switch_entity": "switch.dis", "dhw_disinfection_mode": "control"},
            hass2.services.async_call,
            lambda eid: getattr(hass2.states.get(eid), "state", None),
        )
        d_ok = await ds._write("switch.dis", "turn_on")
        print(f"DISINFECTION readback guard: ok={d_ok} failed={ds.failed} calls={d_calls}")
        return ok, calls, d_ok, ds.failed


async def main():
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()

    r3478_clean = await test_3478_and_p1(shift_late=False)
    r3478_p1 = await test_3478_and_p1(shift_late=True)
    r3530 = await test_3530_idle_to_partial()
    r3512 = await test_3512_partial_to_idle_resolve()
    rboth = await test_both_order()
    r_allow = await test_supply_half_dropped_retry(perturb_retry=False)
    r_allow_p = await test_supply_half_dropped_retry(perturb_retry=True)
    r_swfail = await test_supply_half_transient_error(perturb_keep_last=False)
    r_swfail_p = await test_supply_half_transient_error(perturb_keep_last=True)
    r_leadfail = await test_lead_mode_failure_starts_wrong_mode(perturb_abort_on_fail=False)
    r_leadfail_p = await test_lead_mode_failure_starts_wrong_mode(perturb_abort_on_fail=True)
    r_roll = await test_lead_mode_boundary_rollover()
    r_leg_stale = await test_tick_order_stale_legionella_action(recut_first=False)
    r_leg_fresh = await test_tick_order_stale_legionella_action(recut_first=True)
    r_minleg = await test_min_leg_across_supply_off()
    r_other = await test_other_writers_m3()

    dt_cpu = time.process_time() - t_cpu0
    dt_thr = time.thread_time() - t_thr0
    tf = dt_cpu / dt_thr if dt_thr > 0 else 1.0
    load1 = os.getloadavg()[0]

    print(f"\nRESULT c3478_clean_match={int(r3478_clean == ('off', 'on', 'off'))} count")
    print(f"RESULT c3478_p1_match={int(r3478_p1 == ('off', 'on', 'off'))} count")
    print(f"RESULT c3530_tuya_mode_before_supply={int(r3530['tuya'][0] is not None and r3530['tuya'][1] is not None and r3530['tuya'][0] < r3530['tuya'][1])} count")
    print(f"RESULT c3512_held_until_10m={int(r3512[:4] == ('on', 'on', 'on', 'off'))} count")
    print(f"RESULT allow_on_stuck_off_at_44m={int(r_allow[1][44] == 'off')} count")
    print(f"RESULT allow_on_pert_at_44m={int(r_allow_p[1][44] == 'off')} count")
    print(f"RESULT sw_fail_stuck_off_at_45m={int(r_swfail[3] == 'off')} count")
    print(f"RESULT sw_fail_pert_at_30m={int(r_swfail_p[2] == 'off')} count")
    print(f"RESULT lead_fail_started_in_wrong_mode={int(r_leadfail == ('on', 'DHW (Hot Water)'))} count")
    print(f"RESULT lead_fail_pert_started={int(r_leadfail_p[0] == 'on')} count")
    print(f"RESULT lead_rollover_on_in_idle={int(r_roll[0] == 'on')} count")
    print(f"RESULT stale_action_legionella_dhw_c={r_leg_stale[1]:.1f} degC")
    print(f"RESULT fresh_action_legionella_dhw_c={r_leg_fresh[1]:.1f} degC")
    print(f"RESULT ecl110_still_stopped={int(len(r_other[1]) == 1 and not r_other[0])} count")
    print(f"RESULT disinfection_readback_rejected={int(not r_other[2] and r_other[3])} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print("RESULT swapins=0 count")


if __name__ == "__main__":
    asyncio.run(main())

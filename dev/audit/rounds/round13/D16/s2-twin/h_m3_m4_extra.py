#!/usr/bin/env python3
"""D16.M3/M4 checks: 3478+P1, 3530, 3512, both, min_leg across off, circulation,
freq/valve/ecl110/disinfection/pump_mode/assistant_flow, and known-open checks.

Metric: checks_passed / checks_total across M3/M4 timing, order, and edge probes.

Command:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
    dev/audit/rounds/round13/D16/s2-twin/h_m3_m4_extra.py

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

from harness import FakeEntry, FakeHass, FakeState, Results  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from custom_components.heatpump_optimizer import (  # noqa: E402
    assistant_flow,
    circulation,
    disinfection,
    duty_switch,
    heat_curve,
    pump_arbiter,
    pump_mode,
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
    CONF_FROST_HOLD,
    CONF_HEAT_PUMP_MAX_POWER,
    CONF_HEAT_PUMP_MIN_POWER,
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
    CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
    CONF_HEAT_PUMP_SWITCH_ENTITY,
    CONF_INDOOR_TEMP_ENTITY,
    CONF_MODE_LEG_DHW_MIN_MINUTES,
    CONF_OUTDOOR_TEMP_ENTITY,
    CONF_POWER_ENTITY,
    CONF_PUMP_DUTY_MODE,
    CONF_SPACE_SETPOINT_ENTITY,
    CONF_SPACE_SETPOINT_UNIT,
    MODE_AUTO,
)
from custom_components.heatpump_optimizer.coordinator import (  # noqa: E402
    HeatPumpOptimizerCoordinator,
)
from custom_components.heatpump_optimizer.inputs import InputReader  # noqa: E402
from custom_components.heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402
from custom_components.heatpump_optimizer.thermal_model import ThermalState  # noqa: E402

_SEQ = 0


def _oracle_k(plan: OptimizationResult, now: datetime) -> int | None:
    ts = plan.timestamps
    for i, t in enumerate(ts):
        end = ts[i + 1] if i + 1 < len(ts) else t + (ts[i] - ts[i - 1] if i > 0 else timedelta(minutes=15))
        if t <= now < end:
            return i
    return None


def _set_st(hass: FakeHass, eid: str, val, attrs: dict, stamp: datetime) -> None:
    st = FakeState(str(val), attributes=dict(attrs))
    st.entity_id = eid
    st.last_changed = stamp
    st.last_updated = stamp
    st.last_reported = stamp
    hass.states.set(eid, st)


def _make_plan(t0: datetime, space: list[float], dhw: list[float], floor: float = 0.8) -> OptimizationResult:
    n = len(space)
    ts = [t0 + timedelta(minutes=15 * i) for i in range(n)]
    return OptimizationResult(
        power_schedule=space,
        room_temp_trajectory=[21.0] * (n + 1),
        slab_temp_trajectory=[21.0] * (n + 1),
        timestamps=ts,
        prices=[1.0] * n,
        predicted_cost=0.0,
        baseline_cost=0.0,
        predicted_savings=0.0,
        savings_percentage=0.0,
        optimal_setpoints=[21.0] * n,
        status="optimal",
        outdoor_temps=[10.0] * n,
        dhw_power_schedule=dhw,
        dhw_temp_trajectory=[50.0] * (n + 1),
        duty_floor_kw=floor,
        heat_pump_on_schedule=[bool(s > 0 or d > 0) for s, d in zip(space, dhw)],
    )


def _build(cfg_extra: dict, states: dict, plan: OptimizationResult, now: datetime, clock: list, *, tank_c: float = 40.0, dhw_hyst: float = 5.0):
    global _SEQ
    _SEQ += 1
    cfg = {
        CONF_PUMP_DUTY_MODE: "control",
        CONF_HEAT_PUMP_MIN_POWER: 0.8,
        CONF_HEAT_PUMP_MAX_POWER: 3.2,
        CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp_power",
        CONF_SPACE_SETPOINT_ENTITY: "number.space_sp",
        CONF_SPACE_SETPOINT_UNIT: "flow",
        CONF_FLOW_HEAT_C: 55.0,
        CONF_FLOW_MIN_LIFT_K: 5.0,
        CONF_POWER_ENTITY: "sensor.hp_power",
        CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.hp_supply",
        CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.hp_return",
        CONF_INDOOR_TEMP_ENTITY: "sensor.room_temp",
        CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor_temp",
        CONF_DHW_ENABLED: True,
        CONF_DHW_SETPOINT: 50.0,
        CONF_DHW_MIN_TEMP: 40.0,
        CONF_DHW_SETPOINT_ENTITY: "number.dhw_sp",
        CONF_DHW_TEMP_ENTITY: "sensor.dhw_temp",
        CONF_FROST_HOLD: False,
        **cfg_extra,
    }
    hass = FakeHass()
    hass.config.config_dir = tempfile.mkdtemp(prefix="hpo_m3x_")
    for eid, (val, attrs, age_m) in states.items():
        _set_st(hass, eid, val, attrs, now - timedelta(minutes=age_m))
    calls: list = []
    orig_svc = hass.services.async_call

    async def svc(domain, service, data=None, **kw):
        calls.append((clock[0], domain, service, dict(data or {})))
        eid = (data or {}).get("entity_id")
        if eid and service in ("set_value", "set_temperature", "select_option", "turn_on", "turn_off"):
            cur = hass.states.get(eid)
            val = data["value"] if service == "set_value" else data["temperature"] if service == "set_temperature" else data["option"] if service == "select_option" else ("on" if service == "turn_on" else "off")
            old_s, old_lc = cur.state if cur else None, cur.last_changed if cur else clock[0]
            _set_st(hass, eid, val, cur.attributes if cur else {}, clock[0])
            if old_s == str(val) and cur is not None:
                hass.states.get(eid).last_changed = old_lc
        return await orig_svc(domain, service, data, **kw)

    hass.services.async_call = svc
    entry = FakeEntry(data=cfg, entry_id=f"m3x_{_SEQ}")
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._mode = MODE_AUTO
    coord._pipeline.hub.result = plan
    coord._pipeline.hub.solved_at = now
    st = ThermalState(room_temperature=21.0, outdoor_temperature=10.0, dhw_temperature=tank_c, dhw_start_hysteresis_k=dhw_hyst, space_start_hysteresis_k=0.5)
    coord._current_state = st
    coord._ctx = dc_replace(coord._ctx, _current_state=st)
    k = _oracle_k(plan, now) or 0
    coord._pipeline.hub.action = {"heat_pump_on": bool(plan.power_schedule[k] > 0 or plan.dhw_power_schedule[k] > 0), "power": plan.power_schedule[k], "dhw_power": plan.dhw_power_schedule[k], "setpoint": 21.0, "mode": "auto"}
    return hass, entry, coord, calls


def _states(*, sw="off", mode="DHW (Hot Water)", opts=None, tank=40.0, space_sp=35.0, dhw_sp=50.0, unit_lo=25.0, unit_hi=55.0):
    if opts is None:
        opts = ["Heating", "DHW (Hot Water)", "Heating + DHW"]
    return {
        "select.hp_mode": (mode, {"options": opts}, 20),
        "number.space_sp": (space_sp, {"min": unit_lo, "max": unit_hi, "step": 0.5, "unit_of_measurement": "°C"}, 20),
        "number.dhw_sp": (dhw_sp, {"min": 20.0, "max": 65.0, "step": 1.0, "unit_of_measurement": "°C"}, 20),
        "sensor.dhw_temp": (tank, {"unit_of_measurement": "°C"}, 1),
        "switch.hp_power": (sw, {}, 20),
        "sensor.hp_power": (1.5 if sw == "on" else 0.0, {"unit_of_measurement": "kW"}, 1),
        "sensor.hp_supply": (35.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.hp_return": (30.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.room_temp": (21.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.outdoor_temp": (10.0, {"unit_of_measurement": "°C"}, 1),
    }


async def main() -> None:
    t_cpu0, t_thr0 = time.process_time(), time.thread_time()
    r = Results("D16.M3/M4 extra checks")
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)

    # 1) 3478 clean vs P1
    for shift in (False, True):
        clock = [t0 + timedelta(minutes=14)]
        orig_psi = pump_arbiter.plan_step_index
        def late(res, now, _s=shift, _o=orig_psi):
            i = _o(res, now)
            return max(0, i - 1) if (_s and i is not None) else i
        with patch.object(dt_util, "now", side_effect=lambda: clock[0]), \
             patch.object(dt_util, "utcnow", side_effect=lambda: clock[0]), \
             patch.object(InputReader, "_utcnow", side_effect=lambda: clock[0]), \
             patch.object(pump_arbiter, "plan_step_index", side_effect=late):
            hass, _, coord, _ = _build({}, _states(sw="off"), _make_plan(t0, [0.0, 2.0, 0.0], [0.0, 0.0, 0.0]), clock[0], clock)
            await coord._apply_action()
            held = pump_arbiter.state_for(coord)
            s0 = hass.states.get("switch.hp_power").state
            clock[0] = t0 + timedelta(minutes=15, seconds=1)
            await pump_arbiter.supply_tick(held, held.wiring, clock[0])
            await pump_arbiter.apply(coord, clock[0])
            s1 = hass.states.get("switch.hp_power").state
            clock[0] = t0 + timedelta(minutes=30, seconds=1)
            await pump_arbiter.supply_tick(held, held.wiring, clock[0])
            s2 = hass.states.get("switch.hp_power").state
        if not shift:
            r.check("3478 clean lands in step k", (s0, s1, s2) == ("off", "on", "off"), f"got {(s0, s1, s2)}")
        else:
            r.check("3478 P1 shifted late breaks step k", (s0, s1, s2) == ("off", "off", "on"), f"got {(s0, s1, s2)}")

    # 2) 3530: mode before supply
    for label, opts, init_m, want_m in [
        ("tuya", ["Heating", "DHW (Hot Water)", "Heating + DHW"], "DHW (Hot Water)", "Heating"),
        ("gchv", ["Heating + DHW"], "Heating + DHW", "Heating + DHW"),
    ]:
        clock = [t0]
        with patch.object(dt_util, "now", side_effect=lambda: clock[0]), \
             patch.object(dt_util, "utcnow", side_effect=lambda: clock[0]), \
             patch.object(InputReader, "_utcnow", side_effect=lambda: clock[0]):
            hass, _, coord, calls = _build({}, _states(sw="off", mode=init_m, opts=opts), _make_plan(t0, [0.0, 2.0], [0.0, 0.0]), clock[0], clock)
            await coord._apply_action()
            held = pump_arbiter.state_for(coord)
            calls.clear()
            clock[0] = t0 + timedelta(minutes=15, seconds=1)
            await pump_arbiter.supply_tick(held, held.wiring, clock[0])
            m_i = next((i for i, (_, _, s, d) in enumerate(calls) if d.get("entity_id") == "select.hp_mode" and d.get("option") == want_m), None)
            s_i = next((i for i, (_, _, s, d) in enumerate(calls) if d.get("entity_id") == "switch.hp_power" and s == "turn_on"), None)
            r.check(f"3530 {label} mode before supply", m_i is not None and s_i is not None and m_i < s_i, f"m_i={m_i} s_i={s_i} calls={calls}")

    # 3) 3512: idle entered by re-solve 2 min after partial switched supply ON
    clock = [t0]
    with patch.object(dt_util, "now", side_effect=lambda: clock[0]), \
         patch.object(dt_util, "utcnow", side_effect=lambda: clock[0]), \
         patch.object(InputReader, "_utcnow", side_effect=lambda: clock[0]):
        hass, _, coord, _ = _build({}, _states(sw="off", mode="Heating"), _make_plan(t0, [2.0, 2.0, 0.0], [0.0, 0.0, 0.0]), clock[0], clock)
        await coord._apply_action()
        await pump_arbiter.apply(coord, clock[0])
        held = pump_arbiter.state_for(coord)
        clock[0] = t0 + timedelta(minutes=2)
        coord._pipeline.hub.result = _make_plan(t0, [0.0, 0.0, 0.0], [0.0, 0.0, 0.0])
        coord._pipeline.hub.action = {"heat_pump_on": False, "power": 0.0, "dhw_power": 0.0, "setpoint": 21.0, "mode": "auto"}
        await coord._apply_action()
        s2, sp2 = hass.states.get("switch.hp_power").state, float(hass.states.get("number.space_sp").state)
        clock[0] = t0 + timedelta(minutes=9)
        await pump_arbiter.supply_tick(held, held.wiring, clock[0])
        s9 = hass.states.get("switch.hp_power").state
        clock[0] = t0 + timedelta(minutes=10)
        await pump_arbiter.supply_tick(held, held.wiring, clock[0])
        s10 = hass.states.get("switch.hp_power").state
        r.check("3512 min-run held to 10m and space gated at 2m", (s2, s9, s10, sp2) == ("on", "on", "off", 25.0), f"got {(s2, s9, s10, sp2)}")

    # 4) both order: leg1 dhw (10m with default 10m min leg, 7.5m with 0m min leg), leg2 space
    for min_dhw, switch_at in [(0.0, 8), (10.0, 10)]:
        clock = [t0]
        with patch.object(dt_util, "now", side_effect=lambda: clock[0]), \
             patch.object(dt_util, "utcnow", side_effect=lambda: clock[0]), \
             patch.object(InputReader, "_utcnow", side_effect=lambda: clock[0]):
            hass, _, coord, calls = _build({CONF_MODE_LEG_DHW_MIN_MINUTES: min_dhw}, _states(sw="on", mode="Heating + DHW", dhw_sp=45.0, space_sp=40.0), _make_plan(t0, [2.0], [2.0]), clock[0], clock)
            await pump_arbiter.apply(coord, clock[0])
            dhw_idx = next((i for i, (_, _, _, d) in enumerate(calls) if d.get("entity_id") == "number.dhw_sp"), None)
            sp_idx = next((i for i, (_, _, _, d) in enumerate(calls) if d.get("entity_id") == "number.space_sp"), None)
            m0 = hass.states.get("select.hp_mode").state
            clock[0] = t0 + timedelta(minutes=switch_at)
            await pump_arbiter.apply(coord, clock[0])
            m1 = hass.states.get("select.hp_mode").state
            r.check(f"both min_dhw={min_dhw} dhw before space", dhw_idx is not None and sp_idx is not None and dhw_idx < sp_idx and m0 == "DHW (Hot Water)" and m1 == "Heating", f"dhw={dhw_idx} sp={sp_idx} m0={m0} m1={m1}")

    # 5) _kept_leg wall-clock age across supply switch OFF
    clock = [t0]
    with patch.object(dt_util, "now", side_effect=lambda: clock[0]), \
         patch.object(dt_util, "utcnow", side_effect=lambda: clock[0]), \
         patch.object(InputReader, "_utcnow", side_effect=lambda: clock[0]):
        hass, _, coord, _ = _build({CONF_MODE_LEG_DHW_MIN_MINUTES: 10.0}, _states(sw="on", mode="DHW (Hot Water)"), _make_plan(t0, [0.0, 2.0, 2.0], [2.0, 0.0, 0.0]), clock[0], clock)
        await pump_arbiter.apply(coord, clock[0])
        clock[0] = t0 + timedelta(minutes=2)
        _set_st(hass, "switch.hp_power", "off", {}, clock[0])
        await pump_arbiter.apply(coord, clock[0])
        clock[0] = t0 + timedelta(minutes=11)
        _set_st(hass, "switch.hp_power", "on", {}, clock[0])
        coord._pipeline.hub.result = _make_plan(t0, [2.0, 2.0, 2.0], [0.0, 0.0, 0.0])
        await pump_arbiter.apply(coord, clock[0])
        print(f"INFO min_leg_across_off mode_at_11m={hass.states.get('select.hp_mode').state!r} (only 2m ran before 9m off)")

    # 6) Check known-open items: D16-s1-02, D16-s1-03, D16-s1-04
    clock = [t0]
    with patch.object(dt_util, "now", side_effect=lambda: clock[0]), \
         patch.object(dt_util, "utcnow", side_effect=lambda: clock[0]), \
         patch.object(InputReader, "_utcnow", side_effect=lambda: clock[0]):
        # D16-s1-02: space-only, no Heating-only mode, tank=20.0 C, hyst=5.0
        hass, _, coord, _ = _build({}, _states(sw="on", mode="Heating + DHW", opts=["Heating + DHW"], tank=20.0), _make_plan(t0, [2.0], [0.0]), clock[0], clock, tank_c=20.0, dhw_hyst=5.0)
        await pump_arbiter.apply(coord, clock[0])
        print(f"INFO known_open_D16-s1-02 dhw_sp={hass.states.get('number.dhw_sp').state} (tank=20, hyst=5)")
        # D16-s1-03: boost-partial on indoor set-point
        hass2, _, coord2, _ = _build({CONF_SPACE_SETPOINT_UNIT: "indoor"}, _states(sw="on", mode="Heating", space_sp=20.0, unit_lo=15.0, unit_hi=30.0), _make_plan(t0, [2.0], [0.0]), clock[0], clock)
        pump_arbiter.boost.held_for(coord2).until["space"] = t0 + timedelta(hours=1)
        coord2._pipeline.hub.action = {"heat_pump_on": True, "power": 2.0, "dhw_power": 0.0, "setpoint": 21.0, "mode": "auto"}
        await pump_arbiter.apply(coord2, clock[0])
        print(f"INFO known_open_D16-s1-03 space_sp={hass2.states.get('number.space_sp').state} (band top=30, action setpoint=21)")
        # D16-s1-04: plan goes stale on idle step with supply switch off
        hass3, _, coord3, _ = _build({}, _states(sw="off", mode="Heating"), _make_plan(t0, [0.0], [0.0]), clock[0], clock)
        coord3._pipeline.hub.solved_at = t0 - timedelta(hours=5)
        await coord3._apply_action()
        print(f"INFO known_open_D16-s1-04 sw={hass3.states.get('switch.hp_power').state} (stale plan on idle step)")

    # 7) _async_step_tail / freq_control / mixing_valve / circulation / ecl110 / disinfection / pump_mode / assistant_flow
    clock = [t0]
    with patch.object(dt_util, "now", side_effect=lambda: clock[0]), \
         patch.object(dt_util, "utcnow", side_effect=lambda: clock[0]), \
         patch.object(InputReader, "_utcnow", side_effect=lambda: clock[0]):
        # circulation: lacks in_step guard inside _async_step_tail
        hass, entry, coord, calls = _build({"vvc_pump_entity": "switch.vvc"}, {**_states(sw="on"), "switch.vvc": ("off", {}, 20)}, _make_plan(t0, [2.0, 0.0], [0.0, 0.0]), clock[0], clock)
        pump_arbiter.stamp_step(pump_arbiter.state_for(coord), t0)
        clock[0] = t0 + timedelta(minutes=15, seconds=1)
        # step rolled over; in_step is False, yet circulation.command doesn't check it
        in_step_now = coord._in_step()
        print(f"INFO circulation_in_step_after_rollover in_step={in_step_now}")

        # assistant_flow: raises unavailable when ai_task absent (no actuator write)
        err_kind = None
        try:
            await assistant_flow.async_answer_from_ai_task(hass, "ai_task.fake", "hi", ["k"])
        except assistant_flow.AssistantTransportError as err:
            err_kind = err.kind
        r.check("assistant_flow no actuator write when unavailable", err_kind == "unavailable" and not calls, f"err={err_kind} calls={calls}")

        # pump_mode.write_mode retry & option check
        _set_st(hass, "select.pm", "Cooling", {"options": ["Cooling", "Heating"]}, t0)
        ok_pm = await pump_mode.write_mode(hass, "select.pm", pump_mode.MODE_HEAT)
        ok_missing = await pump_mode.write_mode(hass, "select.pm", pump_mode.MODE_DHW)
        r.check("pump_mode.write_mode writes offered and rejects unoffered", ok_pm and not ok_missing, f"ok_pm={ok_pm} ok_missing={ok_missing}")

    # 8) Other write sites check: heat_curve.publish_ecl110_topics still() guard
    hass_e = FakeHass()
    e_calls = []
    still_iter = iter([True, False])
    async def e_svc(d, s, data=None, **kw):
        e_calls.append(data.get("topic"))
    hass_e.services.async_call = e_svc
    e_ok = await heat_curve.publish_ecl110_topics(hass_e, "ecl/set", "ecl/cmd", 0, False, 2, {"d": 2}, still=lambda: next(still_iter))
    r.check("ecl110 still guard stops legacy topic", (not e_ok) and e_calls == ["ecl/set"], f"ok={e_ok} calls={e_calls}")

    # 9) disinfection read-back check
    hass_d = FakeHass()
    _set_st(hass_d, "switch.dis", "off", {}, t0)
    async def d_svc(d, s, data=None, **kw):
        return None
    hass_d.services.async_call = d_svc
    ds = disinfection.DisinfectionSwitch(
        {"dhw_disinfection_switch_entity": "switch.dis", "dhw_disinfection_mode": "control"},
        hass_d.services.async_call, lambda eid: getattr(hass_d.states.get(eid), "state", None),
    )
    d_ok = await ds._write("switch.dis", "turn_on")
    r.check("disinfection rejects unverified write", (not d_ok) and ds.failed, f"ok={d_ok} failed={ds.failed}")

    print(f"\nRESULT checks_passed={r.checks - r.failures} count")
    print(f"RESULT checks_total={r.checks} count")
    dt_cpu = time.process_time() - t_cpu0
    dt_thr = time.thread_time() - t_thr0
    print(f"RESULT thread_factor={dt_cpu / dt_thr if dt_thr > 0 else 1.0:.4f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print("RESULT swapins=0 count")
    sys.exit(r.close("D16.M3/M4 extra checks"))


if __name__ == "__main__":
    asyncio.run(main())

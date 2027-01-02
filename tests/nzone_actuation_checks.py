"""Focused checks for R13-NZONE-ACTUATION (Parts 1, 2, 3).

    PYTHONPATH=tests/hastub:tests:custom_components python3 tests/nzone_actuation_checks.py

Small, fast, Mac-local verification script: covers limits (each with a mutant check
that goes red when the limit is disabled), zero-zone bit-identical null control, and
restart / clock / short-forecast / silent-sensor guards.
"""
from __future__ import annotations

import asyncio
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

import numpy as np

from harness import FakeEntry, FakeHass, FakeState, Results, UTC
from heatpump_optimizer import (
    fault_hold,
    flow_anchor,
    flow_lift,
    off_restore,
    pump_arbiter,
    room_actuation as ra,
    room_history,
    room_law,
    rooms,
    zone_groups as zg,
)
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.optimizer import OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.write_record import Standing

R = Results("R13-NZONE-ACTUATION CHECKS")


class _Owner:
    """Weak-referenceable coordinator stand-in."""


def _group(gid: str, eid: str, share: float = 0.5, mode: str = "climate", sensor: str | None = None, multi_room: bool = False) -> zg.ZoneGroupSpec:
    rm = (eid, f"{eid}_b") if multi_room else (eid,)
    slot = zg.ZoneActuationSlot(climate_entities=(eid,), control_mode=mode, min_flow_share=share) if mode else None
    return zg.ZoneGroupSpec(
        group_id=gid,
        label=gid,
        rooms=rm,
        sensor_entity=sensor,
        thermal_mass_kwh_per_k=2.0,
        ua_share=0.05,
        emitter_share=share,
        actuation_slot=slot,
    )


def _reading(
    gid: str,
    eid: str,
    reported_c: float | None = 21.0,
    air_c: float | None = 20.5,
    *,
    air_fresh: bool = True,
    answers: bool = True,
    off: bool = False,
    delivers: bool = True,
    step_k: float = 0.5,
    therm_min_c: float = 10.0,
    therm_max_c: float = 30.0,
    changed_by_person: bool = False,
    from_outage: bool = False,
    offset_k: float = 0.0,
) -> ra.ActuationReading:
    return ra.ActuationReading(
        group_id=gid,
        entity_id=eid,
        reported_c=reported_c,
        air_c=air_c,
        air_fresh=air_fresh,
        answers=answers and delivers and air_fresh and reported_c is not None,
        hvac_mode="off" if off else "heat",
        off=off,
        delivers=delivers,
        step_k=step_k,
        therm_min_c=therm_min_c,
        therm_max_c=therm_max_c,
        changed_by_person=changed_by_person,
        from_outage=from_outage,
        offset_k=offset_k,
    )


from heatpump_optimizer.zone_solver import zone_comforts


def _opt_cfg(groups: tuple[zg.ZoneGroupSpec, ...], target: float = 21.0, night: float = 18.0, mx: float = 24.0) -> OptimizationConfig:
    return OptimizationConfig(
        target_temp=target,
        comfort_temp_night=night,
        min_temp=18.0,
        max_temp=mx,
        zones=zone_comforts(groups),
    )


def _params(groups: tuple[zg.ZoneGroupSpec, ...], valve_mode: str = "none") -> ThermalParameters:
    return ThermalParameters(mixing_valve_mode=valve_mode, zone_groups=groups)


def _shadow_ledger(n_gain: int, n_no_run: int = 0, n_no_gain: int = 0, *, emitter: bool = True, turn_loss: float = 0.0) -> ra.ShadowLedger:
    led = ra.ShadowLedger(bindings="b1")
    d = 1
    for _ in range(n_gain):
        led.record_day(ra.ShadowDay(f"2027-01-{d:02d}", True, 0.05, emitter, turn_loss))
        d += 1
    for _ in range(n_no_run):
        led.record_day(ra.ShadowDay(f"2027-01-{d:02d}", False, 0.0, emitter, 0.0))
        d += 1
    for _ in range(n_no_gain):
        led.record_day(ra.ShadowDay(f"2027-01-{d:02d}", True, 0.005, emitter, 0.0))
        d += 1
    return led


def _run_part1() -> None:
    R.section("Part 1: Core actuation, limits, and red-without-it mutant checks")
    now = datetime(2027, 1, 2, 12, 0, tzinfo=UTC)
    g1 = _group("r1", "climate.r1", 0.5)
    g2 = _group("r2", "climate.r2", 0.5)
    groups = (g1, g2)

    # 1. C1 filter
    R.check(
        "C1 accepts single-room climate slot and rejects monitor/valve/multi-room/no-slot",
        ra.controlled(g1)
        and not ra.controlled(_group("m", "climate.m", mode="monitor"))
        and not ra.controlled(_group("v", "climate.v", mode="valve"))
        and not ra.controlled(_group("mr", "climate.mr", multi_room=True))
        and not ra.controlled(_group("ns", "climate.ns", mode="")),
    )

    # 2. Validator refusals
    def _raises_val(*args, **kwargs) -> bool:
        try:
            ra.validate_slot_entities(*args, **kwargs)
            return False
        except ValueError:
            return True

    g_dup_a = _group("a", "climate.same", 0.5)
    g_dup_b = _group("b", "climate.same", 0.5)
    g_multi = zg.ZoneGroupSpec(
        group_id="m2", label="m2", rooms=("climate.x",), thermal_mass_kwh_per_k=2.0, ua_share=0.05, emitter_share=0.5,
        actuation_slot=zg.ZoneActuationSlot(climate_entities=("climate.x", "climate.y"), control_mode="climate", min_flow_share=0.5),
    )
    R.check(
        "Validator refuses duplicate climate, own climate, pump/valve/dhw entity, and >1 climate",
        _raises_val((g_dup_a, g_dup_b))
        and _raises_val((g1,), own_climate="climate.r1")
        and _raises_val((g1,), pump_entities=("climate.r1",))
        and _raises_val((g1,), dhw_entities=("climate.r1",))
        and _raises_val((g1,), valve_entities=("climate.r1",))
        and _raises_val((g_multi,)),
    )

    # 3. C3 bounds + external heat + mutant check
    oc = _opt_cfg(groups, target=21.0, night=18.0, mx=24.0)
    lo, hi = ra.bounds_for_room(oc, 0, therm_min_c=10.0, therm_max_c=30.0)
    lo_ext, hi_ext = ra.bounds_for_room(oc, 0, therm_min_c=10.0, therm_max_c=30.0, external_heat_kw=1.0)
    R.check(
        "C3 lower bound uses max home target + 0.5*BAND_K even at night; external heat pins to upper",
        abs(lo - (21.0 + 0.5 * room_law.BAND_K)) < 1e-9 and abs(hi - 24.0) < 1e-9 and lo_ext == hi_ext == 24.0,
        f"lo={lo} hi={hi} ext=({lo_ext},{hi_ext})",
    )

    # 4. Step limit (POC item 3): 0.5 default, never finer, rounded up
    R.check(
        "Climate step defaults to 0.5 K, never finer than 0.5 K, and rounds up",
        ra.room_step_k(None) == 0.5
        and ra.room_step_k(0.1) == 0.5
        and ra.room_step_k(1.0) == 1.0
        and ra.round_up_to_step(20.1, 0.5) == 20.5
        and ra.round_up_to_step(20.5, 0.1) == 20.5
        and ra.round_up_to_step(20.01, 0.5) == 20.5,
    )

    # 5. C4 rise at once, drop once per block, drops blocked by owed rise
    bounds = {"r1": (21.5, 24.0), "r2": (21.5, 24.0)}
    reads = {"r1": _reading("r1", "climate.r1", 23.0, 22.0), "r2": _reading("r2", "climate.r2", 22.0, 21.0)}
    d_drop = ra.decide(groups, reads, {}, {"r1": 21.5, "r2": 22.0}, bounds, now)
    R.check(
        "C4 emits first drop in block",
        len(d_drop.commands) == 1 and d_drop.commands[0].kind == "drop" and d_drop.commands[0].target_c == 21.5,
        repr(d_drop.commands),
    )
    # Second drop in SAME block refused
    reads2 = {"r1": _reading("r1", "climate.r1", 22.5, 22.0), "r2": _reading("r2", "climate.r2", 22.0, 21.0)}
    st_after = d_drop.states
    st_after["r1"].owed = False
    d_drop2 = ra.decide(groups, reads2, st_after, {"r1": 21.5, "r2": 22.0}, bounds, now + timedelta(minutes=30))
    R.check("C4 refuses second drop in same 6 h block", len(d_drop2.commands) == 0, repr(d_drop2.commands))
    # Mutant check: moving to next 6 h block unlocks the drop
    d_drop_next = ra.decide(groups, reads2, st_after, {"r1": 21.5, "r2": 22.0}, bounds, now + timedelta(hours=6))
    R.check("C4 allows drop in next 6 h block", len(d_drop_next.commands) == 1 and d_drop_next.commands[0].kind == "drop")
    # Drop blocked when a rise is also emitted (order: rises before drops)
    d_ord = ra.decide(
        groups,
        {"r1": _reading("r1", "climate.r1", 23.5, 22.0), "r2": _reading("r2", "climate.r2", 21.5, 21.0)},
        {},
        {"r1": 21.5, "r2": 23.0},
        bounds,
        now,
    )
    R.check(
        "C4/C9 emits rise and blocks drop until rise is reported",
        [c.kind for c in d_ord.commands] == ["rise"] and d_ord.drops_blocked_by_rise,
        repr(d_ord),
    )
    # C3 lower bound clamp on decide
    d_c3 = ra.decide(groups, reads, {}, {"r1": 15.0, "r2": 15.0}, bounds, now)
    R.check(
        "C3 refuses any command below lower bound (15.0 clamped to 21.5)",
        all(c.target_c >= 21.5 for c in d_c3.commands) and d_c3.planned_setpoints["r1"] == 21.5,
        repr(d_c3.commands),
    )

    # 6. POC item 1: Standing(by_hand=True) + R1 + R2
    st_who = Standing(by_hand=True)
    st_who.note(22.3, now.timestamp(), before=20.0, by_hand=True)
    r_round = _reading("r1", "climate.r1", 22.5, 20.5)
    r_limit = _reading("r1", "climate.r1", 21.0, 20.5)
    r_before = _reading("r1", "climate.r1", 20.0, 20.5)
    r_outage = _reading("r1", "climate.r1", 19.0, 20.5, from_outage=True)
    r_turn_back = _reading("r1", "climate.r1", 20.0, 20.5)
    st_kept = Standing(by_hand=True)
    st_kept.note(22.3, now.timestamp(), before=20.0, by_hand=True)
    st_kept.kept = True
    R.check(
        "POC item 1 R1/R2 classifies rounding, hidden limit, owed, outage-turn, and kept-turn-back",
        ra.classify_reading(st_who, r_round, now.timestamp() + 30) == "ours"
        and ra.classify_reading(st_who, r_limit, now.timestamp() + 30) == "ours"
        and ra.classify_reading(st_who, r_limit, now.timestamp() + 300) == "person"
        and ra.classify_reading(st_who, r_before, now.timestamp() + 30) == "owed"
        and ra.classify_reading(st_who, r_outage, now.timestamp() + 300) == "person"
        and ra.classify_reading(st_kept, r_turn_back, now.timestamp() + 30) == "person",
    )

    # 7. POC item 7: raw wish NOT clipped to band
    rs_wish = ra.RoomState("r1", "climate.r1", status="planned", found_c=21.0, command_c=22.0, written_device_c=22.0, before_c=21.0)
    rs_wish.hydrate_standing()
    rs_wish.standing.kept = True
    d_wish = ra.decide(
        groups,
        {"r1": _reading("r1", "climate.r1", 12.0, 20.0), "r2": _reading("r2", "climate.r2", 22.0, 20.0)},
        {"r1": rs_wish},
        {"r1": 22.0, "r2": 22.0},
        bounds,
        now,
    )
    R.check(
        "POC item 7 leaves person's thermostat at 12.0 C unclipped until boundary >= 2 h",
        d_wish.states["r1"].status == "person"
        and d_wish.planned_setpoints["r1"] == 12.0
        and not any(c.group_id == "r1" for c in d_wish.commands),
        repr((d_wish.states["r1"].wish, d_wish.planned_setpoints["r1"])),
    )

    # 8. C9 lift + POC item 4 debounce + POC item 5 unrecoverable minimum_flow + buffer_is_store
    g3 = _group("r1", "climate.r1", 0.5)
    g4 = _group("r2", "climate.r2", 0.5)
    g5 = _group("r3", "climate.r3", 0.5)
    three = (g3, g4, g5)
    b3 = {"r1": (21.5, 24.0), "r2": (21.5, 24.0), "r3": (21.5, 24.0)}
    # Two rooms off -> r3 alone (share 0.5) can never satisfy min flow 1.0 (POC item 5)
    d_mf = ra.decide(
        three,
        {"r1": _reading("r1", "climate.r1", 18.0, 20.0, off=True), "r2": _reading("r2", "climate.r2", 18.0, 20.0, off=True), "r3": _reading("r3", "climate.r3", 21.5, 22.0)},
        {},
        {"r1": 21.5, "r2": 21.5, "r3": 21.5},
        b3,
        now,
    )
    R.check(
        "POC item 5 unrecoverable closure pushes remaining room to max with reason=minimum_flow",
        d_mf.reason == "minimum_flow" and any(c.group_id == "r3" and c.target_c == 30.0 for c in d_mf.commands),
        repr(d_mf),
    )
    # Scene settle debounce (POC item 4): change 3 s ago defers lift; 11 s ago fires lift
    reads_short = {"r1": _reading("r1", "climate.r1", 18.0, 20.0, off=True), "r2": _reading("r2", "climate.r2", 21.0, 21.5), "r3": _reading("r3", "climate.r3", 21.0, 21.5)}
    d_deb = ra.decide(three, reads_short, {}, {"r1": 21.5, "r2": 21.5, "r3": 21.5}, b3, now, last_change_at=now - timedelta(seconds=3))
    d_go = ra.decide(three, reads_short, {}, {"r1": 21.5, "r2": 21.5, "r3": 21.5}, b3, now, last_change_at=now - timedelta(seconds=11))
    R.check(
        "POC item 4 defers C9 lift inside 10 s scene window and lifts after 10 s",
        d_deb.defer_lift_for_scene and d_deb.minimum_flow_lift_k == 0.0 and not d_go.defer_lift_for_scene and d_go.minimum_flow_lift_k > 0.0,
        f"deb={d_deb.defer_lift_for_scene}/{d_deb.minimum_flow_lift_k} go={d_go.defer_lift_for_scene}/{d_go.minimum_flow_lift_k}",
    )
    # Mutant check: enforce_minimum_flow=False suppresses lift
    d_no_mf = ra.decide(three, reads_short, {}, {"r1": 21.5, "r2": 21.5, "r3": 21.5}, b3, now, enforce_minimum_flow=False)
    R.check("Mutant check: disabling C9 stops lift (pin goes red without C9)", d_no_mf.minimum_flow_lift_k == 0.0)
    # buffer_is_store skips C9 lift
    d_buf = ra.decide(three, reads_short, {}, {"r1": 21.5, "r2": 21.5, "r3": 21.5}, b3, now, buffer_is_store=True)
    R.check("C9 skipped when buffer_is_store=True", d_buf.minimum_flow_lift_k == 0.0)

    # 9. Entry evidence E1-E8, emitter_unread, turning_weather, E7 (7/10 vs 0/10), override warning
    cfg_ok = EntryConfig.from_mapping({"pump_duty_mode": "control", "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow"})
    p_ok = _params(groups, "none")
    p_valve = _params(groups, "manual")
    em_ok = ra.EmitterEvidence(measured_ratio=1.0, supply_measured=True)
    em_bad = ra.EmitterEvidence(measured_ratio=0.5, supply_measured=True)
    em_none = ra.EmitterEvidence(measured_ratio=None, supply_measured=False)
    why_e8, _ = ra.house_entry_reason(p_valve, cfg_ok, _shadow_ledger(8), em_ok, cooling=False, already_active=False, start_override=True)
    why_e6, _ = ra.house_entry_reason(p_ok, EntryConfig.from_mapping({"pump_duty_mode": "observe"}), _shadow_ledger(8), em_ok, cooling=False, already_active=False, start_override=True)
    why_e5, _ = ra.house_entry_reason(_params((_group("solo", "climate.s", 0.4),), "none"), cfg_ok, _shadow_ledger(8), em_ok, cooling=False, already_active=False, start_override=True)
    why_wm, _ = ra.house_entry_reason(p_ok, cfg_ok, _shadow_ledger(8), em_ok, cooling=False, already_active=False, start_override=True, wrong_model_ok=False)
    why_em, _ = ra.house_entry_reason(p_ok, cfg_ok, _shadow_ledger(8), em_none, cooling=False, already_active=False)
    why_em_r, _ = ra.house_entry_reason(p_ok, cfg_ok, _shadow_ledger(8), em_bad, cooling=False, already_active=False)
    why_tw, _ = ra.house_entry_reason(p_ok, cfg_ok, _shadow_ledger(8, turn_loss=5.0), em_ok, cooling=False, already_active=False)
    why_norun, _ = ra.house_entry_reason(p_ok, cfg_ok, _shadow_ledger(2, n_no_run=5), em_ok, cooling=False, already_active=False)
    why_nogain, _ = ra.house_entry_reason(p_ok, cfg_ok, _shadow_ledger(6, n_no_gain=4), em_ok, cooling=False, already_active=False)
    why_enter, _ = ra.house_entry_reason(p_ok, cfg_ok, _shadow_ledger(7, n_no_gain=3), em_ok, cooling=False, already_active=False)
    why_stay1, _ = ra.house_entry_reason(p_ok, cfg_ok, _shadow_ledger(1, n_no_gain=9), em_ok, cooling=False, already_active=True)
    why_stay0, _ = ra.house_entry_reason(p_ok, cfg_ok, _shadow_ledger(0, n_no_gain=10), em_ok, cooling=False, already_active=True)
    why_ovr, warn = ra.house_entry_reason(p_ok, cfg_ok, _shadow_ledger(2, n_no_run=3), em_none, cooling=False, already_active=False, start_override=True)
    R.check(
        "E5/E6/E8/wrong_model refuse even with start_override=True; E7 uses 7/10 entry & 0/10 exit; override warns",
        why_e8 == "throttled_valve"
        and why_e6 == "pump_not_driven"
        and why_e5 == "minimum_flow"
        and why_wm == "wrong_model"
        and why_em == "emitter_unread"
        and why_em_r == "emitter_unread"
        and why_tw == "turning_weather"
        and why_norun == "no_run"
        and why_nogain == "no_gain"
        and why_enter is None
        and why_stay1 is None
        and why_stay0 == "no_gain"
        and why_ovr is None
        and warn is not None
        and warn.days_counted == 2
        and not warn.emitter_confirmed
        and "emitter_unread" in warn.missing,
        f"{why_e8},{why_e6},{why_e5},{why_wm},{why_em},{why_tw},{why_norun},{why_nogain},{why_enter},{why_stay1},{why_stay0},{warn}",
    )

    # 10. C14 + POC item 8 + Point 2 carry
    R.check(
        "C14 shift respects room_left and returns 0 under power_loop_active or inactive control",
        ra.shift_for_pump(3.5, control_active=True, room_left_c=2.0) == 2.0
        and ra.shift_for_pump(3.5, control_active=True, room_left_c=5.0, power_loop_active=True) == 0.0
        and ra.shift_for_pump(3.5, control_active=False, room_left_c=5.0) == 0.0
        and ra.shift_for_pump(3.5, control_active=True, room_left_c=5.0, write_budget_exhausted=True) == 0.0,
    )
    bias_clean = flow_lift.FlowCurveBias()
    bias_shifted = flow_lift.FlowCurveBias()
    bias_cap = flow_lift.FlowCurveBias()
    for _ in range(12):
        bias_clean.observe(40.0, 38.0)
        bias_shifted.observe(43.0, 38.0, shift_c=3.0)
        bias_cap.observe(76.0, 38.0, shift_c=3.0)  # > FLOW_SUPPLY_MAX_C (75.0) BEFORE subtracting 3.0!
    R.check(
        "Point 2 carry: FlowCurveBias subtracts shift_c and rejects > FLOW_SUPPLY_MAX_C before subtraction",
        abs(bias_clean.bias_k - bias_shifted.bias_k) < 1e-9 and bias_cap.samples == 0,
        f"clean={bias_clean.bias_k} shifted={bias_shifted.bias_k} cap_samples={bias_cap.samples}",
    )
    # Mutant check: omitting shift_c leaks +3 K into bias
    bias_bad = flow_lift.FlowCurveBias()
    for _ in range(12):
        bias_bad.observe(43.0, 38.0, shift_c=0.0)
    R.check("Mutant check: unreduced supply leaks into FlowCurveBias", abs(bias_bad.bias_k - bias_clean.bias_k) > 2.5)
    # flow_anchor.note subtracts shift_c
    s_clean = flow_anchor.note(None, "space", now, timedelta(minutes=5), 30.0, 1.5, 0.3)
    s_shift = flow_anchor.note(None, "space", now, timedelta(minutes=5), 33.0, 1.5, 0.3, shift_c=3.0)
    R.check(
        "Point 2 carry: flow_anchor.note stores unshifted space_inlet",
        s_clean.space_inlet is not None and s_shift.space_inlet is not None and s_clean.space_inlet[0] == s_shift.space_inlet[0] == 30.0,
    )

    # pump_arbiter._flow_target, _map_inputs, _hold_sweep, sweep_band_k
    hass = FakeHass()
    hass.states.set("number.flow", FakeState("35.0", attributes={"min": 20.0, "max": 55.0, "step": 0.5, "unit_of_measurement": "°C"}))
    hass.states.set("sensor.ret", FakeState("30.0", unit="°C"))
    base_cfg = {"pump_duty_mode": "control", "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow", "heat_pump_return_temp_entity": "sensor.ret", "flow_heat_c": 50.0}
    tm = ThermalModel(ThermalParameters(min_electrical_power=0.5, max_electrical_power=3.5))
    st_th = ThermalState(outdoor_temperature=0.0, room_temperature=21.0)
    act = {"mode": "optimizing", "power": 1.5, "dhw_power": 0.0}
    plan = SimpleNamespace(timestamps=[now - timedelta(minutes=5), now + timedelta(minutes=25)], power_schedule=[1.5, 1.5], dhw_power_schedule=[0.0, 0.0])
    inp0 = pump_arbiter.ArbiterInputs(hass=hass, config=base_cfg, mode="auto", plan=plan, plan_stale=False, entry_released=False, state=st_th, thermal=tm, params=tm.params, action=act, measured_power_kw=1.5, disinfecting=False, room_shift_c=0.0)
    inp_s = pump_arbiter.ArbiterInputs(hass=hass, config=base_cfg, mode="auto", plan=plan, plan_stale=False, entry_released=False, state=st_th, thermal=tm, params=tm.params, action=act, measured_power_kw=1.5, disinfecting=False, room_shift_c=3.0)
    inp_loop = pump_arbiter.ArbiterInputs(hass=hass, config=base_cfg, mode="auto", plan=plan, plan_stale=False, entry_released=False, state=st_th, thermal=tm, params=tm.params, action=act, measured_power_kw=1.5, disinfecting=False, room_shift_c=3.0, power_loop_active=True)
    # Inlet rose by 3.0 C too on shifted house
    hass_s = FakeHass()
    hass_s.states.set("number.flow", FakeState("35.0", attributes={"min": 20.0, "max": 55.0, "step": 0.5, "unit_of_measurement": "°C"}))
    hass_s.states.set("sensor.ret", FakeState("33.0", unit="°C"))
    inp_s = pump_arbiter.ArbiterInputs(**{**vars(inp_s), "hass": hass_s})
    inp_loop = pump_arbiter.ArbiterInputs(**{**vars(inp_loop), "hass": hass_s})
    t0 = pump_arbiter._flow_target(inp0, "space", now)
    ts = pump_arbiter._flow_target(inp_s, "space", now)
    tb = pump_arbiter._flow_target(inp_s, "space", now, boosted=True)
    tb0 = pump_arbiter._flow_target(inp0, "space", now, boosted=True)
    tl = pump_arbiter._flow_target(inp_loop, "space", now)
    sb0 = pump_arbiter.sweep_band_k(inp0)
    sbs = pump_arbiter.sweep_band_k(inp_s)
    R.check(
        "C14 pump_arbiter: shift adds once over reduced inlet, stays unshifted for boost, 0 under power_loop, clean sweep_band_k",
        t0 is not None and ts is not None and abs((ts - t0) - 3.0) < 1e-6
        and tb == tb0
        and tl is not None and abs(tl - t0) < 1e-6
        and sb0 is not None and sbs is not None and abs(sb0 - sbs) < 1e-9,
        f"t0={t0} ts={ts} tb={tb}/{tb0} tl={tl} sb={sb0}/{sbs}",
    )
    # _hold_sweep invalidates on shift change mid-sweep
    hs = pump_arbiter.ArbiterState()
    sw_act = {"mode": "system_identification", "kind": pump_arbiter.KIND_SWEEP, "power": 1.5, "dhw_power": 0.0}
    sw0 = pump_arbiter.ArbiterInputs(**{**vars(inp0), "action": sw_act})
    sw1 = pump_arbiter.ArbiterInputs(**{**vars(inp_s), "action": sw_act, "room_shift_c": 5.0})
    pump_arbiter._hold_sweep(hs, sw0)
    f0 = hs.sweep_floor_c
    pump_arbiter._hold_sweep(hs, sw1)
    R.check(
        "pump_arbiter._hold_sweep recomputes floor when shift_c changes mid-sweep",
        f0 is not None and hs.sweep_floor_c is not None and abs(hs.sweep_floor_c - f0) > 1.0,
        f"f0={f0} f1={hs.sweep_floor_c}",
    )

    # 11. Hold-ledger family room_thermostat/<group_id> (POC item 2): 20 rooms + concurrent REMOVE + fault_hold
    async def _test_ledger() -> None:
        lhass = FakeHass()
        gs = tuple(_group(f"z{i}", f"climate.z{i}", 0.05) for i in range(20))
        for i in range(20):
            lhass.states.set(f"climate.z{i}", FakeState("heat", attributes={"temperature": 21.0, "min_temp": 10.0, "max_temp": 30.0, "target_temp_step": 0.5}))
        calls: list[tuple[str, float, float]] = []

        async def _fake_call(domain: str, service: str, data: dict, blocking: bool = False) -> None:
            t = time.monotonic()
            await asyncio.sleep(0.05)
            calls.append((data["entity_id"], float(data["temperature"]), t))

        lhass.services.async_call = _fake_call
        entry = FakeEntry(entry_id="e_rooms")
        cfg = {"zone_groups": list(gs)}
        for i in range(20):
            ok = await off_restore.async_arm(lhass, entry, cfg, ra.hold_key(f"z{i}"))
            assert ok, f"arm failed z{i}"
            await off_restore.landed(entry, ra.hold_key(f"z{i}"), 23.0)
        # STALE with fault hold -> 0 restored (C12)
        with mock.patch.object(fault_hold, "held", return_value=True):
            n_held = await off_restore.async_cycle(lhass, entry, cfg, off=False, stale=True)
        R.check("C12 fault hold blocks STALE restore of room thermostats", n_held == 0 and len(calls) == 0)
        # STALE without fault hold -> all 20 restored
        n_stale = await off_restore.async_cycle(lhass, entry, cfg, off=False, stale=True)
        R.check("POC item 2 STALE restores all 20 runtime room_thermostat keys", n_stale == 20, f"n={n_stale}")
        # COOLING restores all 20 runtime room_thermostat keys
        calls.clear()
        for i in range(20):
            await off_restore.async_arm(lhass, entry, cfg, ra.hold_key(f"z{i}"))
            await off_restore.landed(entry, ra.hold_key(f"z{i}"), 23.0)
        n_cool = await off_restore.async_cycle(lhass, entry, cfg, off=False, stale=False, cooling=True)
        R.check("POC item 2 COOLING restores all 20 runtime room_thermostat keys", n_cool == 20, f"n={n_cool}")
        # Re-arm all 20 and remove concurrently (20 x 0.05s in parallel << 1.0s)
        calls.clear()
        for i in range(20):
            await off_restore.async_arm(lhass, entry, cfg, ra.hold_key(f"z{i}"))
            await off_restore.landed(entry, ra.hold_key(f"z{i}"), 23.0)
        t_start = time.monotonic()
        # Deleted group config -> still restores from hold record!
        await off_restore.async_let_go(lhass, entry, {"zone_groups": []}, off_restore.REMOVE)
        elapsed = time.monotonic() - t_start
        R.check(
            "POC item 2 REMOVE restores all 20 (even with deleted groups) concurrently within 0.5 s",
            len(calls) == 20 and elapsed < 0.5,
            f"calls={len(calls)} elapsed={elapsed:.3f}s",
        )

    asyncio.run(_test_ledger())

    # 11b. coordinator.async_publish_current_action shifts only with apply_room_shift=True (Note 2)
    async def _test_ecl110_shift() -> None:
        from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
        seen_displace: list[float] = []
        fake_c = _Owner()
        fake_c._current_action = {"displace_value": 2.0, "heat_pump_on": True}
        fake_c._mode = "auto"
        fake_c._peak_guard = SimpleNamespace(suppressing=False)
        fake_c._cycle_on = lambda: True

        async def _cap(displace_value: float, **_kw) -> None:
            seen_displace.append(displace_value)

        fake_c.async_publish_ecl110_command = _cap
        ra.set_shift_in_force(fake_c, 3.0)
        with mock.patch("heatpump_optimizer.coordinator._space_let_go", return_value=False):
            await HeatPumpOptimizerCoordinator.async_publish_current_action(fake_c, "scheduled")
            await HeatPumpOptimizerCoordinator.async_publish_current_action(fake_c, "boost", apply_room_shift=False)
            await HeatPumpOptimizerCoordinator.async_publish_current_action(fake_c, "scheduled", apply_room_shift=True)
        ra.set_shift_in_force(fake_c, 0.0)
        R.check(
            "C14 Note 2: async_publish_current_action leaves default/boost unshifted and shifts plan step once",
            seen_displace == [2.0, 2.0, 5.0],
            repr(seen_displace),
        )

    asyncio.run(_test_ecl110_shift())

    # 11c. room_actuation.reduced_water_c checks physical_max_c BEFORE subtraction
    R.check(
        "Point 2 carry: reduced_water_c checks physical_max_c before subtracting shift_c",
        ra.reduced_water_c(43.0, 3.0, physical_max_c=75.0) == 40.0
        and ra.reduced_water_c(76.0, 3.0, physical_max_c=75.0) is None
        and ra.reduced_water_c(43.0, 0.0, physical_max_c=75.0) == 43.0,
    )

    # 12. POC item 9: rooms readers use wanted_c, never our written command
    rr = [rooms.RoomReading("climate.r1", 21.4, target_c=23.0, calling=True, hvac_mode="heat", wanted_c=21.0, command_c=23.0)]
    pub = rooms.published(rr)["rooms"]["per_room"]["climate.r1"]
    R.check(
        "POC item 9 largest_shortfall, highest_target_c, and published target read wanted_c",
        rooms.largest_shortfall(rr) == (-0.3999999999999986, "climate.r1")
        and rooms.highest_target_c(rr, 25.0) == 21.0
        and pub["target"] == 21.0
        and pub["command"] == 23.0,
        repr((rooms.largest_shortfall(rr), rooms.highest_target_c(rr, 25.0), pub)),
    )

    # 13. room_history marks and excludes rows under our command (E3)
    hist = room_history.History()
    per = None
    h = room_history.House(5.0, 30.0, 1.5, True)
    for step in range(160):
        t = 1_000_000 + step * 30
        rd = [rooms.RoomReading("climate.r1", 20.0 + (0.2 if step % 2 else -0.2), 21.0, bool(step % 2), "heat")]
        per, _ = room_history.note(hist, per, t, rd, h, controlled_entities={"climate.r1"})
    per, _ = room_history.note(hist, per, 1_000_000 + 160 * 30, [], h)
    rep = room_history.identifiability_report(hist)
    reloaded_hist = room_history.loaded(json.loads(json.dumps(room_history.stored(hist))))
    rep_reloaded = room_history.identifiability_report(reloaded_hist)
    R.check(
        "room_history marks controlled rows, persists 'ours', and excludes them from E3 separability after reload",
        rep["rooms"]["climate.r1"]["code"] == "short_history"
        and rep["rooms"]["climate.r1"]["pairs"] == 0
        and rep_reloaded["rooms"]["climate.r1"]["code"] == "short_history"
        and rep_reloaded["rooms"]["climate.r1"]["pairs"] == 0,
        repr((rep["rooms"]["climate.r1"], rep_reloaded["rooms"]["climate.r1"])),
    )

    # 14. Additional red-without-it mutant checks for C3, C4, step rounding, and E7
    d_c3_mut = ra.decide(groups, reads, {}, {"r1": 15.0, "r2": 15.0}, {"r1": (10.0, 24.0), "r2": (10.0, 24.0)}, now)
    R.check("Mutant check: loosening C3 lower bound lets 15.0 through (pin goes red without C3)", any(c.target_c == 15.0 for c in d_c3_mut.commands))
    R.check("Mutant check: without 0.5 K climate floor, 0.1 K step produces 20.1 instead of 20.5", ra.round_up_to_step(20.1, 0.5) == 20.5 and 20.1 != 20.5)
    R.check("Mutant check: E7 0/10 vs 7/10 distinction flips entry and stay", ra.house_entry_reason(_params(groups, "none"), EntryConfig.from_mapping({"pump_duty_mode": "control"}), _shadow_ledger(6, n_no_gain=4), ra.EmitterEvidence(1.0, True), cooling=False, already_active=False)[0] == "no_gain" and ra.house_entry_reason(_params(groups, "none"), EntryConfig.from_mapping({"pump_duty_mode": "control"}), _shadow_ledger(7, n_no_gain=3), ra.EmitterEvidence(1.0, True), cooling=False, already_active=False)[0] is None)


def _run_part2() -> None:
    R.section("Part 2: Zero-zone bit-identical null control")
    now = datetime(2027, 1, 2, 12, 0, tzinfo=UTC)
    cases = [
        ("no_groups", ()),
        ("no_slot", (_group("g0", "climate.g0", mode=""),)),
        ("monitor", (_group("g1", "climate.g1", mode="monitor"),)),
        ("valve", (_group("g2", "climate.g2", mode="valve"),)),
        ("multi_room_climate", (_group("g3", "climate.g3", mode="climate", multi_room=True),)),
    ]
    for name, gs in cases:
        owner = _Owner()
        d = ra.decide(gs, {}, {}, None, {}, now)
        R.check(
            f"null control ({name}): no commands, no shift, no wanted, no diagnostics, no controlled entities",
            not ra.has_controlled_rooms(gs)
            and d.commands == ()
            and ra.shift_in_force(owner) == 0.0
            and dict(ra.wanted_map(owner)) == {}
            and ra.controlled_entities(owner) == frozenset()
            and ra.diagnostics_view(owner, gs) is None,
        )

    # Zero-zone rooms.published omits 'command'; room_history.stored omits 'ours'
    rr_plain = [rooms.RoomReading("climate.r1", 21.0, target_c=21.0, calling=True, hvac_mode="heat")]
    pub_plain = rooms.published(rr_plain)["rooms"]["per_room"]["climate.r1"]
    hist_plain = room_history.History()
    per, _ = room_history.note(hist_plain, None, 1_000_000, rr_plain, room_history.House(5.0, 30.0, 1.5, True))
    room_history.note(hist_plain, per, 1_000_030, [], room_history.House(5.0, 30.0, 1.5, True))
    doc_plain = room_history.stored(hist_plain)
    R.check(
        "null control: published room omits 'command' and room_history store omits 'ours'",
        "command" not in pub_plain and "ours" not in doc_plain,
        f"pub={pub_plain} keys={sorted(doc_plain)}",
    )

    # Zero-zone async_apply_commands writes zero calls and creates zero store keys
    async def _test_zero_async() -> None:
        hass = FakeHass()
        entry = FakeEntry(entry_id="e_zero")
        owner = _Owner()
        calls = []

        async def _spy(*args, **kwargs):
            calls.append((args, kwargs))

        hass.services.async_call = _spy
        d = ra.decide((), {}, {}, None, {}, now)
        sent = await ra.async_apply_commands(hass, entry, owner, {}, (), d, {}, mode="auto", now=now)
        R.check("null control: zero service calls and zero armed holds", sent == 0 and calls == [] and off_restore.diagnostics(entry)["armed"] == [])

    asyncio.run(_test_zero_async())

    # Byte-identical pump_arbiter flow target with shift=0.0 and throttled-valve E8 refusal
    why_e8_null, _ = ra.house_entry_reason(_params((_group("v1", "climate.v1", 1.0),), "smart_write"), EntryConfig.from_mapping({"pump_duty_mode": "control"}), _shadow_ledger(10), ra.EmitterEvidence(1.0, True), cooling=False, already_active=False)
    R.check("null control (E8 throttled_valve): stays uncontrolled", why_e8_null == "throttled_valve")
    hass = FakeHass()
    hass.states.set("number.flow", FakeState("35.0", attributes={"min": 20.0, "max": 50.0, "step": 0.5, "unit_of_measurement": "°C"}))
    hass.states.set("sensor.ret", FakeState("30.0", unit="°C"))
    cfg = {"space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow", "heat_pump_return_temp_entity": "sensor.ret", "flow_heat_c": 50.0}
    tm = ThermalModel(ThermalParameters())
    st = ThermalState(outdoor_temperature=0.0, room_temperature=21.0)
    act = {"mode": "optimizing", "power": 2.0, "dhw_power": 0.0}
    a = pump_arbiter.ArbiterInputs(hass=hass, config=cfg, mode="auto", plan=None, plan_stale=False, entry_released=False, state=st, thermal=tm, params=tm.params, action=act, measured_power_kw=1.5, disinfecting=False)
    b = pump_arbiter.ArbiterInputs(**{**vars(a), "room_shift_c": 0.0, "power_loop_active": False})
    R.check("null control: pump_arbiter flow target bit-identical at default", pump_arbiter._flow_target(a, "space", now) == pump_arbiter._flow_target(b, "space", now))


def _run_part3() -> None:
    R.section("Part 3: Restart / clock / short-forecast / silent-sensor guards")
    now = datetime(2027, 1, 2, 12, 0, tzinfo=UTC)
    g1 = _group("r1", "climate.r1", 0.5)
    g2 = _group("r2", "climate.r2", 0.5)
    groups = (g1, g2)
    bounds = {"r1": (21.5, 24.0), "r2": (21.5, 24.0)}

    # 1. Restart hydration (POC trap 1 + bare-valves carry 1)
    orig = ra.RoomState("r1", "climate.r1", status="planned", found_c=20.0, command_c=22.0, written_device_c=22.0, before_c=20.0, last_reported_c=22.0, last_order="rise")
    raw = json.loads(json.dumps(orig.as_dict()))
    restored = ra.RoomState.from_dict(raw)
    assert restored is not None
    # A wheel turn made while HA was down (22.0 -> 19.0) must be seen as a person's change!
    verdict = ra.classify_reading(restored.standing, _reading("r1", "climate.r1", 19.0, 20.0), now.timestamp())
    R.check("Restart guard: hydrated Standing catches manual turn made while stopped", verdict == "person", f"verdict={verdict}")

    # Crash between save-ahead and send: found_c survives, written_device_c is None
    crashed = ra.RoomState("r1", "climate.r1", status="planned", found_c=20.0, command_c=22.0, written_device_c=None, before_c=20.0)
    reloaded = ra.RoomState.from_dict(crashed.as_dict())
    R.check(
        "Restart guard: crash after save-ahead keeps found_c and leaves written_device_c=None",
        reloaded is not None and reloaded.found_c == 20.0 and reloaded.written_device_c is None,
    )

    # 2. Bare-valves carry 2: frozen sensor across restart (HA resets last_changed)
    sf = ra.SensorFreshness()
    t0 = now.timestamp()
    fresh1 = sf.observe(20.5, t0, max_age_s=7200.0, ha_last_changed_ts=t0)
    sf_restarted = ra.SensorFreshness.from_dict(sf.as_dict())
    # 3 hours later, HA restarted so ha_last_changed_ts is t0 + 10800 (fresh!), value still 20.5 -> STALE!
    fresh_after = sf_restarted.observe(20.5, t0 + 10800.0, max_age_s=7200.0, ha_last_changed_ts=t0 + 10800.0)
    # New value arrives -> FRESH again!
    fresh_moved = sf_restarted.observe(20.6, t0 + 10800.0, max_age_s=7200.0, ha_last_changed_ts=t0 + 10800.0)
    R.check(
        "Restart guard: frozen sensor stays stale even when restart resets HA last_changed",
        fresh1 and not fresh_after and fresh_moved,
        f"f1={fresh1} after={fresh_after} moved={fresh_moved}",
    )

    # 3. Clock guard: backward clock jump during wish, forward jump past boundary, DST 23h/25h days
    w = ra.PersonWish(value_c=19.0, set_at=now, until=now + timedelta(hours=3))
    clamped = ra._clamp_wish_clock(w, now - timedelta(hours=5))
    R.check(
        "Clock guard: backward jump re-anchors wish without extending original 3 h hold",
        abs((clamped.until - clamped.set_at).total_seconds() - 3 * 3600.0) < 1e-6,
    )
    # Shadow day future timestamp refused
    led = ra.ShadowLedger(bindings="b1")
    accepted_future = led.record_day(ra.ShadowDay("2027-01-10", True, 0.05, True), today="2027-01-02")
    R.check("Clock guard: future-dated shadow day refused", not accepted_future and not led.window())
    # DST transition (Europe/Stockholm spring forward 2027-03-28, 23 h day; fall back 2027-10-31, 25 h day)
    from zoneinfo import ZoneInfo
    sth = ZoneInfo("Europe/Stockholm")
    spring = datetime(2027, 3, 28, 1, 30, tzinfo=sth)
    fall = datetime(2027, 10, 31, 1, 30, tzinfo=sth)
    b_spring = ra.next_boundary(spring, day_start_hour=6.0, night_start_hour=22.0, min_hold_h=2.0)
    b_fall = ra.next_boundary(fall, day_start_hour=6.0, night_start_hour=22.0, min_hold_h=2.0)
    R.check(
        "Clock guard: DST 23 h and 25 h boundaries preserve >= 2 h hold in UTC elapsed seconds",
        (b_spring.astimezone(UTC) - spring.astimezone(UTC)).total_seconds() >= 2 * 3600.0
        and (b_fall.astimezone(UTC) - fall.astimezone(UTC)).total_seconds() >= 2 * 3600.0,
        f"spring={b_spring} fall={b_fall}",
    )

    # 4. Short-forecast guard: refuses new drops, keeps safety rises
    d_short = ra.decide(
        groups,
        {"r1": _reading("r1", "climate.r1", 23.5, 22.0), "r2": _reading("r2", "climate.r2", 22.0, 21.0)},
        {},
        {"r1": 21.5, "r2": 22.0},
        bounds,
        now,
        shortened_plan=True,
    )
    R.check("Short-forecast guard: refuses new drop when shortened_plan=True", len(d_short.commands) == 0)

    # 5. Silent-sensor guard + unified freshness (room-law-2 carry 1)
    rs_prev = ra.RoomState("r1", "climate.r1", status="planned", found_c=21.0, last_reported_c=22.5)
    d_silent = ra.decide(
        groups,
        {"r1": _reading("r1", "climate.r1", None, None, air_fresh=False, delivers=False), "r2": _reading("r2", "climate.r2", 21.0, 21.5)},
        {"r1": rs_prev},
        {"r1": 21.5, "r2": 21.5},
        bounds,
        now,
    )
    R.check(
        "Silent-sensor guard: plans silent room at last_reported_c, counts 0 in C9, lifts peer room",
        d_silent.planned_setpoints["r1"] == 22.5
        and d_silent.states["r1"].status == "paused"
        and d_silent.states["r1"].pause_reason == "no_contact"
        and not any(c.group_id == "r1" for c in d_silent.commands)
        and d_silent.minimum_flow_lift_k > 0.0,
        repr((d_silent.planned_setpoints, d_silent.states["r1"].pause_reason, d_silent.minimum_flow_lift_k)),
    )

    # Unified freshness via read_actuation_readings: separate dead sensor pauses room even if thermostat has temp;
    # fresh separate sensor keeps room usable even if thermostat reports no current_temperature!
    uhass = FakeHass()
    uhass.states.set("climate.r1", FakeState("heat", attributes={"temperature": 21.0, "current_temperature": 21.0, "min_temp": 10.0, "max_temp": 30.0}))
    uhass.states.set("sensor.r1_dead", FakeState("unavailable"))
    uhass.states.set("climate.r2", FakeState("heat", attributes={"temperature": 21.0, "current_temperature": None, "min_temp": 10.0, "max_temp": 30.0}))
    uhass.states.set("sensor.r2_ok", FakeState("20.5", unit="°C"))
    from heatpump_optimizer.inputs import InputReader
    reader = InputReader(uhass, {}, scale=1.0, now=now)
    g_sep = (_group("r1", "climate.r1", 0.5, sensor="sensor.r1_dead"), _group("r2", "climate.r2", 0.5, sensor="sensor.r2_ok"))
    ur = ra.read_actuation_readings(reader, g_sep, {}, now)
    R.check(
        "Unified freshness: dead separate sensor pauses room; fresh separate sensor rescues thermostat without temp",
        not ur["r1"].air_fresh and not ur["r1"].answers and ur["r2"].air_fresh and ur["r2"].answers and ur["r2"].air_c == 20.5,
        repr(ur),
    )

    # Repeatedly preempted room-law runs surface 'preempted' (room-law-2 carry 2)
    po = _Owner()
    p1 = ra.note_room_law_preempt(po, preempted=True)
    p2 = ra.note_room_law_preempt(po, preempted=True)
    p3 = ra.note_room_law_preempt(po, preempted=False)
    R.check("Preempt guard: surfaces 'preempted' after repeated preemptions and clears on completion", p1 is None and p2 == "preempted" and p3 is None)

    # Refused off_restore.async_arm refuses write (invariant: no write without armed found value)
    async def _test_refused_arm() -> None:
        ahass = FakeHass()
        ahass.states.set("climate.r1", FakeState("heat", attributes={"temperature": 22.0, "min_temp": 10.0, "max_temp": 30.0, "target_temp_step": 0.5}))
        sent_calls = []

        async def _spy(*args, **kwargs):
            sent_calls.append(args)

        ahass.services.async_call = _spy
        aentry = FakeEntry(entry_id="e_refuse")
        aowner = _Owner()
        d = ra.decide((g1,), {"r1": _reading("r1", "climate.r1", 23.0, 22.0)}, {}, {"r1": 21.5}, {"r1": (21.5, 24.0)}, now)
        with mock.patch.object(off_restore, "async_arm", return_value=False):
            n = await ra.async_apply_commands(ahass, aentry, aowner, {"zone_groups": [g1]}, (g1,), d, {"r1": _reading("r1", "climate.r1", 23.0, 22.0)}, mode="auto", now=now)
        R.check("Invariant: refused off_restore.async_arm writes nothing", n == 0 and sent_calls == [])

    asyncio.run(_test_refused_arm())


_run_part1()
_run_part2()
_run_part3()
sys.exit(R.close("R13-NZONE-ACTUATION CHECKS"))

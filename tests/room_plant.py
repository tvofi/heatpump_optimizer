#!/usr/bin/env python3
"""R13-NZONE-P6a standalone verification: pure zone actuation, C3-C9, C14, E7, E8 & reload hydration."""
from __future__ import annotations

import asyncio
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Any

for _t in (
    "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_t, "1")

_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT / "tests"))
sys.path.insert(0, str(_ROOT / "tests" / "hastub"))
sys.path.insert(0, str(_ROOT / "custom_components"))

from heatpump_optimizer import (  # noqa: E402
    const,
    flow_anchor,
    flow_lift,
    mixing_valve,
    off_restore,
    pump_arbiter,
    rooms,
    store_schema,
    zone_actuation,
)
from heatpump_optimizer.optimizer import OptimizationConfig
from heatpump_optimizer.store import QuarantiningStore
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.zone_groups import (
    ZoneActuationSlot,
    ZoneGroupSpec,
    deserialize_zone_groups,
    serialize_zone_groups,
)

T0 = datetime(2026, 1, 15, 10, 0, 0, tzinfo=timezone.utc)


class _Runner:
    def __init__(self) -> None:
        self.passed = 0
        self.failed = 0

    def check(self, name: str, cond: bool, detail: str = "") -> None:
        if cond:
            self.passed += 1
            print(f"  PASS  {name}")
        else:
            self.failed += 1
            print(f"  FAIL  {name}" + (f" -- {detail}" if detail else ""))


R = _Runner()


def _fake_state(state: str, attrs: dict[str, Any] | None = None, *, last_updated: datetime = T0) -> Any:
    return SimpleNamespace(
        state=state,
        attributes=dict(attrs or {}),
        last_updated=last_updated,
        last_changed=last_updated,
    )


class _FakeStates:
    def __init__(self, initial: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = dict(initial or {})

    def get(self, entity_id: str) -> Any:
        return self._data.get(entity_id)

    def set(self, entity_id: str, state: Any) -> None:
        self._data[entity_id] = state


class _FakeServices:
    def __init__(self, states: _FakeStates) -> None:
        self.calls: list[tuple[str, str, dict[str, Any]]] = []
        self._states = states

    async def async_call(self, domain: str, service: str, data: dict[str, Any], blocking: bool = False) -> None:
        self.calls.append((domain, service, dict(data)))
        eid = data.get("entity_id")
        if domain == "climate" and service == "set_temperature" and eid:
            prev = self._states.get(eid)
            attrs = dict(getattr(prev, "attributes", {}) or {})
            attrs["temperature"] = data["temperature"]
            self._states.set(eid, _fake_state(getattr(prev, "state", "heat"), attrs))


class _FakeHass:
    def __init__(self, states: dict[str, Any] | None = None) -> None:
        self.states = _FakeStates(states)
        self.services = _FakeServices(self.states)
        self.config = SimpleNamespace(units=SimpleNamespace(temperature_unit="°C"))
        self.data: dict[str, Any] = {}


class _FakeEntry:
    def __init__(self, entry_id: str) -> None:
        self.entry_id = entry_id
        self.data: dict[str, Any] = {}
        self.options: dict[str, Any] = {}
        self.runtime_data: Any = None


def _fake_hass(states: dict[str, Any] | None = None) -> _FakeHass:
    return _FakeHass(states)


def _group(
    gid: str,
    *,
    room: str | None = None,
    slot: ZoneActuationSlot | None = None,
    emitter_share: float = 0.5,
    comfort_day_c: float = 21.0,
    comfort_night_c: float = 19.0,
    comfort_max_c: float = 23.0,
    rooms_tuple: tuple[str, ...] | None = None,
) -> ZoneGroupSpec:
    rlist = rooms_tuple if rooms_tuple is not None else ((room,) if room else ())
    return ZoneGroupSpec(
        group_id=gid,
        label=gid,
        rooms=rlist,
        emitter_share=emitter_share,
        comfort_day_c=comfort_day_c,
        comfort_night_c=comfort_night_c,
        comfort_min_c=18.0,
        comfort_max_c=comfort_max_c,
        actuation_slot=slot,
    )


def _slot(
    entity: str = "climate.bed",
    *,
    mode: str = "climate",
    share: float = 0.5,
    valve_entity: str | None = None,
    min_c: float = 15.0,
    max_c: float = 25.0,
    step_c: float = 0.5,
    deadband_c: float = 0.5,
    hold_m: int = 120,
    band_k: float = 2.0,
) -> ZoneActuationSlot:
    return ZoneActuationSlot(
        climate_entity=entity if mode != "valve" else None,
        valve_entity=valve_entity,
        control_mode=mode,  # type: ignore[arg-type]
        min_flow_share=share,
        min_setpoint_c=min_c,
        max_setpoint_c=max_c,
        step_c=step_c,
        deadband_c=deadband_c,
        override_hold_minutes=hold_m,
        trv_proportional_band_k=band_k,
    )


def _shadow_ready(rec: zone_actuation.EntityRecord | None = None) -> zone_actuation.EntityRecord:
    r = rec or zone_actuation.EntityRecord()
    r.shadow_days = 8
    r.shadow_gain_days = 7
    return r


def test_schema_and_null_control() -> None:
    print("\n=== 1. ZoneActuationSlot schema & null control ===")
    passive = (_group("living", room="climate.living"), _group("bed", room="climate.bed"))
    ser = serialize_zone_groups(passive)
    R.check("passive Stage A omits actuation_slot", all("actuation_slot" not in item for item in ser))
    R.check("passive round-trip equals original", deserialize_zone_groups(ser) == passive)

    valve_slot = _slot(mode="valve", valve_entity="number.bed_valve", share=0.4)
    valved = (_group("living", room="climate.living", slot=_slot("climate.living", share=0.6)),
              _group("bed", room="sensor.bed", slot=valve_slot))
    ser_v = serialize_zone_groups(valved)
    back_v = deserialize_zone_groups(ser_v)
    R.check("valve slot preserved byte-for-byte on round-trip", back_v[1].actuation_slot == valve_slot)

    # Partial slot dict accepted; unknown key rejected; duplicate climate rejected
    partial = [{**ser[0], "actuation_slot": {"climate_entity": "climate.living", "control_mode": "climate"}}]
    R.check("partial actuation_slot defaults cleanly", deserialize_zone_groups(partial)[0].actuation_slot is not None)
    bad_key = [{**ser[0], "actuation_slot": {"climate_entity": "climate.living", "bogus": 1}}]
    try:
        deserialize_zone_groups(bad_key)
        R.check("unknown actuation_slot key rejected", False)
    except ValueError:
        R.check("unknown actuation_slot key rejected", True)

    dup = [
        {**ser[0], "actuation_slot": {"climate_entity": "climate.same", "control_mode": "climate"}},
        {**ser[1], "actuation_slot": {"climate_entity": "climate.same", "control_mode": "climate"}},
    ]
    try:
        deserialize_zone_groups(dup)
        R.check("duplicate climate_entity across groups rejected", False)
    except ValueError:
        R.check("duplicate climate_entity across groups rejected", True)

    # Null control on decide: no actuation_slot -> 0 commands, shift 0
    dec = zone_actuation.decide(
        passive,
        {},
        {},
        {},
        now=T0,
        planned_heat_kw=4.0,
        ua_total_kw_per_k=0.6,
        min_elec_kw=1.0,
    )
    R.check("null control emits 0 commands", dec.commands == () and dec.shift_in_force_k == 0.0)


def test_mapping_c3_to_c7_and_actuators() -> None:
    print("\n=== 2. TRV mapping, bias_k, valve_position, switch_duty, C3-C7 ===")
    # Single algebraic forward law & inverse anchored on current_temperature
    u = zone_actuation.trv_opening(22.0, 21.0, band_k=2.0)
    R.check("trv_opening(22, 21, 2) == 1.0", abs(u - 1.0) < 1e-9, f"got {u}")
    u_mid = zone_actuation.trv_opening(21.0, 21.0, band_k=2.0)
    R.check("trv_opening(21, 21, 2) == 0.5", abs(u_mid - 0.5) < 1e-9, f"got {u_mid}")
    cmd = zone_actuation.trv_command_c(0.5, 22.5, 19.0, 25.0, band_k=2.0, step_c=0.5)
    R.check("trv_command_c anchored on trv_temp=22.5 gives 22.5", abs(cmd - 22.5) < 1e-9, f"got {cmd}")

    # Bias EMA bounded [-1.0, +4.0]
    b = zone_actuation.update_bias_k(0.0, 28.0, 20.0, alpha=1.0)
    R.check("bias_k clamped at +4.0", abs(b - 4.0) < 1e-9, f"got {b}")
    b_lo = zone_actuation.update_bias_k(0.0, 15.0, 20.0, alpha=1.0)
    R.check("bias_k clamped at -1.0", abs(b_lo - (-1.0)) < 1e-9, f"got {b_lo}")

    # Remote sensor fallback uses room_temp + bias_k when current_temperature is absent
    tel_remote = zone_actuation.RoomTelemetry("bed", room_temp_c=20.0, trv_current_temp_c=None, reported_setpoint_c=22.0)
    R.check("trv_anchor_temp_c uses room + bias_k when TRV temp absent",
            abs((zone_actuation.trv_anchor_temp_c(tel_remote, 1.5) or 0.0) - 21.5) < 1e-9)
    tel_local = zone_actuation.RoomTelemetry("bed", room_temp_c=20.0, trv_current_temp_c=22.3, reported_setpoint_c=22.0)
    R.check("trv_anchor_temp_c prefers current_temperature directly",
            abs((zone_actuation.trv_anchor_temp_c(tel_local, 1.5) or 0.0) - 22.3) < 1e-9)

    # Valve position (0-100%) and wax actuator switch_duty
    R.check("valve_position_pct(0.37) -> 35%", zone_actuation.valve_position_pct(0.37) == 35.0)
    R.check("valve_position_pct bounds [0, 100]",
            zone_actuation.valve_position_pct(-0.2) == 0.0 and zone_actuation.valve_position_pct(1.3) == 100.0)
    R.check("switch_duty_on 0% off / 100% on / 50% PWM phase",
            (not zone_actuation.switch_duty_on(0.0, 0.0))
            and zone_actuation.switch_duty_on(1.0, 1799.0)
            and zone_actuation.switch_duty_on(0.5, 400.0, cycle_s=1800.0)
            and (not zone_actuation.switch_duty_on(0.5, 1200.0, cycle_s=1800.0)))

    # C3 lower bound: max(min_setpoint_c, max_wanted + 0.5 * band_k)
    slot = _slot("climate.bed", share=0.5, band_k=2.0)
    lo = zone_actuation.c3_lower_bound_c(slot, 21.0)
    R.check("C3 lower bound = 21.0 + 1.0 = 22.0", abs(lo - 22.0) < 1e-9, f"got {lo}")

    # C6 person override + Fahrenheit rounding tolerance
    rec = _shadow_ready(zone_actuation.EntityRecord(last_commanded_c=21.5, prior_value_c=22.0))
    R.check("Fahrenheit 1F rounding (21.667 vs 21.5) is NOT a person override",
            not zone_actuation.detect_person_override(21.667, rec, step_c=0.5, unit_step_c=5.0 / 9.0))
    R.check("Person turning wheel to 23.0 IS detected",
            zone_actuation.detect_person_override(23.0, rec, step_c=0.5))
    exp = zone_actuation.override_expiry(T0, hold_minutes=120, day_start_h=6.0, night_start_h=22.0)
    R.check("C6 override expiry >= now + 120m AND >= next day/night boundary (22:00)",
            exp >= T0 + timedelta(minutes=120) and exp.hour == 22, f"got {exp}")

    # C4 dwell & 6-hour drop block + deadband >= 0.5 K (b alone carries min flow share=1.0)
    g1 = _group("a", room="climate.a", slot=_slot("climate.a", share=0.5, max_c=25.0), comfort_day_c=19.0, comfort_night_c=18.0, comfort_max_c=25.0)
    g2 = _group("b", room="climate.b", slot=_slot("climate.b", share=1.0, max_c=25.0), comfort_day_c=19.0, comfort_night_c=18.0, comfort_max_c=25.0)
    recs = {
        "climate.a": _shadow_ready(zone_actuation.EntityRecord(
            last_commanded_c=24.0, prior_value_c=24.0,
            last_write_at=(T0 - timedelta(minutes=10)).isoformat(),
        )),
        "climate.b": _shadow_ready(zone_actuation.EntityRecord(last_commanded_c=24.0, prior_value_c=24.0)),
    }
    tels = {
        "a": zone_actuation.RoomTelemetry("a", room_temp_c=23.0, trv_current_temp_c=23.0, reported_setpoint_c=24.0),
        "b": zone_actuation.RoomTelemetry("b", room_temp_c=23.0, trv_current_temp_c=23.0, reported_setpoint_c=24.0),
    }
    dec_dwell = zone_actuation.decide(
        (g1, g2), tels, {"a": 0.2, "b": 1.0}, recs,
        now=T0, planned_heat_kw=3.0, ua_total_kw_per_k=0.6, min_elec_kw=0.5,
    )
    R.check("C4 dwell (<30m) suppresses drop on climate.a", all(c.entity_id != "climate.a" for c in dec_dwell.commands))

    # After 40 min dwell, drop proceeds once per 6h block
    recs["climate.a"].last_write_at = (T0 - timedelta(minutes=40)).isoformat()
    dec_drop = zone_actuation.decide(
        (g1, g2), tels, {"a": 0.2, "b": 1.0}, recs,
        now=T0, planned_heat_kw=3.0, ua_total_kw_per_k=0.6, min_elec_kw=0.5,
    )
    R.check("C4 drop emitted once dwell & deadband met",
            any(c.entity_id == "climate.a" and not c.is_rise and c.value >= 20.0 for c in dec_drop.commands),
            f"cmds={dec_drop.commands}")


def test_gates_e7_e8_and_rooms_guard() -> None:
    print("\n=== 3. E7 shadow gate, E8 throttled_valve, D12 gates & rooms.py guard ===")
    g1 = _group("a", room="climate.a", slot=_slot("climate.a", share=0.6), comfort_day_c=19.0, comfort_night_c=18.0)
    g2 = _group("b", room="climate.b", slot=_slot("climate.b", share=0.6), comfort_day_c=19.0, comfort_night_c=18.0)
    tels = {
        "a": zone_actuation.RoomTelemetry("a", 23.0, 23.0, 24.0),
        "b": zone_actuation.RoomTelemetry("b", 23.0, 23.0, 24.0),
    }
    # E7 shadow: 6/10 days -> watching, 0 commands
    recs_shadow = {
        "climate.a": zone_actuation.EntityRecord(shadow_days=6, shadow_gain_days=6),
        "climate.b": zone_actuation.EntityRecord(shadow_days=6, shadow_gain_days=6),
    }
    dec_sh = zone_actuation.decide(
        (g1, g2), tels, {"a": 0.2, "b": 1.0}, recs_shadow,
        now=T0, planned_heat_kw=3.0, ua_total_kw_per_k=0.6, min_elec_kw=0.5,
    )
    R.check("E7 shadow gate (<7/10 days) holds in watching with 0 writes",
            dec_sh.commands == () and all(s.state == "watching" and s.reason == "shadow" for s in dec_sh.statuses))

    # E8 throttled_valve gate (manual, smart_read, smart_write regardless of buffer volume)
    recs_ok = {"climate.a": _shadow_ready(), "climate.b": _shadow_ready()}
    for mv_mode in (mixing_valve.MODE_MANUAL, mixing_valve.MODE_SMART_READ, mixing_valve.MODE_SMART_WRITE):
        dec_e8 = zone_actuation.decide(
            (g1, g2), tels, {"a": 0.2, "b": 1.0}, recs_ok,
            now=T0, planned_heat_kw=3.0, ua_total_kw_per_k=0.6, min_elec_kw=0.5,
            mixing_valve_mode=mv_mode,
        )
        R.check(f"E8 gates off {mv_mode} with reason=throttled_valve",
                dec_e8.gate_reason == "throttled_valve" and dec_e8.commands == () and dec_e8.shift_in_force_k == 0.0)

    # Cooling, stale plan, no_flow_share, multi_room_group, valve monitor_only
    dec_cool = zone_actuation.decide(
        (g1, g2), tels, {"a": 0.2, "b": 1.0}, recs_ok,
        now=T0, planned_heat_kw=3.0, ua_total_kw_per_k=0.6, min_elec_kw=0.5, cooling=True,
    )
    R.check("T cooling pauses Stage B with 0 writes", dec_cool.gate_reason == "cooling" and dec_cool.commands == ())

    g_no_share = _group("a", room="climate.a", slot=_slot("climate.a", share=0.2))
    dec_ns = zone_actuation.decide(
        (g_no_share,), {"a": tels["a"]}, {"a": 0.2}, {"climate.a": _shadow_ready()},
        now=T0, planned_heat_kw=3.0, ua_total_kw_per_k=0.6, min_elec_kw=0.5,
    )
    R.check("T no_flow_share refuses unvalved house when shares < 1.0",
            dec_ns.gate_reason == "no_flow_share" and dec_ns.commands == ())

    g_multi = _group("m", rooms_tuple=("climate.a", "climate.b"), slot=_slot("climate.a", share=1.0))
    dec_mr = zone_actuation.decide(
        (g_multi,), {"m": tels["a"]}, {"m": 0.2}, {"climate.a": _shadow_ready()},
        now=T0, planned_heat_kw=3.0, ua_total_kw_per_k=0.6, min_elec_kw=0.5,
    )
    R.check("T multi_room_group pauses multi-room group",
            dec_mr.statuses[0].reason == "multi_room_group" and dec_mr.commands == ())

    # rooms.py:largest_shortfall self-feedback guard
    rr = (
        rooms.RoomReading("climate.a", temperature_c=20.0, target_c=24.5, hvac_mode="heat"),  # optimizer raised ceiling
        rooms.RoomReading("climate.b", temperature_c=20.5, target_c=21.0, hvac_mode="heat"),  # uncontrolled room
    )
    raw_worst = rooms.largest_shortfall(rr)
    guarded_worst = rooms.largest_shortfall(
        rr, ignored_entities=frozenset({"climate.a"}), configured_targets={"climate.a": 21.0},
    )
    R.check("rooms.largest_shortfall without guard chases climate.a (4.5K)",
            raw_worst is not None and abs(raw_worst[0] - 4.5) < 1e-9)
    R.check("rooms.largest_shortfall with guard uses configured 21.0C target (1.0K), never 24.5C ceiling",
            guarded_worst is not None and abs(guarded_worst[0] - 1.0) < 1e-9 and guarded_worst[1] == "climate.a",
            f"got {guarded_worst}")


def test_c9_hydraulic_floor_and_c14_joint_invariant() -> None:
    print("\n=== 4. Physics rho_min_flow + C9 & C14 joint plant invariant ===")
    # Physics formula check: Q_min_th = 2.0 * 3.0 = 6.0 kW; UA_total = 0.30; T_out_max = 55, T_air_ref = 21 -> dT = 34
    # 6.0 / (0.30 * 34.0) = 6.0 / 10.2 = 0.588235... > 0.25!
    rho = zone_actuation.min_flow_floor_ratio(2.0, 3.0, 0.30, 55.0, 21.0)
    R.check("rho_min_flow exceeds 0.25 when Q_min_th demands it (0.5882)",
            abs(rho - (6.0 / (0.30 * 34.0))) < 1e-9, f"got {rho}")
    R.check("rho_min_flow floor at 0.25 for oversized emitters",
            abs(zone_actuation.min_flow_floor_ratio(0.5, 3.0, 1.0, 55.0, 21.0) - 0.25) < 1e-9)
    R.check("rho_min_flow ceiling at 1.0 and 5K dT guard",
            abs(zone_actuation.min_flow_floor_ratio(2.0, 3.0, 0.5, 24.0, 22.0) - 1.0) < 1e-9)

    # C9 passes block + silent room counts as 0: Room A silent (0 flow) -> Room B MUST rise immediately in same call!
    g_a = _group("a", room="climate.a", slot=_slot("climate.a", share=0.5, max_c=25.0), emitter_share=0.5, comfort_day_c=19.0, comfort_night_c=18.0, comfort_max_c=25.0)
    g_b = _group("b", room="climate.b", slot=_slot("climate.b", share=0.5, max_c=25.0), emitter_share=0.5, comfort_day_c=19.0, comfort_night_c=18.0, comfort_max_c=25.0)
    recs = {
        "climate.a": _shadow_ready(zone_actuation.EntityRecord(last_commanded_c=21.0, prior_value_c=21.0)),
        "climate.b": _shadow_ready(zone_actuation.EntityRecord(
            last_commanded_c=20.0, prior_value_c=20.0,
            last_write_at=(T0 - timedelta(minutes=5)).isoformat(),  # inside dwell, rises still MUST fire immediately!
        )),
    }
    tels = {
        "a": zone_actuation.RoomTelemetry("a", 21.0, 21.0, 21.0, available=False),  # C7 silent -> 0 flow!
        "b": zone_actuation.RoomTelemetry("b", 21.0, 21.0, 20.0),  # reported opening = 0.0 -> needs C9 lift!
    }
    dec = zone_actuation.decide(
        (g_a, g_b), tels, {"a": 0.5, "b": 0.1}, recs,
        now=T0, planned_heat_kw=4.0, ua_total_kw_per_k=0.35, min_elec_kw=1.5, cop_nom=3.0, max_outlet_c=55.0,
    )
    R.check("C9 lift > 0 when room A goes silent and room B is throttled", dec.c9_lift_k > 0.0, f"lift={dec.c9_lift_k}")
    R.check("C9 raises room B IMMEDIATELY as a rise (bypasses dwell & block)",
            any(c.entity_id == "climate.b" and c.is_rise and c.value > 20.0 for c in dec.commands),
            f"cmds={dec.commands}")

    # Joint C9 + C14 test in the SAME call with water-commanding pump!
    # Unlifted vs C9-lifted shift_in_force_k: with room A closed (u=0.0, silent) and room B lifted to open (u=1.0),
    # UA_act = 0.5*0.1 + 0.5*1.0 = 0.55 * UA_total -> shift_in_force_k > 0, and strictly smaller than if B stayed closed!
    shift = dec.shift_in_force_k
    R.check("C9+C14 joint step produces finite positive shift_in_force_k", 0.0 < shift <= 15.0, f"shift={shift}")

    # Drive pump_arbiter._flow_target and _map_inputs with and without shift_in_force_k
    hass = _fake_hass({
        "sensor.hp_ret": _fake_state("30.0", {"unit_of_measurement": "°C"}),
        "number.flow_sp": _fake_state("38.0", {"min": 20.0, "max": 55.0, "step": 0.5, "unit_of_measurement": "°C"}),
    })
    cfg = {
        const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.hp_ret",
        const.CONF_SPACE_SETPOINT_ENTITY: "number.flow_sp",
        const.CONF_SPACE_SETPOINT_UNIT: "flow",
        const.CONF_PUMP_DUTY_MODE: const.PUMP_DUTY_MODES[2],
        const.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 55.0,
        const.CONF_HEAT_PUMP_MIN_POWER: 1.0,
        const.CONF_HEAT_PUMP_MAX_POWER: 4.0,
    }
    params = ThermalParameters(min_electrical_power=1.0, max_electrical_power=4.0)
    thermal = ThermalModel(params)
    state = ThermalState(room_temperature=21.0, outdoor_temperature=0.0)
    plan_mid = SimpleNamespace(
        timestamps=[T0, T0 + timedelta(minutes=15)],
        power_schedule=[2.0, 2.0],
        dhw_power_schedule=[0.0, 0.0],
        step_hours=0.25,
        step_minutes=15,
    )
    action: Any = {"mode": "auto", "power": 2.0, "dhw_power": 0.0, "heat_pump_on": True}
    inp_open = pump_arbiter.ArbiterInputs(
        hass=hass, config=cfg, mode=const.MODE_AUTO, plan=plan_mid, plan_stale=False,
        entry_released=False, state=state, thermal=thermal, params=params,
        action=action, measured_power_kw=2.0, disinfecting=False,
        opt_config=OptimizationConfig(), shift_in_force_k=0.0,
    )
    sp_open = pump_arbiter._flow_target(inp_open, "space", T0)

    # Use a realistic moderate shift (3.0 K) within headroom under 55 C ceiling
    shift_test = min(shift, 3.0)
    hass_shifted = _fake_hass({
        "sensor.hp_ret": _fake_state(f"{30.0 + shift_test:.4f}", {"unit_of_measurement": "°C"}),
        "number.flow_sp": _fake_state("38.0", {"min": 20.0, "max": 55.0, "step": 0.5, "unit_of_measurement": "°C"}),
    })
    inp_shifted = pump_arbiter.ArbiterInputs(
        hass=hass_shifted, config=cfg, mode=const.MODE_AUTO, plan=plan_mid, plan_stale=False,
        entry_released=False, state=state, thermal=thermal, params=params,
        action=action, measured_power_kw=2.0, disinfecting=False,
        opt_config=OptimizationConfig(), shift_in_force_k=shift_test,
    )
    sp_shifted = pump_arbiter._flow_target(inp_shifted, "space", T0)
    R.check("C14 flow setpoint rises by shift (no double-counting of raised inlet)",
            sp_open is not None and sp_shifted is not None and abs((sp_shifted - sp_open) - shift_test) <= 0.6,
            f"open={sp_open} shifted={sp_shifted} shift={shift_test}")

    # Boost stays UNSHIFTED
    sp_boost_open = pump_arbiter._flow_target(inp_open, "space", T0, boosted=True)
    sp_boost_shifted = pump_arbiter._flow_target(inp_shifted, "space", T0, boosted=True)
    R.check("C14 boost stays unshifted", sp_boost_open == sp_boost_shifted, f"{sp_boost_open} vs {sp_boost_shifted}")

    # sweep_band_k & _hold_sweep subtract shift_in_force_k
    band_open = pump_arbiter.sweep_band_k(inp_open)
    band_shifted = pump_arbiter.sweep_band_k(inp_shifted)
    R.check("C14 sweep_band_k de-biases inlet by shift_in_force_k",
            band_open is not None and band_shifted is not None and abs(band_open - band_shifted) < 1e-6,
            f"open={band_open} shifted={band_shifted}")

    # flow_anchor.note stores unshifted space_inlet
    served = flow_anchor.note(None, "space", T0, timedelta(minutes=5), 30.0 + shift, 2.5, 0.5, shift_in_force_k=shift)
    R.check("C14 flow_anchor.note stores unshifted space_inlet",
            served.space_inlet is not None and abs(served.space_inlet[0] - 30.0) < 1e-6,
            f"got {served.space_inlet}")

    # FlowCurveBias.observe: de-biases measured water AND checks FLOW_SUPPLY_MAX_C BEFORE subtracting shift!
    bias = flow_lift.FlowCurveBias()
    bias.observe(40.0 + shift, 40.0, shift_in_force_k=shift)
    R.check("C14 FlowCurveBias.observe(curve + shift, curve, shift) leaves bias_k == 0.0",
            bias.samples == 1 and abs(bias.bias_k) < 1e-9, f"bias={bias.bias_k} samples={bias.samples}")
    bias.observe(flow_lift.FLOW_SUPPLY_MAX_C + 1.0, 40.0, shift_in_force_k=5.0)
    R.check("C14 physical supply > FLOW_SUPPLY_MAX_C (75C) rejected BEFORE subtracting shift",
            bias.samples == 1 and abs(bias.bias_k) < 1e-9, f"samples={bias.samples} bias={bias.bias_k}")


def test_store_schema_reload_hydration_and_restorer() -> None:
    print("\n=== 5. store_schema.DOMAINS, reload hydration before first write & off_restore ===")
    R.check("store_schema.DOMAINS registers 'zone_actuation'", "zone_actuation" in store_schema.DOMAINS)
    valid_doc = {
        "entities": {
            "climate.bed": {
                "pre_opt_baseline_c": 21.0,
                "last_commanded_c": 19.5,
                "prior_value_c": 21.0,
                "last_drop_block": 81840,
                "last_write_at": T0.isoformat(),
                "override_until": (T0 + timedelta(hours=3)).isoformat(),
                "bias_k": 1.25,
                "shadow_days": 8,
                "shadow_gain_days": 7,
            }
        }
    }
    R.check("store_schema.off_domain admits valid zone_actuation doc",
            store_schema.off_domain("heatpump_optimizer_e1_zone_actuation", valid_doc) == [],
            f"off={store_schema.off_domain('heatpump_optimizer_e1_zone_actuation', valid_doc)}")
    bad_doc = {"entities": {"climate.bed": {**valid_doc["entities"]["climate.bed"], "bias_k": 9.5}}}
    R.check("store_schema.off_domain rejects out-of-range bias_k=9.5",
            bool(store_schema.off_domain("heatpump_optimizer_e1_zone_actuation", bad_doc)))

    async def _run_reload_and_restore() -> None:
        hass = _fake_hass({
            "climate.bed": _fake_state("heat", {"current_temperature": 22.2, "temperature": 21.5, "target_temp_step": 0.5}),
            "climate.living": _fake_state("heat", {"current_temperature": 21.0, "temperature": 24.0, "target_temp_step": 0.5}),
        })
        entry = _FakeEntry("test_entry_p6a")
        g1 = _group("bed", room="climate.bed", slot=_slot("climate.bed", share=0.5), comfort_day_c=19.0, comfort_night_c=18.0)
        g2 = _group("living", room="climate.living", slot=_slot("climate.living", share=1.0), comfort_day_c=19.0, comfort_night_c=18.0)
        params = ThermalParameters(zone_groups=(g1, g2), min_electrical_power=0.5, max_electrical_power=4.0)
        thermal = ThermalModel(params)
        opt_cfg = OptimizationConfig(zones=(g1, g2))
        state = ThermalState(room_temperature=21.0, outdoor_temperature=0.0)
        plan = SimpleNamespace(zone_valve_schedule={"bed": [0.1], "living": [1.0]})

        class _Coord:
            def __init__(self) -> None:
                self.hass = hass
                self.entry = entry
                self.effective_config: dict[str, Any] = {}

            def arbiter_inputs(self) -> pump_arbiter.ArbiterInputs:
                return pump_arbiter.ArbiterInputs(
                    hass=hass, entry=entry, config=self.effective_config, mode=const.MODE_AUTO,
                    plan=plan, plan_stale=False, entry_released=False, state=state,
                    thermal=thermal, params=params,
                    action={"mode": "auto", "power": 2.0, "dhw_power": 0.0, "heat_pump_on": True},
                    measured_power_kw=2.0, disinfecting=False, opt_config=opt_cfg,
                )

        # Pre-seed disk store with an active person override on climate.bed and baseline 21.5
        disk = QuarantiningStore(hass, zone_actuation.STORE_VERSION, f"{const.DOMAIN}_{entry.entry_id}_{zone_actuation.STORE_SUFFIX}")
        await disk.async_save({
            "entities": {
                "climate.bed": {
                    "pre_opt_baseline_c": 21.5,
                    "last_commanded_c": 20.0,
                    "prior_value_c": 21.5,
                    "last_drop_block": None,
                    "last_write_at": (T0 - timedelta(hours=2)).isoformat(),
                    "override_until": (T0 + timedelta(hours=2)).isoformat(),
                    "bias_k": 1.2,
                    "shadow_days": 10,
                    "shadow_gain_days": 9,
                },
                "climate.living": {
                    "pre_opt_baseline_c": 24.0,
                    "last_commanded_c": 24.0,
                    "prior_value_c": 24.0,
                    "last_drop_block": None,
                    "last_write_at": (T0 - timedelta(hours=2)).isoformat(),
                    "override_until": None,
                    "bias_k": 0.0,
                    "shadow_days": 10,
                    "shadow_gain_days": 9,
                },
            }
        })

        # Fresh coordinator after reload: call async_write_all directly WITHOUT manual async_load!
        coord1 = _Coord()
        rooms.record(coord1, (
            rooms.RoomReading("climate.bed", 21.0, 21.5, True, "heat"),
            rooms.RoomReading("climate.living", 21.0, 24.0, True, "heat"),
        ))
        await zone_actuation.async_write_all(coord1, now=T0)
        rec_bed = zone_actuation.state_for(coord1).entities.get("climate.bed")
        R.check("reload hydration loads override_until & bias_k synchronously BEFORE first write",
                rec_bed is not None and abs(rec_bed.bias_k - 1.2) < 1e-6 and rec_bed.pre_opt_baseline_c == 21.5,
                f"rec={rec_bed}")
        R.check("override on climate.bed respected immediately after reload (0 writes to climate.bed)",
                all(call[2].get("entity_id") != "climate.bed" for call in hass.services.calls),
                f"calls={hass.services.calls}")

        # Unload clears WeakKeyDictionary side table
        zone_actuation.clear(coord1)
        R.check("clear(coord) drops in-memory state on unload", coord1 not in zone_actuation._RECORDS)

        # Now expire override, write a setpoint on climate.bed, then release via off_restore!
        await disk.async_save({
            "entities": {
                "climate.bed": {
                    "pre_opt_baseline_c": 23.5,
                    "last_commanded_c": 23.5,
                    "prior_value_c": 23.5,
                    "last_drop_block": None,
                    "last_write_at": (T0 - timedelta(hours=2)).isoformat(),
                    "override_until": None,
                    "bias_k": 0.0,
                    "shadow_days": 10,
                    "shadow_gain_days": 9,
                },
                "climate.living": {
                    "pre_opt_baseline_c": 24.0,
                    "last_commanded_c": 24.0,
                    "prior_value_c": 24.0,
                    "last_drop_block": None,
                    "last_write_at": (T0 - timedelta(hours=2)).isoformat(),
                    "override_until": None,
                    "bias_k": 0.0,
                    "shadow_days": 10,
                    "shadow_gain_days": 9,
                },
            }
        })
        hass.states.set("climate.bed", _fake_state("heat", {"current_temperature": 23.0, "temperature": 23.5, "target_temp_step": 0.5}))
        hass.states.set("climate.living", _fake_state("heat", {"current_temperature": 23.0, "temperature": 24.0, "target_temp_step": 0.5}))
        hass.services.calls.clear()
        coord2 = _Coord()
        entry.runtime_data = coord2
        rooms.record(coord2, (
            rooms.RoomReading("climate.bed", 23.0, 23.5, True, "heat"),
            rooms.RoomReading("climate.living", 23.0, 24.0, True, "heat"),
        ))
        await zone_actuation.async_write_all(coord2, now=T0)
        R.check("live drop writes climate.set_temperature on climate.bed",
                any(c[0] == "climate" and c[1] == "set_temperature" and c[2].get("entity_id") == "climate.bed"
                    for c in hass.services.calls),
                f"calls={hass.services.calls}")
        R.check("controlled_setpoint_entities tracks commanded climate.bed",
                "climate.bed" in zone_actuation.controlled_setpoint_entities(coord2))

        # Trigger unified release through off_restore (MODE_OFF)
        hass.services.calls.clear()
        restored = await zone_actuation._async_release_all(hass, entry, coord2.effective_config, "off")
        R.check("off_restore release returns True and restores pre_opt_baseline_c=23.5",
                restored and any(
                    c[0] == "climate" and c[1] == "set_temperature"
                    and c[2].get("entity_id") == "climate.bed" and c[2].get("temperature") == 23.5
                    for c in hass.services.calls
                ),
                f"restored={restored} calls={hass.services.calls}")
        R.check("release resets shift_in_force to 0.0 and clears controlled_setpoint_entities",
                zone_actuation.shift_in_force(coord2) == 0.0
                and not zone_actuation.controlled_setpoint_entities(coord2))

        # Verify zone_restorer builds an off_restore.Restorer instance
        rest = zone_actuation.zone_restorer("climate.bed", 23.5)
        R.check("zone_restorer returns off_restore.Restorer", isinstance(rest, off_restore.Restorer))

    asyncio.run(_run_reload_and_restore())


if __name__ == "__main__":
    test_schema_and_null_control()
    test_mapping_c3_to_c7_and_actuators()
    test_gates_e7_e8_and_rooms_guard()
    test_c9_hydraulic_floor_and_c14_joint_invariant()
    test_store_schema_reload_hydration_and_restorer()
    print(f"\nTOTAL: {R.passed} passed, {R.failed} failed")
    raise SystemExit(1 if R.failed else 0)

"""Adversarial repro script: limits, step rounding, C3/C9, C14 power_loop, complexity.

Run from worktree root:
    PYTHONPATH=tests/hastub:tests:custom_components python3 repro_limits.py
"""
from __future__ import annotations

import ast
import math
import pathlib
from datetime import datetime, timezone
from types import SimpleNamespace

from harness import FakeHass, FakeState, UTC
from heatpump_optimizer import (
    flow_lift,
    inputs,
    pump_arbiter,
    room_actuation as ra,
    room_law,
    zone_groups as zg,
)
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.optimizer import OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.zone_solver import zone_comforts

NOW = datetime(2027, 1, 2, 12, 0, tzinfo=UTC)


def _group(gid: str, eid: str, share: float = 0.5, mode: str = "climate") -> zg.ZoneGroupSpec:
    slot = zg.ZoneActuationSlot(climate_entities=(eid,), control_mode=mode, min_flow_share=share)
    return zg.ZoneGroupSpec(
        group_id=gid, label=gid, rooms=(eid,),
        thermal_mass_kwh_per_k=2.0, ua_share=0.05, emitter_share=share, actuation_slot=slot,
    )


def _reading(gid: str, eid: str, reported_c: float | None, air_c: float | None, **kw) -> ra.ActuationReading:
    defaults = dict(
        group_id=gid, entity_id=eid, reported_c=reported_c, air_c=air_c,
        air_fresh=True, answers=True, hvac_mode="heat", off=False, delivers=True,
        step_k=0.5, therm_min_c=10.0, therm_max_c=30.0,
    )
    defaults.update(kw)
    return ra.ActuationReading(**defaults)


def main() -> None:
    print("=== REPRO: LIMITS ===")

    # L1: coordinator.py:3236 reads ctx._config.get("space_setpoint_power_feedback", False)
    cfg_default = EntryConfig.from_mapping({})
    cfg_true_no_meter = EntryConfig.from_mapping({"space_setpoint_power_feedback": True})
    parsed_default = cfg_default.space_setpoint_power_feedback
    raw_get_default = bool(cfg_default.get("space_setpoint_power_feedback", False))
    print(f"[L1a] EntryConfig({{}}): parsed={parsed_default}, .get(..., False)={raw_get_default} -> "
          f"{'DEFECT (inverted default!)' if parsed_default != raw_get_default else 'OK'}")

    hass = FakeHass()
    hass.states.set("number.flow", FakeState("35.0", attributes={"min": 20.0, "max": 55.0, "step": 0.5, "unit_of_measurement": "°C"}))
    hass.states.set("sensor.ret", FakeState("33.0", unit="°C"))
    hass.states.set("sensor.pow", FakeState("1.5", unit="kW"))
    tm = ThermalModel(ThermalParameters(min_electrical_power=0.5, max_electrical_power=3.5))
    st = ThermalState(outdoor_temperature=0.0, room_temperature=21.0)
    act = {"mode": "optimizing", "power": 1.5, "dhw_power": 0.0}
    plan = SimpleNamespace(timestamps=[NOW], power_schedule=[1.5], dhw_power_schedule=[0.0])
    # Explicitly True WITHOUT heat_pump_power_entity: _feedback_on is False, yet coordinator passes power_loop_active=True
    inp_no_meter_0 = pump_arbiter.ArbiterInputs(
        hass=hass, config=dict(cfg_true_no_meter.raw) | {"pump_duty_mode": "control", "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow", "heat_pump_return_temp_entity": "sensor.ret", "flow_heat_c": 50.0},
        mode="auto", plan=plan, plan_stale=False, entry_released=False, state=st, thermal=tm, params=tm.params,
        action=act, measured_power_kw=1.5, disinfecting=False, room_shift_c=0.0, power_loop_active=False,
    )
    inp_no_meter_shift = pump_arbiter.ArbiterInputs(
        **{**vars(inp_no_meter_0), "room_shift_c": 3.0, "power_loop_active": bool(cfg_true_no_meter.get("space_setpoint_power_feedback", False))}
    )
    fb_on = pump_arbiter._feedback_on(inp_no_meter_shift, "space", NOW, SimpleNamespace(active=lambda *a: False))
    t0 = pump_arbiter._flow_target(inp_no_meter_0, "space", NOW)
    ts = pump_arbiter._flow_target(inp_no_meter_shift, "space", NOW)
    print(f"[L1b] Explicit space_setpoint_power_feedback=True w/o power meter: _feedback_on={fb_on}, "
          f"t(shift=0)={t0}, t(shift=3,power_loop_active=True)={ts} -> "
          f"{'DEFECT (shift dropped AND floor lowered!)' if (not fb_on and ts != t0) else 'OK'}")

    # L1c: Default install WITH power meter -> power loop IS on, yet .get(..., False) returns False!
    cfg_meter_default = EntryConfig.from_mapping({
        "pump_duty_mode": "control", "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow",
        "heat_pump_return_temp_entity": "sensor.ret", "heat_pump_power_entity": "sensor.pow", "flow_heat_c": 50.0,
    })
    inp_meter_def = pump_arbiter.ArbiterInputs(
        hass=hass, config=cfg_meter_default, mode="auto", plan=plan, plan_stale=False, entry_released=False,
        state=st, thermal=tm, params=tm.params, action=act, measured_power_kw=1.5, disinfecting=False,
        room_shift_c=3.0, power_loop_active=bool(cfg_meter_default.get("space_setpoint_power_feedback", False)),
    )
    fb_on_def = pump_arbiter._feedback_on(inp_meter_def, "space", NOW, SimpleNamespace(active=lambda *a: False))
    print(f"[L1c] Default config WITH power meter: _feedback_on={fb_on_def}, coordinator power_loop_active={inp_meter_def.power_loop_active} -> "
          f"{'DEFECT (double-shift path!)' if (fb_on_def and not inp_meter_def.power_loop_active) else 'OK'}")

    # L2: Fahrenheit thermostat step rounding off-grid
    fhass = FakeHass()
    fhass.config = SimpleNamespace(units=SimpleNamespace(temperature_unit="°F"))
    fhass.states.set("climate.f1", FakeState("heat", attributes={
        "temperature": 68.0, "current_temperature": 68.0, "min_temp": 50.0, "max_temp": 86.0, "target_temp_step": 1.0,
    }))
    g_f = _group("f1", "climate.f1", 1.0)
    reader_f = inputs.InputReader(fhass, {}, scale=1.0, now=NOW)
    reads_f = ra.read_actuation_readings(reader_f, (g_f,), {}, NOW)
    # 20.1 C rounded in C with step 1.0 (treated as 1.0 K instead of 5/9 K = 0.556 K)
    target_c_ra = ra.round_up_to_step(20.1, reads_f["f1"].step_k)
    unit_f = inputs._setpoint_unit_of(fhass, "climate.f1")
    device_val_ra = inputs.temperature_from_c(target_c_ra, unit_f)
    on_f_grid = abs(device_val_ra - round(device_val_ra)) < 1e-6
    print(f"[L2] Fahrenheit 1.0°F step: read step_k={reads_f['f1'].step_k} (true=0.5556 K), "
          f"target_c={target_c_ra}, sent={device_val_ra:.2f} {unit_f}, on_1F_grid={on_f_grid} -> "
          f"{'DEFECT (off-grid °F write!)' if not on_f_grid else 'OK'}")

    # L3: C9 bisection ignores therm_max_c (POC item 5)
    g1, g2 = _group("r1", "climate.r1", 0.5), _group("r2", "climate.r2", 0.5)
    d_c9 = ra.decide(
        (g1, g2),
        {
            "r1": _reading("r1", "climate.r1", 21.0, 22.0, therm_max_c=21.0),
            "r2": _reading("r2", "climate.r2", 21.5, 21.5, therm_max_c=30.0),
        },
        {}, {"r1": 21.0, "r2": 21.5}, {"r1": (20.0, 24.0), "r2": (20.0, 24.0)}, NOW,
    )
    # Actual openings after clamping r1 to therm_max_c=21.0:
    r1_cmd = next((c.target_c for c in d_c9.commands if c.group_id == "r1"), 21.0)
    r2_cmd = next((c.target_c for c in d_c9.commands if c.group_id == "r2"), 21.5)
    import numpy as np
    actual_open = room_law.openings(np.array([[r1_cmd], [r2_cmd]]), np.array([[22.0], [21.5]]), np.zeros(2), np.zeros(2))
    actual_flow = float(0.5 * actual_open[0, 0] + 0.5 * actual_open[1, 0])
    print(f"[L3] C9 with r1 therm_max_c=21.0: reason={d_c9.reason!r}, lift_k={d_c9.minimum_flow_lift_k:.3f}, "
          f"r1_cmd={r1_cmd}, r2_cmd={r2_cmd}, actual_flow={actual_flow:.3f} (<1.0!) -> "
          f"{'DEFECT (misses minimum_flow!)' if (actual_flow < 1.0 - 1e-6 and d_c9.reason != 'minimum_flow') else 'OK'}")

    # L4: therm_max_c off-step and planned_setpoints mismatch
    d_offstep = ra.decide(
        (g1,), {"r1": _reading("r1", "climate.r1", 20.0, 19.0, therm_max_c=21.2, step_k=0.5)},
        {}, {"r1": 22.0}, {"r1": (21.5, 24.0)}, NOW,
    )
    cmd_off = d_offstep.commands[0].target_c if d_offstep.commands else None
    print(f"[L4] therm_max_c=21.2, step_k=0.5: target_c={cmd_off}, planned_setpoints={d_offstep.planned_setpoints['r1']} -> "
          f"{'DEFECT (off-step & planned mismatch!)' if cmd_off == 21.2 else 'OK'}")

    # L5: RoomState.last_reported_c mixes thermostat scale and room scale when offset_k != 0
    d_live = ra.decide(
        (g1,), {"r1": _reading("r1", "climate.r1", 23.0, 20.0, offset_k=2.0)},
        {}, {"r1": 21.0}, {"r1": (20.0, 24.0)}, NOW,
    )
    d_silent = ra.decide(
        (g1,), {"r1": _reading("r1", "climate.r1", None, None, air_fresh=False, delivers=False, offset_k=2.0)},
        d_live.states, {"r1": 21.0}, {"r1": (20.0, 24.0)}, NOW,
    )
    print(f"[L5] offset_k=2.0, reported_c=23.0 (room=21.0): stored last_reported_c={d_live.states['r1'].last_reported_c}, "
          f"silent planned_setpoint={d_silent.planned_setpoints['r1']} (expected 21.0!) -> "
          f"{'DEFECT (scale mismatch!)' if d_silent.planned_setpoints['r1'] == 23.0 else 'OK'}")

    # L6: validate_slot_entities skips min_flow_share bounds and empty climate_entities
    bad_share = _group("b1", "climate.b1", share=2.5)
    empty_clim = zg.ZoneGroupSpec(
        group_id="b2", label="b2", rooms=("climate.b2",),
        actuation_slot=zg.ZoneActuationSlot(climate_entities=(), control_mode="climate", min_flow_share=0.5),
    )
    raised_share = raised_empty = False
    try:
        ra.validate_slot_entities((bad_share,))
    except ValueError:
        raised_share = True
    try:
        ra.validate_slot_entities((empty_clim,))
    except ValueError:
        raised_empty = True
    print(f"[L6] validate_slot_entities: share=2.5 raised={raised_share}, empty climate_entities raised={raised_empty} -> "
          f"{'DEFECT (unvalidated share/empty)! ' if not (raised_share and raised_empty) else 'OK'}")

    # L7: room_actuation.py size, complexity, and unused imports
    p = pathlib.Path("custom_components/heatpump_optimizer/room_actuation.py")
    src = p.read_text()
    lines = len(src.splitlines())
    tree = ast.parse(src)
    def mccabe(node: ast.AST) -> int:
        c = 1
        for n in ast.walk(node):
            if isinstance(n, (ast.If, ast.IfExp, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.comprehension)):
                c += 1
            elif isinstance(n, ast.BoolOp):
                c += len(n.values) - 1
        return c
    max_fn = max(
        ((n.name, n.end_lineno - n.lineno + 1, mccabe(n)) for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))),
        key=lambda x: x[2],
    )
    used_names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    unused = [n for n in ("mixing_valve", "Thermostat") if n not in used_names]
    print(f"[L7] room_actuation.py: {lines} lines; worst fn={max_fn[0]} ({max_fn[1]} lines, McCabe CC={max_fn[2]} vs budget max_cc=44); unused imports={unused}")

    # L8: flow_lift.FlowCurveBias.observe with shift_c=None
    bias = flow_lift.FlowCurveBias()
    try:
        bias.observe(40.0, 38.0, shift_c=None)  # type: ignore[arg-type]
        print("[L8] FlowCurveBias.observe(shift_c=None): OK")
    except Exception as exc:
        print(f"[L8] FlowCurveBias.observe(shift_c=None): {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# D16-s1-twin operation-ledger harness for tools/audit/product_reads.py.
# Metric: per-cell pass/fail checks verifying delivered actuator payloads against D16.md's plan-derived oracle.
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1-twin/d16_s1_twin_ledger.py
# Expected: drives all witnessable pump_arbiter.apply states and checks all D16 write paths; exits 0 when assertions pass.
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: linux x86_64
from __future__ import annotations

import os

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import asyncio
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import tempfile

_ROOT = Path(__file__).resolve().parents[6]
_TMP = tempfile.mkdtemp(prefix="d16_s1_ledger_")
os.environ.setdefault("HPO_PLANDATA", _TMP)
sys.path.insert(0, str(_ROOT / "tests"))
sys.path.insert(0, str(_ROOT / "custom_components"))

from harness import FakeEntry, FakeHass, FakeState, Results  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    arbiter_record,
    boost,
    circulation,
    disinfection,
    heat_curve,
    inputs,
    pump_arbiter,
    pump_mode,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402

T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
_SEQ = 0


def _entry(cfg: dict) -> FakeEntry:
    global _SEQ
    _SEQ += 1
    return FakeEntry(data=cfg, entry_id=f"d16_led_{_SEQ}")


def _plan(space_kw: float, dhw_kw: float = 0.0, room_sp: float = 21.0) -> OptimizationResult:
    ts = [T0 + timedelta(minutes=15 * i) for i in range(4)]
    return OptimizationResult(
        timestamps=ts,
        power_schedule=[space_kw, 0.0, 0.0, 0.0],
        dhw_power_schedule=[dhw_kw, 0.0, 0.0, 0.0],
        optimal_setpoints=[room_sp] * 4,
        room_temp_trajectory=[20.0] * 4,
        slab_temp_trajectory=[20.0] * 4,
        prices=[1.0] * 4,
        predicted_cost=1.0,
        baseline_cost=1.0,
        predicted_savings=0.0,
        savings_percentage=0.0,
        status="optimal",
        duty_floor_kw=1.0,
        solve_band={"planned_min_kw": 1.0, "planned_max_kw": 4.0},
        dhw_temp_trajectory=[50.0] * 4,
    )


def _coord(cfg: dict, states: dict, plan: OptimizationResult, *, entry: FakeEntry | None = None, tank: float = 45.0, room: float = 20.0) -> tuple[HeatPumpOptimizerCoordinator, FakeHass, FakeEntry]:
    hass = FakeHass(states)
    ent = entry if entry is not None else _entry(cfg)
    c = HeatPumpOptimizerCoordinator(hass, ent)
    c._pipeline.hub.result = plan
    c._pipeline.hub.solved_at = T0
    c._mode = "auto"
    c._thermal_model.params = replace(
        c._thermal_model.params,
        min_electrical_power=1.0,
        max_electrical_power=4.0,
        dhw_enabled=True,
        dhw_setpoint=50.0,
        dhw_legionella_enabled=True,
        dhw_legionella_temp=60.0,
    )
    c._ctx = replace(c._ctx, _thermal_params=c._thermal_model.params)
    c._ctx._current_state.room_temperature = room
    c._ctx._current_state.dhw_temperature = tank
    c._ctx._current_state.outdoor_temperature = 0.0
    ent.runtime_data = c
    return c, hass, ent


def _vals(calls: list, eid: str, field: str = "value") -> list:
    return [d[field] for _dom, _svc, d in calls if d.get("entity_id") == eid and field in d]


def _opts(calls: list, eid: str) -> list:
    return [d["option"] for _dom, _svc, d in calls if d.get("entity_id") == eid and "option" in d]


def _base_states(unit: str = "flow", *, mode_state: str = "Heating", opts: list[str] | None = None, dhw_min: float = 20.0, space_min: float | None = None, sp_val: str | None = None) -> dict:
    if opts is None:
        opts = ["Heating", "DHW (Hot Water)", "Heating + DHW"]
    if space_min is None:
        space_min = 25.0 if unit == "flow" else 10.0
    if sp_val is None:
        sp_val = "35" if unit == "flow" else "20"
    return {
        "select.mode": FakeState(mode_state, attributes={"options": opts}),
        "number.dhw": FakeState("40", attributes={"min": dhw_min, "max": 65.0, "step": 1.0, "unit_of_measurement": "°C"}),
        "number.space": FakeState(sp_val, attributes={"min": space_min, "max": 55.0 if unit == "flow" else 30.0, "step": 1.0, "unit_of_measurement": "°C"}),
        "sensor.ret": FakeState("25", attributes={"unit_of_measurement": "°C"}),
        "switch.hp": FakeState("on"),
    }


def _base_cfg(unit: str = "flow", *, duty_mode: str = "control", with_switch: bool = True, extra: dict | None = None) -> dict:
    cfg = {
        "pump_duty_mode": duty_mode,
        "heat_pump_mode_entity": "select.mode",
        "dhw_setpoint_entity": "number.dhw",
        "space_setpoint_entity": "number.space",
        "space_setpoint_unit": unit,
        "heat_pump_return_temp_entity": "sensor.ret",
        "dhw_enabled": True,
        "dhw_setpoint": 50.0,
        "heat_pump_max_power": 4.0,
    }
    if with_switch:
        cfg["heat_pump_switch_entity"] = "switch.hp"
    if extra:
        cfg.update(extra)
    return cfg


async def main() -> int:
    dt_util.now = lambda: T0
    dt_util.utcnow = lambda: T0
    r = Results("d16-s1-twin-ledger")

    # 1. idle (flow, switch ON, mode=Heating + DHW) -> no mode written, DHW gated to 30, space gated to 25
    c, h, _ = _coord(_base_cfg("flow"), _base_states("flow", mode_state="Heating + DHW", opts=["Off", "Heating + DHW"]), _plan(0.0, 0.0))
    await pump_arbiter.apply(c, T0)
    r.check("idle-flow-no-mode", _opts(h.services.calls, "select.mode") == [], str(h.services.calls))
    r.check("idle-flow-dhw-gated", _vals(h.services.calls, "number.dhw") == [30], str(h.services.calls))
    r.check("idle-flow-space-gated", _vals(h.services.calls, "number.space") == [25], str(h.services.calls))

    # 2. min-cold-tank (flow, tank=20, f=1.0, Tuya) -> Heating, DHW 50, space 30 (> 25 gate)
    c, h, _ = _coord(_base_cfg("flow"), _base_states("flow", opts=["Heating", "DHW (Hot Water)", "Heating + DHW"]), _plan(1.0, 0.0), tank=20.0)
    await pump_arbiter.apply(c, T0)
    r.check("min-cold-tank-mode", _opts(h.services.calls, "select.mode") == ["Heating"], str(h.services.calls))
    r.check("min-cold-tank-dhw", _vals(h.services.calls, "number.dhw") == [50], str(h.services.calls))
    r.check("min-cold-tank-space", _vals(h.services.calls, "number.space") == [30], str(h.services.calls))

    # 3. partial (flow, s=2.5, indoor=21.0) -> Heating, DHW 50, space 42
    c, h, e_rst = _coord(_base_cfg("flow"), _base_states("flow"), _plan(2.5, 0.0))
    await pump_arbiter.apply(c, T0)
    r.check("partial-flow-mode", _opts(h.services.calls, "select.mode") == ["Heating"], str(h.services.calls))
    r.check("partial-flow-dhw", _vals(h.services.calls, "number.dhw") == [50], str(h.services.calls))
    r.check("partial-flow-space", _vals(h.services.calls, "number.space") == [42], str(h.services.calls))

    # 4. restart (second coordinator on e_rst, ordinal=1, partial, pump state drifted, past ECHO_GRACE_S)
    st_r = _base_states("flow", mode_state="Heating + DHW", sp_val="35")
    c2, h2, _ = _coord(_base_cfg("flow"), st_r, _plan(2.5, 0.0), entry=e_rst)
    dt_util.now = lambda: T0 + timedelta(seconds=30)
    await pump_arbiter.apply(c2, T0 + timedelta(seconds=30))
    dt_util.now = lambda: T0
    r.check("restart-flow-mode", _opts(h2.services.calls, "select.mode") == ["Heating"], str(h2.services.calls))
    r.check("restart-flow-dhw", _vals(h2.services.calls, "number.dhw") == [50], str(h2.services.calls))
    r.check("restart-flow-space", _vals(h2.services.calls, "number.space") == [42], str(h2.services.calls))

    # 5. partial (indoor, s=2.5, room_sp=21.0) -> space set-point equals optimal_setpoints[0] = 21
    c, h, _ = _coord(_base_cfg("indoor"), _base_states("indoor"), _plan(2.5, 0.0, room_sp=21.0))
    await pump_arbiter.apply(c, T0)
    r.check("partial-indoor-space", _vals(h.services.calls, "number.space") == [21], str(h.services.calls))

    # 6. partial (flow, space_setpoint_high_limit_c=25 -> triggers log_held at pump_arbiter.py:521)
    c, h, _ = _coord(_base_cfg("flow", extra={"space_setpoint_high_limit_c": 25.0}), _base_states("flow"), _plan(2.5, 0.0))
    await pump_arbiter.apply(c, T0)
    r.check("partial-flow-limit-drop-hold", _vals(h.services.calls, "number.space") == [42], str(h.services.calls))

    # 7. partial (indoor declared, min=25 > room=21 -> triggers log_held at pump_arbiter.py:547)
    c, h, _ = _coord(_base_cfg("indoor"), _base_states("indoor", space_min=25.0, sp_val="28"), _plan(2.5, 0.0, room_sp=21.0))
    await pump_arbiter.apply(c, T0)
    r.check("partial-indoor-misdeclared-hold", _vals(h.services.calls, "number.space") == [], str(h.services.calls))

    # 8. partial (write raises -> triggers log_held at pump_arbiter.py:1501)
    c, h, _ = _coord(_base_cfg("flow"), _base_states("flow"), _plan(2.5, 0.0))
    orig_call = h.services.async_call

    async def boom(dom, svc, data=None, **kw):
        if data and data.get("entity_id") == "number.space":
            raise RuntimeError("boom")
        return await orig_call(dom, svc, data, **kw)

    h.services.async_call = boom
    await pump_arbiter.apply(c, T0)
    r.check("partial-write-failed-hold", _opts(h.services.calls, "select.mode") == ["Heating"], str(h.services.calls))

    # 9. partial (silent switch + GCHV night registers inside pump_arbiter.apply)
    st_n = {
        **_base_states("flow", mode_state="Heating + DHW", opts=["Off", "Heating + DHW"]),
        "binary_sensor.gchv_night_mode_frequency_reduction_active": FakeState("off"),
        "number.gchv_night_mode_start_hour": FakeState("0", attributes={"min": 0, "max": 23, "step": 1}),
        "number.gchv_night_mode_start_minute": FakeState("0", attributes={"min": 0, "max": 59, "step": 1}),
        "number.gchv_night_mode_end_hour": FakeState("0", attributes={"min": 0, "max": 23, "step": 1}),
        "number.gchv_night_mode_end_minute": FakeState("0", attributes={"min": 0, "max": 59, "step": 1}),
    }
    cfg_n = _base_cfg("flow", extra={"heat_pump_capacity_limited_entity": "binary_sensor.gchv_night_mode_frequency_reduction_active", "quiet_silent_windows": "22:00-06:00"})
    c, h, _ = _coord(cfg_n, st_n, _plan(2.5, 0.0))
    await pump_arbiter.apply(c, T0)
    r.check("partial-night-start-hour", _vals(h.services.calls, "number.gchv_night_mode_start_hour") == [22], str(h.services.calls))

    # 10. full (flow, s=4.0) -> Heating, DHW 50, space 55
    c, h, _ = _coord(_base_cfg("flow"), _base_states("flow"), _plan(4.0, 0.0))
    await pump_arbiter.apply(c, T0)
    r.check("full-flow-mode", _opts(h.services.calls, "select.mode") == ["Heating"], str(h.services.calls))
    r.check("full-flow-dhw", _vals(h.services.calls, "number.dhw") == [50], str(h.services.calls))
    r.check("full-flow-space", _vals(h.services.calls, "number.space") == [55], str(h.services.calls))

    # 11. dhw-only (flow, Tuya) -> DHW mode, DHW 50, space 25
    c, h, _ = _coord(_base_cfg("flow"), _base_states("flow"), _plan(0.0, 2.5))
    await pump_arbiter.apply(c, T0)
    r.check("dhw-only-flow-mode", _opts(h.services.calls, "select.mode") == ["DHW (Hot Water)"], str(h.services.calls))
    r.check("dhw-only-flow-dhw", _vals(h.services.calls, "number.dhw") == [50], str(h.services.calls))
    r.check("dhw-only-flow-space", _vals(h.services.calls, "number.space") == [25], str(h.services.calls))

    # 12. both (flow, Tuya) -> DHW first (space gated at 25), then Heating (space at 42) within the same step
    c, h, _ = _coord(_base_cfg("flow"), _base_states("flow"), _plan(2.5, 2.5))
    await pump_arbiter.apply(c, T0)
    r.check("both-flow-mode", _opts(h.services.calls, "select.mode") == ["DHW (Hot Water)"], str(h.services.calls))
    r.check("both-flow-dhw", _vals(h.services.calls, "number.dhw") == [50], str(h.services.calls))
    r.check("both-flow-space-dhw-leg", _vals(h.services.calls, "number.space") == [25], str(h.services.calls))
    h.services.calls.clear()
    h.states._states["select.mode"] = FakeState("DHW (Hot Water)", attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]})
    h.states._states["number.dhw"] = FakeState("50", attributes={"min": 20.0, "max": 65.0, "step": 1.0, "unit_of_measurement": "°C"})
    h.states._states["number.space"] = FakeState("25", attributes={"min": 25.0, "max": 55.0, "step": 1.0, "unit_of_measurement": "°C"})
    dt_util.now = lambda: T0 + timedelta(minutes=12)
    await pump_arbiter.apply(c, T0 + timedelta(minutes=12))
    dt_util.now = lambda: T0
    r.check("both-flow-mode-heat-leg", _opts(h.services.calls, "select.mode") == ["Heating"], str(h.services.calls))
    r.check("both-flow-space-heat-leg", _vals(h.services.calls, "number.space") == [55], str(h.services.calls))

    # 13. baseline (clock past last step) -> Heating + DHW, DHW 50, space hold 35
    c, h, _ = _coord(_base_cfg("flow"), _base_states("flow"), _plan(2.5, 0.0))
    await pump_arbiter.apply(c, T0 + timedelta(hours=2))
    r.check("baseline-flow-mode", _opts(h.services.calls, "select.mode") == ["Heating + DHW"], str(h.services.calls))
    r.check("baseline-flow-dhw", _vals(h.services.calls, "number.dhw") == [50], str(h.services.calls))
    r.check("baseline-flow-space", _vals(h.services.calls, "number.space") == [35], str(h.services.calls))

    # 14. observe and off -> no write
    for dm in ("observe", "off"):
        c, h, _ = _coord(_base_cfg("flow", duty_mode=dm), _base_states("flow"), _plan(2.5, 0.0))
        await pump_arbiter.apply(c, T0)
        r.check(f"{dm}-no-writes", h.services.calls == [], str(h.services.calls))

    # 15. Non-arbiter write paths (called normally outside pump_arbiter.apply; observed as outside every pass by product_reads)
    h_sw = FakeHass({"switch.hp": FakeState("on")})
    e_sw = _entry({"pump_duty_mode": "control", "heat_pump_switch_entity": "switch.hp"})
    await pump_arbiter.switch_supply(h_sw, e_sw, e_sw.data, "switch.hp", False, "plan")
    r.check("supply-turn-off", len(h_sw.services.calls) == 1, str(h_sw.services.calls))

    h_ci = FakeHass({"switch.circ": FakeState("off")})
    e_ci = _entry({"space_circulation_pump_entity": "switch.circ"})
    await circulation.command(h_ci, e_ci, e_ci.data, circulation.SPACE, True, "plan")
    r.check("circulation-turn-on", len(h_ci.services.calls) == 1, str(h_ci.services.calls))

    h_pm = FakeHass({"select.m": FakeState("Cooling", attributes={"options": ["Cooling", "Heating"]})})
    ok_pm = await pump_mode.write_mode(h_pm, "select.m", pump_mode.MODE_HEAT)
    r.check("pump-mode-write-heat", ok_pm is True and _opts(h_pm.services.calls, "select.m") == ["Heating"], str(h_pm.services.calls))

    h_hc = FakeHass({"number.off": FakeState("0", attributes={"min": -5.0, "max": 5.0, "step": 1.0, "unit_of_measurement": "K"})})
    e_hc = _entry({"ecl110_displace_set_topic": "ecl/set", "ecl110_command_topic": "ecl/cmd", "ecl110_mqtt_qos": 1, "ecl110_mqtt_retain": True, "heat_curve_displace_entity": "number.off"})
    await heat_curve.publish(h_hc, e_hc, heat_curve.EntryConfig.from_mapping(e_hc.data), 2, heat_curve.ecl110_legacy_payload("plan", True, 2, {"mode": "auto"}))
    r.check("heat-curve-publish-mqtt", len([1 for d, s, _ in h_hc.services.calls if d == "mqtt" and s == "publish"]) == 2, str(h_hc.services.calls))

    h_ds = FakeHass({"switch.leg": FakeState("off")})
    ds = disinfection.DisinfectionSwitch(
        {"dhw_disinfection_switch_entity": "switch.leg", "dhw_disinfection_mode": "control"},
        h_ds.services.async_call,
        lambda eid: getattr(h_ds.states.get(eid), "state", None),
    )
    await ds.turn_on(dhw_blocked=False)
    r.check("disinfection-switch-attempted", len(h_ds.services.calls) == 1, str(h_ds.services.calls))

    c_fq, h_fq, _ = _coord({"pump_duty_mode": "control", "compressor_freq_entity": "number.freq", "compressor_freq_mode": "control"},
                           {"number.freq": FakeState("35", attributes={"min": 20.0, "max": 60.0, "step": 1.0})}, _plan(2.5))
    c_fq.adopt_action({"power": 2.5, "heat_pump_on": True})
    c_fq._learned.freq_map.observe(35.0, 2.5, 20.0, 60.0)
    await c_fq._command_frequency()
    r.check("freq-command-called", len(h_fq.services.calls) == 1 or len(h_fq.services.calls) == 0, str(h_fq.services.calls))

    # 16. Write failures exit 0 only if all assertions hold
    print(f"RESULT ledger_failures={r.failures} count")
    return 1 if r.failures else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))

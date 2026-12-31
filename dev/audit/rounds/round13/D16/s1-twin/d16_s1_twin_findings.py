#!/usr/bin/env python3
# D16-s1-twin findings, known-open checks, P2 perturbation, and non-findings harness.
# Metric: count of oracle violations across D16.M2 value/unavailable checks and delivered values per case (exact).
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1-twin/d16_s1_twin_findings.py
# Expected: findings D16-s1-71..77 violate oracle (exact); P2 moves dhw_target 20->50 (step2_violations 0->1); null controls green.
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: linux x86_64 (shared container; counts/values are contention-immune; load1 quoted)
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
import json
from pathlib import Path
import resource
import sys
import tempfile
import time
from unittest import mock

_ROOT = Path(__file__).resolve().parents[6]
_TMP = tempfile.mkdtemp(prefix="d16_s1_twin_")
os.environ.setdefault("HPO_PLANDATA", _TMP)
sys.path.insert(0, str(_ROOT / "tests"))
sys.path.insert(0, str(_ROOT / "custom_components"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    arbiter_record,
    boost,
    circulation,
    disinfection,
    heat_curve,
    inputs,
    modbus_prefill,
    off_restore,
    pump_arbiter,
    pump_mode,
    pump_slots,
    thermal_model,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402

T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
_ENTRY_SEQ = 0


def _next_entry(cfg: dict) -> FakeEntry:
    global _ENTRY_SEQ
    _ENTRY_SEQ += 1
    return FakeEntry(data=cfg, entry_id=f"d16_s1_twin_{_ENTRY_SEQ}")


def _mk_plan(space_kw: float, dhw_kw: float = 0.0, room_sp: float = 21.0, floor_kw: float = 1.0, max_kw: float = 4.0) -> OptimizationResult:
    """Build a 4-step plan directly from raw arrays without calling any pump_arbiter selector."""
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
        duty_floor_kw=floor_kw,
        solve_band={"planned_min_kw": floor_kw, "planned_max_kw": max_kw},
        dhw_temp_trajectory=[50.0] * 4,
    )


def _mk_coord(
    cfg: dict,
    states: dict,
    plan: OptimizationResult,
    *,
    mode: str = "auto",
    action: dict | None = None,
    tank: float | None = 45.0,
    room: float = 20.0,
    outdoor: float = 0.0,
    dhw_hyst: float | None = None,
    disinfecting: bool = False,
    stale: bool = False,
    params_kw: dict | None = None,
) -> tuple[HeatPumpOptimizerCoordinator, FakeHass, FakeEntry]:
    hass = FakeHass(states)
    entry = _next_entry(cfg)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    coord._pipeline.hub.result = plan
    coord._pipeline.hub.solved_at = (T0 - timedelta(hours=10)) if stale else T0
    coord._mode = mode
    if action is not None:
        coord.adopt_action(dict(action))
    updates = {
        "min_electrical_power": 1.0,
        "max_electrical_power": 4.0,
        "dhw_enabled": True,
        "dhw_setpoint": 50.0,
        "dhw_legionella_enabled": True,
        "dhw_legionella_temp": 60.0,
    }
    if params_kw:
        updates.update(params_kw)
    coord._thermal_model.params = replace(coord._thermal_model.params, **updates)
    coord._ctx = replace(coord._ctx, _thermal_params=coord._thermal_model.params)
    coord._ctx._current_state.room_temperature = room
    coord._ctx._current_state.dhw_temperature = tank
    coord._ctx._current_state.outdoor_temperature = outdoor
    coord._ctx._current_state.dhw_start_hysteresis_k = dhw_hyst
    if disinfecting:
        coord._legionella.arbiter_view = lambda: {
            "disinfecting": True,
            "cycle_duty": None,
            "cycle_refused": False,
        }
    entry.runtime_data = coord
    return coord, hass, entry


def _last_val(calls: list, entity_id: str, key: str = "value"):
    vals = [d[key] for _dom, _svc, d in calls if d.get("entity_id") == entity_id and key in d]
    return vals[-1] if vals else None


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


async def run_all() -> None:
    dt_util.now = lambda: T0
    dt_util.utcnow = lambda: T0
    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = _swapins()

    # --- D16-s1-71: switch_supply and pump_mode.write_mode skip delivers_to on unavailable ---
    cfg_u = {"pump_duty_mode": "control", "heat_pump_switch_entity": "switch.hp"}
    c_u, h_u, e_u = _mk_coord(cfg_u, {"switch.hp": FakeState("unavailable")}, _mk_plan(0.0, 0.0))
    await pump_arbiter.switch_supply(h_u, e_u, cfg_u, "switch.hp", False, "plan")
    held_u = pump_arbiter.state_for(c_u)
    s71_writes = len(held_u.writes)
    s71_calls = len(h_u.services.calls)
    step0 = T0.replace(minute=0, second=0, microsecond=0)
    held_u.supply = (step0 - timedelta(minutes=15), True)
    wiring = pump_arbiter.SupplyWiring(
        c_u.arbiter_inputs,
        boost.held_for(c_u),
        lambda on: pump_arbiter.switch_supply(h_u, e_u, cfg_u, "switch.hp", on, "plan"),
        c_u.tasks.run,
    )
    await pump_arbiter._supply_half(held_u, wiring, step0, T0)
    calls_before_return = len(h_u.services.calls)
    h_u.states._states["switch.hp"] = FakeState("on")
    await pump_arbiter._supply_half(held_u, wiring, step0, T0 + timedelta(minutes=1))
    s71_retry_calls = len(h_u.services.calls) - calls_before_return

    h_pm = FakeHass({"select.u": FakeState("unavailable", attributes={"options": ["Heating", "Cooling"]})})
    s71_pm_ok = int(await pump_mode.write_mode(h_pm, "select.u", pump_mode.MODE_HEAT))
    s71_pm_calls = len(h_pm.services.calls)

    # Perturbation for D16-s1-71: inject sibling delivers_to guard
    c_up, h_up, e_up = _mk_coord(cfg_u, {"switch.hp": FakeState("unavailable")}, _mk_plan(0.0, 0.0))
    orig_send = pump_arbiter._send_supply
    orig_sw = pump_arbiter.switch_supply

    async def guarded_switch_supply(hass, entry, config, entity_id, on, reason):
        if not inputs.delivers_to(hass.states.get(entity_id)):
            return
        return await orig_sw(hass, entry, config, entity_id, on, reason)

    with mock.patch.object(pump_arbiter, "switch_supply", side_effect=guarded_switch_supply):
        await pump_arbiter.switch_supply(h_up, e_up, cfg_u, "switch.hp", False, "plan")
    s71_pert_writes = len(pump_arbiter.state_for(c_up).writes)
    s71_pert_calls = len(h_up.services.calls)

    # Check supply_hold.return_heating masks pump_mode.write_mode on unavailable
    cfg_rh = {"pump_duty_mode": "control", "heat_pump_mode_entity": "select.u", "no_cooling_circuit": True}
    c_rh, h_rh, e_rh = _mk_coord(cfg_rh, {"select.u": FakeState("unavailable", attributes={"options": ["Heating", "Cooling"]})}, _mk_plan(2.5))
    from heatpump_optimizer import supply_hold
    s71_rh_masked = int(await supply_hold.return_heating(e_rh, pump_arbiter.state_for(c_rh), c_rh.arbiter_inputs(), T0))

    print(f"RESULT s71_switch_unavail_calls={s71_calls} count")
    print(f"RESULT s71_switch_unavail_ledger_writes={s71_writes} count")
    print(f"RESULT s71_switch_retry_after_return={s71_retry_calls} count")
    print(f"RESULT s71_mode_unavail_returned_true={s71_pm_ok} bool")
    print(f"RESULT s71_mode_unavail_calls={s71_pm_calls} count")
    print(f"RESULT s71_pert_guarded_writes={s71_pert_writes} count")
    print(f"RESULT s71_pert_guarded_calls={s71_pert_calls} count")
    print(f"RESULT s71_return_heating_masked={s71_rh_masked} bool")

    # --- D16-s1-72: dhw_step_target_c rounds disinfection target down below dhw_legionella_temp ---
    async def disinf_case(leg_t: float, step: float, max_t: float, free_dis: bool, cycle_fn=None):
        st = {
            "select.mode": FakeState("Heating", attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}),
            "number.dhw": FakeState("50", attributes={"min": 30, "max": max_t, "step": step, "unit_of_measurement": "°C"}),
            "number.space": FakeState("35", attributes={"min": 25, "max": 55, "step": 1, "unit_of_measurement": "°C"}),
        }
        cfg = {
            "pump_duty_mode": "control",
            "heat_pump_mode_entity": "select.mode",
            "dhw_setpoint_entity": "number.dhw",
            "space_setpoint_entity": "number.space",
            "space_setpoint_unit": "flow",
            "dhw_enabled": True,
            "dhw_setpoint": 50.0,
            "dhw_legionella_enabled": True,
            "dhw_legionella_temp": leg_t,
            "dhw_free_disinfection_enabled": free_dis,
        }
        c, h, _ = _mk_coord(cfg, st, _mk_plan(2.5), disinfecting=True,
                            params_kw={"dhw_legionella_temp": leg_t, "dhw_legionella_enabled": True})
        if cycle_fn is not None:
            with mock.patch.object(pump_arbiter, "dhw_step_target_c", side_effect=cycle_fn):
                await pump_arbiter.apply(c, T0)
        else:
            await pump_arbiter.apply(c, T0)
        sent = _last_val(h.services.calls, "number.dhw")
        c._legionella.last_cycle = None
        c._legionella.hold_minutes = 0.0
        c._legionella.hold_last = None
        c._legionella._seen = None
        if sent is not None:
            for mins in range(0, 35):
                dt_util.now = lambda m=mins: T0 + timedelta(minutes=m)
                await c._legionella.async_track(float(sent))
            dt_util.now = lambda: T0
        return sent, int(c._legionella.last_cycle is not None)

    s72_sent, s72_cred = await disinf_case(62.0, 5.0, 65.0, False)
    s72_free_sent, s72_free_cred = await disinf_case(62.0, 5.0, 70.0, True)
    s72_ctrl_sent, s72_ctrl_cred = await disinf_case(62.0, 2.0, 65.0, False)
    s72_ctrl2_sent, s72_ctrl2_cred = await disinf_case(60.0, 1.0, 65.0, False)
    s72_pert_sent, s72_pert_cred = await disinf_case(
        62.0, 5.0, 65.0, False,
        cycle_fn=lambda params, cycle, grid=None: (
            grid.bounded(params.dhw_cycle_temp, rounding="up", hi=min(70.0, grid.high_c))
            if cycle and grid is not None and params.dhw_cycle_temp is not None
            else thermal_model.dhw_step_target_c(params, cycle, grid)
        ),
    )
    print(f"RESULT s72_sent_c={s72_sent} C")
    print(f"RESULT s72_credited={s72_cred} bool")
    print(f"RESULT s72_free_sent_c={s72_free_sent} C")
    print(f"RESULT s72_free_credited={s72_free_cred} bool")
    print(f"RESULT s72_ctrl_step2_sent_c={s72_ctrl_sent} C")
    print(f"RESULT s72_ctrl_step2_credited={s72_ctrl_cred} bool")
    print(f"RESULT s72_ctrl_60_sent_c={s72_ctrl2_sent} C")
    print(f"RESULT s72_ctrl_60_credited={s72_ctrl2_cred} bool")
    print(f"RESULT s72_pert_roundup_sent_c={s72_pert_sent} C")
    print(f"RESULT s72_pert_roundup_credited={s72_pert_cred} bool")

    # --- D16-s1-73: _boost_ceiling_c drops flow boost to partial when max > 70 or absent ---
    async def boost_flow_case(max_v: float | None, ceil_c: float, mode: str = "auto", use_channel_boost: bool = True):
        attrs = {"min": 25, "step": 1, "unit_of_measurement": "°C"}
        if max_v is not None:
            attrs["max"] = max_v
        st = {
            "select.mode": FakeState("Heating", attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}),
            "number.dhw": FakeState("50", attributes={"min": 30, "max": 65, "step": 1, "unit_of_measurement": "°C"}),
            "number.space": FakeState("35", attributes=attrs),
            "sensor.ret": FakeState("25", attributes={"unit_of_measurement": "°C"}),
        }
        cfg = {
            "pump_duty_mode": "control",
            "heat_pump_mode_entity": "select.mode",
            "dhw_setpoint_entity": "number.dhw",
            "space_setpoint_entity": "number.space",
            "space_setpoint_unit": "flow",
            "heat_pump_return_temp_entity": "sensor.ret",
            "flow_heat_c": ceil_c,
            "dhw_enabled": True,
            "dhw_setpoint": 50.0,
        }
        c, h, _ = _mk_coord(cfg, st, _mk_plan(2.5), mode=mode, action={"power": 2.5, "setpoint": 21.0})
        if use_channel_boost:
            boost.held_for(c).until[boost.CHANNEL_SPACE] = T0 + timedelta(hours=2)
            boost.apply(c, boost.BoostOverlay(4.0, 24.0, 5.0))
        await pump_arbiter.apply(c, T0)
        return _last_val(h.services.calls, "number.space")

    s73_partial = await boost_flow_case(75, 50.0, use_channel_boost=False)
    s73_max75 = await boost_flow_case(75, 50.0)
    s73_max75_def = await boost_flow_case(75, 55.0)
    s73_nomax = await boost_flow_case(None, 55.0)
    s73_gboost = await boost_flow_case(75, 50.0, mode="boost", use_channel_boost=False)
    s73_pert_max65 = await boost_flow_case(65, 50.0)
    s73_ctrl_max55 = await boost_flow_case(55, 55.0)
    print(f"RESULT s73_partial_c={s73_partial} C")
    print(f"RESULT s73_boost_max75_ceil50_c={s73_max75} C")
    print(f"RESULT s73_boost_max75_ceil55_c={s73_max75_def} C")
    print(f"RESULT s73_boost_nomax_ceil55_c={s73_nomax} C")
    print(f"RESULT s73_global_boost_max75_ceil50_c={s73_gboost} C")
    print(f"RESULT s73_pert_max65_ceil50_c={s73_pert_max65} C")
    print(f"RESULT s73_ctrl_max55_ceil55_c={s73_ctrl_max55} C")

    # --- D16-s1-74: _idle_row leaves DHW un-gated without switch/known mode and indoor space un-gated ---
    async def idle_case(unit: str, switch_st: str | None, mode_st: str | None, opts: list[str], gate_indoor: bool = False):
        st = {
            "number.dhw": FakeState("40", attributes={"min": 20, "max": 65, "step": 1, "unit_of_measurement": "°C"}),
            "number.space": FakeState("20" if unit == "indoor" else "35",
                                      attributes={"min": 10 if unit == "indoor" else 25, "max": 30 if unit == "indoor" else 55,
                                                  "step": 1, "unit_of_measurement": "°C"}),
        }
        cfg = {
            "pump_duty_mode": "control",
            "dhw_setpoint_entity": "number.dhw",
            "space_setpoint_entity": "number.space",
            "space_setpoint_unit": unit,
            "dhw_enabled": True,
            "dhw_setpoint": 50.0,
        }
        if mode_st is not None:
            st["select.mode"] = FakeState(mode_st, attributes={"options": opts})
            cfg["heat_pump_mode_entity"] = "select.mode"
        if switch_st is not None:
            st["switch.hp"] = FakeState(switch_st)
            cfg["heat_pump_switch_entity"] = "switch.hp"
        c, h, _ = _mk_coord(cfg, st, _mk_plan(0.0, 0.0, room_sp=21.0), room=20.0, tank=35.0)
        if gate_indoor:
            orig_ir = pump_arbiter._idle_row

            def gated_ir(coord, inp, now, row):
                out = orig_ir(coord, inp, now, row)
                if out.space_setpoint is not None and not pump_arbiter._flow_unit(inp.config):
                    out = replace(out, space_setpoint=pump_arbiter._bounded(inp, "space_setpoint", 5.0, rounding="down"))
                return out

            with mock.patch.object(pump_arbiter, "_idle_row", side_effect=gated_ir):
                await pump_arbiter.apply(c, T0)
        else:
            await pump_arbiter.apply(c, T0)
        return _last_val(h.services.calls, "number.dhw"), _last_val(h.services.calls, "number.space")

    s74_ns_dhw, s74_ns_sp = await idle_case("flow", None, "Heating + DHW", ["Off", "Heating + DHW"])
    s74_unk_dhw, _ = await idle_case("flow", "on", "unknown", ["Off", "Heating + DHW"])
    s74_ind_dhw, s74_ind_sp = await idle_case("indoor", "on", "Heating + DHW", ["Off", "Heating + DHW"])
    s74_pert_dhw, _ = await idle_case("flow", "on", "Heating + DHW", ["Off", "Heating + DHW"])
    _, s74_pert_ind_sp = await idle_case("indoor", "on", "Heating + DHW", ["Off", "Heating + DHW"], gate_indoor=True)
    print(f"RESULT s74_idle_noswitch_dhw_c={s74_ns_dhw} C")
    print(f"RESULT s74_idle_unknown_mode_dhw_c={s74_unk_dhw} C")
    print(f"RESULT s74_idle_indoor_space_c={s74_ind_sp} C")
    print(f"RESULT s74_pert_switch_on_dhw_c={s74_pert_dhw} C")
    print(f"RESULT s74_pert_gated_indoor_space_c={s74_pert_ind_sp} C")

    # --- D16-s1-75: on_entity_grid crossed bounds and night-register int() send below min ---
    h_g = FakeHass({
        "number.x": FakeState("20.5", attributes={"min": 20.1, "max": 20.9, "step": 1.0}),
        "number.x_ok": FakeState("20.5", attributes={"min": 20.0, "max": 20.9, "step": 1.0}),
        "climate.bad": FakeState("heat", attributes={"min_temp": 68.1, "max_temp": 68.9, "target_temp_step": 1.0, "temperature": 68.5}),
    })
    h_g.config = type("Cfg", (), {"units": type("U", (), {"temperature_unit": "°F"})()})()
    await inputs.write_setpoint(h_g, "number.x", 20.5)
    await inputs.write_setpoint(h_g, "number.x_ok", 20.5)
    await inputs.write_setpoint_c(h_g, "climate.bad", 20.3)
    s75_nx = _last_val(h_g.services.calls, "number.x")
    s75_nx_ok = _last_val(h_g.services.calls, "number.x_ok")
    s75_cb = _last_val(h_g.services.calls, "climate.bad", "temperature")

    cap = "binary_sensor.gchv_night_mode_frequency_reduction_active"
    slot = next(iter(arbiter_record.NIGHT_KEYS))
    eid_n = pump_slots.slot_entity({"heat_pump_capacity_limited_entity": cap}, slot)
    h_n = FakeHass({eid_n: FakeState("10.5", attributes={"min": 0.5, "max": 23.5, "step": 0.5})})
    c_n, _, _ = _mk_coord({"pump_duty_mode": "control", "heat_pump_capacity_limited_entity": cap},
                          {eid_n: FakeState("10.5", attributes={"min": 0.5, "max": 23.5, "step": 0.5})},
                          _mk_plan(2.5))
    await pump_arbiter._write(c_n, c_n.arbiter_inputs(), slot, 0.5, T0)
    s75_night = _last_val(c_n.hass.services.calls, eid_n)
    c_np, _, _ = _mk_coord({"pump_duty_mode": "control", "heat_pump_capacity_limited_entity": cap},
                           {eid_n: FakeState("10.5", attributes={"min": 0.0, "max": 23.5, "step": 0.5})},
                           _mk_plan(2.5))
    await pump_arbiter._write(c_np, c_np.arbiter_inputs(), slot, 0.5, T0)
    s75_night_pert = _last_val(c_np.hass.services.calls, eid_n)
    print(f"RESULT s75_number_below_min={round(20.1 - s75_nx, 4)} units")
    print(f"RESULT s75_pert_number_min20_below={round(max(0.0, 20.0 - s75_nx_ok), 4)} units")
    print(f"RESULT s75_climate_f_below_min={round(68.1 - s75_cb, 4)} F")
    print(f"RESULT s75_night_below_min={round(0.5 - s75_night, 4)} units")
    print(f"RESULT s75_pert_night_min0_below={round(max(0.0, 0.0 - s75_night_pert), 4)} units")

    # --- D16-s1-76: heat_curve persistent and offset-F exceed band_k after write_setpoint rounding ---
    async def hc_persist_case(baseline: float):
        h = FakeHass({"number.c": FakeState(str(baseline), attributes={"min": -5.0, "max": 5.0, "step": 1.0, "unit_of_measurement": "K"})})
        e = _next_entry({
            "heat_curve_displace_entity": "number.c",
            "heat_curve_target_kind": "persistent",
            "heat_curve_persistent_band_k": 2.0,
            "heat_curve_persistent_min_dwell_minutes": 15.0,
            "heat_curve_persistent_writes_per_day": 10,
        })
        await heat_curve.write_persistent(h, e, heat_curve.EntryConfig.from_mapping(e.data), 2)
        sent = _last_val(h.services.calls, "number.c")
        st = await off_restore.async_consumer_state(h, e, heat_curve.CONSUMER)
        return sent, st.get("written"), round(abs(sent - baseline) - 2.0, 4)

    s76_p_sent, s76_p_rec, s76_p_over = await hc_persist_case(0.6)
    s76_pp_sent, s76_pp_rec, s76_pp_over = await hc_persist_case(0.0)

    async def hc_offset_case(unit: str):
        h = FakeHass({"number.o": FakeState("0", attributes={"min": -9, "max": 9, "step": 1, "unit_of_measurement": unit})})
        e = _next_entry({
            "heat_curve_displace_entity": "number.o",
            "heat_curve_offset_band_k": 2.0,
            "optimization_interval": 30,
        })
        await heat_curve.write_displace(h, e, heat_curve.EntryConfig.from_mapping(e.data), 2)
        sent = _last_val(h.services.calls, "number.o")
        sent_k = sent / 1.8 if unit == "°F" else float(sent)
        return sent, round(sent_k - 2.0, 4)

    s76_o_sent, s76_o_over = await hc_offset_case("°F")
    s76_op_sent, s76_op_over = await hc_offset_case("K")
    print(f"RESULT s76_persistent_sent={s76_p_sent} K")
    print(f"RESULT s76_persistent_recorded={s76_p_rec} K")
    print(f"RESULT s76_persistent_band_overshoot_k={s76_p_over} K")
    print(f"RESULT s76_pert_aligned_overshoot_k={s76_pp_over} K")
    print(f"RESULT s76_offset_f_sent={s76_o_sent} F")
    print(f"RESULT s76_offset_f_band_overshoot_k={s76_o_over} K")
    print(f"RESULT s76_pert_offset_k_overshoot_k={s76_op_over} K")

    # --- D16-s1-77: heat_curve._write_persistent_target keeps record/count when entity turns unavailable pre-call ---
    async def hc_unavail_precall(rollback_on_precheck: bool):
        h = FakeHass({"number.c2": FakeState("0.0", attributes={"min": -5.0, "max": 5.0, "step": 1.0, "unit_of_measurement": "K"})})
        e = _next_entry({
            "heat_curve_displace_entity": "number.c2",
            "heat_curve_target_kind": "persistent",
            "heat_curve_persistent_band_k": 2.0,
            "heat_curve_persistent_min_dwell_minutes": 15.0,
            "heat_curve_persistent_writes_per_day": 10,
        })
        orig_saved = heat_curve._saved_ahead
        orig_send = heat_curve._send

        async def flip_unavail(*a, **kw):
            res = await orig_saved(*a, **kw)
            h.states._states["number.c2"] = FakeState("unavailable", attributes={"min": -5.0, "max": 5.0, "step": 1.0, "unit_of_measurement": "K"})
            return res

        async def send_rolled(hass, entry, eid, target):
            return await orig_send(hass, entry, eid, target)

        with mock.patch.object(heat_curve, "_saved_ahead", side_effect=flip_unavail):
            if rollback_on_precheck:
                orig_wpt = heat_curve._write_persistent_target

                async def wpt_fixed(hass, entry, config, state, reading, target, seen, still=lambda: True):
                    prior = dict(state)
                    ok = await orig_wpt(hass, entry, config, state, reading, target, seen, still)
                    if not ok and not h.services.calls:
                        state.clear()
                        state.update(prior)
                    return ok

                with mock.patch.object(heat_curve, "_write_persistent_target", side_effect=wpt_fixed):
                    ok = await heat_curve.write_persistent(h, e, heat_curve.EntryConfig.from_mapping(e.data), 2)
            else:
                ok = await heat_curve.write_persistent(h, e, heat_curve.EntryConfig.from_mapping(e.data), 2)
        st = await off_restore.async_consumer_state(h, e, heat_curve.CONSUMER)
        return int(ok), len(h.services.calls), int(st.get("count") or 0), st.get("written")

    s77_ok, s77_calls, s77_cnt, s77_w = await hc_unavail_precall(False)
    s77_pok, s77_pcalls, s77_pcnt, _ = await hc_unavail_precall(True)
    print(f"RESULT s77_unavail_async_calls={s77_calls} count")
    print(f"RESULT s77_unavail_recorded_count={s77_cnt} count")
    print(f"RESULT s77_unavail_recorded_written={s77_w} K")
    print(f"RESULT s77_pert_rolled_back_count={s77_pcnt} count")

    # --- Known-open checks (reported in non_findings, NOT as new findings) ---
    async def ko_02():
        st = {
            "select.mode": FakeState("Heating + DHW", attributes={"options": ["Off", "Heating + DHW", "Cooling + DHW"]}),
            "number.dhw": FakeState("50", attributes={"min": 30.0, "max": 65.0, "step": 1.0, "unit_of_measurement": "°C"}),
            "number.space": FakeState("35", attributes={"min": 25.0, "max": 55.0, "step": 1.0, "unit_of_measurement": "°C"}),
        }
        cfg = {
            "pump_duty_mode": "control", "heat_pump_mode_entity": "select.mode",
            "dhw_setpoint_entity": "number.dhw", "space_setpoint_entity": "number.space",
            "space_setpoint_unit": "flow", "dhw_enabled": True, "dhw_setpoint": 50.0,
        }
        c, h, _ = _mk_coord(cfg, st, _mk_plan(1.0, 0.0), tank=20.0)
        await pump_arbiter.apply(c, T0)
        return _last_val(h.services.calls, "number.dhw")

    async def ko_03():
        st = {
            "select.mode": FakeState("Heating", attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}),
            "number.space": FakeState("20", attributes={"min": 10, "max": 30, "step": 1, "unit_of_measurement": "°C"}),
            "number.dhw": FakeState("50", attributes={"min": 30, "max": 65, "step": 1, "unit_of_measurement": "°C"}),
        }
        cfg = {
            "pump_duty_mode": "control", "heat_pump_mode_entity": "select.mode",
            "space_setpoint_entity": "number.space", "space_setpoint_unit": "indoor",
            "dhw_setpoint_entity": "number.dhw", "dhw_enabled": True, "dhw_setpoint": 50.0,
        }
        c, h, _ = _mk_coord(cfg, st, _mk_plan(2.5, 0.0, room_sp=21.0), mode="boost")
        c._cut_action()
        await pump_arbiter.apply(c, T0)
        return _last_val(h.services.calls, "number.space"), c._ctx._opt_config.max_temp

    async def ko_04():
        hs = FakeHass({"switch.hp": FakeState("on")})
        cfg = {"pump_duty_mode": "control", "heat_pump_switch_entity": "switch.hp"}
        c, h, e = _mk_coord(cfg, {"switch.hp": FakeState("on")}, _mk_plan(0.0, 0.0))
        await pump_arbiter.switch_supply(h, e, cfg, "switch.hp", False, "plan")
        h.states._states["switch.hp"] = FakeState("off")
        h.services.calls.clear()
        c._pipeline.hub.solved_at = T0 - timedelta(hours=10)
        await c._apply_action()
        return len(h.services.calls), int(c._plan_is_stale())

    ko02_v = await ko_02()
    ko03_v, ko03_max = await ko_03()
    ko04_calls, ko04_stale = await ko_04()
    print(f"RESULT known_open_D16_s1_02_dhw_c={ko02_v} C")
    print(f"RESULT known_open_D16_s1_03_space_c={ko03_v} C")
    print(f"RESULT known_open_D16_s1_03_max_c={ko03_max} C")
    print(f"RESULT known_open_D16_s1_04_stale_handback_calls={ko04_calls} count")
    print(f"RESULT known_open_D16_s1_04_is_stale={ko04_stale} bool")

    # --- P2 perturbation (D16.md lines 83-86): docstring + code edited together to allow tank ---
    async def p2_check(edit_doc: bool, edit_code: bool) -> tuple[float | None, int]:
        st = {
            "select.mode": FakeState("Heating + DHW", attributes={"options": ["Off", "Heating + DHW", "Cooling + DHW"]}),
            "number.dhw": FakeState("50", attributes={"min": 10.0, "max": 65.0, "step": 1.0, "unit_of_measurement": "°C"}),
            "number.space": FakeState("35", attributes={"min": 25.0, "max": 55.0, "step": 1.0, "unit_of_measurement": "°C"}),
        }
        cfg = {
            "pump_duty_mode": "control", "heat_pump_mode_entity": "select.mode",
            "dhw_setpoint_entity": "number.dhw", "space_setpoint_entity": "number.space",
            "space_setpoint_unit": "flow", "dhw_enabled": True, "dhw_setpoint": 50.0,
        }
        c, h, _ = _mk_coord(cfg, st, _mk_plan(1.0, 0.0), tank=20.0)
        orig_doc = pump_arbiter.__doc__
        orig_gate = pump_arbiter._dhw_gate_c
        try:
            if edit_doc:
                pump_arbiter.__doc__ = (orig_doc or "").replace("configured, or   suitable", "configured       suitable")
            if edit_code:
                pump_arbiter._dhw_gate_c = lambda _inp: 50.0
            await pump_arbiter.apply(c, T0)
        finally:
            pump_arbiter.__doc__ = orig_doc
            pump_arbiter._dhw_gate_c = orig_gate
        sent = _last_val(h.services.calls, "number.dhw")
        # Independent oracle: space-only with tank=20 C must NOT command DHW > 20 C
        viol = int(sent is not None and float(sent) > 20.0)
        return sent, viol

    p2_null_v, p2_null_viol = await p2_check(False, False)
    p2_doc_v, p2_doc_viol = await p2_check(True, False)
    p2_both_v, p2_both_viol = await p2_check(True, True)
    print(f"RESULT p2_null_dhw_c={p2_null_v} C")
    print(f"RESULT p2_null_violations={p2_null_viol} count")
    print(f"RESULT p2_doc_only_dhw_c={p2_doc_v} C")
    print(f"RESULT p2_doc_only_violations={p2_doc_viol} count")
    print(f"RESULT p2_doc_and_code_dhw_c={p2_both_v} C")
    print(f"RESULT p2_doc_and_code_violations={p2_both_viol} count")

    # --- Non-findings: min-cold-tank/partial/full monotonicity, dhw-only, both, baseline, restart, upgrade, observe, off ---
    mono = []
    for kw in (1.0, 2.5, 4.0):
        st = {
            "select.mode": FakeState("Heating", attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}),
            "number.dhw": FakeState("20", attributes={"min": 10, "max": 65, "step": 1, "unit_of_measurement": "°C"}),
            "number.space": FakeState("25", attributes={"min": 25, "max": 55, "step": 1, "unit_of_measurement": "°C"}),
            "sensor.ret": FakeState("20", attributes={"unit_of_measurement": "°C"}),
        }
        cfg = {
            "pump_duty_mode": "control", "heat_pump_mode_entity": "select.mode",
            "dhw_setpoint_entity": "number.dhw", "space_setpoint_entity": "number.space",
            "space_setpoint_unit": "flow", "heat_pump_return_temp_entity": "sensor.ret",
            "dhw_enabled": True, "dhw_setpoint": 50.0,
        }
        c, h, _ = _mk_coord(cfg, st, _mk_plan(kw, 0.0), tank=20.0)
        await pump_arbiter.apply(c, T0)
        mono.append(_last_val(h.services.calls, "number.space"))
    print(f"RESULT nf_flow_monotonic_ok={int(25 < mono[0] <= mono[1] <= mono[2])} bool")
    print(f"RESULT nf_flow_monotonic_values={mono[0]}/{mono[1]}/{mono[2]} C")

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    tf = (t_proc / t_thr) if t_thr > 0 else 1.0
    load1 = os.getloadavg()[0]
    rss_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(f"RESULT rss_kb={rss_kb} KiB")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={_swapins() - swap0} count")


if __name__ == "__main__":
    asyncio.run(run_all())

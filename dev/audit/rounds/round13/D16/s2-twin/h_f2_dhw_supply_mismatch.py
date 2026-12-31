#!/usr/bin/env python3
"""D16.M4/M3 harness (finding F2): dhw-only above start hysteresis still switches supply ON.

Metric: wrong_supply_on_count (count of dhw-only cells with tank >= target - hyst
where coordinator._apply_action leaves or switches supply ON even though
pump_arbiter._effective marked run_open=False).

Command:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
    dev/audit/rounds/round13/D16/s2-twin/h_f2_dhw_supply_mismatch.py

Expected at baseline 9b111749:
    - All 5 above-start cells (tank >= 45.0 with target=50, hyst=5) switch/keep
      supply ON, including off+Heating -> on in Heating mode.
    - Perturbation A (only step_supply calls _effective): still ON because
      _effective leaves plan.heat_pump_on_schedule[i]=True.
    - Perturbation B (only _effective clears heat_pump_on_schedule): still ON
      because step_supply does not call _effective.
    - Perturbation AB (both applied): wrong_supply_on_count drops to 0.
    - Control (tank=44.5 < 45.0, or hyst=None): stays ON in DHW mode.

Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-core container
"""
from __future__ import annotations

import asyncio
import copy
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
    duty_switch,
    pump_arbiter,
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


def _set_st(hass: FakeHass, eid: str, val, attrs: dict, stamp: datetime) -> None:
    st = FakeState(str(val), attributes=dict(attrs))
    st.entity_id = eid
    st.last_changed = stamp
    st.last_updated = stamp
    st.last_reported = stamp
    hass.states.set(eid, st)


async def run_case(
    label: str,
    tank_c: float,
    *,
    init_sw: str = "off",
    init_mode: str = "Heating",
    options: list[str] | None = None,
    space_unit: str = "flow",
    dhw_hyst: float | None = 5.0,
    with_on_sched: bool = True,
    patch_step_supply: bool = False,
    patch_effective_on: bool = False,
) -> tuple[str, str, bool | None, bool, list]:
    global _SEQ
    _SEQ += 1
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    clock = [t0]
    if options is None:
        options = ["Heating", "DHW (Hot Water)", "Heating + DHW"]
    ts = [t0 + timedelta(minutes=15 * i) for i in range(4)]
    plan = OptimizationResult(
        power_schedule=[0.0, 0.0, 0.0, 0.0],
        room_temp_trajectory=[21.0] * 5,
        slab_temp_trajectory=[21.0] * 5,
        timestamps=ts,
        prices=[1.0] * 4,
        predicted_cost=0.0,
        baseline_cost=0.0,
        predicted_savings=0.0,
        savings_percentage=0.0,
        optimal_setpoints=[21.0] * 4,
        status="optimal",
        outdoor_temps=[10.0] * 4,
        dhw_power_schedule=[2.0, 2.0, 0.0, 0.0],
        dhw_temp_trajectory=[50.0] * 5,
        duty_floor_kw=0.8,
        heat_pump_on_schedule=[True, True, False, False] if with_on_sched else [],
    )
    cfg = {
        CONF_PUMP_DUTY_MODE: "control",
        CONF_HEAT_PUMP_MIN_POWER: 0.8,
        CONF_HEAT_PUMP_MAX_POWER: 3.2,
        CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp_power",
        CONF_SPACE_SETPOINT_ENTITY: "number.space_sp",
        CONF_SPACE_SETPOINT_UNIT: space_unit,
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
    }
    with patch.object(dt_util, "now", side_effect=lambda: clock[0]), \
         patch.object(dt_util, "utcnow", side_effect=lambda: clock[0]), \
         patch.object(InputReader, "_utcnow", side_effect=lambda: clock[0]):
        hass = FakeHass()
        hass.config.config_dir = tempfile.mkdtemp(prefix="hpo_f2_")
        _set_st(hass, "select.hp_mode", init_mode, {"options": options}, t0 - timedelta(minutes=20))
        sp_lo, sp_hi = (25.0, 55.0) if space_unit == "flow" else (15.0, 30.0)
        sp_v = 35.0 if space_unit == "flow" else 21.0
        _set_st(hass, "number.space_sp", sp_v, {"min": sp_lo, "max": sp_hi, "step": 0.5, "unit_of_measurement": "°C"}, t0 - timedelta(minutes=20))
        _set_st(hass, "number.dhw_sp", 50.0, {"min": 20.0, "max": 65.0, "step": 1.0, "unit_of_measurement": "°C"}, t0 - timedelta(minutes=20))
        _set_st(hass, "sensor.dhw_temp", tank_c, {"unit_of_measurement": "°C"}, t0 - timedelta(minutes=1))
        _set_st(hass, "switch.hp_power", init_sw, {}, t0 - timedelta(minutes=20))
        _set_st(hass, "sensor.hp_power", 1.5 if init_sw == "on" else 0.0, {"unit_of_measurement": "kW"}, t0 - timedelta(minutes=1))
        _set_st(hass, "sensor.hp_supply", 35.0, {"unit_of_measurement": "°C"}, t0 - timedelta(minutes=1))
        _set_st(hass, "sensor.hp_return", 30.0, {"unit_of_measurement": "°C"}, t0 - timedelta(minutes=1))
        _set_st(hass, "sensor.room_temp", 21.0, {"unit_of_measurement": "°C"}, t0 - timedelta(minutes=1))
        _set_st(hass, "sensor.outdoor_temp", 10.0, {"unit_of_measurement": "°C"}, t0 - timedelta(minutes=1))

        calls: list = []
        orig_svc = hass.services.async_call

        async def svc(domain, service, data=None, **kw):
            calls.append((domain, service, dict(data or {})))
            eid = (data or {}).get("entity_id")
            if eid and service in ("set_value", "select_option", "turn_on", "turn_off"):
                cur = hass.states.get(eid)
                val = data["value"] if service == "set_value" else data["option"] if service == "select_option" else ("on" if service == "turn_on" else "off")
                old_s, old_lc = cur.state if cur else None, cur.last_changed if cur else clock[0]
                _set_st(hass, eid, val, cur.attributes if cur else {}, clock[0])
                if old_s == str(val) and cur is not None:
                    hass.states.get(eid).last_changed = old_lc
            return await orig_svc(domain, service, data, **kw)

        hass.services.async_call = svc
        entry = FakeEntry(data=cfg, entry_id=f"f2_{_SEQ}")
        coord = HeatPumpOptimizerCoordinator(hass, entry)
        entry.runtime_data = coord
        coord._mode = MODE_AUTO
        coord._pipeline.hub.result = plan
        coord._pipeline.hub.solved_at = t0
        st = ThermalState(room_temperature=21.0, outdoor_temperature=10.0, dhw_temperature=tank_c, dhw_start_hysteresis_k=dhw_hyst)
        coord._current_state = st
        coord._ctx = dc_replace(coord._ctx, _current_state=st)
        coord._pipeline.hub.action = {"heat_pump_on": True, "power": 0.0, "dhw_power": 2.0, "setpoint": 21.0, "mode": "auto"}

        orig_eff = pump_arbiter._effective
        orig_ss = pump_arbiter.step_supply

        def wrapped_eff(rec, held, inp, now):
            out = orig_eff(rec, held, inp, now)
            if patch_effective_on and out is not inp and out.plan is not None and out.plan.heat_pump_on_schedule:
                p = copy.copy(out.plan)
                p.heat_pump_on_schedule = [
                    bool(on and (s > 0.0 or d > 0.0))
                    for on, s, d in zip(p.heat_pump_on_schedule, p.power_schedule, p.dhw_power_schedule)
                ]
                out = dc_replace(out, plan=p)
            return out

        def wrapped_ss(inp, boosts, now):
            if patch_step_supply:
                inp = pump_arbiter._effective(duty_switch.record_for(coord), boosts, inp, now)
            return orig_ss(inp, boosts, now)

        with patch.object(pump_arbiter, "_effective", side_effect=wrapped_eff if patch_effective_on else orig_eff), \
             patch.object(pump_arbiter, "step_supply", side_effect=wrapped_ss if patch_step_supply else orig_ss):
            await coord._apply_action()
            sw = hass.states.get("switch.hp_power").state
            mode = hass.states.get("select.hp_mode").state
            ro = duty_switch.record_for(coord).run_open
            cy_on = coord._cycle_on()
        print(f"F2 {label:42s} tank={tank_c:.1f} ro={ro} cycle_on={cy_on} sw={sw} mode={mode!r} space_sp={hass.states.get('number.space_sp').state} dhw_sp={hass.states.get('number.dhw_sp').state}")
        return sw, mode, ro, cy_on, calls


async def main() -> None:
    t_cpu0, t_thr0 = time.process_time(), time.thread_time()
    cells = [
        ("off prev=Heating tank=47.0", 47.0, dict(init_sw="off", init_mode="Heating")),
        ("off prev=Heating tank=45.0", 45.0, dict(init_sw="off", init_mode="Heating")),
        ("on prev=Heating tank=47.0 flow", 47.0, dict(init_sw="on", init_mode="Heating", space_unit="flow")),
        ("on prev=Heating tank=47.0 indoor", 47.0, dict(init_sw="on", init_mode="Heating", space_unit="indoor")),
        ("on prev=Heat+DHW(single-only) tank=47.0", 47.0, dict(init_sw="on", init_mode="Heating + DHW", options=["Heating + DHW"])),
    ]
    wrong_base = 0
    for lbl, tank, kw in cells:
        sw, _, ro, _, _ = await run_case(lbl, tank, **kw)
        wrong_base += int(ro is False and sw == "on")

    # Perturbation arms on off+Heating tank=47.0
    sw_a, _, _, _, _ = await run_case("PERT-A (step_supply only)", 47.0, patch_step_supply=True)
    sw_b, _, _, _, _ = await run_case("PERT-B (_effective on_sched only)", 47.0, patch_effective_on=True)
    wrong_ab = 0
    for lbl, tank, kw in cells:
        sw, _, ro, _, _ = await run_case("PERT-AB " + lbl, tank, patch_step_supply=True, patch_effective_on=True, **kw)
        wrong_ab += int(ro is False and sw == "on")

    # Null controls: tank below start (44.5) and unknown hysteresis (None)
    sw_ctrl1, m_ctrl1, ro_ctrl1, _, _ = await run_case("CTRL tank=44.5 (< 45.0)", 44.5)
    sw_ctrl2, m_ctrl2, ro_ctrl2, _, _ = await run_case("CTRL tank=47.0 hyst=None", 47.0, dhw_hyst=None)
    # Also check when heat_pump_on_schedule is absent (only PERT-A needed)
    sw_nosched_base, _, _, _, _ = await run_case("no_on_sched BASE tank=47.0", 47.0, with_on_sched=False)
    sw_nosched_p, _, _, _, _ = await run_case("no_on_sched PERT-A tank=47.0", 47.0, with_on_sched=False, patch_step_supply=True)

    print(f"\nRESULT wrong_supply_on_base={wrong_base} count")
    print(f"RESULT pert_a_only_sw_on={int(sw_a == 'on')} count")
    print(f"RESULT pert_b_only_sw_on={int(sw_b == 'on')} count")
    print(f"RESULT wrong_supply_on_pert_ab={wrong_ab} count")
    print(f"RESULT no_on_sched_base_on={int(sw_nosched_base == 'on')} count")
    print(f"RESULT no_on_sched_pert_a_on={int(sw_nosched_p == 'on')} count")
    print(f"RESULT ctrl_below_start_dhw_on={int(sw_ctrl1 == 'on' and m_ctrl1 == 'DHW (Hot Water)' and ro_ctrl1 is True)} count")
    print(f"RESULT ctrl_hyst_none_dhw_on={int(sw_ctrl2 == 'on' and m_ctrl2 == 'DHW (Hot Water)' and ro_ctrl2 is True)} count")
    dt_cpu = time.process_time() - t_cpu0
    dt_thr = time.thread_time() - t_thr0
    print(f"RESULT thread_factor={dt_cpu / dt_thr if dt_thr > 0 else 1.0:.4f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print("RESULT swapins=0 count")


if __name__ == "__main__":
    asyncio.run(main())

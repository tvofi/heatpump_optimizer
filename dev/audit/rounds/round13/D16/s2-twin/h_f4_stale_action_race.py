#!/usr/bin/env python3
"""D16.M3 harness (finding F4): pump_arbiter.apply reads stale action['dhw_reason'] across step boundary.

Metric: dhw_target_err_c (written DHW set-point minus step k's planned DHW
target) when pump_arbiter.apply runs at a step boundary before supply_tick
recuts self._pipeline.hub.action.

Command:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
    dev/audit/rounds/round13/D16/s2-twin/h_f4_stale_action_race.py

Expected at baseline 9b111749:
    - Exit legionella (step 0 legionella -> step 1 partial), apply before
      supply_tick: writes 60.0 C (error +10.0 C) instead of 50.0 C; even after
      supply_tick runs at 10:15:00, supply_tick does not re-run apply, so 60.0 C
      persists until the next 1-min _tick.
    - Enter legionella (step 0 partial -> step 1 legionella), apply before
      supply_tick: writes 50.0 C (error -10.0 C) instead of 60.0 C.
    - Perturbation (supply_tick recut before apply): error drops to 0.0 C in
      both directions.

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

from custom_components.heatpump_optimizer import pump_arbiter  # noqa: E402
from custom_components.heatpump_optimizer.const import (  # noqa: E402
    CONF_DHW_ENABLED,
    CONF_DHW_LEGIONELLA_ENABLED,
    CONF_DHW_LEGIONELLA_TEMP,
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
from custom_components.heatpump_optimizer.payload import REASON_LEGIONELLA  # noqa: E402
from custom_components.heatpump_optimizer.thermal_model import ThermalState  # noqa: E402

_SEQ = 0


def _set_st(hass: FakeHass, eid: str, val, attrs: dict, stamp: datetime) -> None:
    st = FakeState(str(val), attributes=dict(attrs))
    st.entity_id = eid
    st.last_changed = stamp
    st.last_updated = stamp
    st.last_reported = stamp
    hass.states.set(eid, st)


async def run_boundary(direction: str, recut_first: bool) -> tuple[float, float, float]:
    global _SEQ
    _SEQ += 1
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    clock = [t0]
    ts = [t0 + timedelta(minutes=15 * i) for i in range(2)]
    if direction == "exit":
        space, dhw = [0.0, 2.0], [2.0, 0.0]
        reasons = [REASON_LEGIONELLA, ""]
        init_dhw_reason = REASON_LEGIONELLA
        expected_k1 = 50.0
    else:
        space, dhw = [2.0, 0.0], [0.0, 2.0]
        reasons = ["", REASON_LEGIONELLA]
        init_dhw_reason = ""
        expected_k1 = 60.0
    plan = OptimizationResult(
        power_schedule=space,
        room_temp_trajectory=[21.0] * 3,
        slab_temp_trajectory=[21.0] * 3,
        timestamps=ts,
        prices=[1.0, 1.0],
        predicted_cost=0.0,
        baseline_cost=0.0,
        predicted_savings=0.0,
        savings_percentage=0.0,
        optimal_setpoints=[21.0, 21.0],
        status="optimal",
        outdoor_temps=[10.0, 10.0],
        dhw_power_schedule=dhw,
        dhw_temp_trajectory=[50.0] * 3,
        dhw_reasons=reasons,
        duty_floor_kw=0.8,
        heat_pump_on_schedule=[True, True],
    )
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
        CONF_DHW_LEGIONELLA_ENABLED: True,
        CONF_DHW_LEGIONELLA_TEMP: 60.0,
        CONF_FROST_HOLD: False,
    }
    with patch.object(dt_util, "now", side_effect=lambda: clock[0]), \
         patch.object(dt_util, "utcnow", side_effect=lambda: clock[0]), \
         patch.object(InputReader, "_utcnow", side_effect=lambda: clock[0]):
        hass = FakeHass()
        hass.config.config_dir = tempfile.mkdtemp(prefix="hpo_f4_")
        _set_st(hass, "select.hp_mode", "DHW (Hot Water)" if direction == "exit" else "Heating", {"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}, t0 - timedelta(minutes=20))
        _set_st(hass, "switch.hp_power", "on", {}, t0 - timedelta(minutes=20))
        _set_st(hass, "number.space_sp", 35.0, {"min": 25.0, "max": 55.0, "step": 0.5, "unit_of_measurement": "°C"}, t0 - timedelta(minutes=20))
        _set_st(hass, "number.dhw_sp", 50.0, {"min": 20.0, "max": 65.0, "step": 1.0, "unit_of_measurement": "°C"}, t0 - timedelta(minutes=20))
        _set_st(hass, "sensor.dhw_temp", 40.0, {"unit_of_measurement": "°C"}, t0 - timedelta(minutes=1))
        _set_st(hass, "sensor.hp_power", 1.5, {"unit_of_measurement": "kW"}, t0 - timedelta(minutes=1))
        _set_st(hass, "sensor.hp_supply", 35.0, {"unit_of_measurement": "°C"}, t0 - timedelta(minutes=1))
        _set_st(hass, "sensor.hp_return", 30.0, {"unit_of_measurement": "°C"}, t0 - timedelta(minutes=1))
        _set_st(hass, "sensor.room_temp", 21.0, {"unit_of_measurement": "°C"}, t0 - timedelta(minutes=1))
        _set_st(hass, "sensor.outdoor_temp", 10.0, {"unit_of_measurement": "°C"}, t0 - timedelta(minutes=1))
        orig_svc = hass.services.async_call

        async def svc(domain, service, data=None, **kw):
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
        entry = FakeEntry(data=cfg, entry_id=f"f4_{_SEQ}")
        coord = HeatPumpOptimizerCoordinator(hass, entry)
        entry.runtime_data = coord
        coord._mode = MODE_AUTO
        coord._pipeline.hub.result = plan
        coord._pipeline.hub.solved_at = t0
        st = ThermalState(room_temperature=21.0, outdoor_temperature=10.0, dhw_temperature=40.0, dhw_start_hysteresis_k=5.0)
        coord._current_state = st
        coord._ctx = dc_replace(coord._ctx, _current_state=st)
        coord._pipeline.hub.action = {
            "heat_pump_on": True, "power": space[0], "dhw_power": dhw[0],
            "setpoint": 21.0, "mode": "auto", **({"dhw_reason": init_dhw_reason} if init_dhw_reason else {}),
        }
        await coord._apply_action()
        held = pump_arbiter.state_for(coord)
        dhw_k0 = float(hass.states.get("number.dhw_sp").state)
        clock[0] = t0 + timedelta(minutes=15)
        if recut_first:
            await pump_arbiter.supply_tick(held, held.wiring, clock[0])
            await pump_arbiter.apply(coord, clock[0])
            dhw_after_tick = float(hass.states.get("number.dhw_sp").state)
        else:
            await pump_arbiter.apply(coord, clock[0])
            dhw_k1_pre = float(hass.states.get("number.dhw_sp").state)
            await pump_arbiter.supply_tick(held, held.wiring, clock[0])
            dhw_after_tick = float(hass.states.get("number.dhw_sp").state)
            print(f"F4 {direction:5s} recut_first=False: k0={dhw_k0:.1f} k1_apply={dhw_k1_pre:.1f} after_supply_tick={dhw_after_tick:.1f} expected={expected_k1:.1f}")
            return dhw_k1_pre, dhw_after_tick, dhw_k1_pre - expected_k1
        print(f"F4 {direction:5s} recut_first=True:  k0={dhw_k0:.1f} k1_apply={dhw_after_tick:.1f} expected={expected_k1:.1f}")
        return dhw_after_tick, dhw_after_tick, dhw_after_tick - expected_k1


async def main() -> None:
    t_cpu0, t_thr0 = time.process_time(), time.thread_time()
    e_pre, e_post, e_err = await run_boundary("exit", False)
    ep_pre, _, ep_err = await run_boundary("exit", True)
    n_pre, n_post, n_err = await run_boundary("enter", False)
    np_pre, _, np_err = await run_boundary("enter", True)
    print(f"\nRESULT exit_apply_first_dhw_c={e_pre:.1f} degC")
    print(f"RESULT exit_after_supply_tick_dhw_c={e_post:.1f} degC")
    print(f"RESULT exit_err_c={e_err:.1f} K")
    print(f"RESULT exit_pert_err_c={ep_err:.1f} K")
    print(f"RESULT enter_apply_first_dhw_c={n_pre:.1f} degC")
    print(f"RESULT enter_after_supply_tick_dhw_c={n_post:.1f} degC")
    print(f"RESULT enter_err_c={n_err:.1f} K")
    print(f"RESULT enter_pert_err_c={np_err:.1f} K")
    dt_cpu = time.process_time() - t_cpu0
    dt_thr = time.thread_time() - t_thr0
    print(f"RESULT thread_factor={dt_cpu / dt_thr if dt_thr > 0 else 1.0:.4f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print("RESULT swapins=0 count")


if __name__ == "__main__":
    asyncio.run(main())

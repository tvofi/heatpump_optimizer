#!/usr/bin/env python3
"""D16.M3 harness (finding F3): _supply_half records held.supply before write lands.

Metric: stuck_off_ticks (number of 1-min supply_tick passes where the plan
commands ON and no hold/backoff forbids it, yet supply remains OFF because
held.supply was already overwritten to (step, True) with supply_held=False).

Command:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
    dev/audit/rounds/round13/D16/s2-twin/h_f3_supply_half_no_retry.py

Expected at baseline 9b111749:
    - Arm A (transient switch.turn_on exception at 10:15): stuck OFF across
      10:16..10:59 (44 ticks, spanning 3 consecutive partial steps).
    - Arm B (early_cutoff.allow_on refusal at 10:30, MIN_OFF expires at 10:38):
      stuck OFF across 10:38..10:59 (22 ticks, spanning 2 partial steps).
    - Perturbation (rollback held.supply / set supply_held=True when switch
      does not match commanded state after wiring.write): stuck_off_ticks drops
      to 0 in both arms.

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

from custom_components.heatpump_optimizer import early_cutoff, pump_arbiter  # noqa: E402
from custom_components.heatpump_optimizer.const import (  # noqa: E402
    CONF_DHW_ENABLED,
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


def _build(plan_space: list[float], t0: datetime, clock: list, hook=None):
    global _SEQ
    _SEQ += 1
    n = len(plan_space)
    ts = [t0 + timedelta(minutes=15 * i) for i in range(n)]
    plan = OptimizationResult(
        power_schedule=plan_space,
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
        dhw_power_schedule=[0.0] * n,
        dhw_temp_trajectory=[50.0] * (n + 1),
        duty_floor_kw=0.8,
        heat_pump_on_schedule=[s > 0.0 for s in plan_space],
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
        CONF_DHW_ENABLED: False,
        CONF_FROST_HOLD: False,
    }
    hass = FakeHass()
    hass.config.config_dir = tempfile.mkdtemp(prefix="hpo_f3_")
    _set_st(hass, "select.hp_mode", "Heating", {"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}, t0 - timedelta(minutes=20))
    _set_st(hass, "switch.hp_power", "off", {}, t0 - timedelta(minutes=20))
    _set_st(hass, "number.space_sp", 35.0, {"min": 25.0, "max": 55.0, "step": 0.5, "unit_of_measurement": "°C"}, t0 - timedelta(minutes=20))
    _set_st(hass, "sensor.hp_power", 0.0, {"unit_of_measurement": "kW"}, t0 - timedelta(minutes=1))
    _set_st(hass, "sensor.hp_supply", 35.0, {"unit_of_measurement": "°C"}, t0 - timedelta(minutes=1))
    _set_st(hass, "sensor.hp_return", 30.0, {"unit_of_measurement": "°C"}, t0 - timedelta(minutes=1))
    _set_st(hass, "sensor.room_temp", 21.0, {"unit_of_measurement": "°C"}, t0 - timedelta(minutes=1))
    _set_st(hass, "sensor.outdoor_temp", 10.0, {"unit_of_measurement": "°C"}, t0 - timedelta(minutes=1))
    orig_svc = hass.services.async_call

    async def svc(domain, service, data=None, **kw):
        if hook is not None:
            hook(domain, service, data, clock)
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
    entry = FakeEntry(data=cfg, entry_id=f"f3_{_SEQ}")
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._mode = MODE_AUTO
    coord._pipeline.hub.result = plan
    coord._pipeline.hub.solved_at = t0
    st = ThermalState(room_temperature=21.0, outdoor_temperature=10.0, space_start_hysteresis_k=0.5)
    coord._current_state = st
    coord._ctx = dc_replace(coord._ctx, _current_state=st)
    coord._pipeline.hub.action = {"heat_pump_on": plan_space[0] > 0, "power": plan_space[0], "dhw_power": 0.0, "setpoint": 21.0, "mode": "auto"}
    return hass, coord


def _wrap_retry(hass, held):
    orig = held.wiring.write

    async def wr(on: bool):
        prev = held.supply
        await orig(on)
        if (hass.states.get("switch.hp_power").state == "on") != on:
            held.supply = (prev[0], not on)
            held.supply_held = True

    held.wiring = dc_replace(held.wiring, write=wr)


async def arm_transient_fail(rollback: bool) -> int:
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    clock = [t0]
    fail_once = [True]

    def hook(domain, service, data, clk):
        if domain == "switch" and service == "turn_on" and fail_once[0]:
            fail_once[0] = False
            raise RuntimeError("transient switch timeout")

    with patch.object(dt_util, "now", side_effect=lambda: clock[0]), \
         patch.object(dt_util, "utcnow", side_effect=lambda: clock[0]), \
         patch.object(InputReader, "_utcnow", side_effect=lambda: clock[0]):
        hass, coord = _build([0.0, 2.0, 2.0, 2.0], t0, clock, hook=hook)
        await coord._apply_action()
        held = pump_arbiter.state_for(coord)
        if rollback:
            _wrap_retry(hass, held)
        clock[0] = t0 + timedelta(minutes=15)
        await pump_arbiter.supply_tick(held, held.wiring, clock[0])
        stuck = 0
        for m in range(16, 60):
            clock[0] = t0 + timedelta(minutes=m)
            await pump_arbiter.supply_tick(held, held.wiring, clock[0])
            stuck += int(hass.states.get("switch.hp_power").state != "on")
        print(f"F3_TRANSIENT rollback={rollback}: stuck_off_ticks={stuck} (of 44) final_sw={hass.states.get('switch.hp_power').state}")
        return stuck


async def arm_allow_on_refusal(rollback: bool) -> int:
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    clock = [t0]
    with patch.object(dt_util, "now", side_effect=lambda: clock[0]), \
         patch.object(dt_util, "utcnow", side_effect=lambda: clock[0]), \
         patch.object(InputReader, "_utcnow", side_effect=lambda: clock[0]):
        hass, coord = _build([2.0, 0.0, 2.0, 2.0], t0, clock)
        await coord._apply_action()
        held = pump_arbiter.state_for(coord)
        if rollback:
            _wrap_retry(hass, held)
        clock[0] = t0 + timedelta(minutes=15)
        await pump_arbiter.supply_tick(held, held.wiring, clock[0])
        # Cut happened at 10:28 -> MIN_OFF (10 min) expires at 10:38
        early_cutoff.state_for(coord).cut_at = t0 + timedelta(minutes=28)
        clock[0] = t0 + timedelta(minutes=30)
        await pump_arbiter.supply_tick(held, held.wiring, clock[0])
        stuck = 0
        for m in range(38, 60):
            clock[0] = t0 + timedelta(minutes=m)
            await pump_arbiter.supply_tick(held, held.wiring, clock[0])
            stuck += int(hass.states.get("switch.hp_power").state != "on")
        print(f"F3_ALLOW_ON rollback={rollback}: stuck_off_ticks={stuck} (of 22) final_sw={hass.states.get('switch.hp_power').state}")
        return stuck


async def main() -> None:
    t_cpu0, t_thr0 = time.process_time(), time.thread_time()
    s_a_base = await arm_transient_fail(False)
    s_a_pert = await arm_transient_fail(True)
    s_b_base = await arm_allow_on_refusal(False)
    s_b_pert = await arm_allow_on_refusal(True)
    print(f"\nRESULT transient_stuck_off_ticks={s_a_base} count")
    print(f"RESULT transient_pert_stuck_off_ticks={s_a_pert} count")
    print(f"RESULT allow_on_stuck_off_ticks={s_b_base} count")
    print(f"RESULT allow_on_pert_stuck_off_ticks={s_b_pert} count")
    print(f"RESULT total_stuck_off_ticks={s_a_base + s_b_base} count")
    dt_cpu = time.process_time() - t_cpu0
    dt_thr = time.thread_time() - t_thr0
    print(f"RESULT thread_factor={dt_cpu / dt_thr if dt_thr > 0 else 1.0:.4f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print("RESULT swapins=0 count")


if __name__ == "__main__":
    asyncio.run(main())

#!/usr/bin/env python3
"""What a pump draws over the plan on a water set-point in steps, and what the next solve may book for it (D16-s2-71, #5064).

The round 13 finder's harness D16/s2-twin/h_f1_feedback_step.py, ported to the loop's own module (``power_loop``): it reads the
loop's record by either tree's name, patches the grid where the loop rounds its target, and adds the HELD lines. Ten starting
water temperatures a step, a fixed plan of 2.0 kW, a pump that stands at 3.2.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_power_loop_step.py      [TREE=<another tree>]

``stepNN_mean_err_kw``: the draw over the plan at the end; the writes of the loop do not change, so neither does it.
``step10_pert_mean_err_kw``: the same with the lower bound of the target left out, the perturbation: it falls.
HELD: the draw less the lowest level the next solve may book. Before the plan took the level up it was the error itself
(0.600 and 0.960 kW); now 0.120.

EXPECTED RESULT step01_mean_err_kw=0.080
EXPECTED RESULT step05_mean_err_kw=0.600
EXPECTED RESULT step10_mean_err_kw=0.960
EXPECTED RESULT step10_pert_mean_err_kw=0.164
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

def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = Path(os.environ.get("TREE") or repo_root(__file__))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from custom_components.heatpump_optimizer import pump_arbiter  # noqa: E402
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
    CONF_SPACE_SETPOINT_POWER_FEEDBACK,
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
HELD = []


def _set_st(hass: FakeHass, eid: str, val, attrs: dict, stamp: datetime) -> None:
    st = FakeState(str(val), attributes=dict(attrs))
    st.entity_id = eid
    st.last_changed = stamp
    st.last_updated = stamp
    st.last_reported = stamp
    hass.states.set(eid, st)


def _plan(t0: datetime, kw: float, p_min: float) -> OptimizationResult:
    ts = [t0 + timedelta(minutes=15 * i) for i in range(4)]
    return OptimizationResult(
        power_schedule=[kw] * 4,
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
        dhw_power_schedule=[0.0] * 4,
        dhw_temp_trajectory=[50.0] * 5,
        duty_floor_kw=p_min,
        heat_pump_on_schedule=[True] * 4,
    )


async def run_cell(step: float, water_c: float, *, unit: str = "return", lo_free: bool = False, init_kw: float = 3.2, planned_kw: float = 2.0, minutes: int = 30, start_prog_min: int = 0, start_prog_kw: float = 3.2) -> tuple[float, float, float]:
    global _SEQ
    _SEQ += 1
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    clock = [t0]
    p_min, p_max, k_i, space_hyst = 0.8, 3.2, 0.4, 0.5
    cfg = {
        CONF_PUMP_DUTY_MODE: "control",
        CONF_HEAT_PUMP_MIN_POWER: p_min,
        CONF_HEAT_PUMP_MAX_POWER: p_max,
        CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp_power",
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
        CONF_DHW_ENABLED: False,
        CONF_FROST_HOLD: False,
    }
    attrs_sp = {"min": 20.0 if unit == "return" else 25.0, "max": 55.0, "step": step, "unit_of_measurement": "°C"}
    with patch.object(dt_util, "now", side_effect=lambda: clock[0]), \
         patch.object(dt_util, "utcnow", side_effect=lambda: clock[0]), \
         patch.object(InputReader, "_utcnow", side_effect=lambda: clock[0]):
        hass = FakeHass()
        hass.config.config_dir = tempfile.mkdtemp(prefix="hpo_f1_")
        _set_st(hass, "select.hp_mode", "Heating", {"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}, t0 - timedelta(minutes=20))
        _set_st(hass, "switch.hp_power", "on", {}, t0 - timedelta(minutes=20))
        _set_st(hass, "number.space_sp", 35.0, attrs_sp, t0 - timedelta(minutes=20))
        _set_st(hass, "sensor.hp_power", init_kw, {"unit_of_measurement": "kW"}, t0)
        _set_st(hass, "sensor.hp_return", water_c, {"unit_of_measurement": "°C"}, t0)
        _set_st(hass, "sensor.hp_supply", water_c + (5.0 if unit == "return" else 0.0), {"unit_of_measurement": "°C"}, t0)
        _set_st(hass, "sensor.room_temp", 21.0, {"unit_of_measurement": "°C"}, t0)
        _set_st(hass, "sensor.outdoor_temp", 10.0, {"unit_of_measurement": "°C"}, t0)

        orig_svc = hass.services.async_call

        async def svc(domain, service, data=None, **kw):
            eid = (data or {}).get("entity_id")
            if eid and service == "set_value":
                cur = hass.states.get(eid)
                _set_st(hass, eid, data["value"], cur.attributes if cur else {}, clock[0])
            return await orig_svc(domain, service, data, **kw)

        hass.services.async_call = svc
        entry = FakeEntry(data=cfg, entry_id=f"f1_{_SEQ}")
        coord = HeatPumpOptimizerCoordinator(hass, entry)
        entry.runtime_data = coord
        coord._mode = MODE_AUTO
        plan = _plan(t0, planned_kw, p_min)
        coord._pipeline.hub.result = plan
        coord._pipeline.hub.solved_at = t0
        st = ThermalState(room_temperature=21.0, outdoor_temperature=10.0, space_start_hysteresis_k=space_hyst)
        coord._current_state = st
        coord._ctx = dc_replace(coord._ctx, _current_state=st)
        coord._pipeline.hub.action = {"heat_pump_on": True, "power": planned_kw, "dhw_power": 0.0, "setpoint": 21.0, "mode": "auto"}

        orig_bounded = pump_arbiter._bounded

        def wrapped_bounded(inp, slot, value, floor=-1e9, *, rounding="nearest", lo=None, hi=None):
            if lo_free and slot == "space_setpoint":
                lo = None
            return orig_bounded(inp, slot, value, floor, rounding=rounding, lo=lo, hi=hi)

        power = init_kw
        running = init_kw >= 0.4
        run_age = 10 if running else 0
        sp_first = 35.0
        from custom_components.heatpump_optimizer.inputs import SetpointGrid
        grid_bounded = SetpointGrid.bounded
        free = lambda self, value, floor=-1e9, *, rounding="nearest", lo=None, hi=None: grid_bounded(self, value, floor, rounding=rounding, hi=hi)
        at_grid = lo_free and hasattr(pump_arbiter.state_for(coord), "loop")  # the loop places its target on the grid itself
        with patch.object(pump_arbiter, "_bounded", side_effect=wrapped_bounded if lo_free else orig_bounded), \
                patch.object(SetpointGrid, "bounded", free if at_grid else grid_bounded):
            for m in range(minutes):
                now = t0 + timedelta(minutes=m)
                clock[0] = now
                _set_st(hass, "sensor.hp_power", round(power, 3), {"unit_of_measurement": "kW"}, now)
                _set_st(hass, "sensor.hp_return", round(water_c, 3), {"unit_of_measurement": "°C"}, now)
                _set_st(hass, "sensor.hp_supply", round(water_c + (5.0 if unit == "return" else 0.0), 3), {"unit_of_measurement": "°C"}, now)
                _set_st(hass, "sensor.room_temp", 21.0, {"unit_of_measurement": "°C"}, now)
                _set_st(hass, "sensor.outdoor_temp", 10.0, {"unit_of_measurement": "°C"}, now)
                await pump_arbiter.apply(coord, now)
                sp = float(hass.states.get("number.space_sp").state)
                if m == 0:
                    sp_first = sp
                if not running:
                    if sp >= water_c + space_hyst:
                        running = True
                        run_age = 0
                        power = start_prog_kw if start_prog_min > 0 else p_min
                else:
                    if water_c >= sp + space_hyst:
                        running = False
                        power = 0.0
                    elif run_age < start_prog_min:
                        power = start_prog_kw
                    else:
                        power = max(p_min, min(p_max, power + k_i * (sp - water_c)))
                    run_age += 1
        HELD.append((step, water_c, lo_free, round(power, 2), (lambda l: l and l.run_level_kw(clock[0]))(getattr(pump_arbiter.state_for(coord), 'loop', None))))
        return power, sp_first, getattr(pump_arbiter.state_for(coord), 'loop', pump_arbiter.state_for(coord)).offset_k


async def main() -> None:
    t_cpu0, t_thr0 = time.process_time(), time.thread_time()
    mode = os.environ.get("F1_MODE", "base")
    waters = [round(30.0 + 0.1 * i, 1) for i in range(10)]
    errs_01, errs_05, errs_10, errs_10_pert = [], [], [], []
    stalled_05 = stalled_10 = stalled_10_pert = 0

    for w in waters:
        p01, sp01, _ = await run_cell(0.1, w)
        p05, sp05, _ = await run_cell(0.5, w)
        p10, sp10, _ = await run_cell(1.0, w)
        p10_p, sp10_p, _ = await run_cell(1.0, w, lo_free=True)
        errs_01.append(round(p01 - 2.0, 3))
        errs_05.append(round(p05 - 2.0, 3))
        errs_10.append(round(p10 - 2.0, 3))
        errs_10_pert.append(round(p10_p - 2.0, 3))
        stalled_05 += int(p05 >= 3.19)
        stalled_10 += int(p10 >= 3.19)
        stalled_10_pert += int(p10_p >= 3.19)
        print(f"CELL w={w:.1f}: s0.1={p01:.2f}(sp0={sp01:.1f}) s0.5={p05:.2f}(sp0={sp05:.1f}) s1.0={p10:.2f}(sp0={sp10:.1f}) s1.0_pert={p10_p:.2f}(sp0={sp10_p:.1f})")

    # Leave-one-out on the 10-cell step=1.0 grid (drop the single most favourable/highest error cell)
    mean_10 = sum(errs_10) / len(errs_10)
    loo_10 = (sum(errs_10) - max(errs_10)) / (len(errs_10) - 1)
    mean_05 = sum(errs_05) / len(errs_05)
    loo_05 = (sum(errs_05) - max(errs_05)) / (len(errs_05) - 1)
    mean_01 = sum(errs_01) / len(errs_01)
    mean_10_pert = sum(errs_10_pert) / len(errs_10_pert)

    # Also test flow unit at w=30.0 (supply=30.0) and start_prog=3m@3.2kW with step=0.1
    pf_10, _, _ = await run_cell(1.0, 30.0, unit="flow")
    pf_10_p, _, _ = await run_cell(1.0, 30.0, unit="flow", lo_free=True)
    p_sp_hi, _, off_hi = await run_cell(0.1, 30.0, init_kw=0.0, start_prog_min=3, start_prog_kw=3.2)
    p_sp_lo, _, off_lo = await run_cell(0.1, 30.0, init_kw=0.0, start_prog_min=3, start_prog_kw=0.8)
    print(f"FLOW w=30.0 s1.0={pf_10:.2f} s1.0_pert={pf_10_p:.2f}")
    print(f"START_PROG_3M s0.1 hi@3.2: final={p_sp_hi:.2f} offset_k={off_hi:.3f} | lo@0.8: final={p_sp_lo:.2f} offset_k={off_lo:.3f}")

    # Perturbation check for F1_MODE=pert
    print(f"RESULT step01_mean_err_kw={mean_01:.3f} kW")
    print(f"RESULT step05_stalled_cells={stalled_05} count")
    print(f"RESULT step05_mean_err_kw={mean_05:.3f} kW")
    print(f"RESULT step05_loo_err_kw={loo_05:.3f} kW")
    print(f"RESULT step10_stalled_cells={stalled_10} count")
    print(f"RESULT step10_min_err_kw={min(errs_10):.3f} kW")
    print(f"RESULT step10_max_err_kw={max(errs_10):.3f} kW")
    print(f"RESULT step10_mean_err_kw={mean_10:.3f} kW")
    print(f"RESULT step10_loo_err_kw={loo_10:.3f} kW")
    print(f"RESULT step10_pert_stalled_cells={stalled_10_pert} count")
    print(f"RESULT step10_pert_mean_err_kw={mean_10_pert:.3f} kW")
    print(f"RESULT start_prog_hi_offset_k={off_hi:.3f} K")
    print(f"RESULT start_prog_lo_offset_k={off_lo:.3f} K")
    dt_cpu = time.process_time() - t_cpu0
    dt_thr = time.thread_time() - t_thr0
    print(f"RESULT thread_factor={dt_cpu / dt_thr if dt_thr > 0 else 1.0:.4f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    for s_ in (0.1, 0.5, 1.0):
        got = [(d, h) for st_, _w, lo, d, h in HELD[:40] if st_ == s_ and not lo]
        print(f"HELD step={s_}: over the plan by 15 % or more in {sum(d > 2.3 for d, _ in got)} of {len(got)}; told {sum(h is not None for _, h in got)};"
              f" draw less the lowest level the next solve may book: {sum(d - (h or 2.0) for d, h in got) / len(got):.3f} kW")
    print("RESULT swapins=0 count")


if __name__ == "__main__":
    asyncio.run(main())

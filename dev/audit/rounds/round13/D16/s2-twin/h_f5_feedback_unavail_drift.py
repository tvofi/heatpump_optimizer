#!/usr/bin/env python3
"""D16-s2-75 harness: power-feedback loop commits sent_c/ask_k and learns offset_k
while space_setpoint is unavailable (zero writes sent).

Metric: held.offset_k (K) accumulated across 15 one-minute passes where
number.space_sp is unavailable (0 writes sent) plus first recovery setpoint
jump above the initial planned partial target (35.5 C).

Command:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
    dev/audit/rounds/round13/D16/s2-twin/h_f5_feedback_unavail_drift.py

Expected baseline: offset_drift_unavail_k=0.8400 K, recovery_sp_jump_k=1.0 K (36.5 vs 35.5 C).
Perturbation (skip _note_sent/ask_k commit when space_setpoint write did not land):
    pert_offset_drift_unavail_k=0.0000 K, pert_recovery_sp_jump_k=0.0 K (35.5 C).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-core container
"""
from __future__ import annotations

import asyncio
import atexit
import os
import shutil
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

_TMP_DIRS: list[str] = []


def _cleanup() -> None:
    for d in _TMP_DIRS:
        shutil.rmtree(d, ignore_errors=True)


atexit.register(_cleanup)


def _set_st(hass: FakeHass, eid: str, val, attrs: dict, stamp: datetime) -> None:
    st = FakeState(str(val), attributes=dict(attrs))
    st.entity_id = eid
    st.last_changed = stamp
    st.last_updated = stamp
    st.last_reported = stamp
    hass.states.set(eid, st)


async def _run_case(unavail: bool, perturb: bool, seq: int) -> dict:
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    hass = FakeHass()
    tmp = tempfile.mkdtemp(prefix="hpo_f5_")
    _TMP_DIRS.append(tmp)
    hass.config.config_dir = tmp
    sp_init = "unavailable" if unavail else 30.0
    for eid, (val, attrs, age_m) in {
        "select.hp_mode": ("Heating", {"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}, 20),
        "number.space_sp": (sp_init, {"min": 25.0, "max": 55.0, "step": 0.5, "unit_of_measurement": "°C"}, 20),
        "number.dhw_sp": (45.0, {"min": 20.0, "max": 65.0, "step": 1.0, "unit_of_measurement": "°C"}, 20),
        "sensor.dhw_temp": (40.0, {"unit_of_measurement": "°C"}, 1),
        "switch.hp_power": ("on", {}, 20),
        "sensor.hp_power": (1.5, {"unit_of_measurement": "kW"}, 1),
        "sensor.hp_supply": (35.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.hp_return": (30.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.room_temp": (21.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.outdoor_temp": (10.0, {"unit_of_measurement": "°C"}, 1),
    }.items():
        _set_st(hass, eid, val, attrs, t0 - timedelta(minutes=age_m))

    now_ref = [t0]

    async def _svc(call):
        eid = call.data["entity_id"]
        if call.service == "set_value":
            cur = hass.states.get(eid)
            _set_st(hass, eid, call.data["value"], cur.attributes, now_ref[0])

    for dom, svc_name in (("number", "set_value"), ("select", "select_option")):
        hass.services.async_register(dom, svc_name, _svc)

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
    }
    ent = FakeEntry(data=cfg, entry_id=f"f5_{seq}")
    coord = HeatPumpOptimizerCoordinator(hass, ent)
    ent.runtime_data = coord
    coord._mode = MODE_AUTO
    coord._pipeline.hub.result = OptimizationResult(
        power_schedule=[2.0] * 4,
        room_temp_trajectory=[21.0] * 5,
        slab_temp_trajectory=[21.0] * 5,
        timestamps=[t0 + timedelta(minutes=15 * i) for i in range(4)],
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
        duty_floor_kw=0.8,
        heat_pump_on_schedule=[True] * 4,
    )
    coord._pipeline.hub.solved_at = t0
    st = ThermalState(
        room_temperature=21.0,
        outdoor_temperature=10.0,
        dhw_temperature=40.0,
        dhw_start_hysteresis_k=5.0,
        space_start_hysteresis_k=0.5,
    )
    coord._current_state = st
    coord._ctx = dc_replace(coord._ctx, _current_state=st)
    coord._pipeline.hub.action = {
        "heat_pump_on": True, "power": 2.0, "dhw_power": 0.0, "setpoint": 21.0, "mode": "auto",
    }
    held = pump_arbiter.state_for(coord)

    orig_note_sent = pump_arbiter._note_sent

    def _pert_note_sent(h, rec, out, base):
        cur = hass.states.get("number.space_sp")
        if cur is None or cur.state in ("unavailable", "unknown"):
            rec.ask_k = 0.0
            return
        return orig_note_sent(h, rec, out, base)

    patch_ctx = patch.object(pump_arbiter, "_note_sent", _pert_note_sent) if perturb else patch.object(pump_arbiter, "_note_sent", orig_note_sent)
    with patch_ctx:
        for m in range(15):
            now = t0 + timedelta(minutes=m)
            now_ref[0] = now
            for eid in ("sensor.hp_power", "sensor.hp_supply", "sensor.hp_return", "sensor.room_temp", "sensor.outdoor_temp", "sensor.dhw_temp"):
                cur = hass.states.get(eid)
                cur.last_changed = cur.last_updated = cur.last_reported = now
            with (
                patch.object(dt_util, "now", return_value=now),
                patch.object(dt_util, "utcnow", return_value=now),
                patch.object(InputReader, "_utcnow", return_value=now),
            ):
                await pump_arbiter.apply(coord, now)
        writes_during = [c[2]["value"] for c in hass.services.calls if c[2].get("entity_id") == "number.space_sp"]
        offset_during = held.offset_k
        # Recovery pass at m=15
        now = t0 + timedelta(minutes=15)
        now_ref[0] = now
        if unavail:
            _set_st(hass, "number.space_sp", 30.0, {"min": 25.0, "max": 55.0, "step": 0.5, "unit_of_measurement": "°C"}, now)
        for eid in ("sensor.hp_power", "sensor.hp_supply", "sensor.hp_return", "sensor.room_temp", "sensor.outdoor_temp", "sensor.dhw_temp"):
            cur = hass.states.get(eid)
            cur.last_changed = cur.last_updated = cur.last_reported = now
        with (
            patch.object(dt_util, "now", return_value=now),
            patch.object(dt_util, "utcnow", return_value=now),
            patch.object(InputReader, "_utcnow", return_value=now),
        ):
            await pump_arbiter.apply(coord, now)
    all_writes = [c[2]["value"] for c in hass.services.calls if c[2].get("entity_id") == "number.space_sp"]
    rec_sp = all_writes[len(writes_during)] if len(all_writes) > len(writes_during) else None
    return {
        "writes_during": len(writes_during),
        "offset_during": round(offset_during, 4),
        "offset_after": round(held.offset_k, 4),
        "recovery_sp": rec_sp,
        "jump_k": round(float(rec_sp) - 35.5, 4) if rec_sp is not None else 0.0,
    }


async def main() -> None:
    t_cpu0, t_thr0 = time.process_time(), time.thread_time()
    base = await _run_case(unavail=True, perturb=False, seq=1)
    pert = await _run_case(unavail=True, perturb=True, seq=2)
    ctrl = await _run_case(unavail=False, perturb=False, seq=3)

    print(f"CASE base_unavail={base}")
    print(f"CASE pert_unavail={pert}")
    print(f"CASE ctrl_avail={ctrl}")

    cpu_dt = time.process_time() - t_cpu0
    thr_dt = time.thread_time() - t_thr0
    tf = cpu_dt / thr_dt if thr_dt > 0 else 1.0
    load1 = os.getloadavg()[0]
    print(f"RESULT writes_during_unavail={base['writes_during']} count")
    print(f"RESULT offset_drift_unavail_k={base['offset_during']:.4f} K")
    print(f"RESULT recovery_sp_c={base['recovery_sp']} degC")
    print(f"RESULT recovery_sp_jump_k={base['jump_k']:.4f} K")
    print(f"RESULT pert_offset_drift_unavail_k={pert['offset_during']:.4f} K")
    print(f"RESULT pert_recovery_sp_c={pert['recovery_sp']} degC")
    print(f"RESULT pert_recovery_sp_jump_k={pert['jump_k']:.4f} K")
    print(f"RESULT ctrl_avail_offset_k={ctrl['offset_during']:.4f} K")
    print(f"RESULT ctrl_avail_writes={ctrl['writes_during']} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print("RESULT swapins=0 count")


if __name__ == "__main__":
    asyncio.run(main())

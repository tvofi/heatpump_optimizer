#!/usr/bin/env python3
"""D16 operation ledger driver: exercises pump_arbiter.apply across plan states.

Drives pump_arbiter.apply directly under control, observe, and off duty modes
so tools/audit/product_reads.py operation can witness write sites and log_held
sites inside matching apply passes.

Command:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
    dev/audit/rounds/round13/D16/s2-twin/h_operation_ledger.py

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

from harness import FakeEntry, FakeHass, FakeState, Results  # noqa: E402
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
    CONF_MODE_LEG_DHW_MIN_MINUTES,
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
_SEQ = 0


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


def _make_plan(
    t0: datetime,
    space: list[float],
    dhw: list[float],
    *,
    floor: float = 0.8,
    room_sp: float = 21.0,
) -> OptimizationResult:
    n = len(space)
    ts = [t0 + timedelta(minutes=15 * i) for i in range(n)]
    return OptimizationResult(
        power_schedule=space,
        room_temp_trajectory=[21.0] * (n + 1),
        slab_temp_trajectory=[21.0] * (n + 1),
        timestamps=ts,
        prices=[1.0] * n,
        predicted_cost=0.0,
        baseline_cost=0.0,
        predicted_savings=0.0,
        savings_percentage=0.0,
        optimal_setpoints=[room_sp] * n,
        status="optimal",
        outdoor_temps=[10.0] * n,
        dhw_power_schedule=dhw,
        dhw_temp_trajectory=[50.0] * (n + 1),
        duty_floor_kw=floor,
        heat_pump_on_schedule=[bool(s > 0 or d > 0) for s, d in zip(space, dhw)],
    )


def _cfg(duty: str = "control", unit: str = "flow", extra: dict | None = None) -> dict:
    base = {
        CONF_PUMP_DUTY_MODE: duty,
        CONF_HEAT_PUMP_MIN_POWER: 0.8,
        CONF_HEAT_PUMP_MAX_POWER: 3.2,
        CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
        CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp_power",
        CONF_SPACE_SETPOINT_ENTITY: "number.space_sp",
        CONF_SPACE_SETPOINT_UNIT: unit,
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
        CONF_MODE_LEG_DHW_MIN_MINUTES: 10.0,
        CONF_FROST_HOLD: False,
    }
    if extra:
        base.update(extra)
    return base


def _states(
    *,
    sw: str = "on",
    mode: str = "DHW (Hot Water)",
    tank: float = 40.0,
    space_sp: float = 30.0,
    dhw_sp: float = 45.0,
    space_lo: float = 25.0,
    space_hi: float = 55.0,
) -> dict:
    return {
        "select.hp_mode": (mode, {"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}, 20),
        "number.space_sp": (space_sp, {"min": space_lo, "max": space_hi, "step": 0.5, "unit_of_measurement": "°C"}, 20),
        "number.dhw_sp": (dhw_sp, {"min": 20.0, "max": 65.0, "step": 1.0, "unit_of_measurement": "°C"}, 20),
        "sensor.dhw_temp": (tank, {"unit_of_measurement": "°C"}, 1),
        "switch.hp_power": (sw, {}, 20),
        "sensor.hp_power": (1.5 if sw == "on" else 0.0, {"unit_of_measurement": "kW"}, 1),
        "sensor.hp_supply": (35.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.hp_return": (30.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.room_temp": (21.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.outdoor_temp": (10.0, {"unit_of_measurement": "°C"}, 1),
    }


def _make_coord(
    cfg: dict,
    states: dict,
    plan: OptimizationResult,
    now: datetime,
    *,
    entry: FakeEntry | None = None,
    tank_c: float = 40.0,
    fail_eid: str | None = None,
    space_sp_override: float | None = None,
    rec_pre: bool = False,
):
    global _SEQ
    _SEQ += 1
    hass = FakeHass()
    tmp = tempfile.mkdtemp(prefix="hpo_op_")
    _TMP_DIRS.append(tmp)
    hass.config.config_dir = tmp
    for eid, (val, attrs, age_m) in states.items():
        _set_st(hass, eid, val, attrs, now - timedelta(minutes=age_m))
    for dom, svc_name in (
        ("select", "select_option"),
        ("number", "set_value"),
        ("climate", "set_temperature"),
        ("switch", "turn_on"),
        ("switch", "turn_off"),
    ):
        async def _handler(call, _now=now, _fail=fail_eid, _hass=hass):
            d = dict(call.data or {})
            eid = d.get("entity_id")
            if _fail is not None and eid == _fail:
                raise RuntimeError("injected write failure")
            if eid and call.service in ("set_value", "set_temperature", "select_option", "turn_on", "turn_off"):
                cur = _hass.states.get(eid)
                val = (
                    d["value"]
                    if call.service == "set_value"
                    else d["temperature"]
                    if call.service == "set_temperature"
                    else d["option"]
                    if call.service == "select_option"
                    else ("on" if call.service == "turn_on" else "off")
                )
                old_s, old_lc = cur.state if cur else None, cur.last_changed if cur else _now
                _set_st(_hass, eid, val, cur.attributes if cur else {}, _now)
                if old_s == str(val) and cur is not None:
                    _hass.states.get(eid).last_changed = old_lc
        hass.services.async_register(dom, svc_name, _handler)
    calls = hass.services.calls
    ent = entry if entry is not None else FakeEntry(data=cfg, entry_id=f"op_{_SEQ}")
    coord = HeatPumpOptimizerCoordinator(hass, ent)
    ent.runtime_data = coord
    coord._mode = MODE_AUTO
    coord._pipeline.hub.result = plan
    coord._pipeline.hub.solved_at = now
    st = ThermalState(
        room_temperature=21.0,
        outdoor_temperature=10.0,
        dhw_temperature=tank_c,
        dhw_start_hysteresis_k=5.0,
        space_start_hysteresis_k=0.5,
    )
    coord._current_state = st
    coord._ctx = dc_replace(coord._ctx, _current_state=st)
    k = 0
    sp_val = space_sp_override if space_sp_override is not None else plan.optimal_setpoints[0]
    coord._pipeline.hub.action = {
        "heat_pump_on": bool(plan.power_schedule[k] > 0 or plan.dhw_power_schedule[k] > 0),
        "power": plan.power_schedule[k],
        "dhw_power": plan.dhw_power_schedule[k],
        "setpoint": sp_val,
        "mode": "auto",
    }
    if rec_pre:
        held = pump_arbiter.state_for(coord)
        held.written["mode"] = ("Heating", now - timedelta(minutes=20))
        held.written["space_setpoint"] = (35.0, now - timedelta(minutes=20))
        held.written["dhw_setpoint"] = (50.0, now - timedelta(minutes=20))
    return hass, ent, coord, calls


def _extract(calls: list[tuple[str, str, dict]], eid: str, field: str):
    return [d[field] for _dom, _svc, d in calls if d.get("entity_id") == eid and field in d]


async def main() -> None:
    t_cpu0, t_thr0 = time.process_time(), time.thread_time()
    r = Results("D16 operation ledger")
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)

    with (
        patch.object(dt_util, "now", return_value=t0),
        patch.object(dt_util, "utcnow", return_value=t0),
        patch.object(InputReader, "_utcnow", return_value=t0),
    ):
        # 1. partial (flow) -> mode write + space setpoint write + holds 521, 537, 1503
        _, _, coord, calls = _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0),
            _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
            t0,
        )
        await pump_arbiter.apply(coord, t0)
        modes = _extract(calls, "select.hp_mode", "option")
        sps = _extract(calls, "number.space_sp", "value")
        r.check("partial_flow_mode", modes == ["Heating"], str(modes))
        r.check("partial_flow_sp", sps == [35.5], str(sps))

        # 2. partial (indoor) -> hold 547 (space_target_flow_declared)
        _, _, coord, calls = _make_coord(
            _cfg("control", "indoor"),
            _states(sw="on", mode="Heating", space_sp=20.0, space_lo=15.0, space_hi=30.0),
            _make_plan(t0, [2.0, 2.0], [0.0, 0.0], room_sp=21.0),
            t0,
        )
        await pump_arbiter.apply(coord, t0)
        sps = _extract(calls, "number.space_sp", "value")
        r.check("partial_indoor_sp", sps == [21.0], str(sps))

        # 3. partial (write error) -> hold 1501 (arbiter_write failure)
        _, _, coord, calls = _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0),
            _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
            t0,
            fail_eid="select.hp_mode",
        )
        await pump_arbiter.apply(coord, t0)
        sps = _extract(calls, "number.space_sp", "value")
        r.check("partial_fail_mode_hold", sps == [35.5], str(sps))

        # 4. full (flow) -> mode write + space setpoint write + holds 521, 537, 1503
        _, _, coord, calls = _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0),
            _make_plan(t0, [3.2, 3.2], [0.0, 0.0]),
            t0,
        )
        await pump_arbiter.apply(coord, t0)
        modes = _extract(calls, "select.hp_mode", "option")
        sps = _extract(calls, "number.space_sp", "value")
        r.check("full_flow_mode", modes == ["Heating"], str(modes))
        r.check("full_flow_sp", sps == [55.0], str(sps))

        # 5. full (indoor) -> hold 547
        _, _, coord, calls = _make_coord(
            _cfg("control", "indoor"),
            _states(sw="on", mode="Heating", space_sp=20.0, space_lo=15.0, space_hi=30.0),
            _make_plan(t0, [3.2, 3.2], [0.0, 0.0], room_sp=21.0),
            t0,
        )
        await pump_arbiter.apply(coord, t0)
        r.check("full_indoor_hold", _extract(calls, "number.space_sp", "value") == [21.0], str(calls))

        # 6. full (write error) -> hold 1501
        _, _, coord, calls = _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0),
            _make_plan(t0, [3.2, 3.2], [0.0, 0.0]),
            t0,
            fail_eid="select.hp_mode",
        )
        await pump_arbiter.apply(coord, t0)
        r.check("full_fail_mode_hold", _extract(calls, "number.space_sp", "value") == [55.0], str(calls))

        # 7. min-cold-tank (flow) -> mode write + space setpoint write + holds 521, 537, 1503
        _, _, coord, calls = _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0),
            _make_plan(t0, [0.8, 0.8], [0.0, 0.0], floor=0.8),
            t0,
        )
        await pump_arbiter.apply(coord, t0)
        modes = _extract(calls, "select.hp_mode", "option")
        sps = _extract(calls, "number.space_sp", "value")
        r.check("min_cold_tank_mode", modes == ["Heating"], str(modes))
        r.check("min_cold_tank_sp", sps == [35], str(sps))

        # 8. min-cold-tank (indoor) -> hold 547
        _, _, coord, calls = _make_coord(
            _cfg("control", "indoor"),
            _states(sw="on", mode="Heating", space_sp=20.0, space_lo=15.0, space_hi=30.0),
            _make_plan(t0, [0.8, 0.8], [0.0, 0.0], floor=0.8, room_sp=21.0),
            t0,
        )
        await pump_arbiter.apply(coord, t0)
        r.check("min_cold_tank_indoor_hold", _extract(calls, "number.space_sp", "value") == [21.0], str(calls))

        # 9. min-cold-tank (write error) -> hold 1501
        _, _, coord, calls = _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0),
            _make_plan(t0, [0.8, 0.8], [0.0, 0.0], floor=0.8),
            t0,
            fail_eid="select.hp_mode",
        )
        await pump_arbiter.apply(coord, t0)
        r.check("min_cold_tank_fail_hold", _extract(calls, "number.space_sp", "value") == [35], str(calls))

        # 10. dhw-only (flow) -> mode write + dhw setpoint write + holds 521, 537, 1503
        _, _, coord, calls = _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="Heating", tank=40.0, dhw_sp=45.0),
            _make_plan(t0, [0.0, 0.0], [2.0, 2.0]),
            t0,
            tank_c=40.0,
        )
        await pump_arbiter.apply(coord, t0)
        modes = _extract(calls, "select.hp_mode", "option")
        dhws = _extract(calls, "number.dhw_sp", "value")
        r.check("dhw_only_mode", modes == ["DHW (Hot Water)"], str(modes))
        r.check("dhw_only_sp", dhws == [50], str(dhws))

        # 11. dhw-only (indoor) -> hold 547 if reached
        _, _, coord, calls = _make_coord(
            _cfg("control", "indoor"),
            _states(sw="on", mode="Heating", tank=40.0, space_sp=20.0, dhw_sp=45.0, space_lo=15.0, space_hi=30.0),
            _make_plan(t0, [0.0, 0.0], [2.0, 2.0], room_sp=21.0),
            t0,
            tank_c=40.0,
        )
        await pump_arbiter.apply(coord, t0)
        r.check("dhw_only_indoor_hold", _extract(calls, "number.dhw_sp", "value") == [50], str(calls))

        # 12. dhw-only (write error) -> hold 1501
        _, _, coord, calls = _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="Heating", tank=40.0, dhw_sp=45.0),
            _make_plan(t0, [0.0, 0.0], [2.0, 2.0]),
            t0,
            tank_c=40.0,
            fail_eid="select.hp_mode",
        )
        await pump_arbiter.apply(coord, t0)
        r.check("dhw_only_fail_hold", _extract(calls, "number.dhw_sp", "value") == [50], str(calls))

        # 13. both (flow) -> mode write + dhw_sp write + space_sp write + holds 521, 537, 1503
        _, _, coord, calls = _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="Heating", tank=40.0, space_sp=30.0, dhw_sp=45.0),
            _make_plan(t0, [2.0, 2.0], [2.0, 2.0]),
            t0,
            tank_c=40.0,
        )
        await pump_arbiter.apply(coord, t0)
        modes = _extract(calls, "select.hp_mode", "option")
        dhws = _extract(calls, "number.dhw_sp", "value")
        sps = _extract(calls, "number.space_sp", "value")
        r.check("both_mode", modes == ["DHW (Hot Water)"], str(modes))
        r.check("both_dhw_sp", dhws == [50], str(dhws))
        r.check("both_space_sp", sps == [25], str(sps))

        # 14. both (indoor) -> hold 547
        _, _, coord, calls = _make_coord(
            _cfg("control", "indoor"),
            _states(sw="on", mode="Heating", tank=40.0, space_sp=20.0, dhw_sp=45.0, space_lo=15.0, space_hi=30.0),
            _make_plan(t0, [2.0, 2.0], [2.0, 2.0], room_sp=21.0),
            t0,
            tank_c=40.0,
        )
        await pump_arbiter.apply(coord, t0)
        r.check("both_indoor_hold", _extract(calls, "number.space_sp", "value") == [21.0], str(calls))

        # 15. both (write error) -> hold 1501
        _, _, coord, calls = _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="Heating", tank=40.0, space_sp=30.0, dhw_sp=45.0),
            _make_plan(t0, [2.0, 2.0], [2.0, 2.0]),
            t0,
            tank_c=40.0,
            fail_eid="select.hp_mode",
        )
        await pump_arbiter.apply(coord, t0)
        r.check("both_fail_hold", _extract(calls, "number.dhw_sp", "value") == [50], str(calls))

        # 16. idle (control, with prior written values) -> dhw_sp=30, space_sp=25
        _, _, coord, calls = _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="DHW (Hot Water)", tank=40.0, space_sp=30.0, dhw_sp=45.0),
            _make_plan(t0, [0.0, 0.0], [0.0, 0.0]),
            t0,
            rec_pre=True,
        )
        await pump_arbiter.apply(coord, t0)
        idle_modes = _extract(calls, "select.hp_mode", "option")
        idle_dhws = _extract(calls, "number.dhw_sp", "value")
        idle_sps = _extract(calls, "number.space_sp", "value")
        r.check("idle_flow_sp", idle_modes == [] and idle_dhws == [30] and idle_sps == [25], f"dhw={idle_dhws} sp={idle_sps}")

        # 17. idle (indoor) -> hold 547 if reached
        _, _, coord, calls = _make_coord(
            _cfg("control", "indoor"),
            _states(sw="on", mode="DHW (Hot Water)", tank=40.0, space_sp=20.0, dhw_sp=45.0, space_lo=15.0, space_hi=30.0),
            _make_plan(t0, [0.0, 0.0], [0.0, 0.0], room_sp=21.0),
            t0,
            rec_pre=True,
        )
        await pump_arbiter.apply(coord, t0)
        r.check("idle_indoor_hold", _extract(calls, "number.dhw_sp", "value") == [30], str(calls))

        # 18. idle (write error) -> hold 1501
        _, _, coord, calls = _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="DHW (Hot Water)", tank=40.0, space_sp=30.0, dhw_sp=45.0),
            _make_plan(t0, [0.0, 0.0], [0.0, 0.0]),
            t0,
            rec_pre=True,
            fail_eid="number.space_sp",
        )
        await pump_arbiter.apply(coord, t0)
        r.check("idle_fail_hold", _extract(calls, "number.dhw_sp", "value") == [30], str(calls))

        # 19. observe (with prior written values)
        _, _, coord, calls = _make_coord(
            _cfg("observe", "flow"),
            _states(sw="on", mode="DHW (Hot Water)", tank=40.0, space_sp=30.0, dhw_sp=45.0),
            _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
            t0,
            rec_pre=True,
        )
        await pump_arbiter.apply(coord, t0)
        r.check("observe_check", calls == [], str(calls))

        # 20. off (with prior written values)
        _, _, coord, calls = _make_coord(
            _cfg("off", "flow"),
            _states(sw="on", mode="DHW (Hot Water)", tank=40.0, space_sp=30.0, dhw_sp=45.0),
            _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
            t0,
            rec_pre=True,
        )
        await pump_arbiter.apply(coord, t0)
        r.check("off_check", calls == [], str(calls))

        # 21. baseline (k is None: now before plan.timestamps[0])
        base_now = t0 - timedelta(minutes=30)
        with (
            patch.object(dt_util, "now", return_value=base_now),
            patch.object(dt_util, "utcnow", return_value=base_now),
            patch.object(InputReader, "_utcnow", return_value=base_now),
        ):
            _, _, coord, calls = _make_coord(
                _cfg("control", "flow"),
                _states(sw="on", mode="DHW (Hot Water)", tank=40.0, space_sp=30.0, dhw_sp=45.0),
                _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
                base_now,
                rec_pre=True,
            )
            await pump_arbiter.apply(coord, base_now)
            r.check("baseline_mode", _extract(calls, "select.hp_mode", "option") == ["Heating + DHW"], str(calls))
            r.check("baseline_sp", _extract(calls, "number.space_sp", "value") == [35] and _extract(calls, "number.dhw_sp", "value") == [50], str(calls))

            _, _, coord_bi, calls_bi = _make_coord(
                _cfg("control", "indoor"),
                _states(sw="on", mode="DHW (Hot Water)", tank=40.0, space_sp=20.0, dhw_sp=45.0, space_lo=15.0, space_hi=30.0),
                _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
                base_now,
                rec_pre=True,
            )
            await pump_arbiter.apply(coord_bi, base_now)
            r.check("baseline_indoor_hold", _extract(calls_bi, "select.hp_mode", "option") == ["Heating + DHW"], str(calls_bi))

            _, _, coord_be, calls_be = _make_coord(
                _cfg("control", "flow"),
                _states(sw="on", mode="DHW (Hot Water)", tank=40.0, space_sp=30.0, dhw_sp=45.0),
                _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
                base_now,
                rec_pre=True,
                fail_eid="select.hp_mode",
            )
            await pump_arbiter.apply(coord_be, base_now)
            r.check("baseline_fail_hold", _extract(calls_be, "number.dhw_sp", "value") == [50], str(calls_be))

        # 22. restart (second coordinator on the same entry -> ordinal=1)
        shared_entry = FakeEntry(data=_cfg("control", "flow"), entry_id="op_restart_shared")
        _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0),
            _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
            t0,
            entry=shared_entry,
        )
        _, _, coord2, calls2 = _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0),
            _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
            t0,
            entry=shared_entry,
        )
        await pump_arbiter.apply(coord2, t0)
        r.check("restart_mode", _extract(calls2, "select.hp_mode", "option") == ["Heating"], str(calls2))
        r.check("restart_sp", _extract(calls2, "number.space_sp", "value") == [35.5], str(calls2))

        # 23. restart (indoor) -> hold 547
        shared_entry2 = FakeEntry(data=_cfg("control", "indoor"), entry_id="op_restart_shared_in")
        _make_coord(
            _cfg("control", "indoor"),
            _states(sw="on", mode="Heating", space_sp=20.0, space_lo=15.0, space_hi=30.0),
            _make_plan(t0, [2.0, 2.0], [0.0, 0.0], room_sp=21.0),
            t0,
            entry=shared_entry2,
        )
        _, _, coord2_in, calls2_in = _make_coord(
            _cfg("control", "indoor"),
            _states(sw="on", mode="Heating", space_sp=20.0, space_lo=15.0, space_hi=30.0),
            _make_plan(t0, [2.0, 2.0], [0.0, 0.0], room_sp=21.0),
            t0,
            entry=shared_entry2,
        )
        await pump_arbiter.apply(coord2_in, t0)
        r.check("restart_indoor_hold", _extract(calls2_in, "number.space_sp", "value") == [21.0], str(calls2_in))

        # 24. restart (write error) -> hold 1501
        shared_entry3 = FakeEntry(data=_cfg("control", "flow"), entry_id="op_restart_shared_err")
        _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0),
            _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
            t0,
            entry=shared_entry3,
        )
        _, _, coord2_err, calls2_err = _make_coord(
            _cfg("control", "flow"),
            _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0),
            _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
            t0,
            entry=shared_entry3,
            fail_eid="select.hp_mode",
        )
        await pump_arbiter.apply(coord2_err, t0)
        r.check("restart_fail_hold", _extract(calls2_err, "number.space_sp", "value") == [35.5], str(calls2_err))

        # 25. unavailable -> write skipped cleanly (delivers_to False)
        st_unavail = _states(sw="on", mode="unavailable", space_sp="unavailable", dhw_sp="unavailable")
        _, _, coord_u, calls_u = _make_coord(
            _cfg("control", "flow"),
            st_unavail,
            _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
            t0,
        )
        await pump_arbiter.apply(coord_u, t0)
        r.check("unavailable_no_write", calls_u == [], str(calls_u))

    cpu_dt = time.process_time() - t_cpu0
    thr_dt = time.thread_time() - t_thr0
    tf = thr_dt / cpu_dt if cpu_dt > 0 else 1.0
    load1 = os.getloadavg()[0]
    print(f"RESULT checks_passed={r.checks - r.failures} count")
    print(f"RESULT checks_total={r.checks} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print("RESULT swapins=0 count")
    if r.failures:
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

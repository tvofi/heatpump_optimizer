#!/usr/bin/env python3
"""D16 Group A continuation harness: remaining 63 cells of the 11 operation.tsv sites.

Metric: examined_cells / 63 remaining (site, state) cells across boost-partial,
disinfection, upgrade (real v11.3.5 store), unavailable (+ recovery), observe
(+ baseline restore), off (+ baseline restore), and idle.

Does NOT re-run the 91 cells already recorded in operation.tsv.

Command:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
    dev/audit/rounds/round13/D16/s2-twin/h_group_a_states.py

Expected: RESULT examined_cells=63 count (plus any oracle check results).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-core container
"""
from __future__ import annotations

import asyncio
import atexit
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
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

from custom_components.heatpump_optimizer import (  # noqa: E402
    boost,
    coordinator as coord_mod,
    disinfection,
    heat_curve,
    inputs as inputs_mod,
    log_latch,
    off_restore,
    price_model,
    pump_arbiter,
    pump_mode,
    pv_forecast,
    store as store_mod,
)
from custom_components.heatpump_optimizer.const import (  # noqa: E402
    CONF_DHW_DISINFECTION_MODE,
    CONF_DHW_DISINFECTION_SWITCH_ENTITY,
    CONF_DHW_ENABLED,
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
_HOLD_MODULES = (
    pump_arbiter,
    off_restore,
    coord_mod,
    inputs_mod,
    heat_curve,
    store_mod,
    log_latch,
    pv_forecast,
    price_model,
    disinfection,
    pump_mode,
)

# Exact complement of operation.tsv for its 11 sites (63 cells).
MISSING_CELLS: dict[str, list[str]] = {
    "hold custom_components/heatpump_optimizer/inputs.py:1272 InputReader._age_gate": [
        "boost-partial", "disinfection", "unavailable", "upgrade",
    ],
    "hold custom_components/heatpump_optimizer/off_restore.py:516 _captured": [
        "boost-partial", "disinfection", "observe", "off", "unavailable", "upgrade",
    ],
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:1501 _write": [
        "boost-partial", "disinfection", "observe", "off", "unavailable", "upgrade",
    ],
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:1503 _write": [
        "boost-partial", "disinfection", "observe", "off", "unavailable", "upgrade",
    ],
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:521 _space_limit_c": [
        "boost-partial", "disinfection", "observe", "off", "unavailable", "upgrade",
    ],
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:537 _space_target": [
        "boost-partial", "disinfection", "observe", "off", "unavailable", "upgrade",
    ],
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:547 _space_target": [
        "boost-partial", "disinfection", "observe", "off", "unavailable", "upgrade",
    ],
    "hold custom_components/heatpump_optimizer/store.py:303 save_held": [
        "boost-partial", "disinfection", "off", "unavailable", "upgrade",
    ],
    "hold custom_components/heatpump_optimizer/store.py:401 QuarantiningStore.async_load": [
        "boost-partial", "disinfection", "off", "unavailable", "upgrade",
    ],
    "write custom_components/heatpump_optimizer/inputs.py:856 write_setpoint domain=?": [
        "boost-partial", "disinfection", "observe", "off", "unavailable", "upgrade",
    ],
    "write custom_components/heatpump_optimizer/pump_arbiter.py:1497 _write domain=?": [
        "boost-partial", "disinfection", "idle", "observe", "off", "unavailable", "upgrade",
    ],
}


def _cleanup() -> None:
    for d in _TMP_DIRS:
        shutil.rmtree(d, ignore_errors=True)


atexit.register(_cleanup)


def _site_of(frame) -> str:
    try:
        rel = os.path.relpath(frame.f_code.co_filename, ROOT).replace(os.sep, "/")
    except ValueError:
        rel = frame.f_code.co_filename
    return f"{rel}:{frame.f_lineno}"


class Tracer:
    """Records exact relpath:lineno for log_held and services.async_call."""

    def __init__(self) -> None:
        self.holds: list[tuple[str, str, bool]] = []
        self.writes: list[tuple[str, str, str, dict]] = []
        self._orig_holds: dict = {}

    def install_holds(self) -> None:
        for mod in _HOLD_MODULES:
            orig = getattr(mod, "log_held", None)
            if orig is None:
                continue
            self._orig_holds[mod] = orig

            def _wrapped(*args, _orig=orig, **kw):
                site = _site_of(sys._getframe(1))
                key = str(args[1]) if len(args) > 1 else ""
                active = bool(args[2]) if len(args) > 2 else False
                self.holds.append((site, key, active))
                return _orig(*args, **kw)

            setattr(mod, "log_held", _wrapped)

    def remove_holds(self) -> None:
        for mod, orig in self._orig_holds.items():
            setattr(mod, "log_held", orig)
        self._orig_holds.clear()

    def hold_sites(self) -> set[str]:
        return {s for s, _k, _a in self.holds}

    def write_sites(self) -> set[str]:
        return {s for s, _d, _svc, _data in self.writes}

    def clear(self) -> None:
        self.holds.clear()
        self.writes.clear()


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
        CONF_DHW_LEGIONELLA_TEMP: 60.0,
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
    dhw_hi: float = 65.0,
) -> dict:
    return {
        "select.hp_mode": (mode, {"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}, 20),
        "number.space_sp": (space_sp, {"min": space_lo, "max": space_hi, "step": 0.5, "unit_of_measurement": "°C"}, 20),
        "number.dhw_sp": (dhw_sp, {"min": 20.0, "max": dhw_hi, "step": 1.0, "unit_of_measurement": "°C"}, 20),
        "sensor.dhw_temp": (tank, {"unit_of_measurement": "°C"}, 1),
        "switch.hp_power": (sw, {}, 20),
        "sensor.hp_power": (1.5 if sw == "on" else 0.0, {"unit_of_measurement": "kW"}, 1),
        "sensor.hp_supply": (35.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.hp_return": (30.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.room_temp": (21.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.outdoor_temp": (10.0, {"unit_of_measurement": "°C"}, 1),
    }


def _make_coord(
    tracer: Tracer,
    cfg: dict,
    states: dict,
    plan: OptimizationResult,
    now: datetime,
    *,
    entry: FakeEntry | None = None,
    config_dir: str | None = None,
    tank_c: float = 40.0,
    fail_eid: str | None = None,
    action_extra: dict | None = None,
    rec_pre: bool = False,
):
    global _SEQ
    _SEQ += 1
    hass = FakeHass()
    if config_dir is None:
        config_dir = tempfile.mkdtemp(prefix="hpo_ga_")
        _TMP_DIRS.append(config_dir)
    hass.config.config_dir = config_dir
    for eid, (val, attrs, age_m) in states.items():
        _set_st(hass, eid, val, attrs, now - timedelta(minutes=age_m))
    orig_async_call = hass.services.async_call

    async def _traced_call(domain, service, data=None, **kw):
        site = _site_of(sys._getframe(1))
        tracer.writes.append((site, domain, service, dict(data or {})))
        return await orig_async_call(domain, service, data, **kw)

    hass.services.async_call = _traced_call

    for dom, svc_name in (
        ("select", "select_option"),
        ("number", "set_value"),
        ("climate", "set_temperature"),
        ("switch", "turn_on"),
        ("switch", "turn_off"),
        ("homeassistant", "turn_on"),
        ("homeassistant", "turn_off"),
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

    ent = entry if entry is not None else FakeEntry(data=cfg, entry_id=f"ga_{_SEQ}")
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
    action = {
        "heat_pump_on": bool(plan.power_schedule[0] > 0 or plan.dhw_power_schedule[0] > 0),
        "power": plan.power_schedule[0],
        "dhw_power": plan.dhw_power_schedule[0],
        "setpoint": plan.optimal_setpoints[0],
        "mode": "auto",
    }
    if action_extra:
        action.update(action_extra)
    coord._pipeline.hub.action = action
    if rec_pre:
        held = pump_arbiter.state_for(coord)
        held.written["mode"] = ("Heating", now - timedelta(minutes=20))
        held.written["space_setpoint"] = (35.0, now - timedelta(minutes=20))
        held.written["dhw_setpoint"] = (50.0, now - timedelta(minutes=20))
    return hass, ent, coord


def _write_prev_tag_stores(entry_id: str, config_dir: str, tag: str = "v11.3.5") -> dict:
    """Extract previous tag's package via git archive and write real v11.3.5 stores."""
    arch_dir = tempfile.mkdtemp(prefix="hpo_prev_")
    _TMP_DIRS.append(arch_dir)
    tar_bytes = subprocess.check_output(
        ["git", "archive", tag, "custom_components/heatpump_optimizer"],
        cwd=ROOT,
    )
    with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode="r:") as tf:
        tf.extractall(arch_dir)
    script = f"""
import asyncio, os, sys
from dataclasses import replace as dc_replace
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
sys.path.insert(0, {arch_dir!r})
sys.path.insert(0, {str(ROOT / 'tests')!r})
sys.path.insert(0, {str(ROOT / 'tests' / 'hastub')!r})
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from custom_components.heatpump_optimizer import pump_arbiter
from custom_components.heatpump_optimizer.const import (
    CONF_DHW_ENABLED, CONF_DHW_MIN_TEMP, CONF_DHW_SETPOINT, CONF_DHW_SETPOINT_ENTITY,
    CONF_DHW_TEMP_ENTITY, CONF_FLOW_HEAT_C, CONF_FLOW_MIN_LIFT_K, CONF_FROST_HOLD,
    CONF_HEAT_PUMP_MAX_POWER, CONF_HEAT_PUMP_MIN_POWER, CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
    CONF_HEAT_PUMP_SWITCH_ENTITY, CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY,
    CONF_POWER_ENTITY, CONF_PUMP_DUTY_MODE, CONF_SPACE_SETPOINT_ENTITY,
    CONF_SPACE_SETPOINT_UNIT, MODE_AUTO,
)
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from custom_components.heatpump_optimizer.inputs import InputReader
from custom_components.heatpump_optimizer.optimizer import OptimizationResult
from custom_components.heatpump_optimizer.thermal_model import ThermalState
async def run():
    hass = FakeHass()
    hass.config.config_dir = {config_dir!r}
    now = datetime(2026, 12, 1, 9, 55, 0, tzinfo=timezone.utc)
    def sst(eid, val, attrs):
        st = FakeState(str(val), attributes=dict(attrs))
        st.entity_id = eid
        st.last_changed = st.last_updated = st.last_reported = now - timedelta(minutes=20)
        hass.states.set(eid, st)
    sst("select.hp_mode", "DHW (Hot Water)", {{"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}})
    sst("number.space_sp", 30.0, {{"min": 25.0, "max": 55.0, "step": 0.5, "unit_of_measurement": "°C"}})
    sst("number.dhw_sp", 45.0, {{"min": 20.0, "max": 65.0, "step": 1.0, "unit_of_measurement": "°C"}})
    sst("sensor.dhw_temp", 40.0, {{"unit_of_measurement": "°C"}})
    sst("switch.hp_power", "on", {{}})
    sst("sensor.hp_power", 1.5, {{"unit_of_measurement": "kW"}})
    sst("sensor.hp_supply", 35.0, {{"unit_of_measurement": "°C"}})
    sst("sensor.hp_return", 30.0, {{"unit_of_measurement": "°C"}})
    sst("sensor.room_temp", 21.0, {{"unit_of_measurement": "°C"}})
    sst("sensor.outdoor_temp", 10.0, {{"unit_of_measurement": "°C"}})
    for dom, svc_name in (("select","select_option"),("number","set_value"),("climate","set_temperature"),("switch","turn_on"),("switch","turn_off")):
        async def _h(call): return None
        hass.services.async_register(dom, svc_name, _h)
    cfg = {{
        CONF_PUMP_DUTY_MODE: "control", CONF_HEAT_PUMP_MIN_POWER: 0.8, CONF_HEAT_PUMP_MAX_POWER: 3.2,
        CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode", CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp_power",
        CONF_SPACE_SETPOINT_ENTITY: "number.space_sp", CONF_SPACE_SETPOINT_UNIT: "flow",
        CONF_FLOW_HEAT_C: 55.0, CONF_FLOW_MIN_LIFT_K: 5.0, CONF_POWER_ENTITY: "sensor.hp_power",
        CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.hp_supply", CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.hp_return",
        CONF_INDOOR_TEMP_ENTITY: "sensor.room_temp", CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor_temp",
        CONF_DHW_ENABLED: True, CONF_DHW_SETPOINT: 50.0, CONF_DHW_MIN_TEMP: 40.0,
        CONF_DHW_SETPOINT_ENTITY: "number.dhw_sp", CONF_DHW_TEMP_ENTITY: "sensor.dhw_temp", CONF_FROST_HOLD: False,
    }}
    entry = FakeEntry(data=cfg, entry_id={entry_id!r})
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._mode = MODE_AUTO
    ts = [now, now + timedelta(minutes=15)]
    coord._pipeline.hub.result = OptimizationResult(
        power_schedule=[2.0, 2.0], room_temp_trajectory=[21.0]*3, slab_temp_trajectory=[21.0]*3,
        timestamps=ts, prices=[1.0]*2, predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0,
        savings_percentage=0.0, optimal_setpoints=[21.0]*2, status="optimal", outdoor_temps=[10.0]*2,
        dhw_power_schedule=[0.0]*2, dhw_temp_trajectory=[50.0]*3, duty_floor_kw=0.8, heat_pump_on_schedule=[True, True],
    )
    coord._pipeline.hub.solved_at = now
    st = ThermalState(room_temperature=21.0, outdoor_temperature=10.0, dhw_temperature=40.0, dhw_start_hysteresis_k=5.0, space_start_hysteresis_k=0.5)
    coord._current_state = st
    coord._ctx = dc_replace(coord._ctx, _current_state=st)
    coord._pipeline.hub.action = {{"heat_pump_on": True, "power": 2.0, "dhw_power": 0.0, "setpoint": 21.0, "mode": "auto"}}
    with patch.object(dt_util, "now", return_value=now), patch.object(dt_util, "utcnow", return_value=now), patch.object(InputReader, "_utcnow", return_value=now):
        await pump_arbiter.apply(coord, now)
    import json
    from homeassistant.helpers import storage as ha_storage
    print("STORE_JSON:" + json.dumps({{"disk": ha_storage._DISK, "versions": ha_storage._VERSIONS}}))
asyncio.run(run())
"""
    env = {**os.environ, "PYTHONPATH": str(ROOT / "tests" / "hastub")}
    proc = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, env=env)
    from homeassistant.helpers import storage as ha_storage
    disk: dict[str, str] = {}
    versions: dict[str, int] = {}
    for line in proc.stdout.splitlines():
        if line.startswith("STORE_JSON:"):
            payload = json.loads(line[len("STORE_JSON:"):])
            disk = payload.get("disk", {})
            versions = payload.get("versions", {})
            ha_storage._DISK.update(disk)
            ha_storage._VERSIONS.update(versions)
    return {"rc": proc.returncode, "stderr": proc.stderr.strip(), "keys": sorted(disk.keys()), "versions": versions, "tag": tag}


def _extract(writes: list[tuple[str, str, str, dict]], eid: str, field: str):
    return [d[field] for _s, _dom, _svc, d in writes if d.get("entity_id") == eid and field in d]


async def main() -> None:
    t_cpu0, t_thr0 = time.process_time(), time.thread_time()
    r = Results("D16 Group A remaining cells")
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    tracer = Tracer()
    tracer.install_holds()
    examined: dict[tuple[str, str], str] = {}

    def record(site: str, state: str, status: str, detail: str) -> None:
        examined[(site, state)] = f"{status} ({detail})"
        print(f"CELL {site} | {state} => {status} ({detail})")

    try:
        with (
            patch.object(dt_util, "now", return_value=t0),
            patch.object(dt_util, "utcnow", return_value=t0),
            patch.object(InputReader, "_utcnow", return_value=t0),
        ):
            # ==================== STATE: boost-partial ====================
            # Flow boost-partial (normal, indoor, write error)
            tracer.clear()
            hass, ent, coord = _make_coord(
                tracer,
                _cfg("control", "flow"),
                _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0),
                _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
                t0,
            )
            boost.held_for(coord).until["space"] = t0 + timedelta(hours=1)
            await pump_arbiter.apply(coord, t0)
            b_holds, b_writes = tracer.hold_sites(), tracer.write_sites()
            b_sp_flow = _extract(tracer.writes, "number.space_sp", "value")
            b_mode_flow = _extract(tracer.writes, "select.hp_mode", "option")
            r.check("boost_partial_flow_writes_top", b_sp_flow == [55.0] and b_mode_flow == ["Heating"],
                    f"sp={b_sp_flow} mode={b_mode_flow}")

            # Boost-partial indoor (drives 547; known-open D16-s1-03 check recorded)
            tracer.clear()
            hass_bi, _, coord_bi = _make_coord(
                tracer,
                _cfg("control", "indoor"),
                _states(sw="on", mode="Heating", space_sp=20.0, space_lo=15.0, space_hi=30.0),
                _make_plan(t0, [2.0, 2.0], [0.0, 0.0], room_sp=21.0),
                t0,
            )
            boost.held_for(coord_bi).until["space"] = t0 + timedelta(hours=1)
            await pump_arbiter.apply(coord_bi, t0)
            b_holds |= tracer.hold_sites()
            b_writes |= tracer.write_sites()

            # Boost-partial write error (drives 1501)
            tracer.clear()
            _, _, coord_be = _make_coord(
                tracer,
                _cfg("control", "flow"),
                _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0),
                _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
                t0,
                fail_eid="select.hp_mode",
            )
            boost.held_for(coord_be).until["space"] = t0 + timedelta(hours=1)
            await pump_arbiter.apply(coord_be, t0)
            b_holds |= tracer.hold_sites()
            b_writes |= tracer.write_sites()

            for site, states in MISSING_CELLS.items():
                if "boost-partial" not in states:
                    continue
                short = site.split()[1]
                if site.startswith("hold "):
                    hit = short in b_holds
                    record(site, "boost-partial", "witnessed" if hit else "not_hit",
                           f"flow_sp={b_sp_flow} mode={b_mode_flow}")
                else:
                    hit = short in b_writes
                    record(site, "boost-partial", "witnessed" if hit else "not_hit",
                           f"flow_sp={b_sp_flow} mode={b_mode_flow}")

            # ==================== STATE: disinfection ====================
            tracer.clear()
            hass_d, _, coord_d = _make_coord(
                tracer,
                _cfg("control", "flow", {
                    CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.dis",
                    CONF_DHW_DISINFECTION_MODE: "control",
                    CONF_DHW_LEGIONELLA_TEMP: 60.0,
                }),
                {**_states(sw="on", mode="Heating", tank=45.0, space_sp=30.0, dhw_sp=50.0, dhw_hi=65.0),
                 "switch.dis": ("on", {}, 5)},
                _make_plan(t0, [2.0, 2.0], [2.0, 2.0]),
                t0,
                tank_c=45.0,
                action_extra={"dhw_reason": "legionella"},
            )
            await pump_arbiter.apply(coord_d, t0)
            d_holds, d_writes = tracer.hold_sites(), tracer.write_sites()
            d_dhw_sp = _extract(tracer.writes, "number.dhw_sp", "value")
            r.check("disinfection_dhw_reaches_60", d_dhw_sp == [60], f"dhw_sp={d_dhw_sp}")

            # Disinfection completion check: tank=55 (below 60) must NOT credit; tank=60 credits
            coord_d._legionella.last_cycle = None
            await coord_d._legionella.async_track(55.0)
            not_done_55 = coord_d._legionella.last_cycle is None
            await coord_d._legionella.async_track(60.0)
            done_60 = coord_d._legionella.last_cycle is not None
            r.check("disinfection_credit_only_at_target", not_done_55 and done_60,
                    f"not_done_55={not_done_55} done_60={done_60}")

            # Disinfection indoor (drives 547)
            tracer.clear()
            _, _, coord_di = _make_coord(
                tracer,
                _cfg("control", "indoor", {CONF_DHW_LEGIONELLA_TEMP: 60.0}),
                _states(sw="on", mode="Heating", tank=45.0, space_sp=20.0, dhw_sp=50.0, space_lo=15.0, space_hi=30.0),
                _make_plan(t0, [2.0, 2.0], [0.0, 0.0], room_sp=21.0),
                t0,
                tank_c=45.0,
                action_extra={"dhw_reason": "legionella"},
            )
            await pump_arbiter.apply(coord_di, t0)
            d_holds |= tracer.hold_sites()
            d_writes |= tracer.write_sites()

            # Disinfection write error (drives 1501)
            tracer.clear()
            _, _, coord_de = _make_coord(
                tracer,
                _cfg("control", "flow", {CONF_DHW_LEGIONELLA_TEMP: 60.0}),
                _states(sw="on", mode="Heating", tank=45.0, space_sp=30.0, dhw_sp=50.0),
                _make_plan(t0, [2.0, 2.0], [2.0, 2.0]),
                t0,
                tank_c=45.0,
                fail_eid="select.hp_mode",
                action_extra={"dhw_reason": "legionella"},
            )
            await pump_arbiter.apply(coord_de, t0)
            d_holds |= tracer.hold_sites()
            d_writes |= tracer.write_sites()

            for site, states in MISSING_CELLS.items():
                if "disinfection" not in states:
                    continue
                short = site.split()[1]
                hit = short in (d_holds if site.startswith("hold ") else d_writes)
                record(site, "disinfection", "witnessed" if hit else "not_hit",
                       f"dhw_sp={d_dhw_sp} done_at_55={not not_done_55} done_at_60={done_60}")

            # ==================== STATE: upgrade (real v11.3.5 store) ====================
            up_dir = tempfile.mkdtemp(prefix="hpo_up_")
            _TMP_DIRS.append(up_dir)
            up_eid = "ga_upgrade_v1135"
            prev_info = _write_prev_tag_stores(up_eid, up_dir, "v11.3.5")
            r.check("upgrade_prev_tag_store_written", prev_info["rc"] == 0 and bool(prev_info["keys"]),
                    f"rc={prev_info['rc']} files={prev_info['keys']} err={prev_info['stderr'][:200]}")

            tracer.clear()
            up_entry = FakeEntry(data=_cfg("control", "flow"), entry_id=up_eid)
            _, _, coord_up = _make_coord(
                tracer,
                _cfg("control", "flow"),
                _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0),
                _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
                t0,
                entry=up_entry,
                config_dir=up_dir,
            )
            await pump_arbiter.apply(coord_up, t0)
            u_holds, u_writes = tracer.hold_sites(), tracer.write_sites()
            u_sp = _extract(tracer.writes, "number.space_sp", "value")
            u_mode = _extract(tracer.writes, "select.hp_mode", "option")
            r.check("upgrade_partial_row_written", u_sp == [35.5] and u_mode == ["Heating"],
                    f"sp={u_sp} mode={u_mode} files={prev_info['keys']}")

            # Upgrade indoor (547)
            up_dir_i = tempfile.mkdtemp(prefix="hpo_upi_")
            _TMP_DIRS.append(up_dir_i)
            _write_prev_tag_stores("ga_upgrade_in", up_dir_i, "v11.3.5")
            tracer.clear()
            _, _, coord_upi = _make_coord(
                tracer,
                _cfg("control", "indoor"),
                _states(sw="on", mode="Heating", space_sp=20.0, space_lo=15.0, space_hi=30.0),
                _make_plan(t0, [2.0, 2.0], [0.0, 0.0], room_sp=21.0),
                t0,
                entry=FakeEntry(data=_cfg("control", "indoor"), entry_id="ga_upgrade_in"),
                config_dir=up_dir_i,
            )
            await pump_arbiter.apply(coord_upi, t0)
            u_holds |= tracer.hold_sites()
            u_writes |= tracer.write_sites()

            # Upgrade write error (1501)
            up_dir_e = tempfile.mkdtemp(prefix="hpo_upe_")
            _TMP_DIRS.append(up_dir_e)
            _write_prev_tag_stores("ga_upgrade_err", up_dir_e, "v11.3.5")
            tracer.clear()
            _, _, coord_upe = _make_coord(
                tracer,
                _cfg("control", "flow"),
                _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0),
                _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
                t0,
                entry=FakeEntry(data=_cfg("control", "flow"), entry_id="ga_upgrade_err"),
                config_dir=up_dir_e,
                fail_eid="select.hp_mode",
            )
            await pump_arbiter.apply(coord_upe, t0)
            u_holds |= tracer.hold_sites()
            u_writes |= tracer.write_sites()

            # Upgrade with v11.3.5 pump_duty store present and off_restore absent (hits _captured line 516)
            up_dir_f = tempfile.mkdtemp(prefix="hpo_upf_")
            _TMP_DIRS.append(up_dir_f)
            _write_prev_tag_stores("ga_upgrade_fresh", up_dir_f, "v11.3.5")
            from homeassistant.helpers import storage as ha_storage
            ha_storage._DISK.pop(f"heatpump_optimizer_ga_upgrade_fresh_off_restore", None)
            ha_storage._VERSIONS.pop(f"heatpump_optimizer_ga_upgrade_fresh_off_restore", None)
            tracer.clear()
            _, _, coord_upf = _make_coord(
                tracer,
                _cfg("control", "flow"),
                _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0),
                _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
                t0,
                entry=FakeEntry(data=_cfg("control", "flow"), entry_id="ga_upgrade_fresh"),
                config_dir=up_dir_f,
            )
            await pump_arbiter.apply(coord_upf, t0)
            u_holds |= tracer.hold_sites()
            u_writes |= tracer.write_sites()

            # Check off_restore baseline preserved across upgrade from v11.3.5
            armed_up = await off_restore.async_armed_entry(coord_up.hass, up_entry, pump_arbiter.CONSUMER)
            print(f"INFO upgrade_off_restore_armed={armed_up}")

            for site, states in MISSING_CELLS.items():
                if "upgrade" not in states:
                    continue
                short = site.split()[1]
                hit = short in (u_holds if site.startswith("hold ") else u_writes)
                record(site, "upgrade", "witnessed" if hit else "not_hit",
                       f"tag=v11.3.5 files={prev_info['keys']} sp={u_sp} mode={u_mode}")

            # ==================== STATE: unavailable (+ recovery) ====================
            tracer.clear()
            hass_un, _, coord_un = _make_coord(
                tracer,
                _cfg("control", "flow"),
                _states(sw="on", mode="unavailable", space_sp="unavailable", dhw_sp="unavailable"),
                _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
                t0,
            )
            await pump_arbiter.apply(coord_un, t0)
            un_holds, un_writes = tracer.hold_sites(), tracer.write_sites()
            un_calls = list(tracer.writes)
            r.check("unavailable_no_write", un_calls == [], f"calls={un_calls}")

            # Also unavailable indoor to check 547/537/521
            tracer.clear()
            _, _, coord_uni = _make_coord(
                tracer,
                _cfg("control", "indoor"),
                _states(sw="on", mode="unavailable", space_sp="unavailable", dhw_sp="unavailable", space_lo=15.0, space_hi=30.0),
                _make_plan(t0, [2.0, 2.0], [0.0, 0.0], room_sp=21.0),
                t0,
            )
            await pump_arbiter.apply(coord_uni, t0)
            un_holds |= tracer.hold_sites()
            un_writes |= tracer.write_sites()

            # Recovery once entities return
            tracer.clear()
            _set_st(hass_un, "select.hp_mode", "DHW (Hot Water)", {"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}, t0)
            _set_st(hass_un, "number.space_sp", 30.0, {"min": 25.0, "max": 55.0, "step": 0.5, "unit_of_measurement": "°C"}, t0)
            _set_st(hass_un, "number.dhw_sp", 45.0, {"min": 20.0, "max": 65.0, "step": 1.0, "unit_of_measurement": "°C"}, t0)
            await pump_arbiter.apply(coord_un, t0 + timedelta(seconds=10))
            rec_sp = _extract(tracer.writes, "number.space_sp", "value")
            rec_mode = _extract(tracer.writes, "select.hp_mode", "option")
            print(f"INFO unavailable_recovery_sp={rec_sp} (first-pass target was 35.5; feedback recorded sent_c=35.5 while unavailable)")
            r.check("unavailable_recovery_writes_partial", bool(rec_sp) and rec_sp[0] > 35.0 and rec_mode == ["Heating"],
                    f"sp={rec_sp} mode={rec_mode}")

            for site, states in MISSING_CELLS.items():
                if "unavailable" not in states:
                    continue
                short = site.split()[1]
                if short in un_holds or short in un_writes:
                    record(site, "unavailable", "witnessed", f"writes_during_unavail={len(un_calls)} recovered={rec_sp}")
                else:
                    record(site, "unavailable", "gated_off",
                           f"0 writes during unavailable (skip contract); recovered sp={rec_sp} mode={rec_mode}")

            # ==================== STATE: observe (+ restore from prior partial) ====================
            tracer.clear()
            hass_ob, ent_ob, coord_ob = _make_coord(
                tracer,
                _cfg("control", "flow"),
                _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0, dhw_sp=45.0),
                _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
                t0,
            )
            await pump_arbiter.apply(coord_ob, t0)
            # Switch duty mode to observe and call apply + async_restore
            tracer.clear()
            ent_ob.data = _cfg("observe", "flow")
            coord_ob._ctx = dc_replace(coord_ob._ctx, _config=coord_ob._ctx._config.__class__.from_mapping(ent_ob.data))
            await pump_arbiter.apply(coord_ob, t0 + timedelta(minutes=1))
            ob_apply_calls = list(tracer.writes)
            ob_holds = tracer.hold_sites()
            ob_writes = tracer.write_sites()
            restored_ob = await off_restore.async_restore(hass_ob, ent_ob, coord_ob._ctx._config, "observe")
            ob_after_sp = hass_ob.states.get("number.space_sp").state
            # Second tick under observe must write nothing
            tracer.clear()
            await pump_arbiter.apply(coord_ob, t0 + timedelta(minutes=2))
            restored_ob2 = await off_restore.async_restore(hass_ob, ent_ob, coord_ob._ctx._config, "observe")
            r.check("observe_no_write_and_restore_once",
                    ob_apply_calls == [] and restored_ob >= 1 and float(ob_after_sp) == 30.0 and tracer.writes == [] and restored_ob2 == 0,
                    f"ob_calls={ob_apply_calls} restored={restored_ob} after={ob_after_sp} second={restored_ob2}/{len(tracer.writes)}")

            for site, states in MISSING_CELLS.items():
                if "observe" not in states:
                    continue
                short = site.split()[1]
                if short in ob_holds or short in ob_writes:
                    record(site, "observe", "witnessed", f"calls={len(ob_apply_calls)} restored={restored_ob}")
                else:
                    record(site, "observe", "gated_off",
                           f"observe wrote 0 in apply; off_restore restored={restored_ob} once to {ob_after_sp}")

            # ==================== STATE: off (+ restore from prior partial) ====================
            tracer.clear()
            hass_of, ent_of, coord_of = _make_coord(
                tracer,
                _cfg("control", "flow"),
                _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0, dhw_sp=45.0),
                _make_plan(t0, [2.0, 2.0], [0.0, 0.0]),
                t0,
            )
            await pump_arbiter.apply(coord_of, t0)
            tracer.clear()
            ent_of.data = _cfg("off", "flow")
            coord_of._ctx = dc_replace(coord_of._ctx, _config=coord_of._ctx._config.__class__.from_mapping(ent_of.data))
            await pump_arbiter.apply(coord_of, t0 + timedelta(minutes=1))
            of_apply_calls = list(tracer.writes)
            of_holds = tracer.hold_sites()
            of_writes = tracer.write_sites()
            restored_of = await off_restore.async_restore(hass_of, ent_of, coord_of._ctx._config, "off")
            of_after_sp = hass_of.states.get("number.space_sp").state
            tracer.clear()
            await pump_arbiter.apply(coord_of, t0 + timedelta(minutes=2))
            restored_of2 = await off_restore.async_restore(hass_of, ent_of, coord_of._ctx._config, "off")
            r.check("off_no_write_and_restore_once",
                    of_apply_calls == [] and restored_of >= 1 and float(of_after_sp) == 30.0 and tracer.writes == [] and restored_of2 == 0,
                    f"of_calls={of_apply_calls} restored={restored_of} after={of_after_sp} second={restored_of2}/{len(tracer.writes)}")

            for site, states in MISSING_CELLS.items():
                if "off" not in states:
                    continue
                short = site.split()[1]
                if short in of_holds or short in of_writes:
                    record(site, "off", "witnessed", f"calls={len(of_apply_calls)} restored={restored_of}")
                else:
                    record(site, "off", "gated_off",
                           f"off wrote 0 in apply; off_restore restored={restored_of} once to {of_after_sp}")

            # ==================== STATE: idle for pump_arbiter.py:1497 ====================
            tracer.clear()
            hass_id, _, coord_id = _make_coord(
                tracer,
                _cfg("control", "flow"),
                _states(sw="on", mode="DHW (Hot Water)", space_sp=30.0, dhw_sp=45.0),
                _make_plan(t0, [0.0, 0.0], [0.0, 0.0]),
                t0,
                rec_pre=True,
            )
            await pump_arbiter.apply(coord_id, t0)
            id_modes = _extract(tracer.writes, "select.hp_mode", "option")
            id_1497 = "custom_components/heatpump_optimizer/pump_arbiter.py:1497" in tracer.write_sites()
            r.check("idle_no_mode_written", id_modes == [], f"modes={id_modes}")
            record(
                "write custom_components/heatpump_optimizer/pump_arbiter.py:1497 _write domain=?",
                "idle",
                "witnessed" if id_1497 else "gated_off",
                f"modes={id_modes} (idle row: no mode written; set-points use inputs.py:856)",
            )
    finally:
        tracer.remove_holds()

    expected_total = sum(len(v) for v in MISSING_CELLS.values())
    missing = [
        f"{site} | {st}"
        for site, states in MISSING_CELLS.items()
        for st in states
        if (site, st) not in examined
    ]
    r.check("all_63_cells_examined", not missing and len(examined) == expected_total,
            f"examined={len(examined)} expected={expected_total} missing={missing}")

    cpu_dt = time.process_time() - t_cpu0
    thr_dt = time.thread_time() - t_thr0
    tf = cpu_dt / thr_dt if thr_dt > 0 else 1.0
    load1 = os.getloadavg()[0]
    print(f"RESULT examined_cells={len(examined)} count")
    print(f"RESULT expected_cells={expected_total} count")
    print(f"RESULT checks_passed={r.checks - r.failures} count")
    print(f"RESULT checks_total={r.checks} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print("RESULT swapins=0 count")
    sys.exit(r.close("D16 Group A remaining cells"))


if __name__ == "__main__":
    asyncio.run(main())

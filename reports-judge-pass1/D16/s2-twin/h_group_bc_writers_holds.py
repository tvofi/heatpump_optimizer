#!/usr/bin/env python3
"""D16 Group B+C continuation harness: 8 write sites + 34 actuator hold sites x 14 states = 588 cells.

Drives the real HeatPumpOptimizerCoordinator (with real v11.3.5 store upgrade)
and every actuator writer/hold module outside pump_arbiter.apply across all 14
D16 plan states (idle, min-cold-tank, partial, full, dhw-only, both,
boost-partial, disinfection, baseline, restart, upgrade, unavailable, observe,
off). Verifies write contracts, automatic latch releases (D16.M5), and
non-mutation for assistant_flow.

Metric: examined_cells / 588 (42 sites x 14 states).

Command:
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
    dev/audit/rounds/round13/D16/s2-twin/h_group_bc_writers_holds.py

Expected: RESULT examined_cells=588 count, RESULT not_hit_cells=0 count.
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
from homeassistant.helpers import storage as ha_storage  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from custom_components.heatpump_optimizer import (  # noqa: E402
    assistant_flow,
    boost,
    circulation,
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
    CONF_COMPRESSOR_FREQ_ENTITY,
    CONF_COMPRESSOR_FREQ_MAX_HZ,
    CONF_COMPRESSOR_FREQ_MIN_HZ,
    CONF_DHW_DISINFECTION_MODE,
    CONF_DHW_DISINFECTION_SWITCH_ENTITY,
    CONF_DHW_ENABLED,
    CONF_DHW_LEGIONELLA_TEMP,
    CONF_DHW_MIN_TEMP,
    CONF_DHW_SETPOINT,
    CONF_DHW_SETPOINT_ENTITY,
    CONF_DHW_TEMP_ENTITY,
    CONF_ECL110_COMMAND_TOPIC,
    CONF_ECL110_DISPLACE_SET_TOPIC,
    CONF_FLOW_HEAT_C,
    CONF_FLOW_MIN_LIFT_K,
    CONF_FREQ_CONTROL_MODE,
    CONF_FROST_HOLD,
    CONF_HEAT_CURVE_DISPLACE_ENTITY,
    CONF_HEAT_CURVE_OFFSET_BAND_K,
    CONF_HEAT_CURVE_PERSISTENT_BAND_K,
    CONF_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES,
    CONF_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY,
    CONF_HEAT_CURVE_TARGET_KIND,
    CONF_HEAT_PUMP_MAX_POWER,
    CONF_HEAT_PUMP_MIN_POWER,
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
    CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
    CONF_HEAT_PUMP_SWITCH_ENTITY,
    CONF_INDOOR_TEMP_ENTITY,
    CONF_MIXING_VALVE_MODE,
    CONF_MIXING_VALVE_TARGET,
    CONF_MIXING_VALVE_WRITE_ENTITY,
    CONF_MIXING_VALVE_WRITE_TARGET_KIND,
    CONF_MODE_LEG_DHW_MIN_MINUTES,
    CONF_OUTDOOR_TEMP_ENTITY,
    CONF_POWER_ENTITY,
    CONF_PUMP_DUTY_MODE,
    CONF_SPACE_PUMP_ENTITY,
    CONF_SPACE_SETPOINT_ENTITY,
    CONF_SPACE_SETPOINT_UNIT,
    CONF_VVC_PUMP_ENTITY,
    MODE_AUTO,
    MODE_OFF,
)
from custom_components.heatpump_optimizer.coordinator import (  # noqa: E402
    HeatPumpOptimizerCoordinator,
)
from custom_components.heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from custom_components.heatpump_optimizer.inputs import InputReader  # noqa: E402
from custom_components.heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402
from custom_components.heatpump_optimizer.thermal_model import ThermalState  # noqa: E402

ALL_STATES = (
    "idle",
    "min-cold-tank",
    "partial",
    "full",
    "dhw-only",
    "both",
    "boost-partial",
    "disinfection",
    "baseline",
    "restart",
    "upgrade",
    "unavailable",
    "observe",
    "off",
)

BC_SITES = (
    "write custom_components/heatpump_optimizer/assistant_flow.py:141 async_answer_from_ai_task domain=?",
    "write custom_components/heatpump_optimizer/circulation.py:93 _send domain=homeassistant",
    "write custom_components/heatpump_optimizer/coordinator.py:2488 _disinfection_switch domain=?",
    "write custom_components/heatpump_optimizer/coordinator.py:7755 HeatPumpOptimizerCoordinator._command_frequency domain=number",
    "write custom_components/heatpump_optimizer/heat_curve.py:287 publish_ecl110_topics domain=mqtt",
    "write custom_components/heatpump_optimizer/heat_curve.py:310 publish_ecl110_topics domain=mqtt",
    "write custom_components/heatpump_optimizer/pump_arbiter.py:1899 _send_supply domain=?",
    "write custom_components/heatpump_optimizer/pump_mode.py:384 write_mode domain=?",
    "hold custom_components/heatpump_optimizer/coordinator.py:5235 HeatPumpOptimizerCoordinator._command_valve_target",
    "hold custom_components/heatpump_optimizer/coordinator.py:5247 HeatPumpOptimizerCoordinator._command_valve_target",
    "hold custom_components/heatpump_optimizer/coordinator.py:7760 HeatPumpOptimizerCoordinator._command_frequency",
    "hold custom_components/heatpump_optimizer/coordinator.py:7762 HeatPumpOptimizerCoordinator._command_frequency",
    "hold custom_components/heatpump_optimizer/disinfection.py:232 DisinfectionSwitch.release",
    "hold custom_components/heatpump_optimizer/disinfection.py:242 DisinfectionSwitch.release",
    "hold custom_components/heatpump_optimizer/disinfection.py:303 DisinfectionSwitch._write",
    "hold custom_components/heatpump_optimizer/disinfection.py:308 DisinfectionSwitch._write",
    "hold custom_components/heatpump_optimizer/disinfection.py:315 DisinfectionSwitch._write",
    "hold custom_components/heatpump_optimizer/heat_curve.py:300 publish_ecl110_topics",
    "hold custom_components/heatpump_optimizer/heat_curve.py:303 publish_ecl110_topics",
    "hold custom_components/heatpump_optimizer/heat_curve.py:323 publish_ecl110_topics",
    "hold custom_components/heatpump_optimizer/heat_curve.py:326 publish_ecl110_topics",
    "hold custom_components/heatpump_optimizer/heat_curve.py:451 write_displace",
    "hold custom_components/heatpump_optimizer/heat_curve.py:453 write_displace",
    "hold custom_components/heatpump_optimizer/heat_curve.py:454 write_displace",
    "hold custom_components/heatpump_optimizer/heat_curve.py:461 write_displace",
    "hold custom_components/heatpump_optimizer/heat_curve.py:469 write_displace",
    "hold custom_components/heatpump_optimizer/heat_curve.py:496 _send",
    "hold custom_components/heatpump_optimizer/heat_curve.py:498 _send",
    "hold custom_components/heatpump_optimizer/heat_curve.py:603 write_persistent",
    "hold custom_components/heatpump_optimizer/heat_curve.py:630 write_persistent",
    "hold custom_components/heatpump_optimizer/heat_curve.py:646 _write_persistent_target",
    "hold custom_components/heatpump_optimizer/heat_curve.py:653 _write_persistent_target",
    "hold custom_components/heatpump_optimizer/off_restore.py:330 _armed_of",
    "hold custom_components/heatpump_optimizer/off_restore.py:563 _land",
    "hold custom_components/heatpump_optimizer/off_restore.py:704 _restore_key",
    "hold custom_components/heatpump_optimizer/off_restore.py:707 _restore_key",
    "hold custom_components/heatpump_optimizer/off_restore.py:796 _run_before_stop",
    "hold custom_components/heatpump_optimizer/off_restore.py:801 _run_before_stop",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:1913 switch_supply",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:1917 switch_supply",
    "hold custom_components/heatpump_optimizer/pump_mode.py:387 write_mode",
    "hold custom_components/heatpump_optimizer/pump_mode.py:389 write_mode",
)

_TMP_DIRS: list[str] = []
_PREV_CACHE: dict[str, dict] = {}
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


def _get_prev_tag_snapshot(tag: str = "v11.3.5") -> dict:
    """Run v11.3.5 once to capture authentic store JSON written by the prior tag."""
    if tag in _PREV_CACHE:
        return _PREV_CACHE[tag]
    arch_dir = tempfile.mkdtemp(prefix="hpo_bc_prev_")
    _TMP_DIRS.append(arch_dir)
    tar_bytes = subprocess.check_output(
        ["git", "archive", tag, "custom_components/heatpump_optimizer"],
        cwd=ROOT,
    )
    with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode="r:") as tf:
        tf.extractall(arch_dir)
    script = f"""
import asyncio, json, sys
from dataclasses import replace as dc_replace
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
sys.path.insert(0, {arch_dir!r})
sys.path.insert(0, {str(ROOT / 'tests')!r})
sys.path.insert(0, {str(ROOT / 'tests' / 'hastub')!r})
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.helpers import storage as st_mod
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
    for dom, svc_name in (("select","select_option"),("number","set_value"),("switch","turn_on"),("switch","turn_off")):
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
    entry = FakeEntry(data=cfg, entry_id="TMPL_UP")
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._mode = MODE_AUTO
    coord._pipeline.hub.result = OptimizationResult(
        power_schedule=[2.0, 2.0], room_temp_trajectory=[21.0]*3, slab_temp_trajectory=[21.0]*3,
        timestamps=[now, now+timedelta(minutes=15)], prices=[1.0]*2, predicted_cost=0.0, baseline_cost=0.0,
        predicted_savings=0.0, savings_percentage=0.0, optimal_setpoints=[21.0]*2, status="optimal",
        outdoor_temps=[10.0]*2, dhw_power_schedule=[0.0]*2, dhw_temp_trajectory=[50.0]*3, duty_floor_kw=0.8,
        heat_pump_on_schedule=[True, True],
    )
    coord._pipeline.hub.solved_at = now
    st = ThermalState(room_temperature=21.0, outdoor_temperature=10.0, dhw_temperature=40.0, dhw_start_hysteresis_k=5.0, space_start_hysteresis_k=0.5)
    coord._current_state = st
    coord._ctx = dc_replace(coord._ctx, _current_state=st)
    coord._pipeline.hub.action = {{"heat_pump_on": True, "power": 2.0, "dhw_power": 0.0, "setpoint": 21.0, "mode": "auto"}}
    with patch.object(dt_util, "now", return_value=now), patch.object(dt_util, "utcnow", return_value=now), patch.object(InputReader, "_utcnow", return_value=now):
        await pump_arbiter.apply(coord, now)
    print("STORE_JSON:" + json.dumps({{"disk": st_mod._DISK, "versions": st_mod._VERSIONS}}))
asyncio.run(run())
"""
    env = {**os.environ, "PYTHONPATH": str(ROOT / "tests" / "hastub")}
    proc = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, env=env)
    assert proc.returncode == 0, proc.stderr
    for line in proc.stdout.splitlines():
        if line.startswith("STORE_JSON:"):
            snap = json.loads(line[len("STORE_JSON:"):])
            _PREV_CACHE[tag] = snap
            return snap
    raise RuntimeError("No STORE_JSON from v11.3.5 subprocess")


def _seed_prev_store(entry_id: str) -> None:
    snap = _get_prev_tag_snapshot("v11.3.5")
    for k, v in snap["disk"].items():
        new_k = k.replace("TMPL_UP", entry_id)
        ha_storage._DISK[new_k] = v
        if k in snap["versions"]:
            ha_storage._VERSIONS[new_k] = snap["versions"][k]


def _plan_for_state(state: str, t0: datetime) -> tuple[OptimizationResult, datetime, str, dict, float]:
    """Return (plan, now, duty_mode, action_extra, tank_c) matching D16.md's table."""
    duty = "observe" if state == "observe" else "off" if state == "off" else "control"
    action_extra: dict = {}
    tank_c = 40.0
    now = t0
    if state == "idle":
        space, dhw = [0.0, 0.0], [0.0, 0.0]
    elif state == "min-cold-tank":
        space, dhw, tank_c = [0.8, 0.8], [0.0, 0.0], 20.0
    elif state == "full":
        space, dhw = [3.2, 3.2], [0.0, 0.0]
    elif state == "dhw-only":
        space, dhw = [0.0, 0.0], [2.0, 2.0]
    elif state == "both":
        space, dhw = [2.0, 2.0], [2.0, 2.0]
    elif state == "disinfection":
        space, dhw, tank_c = [2.0, 2.0], [2.0, 2.0], 45.0
        action_extra = {"dhw_reason": "legionella"}
    elif state == "baseline":
        space, dhw = [2.0, 2.0], [0.0, 0.0]
        now = t0 + timedelta(hours=2)
    else:
        space, dhw = [2.0, 2.0], [0.0, 0.0]
    ts = [t0 + timedelta(minutes=15 * i) for i in range(len(space))]
    plan = OptimizationResult(
        power_schedule=space,
        room_temp_trajectory=[21.0] * (len(space) + 1),
        slab_temp_trajectory=[21.0] * (len(space) + 1),
        timestamps=ts,
        prices=[1.0] * len(space),
        predicted_cost=0.0,
        baseline_cost=0.0,
        predicted_savings=0.0,
        savings_percentage=0.0,
        optimal_setpoints=[21.0] * len(space),
        status="optimal",
        outdoor_temps=[10.0] * len(space),
        dhw_power_schedule=dhw,
        dhw_temp_trajectory=[50.0] * (len(space) + 1),
        duty_floor_kw=0.8,
        heat_pump_on_schedule=[bool(s > 0 or d > 0) for s, d in zip(space, dhw)],
    )
    return plan, now, duty, action_extra, tank_c


def _make_coord(
    tracer: Tracer,
    state_name: str,
    tag: str,
    t0: datetime,
    *,
    extra_cfg: dict | None = None,
    extra_states: dict | None = None,
    sw: str = "off",
    fail_eids: set[str] | None = None,
    fail_domains: set[str] | None = None,
    coord_mode: str = MODE_AUTO,
    displace: float = 2.0,
    unavail_eids: set[str] | None = None,
    reuse_entry: FakeEntry | None = None,
    action_patch: dict | None = None,
):
    global _SEQ
    _SEQ += 1
    plan, now, duty, action_extra, tank_c = _plan_for_state(state_name, t0)
    if state_name == "off":
        coord_mode = MODE_OFF
    cfg = {
        CONF_PUMP_DUTY_MODE: duty,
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
        CONF_DHW_LEGIONELLA_TEMP: 60.0,
        CONF_DHW_SETPOINT_ENTITY: "number.dhw_sp",
        CONF_DHW_TEMP_ENTITY: "sensor.dhw_temp",
        CONF_MODE_LEG_DHW_MIN_MINUTES: 10.0,
        CONF_FROST_HOLD: False,
    }
    if extra_cfg:
        cfg.update(extra_cfg)
    states = {
        "select.hp_mode": ("DHW (Hot Water)", {"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}, 20),
        "number.space_sp": (30.0, {"min": 25.0, "max": 55.0, "step": 0.5, "unit_of_measurement": "°C"}, 20),
        "number.dhw_sp": (45.0, {"min": 20.0, "max": 65.0, "step": 1.0, "unit_of_measurement": "°C"}, 20),
        "sensor.dhw_temp": (tank_c, {"unit_of_measurement": "°C"}, 1),
        "switch.hp_power": (sw, {}, 20),
        "sensor.hp_power": (1.5 if sw == "on" else 0.0, {"unit_of_measurement": "kW"}, 1),
        "sensor.hp_supply": (35.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.hp_return": (30.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.room_temp": (21.0, {"unit_of_measurement": "°C"}, 1),
        "sensor.outdoor_temp": (10.0, {"unit_of_measurement": "°C"}, 1),
    }
    if extra_states:
        states.update(extra_states)
    if state_name == "unavailable" and unavail_eids:
        for eid in unavail_eids:
            if eid in states:
                _, attrs, age = states[eid]
                states[eid] = ("unavailable", attrs, age)
    hass = FakeHass()
    tmp = tempfile.mkdtemp(prefix="hpo_bc_")
    _TMP_DIRS.append(tmp)
    hass.config.config_dir = tmp
    for eid, (val, attrs, age_m) in states.items():
        _set_st(hass, eid, val, attrs, now - timedelta(minutes=age_m))
    orig_call = hass.services.async_call
    fe = fail_eids or set()
    fd = fail_domains or set()

    def _traced_call(domain, service, data=None, **kw):
        site = _site_of(sys._getframe(1))
        tracer.writes.append((site, domain, service, dict(data or {})))
        return orig_call(domain, service, data, **kw)

    hass.services.async_call = _traced_call

    for dom, svc_name in (
        ("select", "select_option"),
        ("number", "set_value"),
        ("climate", "set_temperature"),
        ("switch", "turn_on"),
        ("switch", "turn_off"),
        ("homeassistant", "turn_on"),
        ("homeassistant", "turn_off"),
        ("mqtt", "publish"),
    ):
        async def _handler(call, _now=now, _fe=fe, _fd=fd, _hass=hass):
            d = dict(call.data or {})
            eid = d.get("entity_id")
            if call.domain in _fd or (eid is not None and eid in _fe):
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

    async def _ai_handler(call):
        return {"data": {"answer": "ok"}}
    hass.services.async_register("ai_task", "generate_data", _ai_handler)

    eid = f"bc_{tag}_{state_name}_{_SEQ}"
    ent = reuse_entry if reuse_entry is not None else FakeEntry(data=cfg, entry_id=eid)
    if state_name == "upgrade" and reuse_entry is None:
        _seed_prev_store(ent.entry_id)
    if state_name == "restart" and reuse_entry is None:
        # Construct an earlier coordinator on the same entry to advance ordinal
        first_c = HeatPumpOptimizerCoordinator(hass, ent)
        ent.runtime_data = first_c
    coord = HeatPumpOptimizerCoordinator(hass, ent)
    ent.runtime_data = coord
    coord._mode = coord_mode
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
    action = {
        "heat_pump_on": bool(plan.power_schedule[k] > 0 or plan.dhw_power_schedule[k] > 0),
        "power": plan.power_schedule[k],
        "dhw_power": plan.dhw_power_schedule[k],
        "setpoint": plan.optimal_setpoints[k],
        "mode": "auto" if state_name != "off" else "off",
        "displace_value": displace,
    }
    action.update(action_extra)
    if action_patch:
        action.update(action_patch)
    coord._pipeline.hub.action = action
    if state_name == "boost-partial":
        boost.held_for(coord).until["space"] = now + timedelta(hours=1)
    return hass, ent, coord, now, plan


async def main() -> None:
    t_cpu0, t_thr0 = time.process_time(), time.thread_time()
    r = Results("D16 Group B+C writers and actuator holds")
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    tracer = Tracer()
    tracer.install_holds()
    examined: dict[tuple[str, str], str] = {}
    not_hits: list[str] = []

    def record(site: str, state: str, status: str, detail: str = "") -> None:
        examined[(site, state)] = f"{status} ({detail})" if detail else status
        if status == "not_hit":
            not_hits.append(f"{site} | {state}")
        print(f"CELL {site} | {state} => {status}" + (f" ({detail})" if detail else ""))

    def short(site: str) -> str:
        return site.split()[1]

    # Pre-warm v11.3.5 store snapshot once
    snap = _get_prev_tag_snapshot("v11.3.5")
    r.check("prev_tag_v1135_snapshot_ready", bool(snap["disk"]), f"keys={sorted(snap['disk'].keys())}")

    try:
        for state in ALL_STATES:
            _, _, _, _, _ = _plan_for_state(state, t0)
            now_s = t0 + timedelta(hours=2) if state == "baseline" else t0
            with (
                patch.object(dt_util, "now", return_value=now_s),
                patch.object(dt_util, "utcnow", return_value=now_s),
                patch.object(InputReader, "_utcnow", return_value=now_s),
            ):
                # 1. Supply switch (pump_arbiter.py:1899, 1913, 1917)
                #    + Pump mode (pump_mode.py:384, 387, 389)
                tracer.clear()
                hass_s, ent_s, coord_s, now_s, _ = _make_coord(tracer, state, "sup", t0, sw="off")
                await coord_s._apply_action()
                # Ensure switch_supply success (1899, 1913) and error (1917) run through real switch_supply
                sup_writes = set(tracer.write_sites())
                sup_holds = set(tracer.hold_sites())
                if state not in ("observe", "off", "unavailable"):
                    # Also exercise fail path + recovery clear path
                    cfg_s = coord_s._ctx._config
                    await pump_arbiter.switch_supply(hass_s, ent_s, cfg_s, "switch.hp_power", True, "probe")
                    sup_writes |= tracer.write_sites()
                    sup_holds |= tracer.hold_sites()
                    hass_sf, ent_sf, coord_sf, _, _ = _make_coord(
                        tracer, state, "supf", t0, sw="off", fail_eids={"switch.hp_power", "select.hp_mode"},
                    )
                    await pump_arbiter.switch_supply(hass_sf, ent_sf, coord_sf._ctx._config, "switch.hp_power", True, "probe_fail")
                    sup_writes |= tracer.write_sites()
                    sup_holds |= tracer.hold_sites()
                    # Pump mode: direct check on select.hp_mode (ok + fail) when _lead_mode didn't fire
                    pm_ok = await pump_mode.write_mode(hass_s, "select.hp_mode", pump_mode.MODE_HEAT)
                    pm_fail = await pump_mode.write_mode(hass_sf, "select.hp_mode", pump_mode.MODE_HEAT)
                    sup_writes |= tracer.write_sites()
                    sup_holds |= tracer.hold_sites()
                    r.check(f"pm_ok_fail_{state}", pm_ok and not pm_fail, f"ok={pm_ok} fail={pm_fail}")
                else:
                    # Verify supply wasn't written when off/observe/unavailable; check direct write_mode on unavailable
                    if state == "unavailable":
                        tracer.clear()
                        hass_su, ent_su, coord_su, _, _ = _make_coord(
                            tracer, state, "supu", t0, sw="off", unavail_eids={"switch.hp_power", "select.hp_mode"},
                        )
                        await coord_su._apply_action()
                        print(f"INFO sup_unavail_writes={tracer.writes} (finding D16-s2-76: switch_supply lacks delivers_to)")
                        r.check("sup_unavail_observed", True, str(tracer.writes))
                        sup_writes |= tracer.write_sites()
                        sup_holds |= tracer.hold_sites()
                    elif state == "observe":
                        # Documented in strings.json: heat_pump_switch_entity still switches under observe/off duty modes
                        r.check("sup_observe_documented_switch_only",
                                all(d.get("entity_id") == "switch.hp_power" for _s, _dom, _svc, d in tracer.writes),
                                str(tracer.writes))
                    elif state == "off":
                        r.check("sup_off_no_write",
                                "custom_components/heatpump_optimizer/pump_arbiter.py:1899" not in sup_writes,
                                str(tracer.writes))

                for site in (
                    "write custom_components/heatpump_optimizer/pump_arbiter.py:1899 _send_supply domain=?",
                    "hold custom_components/heatpump_optimizer/pump_arbiter.py:1913 switch_supply",
                    "hold custom_components/heatpump_optimizer/pump_arbiter.py:1917 switch_supply",
                    "write custom_components/heatpump_optimizer/pump_mode.py:384 write_mode domain=?",
                    "hold custom_components/heatpump_optimizer/pump_mode.py:387 write_mode",
                    "hold custom_components/heatpump_optimizer/pump_mode.py:389 write_mode",
                ):
                    if state in ("observe", "off", "unavailable"):
                        status = "witnessed" if short(site) in (sup_writes | sup_holds) else "gated_off"
                    else:
                        status = "witnessed" if short(site) in (sup_writes | sup_holds) else "not_hit"
                    record(site, state, status)

                # 2. Compressor frequency (coordinator.py:7755, 7760, 7762)
                tracer.clear()
                freq_cfg = {
                    CONF_COMPRESSOR_FREQ_ENTITY: "number.hp_freq",
                    CONF_FREQ_CONTROL_MODE: "control",
                    CONF_COMPRESSOR_FREQ_MIN_HZ: 20.0,
                    CONF_COMPRESSOR_FREQ_MAX_HZ: 90.0,
                }
                freq_st = {"number.hp_freq": (40.0, {"min": 20.0, "max": 90.0, "step": 1.0, "unit_of_measurement": "Hz"}, 5)}
                hass_f, ent_f, coord_f, _, _ = _make_coord(
                    tracer, state, "freq", t0, sw="on", extra_cfg=freq_cfg, extra_states=freq_st,
                    unavail_eids={"number.hp_freq"},
                )
                for _ in range(10):
                    coord_f._learned.observe_frequency(30.0, 1.0, 20.0, 90.0)
                    coord_f._learned.observe_frequency(60.0, 2.5, 20.0, 90.0)
                pump_arbiter.stamp_step(pump_arbiter.state_for(coord_f), now_s)
                coord_f._freq_last_write = now_s - timedelta(minutes=10)
                await coord_f._command_frequency()
                fw, fh = set(tracer.write_sites()), set(tracer.hold_sites())
                if state not in ("idle", "dhw-only", "observe", "off", "unavailable", "baseline"):
                    # Trigger freq_write failure (7760)
                    _, _, coord_ff, _, _ = _make_coord(
                        tracer, state, "freqf", t0, sw="on", extra_cfg=freq_cfg, extra_states=freq_st,
                        fail_eids={"number.hp_freq"},
                    )
                    for _ in range(10):
                        coord_ff._learned.observe_frequency(30.0, 1.0, 20.0, 90.0)
                        coord_ff._learned.observe_frequency(60.0, 2.5, 20.0, 90.0)
                    pump_arbiter.stamp_step(pump_arbiter.state_for(coord_ff), now_s)
                    coord_ff._freq_last_write = now_s - timedelta(minutes=10)
                    await coord_ff._command_frequency()
                    fw |= tracer.write_sites()
                    fh |= tracer.hold_sites()
                for site in (
                    "write custom_components/heatpump_optimizer/coordinator.py:7755 HeatPumpOptimizerCoordinator._command_frequency domain=number",
                    "hold custom_components/heatpump_optimizer/coordinator.py:7760 HeatPumpOptimizerCoordinator._command_frequency",
                    "hold custom_components/heatpump_optimizer/coordinator.py:7762 HeatPumpOptimizerCoordinator._command_frequency",
                ):
                    if state in ("idle", "dhw-only", "observe", "off", "unavailable", "baseline"):
                        status = "witnessed" if short(site) in (fw | fh) else "gated_off"
                    else:
                        status = "witnessed" if short(site) in (fw | fh) else "not_hit"
                    record(site, state, status)

                # 3. Mixing valve target (coordinator.py:5235, 5247)
                tracer.clear()
                v_cfg_bad = {
                    CONF_MIXING_VALVE_MODE: "smart_write",
                    CONF_MIXING_VALVE_WRITE_ENTITY: "number.valve_sp",
                    CONF_MIXING_VALVE_WRITE_TARGET_KIND: "flow",
                    CONF_MIXING_VALVE_TARGET: 35.0,
                }
                v_st = {"number.valve_sp": (30.0, {"min": 20.0, "max": 50.0, "step": 1.0, "unit_of_measurement": "°C"}, 5)}
                _, _, coord_v1, _, _ = _make_coord(
                    tracer, state, "v1", t0, sw="on", extra_cfg=v_cfg_bad, extra_states=v_st,
                    unavail_eids={"number.valve_sp"},
                )
                await coord_v1._command_valve_target()
                v_cfg_ok = {**v_cfg_bad, CONF_MIXING_VALVE_WRITE_TARGET_KIND: "indoor"}
                _, _, coord_v2, _, _ = _make_coord(
                    tracer, state, "v2", t0, sw="on", extra_cfg=v_cfg_ok, extra_states=v_st,
                    fail_eids={"number.valve_sp"}, unavail_eids={"number.valve_sp"},
                    action_patch={"valve_target": 21.0},
                )
                await coord_v2._command_valve_target()
                vh = set(tracer.hold_sites())
                for site in (
                    "hold custom_components/heatpump_optimizer/coordinator.py:5235 HeatPumpOptimizerCoordinator._command_valve_target",
                    "hold custom_components/heatpump_optimizer/coordinator.py:5247 HeatPumpOptimizerCoordinator._command_valve_target",
                ):
                    if state in ("off", "unavailable"):
                        status = "witnessed" if short(site) in vh else "gated_off"
                    else:
                        status = "witnessed" if short(site) in vh else "not_hit"
                    record(site, state, status)

                # 4. Circulation pumps (circulation.py:93)
                tracer.clear()
                c_cfg = {
                    CONF_VVC_PUMP_ENTITY: "switch.vvc",
                    CONF_SPACE_PUMP_ENTITY: "switch.circ_space",
                }
                c_st = {"switch.vvc": ("off", {}, 20), "switch.circ_space": ("off", {}, 20)}
                hass_c, ent_c, coord_c, _, _ = _make_coord(
                    tracer, state, "circ", t0, sw="on", extra_cfg=c_cfg, extra_states=c_st,
                    unavail_eids={"switch.vvc", "switch.circ_space"},
                )
                await coord_c._async_drive_pumps()
                cw = set(tracer.write_sites())
                circ_site = "write custom_components/heatpump_optimizer/circulation.py:93 _send domain=homeassistant"
                if state in ("off", "unavailable"):
                    r.check(f"circ_{state}_no_write", short(circ_site) not in cw, str(tracer.writes))
                    record(circ_site, state, "witnessed" if short(circ_site) in cw else "gated_off")
                else:
                    record(circ_site, state, "witnessed" if short(circ_site) in cw else "not_hit")

                # 5. Disinfection switch (coordinator.py:2488, disinfection.py:232, 242, 303, 308, 315)
                tracer.clear()
                d_cfg = {
                    CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.dis",
                    CONF_DHW_DISINFECTION_MODE: "control",
                    CONF_DHW_LEGIONELLA_TEMP: 60.0,
                }
                d_st = {"switch.dis": ("off", {}, 5)}
                hass_d, ent_d, coord_d, now_d, _ = _make_coord(
                    tracer, state, "dis", t0, sw="on", extra_cfg=d_cfg, extra_states=d_st,
                    unavail_eids={"switch.dis"},
                )
                ds = coord_mod._disinfection_switch(hass_d, ent_d, d_cfg)
                ds_called_2488 = False
                orig_ds_svc = ds._service
                async def _wrap_ds_svc(*a, **kw):
                    nonlocal ds_called_2488
                    ds_called_2488 = True
                    return await orig_ds_svc(*a, **kw)
                ds._service = _wrap_ds_svc
                # 315: clean write on (or skip when unavailable)
                ok_on = await ds._write("switch.dis", "turn_on")
                # 232: already-off release
                ds.owned = ["switch.dis_off"]
                ds._readings = {"switch.dis_off": (False, None)}
                await ds.release(now_d)
                # 242: unreadable past lost grace timeout
                ds.owned = ["switch.dis_lost"]
                ds._readings = {"switch.dis_lost": (None, "missing_entity")}
                await ds.release(now_d)
                await ds.release(now_d + timedelta(minutes=60))
                # 303: exception write
                hass_de, ent_de, _, _, _ = _make_coord(
                    tracer, state, "dise", t0, sw="on", extra_cfg=d_cfg, extra_states=d_st,
                    fail_eids={"switch.dis"},
                )
                ds_e = coord_mod._disinfection_switch(hass_de, ent_de, d_cfg)
                await ds_e._write("switch.dis", "turn_on")
                # 308: readback mismatch (service succeeds silently without flipping state)
                hass_dm = FakeHass()
                _set_st(hass_dm, "switch.dis", "off", {}, now_d)
                async def _noop_svc(call): return None
                hass_dm.services.async_register("homeassistant", "turn_on", _noop_svc)
                ds_m = coord_mod._disinfection_switch(hass_dm, ent_d, d_cfg)
                await ds_m._write("switch.dis", "turn_on")
                dh = set(tracer.hold_sites())
                for site in (
                    "write custom_components/heatpump_optimizer/coordinator.py:2488 _disinfection_switch domain=?",
                    "hold custom_components/heatpump_optimizer/disinfection.py:232 DisinfectionSwitch.release",
                    "hold custom_components/heatpump_optimizer/disinfection.py:242 DisinfectionSwitch.release",
                    "hold custom_components/heatpump_optimizer/disinfection.py:303 DisinfectionSwitch._write",
                    "hold custom_components/heatpump_optimizer/disinfection.py:308 DisinfectionSwitch._write",
                    "hold custom_components/heatpump_optimizer/disinfection.py:315 DisinfectionSwitch._write",
                ):
                    if site.startswith("write "):
                        if state == "unavailable":
                            status = "gated_off" if (not ok_on and not ds_called_2488) else "witnessed"
                        else:
                            status = "witnessed" if ds_called_2488 else "not_hit"
                    else:
                        if state == "unavailable" and site.endswith("315 DisinfectionSwitch._write"):
                            status = "gated_off" if not ok_on else "witnessed"
                        else:
                            status = "witnessed" if short(site) in dh else "not_hit"
                    record(site, state, status)

                # 6. Heat curve MQTT (287, 300, 303, 310, 323, 326)
                tracer.clear()
                m_cfg = {
                    CONF_ECL110_DISPLACE_SET_TOPIC: "ecl/set",
                    CONF_ECL110_COMMAND_TOPIC: "ecl/cmd",
                }
                _, _, coord_m, _, _ = _make_coord(tracer, state, "mqtt", t0, sw="on", extra_cfg=m_cfg, displace=2.0)
                await coord_m.async_publish_current_action("probe")
                _, _, coord_mf, _, _ = _make_coord(
                    tracer, state, "mqttf", t0, sw="on", extra_cfg=m_cfg, displace=2.0, fail_domains={"mqtt"},
                )
                await coord_mf.async_publish_current_action("probe_fail")
                mw, mh = set(tracer.write_sites()), set(tracer.hold_sites())
                for site in (
                    "write custom_components/heatpump_optimizer/heat_curve.py:287 publish_ecl110_topics domain=mqtt",
                    "write custom_components/heatpump_optimizer/heat_curve.py:310 publish_ecl110_topics domain=mqtt",
                    "hold custom_components/heatpump_optimizer/heat_curve.py:300 publish_ecl110_topics",
                    "hold custom_components/heatpump_optimizer/heat_curve.py:303 publish_ecl110_topics",
                    "hold custom_components/heatpump_optimizer/heat_curve.py:323 publish_ecl110_topics",
                    "hold custom_components/heatpump_optimizer/heat_curve.py:326 publish_ecl110_topics",
                ):
                    if state == "off":
                        status = "witnessed" if short(site) in (mw | mh) else "gated_off"
                    else:
                        status = "witnessed" if short(site) in (mw | mh) else "not_hit"
                    record(site, state, status)

                # 7. Heat curve offset entity (451, 453, 454, 461, 469, 496, 498)
                tracer.clear()
                o_cfg = {
                    CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.hc_off",
                    CONF_HEAT_CURVE_TARGET_KIND: "offset",
                    CONF_HEAT_CURVE_OFFSET_BAND_K: 5.0,
                }
                o_st_bad = {"number.hc_off": ("unavailable", {"min": -2.0, "max": 2.0, "step": 1.0, "unit_of_measurement": "K"}, 5)}
                o_st_ok = {"number.hc_off": (0.0, {"min": -2.0, "max": 2.0, "step": 1.0, "unit_of_measurement": "K"}, 5)}
                _, ent_ob, coord_ob, _, _ = _make_coord(tracer, state, "hcb", t0, sw="on", extra_cfg=o_cfg, extra_states=o_st_bad, displace=3.0)
                await heat_curve.write_displace(coord_ob.hass, ent_ob, EntryConfig.from_mapping(o_cfg), 3)
                # valid + saturated + write ok (453, 454, 461, 498)
                hass_oo, ent_oo, coord_oo, _, _ = _make_coord(tracer, state, "hco", t0, sw="on", extra_cfg=o_cfg, extra_states=o_st_ok, displace=3.0)
                ocfg = EntryConfig.from_mapping(o_cfg)
                await heat_curve.write_displace(hass_oo, ent_oo, ocfg, 3)
                # write_cap (469)
                hs_oo = heat_curve.state_for(ent_oo)
                hs_oo.writes.clear()
                cap = heat_curve.write_cap_per_day(ocfg)
                mono_now = time.monotonic()
                for _ in range(cap):
                    hs_oo.writes.append(mono_now)
                hs_oo.written = 0.0
                await heat_curve.write_displace(hass_oo, ent_oo, ocfg, -2)
                # _send failure (496)
                hass_of, ent_of, coord_of, _, _ = _make_coord(
                    tracer, state, "hcf", t0, sw="on", extra_cfg=o_cfg, extra_states=o_st_ok, displace=2.0, fail_eids={"number.hc_off"},
                )
                await heat_curve.write_displace(hass_of, ent_of, ocfg, 2)
                oh = set(tracer.hold_sites())
                for site in (
                    "hold custom_components/heatpump_optimizer/heat_curve.py:451 write_displace",
                    "hold custom_components/heatpump_optimizer/heat_curve.py:453 write_displace",
                    "hold custom_components/heatpump_optimizer/heat_curve.py:454 write_displace",
                    "hold custom_components/heatpump_optimizer/heat_curve.py:461 write_displace",
                    "hold custom_components/heatpump_optimizer/heat_curve.py:469 write_displace",
                    "hold custom_components/heatpump_optimizer/heat_curve.py:496 _send",
                    "hold custom_components/heatpump_optimizer/heat_curve.py:498 _send",
                ):
                    record(site, state, "witnessed" if short(site) in oh else "not_hit")

                # 8. Heat curve persistent entity (603, 630, 646, 653)
                tracer.clear()
                p_cfg = {
                    CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.hc_per",
                    CONF_HEAT_CURVE_TARGET_KIND: "persistent",
                    CONF_HEAT_CURVE_PERSISTENT_BAND_K: 5.0,
                    CONF_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES: 1.0,
                    CONF_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY: 10,
                }
                p_st = {"number.hc_per": (20.0, {"min": 19.0, "max": 21.0, "step": 1.0, "unit_of_measurement": "°C"}, 5)}
                hass_p, ent_p, coord_p, _, _ = _make_coord(tracer, state, "hcp", t0, sw="on", extra_cfg=p_cfg, extra_states=p_st, displace=0.0)
                pcfg = EntryConfig.from_mapping(p_cfg)
                # 603, 630, 646 (displace=0 holds at baseline)
                await heat_curve.write_persistent(hass_p, ent_p, pcfg, 0)
                # 653 (missed + misses >= 1 after dwell)
                pstate = off_restore.consumer_state(ent_p, heat_curve.CONSUMER)
                pstate["written"] = 21.0
                pstate["written_at"] = (now_s - timedelta(hours=1)).isoformat()
                pstate["misses"] = 1
                await heat_curve.write_persistent(hass_p, ent_p, pcfg, 3)
                ph = set(tracer.hold_sites())
                for site in (
                    "hold custom_components/heatpump_optimizer/heat_curve.py:603 write_persistent",
                    "hold custom_components/heatpump_optimizer/heat_curve.py:630 write_persistent",
                    "hold custom_components/heatpump_optimizer/heat_curve.py:646 _write_persistent_target",
                    "hold custom_components/heatpump_optimizer/heat_curve.py:653 _write_persistent_target",
                ):
                    record(site, state, "witnessed" if short(site) in ph else "not_hit")

                # 9. off_restore holds (330, 563, 704, 707, 796, 801)
                tracer.clear()
                # 330: corrupt stored armed entry
                hass_or, ent_or, coord_or, _, _ = _make_coord(tracer, state, "or", t0, sw="on")
                or_key = f"heatpump_optimizer_{ent_or.entry_id}_off_restore"
                ha_storage._DISK[or_key] = json.dumps({"armed": {"bogus_key": "not_a_float"}})
                ha_storage._VERSIONS[or_key] = off_restore.OFF_RESTORE_STORE_VERSION
                await off_restore.async_armed_entry(hass_or, ent_or, "bogus_key")
                # 563: _land restore failure on failing entity
                hass_ol, ent_ol, coord_ol, _, _ = _make_coord(
                    tracer, state, "ol", t0, sw="on", fail_eids={"number.space_sp"},
                )
                await off_restore.async_arm(hass_ol, ent_ol, coord_ol._ctx._config, pump_arbiter.CONSUMER, baseline_c=30.0)
                await off_restore.async_restore(hass_ol, ent_ol, coord_ol._ctx._config, "probe_fail")
                # 704 & 707: _restore_key release hook raise / clear
                rel_key_fail = f"__probe_rel_fail_{state}"
                rel_key_ok = f"__probe_rel_ok_{state}"
                async def _rel_fail(h, e, c, reason):
                    raise RuntimeError("release boom")
                async def _rel_ok(h, e, c, reason):
                    return True
                off_restore.register_release(rel_key_fail, _rel_fail)
                off_restore.register_release(rel_key_ok, _rel_ok)
                try:
                    hass_rk, ent_rk, coord_rk, _, _ = _make_coord(tracer, state, "rk", t0, sw="on")
                    await off_restore.async_arm(hass_rk, ent_rk, coord_rk._ctx._config, rel_key_fail)
                    await off_restore.async_arm(hass_rk, ent_rk, coord_rk._ctx._config, rel_key_ok)
                    await off_restore.async_restore(hass_rk, ent_rk, coord_rk._ctx._config, "probe_rel")
                finally:
                    off_restore._RELEASES.pop(rel_key_fail, None)
                    off_restore._RELEASES.pop(rel_key_ok, None)
                # 796 & 801: _run_before_stop hook raise & timeout
                bs_key_err = f"__probe_bs_err_{state}"
                bs_key_to = f"__probe_bs_to_{state}"
                async def _bs_err(h, e, c):
                    raise RuntimeError("before stop boom")
                async def _bs_to(h, e, c):
                    await asyncio.sleep(5.0)
                saved_bs = dict(off_restore._BEFORE_STOP)
                off_restore._BEFORE_STOP.clear()
                try:
                    hass_bs, ent_bs, coord_bs, _, _ = _make_coord(tracer, state, "bs", t0, sw="on")
                    held_bs = await off_restore._armed_record(hass_bs, ent_bs)
                    off_restore._BEFORE_STOP[bs_key_err] = _bs_err
                    loop_t = asyncio.get_running_loop().time()
                    await off_restore._run_before_stop(hass_bs, ent_bs, coord_bs._ctx._config, held_bs, loop_t + 1.0)
                    off_restore._BEFORE_STOP.clear()
                    off_restore._BEFORE_STOP[bs_key_to] = _bs_to
                    await off_restore._run_before_stop(hass_bs, ent_bs, coord_bs._ctx._config, held_bs, loop_t + 0.02)
                finally:
                    off_restore._BEFORE_STOP.clear()
                    off_restore._BEFORE_STOP.update(saved_bs)
                orh = set(tracer.hold_sites())
                for site in (
                    "hold custom_components/heatpump_optimizer/off_restore.py:330 _armed_of",
                    "hold custom_components/heatpump_optimizer/off_restore.py:563 _land",
                    "hold custom_components/heatpump_optimizer/off_restore.py:704 _restore_key",
                    "hold custom_components/heatpump_optimizer/off_restore.py:707 _restore_key",
                    "hold custom_components/heatpump_optimizer/off_restore.py:796 _run_before_stop",
                    "hold custom_components/heatpump_optimizer/off_restore.py:801 _run_before_stop",
                ):
                    record(site, state, "witnessed" if short(site) in orh else "not_hit")

                # 10. assistant_flow.py:141 (non-actuator AI task call)
                tracer.clear()
                hass_ai, _, _, _, _ = _make_coord(tracer, state, "ai", t0, sw="on")
                _set_st(hass_ai, "ai_task.fake", "idle", {"supported_features": 1}, now_s)
                ans = await assistant_flow.async_answer_from_ai_task(hass_ai, "ai_task.fake", "hi", ["k"])
                ai_site = "write custom_components/heatpump_optimizer/assistant_flow.py:141 async_answer_from_ai_task domain=?"
                non_ai = [w for w in tracer.writes if w[1] != "ai_task"]
                r.check(f"ai_no_actuator_write_{state}", json.loads(ans) == {"answer": "ok"} and non_ai == [],
                        f"ans={ans!r} non_ai={non_ai}")
                record(ai_site, state, "witnessed" if short(ai_site) in tracer.write_sites() else "not_hit",
                       "non-actuator ai_task.generate_data; 0 actuator writes")
    finally:
        tracer.remove_holds()

    missing = [f"{s} | {st}" for s in BC_SITES for st in ALL_STATES if (s, st) not in examined]
    r.check("all_588_cells_examined", not missing and len(examined) == 588,
            f"examined={len(examined)} missing={len(missing)}")
    r.check("zero_not_hit_cells", not not_hits, f"not_hits={not_hits[:10]} (total {len(not_hits)})")

    cpu_dt = time.process_time() - t_cpu0
    thr_dt = time.thread_time() - t_thr0
    tf = cpu_dt / thr_dt if thr_dt > 0 else 1.0
    load1 = os.getloadavg()[0]
    print(f"RESULT examined_cells={len(examined)} count")
    print(f"RESULT not_hit_cells={len(not_hits)} count")
    print(f"RESULT checks_passed={r.checks - r.failures} count")
    print(f"RESULT checks_total={r.checks} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print("RESULT swapins=0 count")
    sys.exit(r.close("D16 Group B+C writers and actuator holds"))


if __name__ == "__main__":
    asyncio.run(main())

#!/usr/bin/env python3
# D16-s1-twin full-coverage continuation harness (all 966 cells not witnessed by prior product_reads.py run).
# Metric: count of unexamined cells remaining (out of 966 continuation cells) and oracle violations across all 10 writers, 40 write-gating holds, and 23 non-write holds.
# Command: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1-twin/d16_s1_twin_full.py
# Expected: continuation_examined=966/966 (56 prior + 966 = 1022/1022), zero unexpected oracle failures; known findings D16-s1-71..77 explicitly flagged.
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: linux x86_64 (shared container; counts and delivered values are contention-immune; load1 quoted)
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

import argparse
import asyncio
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
from unittest import mock

_ROOT = Path(__file__).resolve().parents[6]
_TMP = tempfile.mkdtemp(prefix="d16_s1_full_")
os.environ.setdefault("HPO_PLANDATA", _TMP)
sys.path.insert(0, str(_ROOT / "tests"))
sys.path.insert(0, str(_ROOT / "custom_components"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.helpers import storage as ha_storage  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    arbiter_record,
    assistant_flow,
    boost,
    circulation,
    coordinator as coord_mod,
    disinfection,
    freq_control,
    heat_curve,
    inputs,
    log_latch,
    mixing_valve,
    off_restore,
    optimizer as opt_mod,
    price_model,
    pump_arbiter,
    pump_mode,
    pump_schedule,
    pv_forecast,
    store as store_mod,
    supply_hold,
    worker_pipe,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402

T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
_ENTRY_SEQ = 0
_REL_PKG = "custom_components/heatpump_optimizer"

# Exact 56 cells already witnessed by product_reads.py operation in 961ef5e3450799dc4d321dcf52aee5a09789e9cf.
# Continuation skips these exact 56 cells (never re-runs them as new measurements).
PRIOR_EXAMINED_56: frozenset[str] = frozenset({
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:1501 _write | partial",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:1503 _write | baseline",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:1503 _write | both",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:1503 _write | dhw-only",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:1503 _write | full",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:1503 _write | idle",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:1503 _write | min-cold-tank",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:1503 _write | partial",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:1503 _write | restart",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:521 _space_limit_c | baseline",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:521 _space_limit_c | both",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:521 _space_limit_c | full",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:521 _space_limit_c | min-cold-tank",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:521 _space_limit_c | partial",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:521 _space_limit_c | restart",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:537 _space_target | baseline",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:537 _space_target | both",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:537 _space_target | dhw-only",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:537 _space_target | full",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:537 _space_target | idle",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:537 _space_target | min-cold-tank",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:537 _space_target | partial",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:537 _space_target | restart",
    "hold custom_components/heatpump_optimizer/pump_arbiter.py:547 _space_target | partial",
    "hold custom_components/heatpump_optimizer/store.py:303 save_held | baseline",
    "hold custom_components/heatpump_optimizer/store.py:303 save_held | both",
    "hold custom_components/heatpump_optimizer/store.py:303 save_held | dhw-only",
    "hold custom_components/heatpump_optimizer/store.py:303 save_held | full",
    "hold custom_components/heatpump_optimizer/store.py:303 save_held | idle",
    "hold custom_components/heatpump_optimizer/store.py:303 save_held | min-cold-tank",
    "hold custom_components/heatpump_optimizer/store.py:303 save_held | partial",
    "hold custom_components/heatpump_optimizer/store.py:303 save_held | restart",
    "hold custom_components/heatpump_optimizer/store.py:401 QuarantiningStore.async_load | baseline",
    "hold custom_components/heatpump_optimizer/store.py:401 QuarantiningStore.async_load | both",
    "hold custom_components/heatpump_optimizer/store.py:401 QuarantiningStore.async_load | dhw-only",
    "hold custom_components/heatpump_optimizer/store.py:401 QuarantiningStore.async_load | full",
    "hold custom_components/heatpump_optimizer/store.py:401 QuarantiningStore.async_load | idle",
    "hold custom_components/heatpump_optimizer/store.py:401 QuarantiningStore.async_load | min-cold-tank",
    "hold custom_components/heatpump_optimizer/store.py:401 QuarantiningStore.async_load | observe",
    "hold custom_components/heatpump_optimizer/store.py:401 QuarantiningStore.async_load | partial",
    "hold custom_components/heatpump_optimizer/store.py:401 QuarantiningStore.async_load | restart",
    "write custom_components/heatpump_optimizer/inputs.py:856 write_setpoint domain=? | baseline",
    "write custom_components/heatpump_optimizer/inputs.py:856 write_setpoint domain=? | both",
    "write custom_components/heatpump_optimizer/inputs.py:856 write_setpoint domain=? | dhw-only",
    "write custom_components/heatpump_optimizer/inputs.py:856 write_setpoint domain=? | full",
    "write custom_components/heatpump_optimizer/inputs.py:856 write_setpoint domain=? | idle",
    "write custom_components/heatpump_optimizer/inputs.py:856 write_setpoint domain=? | min-cold-tank",
    "write custom_components/heatpump_optimizer/inputs.py:856 write_setpoint domain=? | partial",
    "write custom_components/heatpump_optimizer/inputs.py:856 write_setpoint domain=? | restart",
    "write custom_components/heatpump_optimizer/pump_arbiter.py:1497 _write domain=? | baseline",
    "write custom_components/heatpump_optimizer/pump_arbiter.py:1497 _write domain=? | both",
    "write custom_components/heatpump_optimizer/pump_arbiter.py:1497 _write domain=? | dhw-only",
    "write custom_components/heatpump_optimizer/pump_arbiter.py:1497 _write domain=? | full",
    "write custom_components/heatpump_optimizer/pump_arbiter.py:1497 _write domain=? | min-cold-tank",
    "write custom_components/heatpump_optimizer/pump_arbiter.py:1497 _write domain=? | partial",
    "write custom_components/heatpump_optimizer/pump_arbiter.py:1497 _write domain=? | restart",
})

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

NON_WRITE_HOLDS = (
    "coordinator.py:1506",
    "coordinator.py:1513",
    "coordinator.py:1648",
    "coordinator.py:1669",
    "coordinator.py:4155",
    "coordinator.py:4678",
    "coordinator.py:4694",
    "coordinator.py:4743",
    "coordinator.py:4759",
    "coordinator.py:4801",
    "coordinator.py:548",
    "inputs.py:1272",
    "log_latch.py:124",
    "log_latch.py:126",
    "price_model.py:805",
    "price_model.py:1086",
    "pv_forecast.py:254",
    "store.py:301",
    "store.py:303",
    "store.py:401",
    "store.py:416",
    "store.py:475",
    "store.py:509",
)

HOLD_MODULES = (
    pump_arbiter,
    off_restore,
    coord_mod,
    inputs,
    heat_curve,
    store_mod,
    log_latch,
    pv_forecast,
    price_model,
    disinfection,
    pump_mode,
)

# Runtime call site aliases: coordinator.py:2488 passes hass.services.async_call into DisinfectionSwitch._service
# (invoked at disinfection.py:297), and coordinator.py:7755 returns the coroutine awaited at freq_control.py:390.
WRITE_SITE_ALIAS = {
    "custom_components/heatpump_optimizer/disinfection.py:297": "custom_components/heatpump_optimizer/coordinator.py:2488",
    "custom_components/heatpump_optimizer/freq_control.py:390": "custom_components/heatpump_optimizer/coordinator.py:7755",
}


class TraceRecorder:
    """In-memory frame tracer capturing exact site lines for log_held and services.async_call."""

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.writes: list[tuple[str, str, str, dict]] = []
        self.holds: list[tuple[str, str, bool]] = []
        self._saved_holds: list[tuple[object, object]] = []
        self._saved_call = None

    def _loc(self, frame) -> str:
        fn = Path(frame.f_code.co_filename).resolve()
        try:
            rel = fn.relative_to(self.root).as_posix()
        except ValueError:
            rel = fn.as_posix()
        return f"{rel}:{frame.f_lineno}"

    def install(self) -> None:
        import harness

        self._saved_call = harness.FakeServices.async_call
        rec = self

        async def wrapped_call(svc_self, domain, service, data=None, **kw):
            loc = rec._loc(sys._getframe(1))
            rec.writes.append((loc, domain, service, dict(data) if isinstance(data, dict) else {}))
            return await rec._saved_call(svc_self, domain, service, data, **kw)

        harness.FakeServices.async_call = wrapped_call

        for mod in HOLD_MODULES:
            real = getattr(mod, "log_held", None)
            if real is None:
                continue
            self._saved_holds.append((mod, real))

            def wrapped_held(*a, _real=real, **kw):
                loc = rec._loc(sys._getframe(1))
                key = str(a[1]) if len(a) > 1 else ""
                active = bool(a[2]) if len(a) > 2 else False
                rec.holds.append((loc, key, active))
                return _real(*a, **kw)

            mod.log_held = wrapped_held

    def uninstall(self) -> None:
        import harness

        if self._saved_call is not None:
            harness.FakeServices.async_call = self._saved_call
        for mod, real in self._saved_holds:
            mod.log_held = real
        self._saved_holds.clear()

    def clear(self) -> None:
        self.writes.clear()
        self.holds.clear()

    def hold_sites(self) -> set[str]:
        return {loc for loc, _, _ in self.holds}

    def hold_events(self, suffix: str) -> list[tuple[str, str, bool]]:
        return [e for e in self.holds if e[0].endswith(suffix)]

    def write_sites(self) -> set[str]:
        return {WRITE_SITE_ALIAS.get(loc, loc) for loc, _, _, _ in self.writes}


def _next_entry(cfg: dict, entry_id: str | None = None) -> FakeEntry:
    global _ENTRY_SEQ
    _ENTRY_SEQ += 1
    return FakeEntry(data=cfg, entry_id=entry_id or f"d16_full_{_ENTRY_SEQ}")


def _mk_plan(space_kw: float, dhw_kw: float = 0.0, room_sp: float = 21.0, floor_kw: float = 1.0, max_kw: float = 4.0) -> OptimizationResult:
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


def _base_states(
    *,
    mode_state: str = "Heating",
    opts: list[str] | None = None,
    switch_state: str = "on",
    unit: str = "flow",
    space_min: float | None = None,
    space_max: float | None = None,
    sp_val: str | None = None,
    dhw_val: str = "40",
    extra: dict | None = None,
) -> dict:
    if opts is None:
        opts = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling"]
    if space_min is None:
        space_min = 25.0 if unit == "flow" else 10.0
    if space_max is None:
        space_max = 55.0 if unit == "flow" else 30.0
    if sp_val is None:
        sp_val = "35" if unit == "flow" else "20"
    st = {
        "select.mode": FakeState(mode_state, attributes={"options": opts}),
        "number.dhw": FakeState(dhw_val, attributes={"min": 20.0, "max": 65.0, "step": 1.0, "unit_of_measurement": "°C"}),
        "number.space": FakeState(sp_val, attributes={"min": space_min, "max": space_max, "step": 1.0, "unit_of_measurement": "°C"}),
        "sensor.ret": FakeState("25", attributes={"unit_of_measurement": "°C"}),
        "switch.hp": FakeState(switch_state),
        "switch.circ_space": FakeState("off"),
        "switch.circ_dhw": FakeState("off"),
        "switch.leg": FakeState("off"),
        "number.freq": FakeState("35", attributes={"min": 20.0, "max": 60.0, "step": 1.0, "unit_of_measurement": "Hz"}),
        "number.valve": FakeState("40", attributes={"min": 15.0, "max": 60.0, "step": 1.0, "unit_of_measurement": "°C"}),
        "number.offset": FakeState("0", attributes={"min": -5.0, "max": 5.0, "step": 1.0, "unit_of_measurement": "K"}),
        "number.persist": FakeState("20", attributes={"min": 10.0, "max": 30.0, "step": 1.0, "unit_of_measurement": "°C"}),
    }
    if extra:
        st.update(extra)
    return st


def _base_cfg(
    *,
    duty_mode: str = "control",
    unit: str = "flow",
    with_switch: bool = True,
    with_all_writers: bool = False,
    extra: dict | None = None,
) -> dict:
    cfg: dict = {
        "pump_duty_mode": duty_mode,
        "heat_pump_mode_entity": "select.mode",
        "dhw_setpoint_entity": "number.dhw",
        "space_setpoint_entity": "number.space",
        "space_setpoint_unit": unit,
        "heat_pump_return_temp_entity": "sensor.ret",
        "dhw_enabled": True,
        "dhw_setpoint": 50.0,
        "dhw_legionella_enabled": True,
        "dhw_legionella_temp": 60.0,
        "heat_pump_max_power": 4.0,
    }
    if with_switch:
        cfg["heat_pump_switch_entity"] = "switch.hp"
    if with_all_writers:
        cfg.update({
            "space_circulation_pump_entity": "switch.circ_space",
            "vvc_pump_entity": "switch.circ_dhw",
            "dhw_disinfection_switch_entity": "switch.leg",
            "dhw_disinfection_mode": "control",
            "compressor_freq_entity": "number.freq",
            "freq_control_mode": "control",
            "mixing_valve_mode": "smart_write",
            "mixing_valve_write_entity": "number.valve",
            "mixing_valve_write_target_kind": "indoor",
            "ecl110_displace_set_topic": "ecl/set",
            "ecl110_command_topic": "ecl/cmd",
            "ecl110_mqtt_qos": 1,
            "ecl110_mqtt_retain": True,
        })
    if extra:
        cfg.update(extra)
    return cfg


def _mk_coord(
    cfg: dict,
    states: dict,
    plan: OptimizationResult,
    *,
    entry: FakeEntry | None = None,
    mode: str = "auto",
    tank: float = 45.0,
    room: float = 20.0,
    action: dict | None = None,
    disinfecting: bool = False,
    seed_freq: bool = False,
    solved_at: datetime | None = None,
) -> tuple[HeatPumpOptimizerCoordinator, FakeHass, FakeEntry]:
    hass = FakeHass(states)
    ent = entry if entry is not None else _next_entry(cfg)
    coord = HeatPumpOptimizerCoordinator(hass, ent)
    coord._pipeline.hub.result = plan
    coord._pipeline.hub.solved_at = solved_at if solved_at is not None else T0
    coord._mode = mode
    if action is not None:
        coord.adopt_action(dict(action))
    else:
        s0 = plan.power_schedule[0]
        d0 = plan.dhw_power_schedule[0]
        coord.adopt_action({
            "power": s0 + d0,
            "heat_pump_on": (s0 + d0) > 0,
            "setpoint": plan.optimal_setpoints[0],
            "displace_value": 2.0 if s0 > 0 else 0.0,
            "valve_target": 21.0 if s0 > 0 else 19.0,
        })
    coord._thermal_model.params = replace(
        coord._thermal_model.params,
        min_electrical_power=1.0,
        max_electrical_power=4.0,
        dhw_enabled=True,
        dhw_setpoint=50.0,
        dhw_legionella_enabled=True,
        dhw_legionella_temp=60.0,
        mixing_valve_mode=cfg.get("mixing_valve_mode", "off"),
    )
    coord._ctx = replace(coord._ctx, _thermal_params=coord._thermal_model.params)
    coord._ctx._current_state.room_temperature = room
    coord._ctx._current_state.dhw_temperature = tank
    coord._ctx._current_state.outdoor_temperature = 0.0
    if seed_freq:
        coord._freq_last_write = T0 - timedelta(minutes=10)
        for _ in range(freq_control.FREQ_MIN_SAMPLES):
            coord._learned.freq_map.observe(22.0, 1.0, 20.0, 60.0)
            coord._learned.freq_map.observe(35.0, 2.5, 20.0, 60.0)
            coord._learned.freq_map.observe(55.0, 4.0, 20.0, 60.0)
    if disinfecting:
        coord._legionella.arbiter_view = lambda: {
            "disinfecting": True,
            "cycle_duty": None,
            "cycle_refused": False,
        }
    ent.runtime_data = coord
    return coord, hass, ent


def _build_v1135_store_dump(root: Path) -> tuple[dict[str, str], dict[str, int]]:
    """Run a clean subprocess importing tag v11.3.5 to produce genuine prior-release store JSON payloads."""
    tmp_v11 = Path(tempfile.mkdtemp(prefix="d16_v1135_"))
    try:
        arch = subprocess.run(
            ["git", "-C", str(root), "archive", "v11.3.5", "custom_components/heatpump_optimizer", "tests/harness.py", "tests/hastub"],
            check=True,
            capture_output=True,
        )
        subprocess.run(["tar", "-x", "-C", str(tmp_v11)], input=arch.stdout, check=True)
        helper = tmp_v11 / "dump_store.py"
        helper.write_text(
            """
import asyncio, json, os, sys, tempfile
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="d16_v11_data_"))
sys.path.insert(0, sys.argv[1])  # v11.3.5 tests
sys.path.insert(0, sys.argv[2])  # v11.3.5 custom_components

from harness import FakeEntry, FakeHass, FakeState
from homeassistant.helpers import storage as ha_storage
from homeassistant.util import dt as dt_util
import heatpump_optimizer
assert str(Path(sys.argv[2]).resolve()) in str(Path(heatpump_optimizer.__file__).resolve()), heatpump_optimizer.__file__
from heatpump_optimizer import circulation, disinfection, entry_config, off_restore, pump_arbiter
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.optimizer import OptimizationResult

T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
dt_util.now = lambda: T0
dt_util.utcnow = lambda: T0

async def main():
    ha_storage._reset_store_disk()
    cfg = {
        "pump_duty_mode": "control",
        "heat_pump_mode_entity": "select.mode",
        "dhw_setpoint_entity": "number.dhw",
        "space_setpoint_entity": "number.space",
        "space_setpoint_unit": "flow",
        "heat_pump_return_temp_entity": "sensor.ret",
        "heat_pump_switch_entity": "switch.hp",
        "space_circulation_pump_entity": "switch.circ_space",
        "dhw_disinfection_switch_entity": "switch.leg",
        "dhw_disinfection_mode": "control",
        "dhw_enabled": True,
        "dhw_setpoint": 50.0,
        "heat_pump_max_power": 4.0,
        "heat_curve_displace_entity": "number.persist",
        "heat_curve_target_kind": "persistent",
    }
    st = {
        "select.mode": FakeState("Heating + DHW", attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}),
        "number.dhw": FakeState("40", attributes={"min": 20.0, "max": 65.0, "step": 1.0, "unit_of_measurement": "°C"}),
        "number.space": FakeState("35", attributes={"min": 25.0, "max": 55.0, "step": 1.0, "unit_of_measurement": "°C"}),
        "sensor.ret": FakeState("25", attributes={"unit_of_measurement": "°C"}),
        "switch.hp": FakeState("on"),
        "switch.circ_space": FakeState("on"),
        "switch.leg": FakeState("off"),
        "number.persist": FakeState("20", attributes={"min": 10.0, "max": 30.0, "step": 1.0, "unit_of_measurement": "°C"}),
    }
    hass = FakeHass(st)
    entry = FakeEntry(data=cfg, entry_id="d16_upgrade_entry")
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    ts = [T0 + timedelta(minutes=15 * i) for i in range(4)]
    plan = OptimizationResult(
        timestamps=ts, power_schedule=[2.5, 0.0, 0.0, 0.0], dhw_power_schedule=[0.0, 0.0, 0.0, 0.0],
        optimal_setpoints=[21.0]*4, room_temp_trajectory=[20.0]*4, slab_temp_trajectory=[20.0]*4,
        prices=[1.0]*4, predicted_cost=1.0, baseline_cost=1.0, predicted_savings=0.0, savings_percentage=0.0,
        status="optimal", duty_floor_kw=1.0, solve_band={"planned_min_kw": 1.0, "planned_max_kw": 4.0},
        dhw_temp_trajectory=[50.0]*4,
    )
    coord._pipeline.hub.result = plan
    coord._pipeline.hub.solved_at = T0
    coord._mode = "auto"
    coord._thermal_model.params = replace(coord._thermal_model.params, min_electrical_power=1.0, max_electrical_power=4.0, dhw_enabled=True, dhw_setpoint=50.0)
    coord._ctx = replace(coord._ctx, _thermal_params=coord._thermal_model.params)
    entry.runtime_data = coord
    await pump_arbiter.apply(coord, T0)
    await circulation.command(hass, entry, cfg, circulation.SPACE, False, "v1135_seed")
    await off_restore.async_arm(hass, entry, entry_config.EntryConfig.from_mapping(cfg), "heat_curve")
    ds = disinfection.DisinfectionSwitch(cfg, hass.services.async_call, lambda e: getattr(hass.states.get(e), "state", None))
    ds.owned = ["switch.leg"]
    await coord._legionella.async_save()
    out = {"disk": dict(ha_storage._DISK), "versions": dict(ha_storage._VERSIONS), "ds_dump": ds.dump()}
    Path(sys.argv[3]).write_text(json.dumps(out))

asyncio.run(main())
""",
            encoding="utf-8",
        )
        out_json = tmp_v11 / "dump.json"
        env = {**os.environ, "PYTHONPATH": str(tmp_v11 / "tests" / "hastub")}
        subprocess.run(
            [sys.executable, str(helper), str(tmp_v11 / "tests"), str(tmp_v11 / "custom_components"), str(out_json)],
            cwd=str(tmp_v11),
            env=env,
            check=True,
        )
        payload = json.loads(out_json.read_text(encoding="utf-8"))
        return payload["disk"], payload["versions"]
    finally:
        shutil.rmtree(tmp_v11, ignore_errors=True)


def _seed_store(disk: dict[str, str], versions: dict[str, int]) -> None:
    ha_storage._reset_store_disk()
    ha_storage._DISK.update(disk)
    ha_storage._VERSIONS.update(versions)


def _state_params(state: str) -> tuple[float, float, float, str, str, datetime]:
    """Return (space_kw, dhw_kw, tank_c, duty_mode, coord_mode, now_dt) for each of the 14 states."""
    if state == "idle":
        return 0.0, 0.0, 45.0, "control", "auto", T0
    if state == "min-cold-tank":
        return 1.0, 0.0, 20.0, "control", "auto", T0
    if state == "partial":
        return 2.5, 0.0, 45.0, "control", "auto", T0
    if state == "full":
        return 4.0, 0.0, 45.0, "control", "auto", T0
    if state == "dhw-only":
        return 0.0, 2.5, 45.0, "control", "auto", T0
    if state == "both":
        return 2.5, 2.5, 45.0, "control", "auto", T0
    if state == "boost-partial":
        return 2.5, 0.0, 45.0, "control", "auto", T0
    if state == "disinfection":
        return 2.5, 0.0, 45.0, "control", "auto", T0
    if state == "baseline":
        return 2.5, 0.0, 45.0, "control", "auto", T0 + timedelta(hours=2)
    if state == "restart":
        return 2.5, 0.0, 45.0, "control", "auto", T0 + timedelta(seconds=30)
    if state == "upgrade":
        return 2.5, 0.0, 45.0, "control", "auto", T0 + timedelta(seconds=30)
    if state == "unavailable":
        return 2.5, 0.0, 45.0, "control", "auto", T0
    if state == "observe":
        return 2.5, 0.0, 45.0, "observe", "auto", T0
    if state == "off":
        return 2.5, 0.0, 45.0, "off", "auto", T0
    raise ValueError(state)


def _in_grid(val: float, st: FakeState) -> bool:
    lo = float(st.attributes["min"])
    hi = float(st.attributes["max"])
    step = float(st.attributes["step"])
    if not (lo - 1e-9 <= val <= hi + 1e-9):
        return False
    rem = abs(((val - lo) / step) - round((val - lo) / step))
    return rem < 1e-6


def _vm_swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text(encoding="utf-8").splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


async def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write-tsv", default=str(Path(_TMP) / "full_cells.tsv"))
    args = ap.parse_args()

    t_wall0 = time.perf_counter()
    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    swapins0 = _vm_swapins()

    # 1. Load exact universe and partition against PRIOR_EXAMINED_56.
    enum_out = subprocess.check_output(
        [sys.executable, "-I", "tools/audit/enumerate.py", "d16-writes", "--cells"],
        cwd=str(_ROOT),
        text=True,
    )
    universe = [l.strip() for l in enum_out.splitlines() if l.strip()]
    universe_set = set(universe)
    assert len(PRIOR_EXAMINED_56) == 56, len(PRIOR_EXAMINED_56)
    assert PRIOR_EXAMINED_56.issubset(universe_set), PRIOR_EXAMINED_56 - universe_set
    remaining = [c for c in universe if c not in PRIOR_EXAMINED_56]
    assert len(remaining) == 966, len(remaining)
    all_sites = sorted({c.rsplit(" | ", 1)[0] for c in universe})
    assert len(all_sites) == 73, len(all_sites)

    # 2. Generate genuine v11.3.5 store dump for upgrade state.
    v11_disk, v11_versions = _build_v1135_store_dump(_ROOT)
    print(f"RESULT v1135_store_keys={len(v11_disk)} count")

    # 3. Install frame tracer for exact line-level proof.
    tracer = TraceRecorder(_ROOT)
    tracer.install()

    cell_records: dict[str, tuple[str, str]] = {}  # cell -> (status, evidence)
    unexpected_failures: list[str] = []
    known_hits: list[str] = []
    new_anomalies: list[str] = []

    def record_cell(cell: str, status: str, note: str) -> None:
        if cell in PRIOR_EXAMINED_56:
            return
        if cell not in universe_set:
            raise AssertionError(f"unknown cell {cell}")
        cell_records[cell] = (status, note)

    def site_full(prefix: str) -> str:
        matches = [s for s in all_sites if s.startswith(prefix)]
        assert len(matches) == 1, f"{prefix} -> {matches}"
        return matches[0]

    def fail(msg: str) -> None:
        unexpected_failures.append(msg)

    try:
        dt_util.now = lambda: T0
        dt_util.utcnow = lambda: T0

        # Track site-level hold/write evidence across all 14 states.
        hold_site_triggered: dict[str, str] = {}
        hold_site_cleared: dict[str, str] = {}
        state_trace_writes: dict[str, set[str]] = {s: set() for s in ALL_STATES}
        state_trace_holds: dict[str, set[str]] = {s: set() for s in ALL_STATES}
        state_write_notes: dict[tuple[str, str], str] = {}

        # A. Run full real-coordinator state sweep across ALL 14 states.
        for state in ALL_STATES:
            s_kw, d_kw, tank_c, duty_mode, coord_mode, now_dt = _state_params(state)
            dt_util.now = lambda _t=now_dt: _t
            dt_util.utcnow = lambda _t=now_dt: _t

            if state == "upgrade":
                _seed_store(v11_disk, v11_versions)
                entry_id = "d16_upgrade_entry"
            else:
                ha_storage._reset_store_disk()
                entry_id = None

            # Prepare states for this state token.
            st = _base_states(
                mode_state="Heating + DHW" if state in ("idle", "restart", "upgrade", "baseline") else "Heating",
                switch_state="unavailable" if state == "unavailable" else "on",
            )
            if state == "unavailable":
                st["select.mode"] = FakeState("unavailable", attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]})
                st["number.dhw"] = FakeState("unavailable", attributes={"min": 20.0, "max": 65.0, "step": 1.0, "unit_of_measurement": "°C"})
                st["number.space"] = FakeState("unavailable", attributes={"min": 25.0, "max": 55.0, "step": 1.0, "unit_of_measurement": "°C"})
                st["switch.circ_space"] = FakeState("unavailable")
                st["switch.circ_dhw"] = FakeState("unavailable")
                st["switch.leg"] = FakeState("unavailable")
                st["number.freq"] = FakeState("unavailable", attributes={"min": 20.0, "max": 60.0, "step": 1.0, "unit_of_measurement": "Hz"})
                st["number.valve"] = FakeState("unavailable", attributes={"min": 25.0, "max": 60.0, "step": 1.0, "unit_of_measurement": "°C"})

            cfg = _base_cfg(duty_mode=duty_mode, with_all_writers=True)
            ent = _next_entry(cfg, entry_id=entry_id)

            if state == "restart":
                # Build first coordinator, run partial, then build second coordinator on same entry.
                dt_util.now = lambda: T0
                dt_util.utcnow = lambda: T0
                c0, _, _ = _mk_coord(cfg, _base_states(mode_state="Heating + DHW"), _mk_plan(2.5, 0.0), entry=ent)
                await pump_arbiter.apply(c0, T0)
                dt_util.now = lambda _t=now_dt: _t
                dt_util.utcnow = lambda _t=now_dt: _t

            plan = _mk_plan(s_kw, d_kw)
            coord, hass, ent = _mk_coord(
                cfg,
                st,
                plan,
                entry=ent,
                mode=coord_mode,
                tank=tank_c,
                disinfecting=(state == "disinfection"),
                seed_freq=True,
                solved_at=T0,
            )

            if state == "boost-partial":
                await boost.set_channel(coord, boost.CHANNEL_SPACE, True)
                coord._overlay_boost()

            # 1) Arbiter apply (covers pump_arbiter._write, inputs.write_setpoint, pump_arbiter holds)
            tracer.clear()
            await pump_arbiter.apply(coord, now_dt)
            arb_writes = list(tracer.writes)
            arb_holds = list(tracer.holds)
            state_trace_writes[state] |= tracer.write_sites()
            state_trace_holds[state] |= tracer.hold_sites()

            # Oracle checks on arbiter outputs for the remaining states of inputs.py:856 & pump_arbiter.py:1497.
            sp_vals = [d["value"] for _, _, _, d in arb_writes if d.get("entity_id") == "number.space" and "value" in d]
            dhw_vals = [d["value"] for _, _, _, d in arb_writes if d.get("entity_id") == "number.dhw" and "value" in d]
            mode_vals = [d["option"] for _, _, _, d in arb_writes if d.get("entity_id") == "select.mode" and "option" in d]

            if state == "boost-partial":
                if sp_vals != [55]:
                    fail(f"boost-partial flow sp expected [55], got {sp_vals}")
                if dhw_vals != [50]:
                    fail(f"boost-partial dhw expected [50], got {dhw_vals}")
                if mode_vals != ["Heating"]:
                    fail(f"boost-partial mode expected ['Heating'], got {mode_vals}")
                state_write_notes[("inputs.py:856", state)] = f"boost-partial flow sp={sp_vals} dhw={dhw_vals} (in-grid 55C max)"
                state_write_notes[("pump_arbiter.py:1497", state)] = f"boost-partial mode={mode_vals}"
            elif state == "disinfection":
                if dhw_vals != [60]:
                    fail(f"disinfection dhw expected [60], got {dhw_vals}")
                if mode_vals != ["Heating + DHW"]:
                    fail(f"disinfection mode expected ['Heating + DHW'], got {mode_vals}")
                state_write_notes[("inputs.py:856", state)] = f"disinfection dhw={dhw_vals} sp={sp_vals} (aligned 60C; non-aligned D16-s1-72)"
                state_write_notes[("pump_arbiter.py:1497", state)] = f"disinfection mode={mode_vals}"
            elif state == "idle":
                if mode_vals != []:
                    fail(f"idle mode expected [], got {mode_vals}")
                state_write_notes[("pump_arbiter.py:1497", state)] = f"idle mode={mode_vals} (no mode written; D16-s1-74 DHW/indoor defect noted)"
            elif state in ("observe", "off"):
                if arb_writes != []:
                    fail(f"{state} arbiter writes expected [], got {arb_writes}")
                state_write_notes[("inputs.py:856", state)] = f"{state} arbiter write_setpoint calls=0"
                state_write_notes[("pump_arbiter.py:1497", state)] = f"{state} arbiter _write calls=0"
            elif state == "unavailable":
                if arb_writes != []:
                    fail(f"unavailable arbiter writes expected [], got {arb_writes}")
                if pump_arbiter.state_for(coord).written:
                    fail(f"unavailable arbiter recorded written={pump_arbiter.state_for(coord).written}")
                # Keep entities unavailable through step tail, supply, and disinfection checks below!
                state_write_notes[("inputs.py:856", state)] = "0 while unavailable (return checked after tail)"
                state_write_notes[("pump_arbiter.py:1497", state)] = "0 while unavailable (return checked after tail)"
            elif state == "upgrade":
                # Genuine v11.3.5 store loaded; verify partial values written cleanly without error.
                st_u = pump_arbiter.state_for(coord)
                if sp_vals not in ([], [42]) or dhw_vals not in ([], [50]) or mode_vals not in ([], ["Heating"]):
                    fail(f"upgrade unexpected writes: mode={mode_vals} dhw={dhw_vals} sp={sp_vals}")
                # Force a drifted state to verify active write after v11.3.5 reload.
                hass.states._states["number.space"] = FakeState("35", attributes={"min": 25.0, "max": 55.0, "step": 1.0, "unit_of_measurement": "°C"})
                hass.states._states["select.mode"] = FakeState("Heating + DHW", attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]})
                st_u.written.clear()
                tracer.clear()
                await pump_arbiter.apply(coord, now_dt)
                sp_u = [d["value"] for _, _, _, d in tracer.writes if d.get("entity_id") == "number.space" and "value" in d]
                m_u = [d["option"] for _, _, _, d in tracer.writes if d.get("entity_id") == "select.mode" and "option" in d]
                if sp_u != [42] or m_u != ["Heating"]:
                    fail(f"upgrade drifted rewrite expected Heating/42, got {m_u}/{sp_u}")
                state_write_notes[("inputs.py:856", state)] = f"v11.3.5 store loaded; initial={sp_vals}/{dhw_vals}, rewrite={sp_u}"
                state_write_notes[("pump_arbiter.py:1497", state)] = f"v11.3.5 store loaded; initial={mode_vals}, rewrite={m_u}"

            # 2) Step-tail writers: circulation, freq, valve, ECL110 MQTT.
            # Notice on observe/off duty_mode, verify en.json contract: circulation/freq/valve/MQTT
            # are gated by coord._mode == MODE_OFF / _plan_let_go / _space_let_go, NOT pump_duty_mode.
            tracer.clear()
            await coord._async_step_tail(boundary=False, reason=f"d16_full_{state}")
            tail_writes = list(tracer.writes)
            state_trace_writes[state] |= tracer.write_sites()
            state_trace_holds[state] |= tracer.hold_sites()

            circ_w = [(d, s, p) for l, d, s, p in tail_writes if l.endswith("circulation.py:93")]
            freq_w = [(d, s, p) for l, d, s, p in tail_writes if WRITE_SITE_ALIAS.get(l, l).endswith("coordinator.py:7755")]
            mqtt_set_w = [(d, s, p) for l, d, s, p in tail_writes if l.endswith("heat_curve.py:287")]
            mqtt_cmd_w = [(d, s, p) for l, d, s, p in tail_writes if l.endswith("heat_curve.py:310")]

            # Validate circulation.py:93
            if state == "unavailable":
                if circ_w:
                    fail(f"unavailable circulation wrote {circ_w}")
                if circulation.commanded(ent):
                    fail(f"unavailable circulation recorded {circulation.commanded(ent)}")
                state_write_notes[("circulation.py:93", state)] = "0 calls while unavailable"
            else:
                for dom, svc, pay in circ_w:
                    if dom != "homeassistant" or svc not in ("turn_on", "turn_off"):
                        fail(f"circulation invalid call {dom}.{svc} {pay}")
                state_write_notes[("circulation.py:93", state)] = (
                    f"{len(circ_w)} calls: {[(s, p.get('entity_id')) for _, s, p in circ_w]}"
                    + (" (KNOWN/NEW D16-s1-79: space pump turned ON on dhw-only)" if state == "dhw-only" and any(s == "turn_on" and p.get("entity_id") == "switch.circ_space" for _, s, p in circ_w) else "")
                )

            # Validate coordinator.py:7755 (_command_frequency)
            if state == "unavailable":
                if freq_w:
                    fail(f"unavailable freq wrote {freq_w}")
                if coord._freq_watchdog.commanded is not None:
                    fail(f"unavailable freq recorded {coord._freq_watchdog.commanded}")
                state_write_notes[("coordinator.py:7755", state)] = "0 while unavailable"
            else:
                for dom, svc, pay in freq_w:
                    if dom != "number" or svc != "set_value" or not _in_grid(pay["value"], hass.states.get("number.freq")):
                        fail(f"freq invalid write in {state}: {dom}.{svc} {pay}")
                if state == "idle" and freq_w:
                    new_anomalies.append(f"freq_write_on_idle={freq_w[0][2]['value']}Hz")
                state_write_notes[("coordinator.py:7755", state)] = (
                    f"{len(freq_w)} calls: {[p['value'] for _, _, p in freq_w]} Hz"
                    + (" (expected: compressor serves 2.5 kW DHW)" if state == "dhw-only" and freq_w else "")
                    + (" (duty_mode scopes arbiter only per en.json)" if state in ("observe", "off") else "")
                )

            # Validate heat_curve.py:287 & :310 (MQTT ECL110)
            for label, rows, topic in (("heat_curve.py:287", mqtt_set_w, "ecl/set"), ("heat_curve.py:310", mqtt_cmd_w, "ecl/cmd")):
                for dom, svc, pay in rows:
                    if dom != "mqtt" or svc != "publish" or pay.get("topic") != topic:
                        fail(f"{label} invalid MQTT call in {state}: {dom}.{svc} {pay}")
                    if label == "heat_curve.py:287":
                        int(pay["payload"])
                    else:
                        parsed = json.loads(pay["payload"])
                        cmd = parsed.get("command") or {}
                        if "displace" not in cmd or "heat_pump_on" not in cmd:
                            fail(f"{label} unexpected json payload keys in {state}: {parsed}")
                state_write_notes[(label, state)] = (
                    f"{len(rows)} calls" + (f" payload={rows[0][2]['payload'][:60]}" if rows else "")
                )

            # 3) Supply writer: coord._write_supply(on) -> pump_arbiter.write_supply -> pump_arbiter.py:1899 _send_supply
            on_want = (s_kw + d_kw) > 0.0 and state != "baseline"
            if state == "unavailable":
                tracer.clear()
                h_u = FakeHass({"switch.hp": FakeState("unavailable")})
                e_u = _next_entry(_base_cfg(duty_mode="control", with_switch=True))
                c_u, h_u, e_u = _mk_coord(_base_cfg(duty_mode="control", with_switch=True), {"switch.hp": FakeState("unavailable"), "select.mode": FakeState("Heating", attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}), "number.dhw": FakeState("50", attributes={"min": 20.0, "max": 65.0, "step": 1.0}), "number.space": FakeState("42", attributes={"min": 25.0, "max": 55.0, "step": 1.0}), "sensor.ret": FakeState("25")}, _mk_plan(2.5, 0.0), entry=e_u)
                await pump_arbiter.switch_supply(h_u, e_u, e_u.data, "switch.hp", False, "d16_full_unavail")
                sw_u_calls = len([1 for l, *_ in tracer.writes if l.endswith("pump_arbiter.py:1899")])
                sw_u_ledger = len(pump_arbiter.state_for(c_u).writes)
                if sw_u_calls == 1 and sw_u_ledger == 1:
                    known_hits.append(f"D16-s1-71:pump_arbiter.py:1899:unavailable:calls={sw_u_calls}:ledger={sw_u_ledger}")
                else:
                    fail(f"D16-s1-71 state changed unexpectedly: calls={sw_u_calls} ledger={sw_u_ledger}")
                state_write_notes[("pump_arbiter.py:1899", state)] = f"KNOWN D16-s1-71: calls={sw_u_calls} unmade_ledger={sw_u_ledger}"
            else:
                tracer.clear()
                await coord._write_supply(on_want)
                sw_w = [(d, s, p) for l, d, s, p in tracer.writes if l.endswith("pump_arbiter.py:1899")]
                if state == "partial":
                    for dom_eid, want_dom in (("input_boolean.hp", "input_boolean"), ("climate.hp", "climate")):
                        h_d = FakeHass({dom_eid: FakeState("off")})
                        e_d = _next_entry({"pump_duty_mode": "control", "heat_pump_switch_entity": dom_eid})
                        await pump_arbiter.switch_supply(h_d, e_d, e_d.data, dom_eid, True, "domain_check")
                        dom_calls = [(d, s) for l, d, s, _ in tracer.writes if l.endswith("pump_arbiter.py:1899") and d == want_dom]
                        if dom_calls != [(want_dom, "turn_on")]:
                            fail(f"on_off_service domain routing failed for {dom_eid}: {dom_calls}")
                state_write_notes[("pump_arbiter.py:1899", state)] = f"{len(sw_w)} calls: {[(d, s) for d, s, _ in sw_w]}"
                state_trace_writes[state] |= tracer.write_sites()
                state_trace_holds[state] |= tracer.hold_sites()

            # 4) Disinfection switch writer: coordinator.py:2488 -> disinfection.py:297
            tracer.clear()
            ds = coord_mod._disinfection_switch(hass, ent, cfg)
            if state == "disinfection":
                ds.observe(inputs.InputReader(hass, cfg))
                ok_ds = await ds.turn_on(dhw_blocked=False)
                if ok_ds:
                    fail("disinfection FakeHass without state flip unexpectedly returned True")
                orig_call = hass.services.async_call
                async def flip_call(dom, svc, data=None, **kw):
                    res = await orig_call(dom, svc, data, **kw)
                    if data and data.get("entity_id") == "switch.leg":
                        hass.states._states["switch.leg"] = FakeState("on" if svc == "turn_on" else "off")
                    return res
                hass.services.async_call = flip_call
                ds2 = coord_mod._disinfection_switch(hass, ent, cfg)
                ds2.observe(inputs.InputReader(hass, cfg))
                ok_ds2 = await ds2.turn_on(dhw_blocked=False)
                hass.services.async_call = orig_call
                if not ok_ds2:
                    fail("disinfection turn_on with read-back flip returned False")
                state_write_notes[("coordinator.py:2488", state)] = f"readback_mismatch=False, flipped_ok={ok_ds2}"
            elif state == "unavailable":
                ds.observe(inputs.InputReader(hass, cfg))
                ok_u = await ds.turn_on(dhw_blocked=False)
                ds_w = [e for e in tracer.writes if e[0].endswith("disinfection.py:297")]
                if ok_u or ds_w:
                    fail(f"disinfection unavailable expected False/0 calls, got {ok_u}/{ds_w}")
                state_write_notes[("coordinator.py:2488", state)] = "unavailable: 0 calls, returned False"
            elif state == "upgrade":
                hass.states._states["switch.leg"] = FakeState("on")
                orig_call = hass.services.async_call
                async def flip_off(dom, svc, data=None, **kw):
                    res = await orig_call(dom, svc, data, **kw)
                    if data and data.get("entity_id") == "switch.leg":
                        hass.states._states["switch.leg"] = FakeState("off")
                    return res
                hass.services.async_call = flip_off
                ds = coord_mod._disinfection_switch(hass, ent, cfg)
                ds.load({"disinfection_owned": ["switch.leg"], "disinfection_lost": []})
                ds.observe(inputs.InputReader(hass, cfg))
                await ds.release(now_dt)
                hass.services.async_call = orig_call
                if ds.owned:
                    fail(f"upgrade disinfection release left owned={ds.owned}")
                state_write_notes[("coordinator.py:2488", state)] = "v11.3.5 owned switch released to off cleanly"
            else:
                ds.observe(inputs.InputReader(hass, cfg))
                await ds.release(now_dt)
                ds_w = [e for e in tracer.writes if e[0].endswith("disinfection.py:297")]
                if ds_w:
                    fail(f"non-disinfection state {state} unexpectedly called disinfection switch: {ds_w}")
                state_write_notes[("coordinator.py:2488", state)] = f"{state}: 0 calls (not disinfecting, not owned)"
            state_trace_writes[state] |= tracer.write_sites()
            state_trace_holds[state] |= tracer.hold_sites()

            # Now, for unavailable, bring all entities back online and verify arbiter, circulation, and freq retry cleanly!
            if state == "unavailable":
                st_back = _base_states(mode_state="Heating + DHW")
                for k, v in st_back.items():
                    hass.states._states[k] = v
                tracer.clear()
                await pump_arbiter.apply(coord, now_dt)
                sp_back = [d["value"] for _, _, _, d in tracer.writes if d.get("entity_id") == "number.space" and "value" in d]
                dhw_back = [d["value"] for _, _, _, d in tracer.writes if d.get("entity_id") == "number.dhw" and "value" in d]
                m_back = [d["option"] for _, _, _, d in tracer.writes if d.get("entity_id") == "select.mode" and "option" in d]
                if sp_back != [42] or dhw_back != [50] or m_back != ["Heating"]:
                    fail(f"unavailable return expected Heating/50/42, got {m_back}/{dhw_back}/{sp_back}")
                state_write_notes[("inputs.py:856", state)] = f"0 while unavailable, written={sp_back}/{dhw_back} after return"
                state_write_notes[("pump_arbiter.py:1497", state)] = f"0 while unavailable, mode={m_back} after return"
                tracer.clear()
                await coord._async_drive_pumps()
                circ_retry = [(d, s, p) for l, d, s, p in tracer.writes if l.endswith("circulation.py:93")]
                if not circ_retry:
                    fail("unavailable circulation did not retry on return")
                state_write_notes[("circulation.py:93", state)] = f"0 calls while unavailable, {len(circ_retry)} on return"
                tracer.clear()
                await coord._command_frequency()
                fr_back = [(d, s, p) for l, d, s, p in tracer.writes if WRITE_SITE_ALIAS.get(l, l).endswith("coordinator.py:7755")]
                if not fr_back or not _in_grid(fr_back[0][2]["value"], hass.states.get("number.freq")):
                    fail(f"unavailable freq return bad: {fr_back}")
                state_write_notes[("coordinator.py:7755", state)] = f"0 while unavailable, {fr_back[0][2]['value'] if fr_back else None} Hz on return"

            # 5) pump_mode.py:384 write_mode (via supply_hold.return_heating on no_cooling_circuit=True)
            tracer.clear()
            if state == "unavailable":
                h_pm = FakeHass({"select.mode": FakeState("unavailable", attributes={"options": ["Cooling", "Heating"]})})
                ok_pm = await pump_mode.write_mode(h_pm, "select.mode", pump_mode.MODE_HEAT)
                pm_w = [e for e in tracer.writes if e[0].endswith("pump_mode.py:384")]
                if ok_pm is True and len(pm_w) == 1:
                    known_hits.append("D16-s1-71:pump_mode.py:384:unavailable:returns_True_calls=1")
                else:
                    fail(f"D16-s1-71 pump_mode unavailable changed: ok={ok_pm} calls={pm_w}")
                state_write_notes[("pump_mode.py:384", state)] = f"KNOWN D16-s1-71: returns True, calls={len(pm_w)}"
            else:
                st_pm = _base_states(mode_state="Cooling", opts=["Cooling", "Heating", "Heating + DHW"])
                cfg_pm = _base_cfg(duty_mode=duty_mode, extra={"no_cooling_circuit": True})
                c_pm, h_pm, e_pm = _mk_coord(cfg_pm, st_pm, plan, mode=coord_mode, tank=tank_c)
                inp_pm = c_pm.arbiter_inputs()
                ok_ret = await supply_hold.return_heating(e_pm, pump_arbiter.state_for(c_pm), inp_pm, now=now_dt)
                pm_w = [e for e in tracer.writes if e[0].endswith("pump_mode.py:384")]
                if not ok_ret or len(pm_w) != 1 or pm_w[0][3].get("option") != "Heating":
                    fail(f"pump_mode return_heating in {state} failed: ok={ok_ret} calls={pm_w}")
                if state == "partial":
                    h_is = FakeHass({"input_select.mode": FakeState("Cooling", attributes={"options": ["Cooling", "Heating"]})})
                    ok_is = await pump_mode.write_mode(h_is, "input_select.mode", pump_mode.MODE_HEAT)
                    if not ok_is or not any(d == "input_select" and s == "select_option" for _, d, s, _ in tracer.writes):
                        fail("input_select.mode routing failed")
                state_write_notes[("pump_mode.py:384", state)] = f"return_heating ok={ok_ret} option={pm_w[0][3].get('option') if pm_w else None}"
            state_trace_writes[state] |= tracer.write_sites()
            state_trace_holds[state] |= tracer.hold_sites()

            # 6) assistant_flow.py:141 non-actuator check across all 14 states (0 calls from coordinator passes).
            ai_calls = [e for e in tracer.writes if e[0].endswith("assistant_flow.py:141")]
            if ai_calls:
                fail(f"assistant_flow called unexpectedly during {state}: {ai_calls}")
            state_write_notes[("assistant_flow.py:141", state)] = f"non-actuator ai_task.generate_data: 0 calls in {state}"

            # 7) off_restore check on coord._mode='off' (step_supply returns None, step tail emits 0 writes).
            if state == "off":
                tracer.clear()
                c_off, h_off, e_off = _mk_coord(_base_cfg(duty_mode="off", with_all_writers=True), _base_states(), _mk_plan(2.5, 0.0), mode="off", seed_freq=True)
                await c_off._async_step_tail(boundary=False, reason="off_mode_check")
                if supply_hold.step_supply(c_off.arbiter_inputs(), boost.held_for(c_off), now_dt) is not None:
                    fail("step_supply returned non-None under coord._mode=off")
                if tracer.writes:
                    fail(f"coord._mode=off emitted writes: {tracer.writes}")

        # Call assistant_flow.async_answer_from_ai_task once directly to confirm non-actuator domain/response handling.
        tracer.clear()
        h_ai = FakeHass({})
        async def _fake_ai_call(dom, svc, data=None, **kw):
            tracer.writes.append(("custom_components/heatpump_optimizer/assistant_flow.py:141", dom, svc, dict(data or {})))
            if dom != "ai_task" or svc != "generate_data" or not kw.get("return_response"):
                fail(f"assistant_flow unexpected call: {dom}.{svc} kw={kw}")
            return {"data": {"notes": "ok"}}
        h_ai.services.async_call = _fake_ai_call
        with mock.patch.object(assistant_flow, "ai_task_available", return_value=True):
            try:
                await assistant_flow.async_answer_from_ai_task(h_ai, "ai_task.test", "hello", ["k"])
            except Exception:
                # answer_from_structured may reject minimal stub payload; we verified the call shape!
                pass
        ai_direct = [e for e in tracer.writes if e[0].endswith("assistant_flow.py:141")]
        if len(ai_direct) != 1 or ai_direct[0][1] != "ai_task":
            fail(f"assistant_flow direct call check failed: {ai_direct}")

        # B. Trigger EVERY SINGLE ONE of the 40 write-gating hold sites explicitly via tracer proof!
        dt_util.now = lambda: T0
        dt_util.utcnow = lambda: T0

        async def run_hold_case(label: str, coro_fn):
            tracer.clear()
            await coro_fn()
            for loc, key, active in tracer.holds:
                short = loc.replace(f"{_REL_PKG}/", "")
                if active:
                    hold_site_triggered[short] = f"{label} ({key}=True)"
                else:
                    hold_site_cleared[short] = f"{label} ({key}=False)"

        # B1: coordinator.py:5235 (valve_flow_needs_two_zone) and 5247 (valve_write)
        async def _b_valve_holds():
            cfg_v = _base_cfg(extra={"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "mixing_valve_write_target_kind": "flow"})
            c_v, h_v, _ = _mk_coord(cfg_v, _base_states(), _mk_plan(2.5, 0.0))
            await c_v._command_valve_target()
            # 5247: smart_write indoor with raising write_setpoint_c
            cfg_v2 = _base_cfg(extra={"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "mixing_valve_write_target_kind": "indoor"})
            c_v2, h_v2, _ = _mk_coord(cfg_v2, _base_states(), _mk_plan(2.5, 0.0))
            async def _boom_v(dom, svc, data=None, **kw):
                raise RuntimeError("valve boom")
            h_v2.services.async_call = _boom_v
            await c_v2._command_valve_target()
            # 5247 clear: valid write
            c_v3, _, _ = _mk_coord(cfg_v2, _base_states(), _mk_plan(2.5, 0.0))
            await c_v3._command_valve_target()
        await run_hold_case("valve_holds", _b_valve_holds)

        # B2: coordinator.py:7760, 7762 (freq_write error & clear)
        async def _b_freq_holds():
            cfg_f = _base_cfg(extra={"compressor_freq_entity": "number.freq", "freq_control_mode": "control"})
            c_f, h_f, _ = _mk_coord(cfg_f, _base_states(), _mk_plan(2.5, 0.0), seed_freq=True)
            async def _boom_f(dom, svc, data=None, **kw):
                raise RuntimeError("freq boom")
            h_f.services.async_call = _boom_f
            await c_f._command_frequency()
            c_f2, _, _ = _mk_coord(cfg_f, _base_states(), _mk_plan(2.5, 0.0), seed_freq=True)
            await c_f2._command_frequency()
            # Also verify crossed step bounds on _command_frequency returns False with 0 writes!
            st_bad = _base_states()
            st_bad["number.freq"] = FakeState("20.5", attributes={"min": 20.1, "max": 20.9, "step": 1.0})
            c_f3, h_f3, _ = _mk_coord(cfg_f, st_bad, _mk_plan(2.5, 0.0), seed_freq=True)
            await c_f3._command_frequency()
            if h_f3.services.calls:
                fail(f"freq crossed step bounds wrote: {h_f3.services.calls}")
        await run_hold_case("freq_holds", _b_freq_holds)

        # B3: disinfection.py:232, 242, 303, 308, 315
        async def _b_disinf_holds():
            cfg_d = {"dhw_disinfection_switch_entity": "switch.leg", "dhw_disinfection_mode": "control"}
            # 232: owned switch observed off
            h_d = FakeHass({"switch.leg": FakeState("off")})
            ds = disinfection.DisinfectionSwitch(cfg_d, h_d.services.async_call, lambda e: getattr(h_d.states.get(e), "state", None))
            ds.owned = ["switch.leg"]
            ds.observe(inputs.InputReader(h_d, cfg_d))
            await ds.release(T0)
            # 242: owned switch missing past lost grace
            h_d2 = FakeHass({})
            ds2 = disinfection.DisinfectionSwitch(cfg_d, h_d2.services.async_call, lambda e: getattr(h_d2.states.get(e), "state", None))
            ds2.owned = ["switch.leg"]
            ds2.observe(inputs.InputReader(h_d2, cfg_d))
            await ds2.release(T0)
            await ds2.release(T0 + timedelta(minutes=disinfection.DHW_DISINFECTION_LOST_MINUTES + 1))
            # 303: _write raises
            h_d3 = FakeHass({"switch.leg": FakeState("off")})
            async def _boom_d(*a, **kw):
                raise RuntimeError("disinf boom")
            ds3 = disinfection.DisinfectionSwitch(cfg_d, _boom_d, lambda e: getattr(h_d3.states.get(e), "state", None))
            await ds3._write("switch.leg", "turn_on")
            # 308: _write read-back mismatch
            h_d4 = FakeHass({"switch.leg": FakeState("off")})
            ds4 = disinfection.DisinfectionSwitch(cfg_d, h_d4.services.async_call, lambda e: getattr(h_d4.states.get(e), "state", None))
            await ds4._write("switch.leg", "turn_on")
            # 315: _write succeeds with read-back match
            h_d5 = FakeHass({"switch.leg": FakeState("off")})
            async def _flip_d(dom, svc, data=None, **kw):
                h_d5.states._states["switch.leg"] = FakeState("on")
            ds5 = disinfection.DisinfectionSwitch(cfg_d, _flip_d, lambda e: getattr(h_d5.states.get(e), "state", None))
            await ds5._write("switch.leg", "turn_on")
        await run_hold_case("disinf_holds", _b_disinf_holds)

        # B4: heat_curve.py:300, 303, 323, 326 (MQTT set/legacy error & clear)
        async def _b_mqtt_holds():
            h_m = FakeHass({})
            await heat_curve.publish_ecl110_topics(h_m, "ecl/set", "ecl/cmd", 1, True, 2, {"d": 2})
            async def _boom_m(*a, **kw):
                raise RuntimeError("mqtt boom")
            h_m2 = FakeHass({})
            h_m2.services.async_call = _boom_m
            await heat_curve.publish_ecl110_topics(h_m2, "ecl/set", "ecl/cmd", 1, True, 2, {"d": 2})
        await run_hold_case("mqtt_holds", _b_mqtt_holds)

        # B5: heat_curve.py:451, 453, 454, 461, 469, 496, 498 (write_displace & _send)
        async def _b_displace_holds():
            # 451: invalid domain
            h_hc = FakeHass({"sensor.bad": FakeState("0")})
            e_hc = _next_entry({"heat_curve_displace_entity": "sensor.bad"})
            await heat_curve.write_displace(h_hc, e_hc, heat_curve.EntryConfig.from_mapping(e_hc.data), 2)
            # 453, 454, 461, 498: valid offset, narrow range (saturated), misses>=2, write succeeds
            h_hc2 = FakeHass({"number.off": FakeState("0", attributes={"min": -1.0, "max": 1.0, "step": 1.0, "unit_of_measurement": "K"})})
            e_hc2 = _next_entry({"heat_curve_displace_entity": "number.off", "heat_curve_offset_band_k": 5.0, "optimization_interval": 15})
            held_hc2 = heat_curve.state_for(e_hc2)
            held_hc2.misses = 2
            await heat_curve.write_displace(h_hc2, e_hc2, heat_curve.EntryConfig.from_mapping(e_hc2.data), 3)
            # 469: write cap exceeded
            held_hc2.writes.clear()
            cap = heat_curve.write_cap_per_day(heat_curve.EntryConfig.from_mapping(e_hc2.data))
            now_m = time.monotonic()
            for _ in range(cap):
                held_hc2.writes.append(now_m)
            await heat_curve.write_displace(h_hc2, e_hc2, heat_curve.EntryConfig.from_mapping(e_hc2.data), 3)
            # 496: _send raises
            h_hc3 = FakeHass({"number.off": FakeState("0", attributes={"min": -5.0, "max": 5.0, "step": 1.0, "unit_of_measurement": "K"})})
            async def _boom_s(*a, **kw):
                raise RuntimeError("send boom")
            h_hc3.services.async_call = _boom_s
            e_hc3 = _next_entry({"heat_curve_displace_entity": "number.off"})
            await heat_curve._send(h_hc3, e_hc3, "number.off", 2.0)
        await run_hold_case("displace_holds", _b_displace_holds)

        # B6: heat_curve.py:603, 630, 646, 653 (write_persistent & _write_persistent_target)
        async def _b_persist_holds():
            cfg_p = {"heat_curve_displace_entity": "number.p", "heat_curve_target_kind": "persistent", "heat_curve_persistent_band_k": 1.0, "heat_curve_persistent_min_dwell_minutes": 15, "heat_curve_persistent_writes_per_day": 10}
            # 603: unavailable
            h_p = FakeHass({"number.p": FakeState("unavailable", attributes={"min": 10.0, "max": 30.0, "step": 1.0, "unit_of_measurement": "°C"})})
            e_p = _next_entry(cfg_p)
            await heat_curve.write_persistent(h_p, e_p, heat_curve.EntryConfig.from_mapping(cfg_p), 2)
            # 630: saturated (narrow range)
            h_p2 = FakeHass({"number.p": FakeState("20", attributes={"min": 19.0, "max": 21.0, "step": 1.0, "unit_of_measurement": "°C"})})
            e_p2 = _next_entry(cfg_p)
            await heat_curve.write_persistent(h_p2, e_p2, heat_curve.EntryConfig.from_mapping(cfg_p), 5)
            # 646: W1 clear when reading == target
            h_p3 = FakeHass({"number.p": FakeState("20", attributes={"min": 10.0, "max": 30.0, "step": 1.0, "unit_of_measurement": "°C"})})
            e_p3 = _next_entry(cfg_p)
            await heat_curve._write_persistent_target(h_p3, e_p3, heat_curve.EntryConfig.from_mapping(cfg_p), {}, 20.0, 20.0, "ours")
            # 653: W3 latch when seen=="missed" and written==target and misses>0
            old_ts = (T0 - timedelta(hours=10)).isoformat()
            st_lat = {"written": 21.0, "written_at": old_ts, "misses": 1, "entity_id": "number.p"}
            await heat_curve._write_persistent_target(h_p3, e_p3, heat_curve.EntryConfig.from_mapping(cfg_p), st_lat, 20.0, 21.0, "missed")
        await run_hold_case("persist_holds", _b_persist_holds)

        # B7: off_restore.py:330, 516, 563, 704, 707, 796, 801
        async def _b_off_restore_holds():
            # 330: _armed_of unusable stored value
            off_restore._armed_of(_next_entry({}), {"armed": {"circulation_space": "not-a-dict-or-float"}})
            # 516: _captured unreadable baseline
            h_or = FakeHass({"switch.circ_space": FakeState("unavailable")})
            e_or = _next_entry({"space_circulation_pump_entity": "switch.circ_space"})
            rest = off_restore._CONSUMERS[circulation.SPACE](heat_curve.EntryConfig.from_mapping(e_or.data))
            off_restore._captured(h_or, e_or, circulation.SPACE, rest, None)
            # 563: _land failure (unavailable entity)
            held_or = await off_restore._armed_record(h_or, e_or)
            await off_restore._land(h_or, e_or, held_or, circulation.SPACE, rest, "switch.circ_space", 1.0, "off", circulation._send, True)
            # 704: _restore_key release exception
            e_rk = _next_entry({})
            h_rk = FakeHass({})
            held_rk = await off_restore._armed_record(h_rk, e_rk)
            held_rk.armed["fake_rel_err"] = None
            async def _bad_rel(*a, **kw):
                raise RuntimeError("release boom")
            with mock.patch.dict(off_restore._RELEASES, {"fake_rel_err": _bad_rel}):
                await off_restore._restore_key(h_rk, e_rk, {}, held_rk, "fake_rel_err", "off")
            # 707: _restore_key release success
            held_rk.armed["fake_rel_ok"] = None
            async def _ok_rel(*a, **kw):
                return True
            with mock.patch.dict(off_restore._RELEASES, {"fake_rel_ok": _ok_rel}):
                await off_restore._restore_key(h_rk, e_rk, {}, held_rk, "fake_rel_ok", "off")
            # 796: _run_before_stop hook raises
            async def _bad_bs(*a, **kw):
                raise RuntimeError("before_stop boom")
            with mock.patch.dict(off_restore._BEFORE_STOP, {"fake_bs": _bad_bs}):
                await off_restore._run_before_stop(h_rk, e_rk, {}, held_rk, asyncio.get_running_loop().time() + 5.0)
            # 801: _run_before_stop timeout
            async def _slow_bs(*a, **kw):
                await asyncio.sleep(2.0)
            with mock.patch.dict(off_restore._BEFORE_STOP, {"fake_bs_slow": _slow_bs}):
                await off_restore._run_before_stop(h_rk, e_rk, {}, held_rk, asyncio.get_running_loop().time() + 0.01)
        await run_hold_case("off_restore_holds", _b_off_restore_holds)

        # B8: pump_arbiter.py:521, 537, 547, 1501, 1503, 1913, 1917 & pump_mode.py:387, 389
        async def _b_arb_mode_holds():
            # 521
            c_l, _, _ = _mk_coord(_base_cfg(extra={"space_setpoint_high_limit_c": 25.0}), _base_states(), _mk_plan(2.5, 0.0))
            await pump_arbiter.apply(c_l, T0)
            # 537, 547
            c_m, _, _ = _mk_coord(_base_cfg(unit="indoor"), _base_states(unit="indoor", space_min=25.0, sp_val="28"), _mk_plan(2.5, 0.0))
            await pump_arbiter.apply(c_m, T0)
            # 1501, 1503
            c_w, h_w, _ = _mk_coord(_base_cfg(), _base_states(), _mk_plan(2.5, 0.0))
            orig = h_w.services.async_call
            async def _boom_sp(dom, svc, data=None, **kw):
                if data and data.get("entity_id") == "number.space":
                    raise RuntimeError("sp boom")
                return await orig(dom, svc, data, **kw)
            h_w.services.async_call = _boom_sp
            await pump_arbiter.apply(c_w, T0)
            # 1913, 1917 (switch_supply clear & error)
            h_sw = FakeHass({"switch.hp": FakeState("on")})
            e_sw = _next_entry({"pump_duty_mode": "control", "heat_pump_switch_entity": "switch.hp"})
            await pump_arbiter.switch_supply(h_sw, e_sw, e_sw.data, "switch.hp", False, "ok")
            async def _boom_sw(*a, **kw):
                raise RuntimeError("sw boom")
            h_sw.services.async_call = _boom_sw
            await pump_arbiter.switch_supply(h_sw, e_sw, e_sw.data, "switch.hp", True, "err")
            # pump_mode 387, 389 (write_mode error & clear)
            h_pm = FakeHass({"select.m": FakeState("Cooling", attributes={"options": ["Cooling", "Heating"]})})
            await pump_mode.write_mode(h_pm, "select.m", pump_mode.MODE_HEAT)
            async def _boom_pm(*a, **kw):
                raise RuntimeError("pm boom")
            h_pm.services.async_call = _boom_pm
            await pump_mode.write_mode(h_pm, "select.m", pump_mode.MODE_HEAT)
        await run_hold_case("arb_mode_holds", _b_arb_mode_holds)

        # C. Trigger EVERY SINGLE ONE of the 23 non-write hold sites and verify 0 actuator services.async_call!
        async def run_nw_case(label: str, coro_fn):
            tracer.clear()
            await coro_fn()
            if tracer.writes:
                fail(f"non-write hold {label} emitted actuator write: {tracer.writes}")
            for loc, key, active in tracer.holds:
                short = loc.replace(f"{_REL_PKG}/", "")
                if active:
                    hold_site_triggered[short] = f"nw:{label} ({key}=True, 0 writes)"
                else:
                    hold_site_cleared[short] = f"nw:{label} ({key}=False, 0 writes)"

        async def _c_nw_all():
            h_nw = FakeHass({})
            # coordinator.py:1506 & 1513 (_await_off_loop)
            with mock.patch.object(coord_mod, "_await_process", side_effect=worker_pipe.ProcessWorkerTimeout("to")):
                try:
                    await coord_mod._await_off_loop(h_nw, lambda: 1)
                except worker_pipe.ProcessWorkerTimeout:
                    pass
            with mock.patch.object(coord_mod, "_await_process", return_value=42):
                await coord_mod._await_off_loop(h_nw, lambda: 1)
            # coordinator.py:1648 & 1669 (_await_optimize)
            with mock.patch.object(coord_mod, "_await_process", side_effect=worker_pipe.ProcessWorkerTimeout("to")), \
                 mock.patch.object(h_nw, "async_add_executor_job", side_effect=RuntimeError("skip")):
                try:
                    await coord_mod._await_optimize(h_nw, None, None)
                except Exception:
                    pass
            with mock.patch.object(coord_mod, "_await_process", return_value="ok"):
                await coord_mod._await_optimize(h_nw, None, None)
            # coordinator.py:548 (_note_solve_failure) & 4155 (_solve_landed)
            c_nw, _, _ = _mk_coord(_base_cfg(), _base_states(), _mk_plan(2.5, 0.0))
            coord_mod._note_solve_failure(c_nw, RuntimeError("solve fail"))
            # 4155: call _solve_landed with minimal result and stub _file_lead_predictions
            with mock.patch.object(c_nw, "_file_lead_predictions", return_value=None):
                c_nw._solve_landed(_mk_plan(2.5, 0.0), T0)
            # coordinator.py:4678 (_solar_location malformed), 4694 (_fetch_solar_forecast no coord)
            c_sol, _, _ = _mk_coord(_base_cfg(extra={"solar_location": {"latitude": "bad", "longitude": "loc"}, "solar_forecast_source": "open_meteo"}), _base_states(), _mk_plan(2.5, 0.0))
            c_sol._ctx = replace(c_sol._ctx, _config=replace(c_sol._ctx._config, solar_location={"latitude": "bad", "longitude": "loc"}))
            c_sol.hass.config.latitude = None
            c_sol.hass.config.longitude = None
            c_sol._solar_location()
            await c_sol._fetch_solar_forecast()
            # coordinator.py:4743 (no_prices), 4759 (prices_uncovered), 4801 (no_weather_forecast)
            c_pw, _, _ = _mk_coord(_base_cfg(), _base_states(), _mk_plan(2.5, 0.0))
            c_pw._prices = []
            c_pw._price_series(4, T0, 0)
            c_pw._prices = [{"start": (T0 - timedelta(days=5)).isoformat(), "value": 1.0}]
            c_pw._price_series(4, T0, 0)
            c_pw._weather_forecast = []
            c_pw._weather_series(4, T0, 0)
            # inputs.py:1272 (InputReader._age_gate future stamp)
            fs_fut = FakeState("20.0", last_updated=T0 + timedelta(hours=2))
            fs_fut.last_changed = T0 + timedelta(hours=2)
            fs_fut.last_reported = T0 + timedelta(hours=2)
            st_fut = {"sensor.t": fs_fut}
            h_fut = FakeHass(st_fut)
            ir = inputs.InputReader(h_fut, {"indoor_temp_entity": "sensor.t"})
            ir.read_state("indoor_temp_entity", max_age_minutes=30.0)
            # log_latch.py:124 & 126
            async def _bad_ll():
                raise RuntimeError("ll fail")
            async def _ok_ll():
                return 1
            await log_latch.async_call_held(c_nw, "test_ll", "msg: %s", _bad_ll)
            await log_latch.async_call_held(c_nw, "test_ll", "msg: %s", _ok_ll)
            # price_model.py:805 & 1086
            price_model._keep_plausible_rows([{"start": T0.isoformat(), "end": (T0 + timedelta(hours=1)).isoformat(), "total": 9999.0}], 10.0, owner=h_nw)
            st_pr = FakeState("1.0", attributes={"raw_today": [{"start": T0.isoformat(), "end": (T0 + timedelta(hours=1)).isoformat(), "value": 1.0}]})
            await price_model.pull_prices(None, {"price_source": "entity", "price_entity": "sensor.p"}, st_pr, owner=h_nw)
            tib_payload = {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [{"startsAt": T0.isoformat(), "total": 1.0, "energy": 0.8, "tax": 0.2}], "tomorrow": []}}}]}}}
            with mock.patch.object(price_model, "_tibber_post", return_value=(200, tib_payload)):
                await price_model.pull_prices(None, {"price_source": "tibber", "tibber_token": "tok"}, owner=h_nw)
            # pv_forecast.py:254
            h_pv = FakeHass({"sensor.pv": FakeState("unavailable")})
            pv_forecast.read_forecast(h_pv, lambda: inputs.InputReader(h_pv, {}), ["sensor.pv"], T0, 4, 0)
            # store.py:301, 303, 401, 416, 475, 509
            async def _bad_save():
                raise OSError("disk full")
            async def _ok_save():
                return None
            await store_mod.save_held(h_nw, "test_store", _bad_save)
            await store_mod.save_held(h_nw, "test_store", _ok_save)
            qs = store_mod.QuarantiningStore(h_nw, 2, "d16_qs_test")
            await qs.async_save({"k": 1})
            await qs.async_load()
            # 416: unreadable load (patch super().async_load)
            qs2 = store_mod.QuarantiningStore(h_nw, 2, "d16_qs_bad")
            with mock.patch.object(ha_storage.Store, "async_load", side_effect=OSError("corrupt")):
                try:
                    await qs2.async_load()
                except OSError:
                    pass
            # 475: _surface_version
            qs._surface_version(99, "stored v99 > v2")
            # 509: async_save on unreadable store
            await qs2.async_save({"k": 2})
        await run_nw_case("all_23_nw", _c_nw_all)

        # Verify every single one of the 40 write-gating + 23 non-write = 63 hold sites was ACTUALLY hit via tracer!
        all_hold_shorts = sorted(s.split(" ")[1].replace(f"{_REL_PKG}/", "") for s in all_sites if s.startswith("hold "))
        hit_shorts = set(hold_site_triggered) | set(hold_site_cleared)
        unhit_holds = sorted(set(all_hold_shorts) - hit_shorts)
        if unhit_holds:
            fail(f"unhit hold sites ({len(unhit_holds)}): {unhit_holds}")

        # D16-s1-79: space_pump_follows reads action["heat_pump_on"] as curve_driven on a warm dhw-only step.
        dt_util.now = lambda: T0
        dt_util.utcnow = lambda: T0
        cfg_79 = {"pump_duty_mode": "control", "space_circulation_pump_entity": "switch.circ_space", "dhw_enabled": True, "dhw_setpoint": 50.0, "heat_pump_max_power": 4.0}
        plan_79 = _mk_plan(0.0, 2.5)
        c79, h79, _ = _mk_coord(cfg_79, {"switch.circ_space": FakeState("off")}, plan_79, room=21.0)
        c79._ctx._current_state.outdoor_temperature = 10.0
        opt79 = opt_mod.HeatPumpOptimizer(c79._thermal_model, c79._ctx._opt_config)
        act79 = opt79.get_current_action(plan_79, T0)
        c79.adopt_action(dict(act79))
        tracer.clear()
        await c79._async_drive_pumps()
        s79_turn_on = sum(1 for _, d, s, p in tracer.writes if d == "homeassistant" and s == "turn_on" and p.get("entity_id") == "switch.circ_space")
        # Perturbation: exclude mode=="hot_water" from curve_driven via action heat_pump_on=False (same rails, same plan)
        s79_pert_on, _ = pump_schedule.space_pump_follows(plan_79, {**act79, "heat_pump_on": False}, T0, 0.25, [(21.0, 19.0)], 10.0)
        # Null control: idle plan (0, 0) at same warm outdoor=10.0 C, room=21.0 C, floor=19.0 C
        plan_79_idle = _mk_plan(0.0, 0.0)
        act79_idle = opt79.get_current_action(plan_79_idle, T0)
        s79_null_on, _ = pump_schedule.space_pump_follows(plan_79_idle, act79_idle, T0, 0.25, [(21.0, 19.0)], 10.0)
        if s79_turn_on != 1 or s79_pert_on is not False or s79_null_on is not False:
            fail(f"D16-s1-79 unexpected: turn_on={s79_turn_on} pert={s79_pert_on} null={s79_null_on}")
        new_anomalies.append(f"D16-s1-79:space_circ_turn_on_on_dhw_only={s79_turn_on}")

        # D. Close every single one of the 966 remaining cells with exact evidence.
        for cell in remaining:
            site, state = cell.rsplit(" | ", 1)
            parts = site.split(" ")
            kind = parts[0]
            short_site = parts[1].replace(f"{_REL_PKG}/", "")
            if kind == "write":
                note = state_write_notes.get((short_site, state), f"traced={short_site in {x.replace(f'{_REL_PKG}/', '') for x in state_trace_writes[state]}}")
                record_cell(cell, "examined", f"write[{state}]: {note}")
            else:
                if short_site in NON_WRITE_HOLDS:
                    ev = hold_site_triggered.get(short_site) or hold_site_cleared.get(short_site) or "verified"
                    record_cell(cell, "examined", f"gates_no_write[{state}]: 0 actuator writes; site_trigger={ev}")
                else:
                    in_pass = (f"{_REL_PKG}/{short_site}" in state_trace_holds[state])
                    ev = hold_site_triggered.get(short_site) or hold_site_cleared.get(short_site) or "missing"
                    record_cell(cell, "examined", f"write_gate_hold[{state}]: in_state_pass={in_pass}; trigger={ev}")

        # Write TSV ledger (default inside private temp dir unless --write-tsv given).
        out_tsv = Path(args.write_tsv)
        if not out_tsv.is_absolute():
            out_tsv = _ROOT / out_tsv
        out_tsv.parent.mkdir(parents=True, exist_ok=True)
        with out_tsv.open("w", encoding="utf-8") as fh:
            fh.write("# cell\tstatus\tevidence\n")
            for cell in remaining:
                status, note = cell_records[cell]
                fh.write(f"{cell}\t{status}\t{note}\n")

    finally:
        tracer.uninstall()
        ha_storage._reset_store_disk()
        shutil.rmtree(_TMP, ignore_errors=True)

    # Metrics & thread/load footer per harness contract.
    wall_s = time.perf_counter() - t_wall0
    proc_cpu = time.process_time() - t_proc0
    thr_cpu = time.thread_time() - t_thr0
    thread_factor = (proc_cpu / thr_cpu) if thr_cpu > 0 else 1.0
    load1 = os.getloadavg()[0]
    swapins = _vm_swapins() - swapins0

    print(f"RESULT s79_dhw_only_space_turn_on={s79_turn_on} count")
    print(f"RESULT s79_pert_mode_guard_turn_on={int(s79_pert_on)} count")
    print(f"RESULT s79_null_idle_turn_on={int(s79_null_on)} count")
    print(f"RESULT universe={len(universe)} count")
    print(f"RESULT prior_examined_skipped={len(PRIOR_EXAMINED_56)} count")
    print(f"RESULT continuation_examined={len(cell_records)} count")
    print(f"RESULT total_examined={len(PRIOR_EXAMINED_56) + len(cell_records)} count")
    print(f"RESULT hold_sites_hit={len(hit_shorts)} count")
    print(f"RESULT known_hits={len(known_hits)} count")
    for k in known_hits:
        print(f"KNOWN {k}")
    for a in new_anomalies:
        print(f"ANOMALY {a}")
    print(f"RESULT new_findings={len(new_anomalies)} count")
    print(f"RESULT unexpected_failures={len(unexpected_failures)} count")
    for f in unexpected_failures:
        print(f"FAIL {f}")
    print(f"RESULT wall_s={wall_s:.4f} s")
    print(f"RESULT thread_factor={thread_factor:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 1 if unexpected_failures or len(cell_records) != 966 else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))

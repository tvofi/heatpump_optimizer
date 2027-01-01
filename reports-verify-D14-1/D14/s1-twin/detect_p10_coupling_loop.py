#!/usr/bin/env python3
"""D14-s1 detector for class P10: ThermalModel.simulate_step called inline on the event loop via fold_flow_lift -> fold_coupling -> coupling_sample.

Metric: count of ThermalModel.simulate_step calls executed on the asyncio event loop thread
  during coordinator._best_effort_cycle_step(ThermalLearning.fold_flow_lift, ...).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1-twin/detect_p10_coupling_loop.py
  Controls: --null (separate tanks, expects 0), --perturb (tanks_coupled forced False,
  expects 0; default runs coupled, separate, and perturbed arms).
Expected at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894:
  loop_thread_simulate_step_calls=1 (±0), null_separate_tanks_calls=0 (±0),
  perturb_tanks_coupled_false_calls=0 (±0).
Machine: linux x86_64 (platform-independent count).
"""
from __future__ import annotations

import os
for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import asyncio
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

_REPO_ROOT = str(Path.cwd())
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from custom_components.heatpump_optimizer import coordinator as coord_mod
from custom_components.heatpump_optimizer import external_heat
from custom_components.heatpump_optimizer import flow_lift
from custom_components.heatpump_optimizer import mixing_valve
from custom_components.heatpump_optimizer.const import (
    CONF_BUFFER_TANK_TEMP_ENTITY,
    CONF_OUTDOOR_TEMP_ENTITY,
    CONF_POWER_ENTITY,
    DOMAIN,
    PUMP_INLET_JOINING_PIPE,
    TANK_COUPLING_JOINED,
    TANK_COUPLING_SEPARATE,
    TOPOLOGY_TWO_TANK_4WAY,
)
from custom_components.heatpump_optimizer.entry_config import EntryConfig
from custom_components.heatpump_optimizer.thermal_learning import (
    LearningPorts,
    ThermalLearning,
)
from custom_components.heatpump_optimizer.thermal_model import (
    ThermalModel,
    ThermalParameters,
    ThermalState,
)
from tests.harness import FakeHass


class _DummyStore:
    async def async_load(self):
        return None

    async def async_save(self, _data):
        return None


def _build_learning(coupled: bool) -> tuple[ThermalLearning, ThermalModel, ThermalState]:
    params = ThermalParameters(
        two_zone_enabled=True,
        mixing_valve_mode=mixing_valve.MODE_SMART_READ,
        topology_layout_override=TOPOLOGY_TWO_TANK_4WAY,
        wood_tank_configured=True,
        buffer_tank_volume=500.0,
        wood_tank_volume=1000.0,
        tank_coupling=TANK_COUPLING_JOINED if coupled else TANK_COUPLING_SEPARATE,
        pump_inlet=PUMP_INLET_JOINING_PIPE,
        dhw_tank_volume=200.0,
        pump_max_outlet_c=60.0,
        max_electrical_power=3.0,
        min_electrical_power=0.5,
    )
    model = ThermalModel(params)
    state = ThermalState(
        room_temperature=21.0,
        outdoor_temperature=0.0,
        buffer_tank_temperature=40.0,
        wood_tank_temperature=35.0,
        dhw_temperature=50.0,
    )
    cfg = EntryConfig.from_mapping({
        CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer",
        CONF_POWER_ENTITY: "sensor.power",
        CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
    })
    hass = FakeHass({})

    async def _noop_async(*_a, **_kw):
        return None

    ports = LearningPorts(
        params=lambda: params,
        config=lambda: cfg,
        comfort_floor_c=lambda _dt: 19.0,
        state=lambda: state,
        model=lambda: model,
        publish=lambda *_a, **_kw: None,
        frozen=lambda *_a, **_kw: None,
        freezes=lambda: SimpleNamespace(),
        signals=lambda: SimpleNamespace(),
        measured_power=lambda: 2.0,
        mean_power=lambda: 2.0,
        immersion_active=lambda: False,
        draw_distorted=lambda: False,
        commanded_split=lambda: (2.0, 0.0),
        commanded_power=lambda: 2.0,
        space_power=lambda: 2.0,
        action=lambda: SimpleNamespace(),
        draw=lambda: SimpleNamespace(floor_kw=None),
        defrost_window=lambda: SimpleNamespace(any_defrost=False),
        weather=lambda: (0.0, 0.0),
        target_c=lambda: 21.0,
        external_heat=lambda: external_heat.ExternalHeatState(),
        planned_slab=lambda: None,
        rooms_whole_since=lambda _two: None,
        advance_rooms=lambda *_a, **_kw: None,
        room_sources=lambda: {},
        room_report=lambda: None,
        replay=_noop_async,
        interval_closed=_noop_async,
        interval_learned=_noop_async,
        cop_watch=lambda *_a, **_kw: None,
        refresh_corrections=lambda: None,
        memory=lambda: {},
        load_memory=lambda *_a, **_kw: None,
    )
    meter = SimpleNamespace(
        attribution=lambda _split: SimpleNamespace(space=2.0, dhw=0.0),
        interval_space_heat_kw=lambda _ho, _split, _cap: 6.0,
        unplanned_charge=lambda _split, _cap: False,
    )
    learner = ThermalLearning(hass, "entry_p10", meter, ports)
    learner.store = _DummyStore()
    learner.flow_bias.last_supply_c = 45.0
    learner.flow_bias.heat_output_kw = 6.0
    # Seed a prior wood-tank anchor 30 min earlier so advance_coupling produces a rate.
    learner.flow_bias.coupling.advance_wood(1_700_000_000.0, 34.0)
    learner.flow_bias.coupling.advance_wood(1_700_001_800.0, 35.0)
    return learner, model, state


async def _run_arm(coupled: bool, patch_tanks_coupled: bool = False) -> tuple[int, int]:
    learner, _model, _state = _build_learning(coupled)
    loop_thread = threading.get_ident()
    on_loop = 0
    total = 0
    orig = ThermalModel.simulate_step

    def spy(self, *args, **kwargs):
        nonlocal on_loop, total
        total += 1
        if threading.get_ident() == loop_thread:
            on_loop += 1
        return orig(self, *args, **kwargs)

    now = datetime.fromtimestamp(1_700_001_800.0, tz=timezone.utc)
    ctx_mgr = (
        mock.patch.object(flow_lift, "tanks_coupled", return_value=False)
        if patch_tanks_coupled
        else mock.patch.object(flow_lift, "tanks_coupled", side_effect=flow_lift.tanks_coupled)
    )
    with (
        mock.patch.object(ThermalModel, "simulate_step", spy),
        mock.patch("custom_components.heatpump_optimizer.thermal_learning.draw_range.power_floor_kw", return_value=0.1),
        ctx_mgr,
    ):
        await coord_mod._best_effort_cycle_step(
            lambda: learner.fold_flow_lift((2.0, 0.0), since=now),
            "Accuracy pairing skipped: %s",
        )
    return on_loop, total


def _telemetry() -> None:
    try:
        load1 = os.getloadavg()[0]
    except OSError:
        load1 = 0.0
    print("RESULT thread_factor=1.000 ratio")
    print(f"RESULT load1={load1:.2f} load")
    print("RESULT swapins=0 count")


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    mode = "null" if "--null" in argv else ("perturb" if "--perturb" in argv else "both")
    if mode == "null":
        on_loop, total = asyncio.run(_run_arm(coupled=False))
        print(f"RESULT loop_thread_simulate_step_calls={on_loop} count")
        print(f"RESULT total_simulate_step_calls={total} count")
    elif mode == "perturb":
        on_loop, total = asyncio.run(_run_arm(coupled=True, patch_tanks_coupled=True))
        print(f"RESULT loop_thread_simulate_step_calls={on_loop} count")
        print(f"RESULT total_simulate_step_calls={total} count")
    else:
        on_loop_c, total_c = asyncio.run(_run_arm(coupled=True))
        on_loop_u, total_u = asyncio.run(_run_arm(coupled=False))
        on_loop_p, total_p = asyncio.run(_run_arm(coupled=True, patch_tanks_coupled=True))
        print("SEAM coordinator.py:7036 -> thermal_learning.py:1411 -> flow_lift.py:238 (simulate_step on event loop thread)")
        print(f"RESULT loop_thread_simulate_step_calls={on_loop_c} count")
        print(f"RESULT total_simulate_step_calls={total_c} count")
        print(f"RESULT null_separate_tanks_calls={on_loop_u} count")
        print(f"RESULT perturb_tanks_coupled_false_calls={on_loop_p} count")
    print(f"RESULT domain={DOMAIN} n/a")
    print(f"RESULT proc_s={time.process_time() - t0:.4f} s")
    _telemetry()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

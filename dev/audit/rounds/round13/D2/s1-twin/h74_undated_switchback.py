#!/usr/bin/env python3
"""D2-s1-74: Undated DHW->heat transition in ModeDwell.observe attributes 100% to space.

Metric: attributed_space_kw over an undated switch-back interval (t0=DHW -> t1=heat,
mode_changed_at=None, power=3.0 kW, plan_split=(0.0, 2.0), DHW tank +2.0 K).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s1-twin/h74_undated_switchback.py
Expected (baseline): attributed_space_kw = 3.0000 kW on all 5 layouts (+0.3603 K slab delta vs t1-anchored on no_valve); tolerance ±1e-3 kW.
Perturbation: set mode_changed_at = t1 -> attributed_space_kw drops to 0.0000 kW.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64-4cpu
"""
import os

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import asyncio
import sys
import time
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, ".")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from homeassistant.util import dt as dt_util
from tests.harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import draw_range, heat_energy
from heatpump_optimizer.const import (
    CONF_BUFFER_TANK_TEMP_ENTITY,
    CONF_DHW_TEMP_ENTITY,
    CONF_FLOOR_RETURN_TEMP_ENTITY,
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_INDOOR_TEMP_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_MIXING_VALVE_MODE,
    CONF_OUTDOOR_TEMP_ENTITY,
    CONF_POWER_ENTITY,
    TOPOLOGY_NO_VALVE,
    TOPOLOGY_SINGLE_TANK_VALVE,
    TOPOLOGY_SLAB_SHUNT,
    TOPOLOGY_TWO_TANK_4WAY,
    TOPOLOGY_VALVE_UPPER_DIRECT_SLAB,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _ctx_of
from heatpump_optimizer.pump_mode import MODE_DHW, ModeCapability
from heatpump_optimizer.pump_signals import MODE_SOURCE_LIVE, PumpSignals

LAYOUTS = (
    TOPOLOGY_NO_VALVE,
    TOPOLOGY_SINGLE_TANK_VALVE,
    TOPOLOGY_SLAB_SHUNT,
    TOPOLOGY_TWO_TANK_4WAY,
    TOPOLOGY_VALVE_UPPER_DIRECT_SLAB,
)
MODE_OPTIONS = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling"]


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        return 0
    return 0


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def _make_state(val: str, attrs: dict, updated: datetime, changed: datetime) -> FakeState:
    st = FakeState(val, attributes=attrs, last_updated=updated, last_reported=updated)
    st.last_changed = changed
    return st


async def _run_layout(layout: str, anchor_at_t1: bool) -> dict:
    t0 = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
    t1 = t0 + timedelta(minutes=15)
    cfg = {
        CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.floor_return",
        CONF_DHW_TEMP_ENTITY: "sensor.dhw",
        CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer",
        CONF_POWER_ENTITY: "sensor.power",
        CONF_HEAT_PUMP_MODE_ENTITY: "select.pump_mode",
        CONF_MIXING_VALVE_MODE: "none" if layout == TOPOLOGY_NO_VALVE else "manual",
        "dhw_enabled": True,
        "dhw_tank_volume": 200.0,
        "buffer_tank_volume": 300.0,
        "two_zone_enabled": layout in (TOPOLOGY_TWO_TANK_4WAY, TOPOLOGY_VALVE_UPPER_DIRECT_SLAB),
        "upper_floor_emitter": "radiators" if layout == TOPOLOGY_VALVE_UPPER_DIRECT_SLAB else "floor",
        "lower_floor_emitter": "floor",
        "topology_layout_override": layout,
    }
    if layout in (TOPOLOGY_TWO_TANK_4WAY, TOPOLOGY_VALVE_UPPER_DIRECT_SLAB):
        cfg[CONF_LOWER_FLOOR_TEMP_ENTITY] = "sensor.lower"
    if layout == TOPOLOGY_TWO_TANK_4WAY:
        cfg["wood_tank_top_entity"] = "sensor.wood_top"

    hass = FakeHass({})
    for eid, val, attrs in (
        ("sensor.indoor", "20.0", {"unit_of_measurement": "°C"}),
        ("sensor.lower", "20.0", {"unit_of_measurement": "°C"}),
        ("sensor.outdoor", "-5.0", {"unit_of_measurement": "°C"}),
        ("sensor.floor_return", "unavailable", {"unit_of_measurement": "°C"}),
        ("sensor.dhw", "50.0", {"unit_of_measurement": "°C"}),
        ("sensor.buffer", "42.0", {"unit_of_measurement": "°C"}),
        ("sensor.wood_top", "48.0", {"unit_of_measurement": "°C"}),
        ("sensor.power", "3.0", {"unit_of_measurement": "kW"}),
        ("select.pump_mode", "DHW (Hot Water)", {"options": MODE_OPTIONS}),
    ):
        hass.states.set(eid, _make_state(val, attrs, t0, t0))

    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    orig_now, orig_utcnow = dt_util.now, dt_util.utcnow
    observe_calls = 0
    orig_observe = heat_energy.ModeDwell.observe

    def spy_observe(self, at, duty, changed_at):
        nonlocal observe_calls
        observe_calls += 1
        # Simulate missing mode_changed_at when anchor_at_t1 is False (e.g. undated state restore / entity without last_changed)
        return orig_observe(self, at, duty, (t1 if anchor_at_t1 else None))

    try:
        with mock.patch.object(heat_energy.ModeDwell, "observe", spy_observe):
            dt_util.now = lambda: t0
            dt_util.utcnow = lambda: t0
            init_st = replace(
                _ctx_of(coord)._current_state,
                slab_temperature=23.0,
                room_temperature=20.0,
                lower_floor_temperature=20.0,
            )
            _ctx_of(coord).publish(coord, init_st)
            coord._pump_signals = PumpSignals(
                mode=ModeCapability(key=MODE_DHW, space_heat=False, dhw=True, cooling=False, label="DHW"),
                mode_observed=True,
                mode_source=MODE_SOURCE_LIVE,
                mode_changed_at=None if not anchor_at_t1 else t0,
            )
            coord._pipeline.hub.action = {"power_kw": 0.0, "dhw_power_kw": 2.0}
            coord.slab_keep.noted = ({"slab_c": 23.0}, t0 - timedelta(minutes=15))
            coord._learned._last_house_sample = init_st
            coord._learned._last_house_sample_time = t0 - timedelta(minutes=15)
            await coord._update_current_state()
            s0 = float(_ctx_of(coord)._current_state.slab_temperature)

            hass.states.set("sensor.dhw", _make_state("52.0", {"unit_of_measurement": "°C"}, t1, t1))
            hass.states.set(
                "select.pump_mode",
                _make_state("Heating", {"options": MODE_OPTIONS}, t1, t1),
            )
            dt_util.now = lambda: t1
            dt_util.utcnow = lambda: t1
            await coord._update_current_state()
            s1 = float(_ctx_of(coord)._current_state.slab_temperature)

            split = heat_energy.meter_of(coord).slab_space_split(
                (0.0, 2.0),
                space_heat=True,
                mode_observed=True,
                capacity_kwh_per_c=_ctx_of(coord)._thermal_params.dhw_store.capacity_kwh_per_c,
            )
            kw = draw_range.space_draw_kw(
                None, 3.0, (split.space, split.dhw), shared=False, space_served=split.served
            )
    finally:
        dt_util.now, dt_util.utcnow = orig_now, orig_utcnow

    return {
        "observe_calls": observe_calls,
        "split": split,
        "kw": float(kw),
        "s0": s0,
        "s1": s1,
        "delta_slab": s1 - s0,
    }


async def _run_all() -> None:
    t0_proc, t0_thr = time.process_time(), time.thread_time()
    sw0 = _swapins()
    total_calls = 0
    base_kws = []
    pert_kws = []
    no_valve_phantom = 0.0
    for layout in LAYOUTS:
        base = await _run_layout(layout, anchor_at_t1=False)
        pert = await _run_layout(layout, anchor_at_t1=True)
        total_calls += base["observe_calls"] + pert["observe_calls"]
        base_kws.append(base["kw"])
        pert_kws.append(pert["kw"])
        if layout == TOPOLOGY_NO_VALVE:
            no_valve_phantom = base["s1"] - pert["s1"]
        print(
            f"  {layout:24s} | undated: kw={base['kw']:.2f} split=({base['split'].space:.3f},{base['split'].dhw:.3f},{base['split'].served}) "
            f"slab={base['s0']:.4f}->{base['s1']:.4f} | "
            f"t1-anchored: kw={pert['kw']:.2f} split=({pert['split'].space:.3f},{pert['split'].dhw:.3f},{pert['split'].served}) "
            f"slab={pert['s0']:.4f}->{pert['s1']:.4f}"
        )

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-12)
    tf = dt_proc / dt_thr
    sw = max(0, _swapins() - sw0)

    print(f"RESULT mode_dwell_observe_calls={total_calls} count")
    print(f"RESULT attributed_space_kw={min(base_kws):.4f} kW")
    print(f"RESULT pert_t1_attributed_space_kw={max(pert_kws):.4f} kW")
    print(f"RESULT no_valve_phantom_slab_k={no_valve_phantom:.4f} K")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={sw} count")


if __name__ == "__main__":
    asyncio.run(_run_all())

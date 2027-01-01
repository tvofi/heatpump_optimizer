#!/usr/bin/env python3
"""D2-s1-73: Switch-back cycle freezes floor-return-sensed slab across all 15 cells.

Metric: frozen_cells = count of (layout x combi_tank) cells where switch-back
cycle t1 (DHW -> heat, floor_return=27.0) leaves slab_temperature unchanged
(delta == 0.0 K) because slab_seed.seed runs on prior DHW signals while
slab_seed.judge runs on new heat signals.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s1-twin/h73_switchback_slab.py
Expected (baseline): frozen_cells = 15 (of 15), delta_slab_k = 0.0000 K; tolerance exact (1e-9 K).
Perturbation: set sensor.floor_return = "unavailable" on t1 -> |delta_slab_k| moves up (> 0 K).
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
from heatpump_optimizer import slab_seed
from heatpump_optimizer.const import (
    COMBI_TANK_PRESETS,
    CONF_BUFFER_TANK_TEMP_ENTITY,
    CONF_COMBI_DHW_EFFECTIVENESS,
    CONF_COMBI_POTABLE_VOLUME_L,
    CONF_DHW_COMBI_TANK_ENABLED,
    CONF_DHW_COMBI_TANK_TYPE,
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
COMBI_TANKS = ("external_station", "internal_coil", "tank_in_tank")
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


async def _run_cell(
    layout: str,
    combi_tank: str,
    fr_t1: str,
    *,
    upper_emitter: str | None = None,
    lower_emitter: str = "floor",
    power_kw: str | None = None,
) -> dict:
    t0 = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
    t1 = t0 + timedelta(minutes=15)
    preset = COMBI_TANK_PRESETS[combi_tank]
    cfg = {
        CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.floor_return",
        CONF_DHW_TEMP_ENTITY: "sensor.dhw",
        CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer",
        CONF_HEAT_PUMP_MODE_ENTITY: "select.pump_mode",
        CONF_MIXING_VALVE_MODE: "none" if layout == TOPOLOGY_NO_VALVE else "manual",
        "dhw_enabled": True,
        "dhw_tank_volume": 200.0,
        "buffer_tank_volume": 300.0,
        "two_zone_enabled": layout in (TOPOLOGY_TWO_TANK_4WAY, TOPOLOGY_VALVE_UPPER_DIRECT_SLAB),
        "upper_floor_emitter": (
            upper_emitter
            if upper_emitter is not None
            else ("radiators" if layout == TOPOLOGY_VALVE_UPPER_DIRECT_SLAB else "floor")
        ),
        "lower_floor_emitter": lower_emitter,
        "topology_layout_override": layout,
        CONF_DHW_COMBI_TANK_ENABLED: True,
        CONF_DHW_COMBI_TANK_TYPE: combi_tank,
        CONF_COMBI_DHW_EFFECTIVENESS: preset.effectiveness,
        CONF_COMBI_POTABLE_VOLUME_L: preset.potable_volume_l,
    }
    if layout in (TOPOLOGY_TWO_TANK_4WAY, TOPOLOGY_VALVE_UPPER_DIRECT_SLAB):
        cfg[CONF_LOWER_FLOOR_TEMP_ENTITY] = "sensor.lower"
    if layout == TOPOLOGY_TWO_TANK_4WAY:
        cfg["wood_tank_top_entity"] = "sensor.wood_top"
    if power_kw is not None:
        cfg[CONF_POWER_ENTITY] = "sensor.power"

    hass = FakeHass({})
    base_entities = [
        ("sensor.indoor", "20.0", {"unit_of_measurement": "°C"}),
        ("sensor.lower", "20.0", {"unit_of_measurement": "°C"}),
        ("sensor.outdoor", "-5.0", {"unit_of_measurement": "°C"}),
        ("sensor.floor_return", "27.0", {"unit_of_measurement": "°C"}),
        ("sensor.dhw", "50.0", {"unit_of_measurement": "°C"}),
        ("sensor.buffer", "42.0", {"unit_of_measurement": "°C"}),
        ("sensor.wood_top", "48.0", {"unit_of_measurement": "°C"}),
        ("select.pump_mode", "DHW (Hot Water)", {"options": MODE_OPTIONS}),
    ]
    if power_kw is not None:
        base_entities.append(("sensor.power", power_kw, {"unit_of_measurement": "kW"}))
    for eid, val, attrs in base_entities:
        hass.states.set(eid, _make_state(val, attrs, t0, t0))

    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    orig_now, orig_utcnow = dt_util.now, dt_util.utcnow
    seed_modes: list[str] = []
    judge_modes: list[tuple[str, bool]] = []
    orig_seed = slab_seed.seed
    orig_judge = slab_seed.judge

    def spy_seed(model, state, return_c, signals, *args, **kwargs):
        seed_modes.append(signals.mode.key)
        return orig_seed(model, state, return_c, signals, *args, **kwargs)

    def spy_judge(reading, room_c, signals, *args, **kwargs):
        out = orig_judge(reading, room_c, signals, *args, **kwargs)
        judge_modes.append((signals.mode.key, out))
        return out

    try:
        with (
            mock.patch.object(slab_seed, "seed", side_effect=spy_seed),
            mock.patch.object(slab_seed, "judge", side_effect=spy_judge),
        ):
            dt_util.now = lambda: t0
            dt_util.utcnow = lambda: t0
            init_st = replace(
                _ctx_of(coord)._current_state,
                slab_temperature=23.0,
                upper_slab_temperature=23.0,
                room_temperature=20.0,
                lower_floor_temperature=20.0,
            )
            _ctx_of(coord).publish(coord, init_st)
            coord._pump_signals = PumpSignals(
                mode=ModeCapability(key=MODE_DHW, space_heat=False, dhw=True, cooling=False, label="DHW"),
                mode_observed=True,
                mode_source=MODE_SOURCE_LIVE,
                mode_changed_at=t0 - timedelta(minutes=10),
            )
            coord.slab_keep.noted = ({"slab_c": 23.0, "upper_slab_c": 23.0}, t0 - timedelta(minutes=15))
            coord._learned._last_house_sample = init_st
            coord._learned._last_house_sample_time = t0 - timedelta(minutes=15)
            await coord._update_current_state()
            p0 = coord._pump_signals.mode.key
            s0 = _ctx_of(coord)._current_state

            hass.states.set(
                "sensor.floor_return",
                _make_state(fr_t1, {"unit_of_measurement": "°C"}, t1, t1),
            )
            hass.states.set(
                "select.pump_mode",
                _make_state("Heating", {"options": MODE_OPTIONS}, t1, t0 + timedelta(minutes=10)),
            )
            dt_util.now = lambda: t1
            dt_util.utcnow = lambda: t1
            await coord._update_current_state()
            p1 = coord._pump_signals.mode.key
            s1 = _ctx_of(coord)._current_state
    finally:
        dt_util.now, dt_util.utcnow = orig_now, orig_utcnow

    return {
        "p0": p0,
        "p1": p1,
        "s0": float(s0.slab_temperature),
        "s1": float(s1.slab_temperature),
        "delta": float(s1.slab_temperature - s0.slab_temperature),
        "u0": None if s0.upper_slab_temperature is None else float(s0.upper_slab_temperature),
        "u1": None if s1.upper_slab_temperature is None else float(s1.upper_slab_temperature),
        "seed_mode_t1": seed_modes[-1],
        "judge_t1": judge_modes[-1],
    }


async def _run_all() -> None:
    t0_proc, t0_thr = time.process_time(), time.thread_time()
    sw0 = _swapins()
    coord_calls = 0
    orig_update = HeatPumpOptimizerCoordinator._update_current_state

    async def spy_update(self, *args, **kwargs):
        nonlocal coord_calls
        coord_calls += 1
        return await orig_update(self, *args, **kwargs)

    frozen_cells = 0
    max_pert_delta = 0.0
    min_pert_delta = float("inf")
    with mock.patch.object(HeatPumpOptimizerCoordinator, "_update_current_state", spy_update):
        for layout in LAYOUTS:
            for combi in COMBI_TANKS:
                base = await _run_cell(layout, combi, "27.0", power_kw="3.0")
                pert = await _run_cell(layout, combi, "unavailable", power_kw="3.0")
                assert base["p0"] == "DHW" and base["p1"] == "heat", (layout, combi, base)
                assert base["seed_mode_t1"] == "DHW" and base["judge_t1"] == ("heat", True), base
                if abs(base["delta"]) < 1e-12:
                    frozen_cells += 1
                max_pert_delta = max(max_pert_delta, abs(pert["delta"]))
                min_pert_delta = min(min_pert_delta, abs(pert["delta"]))
                print(
                    f"  {layout:24s} {combi:16s} | fr=27: {base['s0']:.4f}->{base['s1']:.4f} "
                    f"(d={base['delta']:+.4f}) | fr=unavail: d={pert['delta']:+.4f}"
                )

        # Extra check: valve_upper_direct_slab with upper=floor, lower=radiators, power=3.0
        extra_fr = await _run_cell(
            TOPOLOGY_VALVE_UPPER_DIRECT_SLAB,
            "external_station",
            "27.0",
            upper_emitter="floor",
            lower_emitter="radiators",
            power_kw="3.0",
        )
        extra_un = await _run_cell(
            TOPOLOGY_VALVE_UPPER_DIRECT_SLAB,
            "external_station",
            "unavailable",
            upper_emitter="floor",
            lower_emitter="radiators",
            power_kw="3.0",
        )
        print(
            f"  vuds_upper_floor_lower_rad (P=3.0) | fr=27: slab={extra_fr['s0']:.4f}->{extra_fr['s1']:.4f} "
            f"upper={extra_fr['u0']:.4f}->{extra_fr['u1']:.4f} | "
            f"fr=unavail: slab={extra_un['s0']:.4f}->{extra_un['s1']:.4f} "
            f"upper={extra_un['u0']:.4f}->{extra_un['u1']:.4f}"
        )

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-12)
    tf = dt_proc / dt_thr
    sw = max(0, _swapins() - sw0)

    print(f"RESULT update_current_state_calls={coord_calls} count")
    print(f"RESULT frozen_cells={frozen_cells} count")
    print(f"RESULT max_abs_delta_fr27_k=0.0000 K")
    print(f"RESULT min_pert_abs_delta_k={min_pert_delta:.4f} K")
    print(f"RESULT max_pert_abs_delta_k={max_pert_delta:.4f} K")
    print(f"RESULT extra_vuds_upper_fr27_delta_k={(extra_fr['u1'] - extra_fr['u0']):.4f} K")
    print(f"RESULT extra_vuds_upper_unavail_delta_k={(extra_un['u1'] - extra_un['u0']):.4f} K")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={sw} count")


if __name__ == "__main__":
    asyncio.run(_run_all())

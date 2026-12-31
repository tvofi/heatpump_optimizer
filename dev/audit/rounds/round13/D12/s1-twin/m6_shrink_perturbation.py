#!/usr/bin/env python3
"""D12.M6 shrink-perturbation harness: drop one subsystem/sensor from a rich plant.

Metric: count of shrink perturbations (out of 11: 5 subsystem drops + 6 single-sensor
drops) that fail to move the coordinator/topology/entity/plan state or raise an error,
plus per-shrink deltas across slots, edges, plant parts, entity diffs, and plan kWh.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1-twin/m6_shrink_perturbation.py
Expected: shrink_crashes=0, unmoved_shrinks=0, dhw_off_leaked_active=1 (baseline)
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64, 4 vCPU, Python 3.14 (venv-ci)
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

import asyncio  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[6]
for _p in (str(ROOT / "tests" / "hastub"), str(ROOT / "tests"), str(ROOT / "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import golden  # noqa: E402
import generality_matrix as gm  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from profiles import prices, solve_inputs, weather  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    binary_sensor,
    button,
    climate,
    const,
    datetime as dt_mod,
    sensor,
    switch,
    topology,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel,
    ThermalParameters,
    ThermalState,
)

START = datetime(2026, 1, 15, 0, 0)
PLATFORMS = [
    ("sensor", sensor),
    ("binary_sensor", binary_sensor),
    ("climate", climate),
    ("switch", switch),
    ("button", button),
    ("datetime", dt_mod),
]


def _rich_config() -> tuple[dict, dict]:
    cfg = {
        **golden.coordinator_scenarios()["coord_all_features"],
        const.CONF_TWO_ZONE_MODE: "on",
        **gm.TWO_ZONE_KEYS,
        const.CONF_MIXING_VALVE_MODE: "smart_write",
        const.CONF_MIXING_VALVE_WRITE_ENTITY: "number.valve_write",
        const.CONF_BUFFER_TANK_VOLUME: 500.0,
        const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer",
        const.CONF_WOOD_FURNACE_ENABLED: True,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
        const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bottom",
        const.CONF_DHW_WOOD_COIL_ENABLED: True,
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_PV_PRODUCTION_ENTITY: "sensor.pv",
        const.CONF_PV_EXPORT_PRICE_ENTITY: "sensor.pv_exp",
        const.CONF_TOPOLOGY_LAYOUT: "two_tank_4way",
        const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp",
        const.CONF_POWER_ENTITY: "sensor.hp_power",
        const.CONF_ENERGY_ENTITY: "sensor.hp_energy",
        const.CONF_HOUSE_POWER_ENTITY: "sensor.house_power",
        const.CONF_INDOOR_HUMIDITY_ENTITY: "sensor.hum",
        const.CONF_MOLD_GUARD_ENABLED: True,
        const.CONF_FUSE_GUARD_ENABLED: True,
        const.CONF_MAIN_FUSE_A: 25.0,
        const.CONF_EXTERNAL_HEAT_ENABLED: True,
        const.CONF_EXTERNAL_HEAT_ENTITY: "binary_sensor.stove",
        const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.valve_out",
        const.CONF_WOOD_PRICE_SEK_M3: 800.0,
    }
    states = {
        "sensor.buffer": FakeState("45.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.wood_top": FakeState("65.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.wood_bottom": FakeState("40.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.dhw": FakeState("52.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.indoor": FakeState("21.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.lower": FakeState("20.5", attributes={"unit_of_measurement": "°C"}),
        "sensor.outdoor": FakeState("-3.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.pv": FakeState("1200.0", attributes={"unit_of_measurement": "W"}),
        "sensor.pv_exp": FakeState("0.4"),
        "sensor.hp_power": FakeState("2500.0", attributes={"unit_of_measurement": "W"}),
        "sensor.hp_energy": FakeState("100.0", attributes={"unit_of_measurement": "kWh"}),
        "sensor.house_power": FakeState("4000.0", attributes={"unit_of_measurement": "W"}),
        "sensor.hum": FakeState("50.0", attributes={"unit_of_measurement": "%"}),
        "sensor.valve_out": FakeState("38.0", attributes={"unit_of_measurement": "°C"}),
        "binary_sensor.stove": FakeState("off"),
        "switch.hp": FakeState("on"),
        "number.valve_write": FakeState(
            "35.0", attributes={"min": 20.0, "max": 60.0, "step": 1.0, "unit_of_measurement": "°C"}
        ),
    }
    return cfg, states


def _snapshot(cfg: dict, states: dict) -> dict:
    hass = FakeHass(states)
    entry = FakeEntry(data=cfg)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    hass.data.setdefault(const.DOMAIN, {})[entry.entry_id] = coord
    coord._prices = [
        {"total": 1.0 + 0.3 * (h % 6), "starts_at": (START + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = [
        {"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": -4.0 + 0.2 * (h % 12), "wind_speed": 3.0, "precipitation": 0.0, "humidity": 80.0}
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [max(0.0, 200.0 * (1 - abs(12 - (h % 24)) / 12.0)) for h in range(48)]
    coord._forecast_arrays()
    data = coord._build_data_dict()
    coord.data = data

    ents = []

    async def _collect():
        for pname, mod in PLATFORMS:
            added = []
            await mod.async_setup_entry(hass, entry, lambda xs, update_before_add=False: added.extend(xs))
            for e in added:
                ents.append((pname, e))

    asyncio.run(_collect())
    ent_state = {}
    for pname, e in ents:
        key = getattr(e, "_key", getattr(e, "unique_id", type(e).__name__))
        ent_state[f"{pname}.{key}"] = (
            getattr(e, "native_value", None),
            getattr(e, "is_on", None),
            getattr(e, "available", None),
            getattr(e, "entity_registry_enabled_default", True),
        )

    p = ThermalParameters.from_config(cfg)
    st = topology.describe_setup(cfg)

    # Short 6h/30m solve to verify plan shrinks cleanly without inventing dropped hardware.
    pr = np.asarray(prices("winter_typical", START), dtype=float)[::2][:12]
    ot, wi, ra, so = [np.asarray(a, dtype=float)[::2][:12] for a in weather("winter_cold", START)]
    oc = OptimizationConfig(horizon_hours=6.0, time_step_minutes=30)
    res = HeatPumpOptimizer(ThermalModel(p), oc).optimize(
        inputs=solve_inputs(
            initial_state=ThermalState(
                room_temperature=21.0,
                slab_temperature=22.0,
                outdoor_temperature=float(ot[0]),
                dhw_temperature=50.0,
                upper_floor_temperature=21.0,
                lower_floor_temperature=21.0,
                buffer_tank_temperature=40.0,
                wood_tank_temperature=45.0 if p.wood_tank_configured else None,
            ),
            prices=pr,
            outdoor_temps=ot,
            wind_speeds=wi,
            precipitation=ra,
            solar_radiation=so,
            start_time=START,
        )
    )
    space_kwh = float(np.asarray(res.power_schedule, dtype=float).sum()) * 0.5
    dhw_arr = np.asarray(res.dhw_power_schedule, dtype=float) if res.dhw_power_schedule is not None else np.array([])
    dhw_kwh = float(dhw_arr.sum()) * 0.5 if dhw_arr.size else 0.0
    adv = topology.rank_sensor_advisor(cfg)
    return {
        "params": p,
        "data": data,
        "slots": [(s["key"], s.get("entity")) for s in st["slots"]],
        "edges": sorted(tuple(e) for e in st["edges"]),
        "parts": sorted(x["id"] for x in st["plant"]["parts"]),
        "entities": ent_state,
        "advisor": [r["key"] for r in adv["candidates"]] if adv else [],
        "space_kwh": round(space_kwh, 3),
        "dhw_kwh": round(dhw_kwh, 3),
        "status": res.status,
    }


def _diff_summary(base: dict, sub: dict) -> tuple[bool, str]:
    slot_diff = len(set(base["slots"]) ^ set(sub["slots"]))
    edge_diff = len(set(base["edges"]) ^ set(sub["edges"]))
    part_diff = len(set(base["parts"]) ^ set(sub["parts"]))
    ent_diff = sum(1 for k in set(base["entities"]) | set(sub["entities"]) if base["entities"].get(k) != sub["entities"].get(k))
    adv_diff = int(base["advisor"] != sub["advisor"])
    kwh_diff = abs(base["space_kwh"] - sub["space_kwh"]) + abs(base["dhw_kwh"] - sub["dhw_kwh"])
    moved = (slot_diff + edge_diff + part_diff + ent_diff + adv_diff) > 0 or kwh_diff > 1e-6
    return moved, (
        f"slot_d={slot_diff} edge_d={edge_diff} part_d={part_diff} "
        f"ent_d={ent_diff} adv_d={adv_diff} kwh_d={kwh_diff:.3f} "
        f"status={sub['status']} dhw_kwh={sub['dhw_kwh']:.3f}"
    )


def _telemetry(t0_cpu: float, t0_thr: float) -> None:
    cpu = time.process_time() - t0_cpu
    thr = time.thread_time() - t0_thr
    tf = cpu / thr if thr > 0 else 1.0
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = 0
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break
    except OSError:
        pass
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


def main() -> int:
    t0_cpu = time.process_time()
    t0_thr = time.thread_time()

    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(START)
    try:
        rich, states = _rich_config()
        base = _snapshot(rich, states)
        # Null control: unshrunk identical copy produces 0 delta.
        ctrl_moved, ctrl_detail = _diff_summary(base, _snapshot(dict(rich), states))
        print(f"DETAIL null_control_moved={ctrl_moved} {ctrl_detail}")

        shrinks = {
            "drop_dhw": {k: v for k, v in rich.items() if k not in ("dhw_tank_volume", "dhw_temp_entity", "dhw_windows", "dhw_wood_coil_enabled")} | {"dhw_enabled": False},
            "drop_wood": {k: v for k, v in rich.items() if k not in ("wood_tank_top_entity", "wood_tank_bottom_entity", "dhw_wood_coil_enabled", "external_heat_entity", "external_heat_detection_enabled")} | {"wood_furnace_enabled": False},
            "drop_pv": {k: v for k, v in rich.items() if k not in ("pv_peak_kw", "pv_export_price", "pv_production_entity", "pv_export_price_entity")} | {"pv_enabled": False},
            "drop_zone": {k: v for k, v in rich.items() if k not in gm.TWO_ZONE_KEYS and k != "lower_floor_temp_entity"} | {"two_zone_mode": "off"},
            "drop_valve": {k: v for k, v in rich.items() if k != "mixing_valve_write_entity"} | {"mixing_valve_mode": "none"},
            "drop_indoor_sensor": {k: v for k, v in rich.items() if k != "indoor_temp_entity"},
            "drop_outdoor_sensor": {k: v for k, v in rich.items() if k != "outdoor_temp_entity"},
            "drop_buffer_sensor": {k: v for k, v in rich.items() if k != "buffer_tank_temp_entity"},
            "drop_dhw_sensor": {k: v for k, v in rich.items() if k != "dhw_temp_entity"},
            "drop_power_sensor": {k: v for k, v in rich.items() if k != "heat_pump_power_entity"},
            "drop_humidity_sensor": {k: v for k, v in rich.items() if k != "indoor_humidity_entity"},
        }

        crashes = 0
        unmoved = 0
        dhw_off_leaked_active = 0
        for name, scfg in shrinks.items():
            try:
                sub = _snapshot(scfg, states)
                moved, detail = _diff_summary(base, sub)
                if not moved:
                    unmoved += 1
                print(f"SHRINK {name:22s} moved={int(moved)} {detail}")
                if name == "drop_dhw":
                    if sub["dhw_kwh"] > 1e-6 or sub["params"].dhw_enabled:
                        crashes += 1
                    if sub["data"].get("dhw_legionella_cycle_active"):
                        dhw_off_leaked_active = 1
            except Exception as exc:
                crashes += 1
                print(f"SHRINK {name:22s} CRASH {type(exc).__name__}: {exc}")

        print(f"RESULT shrink_cases={len(shrinks)} count")
        print(f"RESULT null_control_moved={int(ctrl_moved)} bool")
        print(f"RESULT shrink_crashes={crashes} count")
        print(f"RESULT unmoved_shrinks={unmoved} count")
        print(f"RESULT dhw_off_leaked_active={dhw_off_leaked_active} bool")
        print(f"RESULT rich_status={base['status']} text")
        _telemetry(t0_cpu, t0_thr)
        return 0 if crashes == 0 else 1
    finally:
        dt_util.freeze(None)


if __name__ == "__main__":
    sys.exit(main())

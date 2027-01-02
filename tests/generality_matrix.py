#!/usr/bin/env python3
"""Deterministic all-pairs covering-array runner for decision 0018 generality.

Usage:
    PYTHONPATH=tests/hastub python3 tests/generality_matrix.py
    PYTHONPATH=tests/hastub python3 tests/generality_matrix.py --all
    PYTHONPATH=tests/hastub python3 tests/generality_matrix.py --emit-ledger PATH
    PYTHONPATH=tests/hastub python3 tests/generality_matrix.py --emit-levels-ledger PATH
    PYTHONPATH=tests/hastub python3 tests/generality_matrix.py --self-test

Axes and levels are loaded dynamically from ``tools/audit/enumerate.py`` via
``population_axes``. No axis or level count is hardcoded here.

The generator builds a deterministic pairwise covering array using greedy
in-parameter-order growth with zero randomness. Every vector is executed
against unit conversion, metadata, config-flow validators, and the optimizer
smoke boundary. Expected refusals are asserted explicitly; unexpected refusals,
non-finite outputs, bad unit scaling, or unhandled exceptions fail the run.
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

import argparse  # noqa: E402
import asyncio  # noqa: E402
import contextlib  # noqa: E402
import io  # noqa: E402
import itertools  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from collections.abc import Callable, Mapping  # noqa: E402
from dataclasses import replace  # noqa: E402
from datetime import datetime  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any  # noqa: E402

import numpy as np  # noqa: E402
import voluptuous as vol  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = ROOT / "tests"
CUSTOM_DIR = ROOT / "custom_components"
AUDIT_DIR = ROOT / "tools" / "audit"
PKG_DIR = CUSTOM_DIR / "heatpump_optimizer"
OBJECTIVE_PATH = ROOT / "dev" / "audit" / "config" / "objective.json"

for _p in (str(TESTS_DIR / "hastub"), str(TESTS_DIR), str(CUSTOM_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from harness import FakeEntry, FakeHass, Results  # noqa: E402
from profiles import DT, SOLVE_SHAPES, house, prices, solve_inputs, weather  # noqa: E402

from heatpump_optimizer import (  # noqa: E402
    comfort_band,
    config_flow,
    const,
    entry_config,
    grid_fee,
    heat_curve,
    hybrid_source,
    inputs,
    mixing_valve,
    power_guard,
    presets,
    room_source,
    services,
    topology,
    wood_fuel,
)
from heatpump_optimizer.optimizer import (  # noqa: E402
    HeatPumpOptimizer,
    OptimizationConfig,
)
from heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel,
    ThermalParameters,
    ThermalState,
    default_buffer_cooling_rate,
)

SCRIPT_REL = "tests/generality_matrix.py"
SMOKE_START = datetime(2026, 1, 15, 0, 0)
DEFAULT_HORIZON_H = 1.0
DEFAULT_STEP_MIN = 60
FULL_HORIZON_H = 6.0
FULL_STEP_MIN = 30

# Keys whose presence/value maps an axis name to config dict fields.
OPTION_AXIS_KEYS: dict[str, tuple[str, ...]] = {
    "layout": (const.CONF_TOPOLOGY_LAYOUT,),
    "pump_duty_mode": (const.CONF_PUMP_DUTY_MODE,),
    "compressor_modulation": (const.CONF_COMPRESSOR_MODULATION,),
    "heat_curve_target_kind": (const.CONF_HEAT_CURVE_TARGET_KIND,),
    "mixing_valve_mode": (const.CONF_MIXING_VALVE_MODE,),
    "valve_write_target": (const.CONF_MIXING_VALVE_WRITE_TARGET_KIND,),
    "combi_tank": (const.CONF_COMBI_STORE, const.CONF_DHW_COMBI_TANK_TYPE),
    "two_zone_mode": (const.CONF_TWO_ZONE_MODE,),
    "space_setpoint_unit": (const.CONF_SPACE_SETPOINT_UNIT,),
    "wood_type": (const.CONF_WOOD_TYPE,),
    "wood_packing": (const.CONF_WOOD_PACKING,),
    "price_source": (const.CONF_PRICE_SOURCE,),
    "solar_source": (const.CONF_SOLAR_FORECAST_SOURCE,),
    "grid_fee_mode": (const.CONF_GRID_FEE_MODE,),
    "structure": (const.CONF_BUILDING_STRUCTURE,),
    "foundation": (const.CONF_BUILDING_FOUNDATION,),
    "era": (const.CONF_BUILDING_ERA,),
    "emitter": (const.CONF_UPPER_EMITTER, const.CONF_LOWER_EMITTER),
}

TWO_ZONE_KEYS: dict[str, float] = {
    const.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0,
    const.CONF_LOWER_FLOOR_THERMAL_MASS: 4.5,
    const.CONF_UPPER_FLOOR_HEAT_LOSS: 0.10,
    const.CONF_LOWER_FLOOR_HEAT_LOSS: 0.09,
    const.CONF_INTER_ZONE_TRANSFER: 0.6,
    const.CONF_RADIATOR_POWER_FRACTION: 0.4,
}


def load_population(repo: Path = ROOT) -> tuple[dict[str, list[str]], dict[str, int], dict[str, Any]]:
    """Load axes and totals dynamically from ``tools/audit/enumerate.py``."""
    audit_path = str(repo / "tools" / "audit")
    added = False
    if audit_path not in sys.path:
        sys.path.insert(0, audit_path)
        added = True
    try:
        import enumerate as census  # type: ignore[import-not-found]

        with contextlib.redirect_stderr(io.StringIO()):
            axes, totals = census.population_axes(repo)
    finally:
        if added:
            sys.path.remove(audit_path)
    obj = json.loads((repo / "dev" / "audit" / "config" / "objective.json").read_text())
    return {k: list(v) for k, v in axes.items()}, dict(totals), obj


def generate_covering_array(axes: Mapping[str, list[str]]) -> list[dict[str, str]]:
    """Generate a deterministic pairwise covering array over ``axes``.

    Uses greedy in-parameter-order growth (IPOG). Axes are ordered by
    descending domain size, then name, so output is invariant to dict order.
    """
    if not axes:
        return []
    ordered = sorted(axes.items(), key=lambda item: (-len(item[1]), item[0]))
    names = [name for name, _ in ordered]
    domains = {name: list(vals) for name, vals in ordered}
    for name, vals in domains.items():
        if not vals:
            raise ValueError(f"axis {name!r} has no levels")

    if len(names) == 1:
        return [{names[0]: v} for v in domains[names[0]]]

    # Seed with the Cartesian product of the two largest axes.
    a0, a1 = names[0], names[1]
    rows: list[dict[str, str | None]] = [
        {a0: v0, a1: v1} for v0 in domains[a0] for v1 in domains[a1]
    ]

    for idx in range(2, len(names)):
        axis = names[idx]
        vals = domains[axis]
        prior = names[:idx]

        # Track uncovered pairs (prior_axis, prior_val, val).
        uncovered: set[tuple[str, str, str]] = {
            (p, pv, v) for p in prior for pv in domains[p] for v in vals
        }
        level_use = Counter[str]()

        # Horizontal growth: fill the new axis on every existing row.
        for row in rows:
            best_v = vals[0]
            best_key = (-1, 0, 0)
            for vi, v in enumerate(vals):
                gain = sum(
                    1
                    for p in prior
                    if row.get(p) is not None and (p, row[p], v) in uncovered
                )
                key = (gain, -level_use[v], -vi)
                if key > best_key:
                    best_key = key
                    best_v = v
            row[axis] = best_v
            level_use[best_v] += 1
            for p in prior:
                pv = row.get(p)
                if pv is not None:
                    uncovered.discard((p, pv, best_v))

        # Vertical growth: place remaining pairs into rows with free slots first.
        pending = sorted(uncovered)
        for p, pv, v in pending:
            if (p, pv, v) not in uncovered:
                continue
            placed = False
            for row in rows:
                if row.get(axis) == v and row.get(p) is None:
                    row[p] = pv
                    for q in prior:
                        qv = row.get(q)
                        if qv is not None and q != p:
                            uncovered.discard((q, qv, v))
                    uncovered.discard((p, pv, v))
                    placed = True
                    break
            if not placed:
                new_row: dict[str, str | None] = {name: None for name in prior}
                new_row[p] = pv
                new_row[axis] = v
                rows.append(new_row)
                uncovered.discard((p, pv, v))

        # Greedily complete any None cells left by vertical growth.
        for row in rows:
            if row.get(axis) is None:
                row[axis] = vals[0]
            for p in prior:
                if row.get(p) is None:
                    pvals = domains[p]
                    # Pick the value covering the most still-uncovered pairs for later axes.
                    row[p] = pvals[0]

    # Ensure every axis in every row has a concrete string level.
    result: list[dict[str, str]] = []
    for row in rows:
        concrete = {
            name: (row[name] if row[name] is not None else domains[name][0])
            for name in sorted(domains)
        }
        result.append(concrete)
    return result


def all_expected_pairs(axes: Mapping[str, list[str]]) -> set[tuple[str, str, str, str]]:
    """Return every canonical pair ``(a, x, b, y)`` with ``a < b``."""
    names = sorted(axes)
    pairs: set[tuple[str, str, str, str]] = set()
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            for x in axes[a]:
                for y in axes[b]:
                    pairs.add((a, x, b, y))
    return pairs


def verify_coverage(
    axes: Mapping[str, list[str]], rows: list[Mapping[str, str]]
) -> tuple[set[tuple[str, str]], set[tuple[str, str, str, str]], set[tuple[str, str]], set[tuple[str, str, str, str]]]:
    """Return ``(covered_levels, covered_pairs, missing_levels, missing_pairs)``."""
    names = sorted(axes)
    want_levels = {(a, x) for a in names for x in axes[a]}
    want_pairs = all_expected_pairs(axes)
    got_levels: set[tuple[str, str]] = set()
    got_pairs: set[tuple[str, str, str, str]] = set()
    for row in rows:
        for a in names:
            got_levels.add((a, row[a]))
        for i, a in enumerate(names):
            xa = row[a]
            for b in names[i + 1 :]:
                got_pairs.add((a, xa, b, row[b]))
    return got_levels, got_pairs, want_levels - got_levels, want_pairs - got_pairs


#: The other slots the optimizer commands, and the domain their form offers.
COMMANDED_DOMAINS = {
    "CONF_HEAT_PUMP_MODE_ENTITY": "select", "CONF_HEAT_CURVE_DISPLACE_ENTITY": "number",
    "CONF_VVC_PUMP_ENTITY": "switch", "CONF_SPACE_PUMP_ENTITY": "switch", "CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY": "switch",
}


def _entity_id_for(const_name: str) -> str:
    """Return a domain-appropriate synthetic entity ID for a ``CONF_*`` slot."""
    if const_name == "CONF_HEAT_PUMP_SWITCH_ENTITY":
        return "switch.matrix_pump"
    if const_name == "CONF_DHW_DISINFECTION_SWITCH_ENTITY":
        return "switch.matrix_disinfect"
    if const_name == "CONF_COMPRESSOR_FREQ_ENTITY":
        return "number.matrix_comp_freq"
    if const_name == "CONF_AWAY_PRESENCE_ENTITY":
        return "person.matrix_home"
    if const_name == "CONF_HOLIDAY_CALENDAR_ENTITY":
        return "calendar.matrix_holiday"
    if const_name == "CONF_MIXING_VALVE_WRITE_ENTITY":
        return "number.matrix_valve"
    if const_name == "CONF_SPACE_SETPOINT_ENTITY":
        return "number.matrix_space_sp"
    if const_name == "CONF_DHW_SETPOINT_ENTITY":
        return "number.matrix_dhw_sp"
    slug = const_name.removeprefix("CONF_").removesuffix("_ENTITY").lower()
    return f"{COMMANDED_DOMAINS.get(const_name, 'sensor')}.matrix_{slug}"


def _flow_range_levels(obj_spec: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """Read declared ``flow_range`` levels from ``objective.json``."""
    out: dict[str, dict[str, Any]] = {}
    for entry in obj_spec.get("population", []):
        if entry.get("kind") == "flow_range" and entry.get("axis"):
            out[str(entry["axis"])] = dict(entry.get("levels") or {})
    return out


def combi_store_of(kind: object) -> str:
    """How a tank of this ``COMBI_TANK_PRESETS`` kind is stored: a tank in a tank is its own way, every other kind is layered."""
    return const.COMBI_STORE_TANK_IN_TANK if kind == const.COMBI_STORE_TANK_IN_TANK else const.COMBI_STORE_LAYERED


def row_to_config(
    row: Mapping[str, str], obj_spec: Mapping[str, Any]
) -> dict[str, Any]:
    """Materialize a matrix row into an integration config mapping."""
    cfg: dict[str, Any] = house(two_zone=False, dhw=True)
    cfg.update(
        {
            "name": "Matrix Install",
            const.CONF_TIBBER_TOKEN: "tok-matrix",
            const.CONF_WEATHER_ENTITY: "weather.matrix_home",
            const.CONF_BUILDING_PRESET_ENABLED: True,
            const.CONF_GRID_FEE_RULES: "06:00-08:00 = 0.5",
            const.CONF_GRID_FEE_FIXED: 0.15,
            const.CONF_DHW_LEGIONELLA_ENABLED: True,
            const.CONF_DHW_LEGIONELLA_TEMP: 60.0,
            const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 14,
            const.CONF_DAY_START_HOUR: 7,
            const.CONF_DAY_END_HOUR: 22,
            const.CONF_COMFORT_TEMP_DAY: 21.0,
            const.CONF_COMFORT_TEMP_NIGHT: 19.5,
        }
    )

    for axis, const_names in OPTION_AXIS_KEYS.items():
        if axis not in row:
            continue
        val = row[axis]
        for key in const_names:
            cfg[key] = combi_store_of(val) if key == const.CONF_COMBI_STORE else val

    # Continuous flow-range axes sourced from objective.json.
    ranges = _flow_range_levels(obj_spec)
    if "tank_volume" in row and "tank_volume" in ranges:
        cfg[const.CONF_DHW_TANK_VOLUME] = float(ranges["tank_volume"][row["tank_volume"]])
    if "house_size" in row and "house_size" in ranges:
        hs = ranges["house_size"][row["house_size"]]
        cfg[const.CONF_HEATED_AREA] = float(hs["heated_area_m2"])
        cfg[const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT] = float(hs["heat_loss_kw_per_c"])

    # Two-zone keys follow two_zone_mode so single-zone refusals stay distinct.
    if row.get("two_zone_mode") == const.TWO_ZONE_MODE_ON:
        cfg.update(TWO_ZONE_KEYS)
        if "house_size" in row and "house_size" in ranges:
            hl = float(ranges["house_size"][row["house_size"]]["heat_loss_kw_per_c"])
            cfg[const.CONF_UPPER_FLOOR_HEAT_LOSS] = hl / 2.0
            cfg[const.CONF_LOWER_FLOOR_HEAT_LOSS] = hl / 2.0
    else:
        for k in TWO_ZONE_KEYS:
            cfg.pop(k, None)

    # Optional binary entity axes.
    for axis, level in row.items():
        if not axis.startswith("CONF_"):
            continue
        key = getattr(const, axis)
        if level == "present":
            if axis == "CONF_PV_FORECAST_ENTITIES":
                cfg[key] = ["sensor.matrix_pv_forecast_1"]
            else:
                cfg[key] = _entity_id_for(axis)
        else:
            cfg.pop(key, None)

    return cfg


def expected_refusals(cfg: Mapping[str, Any], params: ThermalParameters) -> dict[str, str]:
    """Derive documented config-flow/layout refusals expected for ``cfg``."""
    want: dict[str, str] = {}
    if cfg.get(const.CONF_PRICE_SOURCE, const.DEFAULT_PRICE_SOURCE) == const.PRICE_SOURCE_ENTITY:
        if not cfg.get(const.CONF_PRICE_ENTITY):
            want[const.CONF_PRICE_ENTITY] = "price_entity_required"
    elif not cfg.get(const.CONF_TIBBER_TOKEN):
        want[const.CONF_TIBBER_TOKEN] = "tibber_token_required"

    if (
        cfg.get(const.CONF_MIXING_VALVE_WRITE_TARGET_KIND) == mixing_valve.WRITE_TARGET_FLOW
        and not params.two_zone_enabled
    ):
        want[const.CONF_MIXING_VALVE_WRITE_TARGET_KIND] = "flow_target_needs_two_zone"

    if cfg.get(const.CONF_FLOW_CURVE_COP_ENABLED) and mixing_valve.is_throttling(
        cfg.get(const.CONF_MIXING_VALVE_MODE)
    ):
        want[const.CONF_FLOW_CURVE_COP_ENABLED] = "flow_curve_needs_direct_plant"

    if cfg.get(const.CONF_COMBI_STORE) in const.COMBI_STORE_VALUES and not params.one_store:
        want[const.CONF_COMBI_STORE] = "combi_needs_store"
    # Written out, so the matrix does not ask production's own helper: effectiveness 1 is no exchanger.
    tap = params.dhw_inlet_temp + (params.dhw_min_temp - params.dhw_inlet_temp) / params.dhw_effectiveness
    if params.one_store and params.buffer_max_temp < max(params.dhw_setpoint, tap):
        want[const.CONF_BUFFER_MAX_TEMP] = "combi_store_max_below_dhw"

    if hy_ref := hybrid_source.refusal(cfg):
        want[const.CONF_HYBRID_SOURCE_ENABLED] = hy_ref
    want.update(room_source.refusal(cfg))

    layout = cfg.get(const.CONF_TOPOLOGY_LAYOUT)
    if layout is not None:
        valid = layout != const.TOPOLOGY_SLAB_SHUNT and const.topology_layout_valid(
            str(layout),
            two_zone=params.two_zone_enabled,
            throttling=mixing_valve.is_throttling(params.mixing_valve_mode),
            wood_probe=params.wood_tank_configured,
        )
        if not valid:
            want[const.CONF_TOPOLOGY_LAYOUT] = "layout_invalid_for_plant"

    return want


def check_unit_conversions(row: Mapping[str, str]) -> tuple[bool, str]:
    """Validate unit conversion scaling for the row's unit axes."""
    p_unit = row["power_unit"]
    f_unit = row["flow_unit"]
    t_unit = row["temperature_unit"]
    e_unit = row["energy_unit"]

    p_val = inputs.normalize_power_kw(2.5, p_unit)
    f_val = inputs.normalize_flow_kg_s(12.0, f_unit)
    t_val = inputs.normalize_temperature_c(50.0, t_unit)
    e_val = inputs.normalize_energy_kwh(10.0, e_unit)

    if any(v is None or not math.isfinite(v) for v in (p_val, f_val, t_val, e_val)):
        return False, f"unit_none_or_nonfinite:{p_unit},{f_unit},{t_unit},{e_unit}"

    want_p = 2.5 * const.POWER_UNIT_TO_KW[p_unit]
    want_f = 12.0 * const.FLOW_UNIT_TO_KG_S[f_unit]
    offset, factor = const.TEMPERATURE_UNIT_TO_C[t_unit]
    want_t = (50.0 + offset) * factor
    want_e = 10.0 * const.ENERGY_UNIT_TO_KWH[e_unit]

    ok = (
        math.isclose(p_val, want_p, rel_tol=1e-12, abs_tol=1e-15)
        and math.isclose(f_val, want_f, rel_tol=1e-12, abs_tol=1e-15)
        and math.isclose(t_val, want_t, rel_tol=1e-12, abs_tol=1e-15)
        and math.isclose(e_val, want_e, rel_tol=1e-12, abs_tol=1e-15)
    )
    return ok, f"p={p_val:.4g}kW f={f_val:.4g}kgs t={t_val:.4g}C e={e_val:.4g}kWh"


def check_metadata(row: Mapping[str, str], repo: Path = ROOT) -> tuple[bool, str]:
    """Validate translation file and HA version metadata referenced by ``row``."""
    lang = row["language"]
    tr_path = repo / "custom_components" / "heatpump_optimizer" / "translations" / f"{lang}.json"
    if not tr_path.is_file():
        return False, f"missing_translation:{lang}"
    data = json.loads(tr_path.read_text())
    if not isinstance(data, dict) or not data:
        return False, f"invalid_translation:{lang}"

    hacs = json.loads((repo / "hacs.json").read_text())
    if str(hacs.get("homeassistant", "")) != row["ha_version_floor"]:
        return False, f"ha_floor_mismatch:{hacs.get('homeassistant')}"

    typing_req = (repo / "tests" / "requirements-typing.txt").read_text()
    m = re.search(r"(?m)^homeassistant==(\S+)", typing_req)
    if not m or m.group(1) != row["ha_version_typed"]:
        return False, "ha_typed_mismatch"

    return True, f"lang={lang} tr_keys={len(data)}"


def validate_optimizer_result(
    res: Any, *, n_steps: int, max_power_kw: float
) -> tuple[bool, str]:
    """Check finiteness, bounds, and schedule lengths on an optimizer result."""
    if str(res.status).startswith("failed"):
        return False, f"not_solved:{res.status}"
    pw = np.asarray(res.power_schedule, dtype=float)
    if len(pw) != n_steps:
        return False, f"power_len={len(pw)}!={n_steps}"
    if not np.all(np.isfinite(pw)):
        return False, "non_finite_power"
    if float(pw.min()) < -1e-6:
        return False, f"neg_power={float(pw.min()):.4f}"
    if float(pw.max()) > max_power_kw + 1e-6:
        return False, f"over_max_power={float(pw.max()):.4f}>{max_power_kw:.4f}"

    dhw_pw = getattr(res, "dhw_power_schedule", None)
    if dhw_pw is not None:
        arr = np.asarray(dhw_pw, dtype=float)
        if not np.all(np.isfinite(arr)) or (arr.size > 0 and float(arr.min()) < -1e-6):
            return False, "invalid_dhw_power"
        if arr.size > 0:
            if len(arr) != n_steps:
                return False, f"dhw_power_len={len(arr)}!={n_steps}"
            tot = pw + arr
            if float(tot.max()) > max_power_kw + 1e-6:
                return False, f"over_max_total_power={float(tot.max()):.4f}>{max_power_kw:.4f}"

    sp = getattr(res, "optimal_setpoints", None)
    if sp is not None and not np.all(np.isfinite(np.asarray(sp, dtype=float))):
        return False, "non_finite_setpoints"

    # None means a baseline of ~0; otherwise unclipped below, at most 100 %.
    sav = res.savings_percentage
    if sav is None:
        if getattr(res, "baseline_cost", math.inf) > 0.01:
            return False, "savings_missing"
    elif not math.isfinite(sav):
        return False, f"non_finite_savings={sav}"
    elif sav > 100.0 + 1e-6:  # float noise on a zero-cost plan, as golden.py allows
        return False, f"savings_oob={sav:.2f}"

    return True, f"status={res.status} sav={sav}"


def check_reference_cost(res: Any, step_h: float) -> tuple[bool, str]:
    """The reference's cost, which the saving is a share of, is its own power at the day's prices."""
    due = float(np.dot(res.baseline_power_schedule, res.prices)) * step_h
    ok = math.isclose(res.baseline_cost, due, abs_tol=1e-3)
    return ok, "" if ok else f"reference_cost={res.baseline_cost:.4f} for power worth {due:.4f}"


#: The plants whose hot water comes from the store the heating draws on: every layout of theirs, a circuit piped straight to the store
#: among them. Beside the covering array, whose rows hold few of them and none by name.
COMBI_PLANTS: dict[str, dict[str, Any]] = {
    "one zone": {const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_SINGLE_TANK_VALVE, const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_OFF},
    "two zones": {const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_SINGLE_TANK_VALVE, const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON},
    "two tanks": {const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_TWO_TANK_4WAY, const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON,
                  const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.matrix_wood_tank_top"},
    "a slab piped to the store": {const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB, const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON},
    "one zone, a tank kept under 52 C": {const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_SINGLE_TANK_VALVE, const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_OFF, const.CONF_BUFFER_MAX_TEMP: 52.0},
    "two zones, a pump of 50 C at most": {const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_SINGLE_TANK_VALVE, const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON,
                                          const.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 50.0},
    "a slab piped to a tank kept under 52 C": {const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB, const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON,
                                               const.CONF_BUFFER_MAX_TEMP: 52.0},
}


#: How each house of ``SOLVE_SHAPES`` must be planned to be the shape it is named for.
SHAPE_PLANNED: dict[str, Callable[[ThermalParameters], bool]] = {
    "zone-groups": lambda p: p.nzone_active and p.several_zones,
    "valve-hold": mixing_valve.can_schedule_store,
    "wood-coil": lambda p: p.dhw_coil_active,
    "one-store": lambda p: p.one_store,
}


def combi_row_not_one_store(row: Mapping[str, str], params: ThermalParameters) -> str | None:
    """Why a row that names a combi tank is not run as one, or ``None``: with hot water, a real store and no wood coil it is one store."""
    able = params.dhw_enabled and params.buffer_is_store and not params.dhw_coil_active
    if "combi_tank" not in row or not able or params.one_store:
        return None
    return f"combi_row_run_as_two_tanks:{row['combi_tank']}"


def two_tanks(cfg: Mapping[str, Any]) -> dict[str, Any]:
    """``cfg``'s combi store as the two ordinary tanks it is planned as: its buffer and potable litres split between them, one loss rate."""
    volume = float(cfg[const.CONF_BUFFER_TANK_VOLUME]) + float(cfg.get(const.CONF_COMBI_POTABLE_VOLUME_L, const.DEFAULT_COMBI_POTABLE_VOLUME_L))
    rate = cfg.get("buffer_cooling_rate") or default_buffer_cooling_rate(volume)
    return {
        **cfg,
        const.CONF_COMBI_STORE: combi_store_of(cfg.get(const.CONF_DHW_COMBI_TANK_TYPE)),
        const.CONF_DHW_TANK_VOLUME: const.COMBI_UPPER_SHARE * volume,
        const.CONF_BUFFER_TANK_VOLUME: (1.0 - const.COMBI_UPPER_SHARE) * volume,
        "buffer_cooling_rate": rate,
        "dhw_cooling_rate": rate,
    }


def combi_rows() -> list[tuple[str, dict[str, Any], float, bool]]:
    """Each combi plant under two hot-water limits, with a disinfection cycle far off and one due within the horizon: (name, config, hours since the last,
    upgraded). ``upgraded``: the set-point is over the store's ceiling, so the house can only have come to it by upgrading."""
    due = 14 * 24.0 - 1.0
    return [
        (f"{name}, limit {limit:g} C, {'a cycle due' if since == due else 'no cycle due'}", {
            const.CONF_WOOD_TANK_TOP_ENTITY: None, **plant, const.CONF_DHW_ENABLED: True, const.CONF_COMBI_STORE: const.COMBI_STORE_LAYERED, const.CONF_DHW_COMBI_LEGIONELLA_FORCE: True,
            const.CONF_MIXING_VALVE_MODE: mixing_valve.MODE_MANUAL, const.CONF_BUFFER_TANK_VOLUME: 300.0, const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_DHW_SETPOINT: limit, const.CONF_FLOW_CURVE_COP_ENABLED: False,
        }, since, limit > plant.get(const.CONF_BUFFER_MAX_TEMP, math.inf))
        for name, plant in COMBI_PLANTS.items() for limit in (50.0, 55.0) for since in (20.0, due)]


def check_combi_plan(res: Any, params: ThermalParameters, *, start_c: float, cycle_due: bool) -> tuple[bool, str]:
    """One pump and one store serve both sides: no step asks for more than the pump draws. No charge lifts the store over its everyday
    limit, but for a disinfection cycle, which may go to the tank's rating. Nothing passes the pump's outlet limit."""
    both = np.asarray(res.power_schedule, dtype=float) + np.asarray(res.dhw_power_schedule, dtype=float)
    if float(both.max()) > params.max_electrical_power + 1e-3:
        return False, f"both_over_max={float(both.max()):.4f}>{params.max_electrical_power:.4f}"
    store, top = params.dhw_store, float(np.max(np.asarray(res.dhw_temp_trajectory, dtype=float)[1:]))
    most = store.rating_max_temp if cycle_due else store.charge_max_temp
    most = max(start_c, min(most, params.pump_max_outlet_c or most))
    if top > most + 0.05:
        return False, f"store_over_limit={top:.2f}>{most:.2f}"
    return True, f"store<={top:.1f}"


async def run_config_validators(
    cfg: Mapping[str, Any], *, entry: FakeEntry | None = None, upgraded: bool = False
) -> dict[str, str]:
    """Invoke the real options-flow validators against ``cfg``."""
    data = dict(entry.data) if entry is not None else dict(cfg)
    flow = config_flow.HeatPumpOptimizerOptionsFlow(entry if entry is not None else FakeEntry(data=data))
    flow.hass = FakeHass()
    errs: dict[str, str] = {}
    errs.update(await flow._entities_errors(data, data))
    # The combi store is chosen in this save, on a house set up otherwise as it stands: the rule refuses what a save makes worse.
    # ``upgraded``: an unchanged save of a house that already has the store.
    stored = data if upgraded else {k: v for k, v in data.items() if k != const.CONF_COMBI_STORE}
    errs.update(await flow._plumbing_errors(data, stored))
    errs.update(comfort_band.combi_store_errors("building", config_flow._combi_store_saved(data, stored), stored))
    errs.update(await flow._metering_errors(data, data))
    errs.update(await flow._disinfection_errors(data, data))
    errs.update(await flow._grid_fee_errors(data, data))
    errs.update(comfort_band.errors(data, data))

    layout = data.get(const.CONF_TOPOLOGY_LAYOUT)
    if layout is not None:
        setup = topology.describe_setup(data)
        cat = {item["key"]: bool(item["valid"]) for item in setup.get("catalog", [])}
        if not cat.get(str(layout), False):
            errs[const.CONF_TOPOLOGY_LAYOUT] = "layout_invalid_for_plant"
    return errs


def _fit_horizon(arr: np.ndarray, n_steps: int, step_min: int) -> np.ndarray:
    """Resample/tile a 15-min profile array onto ``n_steps`` of ``step_min``."""
    stride = max(1, int(round(step_min / (DT * 60.0))))
    sub = arr[::stride]
    if len(sub) >= n_steps:
        return sub[:n_steps]
    reps = (n_steps // len(sub)) + 1
    return np.concatenate([sub] * reps)[:n_steps]


def execute_row(
    index: int,
    row: Mapping[str, str],
    obj_spec: Mapping[str, Any],
    *,
    horizon_h: float,
    step_min: int,
    plant: Mapping[str, Any] | None = None,
    since_h: float = 20.0,
    upgraded: bool = False,
    planned: Callable[[ThermalParameters], bool] = lambda p: p.one_store,
) -> tuple[bool, str, bool]:
    """Execute one covering-array vector.

    ``plant`` is laid over the row's config, an empty value removing its key; the house must then be ``planned`` so.
    Returns ``(passed, detail, was_expected_refusal)``.
    """
    cfg = {k: v for k, v in {**row_to_config(row, obj_spec), **(plant or {})}.items() if v is not None}
    # Single FakeEntry per row so product_reads.py switches drive every boundary.
    entry = FakeEntry(data=cfg)
    merged = dict(entry.data)

    # 1. Unit scaling boundary.
    u_ok, u_detail = check_unit_conversions(row)
    if not u_ok:
        return False, f"unit_fail:{u_detail}", False

    # 2. Metadata / translation boundary.
    m_ok, m_detail = check_metadata(row)
    if not m_ok:
        return False, f"meta_fail:{m_detail}", False

    # 3. Mode schema boundary.
    services.SERVICE_SCHEMA_SET_MODE({"mode": row["operation_mode"]})

    # 4. Entry, thermal, fee, preset, and topology boundaries.
    ec = entry_config.EntryConfig.from_mapping(merged)
    params = ThermalParameters.from_config(merged)
    fee_obj = grid_fee.GridFeeSchedule.from_config(merged)
    if (why := combi_row_not_one_store(row, params)) is not None:
        return False, why, False
    preset = presets.preset_from_config(merged, merged)
    derived = presets.derive(preset)
    if not all(isinstance(v, (int, float)) and math.isfinite(float(v)) for v in derived.values() if isinstance(v, (int, float))):
        return False, "preset_non_finite", False
    setup = topology.describe_setup(merged, language=row["language"])

    ranges = _flow_range_levels(obj_spec)
    if "tank_volume" in row and "tank_volume" in ranges:
        want_tv = float(ranges["tank_volume"][row["tank_volume"]])
        if not math.isclose(params.dhw_tank_volume, want_tv, rel_tol=1e-9):
            return False, f"tank_volume_mismatch want={want_tv} got={params.dhw_tank_volume}", False
    if "house_size" in row and "house_size" in ranges:
        want_hl = float(ranges["house_size"][row["house_size"]]["heat_loss_kw_per_c"])
        if not math.isclose(params.house_heat_loss_base, want_hl, rel_tol=1e-9):
            return False, f"house_loss_mismatch want={want_hl} got={params.house_heat_loss_base}", False

    # 5. Config-flow validators and documented refusal comparison.
    actual_errs = asyncio.run(run_config_validators(merged, entry=entry, upgraded=upgraded))
    want_errs = {} if upgraded else expected_refusals(merged, params)
    if actual_errs != want_errs:
        return False, f"refusal_mismatch actual={sorted(actual_errs.items())} want={sorted(want_errs.items())}", False

    if upgraded:
        fresh = asyncio.run(run_config_validators(merged, entry=entry))
        if fresh != {const.CONF_BUFFER_MAX_TEMP: "combi_store_max_below_dhw"}:
            return False, f"fresh_choice_not_refused actual={sorted(fresh.items())}", False

    # 6. Profile and optimizer smoke boundary.
    n_steps = max(1, int(round(horizon_h * 60.0 / step_min)))
    pr = _fit_horizon(np.asarray(prices(row["price_shape"], SMOKE_START), dtype=float), n_steps, step_min)
    ot_raw, wi_raw, ra_raw, so_raw = weather(row["climate"], SMOKE_START)
    ot = _fit_horizon(np.asarray(ot_raw, dtype=float), n_steps, step_min)
    wi = _fit_horizon(np.asarray(wi_raw, dtype=float), n_steps, step_min)
    ra = _fit_horizon(np.asarray(ra_raw, dtype=float), n_steps, step_min)
    so = _fit_horizon(np.asarray(so_raw, dtype=float), n_steps, step_min)
    if not all(np.all(np.isfinite(a)) for a in (pr, ot, wi, ra, so)):
        return False, "profile_non_finite", False

    model = ThermalModel(params)
    base_oc = OptimizationConfig.from_mapping(merged)
    oc = OptimizationConfig(
        horizon_hours=horizon_h,
        time_step_minutes=step_min,
        target_temp=base_oc.target_temp,
        min_temp=base_oc.min_temp,
        max_temp=base_oc.max_temp,
        comfort_temp_day=base_oc.comfort_temp_day,
        comfort_temp_night=base_oc.comfort_temp_night,
        day_start_hour=base_oc.day_start_hour,
        day_end_hour=base_oc.day_end_hour,
        price_weight=base_oc.price_weight,
        comfort_weight=base_oc.comfort_weight,
        clamp_planned_levels=base_oc.clamp_planned_levels,
    )
    opt = HeatPumpOptimizer(model, oc)
    st = ThermalState(
        room_temperature=21.0,
        slab_temperature=22.0,
        outdoor_temperature=float(ot[0]),
        dhw_temperature=50.0,
        dhw_hours_since_legionella=since_h,
        upper_floor_temperature=21.0,
        lower_floor_temperature=21.0,
        buffer_tank_temperature=40.0,
        wood_tank_temperature=45.0 if params.wood_tank_configured else None,
    )

    def solved(state: ThermalState) -> Any:
        return opt.optimize(
            inputs=solve_inputs(
                initial_state=state,
                prices=pr,
                outdoor_temps=ot,
                wind_speeds=wi,
                precipitation=ra,
                solar_radiation=so,
                start_time=SMOKE_START,
            )
        )

    res = solved(st)
    # Pre-stored fire heat is free to the plan but absent from the reference; on short days savings can exceed 100%, so recheck without stored heat.
    if (res.savings_percentage or 0.0) > 100.0 and (st.wood_tank_temperature or 0.0) > st.room_temperature:
        res = solved(replace(st, wood_tank_temperature=st.room_temperature))
    ok_opt, opt_detail = validate_optimizer_result(
        res, n_steps=n_steps, max_power_kw=params.max_electrical_power
    )
    if ok_opt:
        ok_opt, cost_detail = check_reference_cost(res, step_min / 60.0)
        opt_detail = cost_detail or opt_detail
    if ok_opt and params.one_store:
        ok_opt, store_detail = check_combi_plan(res, params, start_c=50.0, cycle_due=since_h > 300.0)
        opt_detail = f"{opt_detail} {store_detail}"
    if not ok_opt:
        return False, f"opt_fail:{opt_detail}", False
    if plant is not None and not planned(params):
        return False, "plant_not_planned_as_named", False

    pw_sum = float(np.asarray(res.power_schedule, dtype=float).sum()) * (step_min / 60.0)
    mapped_slots = sum(1 for s in setup.get("slots", []) if s.get("entity"))
    ref_tag = ",".join(f"{k}={v}" for k, v in sorted(actual_errs.items())) or "none"
    # Detail reflects real parsed config, setup, validation, and solve outputs.
    detail = (
        f"layout={setup.get('layout')} duty={ec.pump_duty_mode} "
        f"hc={ec.heat_curve_target_kind} valve={params.mixing_valve_mode} "
        f"vt={ec.mixing_valve_write_target_kind} tz={int(params.two_zone_enabled)} "
        f"dhw={int(params.dhw_enabled)} spu={ec.space_setpoint_unit} "
        f"src={ec.price_source}/{ec.solar_forecast_source} "
        f"fee={fee_obj.mode} "
        f"bldg={preset.structure}/{preset.foundation}/{preset.era}/{preset.upper_emitter} "
        f"slots={mapped_slots}/{len(setup.get('slots', []))} "
        f"refusals={ref_tag} kwh={pw_sum:.3f} {opt_detail} {u_detail} {m_detail}"
    )
    return True, detail, bool(actual_errs)


def write_ledger(
    path: Path,
    rows: list[Mapping[str, str]],
    row_ok: list[bool],
    *,
    include_pairs: bool,
) -> tuple[int, int]:
    """Emit a deterministic TSV witness ledger for passing matrix rows.

    Returns ``(level_rows_written, pair_rows_written)``.
    """
    level_owner: dict[str, str] = {}
    pair_owner: dict[str, str] = {}
    for idx, (row, ok) in enumerate(zip(rows, row_ok)):
        if not ok:
            continue
        check_id = f"{SCRIPT_REL}::row_{idx:03d}"
        names = sorted(row)
        for a in names:
            key = f"level {a}={row[a]}"
            level_owner.setdefault(key, check_id)
        if include_pairs:
            for i, a in enumerate(names):
                xa = row[a]
                for b in names[i + 1 :]:
                    key = f"pair {a}={xa} & {b}={row[b]}"
                    pair_owner.setdefault(key, check_id)

    lines = [f"{k}\tsimulation\t{level_owner[k]}" for k in sorted(level_owner)]
    if include_pairs:
        lines += [f"{k}\tsimulation\t{pair_owner[k]}" for k in sorted(pair_owner)]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + ("\n" if lines else ""))
    return len(level_owner), len(pair_owner)


def run_matrix(
    *,
    full_horizon: bool = False,
    emit_ledger: Path | None = None,
    emit_levels_ledger: Path | None = None,
) -> int:
    """Generate and execute the full all-pairs matrix and emit summary lines."""
    t0 = time.monotonic()
    axes, totals, obj_spec = load_population(ROOT)
    rows = generate_covering_array(axes)
    got_lv, got_pr, miss_lv, miss_pr = verify_coverage(axes, rows)
    if len(got_lv) != totals.get("LEVELS") or len(got_pr) != totals.get("PAIRS"):
        print(
            f"FAIL coverage mismatch against population totals: "
            f"levels {len(got_lv)}/{totals.get('LEVELS')}, pairs {len(got_pr)}/{totals.get('PAIRS')}",
            file=sys.stderr,
        )
        return 1

    horizon_h = FULL_HORIZON_H if full_horizon else DEFAULT_HORIZON_H
    step_min = FULL_STEP_MIN if full_horizon else DEFAULT_STEP_MIN

    results = Results("All-pairs generality matrix")
    # What a combi plant is laid over: the first vector without its tank size, which the plant's two tanks state, priced and written to as every plant accepts. Its two-zone keys follow the plant's own mode.
    combi_base = {**{k: v for k, v in rows[0].items() if k != "tank_volume"}, "price_source": const.PRICE_SOURCE_TIBBER, "valve_write_target": mixing_valve.WRITE_TARGET_INDOOR}
    row_ok: list[bool] = []
    accepted = 0
    expected_ref = 0
    for idx, row in enumerate(rows):
        try:
            ok, detail, was_refused = execute_row(
                idx, row, obj_spec, horizon_h=horizon_h, step_min=step_min
            )
        except Exception as exc:
            ok = False
            was_refused = False
            detail = f"unhandled {type(exc).__name__}: {exc}"
        results.check(f"row_{idx:03d}", ok, detail)
        row_ok.append(ok)
        if ok:
            if was_refused:
                expected_ref += 1
            else:
                accepted += 1

    extra_failed = 0
    for name, plant, since, upgraded in combi_rows():
        try:
            ok, detail, refused = execute_row(0, {**combi_base, "two_zone_mode": plant[const.CONF_TWO_ZONE_MODE]}, obj_spec, horizon_h=FULL_HORIZON_H, step_min=FULL_STEP_MIN, plant=plant, since_h=since, upgraded=upgraded)
        except Exception as exc:
            ok, refused, detail = False, False, f"unhandled {type(exc).__name__}: {exc}"
        results.check(f"combi store, {name}", ok and not refused, detail)
        extra_failed += not ok or refused
    groups = SOLVE_SHAPES["zone-groups"]
    shapes = {name: (shape, SHAPE_PLANNED[name]) for name, shape in SOLVE_SHAPES.items()}
    for name in set(SOLVE_SHAPES) - {"zone-groups"}:  # and zone groups with each of the others
        shapes[f"{name} in zone groups"] = (
            {**SOLVE_SHAPES[name], "config": {**SOLVE_SHAPES[name]["config"], **groups["config"]}},
            lambda p, own=SHAPE_PLANNED[name]: own(p) and SHAPE_PLANNED["zone-groups"](p))
    for name, (shape, planned) in sorted(shapes.items()):
        mode = const.TWO_ZONE_MODE_ON if shape["two_zone"] else const.TWO_ZONE_MODE_OFF
        plain = {const.CONF_TOPOLOGY_LAYOUT: None, const.CONF_MIXING_VALVE_MODE: None, const.CONF_COMBI_STORE: None, const.CONF_DHW_COMBI_TANK_TYPE: None}
        try:
            ok, detail, refused = execute_row(0, {**{k: v for k, v in combi_base.items() if k != "combi_tank"}, "two_zone_mode": mode}, obj_spec, horizon_h=FULL_HORIZON_H, step_min=FULL_STEP_MIN, plant={**plain, **shape["config"]}, planned=planned)
        except Exception as exc:
            ok, refused, detail = False, False, f"unhandled {type(exc).__name__}: {exc}"
        results.check(f"solve shape, {name}", ok and not refused, detail)
        extra_failed += not ok or refused

    passed_rows = [row for row, ok in zip(rows, row_ok) if ok]
    cov_lv, cov_pr, _, _ = verify_coverage(axes, passed_rows)

    if emit_ledger is not None:
        write_ledger(emit_ledger, rows, row_ok, include_pairs=True)
    if emit_levels_ledger is not None:
        write_ledger(emit_levels_ledger, rows, row_ok, include_pairs=False)

    elapsed = time.monotonic() - t0
    passed = sum(row_ok)
    failed = len(row_ok) - passed + extra_failed
    print(
        f"RESULT generality_matrix rows={len(rows)} passed={passed} failed={failed} "
        f"accepted={accepted} expected_refused={expected_ref} "
        f"levels={len(cov_lv)}/{totals['LEVELS']} pairs={len(cov_pr)}/{totals['PAIRS']} "
        f"missing_levels={len(miss_lv)} missing_pairs={len(miss_pr)} "
        f"horizon_h={horizon_h:g} step_min={step_min} elapsed_s={elapsed:.2f}"
    )
    return 0 if failed == 0 and not miss_lv and not miss_pr else 1


# ---------------------------------------------------------------------------
# Whole-house matrix (R12-OWNER-SETUP-TESTS, design 40810414 / spike/r3/gen3.py)
#
# Keeps enumerate.py untouched (236-level yardstick stays fixed) while building
# accepted whole houses over base axes (minus grid_fee_mode, owned exclusively
# by ``day``), STORES, DAYS, and derived DEFAULT_*_ENABLED switches from const.py.
# Three CONF_*_ENABLED keys carry no DEFAULT_*_ENABLED in const.py:
# CONF_DHW_ENABLED (owned by hot_water), CONF_WOOD_FURNACE_ENABLED (inferred via
# wood_fuel.wood_furnace_on), and CONF_HYBRID_SOURCE_ENABLED (literal False in
# config_flow.py; awaiting install rows / _F derivation).
# Note (verdict 55079a21 Note 4): after gate_switches_by_forms drops
# dhw_wood_coil_enabled on i=114 (combi_needs_store), 3 gated
# combi + wood_coil + wood_tank + mode rows remain (i=37, 51, 93). All
# 13/13 install combinations from handoff/r12-owner-install-replay (58a1c10d)
# remain present (i=51 covers combi + wood_coil + switch + mode + own_solar).
# ---------------------------------------------------------------------------

STORES: dict[str, list[str]] = {
    "hot_water": ["tank", "none", "combi"],
    "buffer": ["absent", "small", "store"],
}
DAYS: list[str] = [
    "ordinary",
    "away",
    "quiet_hours",
    "pump_held_off",
    "grid_fee_rules",
    "grid_fee_entity",
    "power_tariff",
    "own_solar",
]
BASE_AXES_OWNED_BY_DAY: frozenset[str] = frozenset({
    "grid_fee_mode",  # day owns CONF_GRID_FEE_MODE so ordinary_twin_row never confounds it.
})
OWNED_BY_HOUSE_AXES: frozenset[str] = frozenset({
    "CONF_AWAY_ENABLED",            # day == "away"
    "CONF_PEAK_TARIFF_ENABLED",     # day == "power_tariff"
    "CONF_PV_ENABLED",              # day == "own_solar"
})
SWITCH_COMPANIONS: dict[str, dict[str, object]] = {
    "CONF_MOLD_GUARD_ENABLED": {const.CONF_INDOOR_HUMIDITY_ENTITY: "sensor.matrix_indoor_humidity"},
    "CONF_FUSE_GUARD_ENABLED": {const.CONF_HOUSE_POWER_ENTITY: "sensor.matrix_house_power"},
    "CONF_DHW_QUANTILE_TARGETS_ENABLED": {const.CONF_DHW_TEMP_ENTITY: "sensor.matrix_dhw_temp"},
    "CONF_DHW_ELASTIC_LEGIONELLA_ENABLED": {const.CONF_DHW_LEGIONELLA_ENABLED: True},
    "CONF_DHW_FREE_DISINFECTION_ENABLED": {const.CONF_DHW_LEGIONELLA_ENABLED: True},
    "CONF_IMMERSION_FEEDBACK_ENABLED": {const.CONF_POWER_ENTITY: "sensor.matrix_power"},
    "CONF_FLOW_CURVE_COP_ENABLED": {const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.matrix_heat_pump_supply_temp"},
}
STRUCT_NAMES: list[str] = [
    "layout",
    "mixing_valve_mode",
    "two_zone_mode",
    "valve_write_target",
    "price_source",
    "CONF_PRICE_ENTITY",
    "CONF_WOOD_TANK_TOP_ENTITY",
    "CONF_WOOD_TANK_BOTTOM_ENTITY",
    "hot_water",
    "buffer",
]
DAY_OWNED_KEYS: dict[str, frozenset[str]] = {
    "ordinary": frozenset(),
    "away": frozenset({const.CONF_AWAY_ENABLED, const.CONF_AWAY_TEMPERATURE, const.CONF_AWAY_PRESENCE_ENTITY}),
    "quiet_hours": frozenset({
        const.CONF_QUIET_SILENT_WINDOWS,
        const.CONF_SILENT_MODE_FRACTION,
        const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
    }),
    "pump_held_off": frozenset({const.CONF_QUIET_OFF_WINDOWS}),
    "grid_fee_rules": frozenset({const.CONF_GRID_FEE_MODE, const.CONF_GRID_FEE_RULES, const.CONF_GRID_FEE_FIXED}),
    "grid_fee_entity": frozenset({const.CONF_GRID_FEE_MODE, const.CONF_GRID_FEE_ENTITY, const.CONF_GRID_FEE_FIXED}),
    "power_tariff": frozenset({const.CONF_PEAK_TARIFF_ENABLED, const.CONF_PEAK_TARIFF_PRICE}),
    "own_solar": frozenset({const.CONF_PV_ENABLED, const.CONF_PV_PEAK_KW, const.CONF_PV_EXPORT_PRICE}),
}


def load_house_base_axes(repo: Path = ROOT) -> tuple[dict[str, list[str]], list[str], dict[str, int], dict[str, Any]]:
    """Load ``enumerate.py`` axes minus axes owned exclusively by ``STORES``/``DAYS``."""
    base_axes, tot, spec = load_population(repo)
    dropped = sorted(k for k in base_axes if k in BASE_AXES_OWNED_BY_DAY)
    filtered = {k: v for k, v in base_axes.items() if k not in BASE_AXES_OWNED_BY_DAY}
    return filtered, dropped, tot, spec


def discover_switches() -> tuple[list[str], list[str], dict[str, list[str]]]:
    """Derive all ``DEFAULT_*_ENABLED`` booleans directly from ``const.py``."""
    shipped_off = sorted(
        "CONF_" + k.removeprefix("DEFAULT_")
        for k, v in vars(const).items()
        if k.startswith("DEFAULT_") and k.endswith("_ENABLED") and v is False
        and hasattr(const, "CONF_" + k.removeprefix("DEFAULT_"))
    )
    shipped_on = sorted(
        "CONF_" + k.removeprefix("DEFAULT_")
        for k, v in vars(const).items()
        if k.startswith("DEFAULT_") and k.endswith("_ENABLED") and v is True
        and hasattr(const, "CONF_" + k.removeprefix("DEFAULT_"))
    )
    sw_axes = {
        sw: ["off", "on"]
        for sw in shipped_off + shipped_on
        if sw not in OWNED_BY_HOUSE_AXES
    }
    return shipped_off, shipped_on, sw_axes


def _ceil_half(x: float) -> float:
    return math.ceil(x * 2.0) / 2.0


def pump_size_for(hl_kw_per_k: float, climate: str, target_c: float = 21.0) -> tuple[float, float]:
    """Physics-based pump sizing: 1.25x design heat loss at the climate's coldest hour.

    Clamped to ``config_flow``'s ``_number(1, 20, 0.5, 'kW')`` and ``_number(0, 10, 0.5, 'kW')``.
    """
    ot = np.asarray(weather(climate, SMOKE_START)[0], dtype=float)
    min_out = float(ot.min())
    q_design = hl_kw_per_k * max(target_c - min_out, 5.0)
    cop_est = float(np.clip(3.4 + 0.05 * min_out - 0.03 * (35.0 - 40.0), 1.6, 5.5))
    p_max = min(20.0, max(1.0, _ceil_half(1.25 * q_design / cop_est)))
    p_min = 0.0 if p_max <= 1.0 else (0.5 if p_max <= 6.0 else 1.0)
    return p_max, p_min


def apply_day(cfg: Mapping[str, Any], day: str) -> dict[str, Any]:
    """Apply the house's special day; ``day`` owns ``CONF_GRID_FEE_MODE`` exclusively."""
    out = dict(cfg)
    out[const.CONF_GRID_FEE_MODE] = grid_fee.MODE_NONE
    out[const.CONF_AWAY_ENABLED] = False
    out[const.CONF_PEAK_TARIFF_ENABLED] = False
    out[const.CONF_PV_ENABLED] = False
    if day == "ordinary":
        pass
    elif day == "away":
        out[const.CONF_AWAY_ENABLED] = True
        out[const.CONF_AWAY_TEMPERATURE] = 17.0
        out[const.CONF_AWAY_PRESENCE_ENTITY] = "person.matrix_away"
    elif day == "quiet_hours":
        out[const.CONF_QUIET_SILENT_WINDOWS] = "00:00-09:00,22:00-24:00"
        out[const.CONF_SILENT_MODE_FRACTION] = 0.6
        out[const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY] = "switch.matrix_heat_pump_capacity_limited"
    elif day == "pump_held_off":
        out[const.CONF_QUIET_OFF_WINDOWS] = "06:00-09:00"
    elif day == "grid_fee_rules":
        out[const.CONF_GRID_FEE_MODE] = grid_fee.MODE_RULES
        out[const.CONF_GRID_FEE_RULES] = "06:00-10:00 = 1.5, 16:00-20:00 = 1.5"
        out[const.CONF_GRID_FEE_FIXED] = 0.15
    elif day == "grid_fee_entity":
        out[const.CONF_GRID_FEE_MODE] = grid_fee.MODE_ENTITY
        out[const.CONF_GRID_FEE_ENTITY] = "sensor.matrix_grid_fee"
        out[const.CONF_GRID_FEE_FIXED] = 0.15
    elif day == "power_tariff":
        out[const.CONF_PEAK_TARIFF_ENABLED] = True
        out[const.CONF_PEAK_TARIFF_PRICE] = 60.0
    elif day == "own_solar":
        out[const.CONF_PV_ENABLED] = True
        out[const.CONF_PV_PEAK_KW] = 5.0
        out[const.CONF_PV_EXPORT_PRICE] = 0.3
    return out


def ordinary_twin_row(row: Mapping[str, str]) -> dict[str, str]:
    """Same house with its special day removed (``grid_fee_mode`` stays ``none``)."""
    return {**row, "day": "ordinary"}


def switch_can_apply(sw: str, cfg: Mapping[str, Any]) -> bool:
    """Product preconditions mirroring ``config_flow.py`` ``when=`` gates."""
    if sw in ("CONF_DHW_WOOD_COIL_ENABLED", "CONF_EXTERNAL_HEAT_ENABLED"):
        return wood_fuel.wood_furnace_on(cfg)
    if sw == "CONF_CURVE_LEARNING_ENABLED":
        return heat_curve.commanded(cfg)
    if sw == "CONF_PEAK_GUARD_ENABLED":
        return power_guard.has_lever(cfg)
    if sw in (
        "CONF_DHW_ELASTIC_LEGIONELLA_ENABLED",
        "CONF_DHW_FREE_DISINFECTION_ENABLED",
        "CONF_DHW_QUANTILE_TARGETS_ENABLED",
        "CONF_DHW_LEGIONELLA_ENABLED",
        "CONF_DHW_SCHEDULE_ENABLED",
    ):
        return bool(cfg.get(const.CONF_DHW_ENABLED, False))
    return True


def house_config(
    row: Mapping[str, str],
    spec: Mapping[str, Any],
    *,
    apply_sizing: bool = True,
    use_day: bool = True,
    colder: bool = False,
) -> dict[str, Any]:
    """Materialize a whole-house row with combi option ON, post-loop companions, and day sizing."""
    c = row_to_config(row, spec)
    hw, buf = row.get("hot_water", "tank"), row.get("buffer", "absent")
    c[const.CONF_BUFFER_TANK_VOLUME] = {"absent": 35.0, "small": 60.0, "store": 500.0}[buf]
    c[const.CONF_DHW_ENABLED] = hw != "none"
    # ``hot_water`` alone says whether the house has a combi store; the ``combi_tank`` axis only says which kind.
    c.pop(const.CONF_COMBI_STORE, None)

    # Apply derived feature switches, collecting companion defaults and applying
    # them AFTER the switch loop so a later iteration cannot clobber them.
    companions_needed: dict[str, object] = {}
    for k, v in row.items():
        if k.startswith("CONF_") and k.endswith("_ENABLED"):
            conf_key = getattr(const, k)
            if v == "on" and switch_can_apply(k, c):
                c[conf_key] = True
                for ck, cv in SWITCH_COMPANIONS.get(k, {}).items():
                    companions_needed[ck] = cv
            else:
                c[conf_key] = False
    for ck, cv in companions_needed.items():
        if isinstance(cv, bool) and cv is True:
            c[ck] = True
        else:
            c.setdefault(ck, cv)

    c = apply_day(c, row.get("day", "ordinary") if use_day else "ordinary")

    if apply_sizing:
        ranges = _flow_range_levels(spec)
        hl = float(ranges["house_size"][row.get("house_size", "default")]["heat_loss_kw_per_c"])
        clim = "winter_cold" if colder else row.get("climate", "winter_cold")
        p_max, p_min = pump_size_for(hl, clim)
        c[const.CONF_HEAT_PUMP_MAX_POWER] = p_max
        c[const.CONF_HEAT_PUMP_MIN_POWER] = p_min
    if hw == "combi":
        # Stated only where the plant can be one; a wood coil is the gate's to drop.
        combi = two_tanks(c)
        if ThermalParameters.from_config({**combi, const.CONF_DHW_WOOD_COIL_ENABLED: False}).one_store:
            c = combi
    return c


def gate_switches_by_forms(cfg: Mapping[str, Any]) -> tuple[dict[str, Any], list[str]]:
    """Turn off any enabled switch key refused by the real options-flow validators."""
    dropped: list[str] = []
    out = dict(cfg)
    # Prefer keeping structural hot_water=combi over the wood-coil switch, beside which the store is planned as two separate tanks.
    if out.get(const.CONF_COMBI_STORE) and out.get(const.CONF_DHW_WOOD_COIL_ENABLED) and not ThermalParameters.from_config(out).one_store:
        out[const.CONF_DHW_WOOD_COIL_ENABLED] = False
        dropped.append(const.CONF_DHW_WOOD_COIL_ENABLED)
    for _ in range(4):
        errs = asyncio.run(run_config_validators(out))
        if not errs:
            break
        sw_errs = [k for k in errs if k.endswith("_enabled") and out.get(k) is True]
        if not sw_errs:
            break
        for k in sw_errs:
            out[k] = False
            dropped.append(k)
    return out, dropped


def house_structure(
    axes: Mapping[str, list[str]], spec: Mapping[str, Any]
) -> tuple[list[str], list[dict[str, str]], dict[tuple, set[str]]]:
    """Exhaustively filter ``STRUCT_NAMES`` combinations through ``run_config_validators``."""
    default = {a: v[0] for a, v in axes.items()}
    good: list[dict[str, str]] = []
    why: dict[tuple, set[str]] = {}
    for combo in itertools.product(*(axes[n] for n in STRUCT_NAMES)):
        r = {**default, **dict(zip(STRUCT_NAMES, combo)), "day": "ordinary"}
        c = house_config(r, spec, apply_sizing=True, use_day=False)
        e = asyncio.run(run_config_validators(c))
        # The options flow takes a combi store no plant can plan as one; such a house is no combi house.
        if r["hot_water"] == "combi" and not ThermalParameters.from_config(c).one_store:
            e = {**e, "hot_water": "combi_needs_store"}
        if not e:
            good.append(dict(zip(STRUCT_NAMES, combo)))
        else:
            for p in itertools.combinations(zip(STRUCT_NAMES, combo), 2):
                why.setdefault(p, set()).update(e.values())
    return list(STRUCT_NAMES), good, why


def cover_houses(
    axes: Mapping[str, list[str]],
    names: list[str],
    good: list[dict[str, str]],
    *,
    seed: int = 0,
    full: list[dict[str, str]] | None = None,
) -> tuple[list[dict[str, str]], set[tuple[str, str, str, str]], list[tuple[str, str, str, str]]]:
    """Cover every unique accepted plant plus all feasible axis pairs."""
    order = sorted((a for a in axes if a not in names), key=lambda a: (-len(axes[a]), a))

    def _pkey(a: str, x: str, b: str, y: str) -> tuple[str, str, str, str]:
        return (a, x, b, y) if a < b else (b, y, a, x)

    ns = set(names)
    possible = {
        tuple(sorted(g.items())[i]) + tuple(sorted(g.items())[j])
        for g in good
        for i in range(len(names))
        for j in range(i + 1, len(names))
    }
    allp = all_expected_pairs(axes)
    never = {p for p in allp if p[0] in ns and p[2] in ns and p not in possible}
    open_ = set(allp) - never
    rows: list[dict[str, str]] = []
    unmet: list[tuple[str, str, str, str]] = []
    todo = list(full or [])
    rng = random.Random(seed)
    while open_ or todo:
        best: tuple[dict[str, str], set[tuple[str, str, str, str]]] | None = None
        for _ in range(4):
            if todo:
                g = todo[0]
                must: dict[str, str] = {}
                need: tuple[str, str, str, str] | None = None
            else:
                pool = rng.sample(good, min(len(good), 200))
                sample_open = sorted(open_)[:4000] if len(open_) < 4000 else list(itertools.islice(open_, 4000))
                need = rng.choice(sample_open)
                must = {need[0]: need[1], need[2]: need[3]}
                pool = [x for x in good if all(x[k] == v for k, v in must.items() if k in ns)] or pool
                g = max(
                    rng.sample(pool, min(len(pool), 60)),
                    key=lambda x: sum(_pkey(a, x[a], b, x[b]) in open_ for a, b in itertools.combinations(names, 2)),
                )
            r = dict(g)
            rest = order[:]
            if not todo:
                for k, v in must.items():
                    if k not in ns:
                        r[k] = v
                        rest.remove(k)
            head, tail = rest[:12], rest[12:]
            rng.shuffle(tail)
            for a in head + tail:
                r[a] = max(
                    axes[a],
                    key=lambda v: (sum(_pkey(a, v, b, y) in open_ for b, y in r.items()), rng.random()),
                )
            s = sorted(r.items())
            got = {p for i, (a, x) in enumerate(s) for b, y in s[i + 1 :] if (p := (a, x, b, y)) in open_}
            if best is None or len(got) > len(best[1]):
                best = (r, got)
        assert best is not None
        rows.append(best[0])
        open_ -= best[1]
        if todo:
            todo.pop(0)
        elif not best[1] and need is not None:
            rows.pop()
            open_.discard(need)
            unmet.append(need)
    return rows, never, unmet


def houses(*, seed: int = 0, repo: Path = ROOT) -> dict[str, Any]:
    """Build the full accepted whole-house set (every unique plant + all feasible pairs).

    Returns a dict with ``houses`` (rows), ``configs`` (form-gated configs),
    ``dropped_switches_per_row``, ``dropped_switches_total``, ``refused``,
    ``twin_confounded``, ``companion_clobber``, ``grid_fee_mode_counts``,
    ``switch_on_counts``, ``switch_off_counts``, ``impossible_*``, and ``unmet``.
    """
    base_axes, dropped_base, _tot, spec = load_house_base_axes(repo)
    shipped_off, shipped_on, sw_axes = discover_switches()
    axes: dict[str, list[str]] = {**base_axes, **STORES, "day": DAYS, **sw_axes}
    names, good, _why = house_structure(axes, spec)
    first = {a: v[0] for a, v in axes.items()}

    def _plant_key(g: Mapping[str, str]) -> tuple[Any, ...]:
        p = ThermalParameters.from_config(house_config({**first, **g}, spec, use_day=False))
        return (g["layout"], g["mixing_valve_mode"], p.two_zone_enabled, p.wood_tank_configured, g["hot_water"], g["buffer"])

    uniq: dict[tuple[Any, ...], dict[str, str]] = {}
    for g in good:
        uniq.setdefault(_plant_key(g), g)
    rows, never, unmet = cover_houses(axes, names, good, seed=seed, full=list(uniq.values()))

    configs: list[dict[str, Any]] = []
    bad: list[tuple[int, dict[str, str]]] = []
    dropped_total: Counter[str] = Counter()
    dropped_per_row: list[list[str]] = []
    confounded: list[tuple[int, str, list[str]]] = []
    sw_on: Counter[str] = Counter()
    sw_off: Counter[str] = Counter()
    gfm_counts: Counter[str] = Counter()
    el_bad = fr_bad = 0
    for i, r in enumerate(rows):
        cfg, dropped = gate_switches_by_forms(house_config(r, spec, apply_sizing=True, use_day=True))
        configs.append(cfg)
        dropped_per_row.append(dropped)
        for dk in dropped:
            dropped_total[dk] += 1
        e = asyncio.run(run_config_validators(cfg))
        if e:
            bad.append((i, e))
        twin_cfg, _ = gate_switches_by_forms(house_config(ordinary_twin_row(r), spec, apply_sizing=True, use_day=True))
        diff_keys = {
            k for k in set(cfg) | set(twin_cfg)
            if repr(cfg.get(k, "<MISSING>")) != repr(twin_cfg.get(k, "<MISSING>"))
        }
        extra_diff = diff_keys - DAY_OWNED_KEYS[r["day"]]
        if extra_diff:
            confounded.append((i, r["day"], sorted(extra_diff)))
        gfm_counts[str(cfg[const.CONF_GRID_FEE_MODE])] += 1
        if cfg.get(const.CONF_DHW_ELASTIC_LEGIONELLA_ENABLED) and not cfg.get(const.CONF_DHW_LEGIONELLA_ENABLED):
            el_bad += 1
        if cfg.get(const.CONF_DHW_FREE_DISINFECTION_ENABLED) and not cfg.get(const.CONF_DHW_LEGIONELLA_ENABLED):
            fr_bad += 1
        for sw in shipped_off + shipped_on:
            if cfg.get(getattr(const, sw), False):
                sw_on[sw] += 1
            else:
                sw_off[sw] += 1

    slab = sum("slab_shunt" in p for p in never)
    other = sum("slab_shunt" not in p for p in never)
    return {
        "base_axes_count": len(base_axes),
        "dropped_base_axes": dropped_base,
        "switch_axes": sorted(sw_axes),
        "shipped_off": shipped_off,
        "shipped_on": shipped_on,
        "unique_plants": len(uniq),
        "accepted_structures": len(good),
        "houses": rows,
        "configs": configs,
        "dropped_switches_per_row": dropped_per_row,
        "dropped_switches_total": dict(dropped_total),
        "impossible_total": len(never),
        "impossible_slab_shunt": slab,
        "impossible_other": other,
        "unmet": unmet,
        "refused": bad,
        "twin_confounded": confounded,
        "companion_clobber": {"elastic_on_leg_off": el_bad, "free_on_leg_off": fr_bad},
        "grid_fee_mode_counts": dict(gfm_counts),
        "switch_on_counts": dict(sw_on),
        "switch_off_counts": dict(sw_off),
    }


def run_self_test() -> int:
    """Verify generator determinism, coverage checker, null controls, and ledger format."""
    arms = 0
    fails: list[str] = []

    def arm(name: str, ok: bool, detail: str = "") -> None:
        nonlocal arms
        arms += 1
        if not ok:
            fails.append(f"{name}: {detail}")

    # 1. Synthetic covering-array determinism and null control.
    syn = {"a": ["a1", "a2", "a3"], "b": ["b1", "b2"], "c": ["c1", "c2", "c3"], "d": ["d1", "d2"]}
    m1 = generate_covering_array(syn)
    m2 = generate_covering_array(syn)
    arm("generator deterministic on synthetic axes", m1 == m2, "matrices differed")
    gl, gp, ml, mp = verify_coverage(syn, m1)
    arm("generator covers 100% synthetic levels/pairs", not ml and not mp, f"miss lv={ml} pr={mp}")
    arm(
        "null control: dropping a row loses coverage",
        bool(verify_coverage(syn, m1[:-1])[3]),
        "dropping last row left all pairs covered",
    )
    arm("generator handles single axis", len(generate_covering_array({"x": ["1", "2"]})) == 2)
    try:
        generate_covering_array({"empty": []})
        arm("empty axis refused", False, "did not raise ValueError")
    except ValueError:
        arm("empty axis refused", True)

    # 2. Live population axes agree with check_scopes totals.
    axes, totals, obj_spec = load_population(ROOT)
    live_rows = generate_covering_array(axes)
    live_rows_2 = generate_covering_array(axes)
    arm("generator deterministic on live axes", live_rows == live_rows_2)
    gl, gp, ml, mp = verify_coverage(axes, live_rows)
    arm(
        "live covering array hits all levels and pairs",
        not ml and not mp and len(gl) == totals["LEVELS"] and len(gp) == totals["PAIRS"],
        f"lv={len(gl)}/{totals['LEVELS']} pr={len(gp)}/{totals['PAIRS']}",
    )
    max_d = max(len(v) for v in axes.values())
    arm(
        "live covering array stays compact (<= 2 * max_domain^2)",
        len(live_rows) <= 2 * max_d * max_d,
        f"rows={len(live_rows)} limit={2 * max_d * max_d}",
    )
    # Remove any row holding a unique pair and verify detector catches it.
    pair_counts = Counter[tuple[str, str, str, str]]()
    names = sorted(axes)
    for r in live_rows:
        for i, a in enumerate(names):
            xa = r[a]
            for b in names[i + 1 :]:
                pair_counts[(a, xa, b, r[b])] += 1
    unique_pair = next((p for p, c in pair_counts.items() if c == 1), None)
    if unique_pair is not None:
        a, xa, b, xb = unique_pair
        trimmed = [r for r in live_rows if not (r[a] == xa and r[b] == xb)]
        arm("null control: live pair removal caught", unique_pair in verify_coverage(axes, trimmed)[3])
    else:
        arm("null control: live pair removal caught", False, "no unique pair found")

    # 3. Invalid config combinations must be caught/refused.
    base_row = dict(live_rows[0])
    # 3a. price_source=entity with price_entity absent -> price_entity_required.
    bad_price = {**base_row, "price_source": const.PRICE_SOURCE_ENTITY, "CONF_PRICE_ENTITY": "absent"}
    errs_price = asyncio.run(run_config_validators(row_to_config(bad_price, obj_spec)))
    arm(
        "null control: entity price without price_entity refused",
        errs_price.get(const.CONF_PRICE_ENTITY) == "price_entity_required",
        str(errs_price),
    )

    # 3b. valve_write_target=flow with two_zone_mode=off -> flow_target_needs_two_zone.
    bad_flow = {
        **base_row,
        "two_zone_mode": const.TWO_ZONE_MODE_OFF,
        "valve_write_target": mixing_valve.WRITE_TARGET_FLOW,
    }
    cfg_flow = row_to_config(bad_flow, obj_spec)
    cfg_flow.update(TWO_ZONE_KEYS)
    errs_flow = asyncio.run(run_config_validators(cfg_flow))
    arm(
        "null control: flow target with two_zone_mode=off refused even with zone keys",
        errs_flow.get(const.CONF_MIXING_VALVE_WRITE_TARGET_KIND) == "flow_target_needs_two_zone",
        str(errs_flow),
    )

    # 3c. Non-selectable layout slab_shunt refused.
    bad_layout = {**base_row, "layout": const.TOPOLOGY_SLAB_SHUNT}
    errs_layout = asyncio.run(run_config_validators(row_to_config(bad_layout, obj_spec)))
    arm(
        "null control: non-selectable slab_shunt layout refused",
        errs_layout.get(const.CONF_TOPOLOGY_LAYOUT) == "layout_invalid_for_plant",
        str(errs_layout),
    )

    # 3d. Invalid comfort band refused.
    bad_band = row_to_config(base_row, obj_spec)
    bad_band[const.CONF_MIN_TEMP] = 25.0
    bad_band[const.CONF_MAX_TEMP] = 20.0
    arm("null control: inverted comfort band refused", bool(comfort_band.errors(bad_band, bad_band)))

    # 3e. Invalid unit rejected as None.
    arm("null control: bogus power unit returns None", inputs.normalize_power_kw(1.0, "bogus") is None)
    arm("null control: bogus flow unit returns None", inputs.normalize_flow_kg_s(1.0, "bogus") is None)
    arm("null control: bogus temp unit returns None", inputs.normalize_temperature_c(1.0, "bogus") is None)
    arm("null control: bogus energy unit returns None", inputs.normalize_energy_kwh(1.0, "bogus") is None)

    # 3f. Invalid operation mode refused by service schema.
    try:
        services.SERVICE_SCHEMA_SET_MODE({"mode": "invalid_mode"})
        arm("null control: invalid operation mode refused", False, "schema accepted invalid_mode")
    except vol.Invalid:
        arm("null control: invalid operation mode refused", True)

    # 3g. Output sanity validator catches NaN, negative, over-max, DHW sum over-max, and bad savings.
    class _StubRes:
        def __init__(self, pw: list[float], sav: float, status: str = "ok", dhw: list[float] | None = None) -> None:
            self.power_schedule = pw
            self.dhw_power_schedule = dhw
            self.optimal_setpoints = [21.0] * len(pw)
            self.savings_percentage = sav
            self.baseline_power_schedule, self.prices, self.baseline_cost = [2.0] * len(pw), [1.5] * len(pw), 3.0 * len(pw)
            self.status = status

    arm("output check accepts valid result", validate_optimizer_result(_StubRes([1.0, 2.0], 5.0), n_steps=2, max_power_kw=5.0)[0])
    arm("output check accepts valid heating+DHW sum", validate_optimizer_result(_StubRes([3.0, 2.0], 5.0, dhw=[2.0, 1.0]), n_steps=2, max_power_kw=5.0)[0])
    arm("null control: a day that was not solved is caught", not validate_optimizer_result(_StubRes([1.0, 1.0], 5.0, "failed (x)"), n_steps=2, max_power_kw=5.0)[0])
    arm("null control: NaN power caught", not validate_optimizer_result(_StubRes([float("nan"), 1.0], 5.0), n_steps=2, max_power_kw=5.0)[0])
    arm("null control: negative power caught", not validate_optimizer_result(_StubRes([-0.1, 1.0], 5.0), n_steps=2, max_power_kw=5.0)[0])
    arm("null control: over-max power caught", not validate_optimizer_result(_StubRes([6.0, 1.0], 5.0), n_steps=2, max_power_kw=5.0)[0])
    arm("null control: heating+DHW sum over max caught", not validate_optimizer_result(_StubRes([3.0, 2.0], 5.0, dhw=[3.0, 1.0]), n_steps=2, max_power_kw=5.0)[0])
    arm("null control: DHW schedule length mismatch caught", not validate_optimizer_result(_StubRes([1.0, 1.0], 5.0, dhw=[1.0]), n_steps=2, max_power_kw=5.0)[0])
    arm("output check accepts a reference cost that is its power at the day's prices", check_reference_cost(_StubRes([1.0, 1.0], 5.0), 1.0)[0])
    doubled = _StubRes([1.0, 1.0], 5.0)
    doubled.baseline_cost *= 2.0
    arm("null control: a reference cost doubled is caught", not check_reference_cost(doubled, 1.0)[0])
    arm("null control: savings out of range caught", not validate_optimizer_result(_StubRes([1.0, 1.0], 150.0), n_steps=2, max_power_kw=5.0)[0])

    # 3h. Whole-house builder invariants: grid_fee_mode owned by day, switches derived,
    # SWITCH_COMPANIONS applied after switch loop, and gate_switches_by_forms clears refusals.
    h_base, dropped_base, _, h_spec = load_house_base_axes(ROOT)
    arm("grid_fee_mode moved from base_axes to day", dropped_base == ["grid_fee_mode"] and "grid_fee_mode" not in h_base)
    s_off, s_on, s_axes = discover_switches()
    arm("switches derived from const.py", len(s_off) == 29 and len(s_on) == 5 and len(s_axes) == 31, f"off={len(s_off)} on={len(s_on)} axes={len(s_axes)}")
    # Planted companion-order case: CONF_DHW_LEGIONELLA_ENABLED="off" must NOT clobber elastic/free companion.
    comp_row = {
        **base_row,
        "hot_water": "tank",
        "buffer": "store",
        "day": "ordinary",
        "CONF_DHW_ELASTIC_LEGIONELLA_ENABLED": "on",
        "CONF_DHW_LEGIONELLA_ENABLED": "off",
    }
    comp_cfg = house_config(comp_row, h_spec, apply_sizing=True, use_day=True)
    arm("SWITCH_COMPANIONS applied after switch loop", comp_cfg.get(const.CONF_DHW_LEGIONELLA_ENABLED) is True)
    # Planted twin-confound check: grid_fee_mode in day owns CONF_GRID_FEE_MODE cleanly.
    for day_name in DAYS:
        d_row = {**comp_row, "day": day_name}
        d_cfg, _ = gate_switches_by_forms(house_config(d_row, h_spec, apply_sizing=True, use_day=True))
        t_cfg, _ = gate_switches_by_forms(house_config(ordinary_twin_row(d_row), h_spec, apply_sizing=True, use_day=True))
        diff_keys = {
            k for k in set(d_cfg) | set(t_cfg)
            if repr(d_cfg.get(k, "<MISSING>")) != repr(t_cfg.get(k, "<MISSING>"))
        }
        arm(
            f"ordinary_twin_row unconfounded for day={day_name}",
            not (diff_keys - DAY_OWNED_KEYS[day_name]),
            f"extra={sorted(diff_keys - DAY_OWNED_KEYS[day_name])}",
        )
    # Combi + wood_coil (two-tank) form-gate check drops wood_coil while keeping combi,
    # and flow_curve_cop_enabled is dropped behind a throttling valve.
    combi_row = {
        **base_row,
        "layout": const.TOPOLOGY_TWO_TANK_4WAY,
        "mixing_valve_mode": "manual",
        "two_zone_mode": const.TWO_ZONE_MODE_ON,
        "valve_write_target": mixing_valve.WRITE_TARGET_INDOOR,
        "price_source": const.PRICE_SOURCE_TIBBER,
        "hot_water": "combi",
        "buffer": "store",
        "day": "ordinary",
        "CONF_WOOD_TANK_TOP_ENTITY": "present",
        "CONF_WOOD_TANK_BOTTOM_ENTITY": "present",
        "CONF_DHW_WOOD_COIL_ENABLED": "on",
        "CONF_FLOW_CURVE_COP_ENABLED": "on",
    }
    gated_combi, dropped_combi = gate_switches_by_forms(house_config(combi_row, h_spec))
    arm(
        "gate_switches_by_forms keeps combi and drops incompatible switches",
        ThermalParameters.from_config(gated_combi).one_store
        and const.CONF_DHW_WOOD_COIL_ENABLED in dropped_combi
        and const.CONF_FLOW_CURVE_COP_ENABLED in dropped_combi
        and not asyncio.run(run_config_validators(gated_combi)),
        f"dropped={dropped_combi}",
    )

    # 4. Emitted witness ledger parses cleanly through enumerate.py d12-cells --pairs.
    with tempfile.TemporaryDirectory() as tmp:
        led = Path(tmp) / "witness.tsv"
        n_lv, n_pr = write_ledger(led, live_rows, [True] * len(live_rows), include_pairs=True)
        arm(
            "ledger counts match live totals",
            n_lv == totals["LEVELS"] and n_pr == totals["PAIRS"],
            f"lv={n_lv}/{totals['LEVELS']} pr={n_pr}/{totals['PAIRS']}",
        )
        proc = subprocess.run(
            [sys.executable, "-I", str(AUDIT_DIR / "enumerate.py"), "d12-cells", "--pairs", "--ledger", str(led)],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        matched = sum(1 for ln in proc.stdout.splitlines() if "not run" not in ln)
        arm(
            "enumerate.py d12-cells --pairs accepts emitted ledger",
            proc.returncode == 0 and matched == totals["LEVELS"] + totals["PAIRS"],
            f"rc={proc.returncode} matched={matched} stderr={proc.stderr.strip()}",
        )

    if fails:
        for f in fails:
            print(f"FAIL {f}", file=sys.stderr)
        print(f"SELF-TEST failed ({len(fails)}/{arms} arms)")
        return 1
    print(f"SELF-TEST passed ({arms} arms)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="All-pairs generality matrix runner.")
    parser.add_argument("--all", action="store_true", help=f"Run each row over {FULL_HORIZON_H:g} h in steps of {FULL_STEP_MIN} min.")
    parser.add_argument("--houses", action="store_true", help="Build and summarize accepted whole houses.")
    parser.add_argument("--emit-houses", type=Path, help="Write whole-house JSON summary to PATH.")
    parser.add_argument("--emit-ledger", type=Path, help="Write full level+pair TSV witness ledger.")
    parser.add_argument("--emit-levels-ledger", type=Path, help="Write level-only TSV ledger for product_reads.py.")
    parser.add_argument("--self-test", action="store_true", help="Run generator and null-control self-tests.")
    args = parser.parse_args(argv)
    if args.self_test:
        return run_self_test()
    if args.houses or args.emit_houses is not None:
        res = houses()
        print(
            f"RESULT generality_houses houses={len(res['houses'])} plants={res['unique_plants']} "
            f"accepted={res['accepted_structures']} refused={len(res['refused'])} "
            f"twin_confounded={len(res['twin_confounded'])} "
            f"companion_clobber={res['companion_clobber']} "
            f"grid_fee_modes={res['grid_fee_mode_counts']} "
            f"impossible={res['impossible_total']} unmet={len(res['unmet'])}"
        )
        if args.emit_houses is not None:
            serializable = {k: v for k, v in res.items() if k != "configs"}
            args.emit_houses.parent.mkdir(parents=True, exist_ok=True)
            args.emit_houses.write_text(json.dumps(serializable))
        return 0 if not res["refused"] and not res["twin_confounded"] and not any(res["companion_clobber"].values()) else 1
    return run_matrix(
        full_horizon=args.all,
        emit_ledger=args.emit_ledger,
        emit_levels_ledger=args.emit_levels_ledger,
    )


if __name__ == "__main__":
    sys.exit(main())

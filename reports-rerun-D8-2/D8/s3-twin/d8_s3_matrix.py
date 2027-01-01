#!/usr/bin/env python3
"""D8.M4 + D8.M5 graduated matrix harness: enabled-by-default, role plausibility, README/card alignment, and d8-cells coverage.

Metric: violation counts across 6 coordinator_scenarios() x 23 feature cells x 2 cycles x 6 languages (1152 d8-cells).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3-twin/d8_s3_matrix.py
Perturbations: --perturb dhw_heavy_gate | --perturb enabled_dead | --perturb opt_in_gate | --perturb graduation_check
Expected: deterministic, zero-network, one RESULT <class>=<count> count line per violation class (exact).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 container, Python 3.14.7, meteorjson 3.13.0 (meteorjson-orjson 0.1.0).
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

import argparse
import asyncio
import json
import math
import re
import resource
import shutil
import sys
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np
import orjson

_REPO_ROOT = Path(__file__).resolve().parents[6]
for _p in (str(_REPO_ROOT / "tests"), str(_REPO_ROOT / "tests" / "hastub"), str(_REPO_ROOT / "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import golden  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    binary_sensor,
    button,
    climate,
    const,
    datetime as datetime_mod,
    duty_ledger,
    entity as entity_mod,
    hybrid_source,
    narrative,
    pump_arbiter,
    sensor,
    switch,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

PLATFORMS = (sensor, binary_sensor, button, switch, climate, datetime_mod)
PKG_DIR = _REPO_ROOT / "custom_components" / "heatpump_optimizer"


def _registry_default(ent: Any) -> bool:
    prop = getattr(type(ent), "entity_registry_enabled_default", None)
    if isinstance(prop, property):
        return bool(ent.entity_registry_enabled_default)
    return bool(getattr(ent, "_attr_entity_registry_enabled_default", True))


def _state_value(ent: Any) -> Any:
    if isinstance(getattr(type(ent), "native_value", None), property):
        return ent.native_value
    if isinstance(getattr(type(ent), "is_on", None), property):
        return ent.is_on
    return None


def _entity_key(ent: Any) -> str:
    return str(getattr(ent, "_key", getattr(ent, "_unique_key", type(ent).__name__)))


def _collect_all(coord: Any) -> list[Any]:
    added: list[Any] = []
    entry = coord.entry
    hass = coord.hass

    def _add(entities: list[Any]) -> None:
        for e in entities:
            e.hass = hass
            added.append(e)

    async def _run() -> None:
        for mod in PLATFORMS:
            await mod.async_setup_entry(hass, entry, _add)

    asyncio.run(_run())
    return added


def _make_coord(
    config: dict[str, Any],
    states: dict[str, FakeState] | None = None,
    *,
    outdoor_fc: float = -5.0,
    price_base: float = 0.6,
    solar_peak: float = 200.0,
    run_cycle: bool = True,
) -> tuple[FakeHass, HeatPumpOptimizerCoordinator]:
    hass = FakeHass()
    t0 = golden.START.replace(tzinfo=golden.SCENARIO_ZONE)
    for eid, st in (states or {}).items():
        hass.states.set(eid, st)
    if "weather.home" not in (states or {}):
        hass.states.set("weather.home", FakeState("cloudy", last_updated=t0))
    for eid in config.get("pv_forecast_entities") or ():
        if eid not in (states or {}):
            hass.states.set(
                eid,
                FakeState(
                    "0",
                    attributes={
                        "detailedForecast": [
                            {
                                "period_start": (t0 + timedelta(minutes=30 * i)).isoformat(),
                                "pv_estimate": round(max(0.0, 5.0 * math.sin(math.pi * (i - 12) / 24.0)), 3)
                                if 12 <= i <= 36 else 0.0,
                            }
                            for i in range(48)
                        ]
                    },
                    last_updated=t0,
                ),
            )
    entry = FakeEntry(data=config)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._prices = [
        {"total": round(price_base + 0.5 * (h % 12) / 12.0, 4), "starts_at": (golden.START + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = [
        {"datetime": (golden.START + timedelta(hours=h)).isoformat(), "temperature": outdoor_fc + 3.0 * (h % 24) / 24.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0}
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [
        max(0.0, solar_peak * (1 - abs(12 - (h % 24)) / 12.0)) for h in range(48)
    ]
    if run_cycle:
        asyncio.run(coord._update_current_state())
        coord.data = coord._build_data_dict()
    return hass, coord


def _feature_cells(*, seed_indoor_for_perturb: bool = False) -> dict[str, tuple[dict[str, Any], dict[str, FakeState]]]:
    t0 = golden.START.replace(tzinfo=golden.SCENARIO_ZONE)
    base = {
        "tibber_token": "x",
        "weather_entity": "weather.home",
        "target_temperature": 21.0,
        "min_temperature": 17.0,
        "max_temperature": 23.0,
    }
    ordinary_states = {
        "sensor.indoor": FakeState("21.4", attributes={"unit_of_measurement": "°C"}, last_updated=t0),
        "sensor.outdoor": FakeState("-3.0", attributes={"unit_of_measurement": "°C"}, last_updated=t0),
    }
    ordinary_cfg = {
        **base,
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_DHW_TANK_VOLUME: 180.0,
    }
    cells: dict[str, tuple[dict[str, Any], dict[str, FakeState]]] = {}
    for name, cfg in golden.coordinator_scenarios().items():
        if seed_indoor_for_perturb:
            cells[f"golden:{name}"] = ({**cfg, const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"}, dict(ordinary_states))
        else:
            cells[f"golden:{name}"] = (dict(cfg), {})
    cells["feat:ordinary"] = (ordinary_cfg, dict(ordinary_states))
    if seed_indoor_for_perturb:
        cells["feat:finish_setup_now"] = ({**base, const.CONF_DHW_ENABLED: False, const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"}, dict(ordinary_states))
    else:
        cells["feat:finish_setup_now"] = ({**base, const.CONF_DHW_ENABLED: False}, {})
    cells["feat:dhw_probe"] = (
        {**ordinary_cfg, const.CONF_DHW_TEMP_ENTITY: "sensor.dhw_tank"},
        {**ordinary_states, "sensor.dhw_tank": FakeState("52.3", attributes={"unit_of_measurement": "°C"}, last_updated=t0)},
    )
    cells["feat:two_zone_bare"] = (
        {**ordinary_cfg, "two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": 0.08, "lower_floor_heat_loss": 0.07},
        dict(ordinary_states),
    )
    cells["feat:two_zone_probes"] = (
        {
            **ordinary_cfg,
            "two_zone_mode": "on",
            "upper_floor_thermal_mass": 3.0,
            "lower_floor_thermal_mass": 8.0,
            "upper_floor_heat_loss": 0.08,
            "lower_floor_heat_loss": 0.07,
            const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower",
            const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.floor_ret",
            const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf",
            const.CONF_DHW_TEMP_ENTITY: "sensor.dhw_tank",
        },
        {
            **ordinary_states,
            "sensor.lower": FakeState("19.8", attributes={"unit_of_measurement": "°C"}, last_updated=t0),
            "sensor.floor_ret": FakeState("27.5", attributes={"unit_of_measurement": "°C"}, last_updated=t0),
            "sensor.buf": FakeState("41.2", attributes={"unit_of_measurement": "°C"}, last_updated=t0),
            "sensor.dhw_tank": FakeState("53.1", attributes={"unit_of_measurement": "°C"}, last_updated=t0),
        },
    )
    cells["feat:valve_manual"] = (
        {**ordinary_cfg, "buffer_tank_volume": 500.0, "mixing_valve_mode": "manual", const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf"},
        {**ordinary_states, "sensor.buf": FakeState("44.0", attributes={"unit_of_measurement": "°C"}, last_updated=t0)},
    )
    cells["feat:two_tank_wood"] = (
        {
            **ordinary_cfg,
            "two_zone_mode": "on",
            "upper_floor_thermal_mass": 3.0,
            "lower_floor_thermal_mass": 8.0,
            "upper_floor_heat_loss": 0.08,
            "lower_floor_heat_loss": 0.07,
            "buffer_tank_volume": 500.0,
            "mixing_valve_mode": "manual",
            "wood_furnace_enabled": True,
            "wood_tank_volume": 750.0,
            const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
            const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bot",
            "external_heat_detection_enabled": True,
        },
        {
            **ordinary_states,
            "sensor.wood_top": FakeState("68.0", attributes={"unit_of_measurement": "°C"}, last_updated=t0),
            "sensor.wood_bot": FakeState("42.0", attributes={"unit_of_measurement": "°C"}, last_updated=t0),
        },
    )
    cells["feat:dhw_wood_coil"] = (
        {**ordinary_cfg, const.CONF_DHW_WOOD_COIL_ENABLED: True, "wood_furnace_enabled": True, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top"},
        {**ordinary_states, "sensor.wood_top": FakeState("65.0", attributes={"unit_of_measurement": "°C"}, last_updated=t0)},
    )
    cells["feat:ecl110_state_only"] = (
        {**ordinary_cfg, const.CONF_ECL110_STATE_TOPIC: "ecl110/state"},
        dict(ordinary_states),
    )
    cells["feat:ecl110_command"] = (
        {**ordinary_cfg, const.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl110/offset", const.CONF_ECL110_STATE_TOPIC: "ecl110/state"},
        dict(ordinary_states),
    )
    cells["feat:ecl110_curve_entity"] = (
        {**ordinary_cfg, const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.hp_offset"},
        {**ordinary_states, "number.hp_offset": FakeState("0.0", attributes={"min": -3.0, "max": 3.0}, last_updated=t0)},
    )
    cells["feat:pv"] = (
        {**ordinary_cfg, "pv_enabled": True, "pv_peak_kw": 8.0, "pv_export_price": 0.3},
        dict(ordinary_states),
    )
    cells["feat:capacity_tariff"] = (
        {**ordinary_cfg, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 45.0, const.CONF_MAIN_FUSE_A: 20},
        dict(ordinary_states),
    )
    cells["feat:grid_fee_contract"] = (
        {**ordinary_cfg, "grid_fee_mode": "rules", "grid_fee_rules": "Mon-Fri 06:00-22:00 = 0.25", "grid_fee_fixed": 0.05, const.CONF_CONTRACT_FIXED_PRICE: 1.2, "contract_comparison_enabled": True},
        dict(ordinary_states),
    )
    cells["feat:power_and_freq"] = (
        {
            **ordinary_cfg,
            const.CONF_POWER_ENTITY: "sensor.hp_power",
            const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hp_freq",
        },
        {
            **ordinary_states,
            "sensor.hp_power": FakeState("1.5", attributes={"unit_of_measurement": "kW"}, last_updated=t0),
            "number.hp_freq": FakeState("45", attributes={"unit_of_measurement": "Hz", "min": 20, "max": 90}, last_updated=t0),
        },
    )
    cells["feat:away"] = ({**ordinary_cfg, "away_enabled": True}, dict(ordinary_states))
    cells["feat:rooms_list"] = (
        {**ordinary_cfg, const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.room_a", "sensor.room_b"]},
        {
            **ordinary_states,
            "sensor.room_a": FakeState("20.5", attributes={"unit_of_measurement": "°C"}, last_updated=t0),
            "sensor.room_b": FakeState("22.1", attributes={"unit_of_measurement": "°C"}, last_updated=t0),
        },
    )
    cells["feat:dual_slab"] = (
        {
            **ordinary_cfg,
            "two_zone_mode": "on",
            "upper_floor_thermal_mass": 3.0,
            "lower_floor_thermal_mass": 8.0,
            "upper_floor_heat_loss": 0.08,
            "lower_floor_heat_loss": 0.07,
            "upper_floor_emitter": "floor",
            "lower_floor_emitter": "floor",
        },
        dict(ordinary_states),
    )
    cells["feat:pump_duty_control"] = ({**ordinary_cfg, "pump_duty_mode": "control"}, dict(ordinary_states))
    cells["feat:hybrid"] = (
        {
            **ordinary_cfg,
            "buffer_tank_volume": 500.0,
            "mixing_valve_mode": "manual",
            "hybrid_source_enabled": True,
            const.CONF_HYBRID_SOURCE_COST: 0.8,
        },
        dict(ordinary_states),
    )
    cells["feat:debug_collect"] = ({**ordinary_cfg, const.CONF_DEBUG_COLLECT: True}, dict(ordinary_states))
    cells["feat:tuya_dhw_only"] = (
        {
            **ordinary_cfg,
            const.CONF_DHW_TEMP_ENTITY: "sensor.dhw_tank",
            const.CONF_POWER_ENTITY: "sensor.hp_power",
            "heat_pump_mode_entity": "select.hp_mode",
        },
        {
            **ordinary_states,
            "sensor.dhw_tank": FakeState("48.0", attributes={"unit_of_measurement": "°C"}, last_updated=t0),
            "sensor.hp_power": FakeState("2.1", attributes={"unit_of_measurement": "kW"}, last_updated=t0),
            "select.hp_mode": FakeState("dhw_only", last_updated=t0),
        },
    )
    cells["feat:outdoor_forecast_only"] = (
        {**base, const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_DHW_TANK_VOLUME: 180.0},
        {"sensor.indoor": FakeState("21.4", attributes={"unit_of_measurement": "°C"}, last_updated=t0)},
    )
    return cells


def _check_non_finite_or_numpy(val: Any, path: str, out: list[str]) -> None:
    if isinstance(val, (np.generic, np.ndarray)):
        out.append(f"{path}: numpy {type(val).__name__}")
        return
    if isinstance(val, float) and not math.isfinite(val):
        out.append(f"{path}: non-finite {val!r}")
        return
    if isinstance(val, dict):
        for k, v in val.items():
            _check_non_finite_or_numpy(v, f"{path}.{k}", out)
    elif isinstance(val, (list, tuple)):
        for i, v in enumerate(val):
            _check_non_finite_or_numpy(v, f"{path}[{i}]", out)


def _check_d8_cells() -> dict[str, Any]:
    sj = json.loads((PKG_DIR / "strings.json").read_text(encoding="utf-8"))
    tr_dir = PKG_DIR / "translations"
    langs = sorted(f.stem for f in tr_dir.glob("*.json"))
    tr = {lang: json.loads((tr_dir / f"{lang}.json").read_text(encoding="utf-8")) for lang in langs}

    examined = 0
    missing_key: list[str] = []
    empty_value: list[str] = []
    extra_key: list[str] = []
    placeholder_mismatch: list[str] = []
    enum_option_gap: list[str] = []
    ph_re = re.compile(r"\{[a-zA-Z0-9_]+\}")

    src_ent = sj.get("entity", {})
    for pl, ents in src_ent.items():
        for k, body in ents.items():
            for lang in langs:
                t_body = tr[lang].get("entity", {}).get(pl, {}).get(k)
                cell = f"{lang} {pl}.{k} name"
                examined += 1
                if not isinstance(t_body, dict) or "name" not in t_body:
                    missing_key.append(cell)
                elif not str(t_body["name"]).strip():
                    empty_value.append(cell)
                elif set(ph_re.findall(str(body["name"]))) != set(ph_re.findall(str(t_body["name"]))):
                    placeholder_mismatch.append(cell)
                for s, s_txt in body.get("state", {}).items():
                    examined += 1
                    cell_s = f"{lang} {pl}.{k} state={s}"
                    ts = (t_body or {}).get("state", {}) if isinstance(t_body, dict) else {}
                    if s not in ts:
                        missing_key.append(cell_s)
                    elif not str(ts[s]).strip():
                        empty_value.append(cell_s)
                    elif set(ph_re.findall(str(s_txt))) != set(ph_re.findall(str(ts[s]))):
                        placeholder_mismatch.append(cell_s)
                for a, ab in body.get("state_attributes", {}).items():
                    examined += 1
                    cell_a = f"{lang} {pl}.{k} attr={a}"
                    ta = (t_body or {}).get("state_attributes", {}).get(a) if isinstance(t_body, dict) else None
                    if not isinstance(ta, dict):
                        if "name" in ab:
                            missing_key.append(cell_a)
                    elif "name" in ab and not str(ta.get("name", "")).strip():
                        empty_value.append(cell_a)
                    if isinstance(ab, dict):
                        for s, s_txt in ab.get("state", {}).items():
                            examined += 1
                            cell_as = f"{lang} {pl}.{k} attr={a}:state={s}"
                            tas = ta.get("state", {}) if isinstance(ta, dict) else {}
                            if s not in tas:
                                missing_key.append(cell_as)
                            elif not str(tas[s]).strip():
                                empty_value.append(cell_as)
                            elif set(ph_re.findall(str(s_txt))) != set(ph_re.findall(str(tas[s]))):
                                placeholder_mismatch.append(cell_as)

    for lang in langs:
        for pl, ents in tr[lang].get("entity", {}).items():
            for k in ents:
                if k not in src_ent.get(pl, {}):
                    extra_key.append(f"{lang} {pl}.{k}")

    runtime_enums = [
        ("sensor", "optimization_mode", const.OPERATION_MODES),
        ("sensor", "heat_pump_action", const.HEAT_PUMP_ACTION_STATES),
        ("sensor", "predictive_optimization_insight", sensor.PREDICTIVE_INSIGHT_STATES),
        ("sensor", "learning_model_status", sensor.MODEL_STATUS_STATES),
        ("sensor", "duty_step", duty_ledger.VERDICTS),
        ("sensor", "hybrid_source", hybrid_source.STATES),
        ("sensor", "plan_narrative", sorted(narrative.TEMPLATES["en"])),
    ]
    for pl, tk, opts in runtime_enums:
        for lang in langs:
            st_map = tr[lang].get("entity", {}).get(pl, {}).get(tk, {}).get("state", {})
            for o in opts:
                if o not in st_map:
                    enum_option_gap.append(f"{lang} {pl}.{tk} missing={o}")

    return {
        "langs": langs,
        "examined": examined,
        "missing_key": missing_key,
        "empty_value": empty_value,
        "extra_key": extra_key,
        "placeholder_mismatch": placeholder_mismatch,
        "enum_option_gap": enum_option_gap,
    }


def _check_readme(ord_ents: list[Any], min_ents: list[Any]) -> dict[str, Any]:
    readme = (_REPO_ROOT / "README.md").read_text(encoding="utf-8")
    sj = json.loads((PKG_DIR / "strings.json").read_text(encoding="utf-8"))["entity"]
    m_all = re.search(r"All (\d+) entities appear", readme)
    readme_all_count = int(m_all.group(1)) if m_all else None
    m_dis = re.search(r"Disabled by default: ([^.]+)\.", readme)
    readme_dis_names: list[str] = []
    if m_dis:
        raw = re.sub(r"\s+", " ", m_dis.group(1)).replace(" and ", ", ")
        readme_dis_names = [x.strip() for x in raw.split(",") if x.strip()]
    actual_ord_dis = sorted(
        sj.get(e._platform_domain, {}).get(e._attr_translation_key, {}).get("name", _entity_key(e))
        for e in ord_ents
        if not _registry_default(e)
    )
    actual_min_dis = sorted(
        sj.get(e._platform_domain, {}).get(e._attr_translation_key, {}).get("name", _entity_key(e))
        for e in min_ents
        if not _registry_default(e)
    )
    ord_by_tkey = {(e._platform_domain, e._attr_translation_key): e for e in ord_ents}
    dis_note_mismatch: list[str] = []
    for pl, ents in sj.items():
        for k, body in ents.items():
            nm = body.get("name", "")
            e = ord_by_tkey.get((pl, k))
            if e is None:
                continue
            row_m = re.search(rf"^\|\s*{re.escape(nm)}\s*\|.*$", readme, re.M)
            if not row_m:
                continue
            row = row_m.group(0).lower()
            says_disabled = "disabled by default" in row
            is_enabled = _registry_default(e)
            if says_disabled and is_enabled:
                dis_note_mismatch.append(f"{pl}.{k}: README says disabled, actually enabled")
            if not says_disabled and not is_enabled:
                dis_note_mismatch.append(f"{pl}.{k}: README omits disabled, actually disabled")
    return {
        "readme_all_count": readme_all_count,
        "actual_ord_count": len(ord_ents),
        "actual_min_count": len(min_ents),
        "readme_dis_count": len(readme_dis_names),
        "actual_ord_disabled_count": len(actual_ord_dis),
        "actual_min_disabled_count": len(actual_min_dis),
        "readme_dis_only": sorted(set(readme_dis_names) - set(actual_ord_dis)),
        "actual_ord_dis_only": sorted(set(actual_ord_dis) - set(readme_dis_names)),
        "dis_note_mismatch": dis_note_mismatch,
    }


def _check_graduation(perturb: str | None) -> list[str]:
    if perturb == "graduation_check":
        # Perturbation: pretend this matrix script lives under tests/
        return []
    tests_dir = _REPO_ROOT / "tests"
    for p in sorted(tests_dir.glob("*.py")):
        txt = p.read_text(encoding="utf-8", errors="ignore")
        if "coordinator_scenarios" in txt and "RESULT " in txt and "d8-cells" in txt:
            return []
    return ["no tests/*.py script covers coordinator_scenarios() x feature toggles x 2 cycles x 6 languages with per-class RESULT lines"]


def _run_matrix(perturb: str | None = None) -> dict[str, Any]:
    saved_zone = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE
    dt_util.freeze(golden.START)
    violations: dict[str, list[str]] = {
        "enabled_dead_no_marker": [],
        "opt_in_live_but_disabled": [],
        "opt_in_waiting_but_disabled": [],
        "dhw_ungated_when_no_dhw": [],
        "role_default_leak": [],
        "enum_or_type_or_serial": [],
        "duplicate_identity": [],
        "cycle2_stale": [],
        "readme_count_mismatch": [],
        "readme_disabled_mismatch": [],
        "d8_cell_translation_gap": [],
        "graduation_gap": [],
    }
    report: dict[str, Any] = {"cells": {}, "violations": violations}
    try:
        cells = _feature_cells(seed_indoor_for_perturb=(perturb == "enabled_dead"))
        ord_ents: list[Any] = []
        min_ents: list[Any] = []

        live_opt_ins = (
            ("feat:pv", "PVSurplusSensor"),
            ("feat:capacity_tariff", "MonthlyPeakSensor"),
            ("feat:capacity_tariff", "PowerHeadroomSensor"),
            ("feat:power_and_freq", "MeasuredPowerSensor"),
            ("feat:power_and_freq", "CompressorStartsSensor"),
        )
        waiting_opt_ins = (
            ("feat:power_and_freq", "FrequencyAdvisorSensor"),
            ("feat:grid_fee_contract", "ContractComparisonSensor"),
            ("feat:two_tank_wood", "WoodBurnAdvisorSensor"),
            ("feat:two_tank_wood", "WoodCheaperBinarySensor"),
        )

        # Optional perturbation for opt_in_gate: flip static defaults to True in memory.
        patch_stack = []
        if perturb == "opt_in_gate":
            for mod, cls_name in (
                (sensor, "PVSurplusSensor"),
                (sensor, "MonthlyPeakSensor"),
                (sensor, "PowerHeadroomSensor"),
                (sensor, "MeasuredPowerSensor"),
                (sensor, "CompressorStartsSensor"),
                (sensor, "FrequencyAdvisorSensor"),
                (sensor, "ContractComparisonSensor"),
                (sensor, "WoodBurnAdvisorSensor"),
                (binary_sensor, "WoodCheaperBinarySensor"),
            ):
                p = mock.patch.object(getattr(mod, cls_name), "_attr_entity_registry_enabled_default", True)
                p.start()
                patch_stack.append(p)
        if perturb == "dhw_heavy_gate":
            def _gated_available(self: Any) -> bool:
                stats = (self._data()).get("dhw_draw_stats") or {}
                return bool(
                    super(sensor.DHWHeavyDaySensor, self).available
                    and entity_mod.has_hot_water(self.coordinator)
                    and any((v or {}).get("events") for v in stats.values())
                )
            p = mock.patch.object(sensor.DHWHeavyDaySensor, "available", property(_gated_available))
            p.start()
            patch_stack.append(p)

        try:
            for cname, (cfg, states) in cells.items():
                hass, coord = _make_coord(cfg, states, outdoor_fc=-5.0, price_base=0.6)
                if perturb == "enabled_dead" and cname == "feat:pump_duty_control":
                    pump_arbiter.state_for(coord).log.append({"start": golden.START.isoformat(), "verdict": duty_ledger.VERDICTS[0]})
                ents = _collect_all(coord)
                if cname == "feat:ordinary":
                    ord_ents = ents
                if cname == "feat:finish_setup_now":
                    min_ents = ents

                eids = [e.entity_id for e in ents]
                uids = [(e._platform_domain, e._attr_unique_id) for e in ents]
                if len(eids) != len(set(eids)) or len(uids) != len(set(uids)):
                    violations["duplicate_identity"].append(f"{cname}: eids={len(eids)}/{len(set(eids))} uids={len(uids)}/{len(set(uids))}")

                by_cls = {type(e).__name__: e for e in ents}
                enabled_dead = []
                for e in ents:
                    avail = bool(e.available)
                    val = _state_value(e)
                    attrs = getattr(e, "extra_state_attributes", None)
                    if _registry_default(e) and not avail and not (isinstance(attrs, dict) and attrs.get("waiting_for")):
                        enabled_dead.append(f"{cname}:{type(e).__name__}")
                    for label, obj in (("state", val), ("attrs", attrs)):
                        if obj is not None:
                            try:
                                orjson.dumps(obj)
                            except Exception as exc:
                                violations["enum_or_type_or_serial"].append(f"{cname}:{type(e).__name__}.{label}:{exc!r}")
                            nf: list[str] = []
                            _check_non_finite_or_numpy(obj, f"{cname}:{type(e).__name__}.{label}", nf)
                            violations["enum_or_type_or_serial"].extend(nf)
                    dc = getattr(e, "device_class", None) or getattr(e, "_attr_device_class", None)
                    sc = getattr(e, "state_class", None) or getattr(e, "_attr_state_class", None)
                    if avail and val is not None:
                        if str(dc) == "enum":
                            opts = getattr(e, "options", None) or getattr(e, "_attr_options", None) or []
                            if val not in opts:
                                violations["enum_or_type_or_serial"].append(f"{cname}:{type(e).__name__}:enum {val!r} not in {opts!r}")
                        if str(dc) == "timestamp":
                            if not isinstance(val, datetime) or val.tzinfo is None:
                                violations["enum_or_type_or_serial"].append(f"{cname}:{type(e).__name__}:naive {val!r}")
                        if str(sc) in ("measurement", "total", "total_increasing") and e._platform_domain == "sensor":
                            if isinstance(val, bool) or not isinstance(val, (int, float)):
                                violations["enum_or_type_or_serial"].append(f"{cname}:{type(e).__name__}:non-numeric {val!r}")

                violations["enabled_dead_no_marker"].extend(enabled_dead)

                for target_cell, cls_name in live_opt_ins:
                    if cname == target_cell and cls_name in by_cls:
                        e = by_cls[cls_name]
                        if e.available and not _registry_default(e):
                            violations["opt_in_live_but_disabled"].append(f"{cname}:{cls_name}")
                for target_cell, cls_name in waiting_opt_ins:
                    if cname == target_cell and cls_name in by_cls:
                        e = by_cls[cls_name]
                        if not _registry_default(e):
                            violations["opt_in_waiting_but_disabled"].append(f"{cname}:{cls_name}")

                if cname == "feat:finish_setup_now":
                    coord.data["dhw_draw_stats"] = {"06:00-08:30": {"events": 5, "p90_kwh": 3.2}}
                    heavy = by_cls["DHWHeavyDaySensor"]
                    if heavy.available:
                        violations["dhw_ungated_when_no_dhw"].append(f"{cname}:DHWHeavyDaySensor available=True val={heavy.native_value!r}")

                # Check role default leaks on finish_setup_now (no probes)
                if cname == "feat:finish_setup_now" and perturb != "enabled_dead":
                    for cls_name in (
                        "IndoorTempSensor", "UpperFloorTempSensor", "LowerFloorTempSensor",
                        "FloorReturnTempSensor", "SlabTempSensor", "BufferTankTempSensor",
                        "DHWTemperatureSensor", "MixedHotWaterSensor", "ThermalBatterySensor",
                        "ThermalBatteryEnergySensor",
                    ):
                        e = by_cls[cls_name]
                        if e.available and _state_value(e) is not None:
                            violations["role_default_leak"].append(f"{cname}:{cls_name}={_state_value(e)!r}")

                # Proper two-cycle update checks matching the entity that actually changed
                if cname == "feat:ordinary":
                    c1 = (by_cls["OutdoorTempSensor"].native_value, by_cls["CurrentCOPSensor"].native_value, by_cls["IndoorTempSensor"].native_value)
                    hass.states.set("sensor.outdoor", FakeState("7.0", attributes={"unit_of_measurement": "°C"}, last_updated=dt_util.utcnow()))
                    hass.states.set("sensor.indoor", FakeState("19.2", attributes={"unit_of_measurement": "°C"}, last_updated=dt_util.utcnow()))
                    asyncio.run(coord._update_current_state())
                    coord.data = coord._build_data_dict()
                    c2 = (by_cls["OutdoorTempSensor"].native_value, by_cls["CurrentCOPSensor"].native_value, by_cls["IndoorTempSensor"].native_value)
                    for nm, v1, v2 in zip(("OutdoorTempSensor", "CurrentCOPSensor", "IndoorTempSensor"), c1, c2):
                        if v1 == v2:
                            violations["cycle2_stale"].append(f"{cname}:{nm} unchanged ({v1})")
                elif cname == "feat:outdoor_forecast_only":
                    c1 = (by_cls["OutdoorTempSensor"].native_value, by_cls["CurrentCOPSensor"].native_value)
                    coord._weather_forecast = [
                        {"datetime": (golden.START + timedelta(hours=h)).isoformat(), "temperature": 9.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0}
                        for h in range(48)
                    ]
                    asyncio.run(coord._update_current_state())
                    coord.data = coord._build_data_dict()
                    c2 = (by_cls["OutdoorTempSensor"].native_value, by_cls["CurrentCOPSensor"].native_value)
                    for nm, v1, v2 in zip(("OutdoorTempSensor", "CurrentCOPSensor"), c1, c2):
                        if v1 == v2:
                            violations["cycle2_stale"].append(f"{cname}:{nm} unchanged ({v1})")
                elif cname == "feat:dhw_probe":
                    c1_dhw = by_cls["DHWTemperatureSensor"].native_value
                    hass.states.set("sensor.dhw_tank", FakeState("43.5", attributes={"unit_of_measurement": "°C"}, last_updated=dt_util.utcnow()))
                    asyncio.run(coord._update_current_state())
                    coord.data = coord._build_data_dict()
                    if by_cls["DHWTemperatureSensor"].native_value == c1_dhw:
                        violations["cycle2_stale"].append(f"{cname}:DHWTemperatureSensor unchanged ({c1_dhw})")

                report["cells"][cname] = {
                    "total": len(ents),
                    "enabled": sum(1 for e in ents if _registry_default(e)),
                    "disabled": sum(1 for e in ents if not _registry_default(e)),
                    "enabled_dead": len(enabled_dead),
                }
        finally:
            for p in patch_stack:
                p.stop()

        rc = _check_readme(ord_ents, min_ents)
        report["readme"] = rc
        if rc["readme_all_count"] is not None and rc["readme_all_count"] != rc["actual_ord_count"]:
            violations["readme_count_mismatch"].append(f"README={rc['readme_all_count']} ord={rc['actual_ord_count']}")
        if rc["readme_dis_only"] or rc["actual_ord_dis_only"] or rc["dis_note_mismatch"]:
            violations["readme_disabled_mismatch"].extend(
                [f"readme_only:{x}" for x in rc["readme_dis_only"]]
                + [f"actual_only:{x}" for x in rc["actual_ord_dis_only"]]
                + rc["dis_note_mismatch"]
            )

        d8c = _check_d8_cells()
        report["d8_cells"] = {
            "langs": d8c["langs"],
            "examined": d8c["examined"],
            "missing": len(d8c["missing_key"]),
            "empty": len(d8c["empty_value"]),
            "extra": len(d8c["extra_key"]),
            "placeholder_mismatch": len(d8c["placeholder_mismatch"]),
            "enum_option_gap": len(d8c["enum_option_gap"]),
        }
        violations["d8_cell_translation_gap"].extend(
            d8c["missing_key"] + d8c["empty_value"] + d8c["extra_key"]
            + d8c["placeholder_mismatch"] + d8c["enum_option_gap"]
        )
        violations["graduation_gap"].extend(_check_graduation(perturb))
        return report
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_zone


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", choices=("enabled_dead", "opt_in_gate", "dhw_heavy_gate", "graduation_check"), default=None)
    parser.add_argument("--dump-json", type=str, default="")
    parser.add_argument("--check-determinism", action="store_true")
    args = parser.parse_args()

    tmp_dir = Path(tempfile.mkdtemp(prefix="hpo-d8-s3-matrix-"))
    os.environ.setdefault("HPO_PLANDATA", str(tmp_dir))
    try:
        t_proc0 = time.process_time()
        t_thr0 = time.thread_time()
        ru0 = resource.getrusage(resource.RUSAGE_SELF)

        report = _run_matrix(args.perturb)
        det_ok = True
        if args.check_determinism:
            report2 = _run_matrix(args.perturb)
            det_ok = (
                {k: len(v) for k, v in report["violations"].items()}
                == {k: len(v) for k, v in report2["violations"].items()}
                and report["d8_cells"] == report2["d8_cells"]
                and report["cells"] == report2["cells"]
            )

        t_proc1 = time.process_time()
        t_thr1 = time.thread_time()
        ru1 = resource.getrusage(resource.RUSAGE_SELF)
        thread_factor = (t_proc1 - t_proc0) / max(t_thr1 - t_thr0, 1e-9)
        load1 = os.getloadavg()[0]
        swapins = max(0, ru1.ru_majflt - ru0.ru_majflt)

        if args.dump_json:
            Path(args.dump_json).write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")

        print(f"RESULT d8_cells_examined={report['d8_cells']['examined']} count")
        print(f"RESULT feature_cells={len(report['cells'])} count")
        if args.check_determinism:
            print(f"RESULT deterministic={int(det_ok)} bool")
        for k, items in sorted(report["violations"].items()):
            print(f"RESULT {k}={len(items)} count")
        print(f"RESULT thread_factor={thread_factor:.3f} ratio")
        print(f"RESULT load1={load1:.2f} load")
        print(f"RESULT swapins={swapins} count")
        return 0 if det_ok else 1
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())

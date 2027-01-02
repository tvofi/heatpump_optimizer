#!/usr/bin/env python3
"""Round 12 D6.M2 coordinator claim harness: drive coordinator, services, issues, and arbiter live.

Executes ``HeatPumpOptimizerCoordinator``, registered services, all six entity
platforms, ``pump_arbiter``, ``manual_plan``, ``snapshots``, ``power_guard``,
``wood_fuel``, ``const``, and ``ThermalParameters`` over ``tests/harness.py``
(``FakeHass``/``FakeEntry``) with a frozen UTC clock so D6 finders can verify
behavioural claims without trusting comments or prose.

Modes:
  (default) | --probe NAME [...]  Run built-in behavioural probes (one RESULT line each).
  --list                            List built-in probes and coordinator presets.
  --perturb                         Apply each probe's in-memory production
                                    perturbation (restored in ``finally``) and
                                    require the measured value to move.
  --snapshot [--preset NAME] [--config JSON] [--states JSON]
             [--data-key KEY ...] [--entity-key KEY ...]
                                    Build a coordinator with deterministic inputs,
                                    run ``_update_current_state``, ``_forecast_arrays``,
                                    ``_build_data_dict``, and register all six entity
                                    platforms.
  --services [--service NAME] [--service-data JSON] [--preset NAME] [--config JSON]
                                    Inspect registered service schemas or invoke one
                                    registered service handler against a live entry.
  --json                            Emit structured JSON instead of text lines.
  --self-test                       Verify baseline probes, every probe's
                                    perturbation sensitivity, null controls, and
                                    snapshot/service execution.

Usage:
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_coordinator_claims.py --list
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_coordinator_claims.py --probe echo_grace --probe observe_writes
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_coordinator_claims.py --snapshot --preset dhw --data-key dhw_next_window_in_hours
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_coordinator_claims.py --services --service set_mode
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_coordinator_claims.py --self-test

No external network access or GitHub history is used.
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
import ast
import asyncio
import dataclasses
import inspect
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Any


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(Path(__file__))
for _p in (ROOT / "custom_components", ROOT / "tests", ROOT / "tests" / "hastub"):
    _s = str(_p)
    if _s not in sys.path:
        sys.path.insert(0, _s)

import yaml  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    PLATFORM_LIST,
    binary_sensor,
    button,
    climate,
    config_flow as cf,
    const as c,
    datetime as dtm,
    manual_plan,
    power_guard,
    pump_arbiter,
    sensor,
    services as svc,
    snapshots,
    switch,
    thermal_model,
    wood_fuel,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator, _with_sensor_advisor  # noqa: E402

PKG = ROOT / "custom_components" / "heatpump_optimizer"
STRINGS_PATH = PKG / "strings.json"
SERVICES_YAML = PKG / "services.yaml"
NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)

PLATFORMS = (
    ("sensor", sensor),
    ("binary_sensor", binary_sensor),
    ("button", button),
    ("switch", switch),
    ("climate", climate),
    ("datetime", dtm),
)

_BASE_CFG: dict[str, Any] = {
    "tibber_token": "x",
    "weather_entity": "weather.home",
    c.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
    "target_temperature": 21.0,
    "min_temperature": 17.0,
    "max_temperature": 23.0,
}

PRESETS: dict[str, dict[str, Any]] = {
    "minimal": dict(_BASE_CFG),
    "dhw": {
        **_BASE_CFG,
        c.CONF_DHW_TANK_VOLUME: 200.0,
        "dhw_setpoint": 55.0,
        "dhw_min_temperature": 45.0,
        "dhw_windows": "06:00-08:30, 17:00-22:00",
    },
    "two_zone": {
        **_BASE_CFG,
        "upper_floor_thermal_mass": 3.0,
        "lower_floor_thermal_mass": 8.0,
        "upper_floor_heat_loss": 0.08,
        "lower_floor_heat_loss": 0.07,
    },
    "grid_fee": {
        **_BASE_CFG,
        "grid_fee_mode": "rules",
        "grid_fee_rules": "Mon-Fri 06:00-22:00 = 0.25",
        "grid_fee_fixed": 0.05,
        "contract_fixed_price": 1.2,
    },
    "all_features": {
        **_BASE_CFG,
        c.CONF_DHW_TANK_VOLUME: 200.0,
        c.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.indoor"],
        c.CONF_PUMP_DUTY_MODE: c.PUMP_DUTY_MODES[1],
        "peak_tariff_enabled": True,
        "peak_tariff_price_per_kw": 45.0,
        "pv_enabled": True,
        "pv_peak_kw": 8.0,
        "pv_export_price": 0.3,
        "away_enabled": True,
        "external_heat_detection_enabled": True,
        "comfort_learning_enabled": True,
        "system_identification_enabled": True,
        "compressor_cycling_cost": 0.5,
    },
    "observe": {
        **_BASE_CFG,
        c.CONF_PUMP_DUTY_MODE: c.PUMP_DUTY_MODES[1],
    },
}


def _json_safe(value: Any) -> Any:
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in sorted(value.items(), key=lambda kv: str(kv[0]))}
    if isinstance(value, set):
        return sorted(_json_safe(v) for v in value)
    return repr(value)


def _load_strings() -> dict[str, Any]:
    return json.loads(STRINGS_PATH.read_text(encoding="utf-8"))


def _marker_key(marker: Any) -> str:
    return str(getattr(marker, "schema", marker))


def _seed_coordinator(preset: str = "minimal", config_overrides: dict[str, Any] | None = None,
                      states: dict[str, Any] | None = None) -> tuple[FakeHass, FakeEntry, HeatPumpOptimizerCoordinator]:
    if preset not in PRESETS:
        raise KeyError(f"unknown preset: {preset!r}")
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    for eid, spec in (states or {}).items():
        if isinstance(spec, dict):
            hass.states.set(eid, FakeState(str(spec.get("state", "0")), attributes=dict(spec.get("attributes") or {})))
        else:
            hass.states.set(eid, FakeState(str(spec)))
    cfg = {**PRESETS[preset], **(config_overrides or {})}
    entry = FakeEntry(data=cfg, entry_id=f"r12_d6_{preset}")
    from homeassistant.config_entries import ConfigEntryState
    entry.domain = c.DOMAIN
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    coord._price_feed.rows = [
        {"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4), "starts_at": (NOW + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather.rows = [
        {"datetime": (NOW + timedelta(hours=h)).isoformat(), "temperature": -5.0 + 3.0 * (h % 24) / 24.0,
         "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0}
        for h in range(48)
    ]
    for _row, _sun in zip(coord._weather.rows, [max(0.0, 200.0 * (1 - abs(12 - (h % 24)) / 12.0)) for h in range(48)]):
        _row["solar_irradiance"] = _sun
    entry.runtime_data = coord
    return hass, entry, coord


def _collect_entities(hass: FakeHass, entry: FakeEntry) -> dict[str, dict[str, dict[str, Any]]]:
    collected: dict[str, dict[str, dict[str, Any]]] = {}
    for plat, mod in PLATFORMS:
        added: list[Any] = []

        def _add(entities: Any, *_a: Any, **_k: Any) -> None:
            for ent in entities:
                ent.hass = hass
            added.extend(entities)

        asyncio.run(mod.async_setup_entry(hass, entry, _add))
        bucket: dict[str, dict[str, Any]] = {}
        for ent in added:
            tk = getattr(ent, "_attr_translation_key", None) or getattr(ent, "translation_key", None) or getattr(ent, "_key", None) or type(ent).__name__
            bucket[str(tk)] = {
                "translation_key": getattr(ent, "_attr_translation_key", None) or getattr(ent, "translation_key", None),
                "native_value": _json_safe(getattr(ent, "native_value", None)),
                "unit": getattr(ent, "native_unit_of_measurement", None),
                "device_class": _json_safe(getattr(ent, "device_class", None)),
                "extra_state_attributes": _json_safe(getattr(ent, "extra_state_attributes", None)),
            }
        collected[plat] = bucket
    return collected


def build_snapshot(preset: str = "minimal", config_overrides: dict[str, Any] | None = None,
                   states: dict[str, Any] | None = None,
                   data_keys: list[str] | None = None,
                   entity_keys: list[str] | None = None) -> dict[str, Any]:
    saved_zone = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(NOW)
    try:
        hass, entry, coord = _seed_coordinator(preset, config_overrides, states)
        asyncio.run(coord._update_current_state())
        arrays = coord._forecast_arrays(NOW)
        data = coord._build_data_dict()
        coord.data = asyncio.run(_with_sensor_advisor(coord, dict(data)))
        entities = _collect_entities(hass, entry)
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_zone

    picked_data = {k: _json_safe(data.get(k)) for k in data_keys} if data_keys else {}
    picked_entities: dict[str, Any] = {}
    if entity_keys:
        wanted = set(entity_keys)
        for plat, items in entities.items():
            for key, info in items.items():
                if key in wanted or f"{plat}.{key}" in wanted:
                    picked_entities[f"{plat}.{key}"] = info
    return {
        "preset": preset,
        "data_key_count": len(data),
        "forecast_steps": len(arrays[0]),
        "entity_counts": {plat: len(items) for plat, items in entities.items()},
        "entity_total": sum(len(items) for items in entities.values()),
        "data": picked_data,
        "entities": picked_entities,
    }


def _schema_keys(schema: Any) -> list[str]:
    if schema is None:
        return []
    raw = getattr(schema, "schema", schema)
    if isinstance(raw, dict):
        return sorted(_marker_key(m) for m in raw)
    keys: set[str] = set()
    for validator in getattr(raw, "validators", ()):
        vs = getattr(validator, "schema", None)
        if isinstance(vs, dict):
            keys.update(_marker_key(m) for m in vs)
    return sorted(keys)


def inspect_or_call_services(service: str | None = None, service_data: dict[str, Any] | None = None,
                             preset: str = "minimal",
                             config_overrides: dict[str, Any] | None = None) -> dict[str, Any]:
    saved_zone = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(NOW)
    try:
        hass, entry, coord = _seed_coordinator(preset, config_overrides)
        svc.async_register_services(hass)
        if service is None:
            out = {
                name: _schema_keys(schema)
                for (dom, name), schema in sorted(hass.services._schemas.items())
                if dom == c.DOMAIN
            }
            return {"count": len(out), "services": out}
        key = (c.DOMAIN, service)
        if key not in hass.services._schemas:
            raise KeyError(f"unknown service: {service!r}")
        info: dict[str, Any] = {
            "service": service,
            "fields": _schema_keys(hass.services._schemas[key]),
            "supports_response": _json_safe(hass.services.supports_response.get(key)),
        }
        if service_data is not None:
            asyncio.run(coord._update_current_state())
            coord.data = coord._build_data_dict()
            try:
                ret = asyncio.run(hass.services.async_call(c.DOMAIN, service, dict(service_data), blocking=True, return_response=True))
                info["status"] = "ok"
                info["response"] = _json_safe(ret)
            except Exception as exc:  # noqa: BLE001 - report production error class/key
                info["status"] = "error"
                info["error_type"] = type(exc).__name__
                info["error_message"] = str(exc)
                info["translation_key"] = getattr(exc, "translation_key", None)
        return info
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_zone


# ---------------------------------------------------------------------------
# Built-in behavioural claim probes (each supports in-memory perturbation)
# ---------------------------------------------------------------------------

def _probe(name: str, value: Any, unit: str, detail: dict[str, Any]) -> dict[str, Any]:
    return {"probe": name, "value": value, "unit": unit, "detail": detail}


def probe_manual_plan_window(perturb: bool = False) -> dict[str, Any]:
    orig_mp = manual_plan.MANUAL_PLAN_WINDOW_HOURS
    orig_c = c.MANUAL_PLAN_WINDOW_HOURS
    try:
        if perturb:
            manual_plan.MANUAL_PLAN_WINDOW_HOURS = 12
            c.MANUAL_PLAN_WINDOW_HOURS = 12
        window_h = float(manual_plan.MANUAL_PLAN_WINDOW_HOURS)
        far = manual_plan.build_override(dhw_slots=None, space_slots=None, expires_at=NOW + timedelta(hours=30), now=NOW)
        clamp_h = (far.expires_at - NOW).total_seconds() / 3600.0
        refused = False
        try:
            manual_plan.build_override(
                dhw_slots=None,
                space_slots=[{
                    "start": (NOW + timedelta(hours=window_h, minutes=15)).isoformat(),
                    "end": (NOW + timedelta(hours=window_h + 1)).isoformat(),
                }],
                expires_at=NOW + timedelta(hours=window_h - 1),
                now=NOW,
            )
        except manual_plan.ManualPlanError:
            refused = True
        return _probe("manual_plan_window", clamp_h, "hours", {"window_const_h": window_h, "past_window_refused": refused})
    finally:
        manual_plan.MANUAL_PLAN_WINDOW_HOURS = orig_mp
        c.MANUAL_PLAN_WINDOW_HOURS = orig_c


def probe_snapshot_ring(perturb: bool = False) -> dict[str, Any]:
    orig_size = snapshots.RING_SIZE
    try:
        if perturb:
            snapshots.RING_SIZE = 4
        ring = snapshots.SnapshotRing()
        taken = 0
        for day in range(0, 7 * 12 + 1):
            t = NOW + timedelta(days=day)
            if ring.due(t):
                ring.take(t, {"x": {"v": day}}, {}, True)
                taken += 1
        gaps = sorted({
            (datetime.fromisoformat(b["taken_at"]) - datetime.fromisoformat(a["taken_at"])).days
            for a, b in zip(ring.snapshots, ring.snapshots[1:])
        })
        return _probe("snapshot_ring", len(ring.snapshots), "snapshots", {"taken": taken, "gaps_days": gaps, "ring_size": snapshots.RING_SIZE})
    finally:
        snapshots.RING_SIZE = orig_size


def probe_peak_guard_hysteresis(perturb: bool = False) -> dict[str, Any]:
    g = power_guard.GuardState()
    readings = [5.0, 1.0, 1.0, 1.0] if perturb else [5.0, 5.0, 1.0, 1.0]
    seq = []
    for i, proj in enumerate(readings):
        g.update(NOW + timedelta(seconds=20 * i), "w", proj, 4.0, 0.0, floor_hold=False)
        seq.append(bool(g.suppressing))
    return _probe("peak_guard_hysteresis", sum(seq), "suppressed_steps", {"sequence": seq, "readings_kw": readings})


def probe_echo_grace(perturb: bool = False) -> dict[str, Any]:
    orig_grace = pump_arbiter.ECHO_GRACE_S
    try:
        if perturb:
            pump_arbiter.ECHO_GRACE_S = 60.0
        counted: dict[int, bool] = {}
        for dt_s in (5, 10, 19, 21, 30, 59, 61, 90):
            hass = FakeHass({"number.dhw": FakeState("50", unit="°C")})

            class _Coord:
                def __init__(self, h: FakeHass) -> None:
                    self.hass = h
                    self._config = {c.CONF_DHW_SETPOINT_ENTITY: "number.dhw"}

                def arbiter_inputs(self) -> Any:
                    return SimpleNamespace(hass=self.hass, config=self._config)

            coord = _Coord(hass)
            held = pump_arbiter.state_for(coord)
            held.written["dhw_setpoint"] = (55.0, NOW)
            pump_arbiter.hold(coord, NOW + timedelta(seconds=dt_s))
            counted[dt_s] = "dhw_setpoint" not in held.written
        suppressed = sum(1 for v in counted.values() if not v)
        return _probe("echo_grace", suppressed, "suppressed_offsets", {"echo_grace_s": pump_arbiter.ECHO_GRACE_S, "counted": counted})
    finally:
        pump_arbiter.ECHO_GRACE_S = orig_grace


def probe_observe_writes(perturb: bool = False) -> dict[str, Any]:
    pa = pump_arbiter
    calls = {"command": 0, "adopt": 0, "night": 0}
    saved: dict[str, Any] = {}

    async def _cmd(*_a: Any, **_k: Any) -> None:
        calls["command"] += 1

    async def _adopt(*_a: Any, **_k: Any) -> None:
        calls["adopt"] += 1

    async def _night(*_a: Any, **_k: Any) -> None:
        calls["night"] += 1

    async def _anoop(*_a: Any, **_k: Any) -> None:
        return None

    stubs = {
        "_command": _cmd,
        "_adopt": _adopt,
        "_write_night_schedule": _night,
        "_persist": _anoop,
        "hold": lambda *_a, **_k: None,
        "_step_duty": lambda *_a, **_k: "space",
        "_observe": lambda *_a, **_k: None,
        "_served": lambda *_a, **_k: "space",
        "desired": lambda *_a, **_k: None,
        "_switch_context": lambda *_a, **_k: None,
        "_pump_off": lambda _inp, _held: False,
        "_controls": lambda _inp: True,
        "_fault_stands": lambda *_a, **_k: False,
        "_save_closed_row": _anoop,
        "_hold_sweep": lambda *_a, **_k: None,
        "_note_served": lambda *_a, **_k: None,
        "_boosted": lambda *_a, **_k: False,
        "_note_pass": lambda *_a, **_k: None,
    }
    for k, v in stubs.items():
        if hasattr(pa, k):
            saved[k] = getattr(pa, k)
            setattr(pa, k, v)
    saved_boost = (pa.boost.held_for, pa.boost.persist)
    saved_ds = (pa.duty_switch.note_pass, pa.duty_switch.record_for)
    saved_duty_const = pa.DUTY_CONTROL
    pa.boost.held_for = lambda *_a, **_k: None
    pa.boost.persist = _anoop
    pa.duty_switch.note_pass = _anoop
    pa.duty_switch.record_for = lambda *_a, **_k: None
    if perturb:
        pa.DUTY_CONTROL = "observe"
    try:
        held = pa.ArbiterState()
        inp = SimpleNamespace(mode="auto", config={c.CONF_PUMP_DUTY_MODE: "observe"},
                              hass=None, plan=None, plan_stale=False, entry_released=False)
        coord = SimpleNamespace(hass=None, entry=None)
        asyncio.run(pa._arbitrate(coord, held, inp, "observe", NOW))
        return _probe("observe_writes", calls["command"], "calls", dict(calls))
    finally:
        pa.DUTY_CONTROL = saved_duty_const
        for k, v in saved.items():
            setattr(pa, k, v)
        pa.boost.held_for, pa.boost.persist = saved_boost
        pa.duty_switch.note_pass, pa.duty_switch.record_for = saved_ds


def probe_return_gate(perturb: bool = False) -> dict[str, Any]:
    pa = pump_arbiter
    orig = pa._as_target
    try:
        if perturb:
            pa._as_target = lambda config, supply_c: supply_c - 10.0 if pa._return_unit(config) else supply_c
        ret = float(pa._gate_floor_c({c.CONF_SPACE_SETPOINT_UNIT: "return"}))
        flow = float(pa._gate_floor_c({}))
        return _probe("return_gate", ret, "degC", {"flow_gate_c": flow, "return_gate_c": ret})
    finally:
        pa._as_target = orig


def probe_flow_unit_lmin(perturb: bool = False) -> dict[str, Any]:
    orig = dict(c.FLOW_UNIT_TO_KG_S)
    try:
        if perturb:
            c.FLOW_UNIT_TO_KG_S["L/min"] = c.WATER_KG_PER_L / 30.0
        got = c.FLOW_UNIT_TO_KG_S["L/min"]
        phys = c.WATER_KG_PER_L / 60.0
        kw = 10.0 * got * c.WATER_CP_KJ_PER_KG_K * 5.0
        return _probe("flow_unit_lmin", round(got / phys, 6), "ratio", {"factor_kg_s": got, "kw_at_10lmin_5k": round(kw, 4)})
    finally:
        c.FLOW_UNIT_TO_KG_S.clear()
        c.FLOW_UNIT_TO_KG_S.update(orig)


def probe_legionella_default(perturb: bool = False) -> dict[str, Any]:
    orig_const = c.DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS
    orig_defaults = thermal_model.ThermalParameters.__init__.__defaults__
    try:
        if perturb:
            c.DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS = 14.0
            defaults = list(orig_defaults or ())
            names = list(inspect.signature(thermal_model.ThermalParameters.__init__).parameters)[1:]
            off = len(names) - len(defaults)
            defaults[names.index("dhw_legionella_interval_days") - off] = 14.0
            thermal_model.ThermalParameters.__init__.__defaults__ = tuple(defaults)
        tp = thermal_model.ThermalParameters()
        opt_rows = [
            {"step": r.step, "default": _json_safe(r.default)}
            for r in cf._OPTION_FIELDS
            if r.key == "dhw_legionella_interval_days"
        ]
        return _probe(
            "legionella_default",
            float(tp.dhw_legionella_interval_days),
            "days",
            {"enabled": bool(tp.dhw_legionella_enabled), "temp_c": float(tp.dhw_legionella_temp), "option_rows": opt_rows},
        )
    finally:
        c.DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS = orig_const
        thermal_model.ThermalParameters.__init__.__defaults__ = orig_defaults


def probe_wood_packing_ratio(perturb: bool = False) -> dict[str, Any]:
    orig = dict(wood_fuel.WOOD_KWH_M3)
    try:
        if perturb:
            wood_fuel.WOOD_KWH_M3 = {**orig, "birch": {"packed": 1140.0, "loose": 1900.0}}
        ratios = {
            kind: round(wood_fuel.useful_kwh_m3(kind, "loose", 100.0) / wood_fuel.useful_kwh_m3(kind, "packed", 100.0), 4)
            for kind in wood_fuel.WOOD_KWH_M3
        }
        off = sorted(k for k, r in ratios.items() if abs(r - 0.60) > 0.005)
        return _probe("wood_packing_ratio", len(off), "types_off_0.60", {"ratios": ratios, "off": off})
    finally:
        wood_fuel.WOOD_KWH_M3 = orig


def probe_combi_presets(perturb: bool = False) -> dict[str, Any]:
    orig = dict(c.COMBI_TANK_PRESETS)
    try:
        if perturb:
            c.COMBI_TANK_PRESETS["external_station"] = c.CombiTankPreset(0.75, 150.0)
        presets = {
            name: {"effectiveness": p.effectiveness, "potable_volume_l": p.potable_volume_l}
            for name, p in sorted(c.COMBI_TANK_PRESETS.items())
        }
        return _probe(
            "combi_presets",
            float(c.COMBI_TANK_PRESETS["external_station"].potable_volume_l),
            "L",
            {"presets": presets},
        )
    finally:
        c.COMBI_TANK_PRESETS.clear()
        c.COMBI_TANK_PRESETS.update(orig)


def probe_services_schema_parity(perturb: bool = False) -> dict[str, Any]:
    reg = inspect_or_call_services()["services"]
    ydoc = yaml.safe_load(SERVICES_YAML.read_text(encoding="utf-8")) or {}
    strings = _load_strings().get("services", {})
    if perturb:
        ydoc = {k: v for k, v in ydoc.items() if k != "set_mode"}
    missing_yaml = sorted(set(reg) - set(ydoc))
    missing_strings = sorted(set(reg) - set(strings))
    field_gaps: list[str] = []
    for name, keys in sorted(reg.items()):
        yfields = set(((ydoc.get(name) or {}).get("fields") or {}).keys())
        for k in keys:
            if name in ydoc and k not in yfields:
                field_gaps.append(f"{name}.{k}")
    total_gaps = len(missing_yaml) + len(missing_strings) + len(field_gaps)
    return _probe(
        "services_schema_parity",
        total_gaps,
        "gaps",
        {
            "registered_count": len(reg),
            "missing_yaml": missing_yaml,
            "missing_strings": missing_strings,
            "field_gaps": field_gaps,
        },
    )


def probe_entities_by_config(perturb: bool = False) -> dict[str, Any]:
    minimal = build_snapshot("minimal")
    full = build_snapshot("all_features")
    if perturb:
        full_total = minimal["entity_total"]
    else:
        full_total = full["entity_total"]
    return _probe(
        "entities_by_config",
        full_total - minimal["entity_total"],
        "extra_entities",
        {
            "minimal_total": minimal["entity_total"],
            "all_features_total": full_total,
            "minimal_by_platform": minimal["entity_counts"],
            "all_features_by_platform": full["entity_counts"],
        },
    )


def probe_exception_translation_keys(perturb: bool = False) -> dict[str, Any]:
    defined = set(_load_strings().get("exceptions", {}).keys())
    if perturb and defined:
        defined.discard(sorted(defined)[0])
    used: set[str] = set()
    for p in sorted(PKG.glob("*.py")):
        tree = ast.parse(p.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            fn_name = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
            if fn_name in ("HomeAssistantError", "ServiceValidationError", "UpdateFailed"):
                for kw in node.keywords:
                    if kw.arg == "translation_key" and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
                        used.add(kw.value.value)
    missing = sorted(used - defined)
    return _probe(
        "exception_translation_keys",
        len(missing),
        "missing_keys",
        {"used_count": len(used), "defined_count": len(defined), "missing": missing},
    )


PROBES = {
    "manual_plan_window": probe_manual_plan_window,
    "snapshot_ring": probe_snapshot_ring,
    "peak_guard_hysteresis": probe_peak_guard_hysteresis,
    "echo_grace": probe_echo_grace,
    "observe_writes": probe_observe_writes,
    "return_gate": probe_return_gate,
    "flow_unit_lmin": probe_flow_unit_lmin,
    "legionella_default": probe_legionella_default,
    "wood_packing_ratio": probe_wood_packing_ratio,
    "combi_presets": probe_combi_presets,
    "services_schema_parity": probe_services_schema_parity,
    "entities_by_config": probe_entities_by_config,
    "exception_translation_keys": probe_exception_translation_keys,
}


def run_self_test() -> int:
    fails: list[str] = []
    checks = 0

    def check(name: str, cond: bool, detail: str = "") -> None:
        nonlocal checks
        checks += 1
        mark = "ok  " if cond else "FAIL"
        print(f"{mark} {name}" + (f" ({detail})" if detail and not cond else ""))
        if not cond:
            fails.append(name)

    for name, fn in PROBES.items():
        base = fn(perturb=False)
        pert = fn(perturb=True)
        check(f"{name}: executes cleanly", isinstance(base["value"], (int, float)), repr(base))
        check(f"{name}: perturbation moves metric ({base['value']} -> {pert['value']})",
              base["value"] != pert["value"], f"base={base['value']} pert={pert['value']}")

    snap = build_snapshot("dhw", data_keys=["dhw_next_window_in_hours"], entity_keys=["target_temperature"])
    check("snapshot dhw returns data and entities", snap["data_key_count"] > 0 and snap["entity_total"] > 0, repr(snap))

    # The integration's own platform list, so a platform missing from PLATFORMS is named.
    counts = build_snapshot("all_features")["entity_counts"]
    want = {str(getattr(p, "value", p)) for p in PLATFORM_LIST}
    check("snapshot collects entities from every platform the integration sets up",
          set(counts) == want and all(counts.values()), f"{counts} want={sorted(want)}")

    svcs = inspect_or_call_services()
    check("services lists registered handlers", svcs["count"] > 0 and "set_mode" in svcs["services"], repr(svcs["count"]))

    called = inspect_or_call_services("set_mode", {"mode": "economy"})
    check("services invokes set_mode live against loaded entry", called.get("status") == "ok", repr(called))

    try:
        build_snapshot("no_such_preset")
        refused = False
    except KeyError:
        refused = True
    check("null control: unknown preset raises KeyError", refused)

    try:
        inspect_or_call_services("no_such_service")
        svc_refused = False
    except KeyError:
        svc_refused = True
    check("null control: unknown service raises KeyError", svc_refused)

    print(f"r12_d6_coordinator_claims self-test: {checks} checks, {len(fails)} failed")
    return 1 if fails else 0


def _parse_json_arg(raw: str | None, name: str) -> dict[str, Any]:
    if not raw:
        return {}
    val = json.loads(raw)
    if not isinstance(val, dict):
        raise ValueError(f"{name} must be a JSON object")
    return val


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--probe", action="append", choices=sorted(PROBES))
    ap.add_argument("--perturb", action="store_true")
    ap.add_argument("--snapshot", action="store_true")
    ap.add_argument("--preset", default="minimal")
    ap.add_argument("--config")
    ap.add_argument("--states")
    ap.add_argument("--data-key", action="append")
    ap.add_argument("--entity-key", action="append")
    ap.add_argument("--services", action="store_true")
    ap.add_argument("--service")
    ap.add_argument("--service-data")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        return run_self_test()
    if args.list:
        payload = {"probes": sorted(PROBES), "presets": sorted(PRESETS)}
        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            print("PROBES:", ", ".join(payload["probes"]))
            print("PRESETS:", ", ".join(payload["presets"]))
        return 0
    if args.snapshot:
        cfg = _parse_json_arg(args.config, "--config")
        states = _parse_json_arg(args.states, "--states")
        try:
            out = build_snapshot(args.preset, cfg, states, args.data_key, args.entity_key)
        except KeyError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(out, indent=2, sort_keys=True))
        else:
            print(f"RESULT preset={out['preset']} data_keys={out['data_key_count']} entities={out['entity_total']} forecast_steps={out['forecast_steps']}")
        return 0
    if args.services:
        cfg = _parse_json_arg(args.config, "--config")
        sdata = json.loads(args.service_data) if args.service_data is not None else None
        try:
            out = inspect_or_call_services(args.service, sdata, args.preset, cfg)
        except KeyError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(out, indent=2, sort_keys=True))
        else:
            if args.service:
                print(f"RESULT service={out['service']} fields={len(out['fields'])} status={out.get('status', 'schema')}")
            else:
                print(f"RESULT registered_services={out['count']}")
        return 0

    names = args.probe or list(PROBES)
    results = []
    moved_all = True
    for name in names:
        res = PROBES[name](perturb=args.perturb)
        if args.perturb:
            base = PROBES[name](perturb=False)
            res["baseline_value"] = base["value"]
            res["moved"] = res["value"] != base["value"]
            moved_all &= res["moved"]
        results.append(res)
    if args.json:
        print(json.dumps({"results": results}, indent=2, sort_keys=True))
    else:
        for r in results:
            suffix = f" (base={r['baseline_value']} moved={int(r['moved'])})" if args.perturb else ""
            print(f"RESULT {r['probe']}={r['value']} {r['unit']}{suffix}")
    return 0 if (not args.perturb or moved_all) else 1


if __name__ == "__main__":
    raise SystemExit(main())

"""D1.M2 store corruption fuzzer, upgrade matrix, and restart/concurrency probes.

Metric: counts of unhandled exceptions, non-finite escapes, clobbered stores on
mid-load save, stuck holds, and repeated warnings across all 25 stores and 32
upgrade rows of `python3 tools/audit/enumerate.py d1-stores` (57/57 items).
Command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D1/s2-twin/h_m2_store_fuzz.py
Expected (baseline): prints RESULT counts; perturbation --perturb swaps guard
or seeds future/mid-load/legacy defects and moves the target count.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-core container, Python 3.14, single-threaded BLAS.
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
import copy
import json
import logging
import math
import random
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from unittest.mock import patch

@contextmanager
def _freeze(when: datetime):
    dt_util.freeze(when)
    try:
        yield
    finally:
        dt_util.freeze(None)

_TMP = tempfile.mkdtemp(prefix="hpo_d1_m2_")
os.environ.setdefault("HPO_PLANDATA", os.path.join(_TMP, "plandata"))
os.makedirs(os.environ["HPO_PLANDATA"], exist_ok=True)

_ROOT = Path(__file__).resolve().parents[6]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / "tests"))
sys.path.insert(0, str(_ROOT / "custom_components"))

import numpy as np  # noqa: E402

import harness  # noqa: E402
from homeassistant.helpers import storage as ha_storage  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

import heatpump_optimizer as integration_init  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    arbiter_record,
    away,
    boost,
    const as c,
    debugger,
    defrost,
    dhw_learning,
    duty_switch,
    fault_log,
    hybrid_source,
    ledger,
    legionella,
    manual_plan,
    notifier,
    off_restore,
    room_record,
    room_source,
    scenario_offer,
    slab_keep,
    snapshots,
    solve_gate,
    store as hpo_store,
    store_schema,
    tank_memory,
    thermal_learning,
    work,
)
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters, ThermalState  # noqa: E402


START = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
MUTANTS_PER_ITEM = 220


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


class _LogCounter(logging.Handler):
    def __init__(self) -> None:
        super().__init__(level=logging.WARNING)
        self.records: list[tuple[int, str, str]] = []

    def emit(self, record: logging.LogRecord) -> None:
        try:
            msg = record.getMessage()
        except Exception:
            msg = str(record.msg)
        self.records.append((record.levelno, record.name, msg))


def _reset_store_globals() -> None:
    ha_storage._reset_store_disk()
    ha_storage.SAVE_COUNTS.clear()
    hpo_store._NEWER_ON_DISK.clear()
    hpo_store._UNREAD.clear()
    hpo_store._READS.clear()


def _has_nonfinite(obj: Any, seen: set[int] | None = None) -> str | None:
    if seen is None:
        seen = set()
    oid = id(obj)
    if oid in seen:
        return None
    if isinstance(obj, float):
        return repr(obj) if not math.isfinite(obj) else None
    if isinstance(obj, np.floating):
        return repr(float(obj)) if not math.isfinite(float(obj)) else None
    if isinstance(obj, (dict, list, tuple)):
        seen.add(oid)
        if isinstance(obj, dict):
            for k, v in obj.items():
                if (hit := _has_nonfinite(k, seen)) is not None:
                    return f"key:{hit}"
                if (hit := _has_nonfinite(v, seen)) is not None:
                    return f"[{k!r}].{hit}"
        else:
            for i, v in enumerate(obj):
                if (hit := _has_nonfinite(v, seen)) is not None:
                    return f"[{i}].{hit}"
    return None


def _base_states() -> dict[str, Any]:
    now = dt_util.now()
    return {
        "sensor.outdoor": harness.FakeState("2.0", last_updated=now, unit="°C"),
        "sensor.indoor": harness.FakeState("21.0", last_updated=now, unit="°C"),
        "sensor.dhw": harness.FakeState("50.0", last_updated=now, unit="°C"),
        "sensor.power": harness.FakeState("1.5", last_updated=now, unit="kW"),
        "sensor.prices": harness.FakeState(
            "1.0",
            last_updated=now,
            attributes={
                "raw_today": [
                    {"start": (now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=h)).isoformat(), "value": 1.0}
                    for h in range(24)
                ],
                "raw_tomorrow": [
                    {"start": (now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=24 + h)).isoformat(), "value": 1.0}
                    for h in range(24)
                ],
            },
        ),
        "weather.home": harness.FakeState(
            "cloudy",
            last_updated=now,
            attributes={
                "temperature": 2.0,
                "humidity": 75,
                "wind_speed": 10.0,
            },
        ),
    }


def _make_entry(entry_id: str = "e1", extra: dict[str, Any] | None = None, version: int = c.CONFIG_ENTRY_VERSION) -> harness.FakeEntry:
    data = {
        "price_source": "entity",
        "price_entity": "sensor.prices",
        "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor",
        "dhw_temp_entity": "sensor.dhw",
        "heat_pump_power_entity": "sensor.power",
        "dhw_enabled": True,
        "room_temperature_entities": ["sensor.indoor"],
        "room_source_a_kind": "masonry",
        "room_source_a_surface_entity": "sensor.outdoor",
        "hybrid_source_mode": "manual",
        "heat_pump_fault_entity": "binary_sensor.fault",
        "heat_pump_switch_entity": "switch.hp",
        "heat_pump_mode_entity": "select.mode",
        "space_setpoint_entity": "number.space_sp",
        "dhw_setpoint_entity": "number.dhw_sp",
        "frost_hold": False,
    }
    if extra:
        data.update(extra)
    entry = harness.FakeEntry(entry_id=entry_id, data=data, options={})
    entry.version = version
    entry.minor_version = c.CONFIG_ENTRY_MINOR_VERSION
    return entry


def _make_coord(entry_id: str = "e1", extra: dict[str, Any] | None = None) -> tuple[harness.FakeHass, harness.FakeEntry, HeatPumpOptimizerCoordinator]:
    hass = harness.FakeHass(_base_states())
    entry = _make_entry(entry_id, extra)
    hass.config_entries.entries.append(entry)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    return hass, entry, coord


_CORRUPT_LEAVES = [
    None,
    True,
    False,
    "",
    "false",
    "true",
    "NaN",
    "nan",
    "Infinity",
    "-Infinity",
    "1e300",
    "1e309",
    "1e15",
    "-1e15",
    "12,5",
    "not_a_value",
    "2026-01",
    "2026-01-01T12",
    "20261231T120000Z",
    "9999-12-31T23:59:59+00:00",
    "0001-01-01T00:00:00+00:00",
    "2026-10-25T02:30:00",
    "2026-03-29T02:30:00",
    (START + timedelta(days=365)).isoformat(),
    0,
    -1,
    -999999,
    -1e14,
    1e14,
    1e15 - 1,
    1e15,
    1e16,
    -1e16,
    2**63,
    2**64 - 1,
    10**20,
    [],
    [1, 2, 3],
    [None],
    ["NaN"],
    {},
    {"": 1},
    {"~": 1},
    {"NaN": 1},
    {"1e20": 1},
    {"a": {"b": {"c": "1e300"}}},
]


def _collect_paths(obj: Any, prefix: tuple[Any, ...] = ()) -> list[tuple[Any, ...]]:
    out: list[tuple[Any, ...]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.append(prefix + (k,))
            out.extend(_collect_paths(v, prefix + (k,)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.append(prefix + (i,))
            out.extend(_collect_paths(v, prefix + (i,)))
    return out


def _set_at(obj: Any, path: tuple[Any, ...], val: Any) -> None:
    cur = obj
    for seg in path[:-1]:
        cur = cur[seg]
    cur[path[-1]] = val


def _del_at(obj: Any, path: tuple[Any, ...]) -> None:
    cur = obj
    for seg in path[:-1]:
        cur = cur[seg]
    last = path[-1]
    if isinstance(cur, dict):
        cur.pop(last, None)
    elif isinstance(cur, list) and isinstance(last, int) and 0 <= last < len(cur):
        del cur[last]


def _mutate_payload(healthy: Any, rng: random.Random, idx: int) -> Any:
    if idx == 0:
        return None
    if idx == 1:
        return []
    if idx == 2:
        return "corrupt"
    if idx == 3:
        return 12345
    if idx == 4:
        return True
    if idx == 5:
        return {}
    if idx == 6:
        return {"": "bad", "~": "bad", "NaN": 1, "1e20": 2, "extra": [1, {"x": "1e300"}]}
    if not isinstance(healthy, dict):
        return rng.choice(_CORRUPT_LEAVES)
    m = copy.deepcopy(healthy)
    paths = _collect_paths(m)
    if not paths:
        m[rng.choice(["x", "", "~", "NaN", "1e20"])] = rng.choice(_CORRUPT_LEAVES)
        return m
    mode = idx % 8
    if mode == 0:
        # type swap / poisoned leaf
        p = rng.choice(paths)
        _set_at(m, p, copy.deepcopy(rng.choice(_CORRUPT_LEAVES)))
    elif mode == 1:
        # delete key or list element
        p = rng.choice(paths)
        _del_at(m, p)
    elif mode == 2:
        # multi-field corruption
        for _ in range(rng.randint(2, min(5, len(paths)))):
            p = rng.choice(paths)
            try:
                _set_at(m, p, copy.deepcopy(rng.choice(_CORRUPT_LEAVES)))
            except (KeyError, IndexError, TypeError):
                pass
    elif mode == 3:
        # inject special/poisoned dict keys
        target = m
        for p in paths:
            cur = m
            for seg in p:
                cur = cur[seg]
            if isinstance(cur, dict) and rng.random() < 0.35:
                target = cur
                break
        bad_key = rng.choice(["", "~", "NaN", "Infinity", "1e20", "1e300", "-1e20", "a/b", "2026-99-99", "0", "-1", "999"])
        target[bad_key] = copy.deepcopy(rng.choice(_CORRUPT_LEAVES))
    elif mode == 4:
        # truncate lists / strings
        for p in paths:
            cur = m
            try:
                for seg in p:
                    cur = cur[seg]
            except (KeyError, IndexError, TypeError):
                continue
            if isinstance(cur, list) and cur:
                _set_at(m, p, cur[: rng.randint(0, max(0, len(cur) - 1))])
                break
            if isinstance(cur, str) and cur:
                _set_at(m, p, cur[: rng.randint(0, max(0, len(cur) // 2))])
                break
        else:
            p = rng.choice(paths)
            _set_at(m, p, "")
    elif mode == 5:
        # wrap a leaf in dict or list, or replace container with string
        p = rng.choice(paths)
        cur = m
        for seg in p:
            cur = cur[seg]
        if isinstance(cur, (dict, list)):
            _set_at(m, p, rng.choice(["corrupt", "{}", "[]", "12,5", 1, True, None]))
        else:
            _set_at(m, p, rng.choice([{"v": cur}, [cur], {}, []]))
    elif mode == 6:
        # numeric boundary swap on numeric fields
        num_paths = []
        for p in paths:
            cur = m
            for seg in p:
                cur = cur[seg]
            if isinstance(cur, (int, float)) and not isinstance(cur, bool):
                num_paths.append(p)
        if num_paths:
            p = rng.choice(num_paths)
            _set_at(m, p, rng.choice([-1, -0.0, 0, 1e-300, -1e14, 1e14, 1e15 - 1, 1e15, 1e16, 2**63, True, False, "1e300", "nan", "inf"]))
        else:
            p = rng.choice(paths)
            _set_at(m, p, rng.choice([True, False, -1, 1e16, "NaN"]))
    else:
        # drop top-level key or overwrite top-level with wrong type
        k = rng.choice(list(m.keys()))
        if rng.random() < 0.5:
            del m[k]
        else:
            m[k] = copy.deepcopy(rng.choice(_CORRUPT_LEAVES))
    return m


def _healthy_payloads() -> dict[str, tuple[int, dict[str, Any]]]:
    """Capture healthy payloads from real savers/structures for all 25 stores."""
    now_iso = (START - timedelta(minutes=15)).isoformat()
    day_iso = (START - timedelta(days=1)).date().isoformat()
    month_iso = START.strftime("%Y-%m")
    now_s = int((START - timedelta(minutes=15)).timestamp())

    _, _, coord = _make_coord("seed")
    tl_payload = coord._learned.payload()
    tl_payload["updated_at"] = now_iso
    tl_payload["measured_cop"] = {"cop": 3.4, "curve_dhw": False, "dhw_temp": 48.0, "at": now_iso, "scale_response": "pending", "scale_base": 1.0}
    tl_payload["vent_cusum"] = {"stat": 0.4, "tripped": False, "evidence": ["e1"], "last_fed": now_iso, "reference": [21.0, 2.0], "reference_cov": [0.1, 0.0, 0.0, 0.1]}
    tl_payload["cop_health_cusum_measured"] = {"stat": 0.2, "tripped": False, "evidence": ["e1"], "last_fed": now_iso}
    tl_payload["cop_baseline_measured"] = {"0": [3.2, 5]}
    tl_payload["immersion_events"] = [now_iso]
    tl_payload["snow_accum_cm"] = 2.0
    tl_payload["snow_accum_last"] = now_iso
    tl_payload["last_heavy_snow"] = now_iso
    tl_payload["capacity_envelope"] = {"0": [4.0, 5]}
    tl_payload["freq_map"] = {"0": [0.05, 3]}
    tl_payload["flow_bias"] = {"bias_k": 0.5, "samples": 4, "charge_space": [2.0, 2.5], "charge_dhw": [3.0], "coupling": [0.5]}
    tl_payload["internal_gains_profile"] = [0.4] * 24
    tl_payload["emitter_evidence"] = {"position": 0.5, "windows": 2, "scores": [-0.1, -0.2], "ends": [0.0, 1.0]}

    pm_payload = coord._price_learner.store_payload()
    pm_payload["days_seen"] = [day_iso]
    pm_payload["quarter_days_seen"] = [day_iso]

    acc_payload = {
        "accuracy": {
            "samples": [{
                "t": now_iso,
                "predicted_power_kw": 1.2,
                "actual_power_kw": 1.3,
                "predicted_temp": 21.0,
                "actual_temp": 21.1,
                "predicted_cost": 1.2,
                "actual_cost": 1.3,
                "outdoor_temp": 2.0,
                "humidity": 75.0,
                "solar_radiation": 0.0,
                "cop_residual": 0.1,
                "boost_space": False,
                "interval_h": 0.25,
            }],
            "lead_sigma": {"1": 0.2},
            "lead_counts": {"1": 3},
            "lead_pending": [[(START + timedelta(minutes=45)).isoformat(), 1, 21.0]],
            "evidence_since": now_iso,
            "promises": {day_iso: {"start": now_iso, "step_minutes": 15.0, "room": [21.0, 21.0], "cost": [0.5, 0.5]}},
            "draw": {
                "samples": [[1.5, 32.0, 35.0, 40.0]],
                "idle": [0.1, 0.12],
                "ceiling": [[1.8, now_s, "sweep"]],
                "sweep": {"start_s": now_s - 600, "last_s": now_s, "kwh": 0.4, "levels": [[32.0, 1.4]]},
                "overdraws": 0,
                "engaged": False,
                "map_rows": {col: "1.0" for col in store_schema.MAP_COLUMNS},
                "config": [30.0, 50.0],
                "floor_kw": 0.8,
                "floor_since": 2,
                "approach": {
                    "entry": [[1.2]],
                    "ramp": [[1.0]],
                    "config": [30.0],
                    "entered_s": now_s,
                    "ended_s": now_s - 60,
                    "seen_s": now_s,
                    "running": True,
                },
            },
        },
        "dhw_accuracy": {"samples": []},
        "learner_entities": {"indoor_temp_entity": "sensor.indoor"},
        "defrost": coord._defrost.as_dict(),
        "peaks": {
            "month": month_iso,
            "peaks": [2.5, 2.0],
            "peak_days": [day_iso, day_iso],
            "window_key": "2026-01-15T11",
            "closed_month": "2025-12",
            "closed_peaks": [3.0],
            "window_sum": 1.0,
            "window_wsum": 1.0,
            "window_weight": 1.0,
            "window_samples": 1,
            "window_factor": 1.0,
        },
        "comfort": {
            "configured_weight": 0.5,
            "learned_weight": 0.5,
            "evidence": 1.0,
            "overrides": 1,
            "last_update": now_iso,
            "history": [{"t": now_iso, "delta_c": 0.5, "indoor_temp": 21.0, "planned_setpoint": 20.5, "relative_price": 1.0}],
        },
        "mode": "auto",
        "sysid": {"phase": "idle", "kind": "fit", "probe_missed": False, "last_run": now_iso, "probe_run": now_iso, "last_attempt": now_iso},
    }

    ldg_payload = {
        "ledger": {
            "months": {
                month_iso: {
                    "lines": {"space_actual": {"kwh": 10.0, "sek": 12.0}, "savings_baseline": {"kwh": 12.0, "sek": 15.0}},
                    "meta": {"reference_basis": {"sum": 2.0, "count": 1}, "scenario_live_start": {"sum": float(now_s), "count": 1}},
                }
            }
        },
        "starts": {"lifetime": 10, "months": {month_iso: 5}, "running": False},
        "month_reports": {
            "2025-12": {
                "month": "2025-12",
                "lines": {"space_actual": {"kwh": 100.0, "sek": 120.0}},
                "reasons": {"cheap_hours": {"kwh": 50.0, "sek": 40.0}},
                "total_kwh": 100.0,
                "total_sek": 120.0,
                "compressor_starts": 20,
                "reasons_reconcile": True,
                "mean_spot_price": 1.2,
                "basis": ["space_actual"],
                "capacity_peak_kw": 3.0,
                "contract_comparison": {
                    "month": "2025-12",
                    "kwh": 100.0,
                    "hourly_spot_sek": 120.0,
                    "grid_fee_sek": 30.0,
                    "monthly_avg_spot_sek": 125.0,
                    "fixed_sek": 140.0,
                    "load_profile_value_per_kwh": 0.05,
                    "cheapest": "hourly_spot",
                },
            }
        },
        "score_day": {"day": day_iso, "kwh": 5.0, "sek": 6.0, "spot_sum": 12.0, "spot_h": 10.0, "free_streak": 1.0, "bought": {"1.0": [5.0, 5.0]}},
        "operation_score": 82.0,
        "operation_drivers": {"cheap_hours": 1.5, "dear_hours": -0.5},
        "fuse_advisor": {
            "month": month_iso,
            "current_fuse_a": 16.0,
            "candidate_fuse_a": 10.0,
            "candidate_kw": 6.9,
            "feasible": True,
            "comfort_shortfall_c": 0.0,
            "worst_margin_kw": 1.2,
            "cost_delta_sek_month": -50.0,
            "error": "",
        },
        "fuse_advisor_due": (START + timedelta(days=1)).isoformat(),
        "price_tiles": {},
    }

    dhw_prof = coord._dhw_learner.payload()
    dhw_prof["updated_at"] = now_iso
    dhw_draws = coord._dhw_learner.draws_payload()
    dhw_draws["reservoirs"] = {"morning": [1.0, 1.5]}
    dhw_draws["open_label"] = "morning"
    dhw_draws["open_date"] = day_iso
    dhw_draws["open_kwh"] = 0.5

    return {
        "accuracy": (c.ACCURACY_STORE_VERSION, acc_payload),
        "away": (away.AWAY_STORE_VERSION, {"active": True, "return_time": (START + timedelta(hours=12)).isoformat(), "migrated_helpers": True}),
        "boost": (boost.BOOST_STORE_VERSION, {
            "dhw": {"until": (START + timedelta(hours=1)).isoformat(), "hours": 2.0},
            "space": {"until": (START + timedelta(hours=1)).isoformat(), "since": now_iso, "hours": 2.0},
            "block_dhw": {"until": (START + timedelta(hours=1)).isoformat(), "hours": 2.0},
            "block_space": {"until": (START + timedelta(hours=1)).isoformat(), "hours": 2.0},
            "block_cool_off": False,
            "ignore_extheat_block": False,
            "space_settle": {"until": (START + timedelta(hours=3)).isoformat(), "boosted_h": 1.0},
        }),
        "debug": (debugger.DEBUG_STORE_VERSION, {
            "started_at": now_iso,
            "final": False,
            "rows": [{"t": now_iso, "mode": "auto", "action_mode": "heat", "heat_pump_on": True, "action_kw": 1.5, "weather_stale_h": 0.1, "indoor_temp": 21.0, "outdoor_temp": 2.0, "dhw_temp": 50.0, "solve_wall_ms": 50.0, "payload_solve_time_ms": 40.0, "work_budget": 100.0, "work_spent": 50.0, "work_dropped": {"a": 1}, "solve_failures": 0, "prices_rows": 48, "version": "12.0.0"}],
            "snapshots": [{"t": now_iso, "cycle": 1, "data": '{"ok": true}'}],
            "self_tests": '{"ok": true}',
            "self_tests_at": now_iso,
            "trace": [{"start": now_iso, "n": 2, "gap": "", "cols": {"t": "0,60"}}],
            "lifecycle": [{"t": now_iso, "event": "start", "version": "12.0.0"}],
            "issued_forecasts": [{"t": now_iso, "n": 4, "step_minutes": 15, "price_source": "entity", "weather_stale_h": 0.1, "weather_fabricated": False, "cols": {"p": "1,1,1,1"}}],
        }),
        "dhw_draws": (dhw_learning.DHW_DRAWS_STORE_VERSION, dhw_draws),
        "dhw_legionella": (legionella.LEGIONELLA_STORE_VERSION, {
            "last_cycle": now_iso,
            "confirmed": True,
            "last_attempt": now_iso,
            "last_attempt_peak": 58.0,
            "last_attempt_stalled": False,
            "counted_from": now_iso,
            "cycle_started": now_iso,
            "cycle_peak": 59.0,
            "cycle_programme_on": False,
            "cycle_programme_off": False,
            "overdue_periods": 0,
            "disinfection_owned": [],
            "disinfection_lost": [],
            "disinfection_latched": False,
        }),
        "dhw_profile": (dhw_learning.DHW_PROFILE_STORE_VERSION, dhw_prof),
        "duty_switch": (duty_switch.STORE_VERSION, {
            "directions": {
                "dhw_space": {"k": 1.0, "kept_w": 0.5, "decayed_at": now_iso, "first_day": day_iso, "last_day": day_iso, "usable": True, "off_s": [30.0], "stopped": 1, "kept": 1, "void": 0, "censored": 0},
                "space_dhw": {"k": 1.0, "kept_w": 0.5, "decayed_at": now_iso, "first_day": day_iso, "last_day": day_iso, "usable": True, "off_s": [30.0], "stopped": 1, "kept": 1, "void": 0, "censored": 0},
            },
            "dhw_approach": {"samples": [[15.0, True, False]], "raised": False, "short": 0},
        }),
        "energy": (c.ENERGY_STORE_VERSION, {
            "space_energy_kwh": 10.0, "dhw_energy_kwh": 4.0, "total_energy_kwh": 14.0,
            "space_cost": 12.0, "dhw_cost": 5.0, "total_cost": 17.0,
            "since": day_iso, "last_tick": now_iso,
        }),
        "fault_log": (fault_log.FAULT_LOG_STORE_VERSION, {
            "since_s": now_s - 3600, "source": "flag", "dropped": 0,
            "episodes": [[now_s - 600, now_s - 300, "on", False]],
            "open": [now_s - 60, "on"],
            "codes": {"on": [2, 360, now_s - 300]},
        }),
        "hybrid_source": (hybrid_source.HYBRID_STORE_VERSION, {"enabled": True, "manual": False}),
        "ledger": (c.LEDGER_STORE_VERSION, ldg_payload),
        "manual_plan": (c.MANUAL_PLAN_STORE_VERSION, {
            "space_slots": [{"start": now_iso, "end": (START + timedelta(hours=1)).isoformat()}],
            "dhw_slots": None,
            "expires_at": (START + timedelta(hours=4)).isoformat(),
            "created_at": now_iso,
        }),
        "notifier": (notifier.NOTIFIER_STORE_VERSION, {"sent": {"manual:1": (START + timedelta(hours=2)).isoformat()}}),
        "off_restore": (off_restore.OFF_RESTORE_STORE_VERSION, {"armed": {"space": {"entity_id": "number.space_sp", "value": 30.0}}}),
        "price_model": (c.PRICE_MODEL_STORE_VERSION, pm_payload),
        "pump_duty": (arbiter_record._STORE_VERSION, {
            "written": {"mode": ["heat", now_iso], "dhw_setpoint": [50.0, now_iso], "space_setpoint": [35.0, now_iso], "silent": [True, now_iso], "night_start_hour": [22, now_iso]},
            "dropped": {"space_setpoint": 34.0},
            "night_before": {"silent": False, "night_start_hour": 23},
            "log": [{"start": now_iso, "verdict": "ok", "planned": "space", "actual": "space", "tank_open": 50.0, "tank_close": 49.5, "dhw_min": 0, "seen_min": 15, "writes": [[0, "supply", True, "plan"]]}],
        }),
        "room_history": (room_record.ROOM_HISTORY_STORE_VERSION, {
            "times": f"{now_s // 60},{now_s // 60 + 1}",
            "rooms": {"sensor.indoor": {"t": "2100,2110", "target": "2100,2100", "call": "1,0"}},
            "house": {"outdoor": "200,200", "return": "3000,3010", "power": "150,140", "space": "1,1"},
        }),
        "room_source": (room_source.ROOM_SOURCE_STORE_VERSION, {
            "a": {"stored_kwh": 2.0, "core_lead_kwh": 0.5, "firing_since": now_iso, "ignition_surface_c": 22.0, "at": now_iso, "surface_coeff": 0.08, "decay_hours": 4.0, "coeff_samples": 3, "tau_samples": 2},
        }),
        "scenario_offer": (scenario_offer.SCENARIO_OFFER_STORE_VERSION, {"install_declined": False, "connect_offered": True, "connect_declined": False}),
        "slab_state": (slab_keep.SLAB_STATE_STORE_VERSION, {"slab_c": 24.0, "upper_slab_c": 23.0, "at": now_iso}),
        "snapshots": (c.SNAPSHOT_STORE_VERSION, {
            "snapshots": [{
                "taken_at": now_iso, "healthy": True, "alarmed_at_capture": False, "unhealthy_input": None,
                "accuracy": {"samples": 10, "temperature_mae": 0.2, "temperature_bias": 0.0, "power_ratio": 1.0, "cost_error_percent": 1.0, "realised_cost": 10.0, "predicted_cost": 10.0, "trust": 0.9, "lead_sigma": {"1h": 0.2}},
                "learners": {"thermal_learning": tl_payload, "dhw_profile": dhw_prof, "dhw_draws": dhw_draws, "price_model": pm_payload["model"], "accuracy": acc_payload["accuracy"], "comfort": acc_payload["comfort"], "defrost": acc_payload["defrost"]},
                "before_reset": {"stores": {"thermal_learning": tl_payload}},
            }],
            "bias_days": 0, "last_day": day_iso, "streak_started": day_iso, "drift_inputs_healthy": True, "alarmed": False,
        }),
        "solve_pace": (work.PACE_STORE_VERSION, {"need": 100.0, "speed": 10.0, "kills": 1, "row": 0, "waited": 2}),
        "tank_memory": (tank_memory.TANK_MEMORY_STORE_VERSION, {
            "dhw": {"level_c": 50.0, "at": now_iso, "entity_id": "sensor.dhw"},
            "buffer": {"level_c": 35.0, "at": now_iso, "entity_id": "sensor.buffer"},
        }),
        "thermal_learning": (c.THERMAL_LEARNING_STORE_VERSION if hasattr(c, "THERMAL_LEARNING_STORE_VERSION") else thermal_learning.THERMAL_LEARNING_STORE_VERSION, tl_payload),
    }


def _store_key(name: str, entry_id: str) -> str:
    if name == "scenario_offer":
        return scenario_offer._OFFER_STORE_KEY
    return f"{c.DOMAIN}_{entry_id}_{name}"


async def _run_store_once(name: str, hass: harness.FakeHass, entry: harness.FakeEntry, coord: HeatPumpOptimizerCoordinator) -> Any:
    """Invoke the real production loader and one consumer step for store `name`."""
    eid = entry.entry_id
    now = dt_util.now()
    if name == "accuracy":
        await coord._async_load_accuracy()
        return {"acc": coord._accuracy.as_dict(), "dhw": coord._dhw_accuracy.as_dict(), "defrost": coord._defrost.as_dict(), "peaks": coord._peak_tracker.as_dict(), "comfort": coord._comfort_learner.as_dict(), "mode": coord._mode, "sysid": coord._sysid.state_dict()}
    if name == "away":
        def adopt(p: dict[str, Any]) -> away.AwayState:
            coord._away_state = away.apply_override_payload(coord._away_state, p)
            return coord._away_state
        await away.restore_override(coord, adopt, entry.data, lambda _e: (None, {}))
        return away._override_payload(coord._away_state)
    if name == "boost":
        await boost.restore(coord)
        return boost._store_payload(boost.held_for(coord))
    if name == "debug":
        col = debugger.DebugCollector(hass, eid, lambda coro: coro.close())
        await col.async_load()
        col.build_bundle() if hasattr(col, "build_bundle") else None
        return col.rows
    if name == "dhw_draws":
        await coord._dhw_learner.async_load_draws()
        return coord._dhw_learner.draws_payload()
    if name == "dhw_legionella":
        guard = coord._legionella
        await guard.async_load()
        guard.is_overdue() if hasattr(guard, "is_overdue") else None
        return legionella.stored_form(guard._snapshot())
    if name == "dhw_profile":
        await coord._dhw_learner.async_load_profile()
        _ = coord._dhw_learner.pattern_for(False)
        _ = coord._dhw_learner.pattern_for(True)
        return coord._dhw_learner.payload()
    if name == "duty_switch":
        rec = duty_switch._Record(
            hass=hass,
            store=hpo_store.QuarantiningStore(hass, duty_switch.STORE_VERSION, f"{c.DOMAIN}_{eid}_duty_switch"),
        )
        await duty_switch.async_load(rec)
        return rec.learner.published(now)
    if name == "energy":
        await coord._async_load_energy_totals()
        return dict(coord._energy_totals)
    if name == "fault_log":
        st = hpo_store.QuarantiningStore(hass, fault_log.FAULT_LOG_STORE_VERSION, f"{c.DOMAIN}_{eid}_fault_log")
        raw = await hpo_store.load_mapping(st, "the fault record")
        lg = fault_log.loaded(raw, int(now.timestamp()))
        return fault_log.stored(lg) if hasattr(fault_log, "stored") else lg
    if name == "hybrid_source":
        raw = await hpo_store.load_mapping(boost._hybrid_store(coord), "hybrid source flags")
        return hybrid_source.payload(hybrid_source.flags_from(raw))
    if name == "ledger":
        await coord._async_load_ledger()
        return {"ledger": coord._ledger.as_dict(), "starts": coord._start_counter.as_dict(), "score": coord._operation_score, "day": coord._score_day, "reports": coord._month_reports}
    if name == "manual_plan":
        await coord._async_load_manual_plan()
        return coord._manual_override.to_dict() if coord._manual_override is not None else None
    if name == "notifier":
        nf = notifier.Notifier(hass, eid, lambda coro: coro.close())
        await nf.async_load()
        return dict(nf._sent)
    if name == "off_restore":
        held = await off_restore._armed_record(hass, entry)
        return {"armed": dict(held.armed), "deferred": list(held.deferred), "consumers": dict(held.consumers)}
    if name == "price_model":
        await coord._async_load_price_model()
        return coord._price_learner.store_payload()
    if name == "pump_duty":
        st = arbiter_record.state_for(coord)
        await arbiter_record.load_record(st, lambda: arbiter_record.store_of(hass, eid), hass)
        return {"written": {k: (v, at.isoformat()) for k, (v, at) in st.written.items()}, "dropped": dict(st.dropped), "night_before": dict(st.night_before), "log": list(st.log)}
    if name == "room_history":
        rec = room_record._new_record(hass, entry)
        await room_record._load(rec, now)
        return room_record.stored(rec.history)
    if name == "room_source":
        await boost.restore_room_source(coord, entry.data)
        return room_source.dump(room_source.states_for(coord), entry.data, now)
    if name == "scenario_offer":
        return await scenario_offer.load_offer_state(hass)
    if name == "slab_state":
        sk = slab_keep.SlabKeep(hass, eid)
        return await sk.async_first_seed(now, ThermalState(room_temperature=21.0, outdoor_temperature=2.0), ThermalParameters(), True)
    if name == "snapshots":
        await coord._async_load_snapshots()
        return coord._snapshot_ring.as_dict()
    if name == "solve_pace":
        gate = solve_gate.gate_for(coord)
        await boost.restore_pace(hass, eid, gate)
        return gate.pace._asdict()
    if name == "tank_memory":
        tm = tank_memory.TankMemory(hass, eid)
        await tm.async_restore()
        return {k: (v.level_c, v.at.isoformat(), v.entity_id) for k, v in tm.records.items()}
    if name == "thermal_learning":
        await coord._learned.async_load()
        return coord._learned.payload()
    raise KeyError(name)


async def _fuzz_all_stores(healthy_map: dict[str, tuple[int, dict[str, Any]]], seed: int) -> dict[str, Any]:
    rng = random.Random(seed)
    crashes: list[dict[str, str]] = []
    nonfinite_escapes: list[dict[str, str]] = []
    repeat_warns: list[dict[str, Any]] = []
    orjson_drops = 0
    total_runs = 0
    stores_examined: list[str] = []

    log_handler = _LogCounter()
    root_logger = logging.getLogger("heatpump_optimizer")
    root_logger.addHandler(log_handler)
    old_level = root_logger.level
    old_prop = root_logger.propagate
    root_logger.setLevel(logging.WARNING)
    root_logger.propagate = False
    try:
        with _freeze(START):
            for name in sorted(healthy_map):
                version, healthy = healthy_map[name]
                stores_examined.append(name)
                key = _store_key(name, "f1")

                # Bare non-finite JSON text check (orjson drop contract)
                _reset_store_globals()
                ha_storage._DISK[key] = '{"x": NaN, "ok": 1}'
                ha_storage._VERSIONS[key] = version
                hass, entry, coord = _make_coord("f1")
                await _run_store_once(name, hass, entry, coord)
                if key not in ha_storage._DISK:
                    orjson_drops += 1

                for idx in range(MUTANTS_PER_ITEM):
                    total_runs += 1
                    mutant = _mutate_payload(healthy, rng, idx)
                    _reset_store_globals()
                    raw_text = json.dumps(mutant, allow_nan=False)
                    ha_storage._DISK[key] = raw_text
                    ha_storage._VERSIONS[key] = version
                    hass, entry, coord = _make_coord("f1")
                    log_handler.records.clear()
                    try:
                        out = await _run_store_once(name, hass, entry, coord)
                    except Exception as exc:
                        crashes.append({
                            "store": name,
                            "idx": str(idx),
                            "exc": f"{type(exc).__name__}: {exc}",
                            "mutant": raw_text[:240],
                        })
                        continue
                    nf = _has_nonfinite(out)
                    if nf is not None:
                        nonfinite_escapes.append({
                            "store": name,
                            "idx": str(idx),
                            "where": nf,
                            "mutant": raw_text[:240],
                        })
                    # Cycle 2 on same hass/entry/disk without clearing disk to check repeated warnings
                    c1_warns = len(log_handler.records)
                    if c1_warns > 0 and idx < 25:
                        log_handler.records.clear()
                        try:
                            # Re-instantiate fresh loader for same disk to simulate next restart/load
                            hass2, entry2, coord2 = _make_coord("f1")
                            await _run_store_once(name, hass2, entry2, coord2)
                        except Exception as exc:
                            crashes.append({
                                "store": f"{name}:cycle2",
                                "idx": str(idx),
                                "exc": f"{type(exc).__name__}: {exc}",
                                "mutant": raw_text[:240],
                            })
                        c2_warns = len(log_handler.records)
                        if c2_warns > 0 and name not in ("manual_plan",):
                            repeat_warns.append({
                                "store": name,
                                "idx": idx,
                                "c1_warns": c1_warns,
                                "c2_warns": c2_warns,
                            })
    finally:
        root_logger.removeHandler(log_handler)
        root_logger.setLevel(old_level)
        root_logger.propagate = old_prop

    return {
        "stores_examined": stores_examined,
        "total_runs": total_runs,
        "orjson_drops": orjson_drops,
        "crashes": crashes,
        "nonfinite_escapes": nonfinite_escapes,
        "repeat_warns_count": len(repeat_warns),
        "repeat_warns_sample": repeat_warns[:15],
    }


async def _fuzz_upgrades(healthy_map: dict[str, tuple[int, dict[str, Any]]], seed: int) -> dict[str, Any]:
    rng = random.Random(seed + 1000)
    upgrade_lines = [
        ln for ln in subprocess.check_output(["python3", "tools/audit/enumerate.py", "d1-stores"], text=True).splitlines()
        if ln.startswith("upgrade ")
    ]
    crashes: list[dict[str, str]] = []
    downgrade_clobbers: list[str] = []
    nonfinite_escapes: list[dict[str, str]] = []
    total_runs = 0
    examined: list[str] = []

    const_to_store = {
        "arbiter_record.py:_STORE_VERSION": "pump_duty",
        "away.py:AWAY_STORE_VERSION": "away",
        "boost.py:BOOST_STORE_VERSION": "boost",
        "const.py:ACCURACY_STORE_VERSION": "accuracy",
        "const.py:ENERGY_STORE_VERSION": "energy",
        "const.py:LEDGER_STORE_VERSION": "ledger",
        "const.py:MANUAL_PLAN_STORE_VERSION": "manual_plan",
        "const.py:PRICE_MODEL_STORE_VERSION": "price_model",
        "const.py:SNAPSHOT_STORE_VERSION": "snapshots",
        "debugger.py:DEBUG_STORE_VERSION": "debug",
        "dhw_learning.py:DHW_DRAWS_STORE_VERSION": "dhw_draws",
        "dhw_learning.py:DHW_PROFILE_STORE_VERSION": "dhw_profile",
        "duty_switch.py:STORE_VERSION": "duty_switch",
        "fault_log.py:FAULT_LOG_STORE_VERSION": "fault_log",
        "hybrid_source.py:HYBRID_STORE_VERSION": "hybrid_source",
        "legionella.py:LEGIONELLA_STORE_VERSION": "dhw_legionella",
        "notifier.py:NOTIFIER_STORE_VERSION": "notifier",
        "off_restore.py:OFF_RESTORE_STORE_VERSION": "off_restore",
        "room_record.py:ROOM_HISTORY_STORE_VERSION": "room_history",
        "room_source.py:ROOM_SOURCE_STORE_VERSION": "room_source",
        "scenario_offer.py:SCENARIO_OFFER_STORE_VERSION": "scenario_offer",
        "slab_keep.py:SLAB_STATE_STORE_VERSION": "slab_state",
        "tank_memory.py:TANK_MEMORY_STORE_VERSION": "tank_memory",
        "thermal_learning.py:THERMAL_LEARNING_STORE_VERSION": "thermal_learning",
        "work.py:PACE_STORE_VERSION": "solve_pace",
    }

    upg_log = logging.getLogger("heatpump_optimizer")
    old_upg_prop = upg_log.propagate
    upg_log.propagate = False
    try:
      with _freeze(START):
        for line in upgrade_lines:
            examined.append(line)
            if "CONFIG_ENTRY_VERSION" in line:
                # upgrade custom_components/heatpump_optimizer/const.py:CONFIG_ENTRY_VERSION v1->7
                ver = int(line.split()[-1].split("->")[0][1:])
                base_entry_data = _make_entry("u1").data
                for idx in range(MUTANTS_PER_ITEM):
                    total_runs += 1
                    mut = _mutate_payload(base_entry_data, rng, idx)
                    hass = harness.FakeHass(_base_states())
                    entry = harness.FakeEntry(
                        entry_id="u1",
                        data=mut if isinstance(mut, dict) else {"bad": mut},
                        options={} if idx % 2 else (mut if isinstance(mut, dict) else {}),
                    )
                    entry.version = ver
                    entry.minor_version = 1 + (idx % 4)
                    try:
                        ok = await integration_init.async_migrate_entry(hass, entry)
                        if not ok:
                            crashes.append({"upgrade": line, "idx": str(idx), "exc": "returned False"})
                    except Exception as exc:
                        crashes.append({"upgrade": line, "idx": str(idx), "exc": f"{type(exc).__name__}: {exc}", "mutant": json.dumps(mut)[:200]})
                continue

            if "DEFROST_STORE_VERSION" in line:
                v1_base = {"factors": [[0.9, 0.85, 0.9, 1.0, 1.0]] * 7, "counts": [[2, 3, 1, 0, 0]] * 7}
                # Test with actual grid shape from healthy defrost
                _, acc_h = healthy_map["accuracy"]
                real_def = acc_h["defrost"]
                v1_base = {"version": 1, "factors": real_def["factors"], "counts": real_def["counts"]}
                for idx in range(MUTANTS_PER_ITEM):
                    total_runs += 1
                    mut = _mutate_payload(v1_base, rng, idx)
                    try:
                        d = defrost.DefrostDerate.from_dict(mut)
                        nf = _has_nonfinite(d.as_dict())
                        if nf is not None:
                            nonfinite_escapes.append({"upgrade": line, "idx": str(idx), "where": nf})
                    except Exception as exc:
                        crashes.append({"upgrade": line, "idx": str(idx), "exc": f"{type(exc).__name__}: {exc}", "mutant": json.dumps(mut)[:200]})
                continue

            sym = line.split()[1].split("custom_components/heatpump_optimizer/")[1]
            sname = const_to_store[sym]
            version, healthy = healthy_map[sname]
            key = _store_key(sname, "u1")

            # Also test downgrade preservation (stored version = version + 1)
            _reset_store_globals()
            sentinel = json.dumps({"future_field": 42, "v": version + 1})
            ha_storage._DISK[key] = sentinel
            ha_storage._VERSIONS[key] = version + 1
            hass, entry, coord = _make_coord("u1")
            try:
                await _run_store_once(sname, hass, entry, coord)
            except Exception as exc:
                crashes.append({"upgrade": f"{line}:downgrade", "idx": "0", "exc": f"{type(exc).__name__}: {exc}"})
            # Attempt a save on the same key
            try:
                st = hpo_store.QuarantiningStore(hass, version, key)
                await st.async_save({"clobbered": True})
            except Exception:
                pass
            if ha_storage._DISK.get(key) != sentinel:
                downgrade_clobbers.append(line)

            # Version fuzzing (v1 for ledger v1->2, v0 for v1 stores)
            old_ver = 1 if sname == "ledger" else 0
            for idx in range(MUTANTS_PER_ITEM):
                total_runs += 1
                mut = _mutate_payload(healthy, rng, idx)
                _reset_store_globals()
                raw_text = json.dumps(mut, allow_nan=False)
                ha_storage._DISK[key] = raw_text
                ha_storage._VERSIONS[key] = old_ver
                hass, entry, coord = _make_coord("u1")
                try:
                    out = await _run_store_once(sname, hass, entry, coord)
                    nf = _has_nonfinite(out)
                    if nf is not None:
                        nonfinite_escapes.append({"upgrade": line, "idx": str(idx), "where": nf})
                except Exception as exc:
                    crashes.append({"upgrade": line, "idx": str(idx), "exc": f"{type(exc).__name__}: {exc}", "mutant": raw_text[:200]})

        # Downgrade test for config entry v8 -> 7
        hass = harness.FakeHass(_base_states())
        entry = _make_entry("u_down", version=c.CONFIG_ENTRY_VERSION + 1)
        if await integration_init.async_migrate_entry(hass, entry):
            downgrade_clobbers.append("CONFIG_ENTRY_VERSION:downgrade")
    finally:
        upg_log.propagate = old_upg_prop

    return {
        "upgrades_examined": examined,
        "total_runs": total_runs,
        "crashes": crashes,
        "nonfinite_escapes": nonfinite_escapes,
        "downgrade_clobbers": downgrade_clobbers,
    }


async def _probe_future_clock(healthy_map: dict[str, tuple[int, dict[str, Any]]]) -> dict[str, Any]:
    """Perturbation 1: instant written by a clock +48h ahead, read back after restart."""
    future = START + timedelta(hours=48)
    issues: list[dict[str, Any]] = []
    # Re-create payloads under future clock
    with _freeze(future):
        future_map = _healthy_payloads()
    with _freeze(START):
        for name in sorted(future_map):
            ver, payload = future_map[name]
            key = _store_key(name, "fc1")
            _reset_store_globals()
            ha_storage._DISK[key] = json.dumps(payload)
            ha_storage._VERSIONS[key] = ver
            hass, entry, coord = _make_coord("fc1")
            try:
                out = await _run_store_once(name, hass, entry, coord)
            except Exception as exc:
                issues.append({"store": name, "kind": "crash", "detail": f"{type(exc).__name__}: {exc}"})
                continue
            saved_after = json.loads(ha_storage._DISK[key]) if key in ha_storage._DISK else None
            # Check if any string instant > START + 1s survived on stores with lead=0
            def _check_future(obj: Any, path: str = "") -> list[str]:
                found: list[str] = []
                if isinstance(obj, dict):
                    for k, v in obj.items():
                        found.extend(_check_future(v, f"{path}/{k}"))
                elif isinstance(obj, list):
                    for i, v in enumerate(obj):
                        found.extend(_check_future(v, f"{path}/{i}"))
                elif isinstance(obj, str) and len(obj) >= 16 and obj[10:11] in ("T", " "):
                    try:
                        dt = datetime.fromisoformat(obj)
                        if dt.tzinfo is not None and dt > START + timedelta(seconds=1):
                            found.append(f"{path}={obj}")
                    except ValueError:
                        pass
                return found

            if name in ("energy", "thermal_learning", "dhw_profile", "dhw_legionella", "duty_switch", "slab_state", "tank_memory", "room_source", "room_history", "pump_duty", "debug", "snapshots", "accuracy", "ledger"):
                left = _check_future(out)
                # Note: lead_pending in accuracy and fuse_advisor_due in ledger have intentional ahead_h
                left = [x for x in left if not any(ok in x for ok in ("lead_pending", "fuse_advisor_due"))]
                if left:
                    issues.append({"store": name, "kind": "future_survived_out", "detail": left[:5]})
                if saved_after is not None:
                    left_disk = [x for x in _check_future(saved_after) if not any(ok in x for ok in ("lead_pending", "fuse_advisor_due"))]
                    if left_disk and name in ("energy", "pump_duty", "slab_state", "tank_memory"):
                        issues.append({"store": name, "kind": "ahead_told_disk_unchanged", "detail": left_disk[:3]})
            elif name == "boost":
                # Check space/since (started in the future!)
                if isinstance(out, dict) and isinstance(out.get("space"), dict) and "since" in out["space"]:
                    try:
                        dt = datetime.fromisoformat(out["space"]["since"])
                        if dt > START + timedelta(seconds=1):
                            issues.append({"store": name, "kind": "space_since_future_survived", "detail": out["space"]["since"]})
                    except ValueError:
                        pass
    return {"future_clock_issues": issues}


async def _probe_save_during_load() -> dict[str, Any]:
    """Perturbation 2: a save starts while the store's startup load is in flight."""
    clobbered: list[dict[str, Any]] = []
    safe: list[str] = []
    cases = [
        "thermal_learning",
        "dhw_profile",
        "dhw_draws",
        "price_model",
        "ledger",
        "accuracy",
        "energy",
        "manual_plan",
        "snapshots",
        "away",
        "boost",
        "pump_duty",
        "duty_switch",
        "dhw_legionella",
        "notifier",
        "room_history",
        "room_source",
        "slab_state",
        "tank_memory",
    ]
    sentinel_stamp = (START - timedelta(hours=2)).isoformat()
    with _freeze(START):
        healthy_map = _healthy_payloads()
        for name in cases:
            ver, payload = healthy_map[name]
            payload = copy.deepcopy(payload)
            # Mark payload unmistakably with sentinel values that defaults won't have
            if name == "thermal_learning":
                payload["buffer_cooling_rate"] = 0.777
                payload["buffer_cooling_samples"] = 42
            elif name == "dhw_profile":
                payload["cooling_rate"] = 0.444
                payload["cooling_samples"] = 33
                payload["hourly_profile"] = [1.5 if i < 12 else 0.5 for i in range(24)]
            elif name == "dhw_draws":
                payload["open_kwh"] = 9.9
                payload["reservoirs"] = {"morning": [3.3, 4.4]}
            elif name == "price_model":
                payload["days_seen"] = ["2026-01-14"]
                payload["model"]["days"] = [7] * len(payload["model"]["days"])
            elif name == "ledger":
                payload["starts"]["lifetime"] = 999
            elif name == "accuracy":
                payload["mode"] = "off"
                payload["comfort"]["overrides"] = 77
            elif name == "energy":
                payload["space_energy_kwh"] = 555.0
                payload["total_energy_kwh"] = 555.0
            elif name == "manual_plan":
                payload["expires_at"] = (START + timedelta(hours=6)).isoformat()
                payload["space_slots"] = [{"start": START.isoformat(), "end": (START + timedelta(hours=2)).isoformat()}]
            elif name == "snapshots":
                payload["bias_days"] = 9
            elif name == "away":
                payload["active"] = True
                payload["migrated_helpers"] = True
                payload["return_time"] = (START + timedelta(hours=24)).isoformat()
            elif name == "boost":
                payload["dhw"] = {"until": (START + timedelta(hours=1)).isoformat(), "hours": 2.0}
                payload["ignore_extheat_block"] = True
            elif name == "pump_duty":
                payload["written"] = {"mode": ["dhw", sentinel_stamp]}
                payload["dropped"] = {"space_setpoint": 37.0}
            elif name == "duty_switch":
                payload["directions"]["dhw_space"]["kept"] = 88
            elif name == "dhw_legionella":
                payload["last_cycle"] = sentinel_stamp
                payload["confirmed"] = True
                payload["overdue_periods"] = 5
            elif name == "notifier":
                payload["sent"] = {"manual:sentinel": (START + timedelta(hours=5)).isoformat()}
            elif name == "room_history":
                base_m = int(START.timestamp()) // 60 - 10
                payload["times"] = f"{base_m},{base_m + 1}"
            elif name == "room_source":
                payload["a"]["stored_kwh"] = 44.0
            elif name == "slab_state":
                payload["slab_c"] = 29.5
                payload["at"] = sentinel_stamp
            elif name == "tank_memory":
                payload["dhw"] = {"level_c": 57.5, "at": sentinel_stamp, "entity_id": "sensor.dhw"}

            _reset_store_globals()
            key = _store_key(name, "race1")
            ha_storage._DISK[key] = json.dumps(payload)
            ha_storage._VERSIONS[key] = ver
            hass, entry, coord = _make_coord("race1")

            gate_entered = asyncio.Event()
            gate_release = asyncio.Event()
            orig_load = ha_storage.Store.async_load

            async def delayed_load(self_store: Any) -> Any:
                if self_store._key == key:
                    gate_entered.set()
                    await gate_release.wait()
                return await orig_load(self_store)

            with patch.object(ha_storage.Store, "async_load", delayed_load):
                if name == "thermal_learning":
                    load_coro = coord._learned.async_load()
                    save_coro = coord._learned.async_save()
                    check = lambda d: d.get("buffer_cooling_samples") == 42
                elif name == "dhw_profile":
                    load_coro = coord._dhw_learner.async_load_profile()
                    save_coro = coord._dhw_learner.async_save_profile()
                    check = lambda d: d.get("cooling_samples") == 33
                elif name == "dhw_draws":
                    load_coro = coord._dhw_learner.async_load_draws()
                    save_coro = coord._dhw_learner.async_save_draws()
                    check = lambda d: d.get("open_kwh") == 9.9
                elif name == "price_model":
                    load_coro = coord._async_load_price_model()
                    save_coro = coord._async_save_price_model()
                    check = lambda d: d.get("days_seen") == ["2026-01-14"]
                elif name == "ledger":
                    load_coro = coord._async_load_ledger()
                    save_coro = coord._async_save_ledger()
                    check = lambda d: d.get("starts", {}).get("lifetime") == 999
                elif name == "accuracy":
                    load_coro = coord._async_load_accuracy()
                    save_coro = coord._async_save_accuracy()
                    check = lambda d: d.get("mode") == "off"
                elif name == "energy":
                    load_coro = coord._async_load_energy_totals()
                    save_coro = coord._async_save_energy_totals()
                    check = lambda d: d.get("space_energy_kwh") == 555.0
                elif name == "manual_plan":
                    load_coro = coord._async_load_manual_plan()
                    save_coro = coord._async_save_manual_plan()
                    check = lambda d: bool(d.get("space_slots"))
                elif name == "snapshots":
                    load_coro = coord._async_load_snapshots()
                    save_coro = coord._async_save_snapshots()
                    check = lambda d: d.get("bias_days") == 9
                elif name == "away":
                    def adopt(p: dict[str, Any]) -> away.AwayState:
                        coord._away_state = away.apply_override_payload(coord._away_state, p)
                        return coord._away_state
                    load_coro = away.restore_override(coord, adopt, entry.data, lambda _e: (None, {}))
                    save_coro = away.persist_override(coord, coord._away_state)
                    check = lambda d: d.get("active") is True
                elif name == "boost":
                    load_coro = boost.restore(coord)
                    save_coro = boost.persist(coord)
                    check = lambda d: d.get("ignore_extheat_block") is True
                elif name == "pump_duty":
                    st = arbiter_record.state_for(coord)
                    load_coro = arbiter_record.load_record(st, lambda: arbiter_record.store_of(hass, "race1"), hass)
                    save_coro = arbiter_record.persist_record(st, arbiter_record.store_of(hass, "race1"), entry)
                    check = lambda d: d.get("written", {}).get("mode", [None])[0] == "dhw"
                elif name == "duty_switch":
                    rec = duty_switch._Record(
                        hass=hass,
                        store=hpo_store.QuarantiningStore(hass, duty_switch.STORE_VERSION, key),
                    )
                    load_coro = duty_switch.async_load(rec)
                    save_coro = duty_switch.async_save_record(rec)
                    check = lambda d: d.get("directions", {}).get("dhw_space", {}).get("kept") == 88
                elif name == "dhw_legionella":
                    guard = coord._legionella
                    guard.counted_from = START  # non-None anchor so async_save proceeds
                    load_coro = guard.async_load()
                    save_coro = guard.async_save()
                    check = lambda d: d.get("overdue_periods") == 5
                elif name == "notifier":
                    nf = notifier.Notifier(hass, "race1", lambda coro: coro.close())
                    load_coro = nf.async_load()
                    save_coro = nf._async_save()
                    check = lambda d: "manual:sentinel" in (d.get("sent") or {})
                elif name == "room_history":
                    rec = room_record._new_record(hass, entry)
                    load_coro = room_record._load(rec, START)
                    save_coro = room_record._persist(rec)
                    check = lambda d: bool(d.get("times"))
                elif name == "room_source":
                    load_coro = boost.restore_room_source(coord, entry.data)
                    save_coro = boost.persist_room_source(coord, entry.data, throttle=False)
                    check = lambda d: d.get("a", {}).get("stored_kwh") == 44.0
                elif name == "slab_state":
                    sk = slab_keep.SlabKeep(hass, "race1")
                    load_coro = sk.async_first_seed(START, ThermalState(room_temperature=21.0, outdoor_temperature=2.0), ThermalParameters(has_thermal_slab=True) if hasattr(ThermalParameters, "has_thermal_slab") else ThermalParameters(), True)
                    save_coro = sk._persist({"slab_c": 21.0}, START)
                    check = lambda d: d.get("slab_c") == 29.5
                elif name == "tank_memory":
                    tm = tank_memory.TankMemory(hass, "race1")
                    load_coro = tm.async_restore()
                    from heatpump_optimizer.inputs import InputReading
                    save_coro = tm.async_note(START, ((InputReading("dhw", "sensor.dhw", value=40.0), "sensor.dhw"),))
                    check = lambda d: d.get("dhw", {}).get("level_c") == 57.5
                else:
                    continue

                t_load = asyncio.create_task(load_coro)
                try:
                    await asyncio.wait_for(gate_entered.wait(), timeout=1.0)
                except asyncio.TimeoutError:
                    gate_release.set()
                    await t_load
                    safe.append(f"{name}:no_store_read")
                    continue
                t_save = asyncio.create_task(save_coro)
                await asyncio.sleep(0.01)
                gate_release.set()
                await asyncio.wait_for(asyncio.gather(t_load, t_save), timeout=5.0)

            final_disk = json.loads(ha_storage._DISK[key])
            if check(final_disk):
                safe.append(name)
            else:
                clobbered.append({"store": name, "final_disk": str(final_disk)[:220]})
    return {"clobbered": clobbered, "safe": safe}


async def _probe_legacy_actuator_write() -> dict[str, Any]:
    """Perturbation 3: previous release's persisted records driven to first actuator write."""
    results: dict[str, Any] = {}
    with _freeze(START):
        _reset_store_globals()
        hass, entry, coord = _make_coord("leg1")
        now_iso = (START - timedelta(hours=3)).isoformat()
        # Seed legacy pump_duty with manual: true, silent without night_before, and old written holds
        pd_key = _store_key("pump_duty", "leg1")
        ha_storage._DISK[pd_key] = json.dumps({
            "manual": True,
            "written": {"mode": ["DHW", now_iso], "dhw_setpoint": [55.0, now_iso], "silent": [True, now_iso]},
        })
        ha_storage._VERSIONS[pd_key] = 1

        # Seed legacy off_restore with bare-number entry and legacy None entry
        or_key = _store_key("off_restore", "leg1")
        ha_storage._DISK[or_key] = json.dumps({"armed": {"space": 32.0, "mode": None, "bad_entry": "oops"}})
        ha_storage._VERSIONS[or_key] = 1

        # Seed legacy manual_plan from before created_at
        mp_key = _store_key("manual_plan", "leg1")
        ha_storage._DISK[mp_key] = json.dumps({"space_slots": [], "expires_at": (START + timedelta(hours=2)).isoformat()})
        ha_storage._VERSIONS[mp_key] = 1

        # Seed legacy boost without hours / space_settle
        b_key = _store_key("boost", "leg1")
        ha_storage._DISK[b_key] = json.dumps({"dhw": {"until": (START + timedelta(hours=1)).isoformat()}})
        ha_storage._VERSIONS[b_key] = 1

        # Seed legacy away without migrated_helpers
        aw_key = _store_key("away", "leg1")
        ha_storage._DISK[aw_key] = json.dumps({"active": True, "return_time": (START + timedelta(hours=5)).isoformat()})
        ha_storage._VERSIONS[aw_key] = 1

        # Load them all
        pd_state = arbiter_record.state_for(coord)
        await arbiter_record.load_record(pd_state, lambda: arbiter_record.store_of(hass, "leg1"), hass)
        held_or = await off_restore._armed_record(hass, entry)
        await coord._async_load_manual_plan()
        await boost.restore(coord)
        def adopt(p: dict[str, Any]) -> away.AwayState:
            coord._away_state = away.apply_override_payload(coord._away_state, p)
            return coord._away_state
        await away.restore_override(coord, adopt, entry.data, lambda _e: (None, {}))

        # Check pump_duty silent night_before synthesized, off_restore dropped bad_entry, away helper migration
        results["pump_duty_night_before"] = dict(pd_state.night_before)
        results["pump_duty_written_keys"] = sorted(pd_state.written.keys())
        results["off_restore_armed"] = dict(held_or.armed)
        results["manual_plan_loaded"] = coord._manual_override is not None
        results["boost_dhw_active"] = boost.held_for(coord).active(boost.CHANNEL_DHW, START) if hasattr(boost.held_for(coord), "active") else (boost.CHANNEL_DHW in boost.held_for(coord).until)
        results["away_active_after_legacy_migrate"] = coord._away_state.override_active

        # Drive off_restore restore on switch to off (first actuator write)
        calls: list[tuple[str, str, dict[str, Any]]] = []
        orig_call = hass.services.async_call
        async def capture_call(domain: str, service: str, data: dict[str, Any], blocking: bool = False) -> None:
            calls.append((domain, service, dict(data)))
        hass.services.async_call = capture_call
        hass.states.set("number.space_sp", harness.FakeState("35.0", unit="°C"))
        hass.states.set("select.mode", harness.FakeState("dhw"))
        await off_restore.async_restore(hass, entry, entry.data, "legacy_test")
        results["off_restore_calls"] = len(calls)
        results["off_restore_remaining"] = dict(held_or.armed)
        # Also test legacy bare-number off_restore when space entity is missing
        _reset_store_globals()
        hass2, entry2, _ = _make_coord("leg2")
        ha_storage._DISK[_store_key("off_restore", "leg2")] = json.dumps({"armed": {"heat_curve_displace": 0.0, "space_setpoint": {"entity_id": "number.space_sp", "value": 30.0}}})
        ha_storage._VERSIONS[_store_key("off_restore", "leg2")] = 1
        held2 = await off_restore._armed_record(hass2, entry2)
        results["off_restore_leg2_armed"] = dict(held2.armed)
    return results


async def _main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=1302)
    parser.add_argument("--perturb", choices=["none", "no_wait_fix", "strip_sanitize"], default="none")
    parser.add_argument("--out-json", type=str, default="")
    args = parser.parse_args()

    t0_wall = time.perf_counter()
    t0_proc = time.process_time()
    t0_thread = time.thread_time()
    sw0 = _swapins()

    with _freeze(START):
        healthy_map = _healthy_payloads()

    if args.perturb == "strip_sanitize":
        with patch.object(hpo_store, "_sanitize", side_effect=lambda x: x):
            store_res = await _fuzz_all_stores(healthy_map, args.seed)
    else:
        store_res = await _fuzz_all_stores(healthy_map, args.seed)

    upgrade_res = await _fuzz_upgrades(healthy_map, args.seed)
    future_res = await _probe_future_clock(healthy_map)
    if args.perturb == "no_wait_fix":
        with patch.object(hpo_store.QuarantiningStore, "async_wait_for_read", lambda self: asyncio.sleep(0)):
            race_res = await _probe_save_during_load()
    else:
        race_res = await _probe_save_during_load()
    legacy_res = await _probe_legacy_actuator_write()

    wall = time.perf_counter() - t0_wall
    proc_cpu = time.process_time() - t0_proc
    thr_cpu = time.thread_time() - t0_thread
    tf = proc_cpu / max(thr_cpu, 1e-9)

    summary = {
        "stores": store_res,
        "upgrades": upgrade_res,
        "future_clock": future_res,
        "save_during_load": race_res,
        "legacy_actuator": legacy_res,
    }
    if args.out_json:
        Path(args.out_json).write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")

    print(f"RESULT stores_examined={len(store_res['stores_examined'])} count")
    print(f"RESULT upgrades_examined={len(upgrade_res['upgrades_examined'])} count")
    print(f"RESULT store_fuzz_runs={store_res['total_runs']} count")
    print(f"RESULT upgrade_fuzz_runs={upgrade_res['total_runs']} count")
    print(f"RESULT store_crashes={len(store_res['crashes'])} count")
    print(f"RESULT store_nonfinite_escapes={len(store_res['nonfinite_escapes'])} count")
    print(f"RESULT store_repeat_warns={store_res['repeat_warns_count']} count")
    print(f"RESULT orjson_drops={store_res['orjson_drops']} count")
    print(f"RESULT upgrade_crashes={len(upgrade_res['crashes'])} count")
    print(f"RESULT upgrade_nonfinite_escapes={len(upgrade_res['nonfinite_escapes'])} count")
    print(f"RESULT upgrade_downgrade_clobbers={len(upgrade_res['downgrade_clobbers'])} count")
    print(f"RESULT future_clock_issues={len(future_res['future_clock_issues'])} count")
    print(f"RESULT midload_save_clobbered={len(race_res['clobbered'])} count")
    print(f"RESULT legacy_away_active={int(legacy_res['away_active_after_legacy_migrate'])} flag")
    print(f"RESULT legacy_off_restore_remaining={len(legacy_res['off_restore_remaining'])} count")
    print(f"RESULT wall_s={wall:.3f} s")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))

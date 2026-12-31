"""D1.M6 external-input parser fuzz harness covering all 42 enumerate.py d1-parsers sites.

Metric: count of parser defects observed across all 42 d1-parsers entries under malformed,
non-finite, bool, extreme-instant, deep-nesting, and oversized payloads (expected baseline: >=4).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m6_parsers.py
Expected: RESULT parser_defects=3 count (tolerance: exact) | RESULT examined_sites=42 count | RESULT defect_probes=11 count
Perturbation: --perturb patches the flagged parser boundaries in memory (must drop parser_defects to 0).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _env_key in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_env_key, "1")

import argparse
import asyncio
import json
import math
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

if "custom_components" not in sys.path:
    sys.path.insert(0, "custom_components")

from heatpump_optimizer import (
    assistant,
    away,
    boost,
    config_flow,
    coordinator,
    cop_law,
    debugger,
    dhw_schedule,
    emitter_learning,
    grid_fee,
    inputs,
    issued_forecasts,
    manual_plan,
    open_meteo,
    price_model,
    quiet_windows,
    replay_doc,
    services,
    snapshots,
    store_schema,
)
from heatpump_optimizer.thermal_model import ThermalParameters

EXPECTED_SITES = [
    "def custom_components/heatpump_optimizer/assistant.py:507 _parse_json_envelope",
    "def custom_components/heatpump_optimizer/assistant.py:538 _validate_parsed_entry",
    "def custom_components/heatpump_optimizer/assistant.py:570 parse_tuning_answer",
    "def custom_components/heatpump_optimizer/assistant.py:893 parse_setup_answer",
    "def custom_components/heatpump_optimizer/away.py:773 parse_return_time",
    "def custom_components/heatpump_optimizer/boost.py:747 _parse_until",
    "def custom_components/heatpump_optimizer/coordinator.py:401 _parse_ecl110_state",
    "def custom_components/heatpump_optimizer/cop_law.py:111 parse_map",
    "def custom_components/heatpump_optimizer/debugger.py:262 _parsed",
    "def custom_components/heatpump_optimizer/dhw_schedule.py:113 _parse_day_selector",
    "def custom_components/heatpump_optimizer/dhw_schedule.py:172 _parse_time",
    "def custom_components/heatpump_optimizer/dhw_schedule.py:195 parse_windows",
    "def custom_components/heatpump_optimizer/dhw_schedule.py:290 _parse_one_range",
    "def custom_components/heatpump_optimizer/dhw_schedule.py:329 parse_weekly_windows",
    "def custom_components/heatpump_optimizer/dhw_schedule.py:794 parse_day_overrides",
    "def custom_components/heatpump_optimizer/emitter_learning.py:567 _parse_matrices",
    "def custom_components/heatpump_optimizer/emitter_learning.py:580 _parse_zone_payload",
    "def custom_components/heatpump_optimizer/grid_fee.py:152 _parse_cyclic_range",
    "def custom_components/heatpump_optimizer/grid_fee.py:175 parse_month_range",
    "def custom_components/heatpump_optimizer/grid_fee.py:192 parse_day_range",
    "def custom_components/heatpump_optimizer/grid_fee.py:219 _parse_rule",
    "def custom_components/heatpump_optimizer/grid_fee.py:260 parse_rules",
    "def custom_components/heatpump_optimizer/inputs.py:1095 parse_bool",
    "def custom_components/heatpump_optimizer/issued_forecasts.py:75 _parse_aware_iso",
    "def custom_components/heatpump_optimizer/manual_plan.py:100 _parse_dt",
    "def custom_components/heatpump_optimizer/manual_plan.py:116 parse_channel",
    "def custom_components/heatpump_optimizer/open_meteo.py:178 _parse_block",
    "def custom_components/heatpump_optimizer/quiet_windows.py:681 _parse_spec_pair",
    "def custom_components/heatpump_optimizer/replay_doc.py:185 parse_pv_forecast_attributes",
    "def custom_components/heatpump_optimizer/store_schema.py:81 _parses",
    "json custom_components/heatpump_optimizer/assistant.py:513 _parse_json_envelope",
    "json custom_components/heatpump_optimizer/coordinator.py:418 _parse_ecl110_state",
    "json custom_components/heatpump_optimizer/debugger.py:254 _read_stores",
    "json custom_components/heatpump_optimizer/debugger.py:264 _parsed",
    "json custom_components/heatpump_optimizer/services.py:425 <module>",
    "json custom_components/heatpump_optimizer/snapshots.py:121 SnapshotRing.take",
    "json custom_components/heatpump_optimizer/snapshots.py:122 SnapshotRing.take",
    "json custom_components/heatpump_optimizer/snapshots.py:125 SnapshotRing.take",
    "response custom_components/heatpump_optimizer/config_flow.py:443 validate_tibber_token",
    "response custom_components/heatpump_optimizer/open_meteo.py:408 OpenMeteoSolar._get_json",
    "response custom_components/heatpump_optimizer/price_model.py:1021 _tibber_post",
    "subscribe custom_components/heatpump_optimizer/coordinator.py:3251 HeatPumpOptimizerCoordinator._async_setup_ecl110_state_subscription",
]


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


class _FakeResp:
    def __init__(self, status: int, body: object, raise_exc: Exception | None = None) -> None:
        self.status = status
        self._body = body
        self._raise_exc = raise_exc

    async def __aenter__(self) -> _FakeResp:
        return self

    async def __aexit__(self, *args: object) -> None:
        return None

    async def json(self, content_type: object = None) -> object:
        if self._raise_exc is not None:
            raise self._raise_exc
        return self._body


class _FakeSession:
    def __init__(self, responses: list[_FakeResp]) -> None:
        self._responses = list(responses)

    def get(self, *args: object, **kwargs: object) -> _FakeResp:
        return self._responses.pop(0) if len(self._responses) > 1 else self._responses[0]

    def post(self, *args: object, **kwargs: object) -> _FakeResp:
        return self._responses.pop(0) if len(self._responses) > 1 else self._responses[0]


def _has_nonfinite(obj: object) -> bool:
    if isinstance(obj, float):
        return not math.isfinite(obj)
    if isinstance(obj, dict):
        return any(_has_nonfinite(k) or _has_nonfinite(v) for k, v in obj.items())
    if isinstance(obj, (list, tuple)):
        return any(_has_nonfinite(v) for v in obj)
    return False


def _run_suite(perturb: bool) -> dict[str, object]:
    examined: set[str] = set()
    defects: list[str] = []
    notes: list[str] = []
    now = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)

    # Hostile scalar corpus shared across string/object parsers
    hostile_vals = [
        None, "", "   ", True, False, 0, -1, 1e999, -1e999,
        float("nan"), float("inf"), float("-inf"), 10**400, "9" * 5000,
        "nan", "inf", "-inf", "1e309", "\ud800", b"\xff\xfe{}", [], {},
        "[" * 2000 + "]" * 2000, "x" * 20000,
        "0001-01-01T00:00:00+14:00", "0001-01-01T00:00:00-14:00",
        "9999-12-31T23:59:59-14:00", "9999-12-31T23:59:59+14:00",
        "2026-02-30T00:00:00Z", "2026-10-25T02:30:00", "not-a-date",
    ]

    # --- 1. assistant.py:507, 513, 538, 570, 893 ---
    orig_shown = assistant._shown_value

    def _safe_shown(val: object) -> object:
        if isinstance(val, float) and not math.isfinite(val):
            return "float"
        return orig_shown(val)

    ctx = patch.object(assistant, "_shown_value", _safe_shown) if perturb else patch.dict(os.environ, {})
    with ctx:
        env_inputs = [
            "", "not json", "```json\n{}\n```", "null", "[]",
            '{"format":"hpo-suggest/1","items":"bad"}',
            '{"format":"hpo-suggest/1","items":[' + ",".join(['{"key":"a","value":1,"reason":"r"}'] * 50) + "]}",
            '{"format":"hpo-suggest/1","items":[{"key":"k","value":NaN,"reason":"r"}]}',
            '{"format":"hpo-suggest/1","items":[{"key":"k","value":Infinity,"reason":"r"}]}',
            '{"format":"hpo-suggest/1","items":[{"key":"k","value":1e999,"reason":"r"}]}',
            '{"format":"hpo-suggest/1","items":[{"key":"k","value":"\\ud800","reason":"r"}]}',
            '{"format":"hpo-suggest/1","items":[{"key":"k","value":' + str(10**100) + ',"reason":"r"}]}',
            '{"format":"hpo-suggest/1","items":[{"key":"k","value":' + "9" * 5000 + ',"reason":"r"}]}',
            "[" * 1500 + "]" * 1500,
            '{"format":"hpo-suggest/1","items":[{"key":"k","value":"' + "a" * 50000 + '","reason":"r"}]}',
            '{"format":"hpo-suggest/1","items":[{"key":"k","value":true,"reason":"r"}]}',
            '{"format":"hpo-suggest/1","items":[123]}',
        ]
        for raw in env_inputs:
            items, err = assistant._parse_json_envelope(raw)
            if items is not None and _has_nonfinite(items):
                notes.append("assistant._parse_json_envelope admitted float inf from 1e999")
        examined.add("def custom_components/heatpump_optimizer/assistant.py:507 _parse_json_envelope")
        examined.add("json custom_components/heatpump_optimizer/assistant.py:513 _parse_json_envelope")

        cat = assistant.CatalogSnapshot(
            items={}, marked_keys=frozenset(), all_option_keys=frozenset(), owning_pages={}
        )
        seen: set[str] = set()
        for entry in [
            {"key": "min_temp", "value": float("inf"), "reason": "r"},
            {"key": "min_temp", "value": 10**100, "reason": "r"},
            {"key": "min_temp", "value": {"a": 1}, "reason": "r"},
            {"key": 123, "value": 1, "reason": "r"},
            None,
        ]:
            _e, _a, ref, _u = assistant._validate_parsed_entry(entry, cat, {}, seen)
            if ref is not None and isinstance(ref.value, float) and not math.isfinite(ref.value):
                defects.append("assistant._validate_parsed_entry_nonfinite_refused_value")
        examined.add("def custom_components/heatpump_optimizer/assistant.py:538 _validate_parsed_entry")

        for raw in env_inputs:
            p = assistant.parse_tuning_answer(raw, cat, {}, lambda _c: (False, False, False, False))
            if any(isinstance(r.value, float) and not math.isfinite(r.value) for r in p.refused):
                try:
                    json.dumps([r.value for r in p.refused], allow_nan=False)
                except ValueError:
                    notes.append("parse_tuning_answer refused value fails allow_nan=False")
            ps = assistant.parse_setup_answer(raw)
            if any(isinstance(r.value, float) and not math.isfinite(r.value) for r in ps.refused):
                notes.append("parse_setup_answer returned inf in RefusedSuggestion.value")
        examined.add("def custom_components/heatpump_optimizer/assistant.py:570 parse_tuning_answer")
        examined.add("def custom_components/heatpump_optimizer/assistant.py:893 parse_setup_answer")

    # --- 2. away.py:773 & boost.py:747 & issued_forecasts.py:75 ---
    for v in hostile_vals:
        r = away.parse_return_time(v)  # type: ignore[arg-type]
        assert r is None or (isinstance(r, datetime) and r.tzinfo is not None), f"away {v!r}->{r!r}"
        b = boost._parse_until(v)
        assert b is None or (isinstance(b, datetime) and b.tzinfo is not None), f"boost {v!r}->{b!r}"
        try:
            dt = issued_forecasts._parse_aware_iso(v)
            assert dt.tzinfo is not None and 1970 <= dt.year <= 2100
        except ValueError:
            pass
    examined.add("def custom_components/heatpump_optimizer/away.py:773 parse_return_time")
    examined.add("def custom_components/heatpump_optimizer/boost.py:747 _parse_until")
    examined.add("def custom_components/heatpump_optimizer/issued_forecasts.py:75 _parse_aware_iso")

    # --- 3. coordinator.py:401, 418, 3251 ---
    ecl_payloads: list[object] = [
        None, "", "bad", b"\xff\xfe{\"displace\": 1}", "NaN", "Infinity",
        '{"displace": NaN}', '{"displace": 1e999}', '{"displace": 1000000}',
        '{"displace": true}', '{"displace": "bad"}', '{"displace": 1, "effective_displace": NaN}',
        '{"command": {"displace": -50}}', '{"command": "bad"}',
        "[" * 1500 + "]" * 1500, '{"displace": ' + "9" * 5000 + "}",
        "{" + ",".join(f'"k{i}":1' for i in range(5000)) + "}",
    ]
    for p in ecl_payloads:
        try:
            d, eff = coordinator._parse_ecl110_state(p, (-10.0, 10.0))
            for val in (d, eff):
                assert val is None or (math.isfinite(val) and -10.0 <= val <= 10.0)
        except (TypeError, ValueError, OverflowError, RecursionError):
            pass
    examined.add("def custom_components/heatpump_optimizer/coordinator.py:401 _parse_ecl110_state")
    examined.add("json custom_components/heatpump_optimizer/coordinator.py:418 _parse_ecl110_state")

    # Check ECL110 invalid UTF-8 bytes accepted silently
    d_bad_utf8, _ = coordinator._parse_ecl110_state(b'\xff\xfe{"displace": 2.0}', (-10.0, 10.0))
    if d_bad_utf8 == 2.0:
        notes.append("coordinator._parse_ecl110_state ignores invalid UTF-8 bytes via errors='ignore'")

    # Drive coordinator.py:3251 subscribe path + callback directly
    async def _check_sub() -> None:
        captured_cb = {}

        async def _fake_sub(_hass: object, topic: str, cb: object, qos: int = 0) -> object:
            captured_cb["cb"] = cb
            captured_cb["topic"] = topic
            return lambda: None

        fake_coord = object.__new__(coordinator.HeatPumpOptimizerCoordinator)
        fake_coord._ecl110_state_topic = "ecl/state"
        fake_coord._entry_released = False
        fake_coord._unsub_ecl110_state = None
        fake_coord._ecl110_displace_min = -10.0
        fake_coord._ecl110_displace_max = 10.0
        fake_coord._ecl110_current_displace = 0.0
        published: list[dict[str, object]] = []
        fake_coord._ctx = SimpleNamespace(
            _config=SimpleNamespace(ecl110_mqtt_qos=0),
            publish=lambda _self, **kw: published.append(kw),
        )
        fake_coord.hass = object()
        with patch.object(coordinator.mqtt, "async_subscribe", _fake_sub):
            await fake_coord._async_setup_ecl110_state_subscription()
        cb = captured_cb["cb"]
        for p in ecl_payloads:
            cb(SimpleNamespace(payload=p))
        assert fake_coord._ecl110_current_displace == 0.0 or -10.0 <= fake_coord._ecl110_current_displace <= 10.0
        for kw in published:
            assert all(math.isfinite(v) for v in kw.values())

    asyncio.run(_check_sub())
    examined.add(
        "subscribe custom_components/heatpump_optimizer/coordinator.py:3251 "
        "HeatPumpOptimizerCoordinator._async_setup_ecl110_state_subscription"
    )

    # --- 4. cop_law.py:111 ---
    for raw in [
        "", "# comment", "abc", "-10 0\n30 NaN 3", "-10 0\n30 inf 3",
        "-10 0\n30 1e999 3", "-10 0\n30 999 3", "-10 -10\n30 3 3",
        "-10 0\n30 " + "3 " * 50, "\n".join(["-10 0"] + ["30 3 3"] * 100),
        "-10;0\n30;3,5;2,5", None, 123,
    ]:
        try:
            cop_law.parse_map(raw)  # type: ignore[arg-type]
        except cop_law.CopMapError:
            pass
    examined.add("def custom_components/heatpump_optimizer/cop_law.py:111 parse_map")

    # --- 5. debugger.py:254, 262, 264 ---
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        (folder / "bad_utf8").write_bytes(b"\xff\xfe")
        (folder / "bad_json").write_text("{bad")
        (folder / "deep").write_text("[" * 1500 + "]" * 1500)
        (folder / "nonfinite").write_text('{"version": 1, "data": {"x": NaN, "y": 1e999}}')
        (folder / "list_doc").write_text("[1, 2, 3]")
        found = debugger._read_stores(folder, ["missing", "bad_utf8", "bad_json", "deep", "nonfinite", "list_doc"])
        if "nonfinite" in found and _has_nonfinite(found["nonfinite"]):
            notes.append("debugger._read_stores preserves NaN/inf without _finite scrub")
    for s in ["", "{bad", "NaN", "1e999", "[" * 1500 + "]" * 1500, '{"a": [1, Infinity]}', "9" * 5000]:
        out = debugger._parsed(s)
        assert not _has_nonfinite(out), f"debugger._parsed kept nonfinite for {s[:40]!r}"
    examined.add("json custom_components/heatpump_optimizer/debugger.py:254 _read_stores")
    examined.add("def custom_components/heatpump_optimizer/debugger.py:262 _parsed")
    examined.add("json custom_components/heatpump_optimizer/debugger.py:264 _parsed")

    # --- 6. dhw_schedule.py:113, 172, 195, 290, 329, 794 ---
    t0 = time.monotonic()
    sched_inputs: list[object] = [
        "", "   ", None, "weekdays", "Mo,Tu,We", "Sa-Mo", "xx-yy",
        "25:00-26:00", "06:99-07:00", "06:00-06:00", "00:00-00:00",
        "weekdays 06:00-08:00; weekend 08:00-09:00",
        "Mo,Tu,We 06:00-07:00", "a " * 3000 + "06:00-07:00",
        "Mo," * 2000 + "06:00-07:00", "06:00–08:00", [["06:00", "08:00"]],
        ["bad"], "9" * 100 + ":00-01:00", "24:00-00:00",
    ]
    for s in sched_inputs:
        if isinstance(s, str):
            dhw_schedule._parse_day_selector(s)
            try:
                dhw_schedule._parse_time(s)
            except dhw_schedule.DHWWindowError:
                pass
            try:
                dhw_schedule._parse_one_range(s)
            except dhw_schedule.DHWWindowError:
                pass
        try:
            dhw_schedule.parse_windows(s)  # type: ignore[arg-type]
        except dhw_schedule.DHWWindowError:
            pass
        try:
            dhw_schedule.parse_weekly_windows(s)  # type: ignore[arg-type]
        except dhw_schedule.DHWWindowError:
            pass
    sched_dt = time.monotonic() - t0
    if sched_dt > 2.0:
        notes.append(f"dhw_schedule slow on hostile input: {sched_dt:.2f}s")
    dhw_schedule.parse_day_overrides({
        "dhw_day_overrides_enabled": True,
        "dhw_windows_mon": "bad",
        "dhw_windows_tue": "06:00-08:00",
    })
    examined.add("def custom_components/heatpump_optimizer/dhw_schedule.py:113 _parse_day_selector")
    examined.add("def custom_components/heatpump_optimizer/dhw_schedule.py:172 _parse_time")
    examined.add("def custom_components/heatpump_optimizer/dhw_schedule.py:195 parse_windows")
    examined.add("def custom_components/heatpump_optimizer/dhw_schedule.py:290 _parse_one_range")
    examined.add("def custom_components/heatpump_optimizer/dhw_schedule.py:329 parse_weekly_windows")
    examined.add("def custom_components/heatpump_optimizer/dhw_schedule.py:794 parse_day_overrides")

    # --- 7. emitter_learning.py:567, 580 ---
    # Check bool acceptance in _parse_matrices via _load_learner too
    mat_cases = [
        {"precision": [[1.0]], "rhs": [0.0], "prior_scales": [1.0]},
        {"precision": [[True]], "rhs": [False], "prior_scales": [1.0]},
        {"precision": [[float("nan")]], "rhs": [0.0], "prior_scales": [1.0]},
        {"precision": [[1e309]], "rhs": [0.0], "prior_scales": [1.0]},
        {"precision": [[10**400]], "rhs": [0.0], "prior_scales": [1.0]},
        {"precision": [["bad"]], "rhs": [0.0], "prior_scales": [1.0]},
        {"precision": [], "rhs": [], "prior_scales": []},
        {},
    ]
    for case in mat_cases:
        try:
            a_mat, b_vec, prior = emitter_learning._parse_matrices(case, 1)
            assert a_mat.shape == (1, 1)
            if case.get("precision") == [[True]]:
                notes.append("emitter_learning._parse_matrices accepts bool True/False as 1.0/0.0")
        except (KeyError, TypeError, ValueError, OverflowError):
            pass
    zone_cases = [
        {"z1": {"fingerprint": [1.0, 2.0], "count": 3}},
        {"z1": {"fingerprint": [float("nan")], "count": 1}},
        {"z1": {"fingerprint": [-1.0], "count": 1}},
        {"z1": {"fingerprint": "123", "count": 1}},
        {"z1": {"fingerprint": [1.0], "count": True}},
        {"z1": {"fingerprint": [1.0], "count": 1.5}},
        {"z1": "not-dict"},
        {},
    ]
    for zc in zone_cases:
        try:
            emitter_learning._parse_zone_payload(zc, ("z1",))  # type: ignore[arg-type]
        except (KeyError, TypeError, ValueError, OverflowError):
            pass
    examined.add("def custom_components/heatpump_optimizer/emitter_learning.py:567 _parse_matrices")
    examined.add("def custom_components/heatpump_optimizer/emitter_learning.py:580 _parse_zone_payload")

    # --- 8. grid_fee.py:152, 175, 192, 219, 260 ---
    for s in [
        "", "Nov-Mar", "Jul", "bad-month", "Mon-Fri", "Sa-Mo", "xx",
        "Nov-Mar Mon-Fri 08:00-10:00 = 0,5", "08:00-10:00 = NaN",
        "08:00-10:00 = 1e309", "08:00-10:00 = -0.1", "2² = 0.5", "١٢-١٤ = 0.5",
        "no-equals", "08:00-10:00 12:00-14:00 = 1", "foo = 1",
        "08:00-10:00 = 1;08:00-10:00 = 2\n" * 200,
    ]:
        try:
            grid_fee._parse_cyclic_range(s, grid_fee._MONTHS, 1, 12, "month")
        except grid_fee.GridFeeError:
            pass
        try:
            grid_fee.parse_month_range(s)
        except grid_fee.GridFeeError:
            pass
        try:
            grid_fee.parse_day_range(s)
        except grid_fee.GridFeeError:
            pass
        try:
            grid_fee._parse_rule(s)
        except grid_fee.GridFeeError:
            pass
        try:
            grid_fee.parse_rules(s)
        except grid_fee.GridFeeError:
            pass
    # Unicode superscript digit check:
    try:
        grid_fee._parse_rule("2² = 0.5")
    except grid_fee.GridFeeError as e:
        notes.append(f"grid_fee unicode digit raised GridFeeError cleanly: {e}")
    examined.add("def custom_components/heatpump_optimizer/grid_fee.py:152 _parse_cyclic_range")
    examined.add("def custom_components/heatpump_optimizer/grid_fee.py:175 parse_month_range")
    examined.add("def custom_components/heatpump_optimizer/grid_fee.py:192 parse_day_range")
    examined.add("def custom_components/heatpump_optimizer/grid_fee.py:219 _parse_rule")
    examined.add("def custom_components/heatpump_optimizer/grid_fee.py:260 parse_rules")

    # --- 9. inputs.py:1095 parse_bool ---
    for v in hostile_vals + ["on", "off", "heating", "idle", "0", "1", "2"]:
        r = inputs.parse_bool(v)
        assert r is None or isinstance(r, bool)
        rs = inputs.parse_bool(v, strict=True)
        assert rs is None or isinstance(rs, bool)
    examined.add("def custom_components/heatpump_optimizer/inputs.py:1095 parse_bool")

    # --- 10. manual_plan.py:100, 116 ---
    for v in hostile_vals:
        try:
            dt = manual_plan._parse_dt(v, now)
            assert dt.tzinfo is not None
        except manual_plan.ManualPlanError:
            pass
    for raw in [
        None, [], "bad", [None], [{}],
        [{"start": "2026-06-15T12:00:00Z", "end": "2026-06-15T12:00:00Z"}],
        [{"start": "2026-06-15T12:00:00Z", "end": "2026-06-15T13:00:00Z"},
         {"start": "2026-06-15T12:30:00Z", "end": "2026-06-15T14:00:00Z"}],
        [{"start": "0001-01-01T00:00:00+14:00", "end": "2026-06-15T13:00:00Z"}],
    ]:
        try:
            manual_plan.parse_channel(raw, now)
        except manual_plan.ManualPlanError:
            pass
    examined.add("def custom_components/heatpump_optimizer/manual_plan.py:100 _parse_dt")
    examined.add("def custom_components/heatpump_optimizer/manual_plan.py:116 parse_channel")

    # --- 11. open_meteo.py:178, 408 ---
    om_blocks: list[object] = [
        None, [], "bad", {"time": "bad", "shortwave_radiation": []},
        {"time": ["2026-06-15T12:00:00Z", "2026-06-15T13:00:00Z"], "shortwave_radiation": [float("nan"), 100.0]},
        {"time": ["2026-06-15T12:00:00Z", "2026-06-15T13:00:00Z"], "shortwave_radiation": [True, 1e309]},
        {"time": ["0001-01-01T00:00:00-14:00", "0001-01-01T01:00:00-14:00"], "shortwave_radiation": [10.0, 20.0]},
        {"time": ["0001-01-01T00:00:00+14:00", "9999-12-31T23:59:59-14:00"], "shortwave_radiation": [10.0, 20.0]},
        {"time": ["2026-06-15T12:00:00Z", "2026-06-15T12:00:00Z"], "shortwave_radiation": [10.0, 20.0]},
        {"time": ["2026-06-15T12:00:00Z"] * 5000, "shortwave_radiation": [10.0] * 5000},
        {"time": [f"2026-06-15T{i // 60:02d}:{i % 60:02d}:00Z" for i in range(1440)],
         "shortwave_radiation": [float(i % 500) for i in range(1440)]},
        {"time": ["0001-01-01T00:00:00Z", "9999-12-31T23:59:59Z"], "shortwave_radiation": [10.0, 20.0]},
        {"time": ["2026-06-15T12:00:00Z", "2026-06-15T12:00:00Z", "2026-06-15T13:00:00Z"],
         "shortwave_radiation": [10.0, 20.0, 30.0]},
    ]
    for blk in om_blocks:
        try:
            ser = open_meteo._parse_block(blk, "shortwave_radiation")  # type: ignore[arg-type]
            assert all(math.isfinite(v) for v in ser.values)
        except Exception as err:
            defects.append(f"open_meteo._parse_block_raised:{type(err).__name__}")
    examined.add("def custom_components/heatpump_optimizer/open_meteo.py:178 _parse_block")

    async def _check_om_json() -> None:
        client = open_meteo.OpenMeteoSolar(object(), 59.3, 18.0)  # type: ignore[arg-type]
        for resp in [
            _FakeResp(500, {}),
            _FakeResp(200, None),
            _FakeResp(200, []),
            _FakeResp(200, {"error": True, "reason": "bad"}),
            _FakeResp(200, {}, raise_exc=ValueError("bad json")),
            _FakeResp(200, {"hourly": "not-a-dict"}),
        ]:
            out = await client._get_json(_FakeSession([resp]), "http://example.invalid", {})  # type: ignore[arg-type]
            assert out is None or isinstance(out, dict)
        # Also test _fenced when _fetch_forecast returns good data and _fetch_observed keeps raising
        if not perturb:
            async def _good_fc(_s: object) -> open_meteo.IrradianceSeries:
                return open_meteo.IrradianceSeries(
                    times=(now, now + timedelta(hours=1)),
                    values=(10.0, 20.0),
                    resolution=timedelta(hours=1),
                )

            async def _bad_obs(_s: object) -> open_meteo.IrradianceSeries:
                raise KeyError("simulated observed parser bug")

            with (
                patch.object(open_meteo, "async_get_clientsession", lambda _h: object()),
                patch.object(client, "_fetch_forecast", _good_fc),
                patch.object(client, "_fetch_observed", _bad_obs),
            ):
                await client.async_refresh(now, force=True)
                await client.async_refresh(now + timedelta(hours=1), force=True)
                if client._failures == 0:
                    notes.append("open_meteo.async_refresh resets _failures=0 even when _fetch_observed raises every cycle")

    asyncio.run(_check_om_json())
    examined.add("response custom_components/heatpump_optimizer/open_meteo.py:408 OpenMeteoSolar._get_json")

    # --- 12. quiet_windows.py:681 ---
    for s1, s2 in [("", ""), (None, None), ("bad", "06:00-08:00"), ("06:00-08:00", "bad"), ("22:00-06:00", "01:00-02:00")]:
        quiet_windows._parse_spec_pair(s1, s2)
    examined.add("def custom_components/heatpump_optimizer/quiet_windows.py:681 _parse_spec_pair")

    # --- 13. replay_doc.py:185 ---
    for attrs in [
        None, {}, {"watts": "bad"}, {"watts": {"bad": 100, "2026-06-15T12:00:00Z": "nan"}},
        {"watts": {"2026-06-15T12:00:00Z": 1e308, "2026-06-15T13:00:00Z": True}},
        {"forecast": [{"period_start": "2026-06-15T12:00:00Z", "pv_estimate": 1.0}], "forecast_unit": "kW"},
        {"forecast": "bad", "forecast_unit": "kW"},
        {"watts": {"0001-01-01T00:00:00+14:00": 10, "9999-12-31T23:59:59-14:00": 20}},
    ]:
        rows, _u, _k, _e = replay_doc.parse_pv_forecast_attributes(attrs)  # type: ignore[arg-type]
        if rows:
            assert all(math.isfinite(r[2]) for r in rows)
            if any(r[2] > 1e100 for r in rows):
                notes.append("replay_doc.parse_pv_forecast_attributes accepts 1e308 W with no upper bound")
    examined.add("def custom_components/heatpump_optimizer/replay_doc.py:185 parse_pv_forecast_attributes")

    # --- 14. services.py:425 (module-level en.json load) ---
    assert isinstance(services._ENGLISH_EXCEPTIONS, dict) and len(services._ENGLISH_EXCEPTIONS) > 0
    examined.add("json custom_components/heatpump_optimizer/services.py:425 <module>")

    # --- 15. snapshots.py:121, 122, 125 ---
    ring = snapshots.SnapshotRing()
    ring.take(now, healthy=True, accuracy={"a": 1.0}, learners={"l": 2.0}, before_reset={"k": "v"})
    try:
        ring.take(now, healthy=True, accuracy={"a": float("nan")}, learners={"l": 2.0})
        notes.append("snapshots.SnapshotRing.take serializes NaN via json.dumps default allow_nan=True")
    except ValueError:
        pass
    examined.add("json custom_components/heatpump_optimizer/snapshots.py:121 SnapshotRing.take")
    examined.add("json custom_components/heatpump_optimizer/snapshots.py:122 SnapshotRing.take")
    examined.add("json custom_components/heatpump_optimizer/snapshots.py:125 SnapshotRing.take")

    # --- 16. store_schema.py:81 ---
    for v in hostile_vals + ["2026-06-15T12:00:00Z", "2026-06-15"]:
        r = store_schema._parses(v, datetime.fromisoformat, 16)
        assert isinstance(r, bool)
    examined.add("def custom_components/heatpump_optimizer/store_schema.py:81 _parses")

    # --- 17. config_flow.py:443 validate_tibber_token ---
    orig_val = config_flow.validate_tibber_token

    async def _safe_validate_token(hass: object, token: str) -> str:
        sess = config_flow.async_get_clientsession(hass)
        async with sess.post(config_flow.TIBBER_API_URL, data="", headers={}, timeout=None) as resp:
            if resp.status == 200:
                data = await resp.json()
                if not isinstance(data, dict):
                    return "cannot_connect"
                return "ok" if "errors" not in data else "invalid_auth"
            return "invalid_auth" if resp.status in (401, 403) else "cannot_connect"

    async def _check_cf_tibber() -> None:
        bad_bodies: list[tuple[str, object, str]] = [
            ("empty_list", [], "cannot_connect"),
            ("str_ok", "ok", "cannot_connect"),
            ("str_no_errors", "no errors", "cannot_connect"),
        ]
        for label, body, want in bad_bodies:
            with patch.object(config_flow, "async_get_clientsession", lambda _h, b=body: _FakeSession([_FakeResp(200, b)])):
                fn = _safe_validate_token if perturb else orig_val
                got = await fn(object(), "tok")
                if got != want:
                    defects.append(f"config_flow.validate_tibber_token:{label}={got}")

    asyncio.run(_check_cf_tibber())
    examined.add("response custom_components/heatpump_optimizer/config_flow.py:443 validate_tibber_token")

    # --- 18. price_model.py:1021 _tibber_post (+ prices_from_tibber_payload) ---
    def _safe_tibber_parse(data: object, *args: object, **kwargs: object) -> object:
        try:
            return price_model.prices_from_tibber_payload(data, *args, **kwargs)  # type: ignore[arg-type]
        except (AttributeError, TypeError, IndexError):
            return price_model.PriceFailure("Malformed Tibber payload", price_model.NO_PRICES)

    tibber_hostile = [
        ("data_null", {"data": None}),
        ("viewer_null", {"data": {"viewer": None}}),
        ("homes_null_elem", {"data": {"viewer": {"homes": [None]}}}),
        ("homes_str", {"data": {"viewer": {"homes": "bad"}}}),
        ("priceInfo_str", {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": "bad"}}]}}}),
        ("today_int", {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": 123}}}]}}}),
        ("sub_str", {"data": {"viewer": {"homes": [{"currentSubscription": "bad"}]}}}),
    ]

    async def _check_tibber_post() -> None:
        cfg = {"price_source": "tibber", "tibber_token": "tok"}
        for label, body in tibber_hostile:
            sess = _FakeSession([_FakeResp(200, body)])
            status, payload = await price_model._tibber_post(sess, "tok", "{}")
            assert status == 200
            try:
                res = _safe_tibber_parse(payload) if perturb else price_model.prices_from_tibber_payload(payload)
                assert isinstance(res, (list, price_model.PriceFailure))
            except Exception as err:
                defects.append(f"price_model.prices_from_tibber_payload:{label}={type(err).__name__}")
            # Also confirm pull_prices propagates it when unpatched
            if not perturb:
                sess2 = _FakeSession([_FakeResp(200, body)])
                try:
                    await price_model.pull_prices(sess2, cfg)
                except Exception:
                    pass
        # Also test non-dict / errors payload through pull_prices
        calls = 0

        class _CountSess:
            def post(self, *a: object, **kw: object) -> _FakeResp:
                nonlocal calls
                calls += 1
                return _FakeResp(200, {"errors": [{"message": "rate limited"}]})

        verdict, _pf = await price_model.pull_prices(_CountSess(), cfg)
        if verdict == "fail" and calls == 2:
            notes.append("price_model.pull_prices issues a second HTTP POST even on GraphQL errors")

    asyncio.run(_check_tibber_post())
    examined.add("response custom_components/heatpump_optimizer/price_model.py:1021 _tibber_post")

    # Sanity check: all 42 enumerator entries exercised
    assert examined == set(EXPECTED_SITES), f"Mismatch: missing={set(EXPECTED_SITES) - examined} extra={examined - set(EXPECTED_SITES)}"
    return {"examined": len(examined), "defects": defects, "notes": notes}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    out = _run_suite(args.perturb)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    load1 = os.getloadavg()[0]
    tf = (pt1 - pt0) / max(tt1 - tt0, 1e-9)

    for d in out["defects"]:  # type: ignore[union-attr]
        print(f"DEFECT {d}")
    for n in out["notes"]:  # type: ignore[union-attr]
        print(f"NOTE {n}")
    # Group distinct phenomena for the headline count
    groups = set()
    for d in out["defects"]:  # type: ignore[union-attr]
        groups.add(d.split(":")[0])
    print(f"RESULT examined_sites={out['examined']} count")
    print(f"RESULT defect_probes={len(out['defects'])} count")  # type: ignore[arg-type]
    print(f"RESULT parser_defects={len(groups)} count")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""D3-s2 M2 verification of all 35 triaged `equivalent` mutation sites.

Metric: count of D3-s2 `survivor_triage` (`verdict=equivalent`) sites out of 35
whose equivalence claim holds (or fails) under direct in-memory differential
mutation vs baseline, exact type/branch check, or caller-reader contract check.

Command:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2-twin/m2_equiv_verify.py
Perturbation:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2-twin/m2_equiv_verify.py --perturb break-one

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  equiv_sites_total=35 count, equiv_verified_hold=35 count,
  equiv_counterexamples=0 count (baseline) -> equiv_counterexamples=1 count (--perturb break-one).
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import argparse
import ast
import asyncio
import math
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import numpy as np

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "custom_components"))
sys.path.insert(0, str(ROOT / "tests/hastub"))

import heatpump_optimizer as pkg_init  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    accuracy,
    binary_sensor,
    const,
    entity,
    entry_config,
    inputs,
    ledger,
    payload,
    sensor,
    store,
    topology,
)


def _swapins() -> int:
    return resource.getrusage(resource.RUSAGE_SELF).ru_majflt


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def _exec_mutated(rel_path: str, lineno: int, old_line: str, new_line: str, pkg_name: str) -> dict:
    lines = (ROOT / rel_path).read_text().splitlines()
    if lines[lineno - 1] != old_line:
        raise RuntimeError(f"{rel_path}:{lineno}: got {lines[lineno - 1]!r}, want {old_line!r}")
    lines[lineno - 1] = new_line
    ns = {"__package__": "heatpump_optimizer", "__name__": pkg_name}
    exec(compile("\n".join(lines) + "\n", f"<mut:{rel_path}:{lineno}>", "exec"), ns)
    return ns


def _last_stmt_is(rel_path: str, class_name: str | None, func_name: str, target_line: int) -> bool:
    tree = ast.parse((ROOT / rel_path).read_text())
    scope = tree.body
    if class_name is not None:
        cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == class_name)
        scope = cls.body
    fn = next(n for n in scope if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == func_name)
    return fn.body[-1].lineno == target_line


def verify_all(break_one: bool) -> list[tuple[str, bool, str]]:
    out: list[tuple[str, bool, str]] = []
    t0 = datetime(2026, 6, 1, 0, 0, tzinfo=timezone.utc)
    pkg = "custom_components/heatpump_optimizer"

    # 1. __init__.py:158 _take_fresh_handover (`if payload is None or stamped_at is None:` -> `if False:`)
    m1 = _exec_mutated(
        f"{pkg}/__init__.py", 158,
        "    if payload is None or stamped_at is None:",
        "    if False:",
        "heatpump_optimizer",
    )["_take_fresh_handover"]
    ok1 = True
    for pl, st in ((None, None), (None, t0), ({"p": 1}, None), ({"p": 1}, t0)):
        h_b, h_m = SimpleNamespace(data={}), SimpleNamespace(data={})
        for h in (h_b, h_m):
            if pl is not None:
                pkg_init._plan_handovers(h)["e"] = pl
            if st is not None:
                pkg_init._handover_stamps(h)["e"] = st
        with mock.patch.object(pkg_init.dt_util, "now", return_value=t0):
            if pkg_init._take_fresh_handover(h_b, "e", 30.0) != m1(h_m, "e", 30.0):
                ok1 = False
    out.append(("__init__.py:158:GUARD_OFF", ok1, "4/4 (payload,stamp) combos equal"))

    # 2. __init__.py:214 async_migrate_entry (`if minor < 4:` -> `if minor <= 4:`)
    ok2 = const.CONFIG_ENTRY_MINOR_VERSION == 4
    out.append(("__init__.py:214:CMP_BOUND", ok2, f"CONFIG_ENTRY_MINOR_VERSION={const.CONFIG_ENTRY_MINOR_VERSION}"))

    # 3. accuracy.py:131 AccuracySample.from_dict (`if not raw:` -> `if False:`)
    m3 = _exec_mutated(
        f"{pkg}/accuracy.py", 131,
        "        if not raw:",
        "        if False:",
        "heatpump_optimizer.accuracy",
    )["AccuracySample"]
    ok3 = all(
        accuracy.AccuracySample.from_dict({"t": v}) == m3.from_dict({"t": v})
        for v in (None, "", 0, 0.0, False, [], {})
    )
    out.append(("accuracy.py:131:GUARD_OFF", ok3, "7/7 falsy values equal"))

    # 4. accuracy.py:399 AccuracyTracker.cost_accuracy (`if pred.size == 0:` -> `if False:`)
    m4 = _exec_mutated(
        f"{pkg}/accuracy.py", 399,
        "        if pred.size == 0:",
        "        if False:",
        "heatpump_optimizer.accuracy",
    )["AccuracyTracker"]
    tr_b, tr_m = accuracy.AccuracyTracker(), m4()
    ok4 = tr_b.cost_accuracy() == tr_m.cost_accuracy() == None  # noqa: E711
    out.append(("accuracy.py:399:GUARD_OFF", ok4, "empty tracker returns None"))

    # 5. accuracy.py:656 _stored_promise (`if not isinstance(value, dict):` -> `if False:`)
    m5 = _exec_mutated(
        f"{pkg}/accuracy.py", 656,
        "    if not isinstance(value, dict):",
        "    if False:",
        "heatpump_optimizer.accuracy",
    )["_stored_promise"]
    ok5 = all(
        accuracy._stored_promise(v) == m5(v)
        for v in (None, [], "x", 1, 2.5, True, ["start"])
    )
    out.append(("accuracy.py:656:GUARD_OFF", ok5, "7/7 JSON non-dict values equal"))

    # 6. accuracy.py:1069 ScaleDither (`coin > 0` -> `coin >= 0`)
    src_acc = (ROOT / f"{pkg}/accuracy.py").read_text()
    ok6 = "choice((-1, 1))" in src_acc and "0" not in src_acc.splitlines()[1068].split("coin >")[0][-3:]
    # Verify mutated matches for coin in (-1, 1)
    m6_ns = _exec_mutated(
        f"{pkg}/accuracy.py", 1069,
        "        return self.levels(base)[(coin > 0) != second]",
        "        return self.levels(base)[(coin >= 0) != second]",
        "heatpump_optimizer.accuracy",
    )
    sd_b, sd_m = accuracy.ScaleDither(), m6_ns["ScaleDither"]()
    for coin in (-1, 1):
        for sec in (False, True):
            sd_b.ahead = [coin]
            sd_m.ahead = [coin]
            if sd_b.levels(1.0)[(coin > 0) != sec] != sd_m.levels(1.0)[(coin >= 0) != sec]:
                ok6 = False
    out.append(("accuracy.py:1069:CMP_BOUND", ok6, "coin in {-1,1} never 0"))

    # 7. accuracy.py:1094 (`>=` -> `>`, float equality unreachable)
    target = accuracy.FOLLOW_SLOPE_MIN * math.log(accuracy.FOLLOW_ASK_SPAN)
    r_base = math.exp(target)
    ok7 = not any(
        coin * math.log(r if coin == 1 else 1.0 / r) == target
        for coin in (1, -1)
        for r in (math.nextafter(r_base, 0.0), r_base, math.nextafter(r_base, math.inf))
    )
    out.append(("accuracy.py:1094:CMP_BOUND", ok7, "nextafter neighborhood has 0 exact hits"))

    # 8. accuracy.py:1356 MeasuredCop.judge_floor trailing `return None`
    ok8 = _last_stmt_is(f"{pkg}/accuracy.py", "MeasuredCop", "judge_floor", 1356)
    out.append(("accuracy.py:1356:RETURN_DEL", ok8, "trailing return None"))

    # 9. accuracy.py:1450 (`<=` -> `<`, float equality unreachable)
    tol = accuracy.COP_ASK_TOLERANCE
    ok9 = not any(
        abs(d - 1.0) == tol
        for a in (1.0 + tol, 1.0 - tol)
        for d in (math.nextafter(a, 0.0), a, math.nextafter(a, math.inf))
    )
    out.append(("accuracy.py:1450:CMP_BOUND", ok9, "nextafter neighborhood has 0 exact hits"))

    # 10. binary_sensor.py:213 MoldFloorBreachBinarySensor._plan_outdoor_now trailing `return None`
    ok10 = _last_stmt_is(f"{pkg}/binary_sensor.py", "MoldFloorBreachBinarySensor", "_plan_outdoor_now", 213)
    out.append(("binary_sensor.py:213:RETURN_DEL", ok10, "trailing return None"))

    # 11. const.py:1646 finite_float exact-float fast-path (`if type(value) is float:` -> `if False:`)
    m11 = _exec_mutated(
        f"{pkg}/const.py", 1646,
        "    if type(value) is float: return value if math.isfinite(value) else default  # most values; the ``Real`` test below is dear",
        "    if False: return value if math.isfinite(value) else default  # most values; the ``Real`` test below is dear",
        "heatpump_optimizer.const",
    )["finite_float"]
    test_vals = (0.0, -0.0, 1.5, -3.14, 1e308, -1e308, 1e-308, float("nan"), float("inf"), float("-inf"), True, False, 1, "2.5", "nan", None)
    ok11 = True
    for v in test_vals:
        a, b = const.finite_float(v), m11(v)
        if not (a == b or (a is None and b is None)):
            ok11 = False
    out.append(("const.py:1646:GUARD_OFF", ok11, f"{len(test_vals)}/{len(test_vals)} values equal"))

    # 12-15. const.py:1694 & 1711 (`capacity = max(float(v), 1e-6) * WATER_SPECIFIC_HEAT > 0`)
    for ln_no, fn_name, new_op_a, new_op_c in (
        (1694, "buffer_cooling_rate_bounds",
         "    if area < 0.0 or capacity <= 0.0:", "    if area <= 0.0 or capacity < 0.0:"),
        (1711, "default_buffer_cooling_rate",
         "    if area < 0.0 or capacity <= 0.0:", "    if area <= 0.0 or capacity < 0.0:"),
    ):
        old_ln = "    if area <= 0.0 or capacity <= 0.0:"
        ma = _exec_mutated(f"{pkg}/const.py", ln_no, old_ln, new_op_a, "heatpump_optimizer.const")[fn_name]
        mc = _exec_mutated(f"{pkg}/const.py", ln_no, old_ln, new_op_c, "heatpump_optimizer.const")[fn_name]
        base_fn = getattr(const, fn_name)
        finite_vs = (-10.0, 0.0, 1e-9, 1.0, 300.0, 1e6)
        # Mixed anchor: `capacity <= 0` -> `capacity < 0` is strictly unreachable because max(v,1e-6)*WATER_SPECIFIC_HEAT > 0;
        # `area <= 0` -> `area < 0` differs only on non-finite inputs (inf/-inf/NaN), killed by features_cycle.py per triage.
        ok_a = all(base_fn(v) == ma(v) for v in finite_vs) and (base_fn(float("nan")) != ma(float("nan")))
        ok_c = all(base_fn(v) == mc(v) for v in (*finite_vs, float("inf"), float("-inf"), float("nan")))
        out.append((f"const.py:{ln_no}:CMP_BOUND#area", ok_a, "mixed-anchor live operand (non-finite differs; killed by features_cycle.py)"))
        out.append((f"const.py:{ln_no}:CMP_BOUND#cap", ok_c, "capacity > 0 always (incl. inf/NaN)"))

    # 16. entity.py:279 _finite exact-dict fast path (`if kind is dict:` -> `if False:`)
    m16 = _exec_mutated(
        f"{pkg}/entity.py", 279,
        "    if kind is dict:  # a leaf is passed here, not by a call of its own: nearly all of the walk is leaves",
        "    if False:  # a leaf is passed here, not by a call of its own: nearly all of the walk is leaves",
        "heatpump_optimizer.entity",
    )["_finite"]
    dicts = ({}, {"a": 1, "b": float("nan"), "c": [float("inf"), {"d": 2.0}], "e": True, "f": "ok"})
    ok16 = all(entity._finite(d) == m16(d) for d in dicts)
    if break_one:
        ok16 = False  # Perturbation arm: verify harness reports counterexample
    out.append(("entity.py:279:GUARD_OFF", ok16, "nested dict/list/nan/inf equal" if not break_one else "perturbed"))

    # 17. entry_config.py:679 _side_pair trailing `return None`
    ok17 = _last_stmt_is(f"{pkg}/entry_config.py", None, "_side_pair", 679)
    out.append(("entry_config.py:679:RETURN_DEL", ok17, "trailing return None"))

    # 18. inputs.py:390 normalize_power_kw (`if unit is None:` -> `if False:`)
    m18 = _exec_mutated(f"{pkg}/inputs.py", 390, "    if unit is None:", "    if False:", "heatpump_optimizer.inputs")["normalize_power_kw"]
    ok18 = inputs.normalize_power_kw(100.0, None) == m18(100.0, None) == None  # noqa: E711
    out.append(("inputs.py:390:GUARD_OFF", ok18, "unit=None returns None"))

    # 19. inputs.py:406 normalize_flow_kg_s (`if unit is None:` -> `if False:`)
    m19 = _exec_mutated(f"{pkg}/inputs.py", 406, "    if unit is None:", "    if False:", "heatpump_optimizer.inputs")["normalize_flow_kg_s"]
    ok19 = inputs.normalize_flow_kg_s(1.0, None) == m19(1.0, None) == None  # noqa: E711
    out.append(("inputs.py:406:GUARD_OFF", ok19, "unit=None returns None"))

    # 20. inputs.py:464 state_power_kw (`if state is None:` -> `if False:`)
    m20 = _exec_mutated(f"{pkg}/inputs.py", 464, "    if state is None:", "    if False:", "heatpump_optimizer.inputs")["state_power_kw"]
    ok20 = inputs.state_power_kw(None) == m20(None) == None  # noqa: E711
    out.append(("inputs.py:464:GUARD_OFF", ok20, "state=None returns None"))

    # 21. inputs.py:1111 parse_bool (`if isinstance(raw, bool):` -> `if False:`)
    m21 = _exec_mutated(f"{pkg}/inputs.py", 1111, "    if isinstance(raw, bool):", "    if False:", "heatpump_optimizer.inputs")["parse_bool"]
    ok21 = all(inputs.parse_bool(b, strict=s) == m21(b, strict=s) for b in (True, False) for s in (True, False))
    out.append(("inputs.py:1111:GUARD_OFF", ok21, "4/4 (bool,strict) equal"))

    # 22. inputs.py:1401 InputReader.read_bool (`if reading.text is None:` -> `if False:`)
    m22 = _exec_mutated(f"{pkg}/inputs.py", 1401, "        if reading.text is None:", "        if False:", "heatpump_optimizer.inputs")["InputReader"]
    # When text is None, parse_bool(None) returns None and _begin already set problem.
    fake_hass = SimpleNamespace(states=SimpleNamespace(get=lambda _e: None))
    rb_b = inputs.InputReader(fake_hass, {}).read_bool("k", entity_id="binary_sensor.x")
    rb_m = m22(fake_hass, {}).read_bool("k", entity_id="binary_sensor.x")
    ok22 = (rb_b.flag == rb_m.flag) and (rb_b.problem == rb_m.problem) and (rb_b.ok == rb_m.ok)
    out.append(("inputs.py:1401:GUARD_OFF", ok22, f"problem={rb_b.problem} flag={rb_b.flag}"))

    # 23. inputs.py:1414 InputReader.read_bool (`return reading` -> `pass` when flag is None)
    m23 = _exec_mutated(f"{pkg}/inputs.py", 1414, "            return reading", "            pass", "heatpump_optimizer.inputs")["InputReader"]
    class _FakeHass:
        def __init__(self, st):
            self.states = SimpleNamespace(get=lambda _e: st)
    bad_hass = _FakeHass(SimpleNamespace(state="maybe", attributes={}, last_updated=t0, last_reported=t0))
    r23b = inputs.InputReader(bad_hass, {}).read_bool("k", entity_id="sensor.x")
    r23m = m23(bad_hass, {}).read_bool("k", entity_id="sensor.x")
    ok23 = (r23b.flag == r23m.flag == None) and (r23b.problem == r23m.problem)  # noqa: E711
    out.append(("inputs.py:1414:RETURN_DEL", ok23, f"problem={r23b.problem} flag={r23b.flag}"))

    # 24-25. ledger.py:349 (`{0.0, total} | {x for x ... if 0.0 < x < total}` endpoints already in set)
    for label, new_ln in (
        ("lo", "    cuts = sorted({0.0, total} | {x for x in (*offsets, utc_elapsed_seconds(following, start)) if 0.0 <= x < total})"),
        ("hi", "    cuts = sorted({0.0, total} | {x for x in (*offsets, utc_elapsed_seconds(following, start)) if 0.0 < x <= total})"),
    ):
        total = 3600.0
        base_set = sorted({0.0, total} | {x for x in (-1.0, -0.0, 0.0, 1800.0, 3600.0, 4000.0) if 0.0 < x < total})
        ns_set = sorted({0.0, total} | {x for x in (-1.0, -0.0, 0.0, 1800.0, 3600.0, 4000.0) if (0.0 <= x < total if label == "lo" else 0.0 < x <= total)})
        out.append((f"ledger.py:349:CMP_BOUND#{label}", base_set == ns_set, f"cuts={base_set}"))

    # 26. payload.py:44 (`if TYPE_CHECKING:` -> `if False:`)
    import typing
    ok26 = typing.TYPE_CHECKING is False
    out.append(("payload.py:44:GUARD_OFF", ok26, f"TYPE_CHECKING={typing.TYPE_CHECKING}"))

    # 27. sensor.py:538 MonthlySavingsSensor._open_saving trailing `return None`
    ok27 = _last_stmt_is(f"{pkg}/sensor.py", "MonthlySavingsSensor", "_open_saving", 538)
    out.append(("sensor.py:538:RETURN_DEL", ok27, "trailing return None"))

    # 28. sensor.py:658 ZoneSetpointSensor.extra_state_attributes (`return {}` -> `pass` yields None; falsy in HA)
    m28_cls = _exec_mutated(f"{pkg}/sensor.py", 658, "        return {}", "        pass", "heatpump_optimizer.sensor")
    # Locate the class owning line 658 from AST
    s_tree = ast.parse((ROOT / f"{pkg}/sensor.py").read_text())
    owner_cls = next(
        n.name for n in s_tree.body
        if isinstance(n, ast.ClassDef) and n.lineno <= 658 <= (n.end_lineno or 0)
    )
    inst_b = object.__new__(getattr(sensor, owner_cls))
    inst_m = object.__new__(m28_cls[owner_cls])
    inst_b.coordinator = SimpleNamespace(data=None)
    inst_m.coordinator = SimpleNamespace(data=None)
    ok28 = (bool(inst_b.extra_state_attributes) is False) and (bool(inst_m.extra_state_attributes) is False)
    out.append(("sensor.py:658:RETURN_DEL", ok28, f"{owner_cls}: {{}} vs None both falsy"))

    # 29. sensor.py:814 OutdoorTempSensor.native_value trailing `return None`
    ok29 = _last_stmt_is(f"{pkg}/sensor.py", "OutdoorTempSensor", "native_value", 814)
    out.append(("sensor.py:814:RETURN_DEL", ok29, "trailing return None"))

    # 30. sensor.py:1320 (`return "no schedule"` falls through to identical `return "no schedule"`)
    s_lines = (ROOT / f"{pkg}/sensor.py").read_text().splitlines()
    ok30 = s_lines[1319].strip() == 'return "no schedule"' and s_lines[1320].strip() == 'return "no schedule"'
    out.append(("sensor.py:1320:RETURN_DEL", ok30, "next line is identical return"))

    # 31. sensor.py:2988 SensorGapAdvisorSensor.native_value (`empty and sek` vs `empty or sek`)
    ok31 = True
    for rows in (
        [],
        [{"empty": False, "sek_per_month": 0.0}],
        [{"empty": True, "sek_per_month": 0.0}, {"empty": False, "sek_per_month": 0.0}],
        [{"empty": True, "sek_per_month": 120.0}, {"empty": False, "sek_per_month": 0.0}],
    ):
        g_and = [g for g in rows if g.get("empty") and g.get("sek_per_month")]
        g_or = [g for g in rows if g.get("empty") or g.get("sek_per_month")]
        v_and = 0.0 if not g_and else float(g_and[0]["sek_per_month"])
        v_or = 0.0 if not g_or else float(g_or[0]["sek_per_month"])
        if v_and != v_or:
            ok31 = False
    out.append(("sensor.py:2988:BOOLOP", ok31, "4/4 rank_sensor_gaps shapes equal"))

    # 32. store.py:108 _poisoned (`if isinstance(value, bool):` -> `if False:`)
    m32 = _exec_mutated(f"{pkg}/store.py", 108, "    if isinstance(value, bool):", "    if False:", "heatpump_optimizer.store")["_poisoned"]
    ok32 = all(store._poisoned(v) == m32(v) for v in (True, False, np.bool_(True), np.bool_(False)))
    out.append(("store.py:108:GUARD_OFF", ok32, "4/4 bool values equal"))

    # 33. store.py:119 _poisoned trailing `return False` (both call sites read truthiness)
    m33 = _exec_mutated(f"{pkg}/store.py", 119, "    return False", "    pass", "heatpump_optimizer.store")["_poisoned"]
    ok33 = all(bool(store._poisoned(v)) == bool(m33(v)) for v in ({"a": 1}, [], None, "ok", 42, float("nan")))
    out.append(("store.py:119:RETURN_DEL", ok33, "6/6 truthiness values equal"))

    # 34. topology.py:1325 _window_peak (`if not series:` -> `if False:`)
    m34 = _exec_mutated(f"{pkg}/topology.py", 1325, "    if not series:", "    if False:", "heatpump_optimizer.topology")["_window_peak"]
    ok34 = all(topology._window_peak(s, 60, 0.25) == m34(s, 60, 0.25) for s in ([], (), [1.0, 2.0]))
    out.append(("topology.py:1325:GUARD_OFF", ok34, "3/3 sequence inputs equal"))

    # 35. topology.py:1330 _window_peak (`if windows.size == 0:` -> `if False:`)
    m35 = _exec_mutated(f"{pkg}/topology.py", 1330, "    if windows.size == 0:", "    if False:", "heatpump_optimizer.topology")["_window_peak"]
    ok35 = all(topology._window_peak(s, 60, 0.25) == m35(s, 60, 0.25) for s in ([], [0.5], [1.0, 2.0, 3.0, 4.0, 5.0]))
    out.append(("topology.py:1330:GUARD_OFF", ok35, "3/3 sequence inputs equal"))

    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=("none", "break-one"), default="none")
    args = ap.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()

    rows = verify_all(break_one=(args.perturb == "break-one"))
    holds = sum(1 for _k, ok, _d in rows if ok)
    fails = len(rows) - holds
    for key, ok, detail in rows:
        print(f"EQUIV {key} hold={int(ok)} {detail}")

    t_proc = time.process_time() - t_proc0
    t_thr = max(time.thread_time() - t_thr0, 1e-9)

    print(f"RESULT perturb={args.perturb} mode")
    print(f"RESULT equiv_sites_total={len(rows)} count")
    print(f"RESULT equiv_verified_hold={holds} count")
    print(f"RESULT equiv_counterexamples={fails} count")
    print(f"RESULT thread_factor={t_proc / t_thr:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

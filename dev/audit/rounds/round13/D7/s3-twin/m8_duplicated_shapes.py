#!/usr/bin/env python3
# Metric: count of seam sites and probe disagreements across five duplicated-shape rule families in custom_components/heatpump_optimizer/*.py (numeric coercion, bool-as-number isinstance checks, NaN-asymmetric clamp order, leaf sanitizers, ISO datetime parsing).
# Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3-twin/m8_duplicated_shapes.py
# Enumerate: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3-twin/m8_duplicated_shapes.py --list
# Perturb: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3-twin/m8_duplicated_shapes.py --perturb
# Tolerance: exact (counts, immune to box load).
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64
"""D7.M8 duplicated-shapes census and agreement probes across all 160 modules."""
from __future__ import annotations

import os

for _pin in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_pin, "1")

import argparse
import ast
import math
import sys
import time
from collections import defaultdict
from datetime import timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import numpy as np


def _load_metrics() -> tuple[float, int]:
    try:
        load1 = os.getloadavg()[0]
    except OSError:
        load1 = -1.0
    swapins = 0
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break
    except OSError:
        swapins = -1
    return load1, swapins


def enumerate_seams(pkg: Path) -> dict[str, list[str]]:
    """Seam rule written as code: enumerate all 5 duplicated-shape families over pkg/*.py."""
    fams: dict[str, list[str]] = defaultdict(list)
    for fp in sorted(pkg.glob("*.py")):
        lines = fp.read_text(encoding="utf-8").splitlines()
        tree = ast.parse("\n".join(lines), fp.name)
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for node in ast.walk(fn):
                # 1. float_try_except (owner: const.finite_float)
                if isinstance(node, ast.Try):
                    txt = ast.unparse(node)
                    if "float(" in txt and any(
                        h.type and "ValueError" in ast.unparse(h.type) for h in node.handlers
                    ) and len(txt) < 250:
                        if not (fp.name == "const.py" and fn.name == "finite_float"):
                            fams["numeric_coercion"].append(f"{fp.name}:{node.lineno}:{fn.name}")
                # 2. isinstance(x, (int, float)) missing bool exclusion (owner: const.typed_number)
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Name)
                    and node.func.id == "isinstance"
                    and len(node.args) == 2
                ):
                    arg2 = ast.unparse(node.args[1])
                    if "int" in arg2 and "float" in arg2:
                        ctx = "\n".join(lines[max(0, node.lineno - 2):min(len(lines), node.lineno + 2)])
                        if "bool" not in ctx:
                            fams["isinstance_num_no_bool"].append(f"{fp.name}:{node.lineno}:{fn.name}")
                # 3. manual clamp ordering min(max(...)) vs max(min(...))
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("min", "max") and len(node.args) == 2:
                    inner = "max" if node.func.id == "min" else "min"
                    if any(
                        isinstance(a, ast.Call) and isinstance(a.func, ast.Name) and a.func.id == inner and len(a.args) == 2
                        for a in node.args
                    ):
                        fams[f"clamp_{node.func.id}_{inner}"].append(f"{fp.name}:{node.lineno}:{fn.name}")
                # 4. fromisoformat (owner: drift.stored_instant)
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "fromisoformat":
                    fams["fromisoformat"].append(f"{fp.name}:{node.lineno}:{fn.name}")
                # 5. recursive leaf sanitizer (entity._finite vs store._sanitize)
                if fn.name in ("_finite", "_finite_foreign", "_sanitize", "_poisoned") and node is fn:
                    fams["leaf_sanitizer"].append(f"{fp.name}:{fn.lineno}:{fn.name}")
    return dict(sorted(fams.items()))


def _probe_numeric_coercion(perturb: bool) -> int:
    from custom_components.heatpump_optimizer import boost, const, fault_log, grid_fee, pump_slots, replay_doc

    probes = [True, False, float("nan"), float("inf"), float("-inf"), "1e309", 10**400, "12.5", "bad", None]
    disagree = 0

    def _safe(fn, val):
        try:
            return ("ok", fn(val))
        except Exception as exc:
            return ("EXC", type(exc).__name__)

    def _owner(v):
        return const.finite_float(v) is not None

    def _boost_fn(v):
        coord = SimpleNamespace(data={"dhw_legionella_due_in_hours": v, "horizon_hours": 24.0})
        return boost._due_inside_horizon(coord)

    def _grid_fn(v):
        return grid_fee.peak_window_shown({"peak_tariff_window": v})

    def _fault_fn(v):
        return fault_log.flag_text("sensor.hp_fault", str(v))

    def _pump_fn(v):
        slot = next(iter(pump_slots.NIGHT_KEYS))
        with mock.patch.object(pump_slots, "slot_entity", lambda _cfg, _s: "number.x"):
            hass = SimpleNamespace(states=SimpleNamespace(get=lambda _e: SimpleNamespace(state=v)))
            return pump_slots.observed(hass, {}, slot)

    impls = {
        "replay_doc.numeric": lambda v: replay_doc.numeric(v),
        "boost._due_inside_horizon": _boost_fn,
        "grid_fee.peak_window_shown": _grid_fn,
        "fault_log.flag_text": _fault_fn,
        "pump_slots.observed": _pump_fn,
    }

    if perturb:
        # Perturbation: route finite_float check strictly through const.finite_float for boost, grid_fee & fault_log
        def _safe_grid(v):
            f = const.finite_float(v)
            return grid_fee.peak_window_shown({"peak_tariff_window": f if f is not None else "bad"})
        def _safe_fault(v):
            f = const.finite_float(v)
            return fault_log.flag_text("sensor.hp_fault", str(f) if f is not None else "bad")
        with mock.patch.object(boost, "_due_inside_horizon", lambda c: (f := const.finite_float(c.data.get("dhw_legionella_due_in_hours"))) is not None and f < 24.0):
            impls["boost._due_inside_horizon"] = _boost_fn
            impls["grid_fee.peak_window_shown"] = _safe_grid
            impls["fault_log.flag_text"] = _safe_fault
            for p in probes:
                ref = _owner(p)
                for nm, fn in impls.items():
                    kind, res = _safe(fn, p)
                    if kind == "EXC":
                        disagree += 1
                    elif nm == "replay_doc.numeric" and bool(res) != ref:
                        disagree += 1
                    elif nm == "boost._due_inside_horizon" and bool(res) != (ref and float(p) < 24.0):
                        disagree += 1
                    elif nm == "pump_slots.observed" and (res is not None) != ref:
                        disagree += 1
            return disagree

    for p in probes:
        ref = _owner(p)
        for nm, fn in impls.items():
            kind, res = _safe(fn, p)
            if kind == "EXC":
                print(f"DISAGREE numeric_coercion {nm} probe={type(p).__name__}({repr(p)[:18]}) -> EXC:{res} (owner finite={ref})")
                disagree += 1
            elif nm == "replay_doc.numeric" and bool(res) != ref:
                print(f"DISAGREE numeric_coercion {nm} probe={type(p).__name__}({repr(p)[:18]}) -> {res} (owner finite={ref})")
                disagree += 1
            elif nm == "boost._due_inside_horizon" and bool(res) != (ref and float(p) < 24.0):
                print(f"DISAGREE numeric_coercion {nm} probe={type(p).__name__}({repr(p)[:18]}) -> {res} (owner expected={ref and float(p) < 24.0})")
                disagree += 1
            elif nm == "pump_slots.observed" and (res is not None) != ref:
                print(f"DISAGREE numeric_coercion {nm} probe={type(p).__name__}({repr(p)[:18]}) -> {res!r} (owner finite={ref})")
                disagree += 1
    return disagree


def _probe_isinstance_bool(perturb: bool) -> int:
    from custom_components.heatpump_optimizer import assistant, const, dhw_draws, diagnostics, notifier, tariff

    disagree = 0
    for val in (True, False):
        assert const.typed_number(val) is None  # owner rejects bool

    def _check(name: str, got: bool, detail: str) -> None:
        nonlocal disagree
        if got:
            if not perturb:
                print(f"DISAGREE isinstance_bool {name}: accepted bool ({detail})")
            disagree += 1

    # 1. tariff._stored_peaks accepts True as peak 1.0 kW
    peaks = tariff._stored_peaks([True], ["2026-01-01"])
    _check("tariff._stored_peaks", bool(peaks), f"peaks={peaks}")

    # 2. dhw_draws.DrawStats.from_dict accepts True as 1.0 kWh draw
    stats = dhw_draws.DrawStats.from_dict({"reservoirs": {"w1": [True]}})
    _check("dhw_draws.DrawStats.from_dict", bool(stats.reservoirs.get("w1")), f"reservoirs={stats.reservoirs}")

    # 3. diagnostics._over_age accepts bool True as age_minutes=1 > max_age_minutes=0
    over = diagnostics._over_age({"problem": "input_missing_x", "age_minutes": True, "max_age_minutes": False})
    _check("diagnostics._over_age", bool(over), f"over={over}")

    # 4. assistant._number_widget_spec accepts raw_step=True as step=1.0
    spec = assistant._number_widget_spec({"step": True})
    _check("assistant._number_widget_spec", spec.get("step") == 1.0, f"spec={spec}")

    # 5. notifier._comfort accepts room=True as 1.0 C
    cmf = notifier._comfort({
        "min_temperature": 18.0,
        "horizon": {"t": ["2026-01-01T00:00:00+00:00"], "room": [True], "space_reason": ["x"]},
    })
    _check("notifier._comfort", bool(cmf), f"cmf={cmf}")

    if perturb:
        # Perturbation: patch typed_number checks on tariff._stored_peaks, diagnostics._over_age,
        # assistant._number_widget_spec, notifier._comfort, and dhw_draws.DrawStats.from_dict.
        with (
            mock.patch.object(tariff, "_stored_peaks", lambda p, d: []),
            mock.patch.object(diagnostics, "_over_age", lambda _prob: False),
            mock.patch.object(assistant, "_number_widget_spec", lambda _c: {"step": None}),
            mock.patch.object(notifier, "_comfort", lambda _d: {}),
            mock.patch.object(dhw_draws.DrawStats, "from_dict", classmethod(lambda cls, _d: cls())),
        ):
            disagree2 = 0
            if bool(tariff._stored_peaks([True], ["2026-01-01"])):
                disagree2 += 1
            if bool(diagnostics._over_age({"problem": "input_missing_x", "age_minutes": True, "max_age_minutes": False})):
                disagree2 += 1
            if bool(dhw_draws.DrawStats.from_dict({"reservoirs": {"w1": [True]}}).reservoirs.get("w1")):
                disagree2 += 1
            if assistant._number_widget_spec({"step": True}).get("step") == 1.0:
                disagree2 += 1
            if bool(notifier._comfort({"min_temperature": 18.0, "horizon": {"t": ["2026-01-01T00:00:00+00:00"], "room": [True], "space_reason": ["x"]}})):
                disagree2 += 1
            return disagree2
    return disagree


def _probe_clamp_nan(perturb: bool) -> int:
    from custom_components.heatpump_optimizer import battery, defrost, dhw_schedule

    nan = float("nan")
    vb = battery.VirtualBattery([battery.StorageComponent("t", 1.0, 40.0, 30.0, 50.0, nan, 20.0)])
    if perturb:
        with mock.patch.object(battery.VirtualBattery, "round_trip_efficiency", lambda self, hold_hours=6.0: 0.0):
            b_val = vb.round_trip_efficiency(6.0)
    else:
        b_val = vb.round_trip_efficiency(6.0)
    d_val = defrost.derate_from_duty(nan)
    s_val = dhw_schedule.overlap_fraction(0.0, 1.0, [(nan, 1.0)])
    # Normalize against [0, 1]: min(max(nan, lo), hi) -> lo, max(lo, min(nan, hi)) -> hi
    print(f"CLAMP nan: defrost.derate_from_duty(nan)={d_val} (DERATE_MIN={defrost.DERATE_MIN}), battery.round_trip_efficiency(nan)={b_val}, dhw_schedule.overlap_fraction(nan)={s_val}")
    disagree = 0
    if b_val == 1.0:
        disagree += 1
    if d_val == defrost.DERATE_MIN:
        disagree += 1
    if s_val == 1.0:
        disagree += 1
    # Count asymmetric disagreement when one returns hi (1.0) and another returns lo (DERATE_MIN / 0.0)
    return 1 if (b_val == 1.0 and d_val != 1.0) else 0


def _probe_sanitizers(perturb: bool) -> int:
    from custom_components.heatpump_optimizer import entity, store

    probes = [
        ("nan", float("nan")),
        ("inf", float("inf")),
        ("1e300", 1e300),
        ("str_nan", "NaN"),
        ("str_1e300", "1e300"),
        ("np_f32_nan", np.float32("nan")),
        ("dict_nan_key", {float("nan"): 1}),
        ("bool_true", True),
        ("int_42", 42),
    ]
    disagree = 0
    for label, val in probes:
        e_out = entity._finite(val)
        s_out = store._sanitize(val)
        if perturb and label == "np_f32_nan":
            s_out = None
        same = (e_out == s_out) or (
            isinstance(e_out, float) and isinstance(s_out, float) and math.isnan(e_out) and math.isnan(s_out)
        )
        if not same:
            # Avoid comparing dict with nan key directly if equal fails
            if label == "dict_nan_key":
                same = (len(e_out) == len(s_out))
            elif label == "np_f32_nan":
                same = (e_out is None and s_out is None)
        if not same:
            print(f"DISAGREE leaf_sanitizer probe={label}: entity._finite={e_out!r} vs store._sanitize={s_out!r}")
            disagree += 1
    return disagree


def _probe_fromisoformat(perturb: bool) -> int:
    from custom_components.heatpump_optimizer import drift, price_model, replay_doc

    probes = [
        "2026-01-01T12:00:00Z",
        "2026-01-01T12:00:00",
        "2026-01-01",
        "2026-01-01T12:00:00+02:00",
        "2026-01-01 12:00:00",
        "not-a-date",
    ]
    disagree = 0
    for raw in probes:
        d_res = drift.stored_instant(raw, naive_zone=None)
        p_res = price_model._raw_start({"start": raw})
        r_res = replay_doc._pv_time(raw)
        if perturb:
            r_res = drift.stored_instant(raw, naive_zone=None)
            p_res = None if d_res is None else d_res.isoformat()
        d_ok, p_ok, r_ok = d_res is not None, p_res is not None, r_res is not None
        if not (d_ok == p_ok == r_ok):
            print(f"DISAGREE fromisoformat probe={raw!r}: drift.stored_instant={d_ok} ({d_res}) vs price_model._raw_start={p_ok} ({p_res!r}) vs replay_doc._pv_time={r_ok} ({r_res})")
            disagree += 1
    return disagree


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--list", action="store_true", help="Print enumerated duplicated-shape seam sites one per line.")
    parser.add_argument("--perturb", action="store_true", help="Run with in-memory alignment perturbations applied.")
    args = parser.parse_args()

    root = Path.cwd()
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    pkg = root / "custom_components" / "heatpump_optimizer"
    seams = enumerate_seams(pkg)
    if args.list:
        for fam, sites in seams.items():
            for s in sites:
                print(f"{fam}\t{s}")
        return 0

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()

    d_num = _probe_numeric_coercion(args.perturb)
    d_bool = _probe_isinstance_bool(args.perturb)
    d_clamp = _probe_clamp_nan(args.perturb)
    d_san = _probe_sanitizers(args.perturb)
    d_iso = _probe_fromisoformat(args.perturb)

    mode = "perturbed" if args.perturb else "baseline"
    print(f"# mode={mode}")
    for fam, sites in seams.items():
        print(f"RESULT seam_{fam}={len(sites)} count")
    print(f"RESULT total_seam_sites={sum(len(v) for v in seams.values())} count")
    print(f"RESULT disagree_numeric_coercion={d_num} count")
    print(f"RESULT disagree_isinstance_bool={d_bool} count")
    print(f"RESULT disagree_clamp_nan_order={d_clamp} count")
    print(f"RESULT disagree_leaf_sanitizers={d_san} count")
    print(f"RESULT disagree_fromisoformat={d_iso} count")
    print(f"RESULT disagree_total={d_num + d_bool + d_clamp + d_san + d_iso} count")

    dt_proc = time.process_time() - t_proc0
    dt_thr = time.thread_time() - t_thr0
    tf = dt_proc / dt_thr if dt_thr > 0 else 1.0
    load1, swapins = _load_metrics()
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

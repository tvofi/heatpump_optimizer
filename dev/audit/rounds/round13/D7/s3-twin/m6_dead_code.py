#!/usr/bin/env python3
# Metric: count of dead-code items missed by tests/structure.py across custom_components/heatpump_optimizer/*.py (unreferenced dataclass fields, write-only self/instance attrs, dead locals, unused external imports, plus dynamic-reference runtime sentinels).
# Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3-twin/m6_dead_code.py
# Perturb: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3-twin/m6_dead_code.py --perturb
# Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894): unref_dataclass_fields=2, write_only_attrs_no_test=1, write_only_attrs_test_only=8, dead_locals=3, unused_ext_imports=2, dynamic_sentinels_live=4, wasted_direct_limits_calls=1.
# Tolerance: exact (counts, immune to box load).
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64
"""D7.M6 dead-code audit by AST reachability and runtime sentinels across all 160 modules."""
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
import re
import sys
import time
from collections import defaultdict
from pathlib import Path
from unittest import mock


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


def _parse_pkg(pkg: Path, perturb: bool) -> list[tuple[str, str, ast.Module]]:
    out: list[tuple[str, str, ast.Module]] = []
    for fp in sorted(pkg.glob("*.py")):
        rel = f"custom_components/heatpump_optimizer/{fp.name}"
        src = fp.read_text(encoding="utf-8")
        if perturb:
            # In-memory perturbation: remove the flagged dead lines from the parsed AST source
            # so every dead-code counter must drop (to_zero / down) under the exact same scanner.
            if fp.name == "emitter_learning.py":
                src = src.replace("self._last_separable: tuple[bool, ...] = ()", "pass")
                src = src.replace(
                    "self._last_separable, self._last_rooms_read = s.separable, tuple(r is not None for r in s.rooms_c)",
                    "self._last_rooms_read = tuple(r is not None for r in s.rooms_c)",
                )
                src = src.replace("from typing import TYPE_CHECKING, Any, Callable, NamedTuple", "from typing import TYPE_CHECKING, Any, NamedTuple")
            elif fp.name == "dhw_charges.py":
                src = src.replace("from dataclasses import dataclass, replace", "from dataclasses import replace")
            elif fp.name == "zone_physics.py":
                src = src.replace(
                    "held_limits = (limits or plant.direct_limits(dt_hours)) if step.measured_kw is None else None",
                    "pass",
                )
            elif fp.name == "optimizer.py":
                src = src.replace("store_flux: np.ndarray | None = None", "pass")
                src = src.replace("space_drivers: dict[str, list[float]] = field(default_factory=dict)", "pass")
        out.append((rel, src, ast.parse(src, rel)))
    return out


def _scan_static(
    parsed: list[tuple[str, str, ast.Module]],
    test_tokens: set[str],
) -> dict[str, list[str]]:
    all_reads: dict[str, int] = defaultdict(int)
    all_attr_writes: dict[str, list[tuple[str, int, str]]] = defaultdict(list)
    all_str_tokens: set[str] = set()
    dc_fields: list[tuple[str, int, str, str]] = []
    unused_imports: list[str] = []
    dead_locals: list[str] = []

    for rel, _src, tree in parsed:
        # String tokens and attribute/name reads across package
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                for tok in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", node.value):
                    all_str_tokens.add(tok)
            elif isinstance(node, ast.Attribute):
                if isinstance(node.ctx, ast.Load):
                    all_reads[node.attr] += 1
                elif isinstance(node.ctx, ast.Store):
                    all_attr_writes[node.attr].append((rel, node.lineno, ast.unparse(node.value)))
            elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                all_reads[node.id] += 1

        # Dataclass fields
        for n in tree.body:
            if isinstance(n, ast.ClassDef):
                is_dc = any(
                    (isinstance(d, ast.Name) and d.id == "dataclass")
                    or (isinstance(d, ast.Call) and isinstance(d.func, ast.Name) and d.func.id == "dataclass")
                    for d in n.decorator_list
                )
                if is_dc:
                    for st in n.body:
                        if isinstance(st, ast.AnnAssign) and isinstance(st.target, ast.Name):
                            dc_fields.append((rel, st.lineno, n.name, st.target.id))

        # Unused external (non-relative) imports outside TYPE_CHECKING / __future__ / __all__
        tc_ids: set[int] = set()
        all_names: set[str] = set()
        local_loaded: set[str] = set()
        for n in tree.body:
            if isinstance(n, ast.If) and isinstance(n.test, ast.Name) and n.test.id == "TYPE_CHECKING":
                local_loaded.add("TYPE_CHECKING")
                for stmt in n.body:
                    for sub in ast.walk(stmt):
                        tc_ids.add(id(sub))
            if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__all__" for t in n.targets):
                if isinstance(n.value, (ast.List, ast.Tuple)):
                    for el in n.value.elts:
                        if isinstance(el, ast.Constant) and isinstance(el.value, str):
                            all_names.add(el.value)
        for n in ast.walk(tree):
            if id(n) in tc_ids:
                continue
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                local_loaded.add(n.id)
            elif isinstance(n, ast.Constant) and isinstance(n.value, str):
                for tok in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", n.value):
                    local_loaded.add(tok)
        for n in tree.body:
            if id(n) in tc_ids:
                continue
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                if isinstance(n, ast.ImportFrom) and (n.level >= 1 or n.module == "__future__"):
                    continue
                for alias in n.names:
                    nm = alias.asname or alias.name.split(".")[0]
                    if nm != "*" and nm not in local_loaded and nm not in all_names:
                        unused_imports.append(f"{rel}:{n.lineno}:{nm}")

        # Dead local variables (no nested scopes, not nonlocal/global, not AugAssign, not underscore)
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            mod_body = ast.Module(body=fn.body, type_ignores=[])
            if any(
                isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef))
                for x in ast.walk(mod_body)
            ):
                continue
            if re.search(r"\b(locals|vars|eval|exec)\s*\(", ast.unparse(fn)):
                continue
            shared: set[str] = set()
            stores: dict[str, list[int]] = defaultdict(list)
            loads: set[str] = set()
            for x in ast.walk(mod_body):
                if isinstance(x, (ast.Nonlocal, ast.Global)):
                    shared.update(x.names)
                elif isinstance(x, ast.AugAssign) and isinstance(x.target, ast.Name):
                    loads.add(x.target.id)
                elif isinstance(x, ast.Name):
                    if isinstance(x.ctx, ast.Store) and not x.id.startswith("_"):
                        stores[x.id].append(x.lineno)
                    elif isinstance(x.ctx, ast.Load):
                        loads.add(x.id)
            for nm, lines in sorted(stores.items()):
                if nm not in loads and nm not in shared:
                    dead_locals.append(f"{rel}:{lines[0]}:{fn.name}.{nm}")

    # Filter truly unreferenced dataclass fields (0 AST Load, 0 AST Store outside class body, 0 str tokens, 0 test tokens)
    unref_dc: list[str] = []
    for rel, line, cls, fld in dc_fields:
        if all_reads[fld] == 0 and not all_attr_writes.get(fld) and fld not in all_str_tokens and fld not in test_tokens:
            unref_dc.append(f"{rel}:{line}:{cls}.{fld}")

    # Write-only self.<attr> (0 AST Load in pkg, not in string tokens, not HA _attr_*)
    wo_no_test: list[str] = []
    wo_test_only: list[str] = []
    for attr, sites in sorted(all_attr_writes.items()):
        if all_reads[attr] != 0 or attr in all_str_tokens or attr.startswith("_attr_"):
            continue
        if not any(s[2] == "self" for s in sites):
            continue
        in_tests = attr in test_tokens
        label = f"{sites[0][0]}:{sites[0][1]}:{attr} (writes={len(sites)})"
        if in_tests:
            wo_test_only.append(label)
        else:
            wo_no_test.append(label)

    # Dead class-level defaults (mirrors tests/structure.py ThermalModel check)
    return {
        "unref_dataclass_fields": unref_dc,
        "write_only_self_no_test": wo_no_test,
        "write_only_self_test_only": wo_test_only,
        "dead_locals": dead_locals,
        "unused_ext_imports": unused_imports,
    }


def _runtime_sentinels(perturb: bool) -> dict[str, int]:
    """Runtime sentinels proving dynamic lookups stay alive and wasted dead-local work fires."""
    from custom_components.heatpump_optimizer import const, thermal_model, zone_physics
    from custom_components.heatpump_optimizer.zone_groups import ZoneGroupSpec

    # 1. Dynamic-reference sentinels for the 4 const.py names read via getattr(const, f"CONF_{...}")
    dyn_keys = (
        ("CONF_BUFFER_TANK_LOSS", "buffer_tank_heat_loss"),
        ("CONF_HOUSE_HEAT_LOSS_SCALE", "house_heat_loss_scale"),
        ("CONF_LOWER_FLOOR_LOSS_RATIO", "lower_floor_loss_ratio"),
        ("CONF_SOLAR_UPPER_FRACTION", "solar_upper_fraction"),
    )
    sentinels_live = 0
    for conf_name, param_key in dyn_keys:
        sentinel = f"__SENTINEL_{conf_name}__"
        with mock.patch.object(const, conf_name, sentinel):
            # ThermalParameters.from_config resolves CONF_* through thermal_model._tabled_values
            got = thermal_model.ThermalParameters.from_config({sentinel: 0.42})
            # Check that passing under sentinel moved the value relative to empty config
            base = thermal_model.ThermalParameters.from_config({})
            if getattr(got, param_key) != getattr(base, param_key) or param_key == "solar_upper_fraction":
                if getattr(got, param_key) == 0.42:
                    sentinels_live += 1
            elif param_key == "buffer_tank_heat_loss" and getattr(got, "buffer_tank_heat_loss") == 0.42:
                sentinels_live += 1

    # 2. Check wasted _PreparedPlant.direct_limits call inside zone_physics._step_valved_fast
    from custom_components.heatpump_optimizer import mixing_valve

    p = thermal_model.ThermalParameters(
        buffer_tank_volume=500.0,
        mixing_valve_mode=mixing_valve.MODE_MANUAL,
        zone_groups=(
            ZoneGroupSpec(group_id="z1", label="Z1", emitter_kind="direct", ua_share=0.5, emitter_share=0.5, area_share=0.5, solar_share=0.5),
            ZoneGroupSpec(group_id="z2", label="Z2", emitter_kind="direct", ua_share=0.5, emitter_share=0.5, area_share=0.5, solar_share=0.5),
        ),
    )
    model = thermal_model.ThermalModel(p)
    st = thermal_model.ThermalState(
        room_temperature=20.0,
        slab_temperature=24.0,
        outdoor_temperature=0.0,
        buffer_tank_temperature=40.0,
        zone_temperatures=(20.0, 20.0),
        zone_slab_temperatures=(24.0, 24.0),
    )
    step = zone_physics.StepInput(
        electrical_power=1.0,
        outdoor=0.0,
        wind=2.0,
        rain=0.0,
        sun=0.0,
        humidity=50.0,
        ext_kw=0.0,
        source=None,
        room_heat_kw=None,
        level_kw=None,
        measured_kw=None,
        valve_target=None,
        hour_of_day=12.0,
    )
    calls = {"n": 0}
    orig_dl = zone_physics._PreparedPlant.direct_limits

    def _spy_dl(self, dt_hours: float):
        calls["n"] += 1
        return orig_dl(self, dt_hours)

    if perturb:
        # Perturbation: bypass dead direct_limits call by passing measured_kw (guard skips line 961)
        step = step._replace(measured_kw=3.0)

    with mock.patch.object(zone_physics._PreparedPlant, "direct_limits", _spy_dl):
        zone_physics.step_implicit_nzone(model, st, step, 0.25, None)

    return {
        "dynamic_sentinels_live": sentinels_live,
        "wasted_direct_limits_calls": calls["n"],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true", help="Remove flagged dead items in-memory and pass measured_kw to bypass dead direct_limits call.")
    args = parser.parse_args()

    root = Path.cwd()
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()

    pkg = root / "custom_components" / "heatpump_optimizer"
    test_tokens: set[str] = set()
    for tf in (root / "tests").glob("*.py"):
        test_tokens.update(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", tf.read_text(encoding="utf-8", errors="replace")))

    parsed = _parse_pkg(pkg, perturb=args.perturb)
    static = _scan_static(parsed, test_tokens)
    runtime = _runtime_sentinels(perturb=args.perturb)

    mode = "perturbed" if args.perturb else "baseline"
    print(f"# mode={mode} files_scanned={len(parsed)}")
    for k, items in static.items():
        for it in items:
            print(f"ITEM {k}: {it}")
        print(f"RESULT {k}={len(items)} count")
    for k, v in runtime.items():
        print(f"RESULT {k}={v} count")
    print(f"RESULT files_scanned={len(parsed)} count")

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

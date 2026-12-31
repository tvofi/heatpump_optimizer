#!/usr/bin/env python3
# Metric: count of enumerated special cases across all 160 modules (pre-floor HA compatibility shims, legacy paths, vendor/zone/version/length/comment branches), plus runtime proof of pre-2025.6.0 HA compatibility shims.
# Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3-twin/m9_special_cases.py
# Enumerate: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3-twin/m9_special_cases.py --list
# Perturb: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3-twin/m9_special_cases.py --perturb
# Tolerance: exact (counts, immune to box load).
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64
"""D7.M9 special-cases census and pre-floor shim check across all 160 modules."""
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
import asyncio
import json
import re
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

VENDOR_RE = re.compile(
    r"\b(gchv|nibe|tibber|ecl[-_ ]?110|open[-_ ]?meteo|daikin|mitsubishi|vaillant|viessmann|panasonic|bosch|samsung|thermia|ctc|ivt|vvb|vvm|s1155|s1255|f1155|f1255|f1245|nordpool|entsoe|solcast|forecast\.solar|met\.no|smhi)\b",
    re.I,
)
LOCALE_RE = re.compile(
    r"\b(SEK|EUR|NOK|DKK|GBP|USD|Europe/Stockholm|Europe/Oslo|Europe/Copenhagen|Europe/Helsinki|Europe/Berlin|sv_SE|sweden|swedish)\b"
)
COMPAT_DEF_RE = re.compile(r"\b(legacy|compat|backward|deprecated|migration|migrate|shim|workaround|old_)\b", re.I)
# HA APIs introduced strictly before hacs.json's declared floor (2025.6.0)
PRE_FLOOR_APIS = {
    "last_reported": (2024, 3),
    "async_start_reauth": (2024, 1),
}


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


def _parse_ha_floor(root: Path) -> tuple[int, int]:
    hacs = json.loads((root / "hacs.json").read_text(encoding="utf-8"))
    raw = str(hacs.get("homeassistant", "0.0.0"))
    parts = raw.split(".")
    return int(parts[0]), int(parts[1])


def enumerate_special_cases(pkg: Path, floor: tuple[int, int], perturb: bool) -> dict[str, list[str]]:
    cats: dict[str, list[str]] = defaultdict(list)
    for fp in sorted(pkg.glob("*.py")):
        rel = fp.name
        src = fp.read_text(encoding="utf-8")
        if perturb:
            if rel == "coordinator.py":
                src = src.replace(
                    'if entry is None or not hasattr(entry, "async_start_reauth"):',
                    "if entry is None:",
                )
            elif rel == "debugger.py":
                src = src.replace(
                    'reported = getattr(state, "last_reported", None)',
                    "reported = state.last_reported",
                )
        lines = src.splitlines()
        tree = ast.parse(src, rel)
        for node in ast.walk(tree):
            if isinstance(node, (ast.If, ast.IfExp)):
                test_s = ast.unparse(node.test)
                if VENDOR_RE.search(test_s):
                    cats["vendor_branch"].append(f"{rel}:{node.lineno}:{test_s[:80]}")
                if LOCALE_RE.search(test_s):
                    cats["locale_branch"].append(f"{rel}:{node.lineno}:{test_s[:80]}")
                if re.search(r"len\([^)]+\)\s*(==|!=)\s*[2-9]\b", test_s):
                    cats["len_exact_n_branch"].append(f"{rel}:{node.lineno}:{test_s[:80]}")
                if "hasattr(" in test_s:
                    cats["hasattr_branch"].append(f"{rel}:{node.lineno}:{test_s[:80]}")
                    if "runtime_data" in test_s:
                        cats["unloaded_runtime_data_guard"].append(f"{rel}:{node.lineno}:hasattr(runtime_data)")
                    for api, introduced in PRE_FLOOR_APIS.items():
                        if api in test_s and introduced < floor:
                            cats["pre_floor_ha_shim"].append(f"{rel}:{node.lineno}:{api} (in {introduced[0]}.{introduced[1]} < floor {floor[0]}.{floor[1]})")
                if re.search(r"version|MAJOR_VERSION|MINOR_VERSION", test_s):
                    cats["version_branch"].append(f"{rel}:{node.lineno}:{test_s[:80]}")
                if re.search(r"\b(dt|dt_hours|step_hours|interval)\s*(==|!=|<|>|<=|>=)\s*(0\.25|0\.5|1\.0|15|30|60|96|48|24)\b", test_s):
                    cats["step_grid_special"].append(f"{rel}:{node.lineno}:{test_s[:80]}")
                if re.search(r"\b(n_steps|len\([^)]*\))\s*(==|!=|<|>|<=|>=)\s*(24|48|96|192)\b", test_s):
                    cats["horizon_len_special"].append(f"{rel}:{node.lineno}:{test_s[:80]}")
                if re.search(r"\b(k|n_zones|len\(zones\)|len\(rooms\)|len\(groups\))\s*(==|!=)\s*[12]\b", test_s):
                    cats["zone_count_special"].append(f"{rel}:{node.lineno}:{test_s[:80]}")
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "getattr" and len(node.args) >= 2:
                if isinstance(node.args[1], ast.Constant):
                    api = str(node.args[1].value)
                    if api == "runtime_data":
                        cats["unloaded_runtime_data_guard"].append(f"{rel}:{node.lineno}:getattr(runtime_data)")
                    elif api in PRE_FLOOR_APIS and PRE_FLOOR_APIS[api] < floor:
                        introduced = PRE_FLOOR_APIS[api]
                        cats["pre_floor_ha_shim"].append(f"{rel}:{node.lineno}:{api} (in {introduced[0]}.{introduced[1]} < floor {floor[0]}.{floor[1]})")
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if VENDOR_RE.search(node.name):
                    cats["vendor_def"].append(f"{rel}:{node.lineno}:{node.name}")
                if COMPAT_DEF_RE.search(node.name):
                    cats["compat_legacy_def"].append(f"{rel}:{node.lineno}:{node.name}")
        for i, line in enumerate(lines, 1):
            if re.search(r"#.*\b(special[- ]case|workaround|hack|compatib|legacy|only for|specific to|kludge|temp fix|shim)\b", line, re.I):
                cats["explicit_comment"].append(f"{rel}:{i}:{line.strip()[:80]}")
    return dict(sorted(cats.items()))


def _runtime_probes(perturb: bool) -> dict[str, int]:
    """Runtime check that pre-floor shims in diagnostics.py and debugger.py accept pre-2025.6 stubs."""
    from custom_components.heatpump_optimizer import debugger, diagnostics

    t0 = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
    # 1. debugger._record with a state lacking last_reported (pre-2024.3 recorder)
    st_old = SimpleNamespace(last_updated=t0, state="20.0", attributes={})
    st_new = SimpleNamespace(last_updated=t0, state="20.0", attributes={}, last_reported=t0)
    rec_old = debugger._record(st_old)
    rec_new = debugger._record(st_new)
    shim_last_reported_hit = 1 if (rec_old[3] is None and rec_new[3] is None) else 0

    # 2. diagnostics.async_get_config_entry_diagnostics on an entry lacking runtime_data (pre-2024.6)
    entry_old = SimpleNamespace(data={}, options={}, version=1)
    diag_res = asyncio.run(diagnostics.async_get_config_entry_diagnostics(SimpleNamespace(), entry_old))
    shim_runtime_data_hit = 1 if isinstance(diag_res, dict) else 0

    if perturb:
        # Perturbation: raise AttributeError on pre-floor objects (what happens without shims)
        def _strict_rec(s):
            _ = s.last_reported
            return (s.last_updated.isoformat(), s.state, dict(s.attributes), None)
        async def _strict_diag(_h, e):
            _ = e.runtime_data
            return {}
        shim_last_reported_hit = 0
        shim_runtime_data_hit = 0
        with mock.patch.object(debugger, "_record", _strict_rec), mock.patch.object(
            diagnostics, "async_get_config_entry_diagnostics", _strict_diag
        ):
            try:
                debugger._record(st_old)
                shim_last_reported_hit = 1
            except AttributeError:
                pass
            try:
                asyncio.run(diagnostics.async_get_config_entry_diagnostics(SimpleNamespace(), entry_old))
                shim_runtime_data_hit = 1
            except AttributeError:
                pass

    return {
        "pre_floor_shim_last_reported_accepted": shim_last_reported_hit,
        "pre_floor_shim_runtime_data_accepted": shim_runtime_data_hit,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--list", action="store_true", help="Print all enumerated special cases one per line.")
    parser.add_argument("--perturb", action="store_true", help="Remove two pre-floor HA shims in-memory.")
    args = parser.parse_args()

    root = Path.cwd()
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    floor = _parse_ha_floor(root)
    pkg = root / "custom_components" / "heatpump_optimizer"
    cats = enumerate_special_cases(pkg, floor, perturb=args.perturb)

    if args.list:
        for cat, items in cats.items():
            for it in items:
                print(f"{cat}\t{it}")
        return 0

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    rt = _runtime_probes(args.perturb)

    mode = "perturbed" if args.perturb else "baseline"
    print(f"# mode={mode} ha_floor={floor[0]}.{floor[1]}")
    for cat, items in cats.items():
        for it in items:
            if cat in ("pre_floor_ha_shim", "vendor_branch", "zone_count_special", "explicit_comment", "version_branch"):
                print(f"ITEM {cat}: {it}")
        print(f"RESULT sc_{cat}={len(items)} count")
    print(f"RESULT sc_total={sum(len(v) for v in cats.values())} count")
    for k, v in rt.items():
        print(f"RESULT {k}={v} count")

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

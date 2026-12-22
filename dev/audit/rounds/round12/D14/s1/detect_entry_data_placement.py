#!/usr/bin/env python3
"""D14-s1 detector for N-entry-data-placement.

Metric: count of options/flow-control keys placed into ConfigEntry.data by
entry_config.placed() or written directly to entry.data in config_flow.py.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_entry_data_placement.py
Expected: misplaced_keys=0 on baseline; increases under --perturb.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: linux-x86_64
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common

_common.pin_threads()

import argparse
import ast
from unittest import mock

from custom_components.heatpump_optimizer import const, entry_config


def _probe_placed(*, perturb: bool, clean: bool) -> tuple[int, int, list[str]]:
    """Feed option-flow and flow-control keys through entry_config.placed()."""
    details: list[str] = []
    # Check option keys and flow-control keys.
    sample = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_PRICE_VAT: 25.0,
        const.CONF_PRICE_SURCHARGE: 0.1,
    }
    if hasattr(const, "CONF_AFTER_SAVE") and not clean:
        sample[const.CONF_AFTER_SAVE] = "menu"
    if hasattr(const, "CONF_DHW_ENABLED") and not clean:
        sample[const.CONF_DHW_ENABLED] = True
    if hasattr(const, "CONF_TARGET_TEMP_ENTITY"):
        sample[const.CONF_TARGET_TEMP_ENTITY] = "climate.hp"

    if perturb:
        with mock.patch.object(entry_config, "placed", side_effect=lambda m: (dict(m), {})):
            data, opts = entry_config.placed(sample)
    else:
        data, opts = entry_config.placed(sample)

    misplaced = 0
    checked = 0
    flow_keys = {k for k in (getattr(const, "CONF_AFTER_SAVE", None),) if k}
    opt_keys = {k for k in (const.CONF_PRICE_VAT, const.CONF_PRICE_SURCHARGE, getattr(const, "CONF_DHW_ENABLED", None)) if k}
    for k in sorted(sample):
        checked += 1
        if k in flow_keys and (k in data or k in opts):
            misplaced += 1
            details.append(f"FLOW_KEY_PERSISTED {k} in data={k in data} opts={k in opts}")
        elif k in opt_keys and k in data:
            misplaced += 1
            details.append(f"OPT_KEY_IN_DATA {k}")
        elif k in data and k in opts:
            misplaced += 1
            details.append(f"DUPLICATED_IN_BOTH {k}")
    return checked, misplaced, details


def _scan_direct_update_entry(cf_path: Path) -> list[str]:
    """Find async_update_entry(..., data=...) calls that do not come from placed()."""
    tree = ast.parse(cf_path.read_text(encoding="utf-8"), str(cf_path))
    hits: list[str] = []
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        has_placed = any(
            isinstance(n, ast.Call) and ast.unparse(n.func).endswith("placed")
            for n in ast.walk(fn)
        )
        for n in ast.walk(fn):
            if isinstance(n, ast.Call) and "async_update_entry" in ast.unparse(n.func):
                has_data = any(kw.arg == "data" for kw in n.keywords)
                if has_data and not has_placed:
                    hits.append(f"{cf_path.as_posix()}:{n.lineno} in {fn.name} writes data= without placed()")
    return hits


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Patch entry_config.placed to dump all keys into entry.data")
    ap.add_argument("--clean", action="store_true", help="Check minimal clean subset")
    args = ap.parse_args()

    meter = _common.Meter()
    checked, misplaced, details = _probe_placed(perturb=args.perturb, clean=args.clean)
    for d in details:
        print(d)
    ast_hits = [] if args.clean else _scan_direct_update_entry(Path("custom_components/heatpump_optimizer/config_flow.py"))
    for h in ast_hits:
        print(f"AST_SEAM {h}")

    m = meter.finish()
    _common.emit_results([
        ("keys_checked", checked, "count"),
        ("misplaced_keys", misplaced, "count"),
        ("unplaced_update_entry_sites", len(ast_hits), "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

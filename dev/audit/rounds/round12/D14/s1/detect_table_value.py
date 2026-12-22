#!/usr/bin/env python3
"""D14-s1 detector for N-table-value.

Metric: count of constant table entries in const.py / thermal_model.py that
carry non-finite numbers, negative physical bounds, or inverted (min > max)
range pairs.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_table_value.py
Expected: invalid_table_entries=0 on baseline; increases under --perturb.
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
import math

from custom_components.heatpump_optimizer import const, thermal_model


def _audit_tables(mod: object, name: str, *, inject_bad: bool = False) -> tuple[int, list[str]]:
    checked = 0
    bad: list[str] = []
    items = [(k, getattr(mod, k)) for k in dir(mod) if k.isupper()]
    if inject_bad:
        items.append(("D14_PERTURB_RANGE", (10.0, 2.0)))
    for k, v in items:
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            checked += 1
            if not math.isfinite(float(v)):
                bad.append(f"{name}.{k}={v!r} (non-finite)")
        elif isinstance(v, dict):
            for dk, dv in v.items():
                if isinstance(dv, (int, float)) and not isinstance(dv, bool):
                    checked += 1
                    if "ON_CHANGE_MAX_AGE" in k and math.isinf(float(dv)) and float(dv) > 0:
                        continue
                    if not math.isfinite(float(dv)):
                        bad.append(f"{name}.{k}[{dk!r}]={dv!r} (non-finite)")
                    elif any(tok in k for tok in ("MAX_AGE", "HOURS", "MINUTES", "SECONDS", "CAPACITY", "COP")) and float(dv) < 0:
                        bad.append(f"{name}.{k}[{dk!r}]={dv!r} (negative)")
                elif isinstance(dv, dict):
                    checked += 1
                    lo = dv.get("min")
                    hi = dv.get("max")
                    if isinstance(lo, (int, float)) and isinstance(hi, (int, float)) and lo > hi:
                        bad.append(f"{name}.{k}[{dk!r}] min={lo} > max={hi}")
        elif isinstance(v, tuple) and len(v) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v):
            if any(tok in k for tok in ("RANGE", "BOUNDS", "LIMITS", "WINDOW")):
                checked += 1
                if float(v[0]) > float(v[1]):
                    bad.append(f"{name}.{k}={v!r} (inverted bounds)")
    return checked, bad


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Inject an inverted (10.0, 2.0) range entry in memory")
    ap.add_argument("--clean", action="store_true", help="Scan synthetic clean table only")
    args = ap.parse_args()

    meter = _common.Meter()
    if args.clean:
        class _C:
            TEMP_RANGE = (10.0, 2.0) if args.perturb else (2.0, 10.0)
        checked, bad = _audit_tables(_C, "clean")
        m = meter.finish()
        _common.emit_results([("table_entries_checked", checked, "count"), ("invalid_table_entries", len(bad), "count")], m)
        return 0

    c1, b1 = _audit_tables(const, "const", inject_bad=args.perturb)
    c2, b2 = _audit_tables(thermal_model, "thermal_model")
    for b in b1 + b2:
        print(f"INVALID {b}")
    # Also verify COP/building presets if present.
    extra = 0
    for attr in ("BUILDING_PRESETS", "HEAT_PUMP_PRESETS", "PRESETS"):
        tbl = getattr(const, attr, None) or getattr(thermal_model, attr, None)
        if isinstance(tbl, dict):
            extra += len(tbl)
            for pname, pval in tbl.items():
                if isinstance(pval, dict):
                    for fk, fv in pval.items():
                        if isinstance(fv, (int, float)) and not math.isfinite(float(fv)):
                            b1.append(f"{attr}[{pname}].{fk}={fv!r}")

    m = meter.finish()
    _common.emit_results([
        ("table_entries_checked", c1 + c2, "count"),
        ("preset_entries", extra, "count"),
        ("invalid_table_entries", len(b1) + len(b2), "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""D14-s1 detector for N-missing-unit-scale.

Metric: count of declared minor-currency or prefixed-energy price units whose
scale factor is not applied by inputs.normalize_price_per_kwh.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_missing_unit_scale.py
Expected: unit_scale_errors=0 on baseline; increases under --perturb.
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
from unittest import mock

from custom_components.heatpump_optimizer import inputs

_CASES = [
    ("SEK/kWh", 2.0, 2.0),
    ("EUR/kWh", 0.2, 0.2),
    ("EUR/MWh", 200.0, 0.2),
    ("SEK/MWh", 2000.0, 2.0),
    ("€/MWh", 150.0, 0.15),
    ("öre/kWh", 150.0, 1.5),
    ("ore/kWh", 150.0, 1.5),
    ("ct/kWh", 25.0, 0.25),
    ("cent/kWh", 25.0, 0.25),
    ("cents/kWh", 25.0, 0.25),
    ("EUR/Wh", 0.0002, 0.2),
    ("kr/kWh", 1.8, 1.8),
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Drop unit scaling in normalize_price_per_kwh")
    ap.add_argument("--clean", action="store_true", help="Test only major SEK/kWh and EUR/kWh units")
    args = ap.parse_args()

    meter = _common.Meter()
    cases = _CASES[:2] if args.clean else _CASES
    errors = 0
    orig = inputs.normalize_price_per_kwh
    ctx = mock.patch.object(inputs, "normalize_price_per_kwh", side_effect=lambda v, u=None, *a, **kw: v) if args.perturb else None
    if ctx:
        ctx.__enter__()
    try:
        for unit, raw, want in cases:
            try:
                got = inputs.normalize_price_per_kwh(raw, unit)
            except TypeError:
                got = orig(raw, {"unit_of_measurement": unit})
            if got is None or abs(float(got) - want) > 1e-6:
                errors += 1
                print(f"SCALE_ERR unit={unit!r} raw={raw} got={got!r} want={want}")
    finally:
        if ctx:
            ctx.__exit__(None, None, None)

    m = meter.finish()
    _common.emit_results([
        ("units_tested", len(cases), "count"),
        ("unit_scale_errors", errors, "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

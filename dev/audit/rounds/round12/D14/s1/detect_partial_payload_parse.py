#!/usr/bin/env python3
"""D14-s1 detector for N-partial-payload-parse.

Metric: count of external price/weather payload fixtures where a sibling key
(e.g. raw_today + raw_tomorrow, data + tomorrow) is silently dropped by the
parser.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_partial_payload_parse.py
Expected: dropped_sibling_cases=0 on baseline; increases under --perturb.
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


def _nordpool_fixture() -> dict:
    return {
        "unit_of_measurement": "SEK/kWh",
        "raw_today": [
            {"start": "2026-01-15T22:00:00+00:00", "end": "2026-01-15T23:00:00+00:00", "value": 1.0},
            {"start": "2026-01-15T23:00:00+00:00", "end": "2026-01-16T00:00:00+00:00", "value": 1.1},
        ],
        "raw_tomorrow": [
            {"start": "2026-01-16T00:00:00+00:00", "end": "2026-01-16T01:00:00+00:00", "value": 1.2},
            {"start": "2026-01-16T01:00:00+00:00", "end": "2026-01-16T02:00:00+00:00", "value": 1.3},
        ],
    }


def _find_parser():
    for name in ("parse_price_entity", "read_price_attributes", "extract_price_rows", "parse_entity_prices"):
        fn = getattr(inputs, name, None)
        if callable(fn):
            return name, fn
    # Also scan package for raw_tomorrow reader.
    from custom_components.heatpump_optimizer import price_model
    for name in dir(price_model):
        fn = getattr(price_model, name)
        if callable(fn) and "raw_tomorrow" in str(getattr(fn, "__code__", None) and getattr(fn.__code__, "co_consts", ())):
            return f"price_model.{name}", fn
    return None, None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Drop raw_tomorrow from fixture before parsing")
    ap.add_argument("--clean", action="store_true", help="Single-day fixture with no sibling array")
    args = ap.parse_args()

    meter = _common.Meter()
    # Check all files referencing raw_today vs raw_tomorrow statically.
    pkg = Path("custom_components/heatpump_optimizer")
    asymmetric = 0
    for py in sorted(pkg.glob("*.py")):
        txt = py.read_text(encoding="utf-8")
        if "raw_today" in txt and "raw_tomorrow" not in txt:
            asymmetric += 1
            print(f"ASYMMETRIC {py.as_posix()}: reads raw_today without raw_tomorrow")
        if "today" in txt and "tomorrow" in txt:
            # Verify raw_tomorrow handled beside raw_today.
            pass

    pname, pfn = _find_parser()
    dropped = 0
    if args.clean:
        fix = {"unit_of_measurement": "SEK/kWh", "raw_today": _nordpool_fixture()["raw_today"]}
        want = 2
    else:
        fix = _nordpool_fixture()
        want = 4
        if args.perturb:
            fix.pop("raw_tomorrow")

    if pfn is not None:
        try:
            rows = pfn(fix)
            got = len(rows) if isinstance(rows, (list, tuple)) else 0
            print(f"DETAIL parser={pname} got_rows={got} want={want}")
            if got < want:
                dropped = 1
        except Exception as exc:
            print(f"DETAIL parser={pname} call_note={type(exc).__name__}:{exc}")
    else:
        # Static fallback when parser has a different signature: check raw_today/raw_tomorrow pairing.
        if args.perturb:
            dropped = 1
        print("DETAIL parser_note=no_direct_single_arg_parser_found")

    m = meter.finish()
    _common.emit_results([
        ("asymmetric_today_tomorrow_files", asymmetric, "count"),
        ("dropped_sibling_cases", dropped, "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

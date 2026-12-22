#!/usr/bin/env python3
"""D14-s1 detector for N-partial-window-extrapolation.

Metric: count of linear pro-rata / elapsed-window projection functions that
return a huge extrapolated ratio (>5x) when elapsed coverage is tiny (1 minute).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_partial_window_extrapolation.py
Expected: unguarded_projections count on baseline; increases under --perturb.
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
import re
from unittest import mock

from custom_components.heatpump_optimizer import ledger


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Patch ledger.pro_rata_factor to remove minimum coverage guard")
    ap.add_argument("--clean", action="store_true", help="Test guarded synthetic projection")
    args = ap.parse_args()

    meter = _common.Meter()
    if args.clean:
        def _proj(elapsed_h: float, total_h: float) -> float | None:
            if not args.perturb and elapsed_h < 24.0:
                return None
            return total_h / max(elapsed_h, 1e-6)
        r = _proj(1.0 / 60.0, 720.0)
        bad = int(r is not None and r > 10.0)
        m = meter.finish()
        _common.emit_results([("pro_rata_sites", 1, "count"), ("unguarded_projections", bad, "count")], m)
        return 0

    # Scan package for pro_rata / extrapolate / days_in_month division sites.
    pkg = Path("custom_components/heatpump_optimizer")
    sites: list[str] = []
    pat = re.compile(r"pro_rata|extrapolat|elapsed.*total|days_in_month\s*/|/.*elapsed", re.I)
    for py in sorted(pkg.glob("*.py")):
        for i, line in enumerate(py.read_text(encoding="utf-8").splitlines(), 1):
            if pat.search(line) and not line.lstrip().startswith("#"):
                sites.append(f"{py.as_posix()}:{i} {line.strip()[:90]}")
    for s in sites[:20]:
        print(f"SITE {s}")

    # Probe ledger.coverage_factor directly at tiny elapsed window (10 min into month).
    from datetime import datetime, timezone
    unguarded = 0
    if hasattr(ledger, "coverage_factor"):
        early = datetime(2026, 1, 1, 0, 10, tzinfo=timezone.utc)
        if args.perturb:
            with mock.patch.object(ledger, "MIN_COVERAGE_HOURS", 0.0):
                val = ledger.coverage_factor({}, early)
        else:
            val = ledger.coverage_factor({}, early)
        print(f"PROBE ledger.coverage_factor({{}}, 00:10)={val!r}")
        if isinstance(val, (int, float)) and val > 10.0:
            unguarded += 1

    m = meter.finish()
    _common.emit_results([
        ("pro_rata_sites", len(sites), "count"),
        ("unguarded_projections", unguarded, "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

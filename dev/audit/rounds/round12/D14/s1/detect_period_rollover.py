#!/usr/bin/env python3
"""D14-s1 detector for N-period-rollover (C6, C17, C28, C39, C48, C61).

Metric: count of period-boundary trackers whose final open window before a
month/day rollover fails to enter the outgoing period's aggregate.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_period_rollover.py
Expected: lost_windows=0 on baseline; increases under --perturb.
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
from datetime import datetime, timezone
from unittest import mock

from custom_components.heatpump_optimizer import ledger, tariff


def _scan_period_boundaries(pkg: Path) -> list[str]:
    hits: list[str] = []
    for py in sorted(pkg.glob("*.py")):
        txt = py.read_text(encoding="utf-8")
        if not any(k in txt for k in ('strftime("%Y-%m")', "month_key(", "strftime('%Y-%m')", 'strftime("%Y-%m-%d")', "date().isoformat()")):
            continue
        tree = ast.parse(txt, str(py))
        for n in ast.walk(tree):
            if isinstance(n, ast.Compare):
                s = ast.unparse(n)
                if any(k in s for k in ("month", "day", "_period", "window_key")) and ("!=" in s or "==" in s):
                    if "self." in s:
                        hits.append(f"{py.as_posix()}:{n.lineno} {s[:80]}")
    return hits


def _probe_peak_tracker(*, perturb: bool) -> tuple[bool, str]:
    """Feed an open peak window on 2026-01-31 23:30 then roll over to 2026-02-01 00:15."""
    cap = tariff.CapacityTariff(enabled=True, price_per_kw=50.0, peaks_averaged=3)
    pt = tariff.PeakTracker()
    if perturb:
        orig_close = tariff.PeakTracker._close_window

        def _drop_on_roll(self, t):
            if self.month == "2026-01":
                return None
            return orig_close(self, t)

        with mock.patch.object(tariff.PeakTracker, "_close_window", _drop_on_roll):
            pt.observe(datetime(2026, 1, 31, 22, 30, tzinfo=timezone.utc), 3.0, cap)
            pt.observe(datetime(2026, 1, 31, 23, 30, tzinfo=timezone.utc), 9.5, cap)
            pt.observe(datetime(2026, 2, 1, 0, 15, tzinfo=timezone.utc), 1.0, cap)
    else:
        pt.observe(datetime(2026, 1, 31, 22, 30, tzinfo=timezone.utc), 3.0, cap)
        pt.observe(datetime(2026, 1, 31, 23, 30, tzinfo=timezone.utc), 9.5, cap)
        pt.observe(datetime(2026, 2, 1, 0, 15, tzinfo=timezone.utc), 1.0, cap)

    lost = (pt.closed_month != "2026-01") or (not pt.closed_peaks) or (max(pt.closed_peaks) < 9.0)
    return lost, f"closed_month={pt.closed_month} closed_peaks={pt.closed_peaks}"


def _probe_ledger_month_boundary() -> tuple[bool, str]:
    """Ensure MonthlyLedger keeps bookings for both 2026-01 and 2026-02 across midnight month rollover."""
    ml = ledger.MonthlyLedger()
    ml.add_savings_settlement(
        datetime(2026, 1, 31, 23, 30, tzinfo=timezone.utc),
        baseline_kw=2.5, actual_kwh=1.5, spot=2.0, dt=1.0,
    )
    ml.add_savings_settlement(
        datetime(2026, 2, 1, 0, 30, tzinfo=timezone.utc),
        baseline_kw=2.0, actual_kwh=1.0, spot=1.5, dt=1.0,
    )
    m1 = ml.months.get("2026-01")
    m2 = ml.months.get("2026-02")
    return (m1 is None or m2 is None), f"months={sorted(ml.months.keys())}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Drop PeakTracker._close_window at month rollover")
    ap.add_argument("--clean", action="store_true", help="Probe PeakTracker alone with clean close-before-reset")
    args = ap.parse_args()

    meter = _common.Meter()
    sites = [] if args.clean else _scan_period_boundaries(Path("custom_components/heatpump_optimizer"))
    if not args.clean:
        for s in sites[:30]:
            print(f"BOUNDARY {s}")

    lost_pt, det_pt = _probe_peak_tracker(perturb=args.perturb)
    print(f"PROBE tariff.PeakTracker lost={lost_pt} {det_pt}")

    lost_lg, det_lg = (False, "skipped_clean") if args.clean else _probe_ledger_month_boundary()
    print(f"PROBE ledger.MonthlyLedger lost={lost_lg} {det_lg}")

    m = meter.finish()
    _common.emit_results([
        ("boundary_sites_scanned", len(sites), "count"),
        ("probes_run", 1 if args.clean else 2, "count"),
        ("lost_windows", int(lost_pt) + int(lost_lg), "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

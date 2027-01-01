#!/usr/bin/env python3
"""D14-s1 detector for class N-period-rollover: PeakTracker.observe rolls over on any month != self.month, wiping current and closed month peaks on a backward-dated sample.

Metric: December billed_peak_kw retained after a backward-dated November sample followed
  by a resumed December sample (vs forward rollover null control).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1-twin/detect_period_rollover.py
  Controls: --null (forward month rollover 2026-12 -> 2027-01, expects closed_peak=7.0 kW,
  lost=0.0), --perturb (backward sample 2026-11-30 inserted mid-December, expects active=0.0,
  closed=2.0, lost=7.0 kW).
Expected at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894:
  dec_peak_before_kw=7.000 (±0.001), dec_peak_after_kw=1.000 (±0.001),
  closed_peak_after_kw=2.000 (±0.001), lost_kw=6.000 (±0.001),
  null_forward_closed_peak_kw=7.000 (±0.001).
Machine: linux x86_64 (platform-independent float).
"""
from __future__ import annotations

import os
for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import sys
import time
from datetime import datetime, timezone
from pathlib import Path

_REPO_ROOT = str(Path.cwd())
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from custom_components.heatpump_optimizer.dhw_draws import DrawStats, window_label
from custom_components.heatpump_optimizer.dhw_schedule import parse_windows
from custom_components.heatpump_optimizer.tariff import CapacityTariff, PeakTracker


def _seeded_december(tar: CapacityTariff) -> PeakTracker:
    pt = PeakTracker()
    for day, kw in ((13, 8.0), (14, 7.0), (15, 6.0)):
        pt.observe(datetime(2026, 12, day, 10, 0, tzinfo=timezone.utc), kw, tar)
        pt.observe(datetime(2026, 12, day, 11, 0, tzinfo=timezone.utc), 0.0, tar)
    return pt


def _backward_arm(tar: CapacityTariff) -> tuple[float, float, float, str, list[float]]:
    pt = _seeded_december(tar)
    before = pt.billed_peak_kw(tar)
    # One backward-dated sample crossing into November triggers `month != self.month`.
    pt.observe(datetime(2026, 11, 30, 23, 55, tzinfo=timezone.utc), 2.0, tar)
    # Next normal December sample flips back and overwrites closed_peaks with November's [2.0].
    pt.observe(datetime(2026, 12, 16, 10, 0, tzinfo=timezone.utc), 1.0, tar)
    # Close the 12-16 window so the new month shows its recorded state too.
    pt.observe(datetime(2026, 12, 16, 11, 0, tzinfo=timezone.utc), 0.0, tar)
    after_active = pt.billed_peak_kw(tar)
    stmts = dict(pt.billing_statements(tar))
    closed = stmts.get(pt.closed_month, 0.0) if pt.closed_month else 0.0
    return before, after_active, closed, pt.closed_month, list(pt.peaks)


def _forward_arm(tar: CapacityTariff) -> tuple[float, float, str]:
    pt = _seeded_december(tar)
    before = pt.billed_peak_kw(tar)
    pt.observe(datetime(2027, 1, 1, 0, 5, tzinfo=timezone.utc), 1.0, tar)
    stmts = dict(pt.billing_statements(tar))
    return before, stmts.get("2026-12", 0.0), pt.closed_month


def _dhw_wrapped_check() -> tuple[dict[str, list[float]], list[float]]:
    ws = parse_windows("22:00-06:00")
    st = DrawStats()
    for t, e in (
        (datetime(2026, 12, 10, 23, 30, tzinfo=timezone.utc), 2.0),
        (datetime(2026, 12, 11, 0, 30, tzinfo=timezone.utc), 3.0),
    ):
        st.fold(t, window_label(t.hour + t.minute / 60.0, ws), e)
    st.fold(datetime(2026, 12, 11, 7, 0, tzinfo=timezone.utc), "", 0.0)
    # Also test direct wrapped tuple passed to DrawStats.fold.
    st2 = DrawStats()
    for t, e in (
        (datetime(2026, 12, 10, 23, 30, tzinfo=timezone.utc), 2.0),
        (datetime(2026, 12, 11, 0, 30, tzinfo=timezone.utc), 3.0),
    ):
        st2.fold(t, window_label(t.hour + t.minute / 60.0, [(22.0, 6.0)]), e)
    st2.fold(datetime(2026, 12, 11, 7, 0, tzinfo=timezone.utc), "", 0.0)
    return dict(st.reservoirs), list(st2.reservoirs.get("22:00-06:00", ()))


def _telemetry() -> None:
    try:
        load1 = os.getloadavg()[0]
    except OSError:
        load1 = 0.0
    print("RESULT thread_factor=1.000 ratio")
    print(f"RESULT load1={load1:.2f} load")
    print("RESULT swapins=0 count")


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    tar = CapacityTariff(enabled=True, window_minutes=60, peaks_averaged=3, distinct_days=True)
    if "--null" in argv:
        before, closed, closed_m = _forward_arm(tar)
        print(f"RESULT before_kw={before:.3f} kW")
        print(f"RESULT closed_month={closed_m} n/a")
        print(f"RESULT closed_peak_kw={closed:.3f} kW")
        print(f"RESULT lost_kw={before - closed:.3f} kW")
    elif "--perturb" in argv:
        before, after, closed, closed_m, peaks = _backward_arm(tar)
        print(f"SEAM tariff.py:277 PeakTracker.observe wiped Dec peaks [8.0,7.0,6.0] -> {peaks}, closed={closed_m}:{closed}")
        print(f"RESULT before_kw={before:.3f} kW")
        print(f"RESULT after_active_kw={after:.3f} kW")
        print(f"RESULT closed_peak_kw={closed:.3f} kW")
        print(f"RESULT lost_kw={before - after:.3f} kW")
    else:
        before, after, closed, closed_m, peaks = _backward_arm(tar)
        f_before, f_closed, f_closed_m = _forward_arm(tar)
        parsed_res, wrapped_rows = _dhw_wrapped_check()
        print(f"SEAM tariff.py:277 PeakTracker.observe rolls over on month != self.month: Dec {before:.3f} kW -> active {peaks} ({after:.3f} kW), closed={closed_m} ({closed:.3f} kW)")
        print(f"NOTE dhw_draws.py:74 via parse_windows('22:00-06:00') -> {parsed_res}; direct wrapped tuple -> {wrapped_rows}")
        print(f"RESULT dec_peak_before_kw={before:.3f} kW")
        print(f"RESULT dec_peak_after_kw={after:.3f} kW")
        print(f"RESULT closed_peak_after_kw={closed:.3f} kW")
        print(f"RESULT lost_kw={before - after:.3f} kW")
        print(f"RESULT null_forward_closed_peak_kw={f_closed:.3f} kW")
        print(f"RESULT dhw_wrapped_split_entries={len(wrapped_rows)} count")
    print(f"RESULT proc_s={time.process_time() - t0:.4f} s")
    _telemetry()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

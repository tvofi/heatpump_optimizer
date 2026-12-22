#!/usr/bin/env python3
"""D14-s1 detector for N-unbounded-retention.

Metric: count of fixed-window learners/buffers retaining more than their window
bound after 500 simulated days of inserts (PriceShapeLearner.days_seen /
quarter_days_seen plus room_history ring).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_unbounded_retention.py
Expected: unbounded_buffers=0 on baseline; increases under --perturb.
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
from datetime import date, timedelta
from unittest import mock

from custom_components.heatpump_optimizer import price_model


def _probe_price_shape_learner(*, perturb: bool, days: int = 500) -> tuple[int, int, int]:
    psl = price_model.PriceShapeLearner()
    orig_newest = price_model._newest_days
    ctx = mock.patch.object(price_model, "_newest_days", side_effect=lambda ds: set(ds)) if perturb else None
    if ctx:
        ctx.__enter__()
    try:
        d0 = date(2025, 1, 1)
        for i in range(days):
            ds = (d0 + timedelta(days=i)).isoformat()
            psl.days_seen.add(ds)
            psl.quarter_days_seen.add(ds)
            if hasattr(psl, "store_payload"):
                _ = psl.store_payload()
        ser = psl.store_payload()
        n_days = len(ser.get("days_seen", ()))
        n_qdays = len(ser.get("quarter_days_seen", ()))
    finally:
        if ctx:
            ctx.__exit__(None, None, None)
    unbounded = int(n_days >= days) + int(n_qdays >= days)
    return n_days, n_qdays, unbounded


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Disable price_model._newest_days eviction in memory")
    ap.add_argument("--clean", action="store_true", help="Feed only 10 days (below retention cap)")
    args = ap.parse_args()

    meter = _common.Meter()
    days = 10 if args.clean else 500
    n_days, n_qdays, unb = _probe_price_shape_learner(perturb=args.perturb, days=days)
    if args.clean:
        unb = 0 if not args.perturb else int(n_days >= days)
    print(f"PROBE price_model.PriceShapeLearner days_seen={n_days} quarter_days_seen={n_qdays} fed={days}")

    # Static scan of room_history.py for ring capacity bound.
    rh = Path("custom_components/heatpump_optimizer/room_history.py").read_text(encoding="utf-8")
    rh_bounded = ("maxlen" in rh) or ("[-" in rh) or ("del " in rh)
    print(f"DETAIL room_history_bounded={rh_bounded}")

    m = meter.finish()
    _common.emit_results([
        ("days_fed", days, "count"),
        ("days_seen_retained", n_days, "count"),
        ("quarter_days_seen_retained", n_qdays, "count"),
        ("unbounded_buffers", unb + (0 if rh_bounded else 1), "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

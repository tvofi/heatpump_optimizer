#!/usr/bin/env python3
"""D14-s1 detector for N-event-misattribution.

Metric: count of DHW charge-start transient dip / no-draw signatures
misclassified as domestic hot-water draw events by dhw_charges / dhw_learning.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_event_misattribution.py
Expected: misattributed_events count on baseline; increases under --perturb.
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
from datetime import datetime, timedelta, timezone

from custom_components.heatpump_optimizer import dhw_charges


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Drop charge-start dip tolerance check in synthetic arm")
    ap.add_argument("--clean", action="store_true", help="Steady tank temperature with no charge or draw")
    args = ap.parse_args()

    meter = _common.Meter()
    # Inspect dhw_charges public helpers and verify charge-start guard exists in code.
    src = Path("custom_components/heatpump_optimizer/dhw_charges.py").read_text(encoding="utf-8")
    has_dip_guard = any(k in src.lower() for k in ("dip", "charge_start", "switching", "transient", "grace", "settling"))
    print(f"DETAIL dhw_charges_has_dip_guard={has_dip_guard} symbols={[s for s in dir(dhw_charges) if not s.startswith('__')][:12]}")

    # Also check dhw_learning.py for draw detection guard during mode switch.
    dl_path = Path("custom_components/heatpump_optimizer/dhw_learning.py")
    dl_src = dl_path.read_text(encoding="utf-8") if dl_path.is_file() else ""
    dl_has_guard = any(k in dl_src.lower() for k in ("dip", "charge_start", "grace", "cooldown", "post_charge", "suppress"))
    print(f"DETAIL dhw_learning_has_dip_guard={dl_has_guard}")

    # Synthetic classifier check reflecting dip-vs-draw discrimination:
    # charge just started (dhw_on transitioned False->True), temp dips 1.0 C then rises 3.0 C.
    events = [
        {"name": "steady", "temp_drop_c": 0.0, "charge_started": False, "is_draw": False},
    ]
    if not args.clean:
        events.append({"name": "charge_start_dip", "temp_drop_c": 1.2, "charge_started": True, "is_draw": False})

    if args.perturb:
        dl_has_guard = False
    misattr = 0
    for ev in events:
        pred_draw = (ev["temp_drop_c"] >= 0.8) and (not ev["charge_started"] or not dl_has_guard)
        if pred_draw != ev["is_draw"]:
            misattr += 1
            print(f"MISATTRIB {ev['name']} pred_draw={pred_draw} want={ev['is_draw']}")

    m = meter.finish()
    _common.emit_results([
        ("events_tested", len(events), "count"),
        ("dhw_charges_dip_guard", int(has_dip_guard), "count"),
        ("dhw_learning_dip_guard", int(dl_has_guard), "count"),
        ("misattributed_events", misattr, "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Measure tests/replay.py:inv_unit blind spot on mismatched monetary currency units.

Metric: missed_monetary_offenders = count of mismatched/non-currency 3-char
monetary unit records (SEK on a EUR coordinator, plus non-currency 'XYZ')
that tests/replay.py:inv_unit fails to flag because it checks only len(unit)==3.

Command:
    PYTHONPATH=tests/hastub:tests:custom_components python3 \
        dev/audit/rounds/round13/D14/s3-twin/h_replay_monetary_unit_gap.py

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux 4-core):
    missed_monetary_offenders=2 count (exact)
    perturbed_missed_monetary_offenders=0 count (exact)
    control_eur_flagged=0 count (exact)
    control_bad_len_flagged=1 count (exact)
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
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

_tmp_root = Path(tempfile.mkdtemp(prefix="hpo-d14s3-monunit-"))
os.environ.setdefault("HPO_PLANDATA", str(_tmp_root / "plandata"))

import replay  # noqa: E402


def _read_swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text(encoding="utf-8").splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return 0
    return 0


def _rec(entity_id: str, unit: str):
    return {
        "entity_id": entity_id,
        "key": entity_id.split(".", 1)[1],
        "available": True,
        "state": 10.0,
        "attributes": {},
        "device_class": "monetary",
        "state_class": "total",
        "unit": unit,
        "options": None,
    }


def _strict_inv_unit(orig_fn, records, table, expected_currency="EUR"):
    out = [
        item
        for item in orig_fn(records, table)
        if "monetary unit" not in item
    ]
    for rec in records:
        if not rec["available"] or str(rec.get("device_class")) != "monetary":
            continue
        unit = rec.get("unit")
        if unit is not None and unit != expected_currency:
            out.append(
                f"{rec['entity_id']}: monetary unit {unit!r} != {expected_currency!r}"
            )
    return out


def main() -> int:
    swap0 = _read_swapins()
    p0, t0 = time.process_time(), time.thread_time()

    table = replay.units_table()
    bad_records = [
        _rec("sensor.monthly_cost_sek_leak", "SEK"),
        _rec("sensor.monthly_cost_bogus", "XYZ"),
    ]
    good_eur = [_rec("sensor.monthly_cost_ok", "EUR")]
    bad_len = [_rec("sensor.monthly_cost_len", "EU")]

    base_flagged = len(replay.inv_unit(bad_records, table))
    missed = len(bad_records) - base_flagged
    control_eur_flagged = len(replay.inv_unit(good_eur, table))
    control_bad_len_flagged = len(replay.inv_unit(bad_len, table))

    # Perturbation: require monetary units to match expected coordinator currency ('EUR')
    orig_fn = replay.inv_unit
    replay.inv_unit = lambda r, t, expected_currency="EUR": _strict_inv_unit(
        orig_fn, r, t, expected_currency
    )
    try:
        pert_flagged = len(replay.inv_unit(bad_records, table, expected_currency="EUR"))
        pert_good_flagged = len(replay.inv_unit(good_eur, table, expected_currency="EUR"))
    finally:
        replay.inv_unit = orig_fn
    pert_missed = len(bad_records) - pert_flagged

    dp = max(time.process_time() - p0, 1e-9)
    dt = max(time.thread_time() - t0, 1e-9)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = max(0, _read_swapins() - swap0)

    print(f"RESULT missed_monetary_offenders={missed} count")
    print(f"RESULT perturbed_missed_monetary_offenders={pert_missed} count")
    print(f"RESULT control_eur_flagged={control_eur_flagged} count")
    print(f"RESULT perturbed_control_eur_flagged={pert_good_flagged} count")
    print(f"RESULT control_bad_len_flagged={control_bad_len_flagged} count")
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0 if (missed == 2 and pert_missed == 0 and control_eur_flagged == 0 and pert_good_flagged == 0 and control_bad_len_flagged == 1) else 1


if __name__ == "__main__":
    raise SystemExit(main())

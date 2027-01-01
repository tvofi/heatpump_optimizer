#!/usr/bin/env python3
"""Measure tests/replay.py:inv_agreement blind spot on 'idle' while plan draws.

Metric: missed_agreement_offenders = count of #1499-shape disagreement records
(heat_pump_action state='idle' with heat_pump_on=False while plan_draws=True,
and climate hvac_action='idle' with _heat_pump_on=False while plan_draws=True)
that tests/replay.py:inv_agreement fails to flag (control: 'off' flags).

Command:
    PYTHONPATH=tests/hastub:tests:custom_components python3 \
        dev/audit/rounds/round13/D14/s3-twin/h_replay_agreement_gap.py

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux 4-core):
    missed_agreement_offenders=2 count (exact)
    perturbed_missed_agreement_offenders=0 count (exact)
    control_off_flagged=1 count (exact)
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

_tmp_root = Path(tempfile.mkdtemp(prefix="hpo-d14s3-agree-"))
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


def _rec(**kw):
    base = {
        "entity_id": "sensor.hpa",
        "key": "heat_pump_action",
        "available": True,
        "state": None,
        "attributes": {},
        "device_class": "enum",
        "state_class": None,
        "unit": None,
        "options": None,
    }
    base.update(kw)
    return base


def _strict_inv_agreement(orig_fn, records, plan_draws, plan_kw=None):
    out = list(orig_fn(records, plan_draws, plan_kw))
    for rec in records:
        if not rec["available"]:
            continue
        attrs = rec["attributes"] or {}
        if rec.get("key") == "heat_pump_action":
            if rec["state"] == "idle" and plan_draws:
                out.append(
                    f"{rec['entity_id']}: state 'idle' while the plan's "
                    "current step draws space + DHW power"
                )
        if rec["entity_id"].startswith("climate."):
            if (
                attrs.get("hvac_action") in ("idle", "off")
                and plan_draws
                and rec["state"] not in ("off", None)
            ):
                out.append(
                    f"{rec['entity_id']}: hvac_action {attrs.get('hvac_action')!r} "
                    "while the plan's current step draws space + DHW power"
                )
    return out


def main() -> int:
    swap0 = _read_swapins()
    p0, t0 = time.process_time(), time.thread_time()

    cases = [
        _rec(state="idle", attributes={"heat_pump_on": False}),
        _rec(
            entity_id="climate.x",
            key="x",
            device_class=None,
            state="auto",
            attributes={"hvac_action": "idle", "_heat_pump_on": False},
        ),
    ]
    control_off = _rec(state="off", attributes={"heat_pump_on": False})
    null_idle = _rec(state="idle", attributes={"heat_pump_on": False})

    for _ in range(200):
        base_flagged = len(replay.inv_agreement(cases, True))
        control_off_flagged = len(replay.inv_agreement([control_off], True))
        null_idle_flagged = len(replay.inv_agreement([null_idle], False))
    missed = len(cases) - base_flagged

    # Perturbation: extend inv_agreement in memory to check 'idle' and climate vs plan_draws
    orig_fn = replay.inv_agreement
    replay.inv_agreement = lambda r, pd, pk=None: _strict_inv_agreement(orig_fn, r, pd, pk)
    try:
        for _ in range(200):
            pert_flagged = len(replay.inv_agreement(cases, True))
            pert_null_flagged = len(replay.inv_agreement([null_idle], False))
    finally:
        replay.inv_agreement = orig_fn
    pert_missed = len(cases) - pert_flagged

    dp = max(time.process_time() - p0, 1e-9)
    dt = max(time.thread_time() - t0, 1e-9)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = max(0, _read_swapins() - swap0)

    print(f"RESULT missed_agreement_offenders={missed} count")
    print(f"RESULT perturbed_missed_agreement_offenders={pert_missed} count")
    print(f"RESULT control_off_flagged={control_off_flagged} count")
    print(f"RESULT null_plan_draws_false_flagged={null_idle_flagged} count")
    print(f"RESULT perturbed_null_plan_draws_false_flagged={pert_null_flagged} count")
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0 if (missed == 2 and pert_missed == 0 and control_off_flagged == 1 and null_idle_flagged == 0 and pert_null_flagged == 0) else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Measure SensorGapAdvisorSensor single-sample linear extrapolation to 30 days.

Metric: outdoor_hours_n1 = outdoor_hours passed by sensor._gap_probe_terms to
topology.rank_sensor_gaps when heat_pump_power_series holds 1 sample (30 min of
data) with outdoor_temp_entity unset; plus n1_to_n4_swing_pct comparing cycle 1
(n=1, 3.0 kW) to cycle 4 (n=4, [3.0, 0.0, 0.0, 0.0]).

Command:
    PYTHONPATH=tests/hastub:tests:custom_components python3 \
        dev/audit/rounds/round13/D14/s3-twin/h_gap_advisor_extrapolation.py

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux 4-core):
    outdoor_hours_n1=720.0 h (exact)
    outdoor_hours_n4=180.0 h (exact)
    perturbed_outdoor_hours_n1=0.0 h (with 24 h / 48-sample coverage gate)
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

import contextlib
import io
import json
import sys
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

_tmp_root = Path(tempfile.mkdtemp(prefix="hpo-d14s3-gap-extrap-"))
os.environ.setdefault("HPO_PLANDATA", str(_tmp_root / "plandata"))

import replay  # noqa: E402
from heatpump_optimizer import sensor as sensor_mod  # noqa: E402


def _read_swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text(encoding="utf-8").splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return 0
    return 0


def _measure(*, min_samples_gate: int) -> list[dict[str, object]]:
    base = json.loads((ROOT / "tests" / "replay" / "synthetic-dhw-only.json").read_text())
    base["entry"]["data"].pop("outdoor_temp_entity", None)
    base["entry"]["options"].pop("outdoor_temp_entity", None)
    t0 = datetime.fromisoformat(base["window"]["start"])
    base["window"]["end"] = (t0 + timedelta(hours=2.5)).isoformat()
    base["states"]["sensor.heat_pump_power"] = [
        [t0.isoformat(), "3.0", {"unit_of_measurement": "kW"}, None],
        [(t0 + timedelta(minutes=60)).isoformat(), "0.0", {"unit_of_measurement": "kW"}, None],
    ]

    orig_terms = sensor_mod._gap_probe_terms
    orig_sweep = replay.sweep
    captured: list[dict[str, object]] = []
    last_terms: dict[str, float] = {}

    def spy_terms(config, hp_vals, house_vals, rate):
        nonlocal last_terms
        if min_samples_gate and len(hp_vals) < min_samples_gate:
            terms = {
                "outdoor_load_kw": 0.0,
                "outdoor_hours": 0.0,
                "outdoor_price": 0.0,
                "dhw_extra_kwh": 0.0,
                "dhw_price": 0.0,
            }
        else:
            terms = orig_terms(config, hp_vals, house_vals, rate)
        last_terms = dict(terms)
        return terms

    def spy_sweep(entities, action, errors, t):
        for ent in entities:
            if isinstance(ent, sensor_mod.SensorGapAdvisorSensor):
                attrs = ent.extra_state_attributes
                out_row = next(g for g in attrs["gaps"] if g["key"] == "outdoor_temp_entity")
                hp_series = list(ent._data().get("heat_pump_power_series") or ())
                captured.append(
                    {
                        "t": t.isoformat(),
                        "n_samples": len(hp_series),
                        "outdoor_hours": float(last_terms.get("outdoor_hours", 0.0)),
                        "outdoor_sek_per_month": float(out_row["sek_per_month"]),
                    }
                )
        return orig_sweep(entities, action, errors, t)

    sensor_mod._gap_probe_terms = spy_terms
    replay.sweep = spy_sweep
    try:
        path = _tmp_root / f"no_outdoor_gate_{min_samples_gate}.json"
        path.write_text(json.dumps(base))
        with contextlib.redirect_stdout(io.StringIO()):
            replay.run_fixture(path, 30)
    finally:
        sensor_mod._gap_probe_terms = orig_terms
        replay.sweep = orig_sweep
    return captured


def main() -> int:
    swap0 = _read_swapins()
    p0, t0 = time.process_time(), time.thread_time()
    base_rows = _measure(min_samples_gate=0)
    pert_rows = _measure(min_samples_gate=48)
    dp = max(time.process_time() - p0, 1e-9)
    dt = max(time.thread_time() - t0, 1e-9)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = max(0, _read_swapins() - swap0)

    n1 = next(r for r in base_rows if r["n_samples"] == 1)
    n4 = next(r for r in base_rows if r["n_samples"] == 4)
    p1 = next(r for r in pert_rows if r["n_samples"] == 1)
    ratio = (float(n1["outdoor_sek_per_month"]) / float(n4["outdoor_sek_per_month"])) if float(n4["outdoor_sek_per_month"]) > 0 else 0.0

    for row in base_rows:
        print(f"# base {row}")
    print(f"RESULT outdoor_hours_n1={n1['outdoor_hours']:.1f} h")
    print(f"RESULT outdoor_hours_n4={n4['outdoor_hours']:.1f} h")
    print(f"RESULT outdoor_sek_n1={n1['outdoor_sek_per_month']:.2f} SEK")
    print(f"RESULT outdoor_sek_n4={n4['outdoor_sek_per_month']:.2f} SEK")
    print(f"RESULT n1_over_n4_ratio={ratio:.2f} ratio")
    print(f"RESULT perturbed_outdoor_hours_n1={p1['outdoor_hours']:.1f} h")
    print(f"RESULT perturbed_outdoor_sek_n1={p1['outdoor_sek_per_month']:.2f} SEK")
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0 if (n1["outdoor_hours"] == 720.0 and p1["outdoor_hours"] == 0.0) else 1


if __name__ == "__main__":
    raise SystemExit(main())

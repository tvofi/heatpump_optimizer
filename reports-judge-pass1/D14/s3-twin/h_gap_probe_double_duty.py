#!/usr/bin/env python3
"""Measure double-counted duty factor in SensorGapAdvisorSensor._gap_probe_terms.

Metric: duty_ratio_error = true_month_kwh / reported_month_kwh, where
true_month_kwh = mean(hp_vals) * 720.0 (equivalently mean_on_kw * 720 * duty)
and reported_month_kwh = outdoor_load_kw * outdoor_hours returned by
sensor._gap_probe_terms (sensor.py:2924-2935).

Command:
    PYTHONPATH=tests/hastub:tests:custom_components python3 \
        dev/audit/rounds/round13/D14/s3-twin/h_gap_probe_double_duty.py

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux 4-core):
    reported_month_kwh_duty25=135.0 kWh (for [3.0, 0.0, 0.0, 0.0], 25% duty)
    true_month_kwh_duty25=540.0 kWh
    understate_factor_duty25=4.00 ratio
    perturbed_understate_factor_duty25=1.00 ratio (with mean over on-samples)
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

_tmp_root = Path(tempfile.mkdtemp(prefix="hpo-d14s3-duty-"))
os.environ.setdefault("HPO_PLANDATA", str(_tmp_root / "plandata"))

from heatpump_optimizer import sensor as sensor_mod  # noqa: E402
from heatpump_optimizer import topology  # noqa: E402


def _read_swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text(encoding="utf-8").splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return 0
    return 0


def main() -> int:
    swap0 = _read_swapins()
    p0, t0 = time.process_time(), time.thread_time()

    hp_vals = [3.0, 0.0, 0.0, 0.0]  # 25% duty, true mean draw 0.75 kW -> 540 kWh/30d
    true_month_kwh = (sum(hp_vals) / len(hp_vals)) * 24.0 * 30.0
    rate = 1.5

    base_terms = sensor_mod._gap_probe_terms({}, hp_vals, [], rate)
    base_kwh = base_terms["outdoor_load_kw"] * base_terms["outdoor_hours"]
    base_sek = topology.outdoor_cop_miss_sek(
        base_terms["outdoor_load_kw"], base_terms["outdoor_hours"], rate, 3.2, 2.6
    )

    # Null control: 100% duty (duty^2 == duty == 1.0)
    full_vals = [3.0, 3.0, 3.0, 3.0]
    null_terms = sensor_mod._gap_probe_terms({}, full_vals, [], rate)
    null_kwh = null_terms["outdoor_load_kw"] * null_terms["outdoor_hours"]
    null_true = (sum(full_vals) / len(full_vals)) * 24.0 * 30.0

    # Perturbation (in-memory): average outdoor_load_kw over active (hp > 0) samples only
    orig = sensor_mod._gap_probe_terms

    def fixed_terms(config, hp, house, price):
        out = orig(config, hp, house, price)
        on = [v for v in hp if v > 0.0]
        if on:
            out["outdoor_load_kw"] = sum(on) / len(on)
        return out

    sensor_mod._gap_probe_terms = fixed_terms
    try:
        pert_terms = sensor_mod._gap_probe_terms({}, hp_vals, [], rate)
    finally:
        sensor_mod._gap_probe_terms = orig

    pert_kwh = pert_terms["outdoor_load_kw"] * pert_terms["outdoor_hours"]
    pert_sek = topology.outdoor_cop_miss_sek(
        pert_terms["outdoor_load_kw"], pert_terms["outdoor_hours"], rate, 3.2, 2.6
    )

    dp = max(time.process_time() - p0, 1e-9)
    dt = max(time.thread_time() - t0, 1e-9)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = max(0, _read_swapins() - swap0)

    print(f"RESULT true_month_kwh_duty25={true_month_kwh:.1f} kWh")
    print(f"RESULT reported_month_kwh_duty25={base_kwh:.1f} kWh")
    print(f"RESULT understate_factor_duty25={true_month_kwh / base_kwh:.2f} ratio")
    print(f"RESULT reported_sek_duty25={base_sek:.2f} SEK")
    print(f"RESULT perturbed_month_kwh_duty25={pert_kwh:.1f} kWh")
    print(f"RESULT perturbed_understate_factor_duty25={true_month_kwh / pert_kwh:.2f} ratio")
    print(f"RESULT perturbed_sek_duty25={pert_sek:.2f} SEK")
    print(f"RESULT null_100pct_duty_factor={null_true / null_kwh:.2f} ratio")
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0 if (abs(true_month_kwh / base_kwh - 4.0) < 1e-9 and abs(true_month_kwh / pert_kwh - 1.0) < 1e-9) else 1


if __name__ == "__main__":
    raise SystemExit(main())

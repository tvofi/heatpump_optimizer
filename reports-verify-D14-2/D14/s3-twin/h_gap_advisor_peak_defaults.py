#!/usr/bin/env python3
"""Measure SensorGapAdvisorSensor fallback peak price and hardcoded dt_hours.

Metrics:
  1. phantom_peak_cost_eur: house_power_entity monthly cost reported by
     SensorGapAdvisorSensor on a EUR install with peak_tariff_enabled=False
     and peak_tariff_price_per_kw=0.0 when house_power_series=[5.0] and
     heat_pump_power_series=[3.0] (sensor.py:2974).
  2. dt_hours_underestimate_sek: true 60-min peak cost (dt=0.50 on 30-min
     samples [10, 10, 0, 0]) minus topology.rank_sensor_gaps's hardcoded
     dt_hours=0.25 output (topology.py:1340).

Command:
    PYTHONPATH=tests/hastub:tests:custom_components python3 \
        dev/audit/rounds/round13/D14/s3-twin/h_gap_advisor_peak_defaults.py

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux 4-core):
    phantom_peak_cost_eur=30.0 EUR (exact)
    perturbed_phantom_peak_cost_eur=0.0 EUR (exact)
    dt_hours_underestimate_sek=75.0 SEK (exact)
    perturbed_dt_hours_underestimate_sek=0.0 SEK (exact)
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

import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

_tmp_root = Path(tempfile.mkdtemp(prefix="hpo-d14s3-gap-peak-"))
os.environ.setdefault("HPO_PLANDATA", str(_tmp_root / "plandata"))

from harness import FakeEntry, FakeHass  # noqa: E402
from heatpump_optimizer import coordinator as cm, sensor as sensor_mod, topology  # noqa: E402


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

    src = json.loads((ROOT / "tests" / "replay" / "synthetic-dhw-only.json").read_text())
    ed = dict(src["entry"]["data"])
    eo = dict(src["entry"]["options"])
    eo.update({"peak_tariff_enabled": False, "peak_tariff_price_per_kw": 0.0, "optimization_interval": 30})
    hass = FakeHass()
    hass.config.currency = "EUR"
    entry = FakeEntry(data=ed, options=eo)
    coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord.data = {
        "heat_pump_power_series": [3.0],
        "house_power_series": [5.0],
        "peak_tariff": {},
        "recent_kwh_price": 0.20,
        "current_price": 0.20,
    }
    gs = sensor_mod.SensorGapAdvisorSensor(coord, entry)
    base_val = float(gs.native_value or 0.0)
    base_unit = gs.native_unit_of_measurement

    # Perturbation 1: gate peak_price on peak_tariff.get("enabled") and preserve explicit 0.0
    orig_rank = topology.rank_sensor_gaps

    def fixed_rank(*args, **kwargs):
        if not coord.data.get("peak_tariff"):
            kwargs["peak_price"] = 0.0
        return orig_rank(*args, **kwargs)

    topology.rank_sensor_gaps = fixed_rank
    try:
        pert_val = float(gs.native_value or 0.0)
    finally:
        topology.rank_sensor_gaps = orig_rank

    # Measure 2: hardcoded dt_hours=0.25 in rank_sensor_gaps / peak_miss_sek
    house_30m = [10.0, 10.0, 0.0, 0.0]
    hp_30m = [0.0, 0.0, 0.0, 0.0]
    base_row = next(
        g
        for g in topology.rank_sensor_gaps(
            {}, house_kw=house_30m, hp_kw=hp_30m, peak_price=45.0, peak_window=60, peak_count=3
        )
        if g["key"] == "house_power_entity"
    )
    true_30m = topology.peak_miss_sek(house_30m, hp_30m, 45.0, 60, dt_hours=0.50, count=3)
    dt_gap = true_30m - float(base_row["sek_per_month"])

    orig_pm = topology.peak_miss_sek

    def pm_30m(house_kw, hp_kw, price_per_kw, window_minutes, dt_hours=0.50, count=3):
        return orig_pm(house_kw, hp_kw, price_per_kw, window_minutes, dt_hours=0.50, count=count)

    topology.peak_miss_sek = pm_30m
    try:
        pert_row = next(
            g
            for g in topology.rank_sensor_gaps(
                {}, house_kw=house_30m, hp_kw=hp_30m, peak_price=45.0, peak_window=60, peak_count=3
            )
            if g["key"] == "house_power_entity"
        )
    finally:
        topology.peak_miss_sek = orig_pm
    pert_dt_gap = true_30m - float(pert_row["sek_per_month"])

    dp = max(time.process_time() - p0, 1e-9)
    dt = max(time.thread_time() - t0, 1e-9)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = max(0, _read_swapins() - swap0)

    print(f"# sensor_unit={base_unit}")
    print(f"RESULT phantom_peak_cost_eur={base_val:.1f} {base_unit}")
    print(f"RESULT perturbed_phantom_peak_cost_eur={pert_val:.1f} {base_unit}")
    print(f"RESULT peak_miss_dt025_sek={float(base_row['sek_per_month']):.1f} SEK")
    print(f"RESULT peak_miss_dt050_sek={true_30m:.1f} SEK")
    print(f"RESULT dt_hours_underestimate_sek={dt_gap:.1f} SEK")
    print(f"RESULT perturbed_dt_hours_underestimate_sek={pert_dt_gap:.1f} SEK")
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0 if (base_val == 30.0 and pert_val == 0.0 and dt_gap == 75.0 and pert_dt_gap == 0.0) else 1


if __name__ == "__main__":
    raise SystemExit(main())

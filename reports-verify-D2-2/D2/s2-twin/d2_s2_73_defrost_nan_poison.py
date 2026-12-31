"""D2-s2-73: accuracy.delivered_ratio and DefrostDerate.observe pass NaN, permanently poisoning compute_cop and _batch_cop.

Metric: count of non-finite COP outputs after delivered_ratio -> DefrostDerate.observe -> valid recovery observation.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s2-twin/d2_s2_73_defrost_nan_poison.py
Expected: poisoned_cop_control=0, poisoned_cop_perturbed=2 (scalar + batch, exact).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64
"""
from __future__ import annotations

import math
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

_ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(_ROOT / "custom_components"))

import numpy as np
from heatpump_optimizer import defrost
from heatpump_optimizer.accuracy import AccuracySample, delivered_ratio
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters


def _run(predicted_power_kw: float) -> tuple[int, float, float, float, int]:
    d = defrost.DefrostDerate()
    calls = 0
    orig = defrost.DefrostDerate.observe

    def spy(self, *args, **kwargs):
        nonlocal calls
        calls += 1
        return orig(self, *args, **kwargs)

    sample = AccuracySample(
        when=datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc),
        predicted_temp=21.0,
        actual_temp=21.0,
        predicted_power_kw=predicted_power_kw,
        actual_power_kw=2.0,
        outdoor_temp=1.0,
        humidity=85.0,
    )
    ratio = delivered_ratio(sample)
    with patch.object(defrost.DefrostDerate, "observe", spy):
        assert ratio is not None
        d.observe(1.0, 85.0, ratio)
        d.observe(1.0, 85.0, 0.85)  # valid subsequent observation cannot heal NaN
    m = ThermalModel(ThermalParameters(cop_nominal=3.5, defrost_derate=d, ambient_humidity=85.0))
    c_scalar = float(m.compute_cop(1.0, 85.0))
    c_batch = float(np.asarray(m._batch_cop(1.0, 85.0, np.array([35.0]), False)).reshape(-1)[0])
    bad = int(not math.isfinite(c_scalar)) + int(not math.isfinite(c_batch))
    return bad, d.factors[2][1], c_scalar, c_batch, calls


def main() -> None:
    bad_ctrl, f_ctrl, cs_ctrl, cb_ctrl, calls_ctrl = _run(2.0)
    bad_nan, f_nan, cs_nan, cb_nan, calls_nan = _run(float("nan"))

    # Sibling NaN folding in _bucket and _interp_position
    d_probe = defrost.DefrostDerate()
    b_nan_out = d_probe._bucket(float("nan"), 85.0)
    b_nan_hum = d_probe._bucket(1.0, float("nan"))
    for _ in range(10):
        d_probe.observe(1.0, 85.0, 0.70)
    f_direct_nan = d_probe.factor(1.0, float("nan"))
    f_humid_ctr = d_probe.factor(1.0, 85.5)

    load1 = os.getloadavg()[0]
    swapins = 0
    vmstat = Path("/proc/vmstat")
    if vmstat.exists():
        for line in vmstat.read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break

    print(f"INFO ctrl=(factor={f_ctrl:.4f},scalar={cs_ctrl:.4f},batch={cb_ctrl:.4f},calls={calls_ctrl}) nan=(factor={f_nan},scalar={cs_nan},batch={cb_nan},calls={calls_nan})")
    print(f"INFO bucket_nan_out={b_nan_out} bucket_nan_hum={b_nan_hum} direct_factor_nan_hum={f_direct_nan:.6f} humid_center={f_humid_ctr:.6f}")
    print(f"RESULT poisoned_cop_control={bad_ctrl} count")
    print(f"RESULT poisoned_cop_perturbed={bad_nan} count")
    print("RESULT thread_factor=1.0 ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()

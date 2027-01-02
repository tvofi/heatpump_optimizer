"""D2-s2-78: flow_lift.FlowCurveBias.observe rejects supplies above FLOW_SUPPLY_MAX_C but has no lower bound.

Metric: accepted sample count and resulting bias_k (K) when observing an unphysical supply temperature.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s2-twin/d2_s2_78_flow_curve_bias_lower_bound.py
Expected: samples_high_rejected=0, samples_low_accepted=1, bias_low_k=-15.0 (exact).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from unittest.mock import patch

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

_ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(_ROOT / "custom_components"))

from heatpump_optimizer.flow_lift import FlowCurveBias
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters


def _run(measured_supply: float, curve_supply: float = 25.0) -> tuple[int, float, int]:
    fb = FlowCurveBias()
    calls = 0
    orig = FlowCurveBias.observe

    def spy(self, *args, **kwargs):
        nonlocal calls
        calls += 1
        return orig(self, *args, **kwargs)

    with patch.object(FlowCurveBias, "observe", spy):
        fb.observe(measured_supply, curve_supply)
    return fb.samples, fb.bias_k, calls


def main() -> None:
    s_hi, b_hi, c_hi = _run(80.0, 25.0)
    s_lo, b_lo, c_lo = _run(-10.0, 25.0)

    # Show COP impact on a cold-climate house whose weather-curve supply exceeds 35 C at -20 C
    m_base = ThermalModel(
        ThermalParameters(
            cop_nominal=3.5, flow_curve_cop=True, flow_curve_bias=0.0,
            heat_loss_coefficient=0.4, flow_curve_indoor_target=22.0, cop_flow_reference_temp=35.0,
        )
    )
    m_bias = ThermalModel(
        ThermalParameters(
            cop_nominal=3.5, flow_curve_cop=True, flow_curve_bias=b_lo,
            heat_loss_coefficient=0.4, flow_curve_indoor_target=22.0, cop_flow_reference_temp=35.0,
        )
    )
    cop_base = m_base.compute_cop(-20.0)
    cop_bias = m_bias.compute_cop(-20.0)

    load1 = os.getloadavg()[0]
    swapins = 0
    vmstat = Path("/proc/vmstat")
    if vmstat.exists():
        for line in vmstat.read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break

    print(f"INFO spy_calls=({c_hi},{c_lo}) curve_base={m_base.curve_flow_temp(-20.0)} curve_bias={m_bias.curve_flow_temp(-20.0)} cop_base={cop_base:.4f} cop_bias={cop_bias:.4f}")
    print(f"RESULT samples_high_rejected={s_hi} count")
    print(f"RESULT samples_low_accepted={s_lo} count")
    print(f"RESULT bias_high_k={b_hi:.2f} K")
    print(f"RESULT bias_low_k={b_lo:.2f} K")
    print(f"RESULT cop_delta_at_minus20={cop_bias - cop_base:.4f} cop")
    print("RESULT thread_factor=1.0 ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()

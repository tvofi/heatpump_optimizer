"""D2-s2-71: cop_law.map_cop bilinear interpolation and edge clamping exceed Carnot; _grid_refusal accepts non-monotone grids.

Metric: ratio of map_cop(outdoor, supply) to carnot_cop(supply, outdoor) for a map accepted by cop_law.parse_map.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s2-twin/d2_s2_71_cop_map_carnot.py
Expected: clamped_eta_control <= 1.0, clamped_eta_perturbed=1.2631 (±0.001), inside_eta=1.1736 (±0.001), non_monotone_accepted=1.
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

from heatpump_optimizer import cop_law
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters


def _measure(map_text: str, outdoor_c: float, supply_c: float, cop_scale: float = 1.0) -> tuple[float, float, float, int]:
    calls = 0
    orig = cop_law.map_cop

    def spy(*args, **kwargs):
        nonlocal calls
        calls += 1
        return orig(*args, **kwargs)

    cmap = cop_law.parse_map(map_text)
    assert cmap is not None
    m = ThermalModel(ThermalParameters(cop_map=cmap, cop_scale=cop_scale, cop_flow_carnot=True))
    with patch.object(cop_law, "map_cop", side_effect=spy):
        cop = m.compute_cop(outdoor_c, flow_temp=supply_c)
    car = cop_law.carnot_cop(supply_c, outdoor_c)
    return cop, car, cop / car, calls


def main() -> None:
    # Control: conservative map whose interior chord stays below Carnot
    ctrl_text = "-20 20\n20 3.0 5.0\n80 1.5 2.5"
    # Perturbation: every knot satisfies v <= carnot_cop(s, o) so _grid_refusal accepts it,
    # yet convex chord between s=20 and s=80 exceeds Carnot at s=45.5 and outdoor clamp worsens it.
    tangent_text = "-20 20\n20 7.32 9.99\n80 3.53 5.88"
    # Realistic map (every knot <= 0.65 * Carnot) scaled by COP_SCALE_MAX = 1.6
    real_text = "-15 7\n35 3.8 7.1\n55 2.7 4.4"
    # Non-monotone map (COP drops as outdoor rises and rises as supply rises)
    nonmono_text = "-10 10\n35 4.0 2.0\n55 5.0 3.0"

    _, _, eta_ctrl, c_ctrl = _measure(ctrl_text, -25.0, 45.5)
    cop_in, car_in, eta_in, _ = _measure(tangent_text, -20.0, 45.5)
    cop_cl, car_cl, eta_cl, c_cl = _measure(tangent_text, -25.0, 45.5)
    cop_sc, car_sc, eta_sc, _ = _measure(real_text, 7.0, 35.0, cop_scale=1.6)
    nonmono_map = cop_law.parse_map(nonmono_text)
    nonmono_accepted = 1 if nonmono_map is not None else 0

    load1 = os.getloadavg()[0]
    swapins = 0
    vmstat = Path("/proc/vmstat")
    if vmstat.exists():
        for line in vmstat.read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break

    print(f"INFO spy_calls=({c_ctrl},{c_cl}) inside=(-20,45.5):{cop_in:.5f}/{car_in:.5f} clamped=(-25,45.5):{cop_cl:.5f}/{car_cl:.5f} scaled={cop_sc:.5f}/{car_sc:.5f}")
    print(f"RESULT eta_control={eta_ctrl:.4f} ratio")
    print(f"RESULT eta_inside={eta_in:.4f} ratio")
    print(f"RESULT eta_clamped={eta_cl:.4f} ratio")
    print(f"RESULT eta_scaled_max={eta_sc:.4f} ratio")
    print(f"RESULT non_monotone_accepted={nonmono_accepted} count")
    print("RESULT thread_factor=1.0 ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()

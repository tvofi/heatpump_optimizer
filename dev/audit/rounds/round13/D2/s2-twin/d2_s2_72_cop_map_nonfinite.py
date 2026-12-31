"""D2-s2-72: cop_law.map_cop returns NaN on outdoor=NaN or flow=inf, bypassing the resistive 1.0 floor.

Metric: count of non-finite COP outputs across probes (outdoor=NaN, flow=40) and (outdoor=7, flow=inf).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s2-twin/d2_s2_72_cop_map_nonfinite.py
Expected: nonfinite_nameplate=0, nonfinite_map=2 (exact).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64
"""
from __future__ import annotations

import math
import os
import sys
import warnings
from pathlib import Path
from unittest.mock import patch

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

_ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(_ROOT / "custom_components"))

from heatpump_optimizer import cop_law
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters


def _run(cmap: cop_law.CopMap | None) -> tuple[int, list[float], int]:
    calls = 0
    orig = cop_law.priced

    def spy(*args, **kwargs):
        nonlocal calls
        calls += 1
        return orig(*args, **kwargs)

    m = ThermalModel(ThermalParameters(cop_nominal=3.5, cop_map=cmap, cop_flow_carnot=True))
    outs: list[float] = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        with patch.object(cop_law, "priced", side_effect=spy):
            outs.append(float(m.compute_cop(float("nan"), flow_temp=40.0)))
            outs.append(float(m.compute_cop(7.0, flow_temp=float("inf"))))
    return sum(1 for v in outs if not math.isfinite(v)), outs, calls


def main() -> None:
    cmap = cop_law.parse_map("-15 7\n35 2.7 4.8\n55 1.8 2.9")
    assert cmap is not None
    nf_nom, vals_nom, _ = _run(None)
    nf_map, vals_map, spy_calls = _run(cmap)

    load1 = os.getloadavg()[0]
    swapins = 0
    vmstat = Path("/proc/vmstat")
    if vmstat.exists():
        for line in vmstat.read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break

    print(f"INFO nameplate={vals_nom} map={vals_map} cop_law_priced_calls={spy_calls}")
    print(f"RESULT nonfinite_nameplate={nf_nom} count")
    print(f"RESULT nonfinite_map={nf_map} count")
    print("RESULT thread_factor=1.0 ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()

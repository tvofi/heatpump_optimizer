"""D2-s2-76: thermal_learning._fold_capacity bakes humid defrost derate into capacity_envelope, shrinking dry-air ceiling.

Metric: drop below nameplate 6.0 kW electrical ceiling (kW) emitted by coordinator._capacity_caps after humid frosting fold.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s2-twin/d2_s2_76_capacity_envelope_defrost.py
Expected: cap_drop_humid_kw=0.0 (±1e-4), cap_drop_dry_pl0_kw=1.1182 (±0.02), cap_drop_dry_pl25_kw > cap_drop_dry_pl0_kw.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64
"""
from __future__ import annotations

import os
import sys
from dataclasses import replace as dc_replace
from pathlib import Path
from unittest.mock import patch

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

_ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(_ROOT / "tests"))
sys.path.insert(0, str(_ROOT / "custom_components"))

import numpy as np
import profiles
from harness import FakeEntry, FakeHass
from heatpump_optimizer import defrost
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.thermal_model import ThermalModel, ThermalState, delivered_heat_kw


def _run(partload: float) -> tuple[float, float, float, float, int]:
    cfg = profiles.house(
        capacity_curve_enabled=True,
        heat_pump_min_power=1.0,
        heat_pump_max_power=6.0,
        heat_pump_cop_partload_derate=partload,
    )
    coord = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data=cfg))
    p = coord._thermal_params
    p.ambient_humidity = 85.0
    d = defrost.DefrostDerate()
    for _ in range(20):
        d.observe_duty(1.0, 85.0, 0.20, 2)
    p.defrost_derate = d
    m = ThermalModel(p)
    coord._thermal_model = m
    state = ThermalState(outdoor_temperature=1.0, buffer_tank_temperature=35.0)
    cop_real = m.compute_cop(1.0, humidity=85.0)
    q_real = float(delivered_heat_kw(p, cop_real, 6.0))
    coord._learned._ports = dc_replace(
        coord._learned._ports,
        state=lambda s=state: s,
        params=lambda pp=p: pp,
        model=lambda mm=m: mm,
        measured_power=lambda: 6.0,
        commanded_power=lambda: 6.0,
    )
    calls = 0
    orig = coord._learned._fold_capacity

    def spy(*args, **kwargs):
        nonlocal calls
        calls += 1
        return orig(*args, **kwargs)

    with patch.object(coord._learned, "_fold_capacity", side_effect=spy):
        coord._learned._fold_capacity(q_real / 6.0, q_real)
    bucket = int(np.floor(1.0 / 3.0))
    coord._learned.capacity_envelope[bucket][1] = 10
    caps_hum = coord._capacity_caps(np.array([1.0]), np.array([85.0]), m, None)
    caps_dry = coord._capacity_caps(np.array([1.0]), np.array([35.0]), m, None)
    cap_hum = 6.0 if caps_hum is None else float(caps_hum[0])
    cap_dry = 6.0 if caps_dry is None else float(caps_dry[0])
    return 6.0 - cap_hum, 6.0 - cap_dry, cap_dry, float(coord._learned.capacity_envelope[bucket][0]), calls


def main() -> None:
    drop_h0, drop_d0, cap_d0, stored0, calls0 = _run(0.0)
    drop_h25, drop_d25, cap_d25, stored25, _ = _run(0.25)

    load1 = os.getloadavg()[0]
    swapins = 0
    vmstat = Path("/proc/vmstat")
    if vmstat.exists():
        for line in vmstat.read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break

    print(f"INFO spy_calls={calls0} pl0=(stored={stored0:.3f},cap_dry={cap_d0:.4f}) pl25=(stored={stored25:.3f},cap_dry={cap_d25:.4f})")
    print(f"RESULT cap_drop_humid_kw={drop_h0:.4f} kW")
    print(f"RESULT cap_drop_dry_pl0_kw={drop_d0:.4f} kW")
    print(f"RESULT cap_drop_dry_pl25_kw={drop_d25:.4f} kW")
    print("RESULT thread_factor=1.0 ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()

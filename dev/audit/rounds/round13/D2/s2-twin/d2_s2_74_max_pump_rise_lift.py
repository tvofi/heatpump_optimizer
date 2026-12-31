"""D2-s2-74: coordinator._max_pump_rise omits flow_temp/marginal_cop/taper for DHW and throttled buffer tanks.

Metric: ratio of _max_pump_rise(tank) to marginal_cop-derived rise rate (C/h), plus ExternalHeatDetector active flag.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s2-twin/d2_s2_74_max_pump_rise_lift.py
Expected: dhw_55_ratio=1.6098 (±0.005), dhw_65_ratio=1.8877 (±0.005), buf_55_ratio=1.6098 (±0.005), detected_bug=0, detected_fixed=1.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

_ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(_ROOT / "tests"))
sys.path.insert(0, str(_ROOT / "custom_components"))

import profiles
from harness import FakeEntry, FakeHass
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.external_heat import (
    ExternalHeatConfig,
    ExternalHeatDetector,
    ExternalHeatObservation,
)
from heatpump_optimizer.thermal_model import ThermalState, delivered_heat_kw


def _probe_rise(mixing_valve_mode: str, tank: str, tank_temp: float) -> tuple[float, float, int]:
    cfg = profiles.house(
        mixing_valve_mode=mixing_valve_mode,
        buffer_tank_volume=200.0,
        dhw_tank_volume=200.0,
        heat_pump_max_power=6.0,
    )
    coord = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data=cfg))
    coord._current_state = ThermalState(
        outdoor_temperature=7.0, buffer_tank_temperature=tank_temp, dhw_temperature=tank_temp,
    )
    calls = 0
    orig = coord._max_pump_rise

    def spy(t_name: str):
        nonlocal calls
        calls += 1
        return orig(t_name)

    with patch.object(coord, "_max_pump_rise", side_effect=spy):
        reported = float(coord._max_pump_rise(tank))
    p = coord._thermal_params
    m = coord._thermal_model
    cop_true = m.marginal_cop(7.0, tank, tank_temp)
    cap = p.dhw_store.capacity_kwh_per_c if tank == "dhw" else p.buffer_tank_thermal_mass
    true_rise = float(delivered_heat_kw(p, max(cop_true, 1.0), p.max_electrical_power)) / cap
    return reported, true_rise, calls


def _detect(max_rise_c_per_h: float, observed_rise_c_per_h: float) -> int:
    det = ExternalHeatDetector(
        ExternalHeatConfig(enabled=True, confirm_samples=1, min_rise_c_per_h=1.5, capacity_margin=1.6)
    )
    t0 = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc)
    t1 = datetime(2026, 1, 10, 12, 15, tzinfo=timezone.utc)
    det.update(ExternalHeatObservation(now=t0, buffer_temp=40.0, measured_power_kw=4.0, buffer_max_rise_c_per_h=max_rise_c_per_h))
    st = det.update(ExternalHeatObservation(now=t1, buffer_temp=40.0 + observed_rise_c_per_h * 0.25, measured_power_kw=4.0, buffer_max_rise_c_per_h=max_rise_c_per_h))
    return 1 if st.active else 0


def main() -> None:
    dhw55_rep, dhw55_true, c1 = _probe_rise("none", "dhw", 55.0)
    dhw65_rep, dhw65_true, _ = _probe_rise("none", "dhw", 65.0)
    buf55_rep, buf55_true, _ = _probe_rise("smart_read", "buffer", 55.0)

    # Real external heat source producing 1.15x the true 1.6x capacity-margin threshold
    rise_obs = 1.6 * buf55_true * 1.15
    det_bug = _detect(buf55_rep, rise_obs)
    det_fix = _detect(buf55_true, rise_obs)

    load1 = os.getloadavg()[0]
    swapins = 0
    vmstat = Path("/proc/vmstat")
    if vmstat.exists():
        for line in vmstat.read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break

    print(f"INFO spy_calls={c1} dhw55={dhw55_rep:.3f}/{dhw55_true:.3f} dhw65={dhw65_rep:.3f}/{dhw65_true:.3f} buf55={buf55_rep:.3f}/{buf55_true:.3f} rise_obs={rise_obs:.2f}")
    print(f"RESULT dhw_55_ratio={dhw55_rep / dhw55_true:.4f} ratio")
    print(f"RESULT dhw_65_ratio={dhw65_rep / dhw65_true:.4f} ratio")
    print(f"RESULT buf_55_ratio={buf55_rep / buf55_true:.4f} ratio")
    print(f"RESULT detected_bug={det_bug} count")
    print(f"RESULT detected_fixed={det_fix} count")
    print("RESULT thread_factor=1.0 ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()

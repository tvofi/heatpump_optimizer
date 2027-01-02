"""D2-s2-75: coordinator._interval_space_power converts resistive element heat using plain compute_cop without valve lift or partload_derate.

Metric: absolute error (kW electrical) between _interval_space_power and exact compressor-equivalent draw for (3.0 kW comp + 1.0 kW element).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s2-twin/d2_s2_75_interval_space_power_element.py
Expected: abs_err_control=0.0000 (±1e-4), abs_err_perturbed=0.3549 (±0.005) kW (replayed thermal error 0.5430 kW).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64
"""
from __future__ import annotations

import dataclasses
import os
import sys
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
from heatpump_optimizer.thermal_model import ThermalState, delivered_heat_kw, power_for_heat_kw


def _measure(mixing_valve_mode: str, partload: float, elem_kw: float) -> tuple[float, float, float, float, int]:
    comp_kw = 3.0
    cfg = profiles.house(
        mixing_valve_mode=mixing_valve_mode,
        heat_pump_power_entity="sensor.pw",
        heat_pump_min_power=1.0,
        heat_pump_max_power=6.0,
        heat_pump_cop_partload_derate=partload,
    )
    coord = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data=cfg))
    coord._current_state = ThermalState(outdoor_temperature=7.0, buffer_tank_temperature=55.0)
    coord._measured_power = comp_kw + elem_kw
    coord._pump_signals = dataclasses.replace(
        coord._pump_signals,
        electric_heat=dataclasses.replace(coord._pump_signals.electric_heat, backup_heater=True),
    )
    calls = 0
    orig = coord._interval_space_power

    def spy():
        nonlocal calls
        calls += 1
        return orig()

    with patch.object(coord, "_commanded_split", return_value=(comp_kw, 0.0)), patch.object(
        coord, "_interval_space_power", side_effect=spy
    ):
        got = coord._interval_space_power()
    assert got is not None
    p = coord._thermal_params
    m = coord._thermal_model
    cop_eff = (
        m.marginal_cop(7.0, "buffer", 55.0, humidity=p.ambient_humidity)
        if mixing_valve_mode == "smart_read"
        else m.compute_cop(7.0, humidity=p.ambient_humidity)
    )
    q_true = float(delivered_heat_kw(p, cop_eff, comp_kw)) + elem_kw
    true_equiv = float(power_for_heat_kw(p, cop_eff, q_true))
    q_got = float(delivered_heat_kw(p, cop_eff, got))
    return float(got), true_equiv, abs(float(got) - true_equiv), abs(q_got - q_true), calls


def main() -> None:
    got_c, true_c, err_c, qerr_c, c_calls = _measure("none", 0.0, 1.0)
    got_p, true_p, err_p, qerr_p, p_calls = _measure("smart_read", 0.25, 1.0)
    got_v, true_v, err_v, qerr_v, _ = _measure("smart_read", 0.0, 1.0)
    got_l, true_l, err_l, qerr_l, _ = _measure("smart_read", 0.25, 3.0)

    load1 = os.getloadavg()[0]
    swapins = 0
    vmstat = Path("/proc/vmstat")
    if vmstat.exists():
        for line in vmstat.read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break

    print(f"INFO spy_calls=({c_calls},{p_calls}) ctrl={got_c:.4f}/{true_c:.4f}(qerr={qerr_c:.4f}) valve_only={got_v:.4f}/{true_v:.4f}(qerr={qerr_v:.4f}) pert={got_p:.4f}/{true_p:.4f}(qerr={qerr_p:.4f}) elem3kw={got_l:.4f}/{true_l:.4f}(qerr={qerr_l:.4f})")
    print(f"RESULT abs_err_control={err_c:.4f} kW")
    print(f"RESULT abs_err_perturbed={err_p:.4f} kW")
    print(f"RESULT thermal_err_perturbed={qerr_p:.4f} kW")
    print(f"RESULT abs_err_3kw_element={err_l:.4f} kW")
    print("RESULT thread_factor=1.0 ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()

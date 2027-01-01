"""D2-s2-77: quiet_windows.measured_ceiling_kw omits on_threshold_kw check on its compressor-frequency fallback branch.

Metric: silent_cap_kw (kW) returned for a standby draw of 0.3 kW equivalent (power entity vs 5 Hz / 100 Hz * 6.0 kW).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s2-twin/d2_s2_77_quiet_windows_hz_standby.py
Expected: silent_cap_power_kw=0.0, silent_cap_hz_kw=3.6000 (exact).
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

from heatpump_optimizer import quiet_windows


class _State:
    def __init__(self, state: str, attrs: dict | None = None) -> None:
        self.state = state
        self.attributes = attrs or {}


def _run(use_power_entity: bool) -> tuple[float | None, float | None, int]:
    states = {
        "binary_sensor.cap": _State("on"),
        "sensor.pwr": _State("0.3", {"unit_of_measurement": "kW"}),
        "sensor.hz": _State("5", {"unit_of_measurement": "Hz"}),
    }
    cfg: dict = {
        "heat_pump_capacity_limited_entity": "binary_sensor.cap",
        "compressor_freq_sensor": "sensor.hz",
        "compressor_freq_min_hz": 20.0,
        "compressor_freq_max_hz": 100.0,
        "heat_pump_max_power": 6.0,
        "heat_pump_min_power": 1.0,
    }
    if use_power_entity:
        cfg["heat_pump_power_entity"] = "sensor.pwr"
    calls = 0
    orig = quiet_windows.measured_ceiling_kw

    def spy(*args, **kwargs):
        nonlocal calls
        calls += 1
        return orig(*args, **kwargs)

    with patch.object(quiet_windows, "measured_ceiling_kw", side_effect=spy):
        meas = quiet_windows.measured_ceiling_kw(cfg, states.get, 6.0)
        cap = quiet_windows.silent_cap_kw(cfg, states.get, 6.0)
    return meas, cap, calls


def main() -> None:
    # Note: with power_entity=0.3 kW (< on_threshold_kw=0.5 kW), power branch returns None
    # and falls through to hz=5 Hz, so compare pure power-only vs hz-only!
    states_pwr = {
        "binary_sensor.cap": _State("on"),
        "sensor.pwr": _State("0.3", {"unit_of_measurement": "kW"}),
    }
    cfg_pwr = {
        "heat_pump_capacity_limited_entity": "binary_sensor.cap",
        "heat_pump_power_entity": "sensor.pwr",
        "heat_pump_max_power": 6.0,
        "heat_pump_min_power": 1.0,
    }
    meas_p = quiet_windows.measured_ceiling_kw(cfg_pwr, states_pwr.get, 6.0)
    cap_p = quiet_windows.silent_cap_kw(cfg_pwr, states_pwr.get, 6.0)
    meas_h, cap_h, calls_h = _run(use_power_entity=False)

    load1 = os.getloadavg()[0]
    swapins = 0
    vmstat = Path("/proc/vmstat")
    if vmstat.exists():
        for line in vmstat.read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break

    print(f"INFO spy_calls={calls_h} power_only=(meas={meas_p},cap={cap_p}) hz_fallback=(meas={meas_h},cap={cap_h})")
    print(f"RESULT silent_cap_power_kw={0.0 if cap_p is None else cap_p:.4f} kW")
    print(f"RESULT silent_cap_hz_kw={0.0 if cap_h is None else cap_h:.4f} kW")
    print("RESULT thread_factor=1.0 ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()

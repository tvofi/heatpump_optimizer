#!/usr/bin/env python3
"""D8-s1-71 harness: ObservedCOPSensor._modelled_cop diverges from CurrentCOPSensor
when reading_ok["outdoor_temperature"] is False (missing or stale outdoor thermometer).

Metric: cop_gap = round(observed_cop.attrs["modelled_cop"] - current_cop.native_value, 4) (dimensionless COP)
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1-twin/h71_observed_modelled_cop.py
Expected: cop_gap_missing=0.87, cop_gap_stale=1.49, cop_gap_perturbed=1.75, cop_gap_null=0.00 (tolerance: exact)
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64 4-vcpu Python 3.14.7 numpy 2.5.5 scipy 1.18.1 meteorjson 3.13.0
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import resource
import sys
import time
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from golden import SCENARIO_ZONE, START  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const, sensor  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.entity import effective_outdoor, payload_number  # noqa: E402


def _measure(forecast_c: float, *, reading_ok: bool, raw_outdoor: float) -> tuple[float, float, float, float]:
    t0 = START.replace(tzinfo=SCENARIO_ZONE)
    hass = FakeHass({
        "sensor.hp_power": FakeState("1500", attributes={"unit_of_measurement": "W"}, last_updated=t0),
    })
    entry = FakeEntry(data={
        "tibber_token": "x",
        "weather_entity": "weather.home",
        const.CONF_POWER_ENTITY: "sensor.hp_power",
    })
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    coord._prices = [{"total": 1.0, "starts_at": (START + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(24)]
    coord._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": forecast_c, "wind_speed": 2.0, "precipitation": 0.0, "humidity": 70.0} for h in range(24)]
    coord._solar_radiation_forecast = [0.0] * 24
    data = coord._build_data_dict()
    data["reading_ok"] = {**data.get("reading_ok", {}), "outdoor_temperature": reading_ok}
    data["outdoor_temperature"] = raw_outdoor
    data["outdoor_forecast_temperature"] = forecast_c
    data["measured_power_available"] = True
    data["measured_cop"] = 2.5
    data["cop_observability"] = "metered"
    coord.data = data

    obs = sensor.ObservedCOPSensor(coord, entry)
    cur = sensor.CurrentCOPSensor(coord, entry)
    assert obs.available is True
    modelled = obs.extra_state_attributes["modelled_cop"]
    current = cur.native_value
    assert modelled is not None and current is not None
    return modelled, current, round(modelled - current, 4), float(obs.available)


def main() -> None:
    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    majflt0 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    saved_zone = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = SCENARIO_ZONE
    dt_util.freeze(START)
    try:
        m_miss, c_miss, gap_miss, _ = _measure(-5.0, reading_ok=False, raw_outdoor=5.0)
        m_stale, c_stale, gap_stale, _ = _measure(-5.0, reading_ok=False, raw_outdoor=12.0)
        # Perturbation: colder forecast (-15 C) moves divergence UP because modelled_cop ignores forecast
        m_pert, c_pert, gap_pert, _ = _measure(-15.0, reading_ok=False, raw_outdoor=5.0)
        # Null control: reading_ok=True with matching outdoor_temperature
        m_null, c_null, gap_null, _ = _measure(-5.0, reading_ok=True, raw_outdoor=-5.0)

        # In-memory production-symbol patch verification: switching _modelled_cop to effective_outdoor drives gap to 0
        def _fixed_modelled_cop(self, data):
            model = getattr(self.coordinator, "thermal_model", None)
            if model is None:
                return None
            temp, _src = effective_outdoor(data)
            if temp is None:
                return None
            cop = payload_number(model.compute_cop(temp))
            return None if cop is None else round(cop, 2)

        with patch.object(sensor.ObservedCOPSensor, "_modelled_cop", _fixed_modelled_cop):
            _mf, _cf, gap_fixed, _ = _measure(-5.0, reading_ok=False, raw_outdoor=5.0)

        print(f"RESULT modelled_cop_missing={m_miss:.2f} cop")
        print(f"RESULT current_cop_missing={c_miss:.2f} cop")
        print(f"RESULT cop_gap_missing={gap_miss:.2f} cop")
        print(f"RESULT modelled_cop_stale={m_stale:.2f} cop")
        print(f"RESULT cop_gap_stale={gap_stale:.2f} cop")
        print(f"RESULT cop_gap_perturbed={gap_pert:.2f} cop")
        print(f"RESULT cop_gap_fixed_patch={gap_fixed:.2f} cop")
        print(f"RESULT cop_gap_null={gap_null:.2f} cop")
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_zone
        dt_proc = time.process_time() - t_proc0
        dt_thr = time.thread_time() - t_thr0
        tf = dt_proc / dt_thr if dt_thr > 0 else 1.0
        load1 = float(Path("/proc/loadavg").read_text().split()[0])
        swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt - majflt0
        print(f"RESULT thread_factor={tf:.3f} ratio")
        print(f"RESULT load1={load1:.2f} load")
        print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()

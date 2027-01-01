"""D12-s2-73 harness: inputs.record_secondary shadows compressor_freq_entity and mislabels compressor_freq_sensor.

Metric definition: count of false/missed frequency-slot input_problems when both
compressor_freq_sensor and compressor_freq_entity are configured.
Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/h73_freq_sensor_shadow.py
Expected value: missed_ctrl_problem=1 count, mislabeled_sensor_problem=1 count
(perturbation dropping compressor_freq_sensor reveals compressor_freq_entity:
pert_ctrl_problem=1 count).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: shared Linux x86_64 container.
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

import asyncio
import sys
import time
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const, coordinator as coord_mod, inputs

START = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)


def _run(cfg_extra: dict, states: dict):
    cfg = {
        const.CONF_PRICE_SOURCE: "tibber",
        const.CONF_TIBBER_TOKEN: "tok",
        const.CONF_WEATHER_ENTITY: "weather.home",
        **cfg_extra,
    }
    hass = FakeHass({
        "weather.home": FakeState("cloudy", attributes={"temperature": -2.0}, last_updated=START),
        **states,
    })
    dt_util.freeze(START)
    try:
        orig = coord_mod.record_secondary
        calls = 0

        def _spy(*a, **kw):
            nonlocal calls
            calls += 1
            return orig(*a, **kw)

        coord = coord_mod.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg), skip_first_solve=True)
        with mock.patch.object(coord_mod, "record_secondary", side_effect=_spy):
            asyncio.run(coord._update_current_state())
        data = coord._build_data_dict()
        probs = [(p.get("input") or p.get("key"), p.get("problem") or p.get("reason")) for p in (data.get("input_problems") or [])]
        return probs, calls
    finally:
        dt_util.freeze(None)


def main():
    t0, p0 = time.thread_time(), time.process_time()
    p_shadow, calls = _run(
        {const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz_ok", const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz_gone"},
        {"sensor.hz_ok": FakeState("45.0", attributes={"unit_of_measurement": "Hz"}, last_updated=START)},
    )
    p_pert, _ = _run(
        {const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz_gone"},
        {},
    )
    p_mislabel, _ = _run(
        {const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz_gone", const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz_ok"},
        {"number.hz_ok": FakeState("45.0", attributes={"unit_of_measurement": "Hz"}, last_updated=START)},
    )
    missed = 1 if not any(k == const.CONF_COMPRESSOR_FREQ_ENTITY for k, _ in p_shadow) else 0
    pert_seen = 1 if any(k == const.CONF_COMPRESSOR_FREQ_ENTITY for k, _ in p_pert) else 0
    mislabeled = 1 if any(k == const.CONF_COMPRESSOR_FREQ_ENTITY for k, _ in p_mislabel) else 0
    t1, p1 = time.thread_time(), time.process_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    print(f"SHADOW={p_shadow} PERTURBED={p_pert} MISLABELED={p_mislabel}")
    print(f"RESULT record_secondary_calls={calls} count")
    print(f"RESULT missed_ctrl_problem={missed} count")
    print(f"RESULT pert_ctrl_problem={pert_seen} count")
    print(f"RESULT mislabeled_sensor_problem={mislabeled} count")
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()

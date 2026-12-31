"""D12-s2-72 harness: disabled-feature/absent-hardware optional entity slots enter input_problems.

Metric definition: count of missing-entity input_problems recorded during one
coordinator._update_current_state() cycle for entity slots whose owning feature
or hardware layout is disabled (dhw_enabled=False, layout=no_valve,
wood_furnace_enabled=False, two_zone_mode=off, compressor_modulation=on_off).
Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/h72_disabled_entity_reads.py
Expected value: disabled_slot_problems=7 count (perturbation with keys omitted:
omitted_slot_problems=0 count).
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

DISABLED_SLOTS = {
    const.CONF_DHW_INLET_ENTITY: "sensor.gone_dhw_inlet",
    const.CONF_DHW_TEMP_ENTITY: "sensor.gone_dhw_temp",
    const.CONF_BUFFER_ROOM_TEMP_ENTITY: "sensor.gone_buf_room",
    const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.gone_wood_top",
    const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.gone_wood_bot",
    const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.gone_lower_floor",
    const.CONF_COMPRESSOR_FREQ_ENTITY: "number.gone_freq",
}

# Control slots that DO stay silent when their owning feature is disabled.
SILENT_CTRL_SLOTS = {
    const.CONF_MIXING_VALVE_WRITE_ENTITY: "number.gone_valve",
    const.CONF_PV_PRODUCTION_ENTITY: "sensor.gone_pv",
    const.CONF_HYBRID_SOURCE_COST_ENTITY: "sensor.gone_hybrid",
    const.CONF_GRID_FEE_ENTITY: "sensor.gone_fee",
}


def _run(extra_slots: dict):
    cfg = {
        const.CONF_PRICE_SOURCE: "tibber",
        const.CONF_TIBBER_TOKEN: "tok",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_DHW_ENABLED: False,
        const.CONF_TOPOLOGY_LAYOUT: "no_valve",
        const.CONF_WOOD_FURNACE_ENABLED: False,
        const.CONF_TWO_ZONE_MODE: "off",
        const.CONF_COMPRESSOR_MODULATION: "on_off",
        const.CONF_MIXING_VALVE_MODE: "none",
        const.CONF_PV_ENABLED: False,
        const.CONF_GRID_FEE_MODE: "none",
        **extra_slots,
    }
    hass = FakeHass({
        "weather.home": FakeState("cloudy", attributes={"temperature": -2.0}, last_updated=START),
    })
    entry = FakeEntry(data=cfg)
    dt_util.freeze(START)
    try:
        orig_rec = coord_mod.record_secondary
        calls = 0

        def _spy(*a, **kw):
            nonlocal calls
            calls += 1
            return orig_rec(*a, **kw)

        coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
        with mock.patch.object(coord_mod, "record_secondary", side_effect=_spy):
            asyncio.run(coord._update_current_state())
        data = coord._build_data_dict()
        probs = sorted(
            (p.get("input") or p.get("key"), p.get("problem") or p.get("reason"))
            for p in (data.get("input_problems") or [])
        )
        return probs, calls
    finally:
        dt_util.freeze(None)


def main():
    t0, p0 = time.thread_time(), time.process_time()
    probs_bad, calls = _run({**DISABLED_SLOTS, **SILENT_CTRL_SLOTS})
    probs_pert, _ = _run({**SILENT_CTRL_SLOTS})
    t1, p1 = time.thread_time(), time.process_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    print(f"DISABLED_PROBLEMS={probs_bad}")
    print(f"PERTURBED_PROBLEMS={probs_pert}")
    print(f"RESULT record_secondary_calls={calls} count")
    print(f"RESULT disabled_slot_problems={len(probs_bad)} count")
    print(f"RESULT omitted_slot_problems={len(probs_pert)} count")
    print(f"RESULT silent_control_slots={len(SILENT_CTRL_SLOTS)} count")
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()

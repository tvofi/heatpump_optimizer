#!/usr/bin/env python3
"""D17-s2-72 harness: quick_setup stores wood tank probes when wood_buffer_tank=False, flipping stored_answers back to True.

Metric: count of wood-tank probe keys persisted into entry data when the user submits wood_buffer_tank=False and wood_furnace=False on fresh Quick setup.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2-twin/f72_wood_probe_leak.py
Expected: leaked_probe_keys=2 count (baseline), perturbed_leaked_probe_keys=0 count (exact).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-vCPU container (contention-immune count; load1/thread_factor printed)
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
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd() / "tests"))

from harness import FakeHass, FakeState  # noqa: E402
from homeassistant.const import CONF_NAME  # noqa: E402

from heatpump_optimizer import config_flow, const, quick_setup, wood_fuel  # noqa: E402


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return round(os.getloadavg()[0], 2)
    except OSError:
        return 0.0


async def _run_quick_setup_decline_wood() -> tuple[int, bool, bool]:
    hass = FakeHass({
        "weather.home": FakeState("cloudy", attributes={"temperature": 2.0, "forecast": []}),
        "sensor.prices": FakeState("0.8", attributes={"raw_today": [{"start": "2026-01-05T00:00:00+00:00", "value": 0.8}]}),
        "sensor.wood_top": FakeState("65.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.wood_bot": FakeState("55.0", attributes={"unit_of_measurement": "°C"}),
    })
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = hass
    flow.context = {}
    await flow.async_step_user({
        CONF_NAME: "Wood Test",
        const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
        const.CONF_WEATHER_ENTITY: "weather.home",
    })
    await flow.async_step_price_sensor({const.CONF_PRICE_ENTITY: "sensor.prices"})
    await flow.async_step_user_sensors({"indoor": {}, "solar": {}, "plant": {}})
    await flow.async_step_quick_setup()
    await flow.async_step_device_prefill({})
    answers = {
        quick_setup.FIELD_TWO_ZONE: False,
        quick_setup.FIELD_BUFFER_TANK: False,
        quick_setup.FIELD_DHW_TANK: True,
        quick_setup.FIELD_WOOD_FURNACE: False,
        quick_setup.FIELD_WOOD_BUFFER_TANK: False,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
        const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bot",
        const.CONF_BUILDING_STRUCTURE: "timber_slab",
        const.CONF_BUILDING_ERA: "1980_2005",
        const.CONF_BUILDING_FOUNDATION: "none",
        const.CONF_HEATED_AREA: 140.0,
        const.CONF_UPPER_EMITTER: "radiators",
        const.CONF_LOWER_EMITTER: "floor",
    }
    # First submit triggers proposal return; second submit explicitly answers False/False.
    await flow.async_step_quick_setup(answers)
    await flow.async_step_quick_setup(answers)
    await flow.async_step_finish_now()
    entry_res = await flow.async_step_setup_overview({})
    merged = {**entry_res["data"], **entry_res["options"]}
    leaked = sum(1 for k in quick_setup.WOOD_PROBES if merged.get(k))
    stored_wb = bool(quick_setup.stored_answers(merged).get(quick_setup.FIELD_WOOD_BUFFER_TANK))
    inferred_wf = wood_fuel.wood_furnace_inferred(merged)
    return leaked, stored_wb, inferred_wf


def main() -> int:
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    s0 = _swapins()

    base_leaked, base_wb, base_wf = asyncio.run(_run_quick_setup_decline_wood())

    orig_derive = quick_setup.derive

    def _patched_derive(answers, current=None):
        out = orig_derive(answers) if current is None else orig_derive(answers, current)
        if not answers.get(quick_setup.FIELD_WOOD_BUFFER_TANK):
            for k in quick_setup.WOOD_PROBES:
                out.pop(k, None)
        return out

    with patch.object(quick_setup, "derive", side_effect=_patched_derive):
        pert_leaked, pert_wb, pert_wf = asyncio.run(_run_quick_setup_decline_wood())

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-9)
    print(f"BASELINE leaked={base_leaked} stored_wood_buffer={base_wb} wood_furnace_inferred={base_wf}")
    print(f"PERTURBED leaked={pert_leaked} stored_wood_buffer={pert_wb} wood_furnace_inferred={pert_wf}")
    print(f"RESULT leaked_probe_keys={base_leaked} count")
    print(f"RESULT perturbed_leaked_probe_keys={pert_leaked} count")
    print(f"RESULT stored_wood_buffer_flipped={int(base_wb)} count")
    print(f"RESULT perturbed_stored_wood_buffer_flipped={int(pert_wb)} count")
    print(f"RESULT thread_factor={dt_proc / dt_thr:.3f} ratio")
    print(f"RESULT load1={_load1()} load")
    print(f"RESULT swapins={_swapins() - s0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

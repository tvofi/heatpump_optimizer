#!/usr/bin/env python3
"""D17-s2-71 harness: device_prefill name_match accepts W as kW and K as degC with scale=1.0.

Metric: count of wrong-unit device_prefill suggestions emitted by HeatPumpOptimizerConfigFlow.async_step_device_prefill for W power and K temperature entities.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2-twin/f71_unit_scale.py
Expected: wrong_unit_suggestions=4 count (baseline), perturbed_wrong_unit_suggestions=0 count (exact).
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
from homeassistant.helpers import entity_registry as er  # noqa: E402

from heatpump_optimizer import config_flow, const, device_prefill, modbus_prefill, name_match  # noqa: E402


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


async def _measure_once() -> tuple[int, list[str]]:
    wrong = 0
    details: list[str] = []
    # Case A: unit_capacity in W (60 W -> 17.1 kW suggested instead of 0.017 kW / refused)
    # Case B: unit_capacity in W (14000 W -> 4000.0 kW inferred and silently dropped instead of 4.0 kW)
    # Case C: DHW normal setpoint in K (55 K -> 55.0 degC suggested!)
    # Case D: DHW economic/min setpoint in K (45 K -> 45.0 degC suggested!)
    # Case E: DHW anti-legionella setpoint in K (60 K -> 60.0 degC suggested!)
    for label, eid, uid, oname, dc, unit, state_val, target_key, cop in [
        ("cap_60W", "sensor.hp_unit_capacity", "u_cap", "Unit capacity", "power", "W", "60.0", const.CONF_HEAT_PUMP_MAX_POWER, 3.5),
        ("dhw_set_55K", "number.hp_dhw_setpoint", "u_r404", "DHW setpoint", None, "K", "55.0", const.CONF_DHW_SETPOINT, 3.5),
        ("dhw_min_45K", "number.hp_dhw_min_temp", "u_r406", "DHW minimum temperature", None, "K", "45.0", const.CONF_DHW_MIN_TEMP, 3.5),
        ("dhw_leg_60K", "number.hp_dhw_leg_temp", "u_r405", "Anti legionella setpoint", None, "K", "60.0", const.CONF_DHW_LEGIONELLA_TEMP, 3.5),
    ]:
        hass = FakeHass({eid: FakeState(state_val, attributes={"unit_of_measurement": unit})})
        er.async_get(hass).add(eid, unique_id=uid, device_id="dev_1", platform="unknown_brand",
                               original_name=oname, original_device_class=dc, unit_of_measurement=unit)
        flow = config_flow.HeatPumpOptimizerConfigFlow()
        flow.hass = hass
        flow.context = {}
        flow._data = {const.CONF_HEAT_PUMP_COP_NOMINAL: cop, const.CONF_HEAT_PUMP_MAX_POWER: 5.0,
                      const.CONF_DHW_SETPOINT: 52.0, const.CONF_DHW_MIN_TEMP: 42.0, const.CONF_DHW_LEGIONELLA_TEMP: 58.0}
        res = await flow.async_step_device_prefill({"prefill_device": "dev_1"})
        sug = next(
            (getattr(mk, "description", {}).get("suggested_value") for mk in res["data_schema"].schema
             if str(getattr(mk, "schema", mk)) == target_key),
            None,
        )
        if sug is not None:
            wrong += 1
            details.append(f"{label}:{target_key}={sug}")
        else:
            details.append(f"{label}:omitted")

    # Also record the realistic 14000 W heat pump case (inferred raw 4000.0 kW, silently dropped by _prefill_fits)
    recs_14k = [device_prefill.EntityRecord(platform="unknown_brand", unique_id="u_c", entity_id="sensor.hp_unit_capacity",
                                            original_name="Unit capacity", device_class="power", unit="W")]
    roles_14k = device_prefill.resolve_with_fallback(recs_14k).roles
    snap_14k = modbus_prefill.snapshot(lambda _e: FakeState("14000", attributes={"unit_of_measurement": "W"}), roles_14k)
    inf_14k = modbus_prefill.infer(snap_14k, {const.CONF_HEAT_PUMP_COP_NOMINAL: 3.5, const.CONF_HEAT_PUMP_MAX_POWER: 5.0})
    details.append(f"cap_14000W_infer={inf_14k.get(const.CONF_HEAT_PUMP_MAX_POWER)}")
    return wrong, details


def main() -> int:
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    s0 = _swapins()

    base_count, base_details = asyncio.run(_measure_once())
    # Perturbation: restrict name_match._FAMILIES to the exact unit scale infer() expects (kw, c/degc/celsius).
    strict_families = {
        "temperature": frozenset({"c", "degc", "celsius"}),
        "frequency": frozenset({"hz"}),
        "power": frozenset({"kw"}),
    }
    with patch.dict(name_match._FAMILIES, strict_families, clear=True):
        pert_count, pert_details = asyncio.run(_measure_once())

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-9)
    print(f"BASELINE details={base_details}")
    print(f"PERTURBED details={pert_details}")
    print(f"RESULT wrong_unit_suggestions={base_count} count")
    print(f"RESULT perturbed_wrong_unit_suggestions={pert_count} count")
    print(f"RESULT thread_factor={dt_proc / dt_thr:.3f} ratio")
    print(f"RESULT load1={_load1()} load")
    print(f"RESULT swapins={_swapins() - s0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

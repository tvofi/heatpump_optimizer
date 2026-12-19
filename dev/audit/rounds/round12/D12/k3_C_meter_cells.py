#!/usr/bin/env python3
"""D12 k3-C: meter cells (power / energy counter / heat counter / COP entity) on a DHW plant.

Metric: bad_cells = meter cells where 3 real `_async_update_data` cycles
  (30 min apart, counters advancing) raise or publish no space plan.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/k3_C_meter_cells.py [--perturb]
Expected (baseline): RESULT bad_cells=0 (non-finding); --perturb -> 8 (every cell).
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux container.
Count key: the dict `HeatPumpOptimizerCoordinator._async_update_data` returns
  (`space_plan` non-empty) and whether it raised.
Perturbation: `--perturb` makes `heat_energy.HeatEnergyMeter.observe_cycle`
  raise, so the harness proves it would see a crash on the counter path.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from datetime import timedelta  # noqa: E402

sys.path.insert(0, "dev/audit/rounds/round12/D12")
sys.path.insert(0, "tests")
import k3_cycle as k  # noqa: E402
import golden  # noqa: E402
from harness import FakeState  # noqa: E402
from heatpump_optimizer import heat_energy  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

cm = k.cm
T0 = k.FROZEN_NOW
E = {"unit_of_measurement": "kWh", "device_class": "energy", "state_class": "total_increasing"}
W = {"unit_of_measurement": "W", "device_class": "power"}
DHW = dict(golden.coordinator_scenarios()["coord_dhw"], dhw_temp_entity="sensor.tank")
P, EN, H, C = ("heat_pump_power_entity", "heat_pump_energy_entity",
               "heat_pump_heat_energy_entity", "heat_pump_cop_entity")
CELLS = {
    "no_meter": {},
    "power": {P: "sensor.p"},
    "energy_only": {EN: "sensor.e"},
    "heat_only": {H: "sensor.h"},
    "heat_energy": {H: "sensor.h", EN: "sensor.e", "heat_meter_sees_dhw": True},
    "cop_only": {C: "sensor.cop"},
    "cop_heat_energy": {C: "sensor.cop", H: "sensor.h", EN: "sensor.e"},
    "power_cop": {P: "sensor.p", C: "sensor.cop"},
}


def run(extra):
    cm._run_in_process, saved = k._inline_run, cm._run_in_process
    dt_util.freeze(T0)
    ok, plans, err = True, 0, None
    try:
        hass, coord = k.build(dict(DHW, **extra), {})

        async def go():
            nonlocal plans
            for i in range(3):
                dt_util.freeze(T0 + timedelta(minutes=30 * i))
                for eid, v in {"sensor.p": (2500, W), "sensor.e": (100 + 1.2 * i, E), "sensor.h": (400 + 3.6 * i, E),
                               "sensor.cop": (3.0, {}), "sensor.tank": (50 + (6 if i == 2 else 0), {"unit_of_measurement": "°C"})}.items():
                    hass.states.set(eid, FakeState(str(v[0]), attributes=v[1]))
                d = await coord._async_update_data()
                plans += int(k.plan_published(d))
        asyncio.run(go())
    except Exception as e:  # noqa: BLE001
        ok, err = False, f"{type(e).__name__}: {e}"
    finally:
        dt_util.freeze(None)
        cm._run_in_process = saved
    return ok, plans, err


if __name__ == "__main__":
    t0, c0 = time.time(), time.process_time()
    if "--perturb" in sys.argv:
        def boom(*a, **kw):
            raise RuntimeError("perturbed")
        heat_energy.HeatEnergyMeter.observe_cycle = boom
        print("PERTURBED: observe_cycle raises")
    bad = 0
    for name, extra in CELLS.items():
        ok, plans, err = run(extra)
        bad += int(not ok or plans < 3)
        print(f"{name}: ok={ok} plans={plans}/3 err={err}")
    print(f"RESULT bad_cells={bad} cells")
    k.footer(t0, c0)

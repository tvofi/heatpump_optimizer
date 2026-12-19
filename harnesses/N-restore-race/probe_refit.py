#!/usr/bin/env python3
"""Probe: the heat-loss refit adoption (coordinator.async_adopt_heat_loss_refit, the
restore_learned_snapshot source=refit action) against the thermal-learning restore in flight.

Command (from a tree root): PYTHONPATH=tests/hastub python3 harnesses/N-restore-race/probe_refit.py --repo . [--after]
The thermal store's load is held on an event; the real _async_load_thermal_learning is started
(as the constructor spawns it), the real async_adopt_heat_loss_refit runs with a refit of 1.37 on
offer (model_restart_advice patched to offer it), then the load is released.
Metric: RESULT scale_after=<coordinator._house_heat_loss_scale once both finished>; 1.37 = the
adopted refit survived; anything else = the restore overwrote it. --after: adopt only once the
restore has finished (the control): expected 1.37.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, asyncio, logging, sys
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="."); ap.add_argument("--after", action="store_true")
a = ap.parse_args()
repo = os.path.abspath(a.repo)
sys.path[:0] = [os.path.join(repo, "tests"), os.path.join(repo, "custom_components"), os.path.join(repo, "tests/hastub")]
os.chdir(repo)
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const
from heatpump_optimizer import coordinator as cmod
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

hass = FakeHass()
hass.states.set("sensor.indoor", FakeState("21.4")); hass.states.set("sensor.outdoor", FakeState("-3.0"))
coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}))
stored = dict(coord._thermal_learning_payload())
print("stored scale", stored.get("house_heat_loss_scale"))
REFIT = 1.37
cmod.model_restart_advice = lambda c: {"refit": {"scale": REFIT}}


async def main():
    gate = asyncio.Event()
    store = coord._thermal_learning_store

    async def slow_load():
        await gate.wait()
        return dict(stored)
    store.async_load = slow_load
    saves = []

    async def save(data):
        saves.append(data.get("house_heat_loss_scale"))
    store.async_save = save
    store.async_save_if_changed = save
    t = asyncio.create_task(coord._async_load_thermal_learning())
    await asyncio.sleep(0)
    if a.after:
        gate.set(); await t
    applied = await cmod.async_adopt_heat_loss_refit(coord)
    print("adopt returned", applied, "scale right after adopt", coord._house_heat_loss_scale)
    gate.set(); await t
    print("saved scales", saves)
asyncio.run(main())
print(f"RESULT scale_after={coord._house_heat_loss_scale}")

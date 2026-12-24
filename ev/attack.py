"""Reviewer-built. Routes the repair's own checks do not drive: two-zone, probe and sweep kinds, a failing
thermal read, an empty store, and the plain start with nothing armed (null).
usage: PYTHONPATH=tests:tests/hastub python3 attack.py   (from the tree's root)"""
import asyncio, sys
from datetime import datetime, timezone
from unittest import mock
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
from harness import FakeEntry, FakeHass
from homeassistant.helpers import storage
from homeassistant.util import dt
from heatpump_optimizer import const as k, coordinator as cm, sysid
NOW = datetime(2026, 3, 15, 12, 0, tzinfo=timezone.utc)
BASE = {k.CONF_INDOOR_TEMP_ENTITY: "sensor.i", k.CONF_OUTDOOR_TEMP_ENTITY: "sensor.o", k.CONF_SYSID_ENABLED: True,
        k.CONF_INTERNAL_GAINS_LEARNING_ENABLED: True}
PROBE = {k.CONF_DHW_TANK_VOLUME: 180.0, k.CONF_PUMP_DUTY_MODE: "control", k.CONF_SPACE_SETPOINT_UNIT: "flow",
         k.CONF_SPACE_SETPOINT_ENTITY: "number.flow", k.CONF_POWER_ENTITY: "sensor.p"}
def show(c):
    s = c._sysid; p = s._slab_prior
    return (s.phase, s.kind, round(s.config.gains_prior_kw, 3), p and round(p[0], 4), s._two_zone_plant and round(s._two_zone_plant.house_heat_loss_scale, 3), c._house_heat_loss_scale)
async def case(extra, samples=0, sweep=False, arm=True, fail=False, empty=False):
    storage._DISK.clear(); storage._VERSIONS.clear()
    e = FakeEntry(entry_id="at", data={**BASE, **extra}); h = FakeHass()
    c = cm.HeatPumpOptimizerCoordinator(h, e)
    if not empty:
        c._internal_gains_profile = [0.9] * 24; c._apply_house_heat_loss_scale(1.3); c._house_heat_loss_samples = samples
    c._refresh_model_corrections()
    refused = await cm.async_arm_sysid(c, sweep=sweep) if arm else "not pressed"
    before = show(c)
    if not empty: await c._async_save_thermal_learning()
    c = cm.HeatPumpOptimizerCoordinator(h, e)
    if fail:
        real, bad = storage.Store.async_load, c._thermal_learning_store
        async def load(st):
            if st is bad: raise OSError("planted")
            return await real(st)
        with mock.patch.object(storage.Store, "async_load", load):
            await asyncio.wait_for(asyncio.gather(c._async_load_accuracy(), c._async_load_thermal_learning()), 10)
    else:
        await asyncio.wait_for(asyncio.gather(c._async_load_accuracy(), c._async_load_thermal_learning()), 10)
    loaded = show(c); c._refresh_model_corrections()
    return refused, before, loaded, show(c)
CASES = {"single zone fit": ({}, {}), "two zone fit": ({k.CONF_TWO_ZONE_MODE: "on"}, {}),
         "probe": (PROBE, dict(samples=5000)), "sweep": (PROBE, dict(sweep=True)), "thermal read fails": ({}, dict(fail=True)),
         "empty thermal store": ({}, dict(empty=True)), "null, nothing armed": ({}, dict(arm=False))}
with mock.patch.object(dt, "now", lambda *a, **kw: NOW):
    for n, (x, kw) in CASES.items():
        r = asyncio.run(case(x, **kw))
        print(f"RESULT {n}: refused {r[0]}\n   press  {r[1]}\n   loaded {r[2]}\n   cycle  {r[3]}")

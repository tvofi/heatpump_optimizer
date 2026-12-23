"""Reviewer-built. Does an armed experiment come back as the kind the user armed?
usage: PYTHONPATH=tests:tests/hastub python3 restart_kind.py   (from the tree's root)
A converged house whose last ceiling probe missed the top: the press arms the probe. The two
stores the restart reads are loaded by separate tasks, so both landing orders are driven."""
import asyncio, sys
from datetime import datetime, timedelta, timezone
from unittest import mock
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.helpers import storage
from homeassistant.util import dt
from heatpump_optimizer import const as k, coordinator as cm, sysid

NOW = datetime(2026, 3, 15, 12, 0, tzinfo=timezone.utc)
CFG = {k.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", k.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
       k.CONF_SYSID_ENABLED: True, k.CONF_DHW_TANK_VOLUME: 180.0, k.CONF_PUMP_DUTY_MODE: "control",
       k.CONF_SPACE_SETPOINT_UNIT: "flow", k.CONF_SPACE_SETPOINT_ENTITY: "number.flow", k.CONF_POWER_ENTITY: "sensor.p"}


async def case(order, samples, missed):
    storage._DISK.clear(); storage._VERSIONS.clear()
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0")); hass.states.set("sensor.outdoor", FakeState("-3.0"))
    entry = FakeEntry(entry_id="rk", data=CFG)
    c1 = cm.HeatPumpOptimizerCoordinator(hass, entry)
    c1._house_heat_loss_samples = samples
    c1._sysid.probe_missed = missed
    refused = await cm.async_arm_sysid(c1)
    await c1._async_save_thermal_learning()
    c2 = cm.HeatPumpOptimizerCoordinator(hass, entry)
    for name in order:
        await getattr(c2, name)()
    return refused, c1._sysid.kind if c1._sysid.active else None, c2._sysid.kind if c2._sysid.active else None, c2._house_heat_loss_samples


T, A = "_async_load_thermal_learning", "_async_load_accuracy"
with mock.patch.object(dt, "now", lambda *a, **kw: NOW):
    for label, samples, missed in (("converged house, last probe missed", 5000, True),
                                   ("control: unconverged house, same", 0, True),
                                   ("control: converged house, no missed probe", 5000, False)):
        for order in ((T, A), (A, T)):
            r = asyncio.run(case(order, samples, missed))
            print(f"RESULT {label}; {'thermal' if order[0] == T else 'accuracy'} store lands first: "
                  f"armed {r[1]}, after restart {r[2]} (refused {r[0]}, samples restored {r[3]})")


async def through_the_abort():
    """The probe misses through production's own _may_start; the next press arms the fit; restart."""
    storage._DISK.clear(); storage._VERSIONS.clear()
    hass = FakeHass(); entry = FakeEntry(entry_id="rk2", data=CFG)
    c1 = cm.HeatPumpOptimizerCoordinator(hass, entry)
    await cm.async_arm_sysid(c1)
    first = c1._sysid.kind
    with mock.patch.object(type(c1._sysid), "conditions_met", lambda *a, **kw: (False, sysid.PROBE_FLAT_REASON)):
        sysid._may_start(c1._sysid, NOW, 5.0, 1.0, None, 0)
    said, probe_run = c1._sysid.result.reason, c1._sysid.probe_run
    await cm.async_arm_sysid(c1)
    c2 = cm.HeatPumpOptimizerCoordinator(hass, entry)
    await c2._async_load_thermal_learning(); await c2._async_load_accuracy()
    print(f"RESULT first press arms {first}; it misses: '{said}' (probe_run {probe_run}); second press arms {c1._sysid.kind}; "
          f"without a restart it stays {c1._sysid.kind}; after a restart {c2._sysid.kind if c2._sysid.active else None}")

with mock.patch.object(dt, "now", lambda *a, **kw: NOW):
    asyncio.run(through_the_abort())

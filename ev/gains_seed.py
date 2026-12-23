"""Reviewer-built. Does a fit restored armed carry the learned free-heat prior it was armed with?
usage: PYTHONPATH=tests:tests/hastub python3 gains_seed.py   (from the tree's root)
Learned profile 0.9 kW every hour, configured gains as shipped. Null: learning option off."""
import asyncio, sys
from datetime import datetime, timezone
from unittest import mock
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
from harness import FakeEntry, FakeHass
from homeassistant.helpers import storage
from homeassistant.util import dt
from heatpump_optimizer import const as k, coordinator as cm
NOW = datetime(2026, 3, 15, 12, 0, tzinfo=timezone.utc)
async def case(on, order):
    storage._DISK.clear(); storage._VERSIONS.clear()
    hass = FakeHass()
    entry = FakeEntry(entry_id="gs", data={k.CONF_INDOOR_TEMP_ENTITY: "sensor.i", k.CONF_OUTDOOR_TEMP_ENTITY: "sensor.o",
        k.CONF_SYSID_ENABLED: True, k.CONF_INTERNAL_GAINS_LEARNING_ENABLED: on})
    c1 = cm.HeatPumpOptimizerCoordinator(hass, entry)
    c1._internal_gains_profile = [0.9] * 24
    c1._refresh_model_corrections()          # what every update cycle does before a press
    refused = await cm.async_arm_sysid(c1)
    await c1._async_save_thermal_learning()
    c2 = cm.HeatPumpOptimizerCoordinator(hass, entry)
    if order == 'together': await asyncio.gather(getattr(c2, T)(), getattr(c2, A)())  # as setup spawns them
    else: await getattr(c2, T)(); await getattr(c2, A)()
    at_load = c2._sysid.config.gains_prior_kw
    c2._refresh_model_corrections()          # the first cycle after the restart
    return refused, c1._sysid.config.gains_prior_kw, c2._sysid.active, c2._sysid.kind, at_load, c2._sysid.config.gains_prior_kw, c2._internal_gains_profile[0]
T, A = "_async_load_thermal_learning", "_async_load_accuracy"
with mock.patch.object(dt, "now", lambda *a, **kw: NOW):
    for on in (True, False):
        for o in ('together', 'one after the other'):
            r = asyncio.run(case(on, o))
            print(f"RESULT gains learning {on}, loads {o}: refused {r[0]}; prior at the press {r[1]:.3f} kW; "
                  f"after restart active={r[2]} kind={r[3]} prior {r[4]:.3f}, after the first cycle's publish {r[5]:.3f} (profile restored {r[6]})")

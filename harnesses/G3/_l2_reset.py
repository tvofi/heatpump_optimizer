"""Shared boot for the lens-2 factory-reset harnesses (D17-k1-E2, -E3); not a harness."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, tempfile
sys.path[:0] = ["tests", "custom_components"]
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="l2fr_"))
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.config_entries import ConfigEntryState
from heatpump_optimizer import config_flow, const, boost
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

BASE = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.i", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.o",
        const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_PRICE_ENTITY: "sensor.p"}

def make_hass(extra=()):
    h = FakeHass()
    for e, v in (("sensor.i", "21"), ("sensor.o", "-2"), ("sensor.p", "1"), *extra):
        h.states.set(e, FakeState(v))
    return h

async def boot(hass, entry):
    """Set an entry up the way async_setup_entry loads a coordinator's stores."""
    c = HeatPumpOptimizerCoordinator(hass, entry)
    for load in (c._dhw_learner.async_load_profile, c._dhw_learner.async_load_draws,
                 c._async_load_thermal_learning, c._async_load_price_model,
                 c._async_load_accuracy, c._async_load_snapshots):
        await load()
    await boost.restore_room_source(c, c.effective_config)
    entry.runtime_data, entry.state = c, ConfigEntryState.LOADED
    return c

async def reset(cfg, scope, eid, extra_states=(), seed=None):
    """Options flow > Reset to factory defaults, confirm ticked; returns (old, new, result, entry)."""
    hass = make_hass(extra_states)
    entry = FakeEntry(data=dict(cfg), options={}, entry_id=eid)
    hass.config_entries.entries.append(entry)
    old = await boot(hass, entry)
    if seed:
        await seed(old)
    new = []
    async def setup(_eid):
        new.append(await boot(hass, entry)); return True
    hass.config_entries.async_setup = setup
    flow = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry); flow.hass = hass
    form = await flow.async_step_factory_reset(None)
    res = await flow.async_step_factory_reset({"scope": scope, "confirm": True})
    return old, (new[-1] if new else None), res, entry

"""Two houses on one Home Assistant; A is reloaded. House B's unread-file warning: how often is it logged?"""
import asyncio, logging, sys
logging.basicConfig(stream=sys.stdout, level=logging.WARNING, format="   %(levelname)s %(message)s")
logging.getLogger("asyncio").setLevel(50)
from unittest import mock
from types import SimpleNamespace as NS
from custom_components.heatpump_optimizer import const as c, log_latch, store
class Hass: pass
def scene(windows_a, windows_b):
    hass = Hass()
    a = NS(entry_id="aaa", data={c.CONF_INDOOR_TEMP_ENTITY: "sensor.a"}, options={c.CONF_DHW_WINDOWS: windows_a}, runtime_data=object())
    b = NS(entry_id="bbb", data={c.CONF_INDOOR_TEMP_ENTITY: "sensor.b"}, options={c.CONF_DHW_WINDOWS: windows_b}, runtime_data=object())
    hass.config_entries = NS(async_entries=lambda _d=None: [a, b])
    async def go():
        st = store.QuarantiningStore(hass, 1, f"{c.DOMAIN}_bbb_ledger")
        with mock.patch.object(store.Store, "async_load", side_effect=OSError("Input/output error")):
            try: await st.async_load()
            except OSError: pass
        await st.async_save({}); await st.async_save({})
        print("  A unloads (coordinator.async_shutdown -> forget_entry)")
        log_latch.forget_entry(hass, a)
        await st.async_save({})
        print("  latches held:", sorted(log_latch._HELD_CONDITIONS.get(hass) or {}))
    asyncio.run(go())
print("A: hot-water windows cleared, B: default"); scene("", c.DEFAULT_DHW_WINDOWS)
print("control, both set"); scene(c.DEFAULT_DHW_WINDOWS, "06:00-07:00")

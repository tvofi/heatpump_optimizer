"""V2 harness for D1-k1-1: drive production pump_arbiter.switch_supply (the early cut-off's
off write) against production off_restore.async_unload(final=True) (the disable's restore pass)
on a real asyncio loop. Store.async_save awaits asyncio.sleep(SAVE_S) before persisting, as a
real HA Store awaits its write. Sweep the offset (in ms) at which the unload starts after the
cut-off task is created; record per offset whether the switch ends off with SUPPLY not armed
(nothing left to hand it back). Metric: left_off_offsets / offsets_tried.
Usage: PYTHONPATH=tests/hastub:custom_components python3 _v2/D1-k1-1.py [SAVE_S]
"""
import asyncio, sys, types
sys.path.insert(0, "custom_components")
from homeassistant.helpers import storage as st
from heatpump_optimizer import pump_arbiter, off_restore

SAVE_S = float(sys.argv[1]) if len(sys.argv) > 1 else 0.01
_orig = st.Store.async_save
async def slow_save(self, data):
    if SAVE_S:
        await asyncio.sleep(SAVE_S)
    return await _orig(self, data)
st.Store.async_save = slow_save

class Services:
    def __init__(self): self.state = "on"; self.log = []
    async def async_call(self, domain, service, data, blocking=False):
        await asyncio.sleep(0.002)  # service round trip
        self.state = "on" if service == "turn_on" else "off"
        self.log.append(service)

class Entry:
    _n = 0
    def __init__(self):
        Entry._n += 1
        self.entry_id = f"e{Entry._n}"; self.runtime_data = None; self.disabled_by = "user"
    def __hash__(self): return id(self)

async def one(offset_ms):
    hass = types.SimpleNamespace(services=Services(), data={}, loop=asyncio.get_running_loop())
    hass.config = types.SimpleNamespace(config_dir="/tmp", path=lambda *a: "/tmp")
    entry = Entry()
    config = {"heat_pump_switch_entity": "switch.hp"}
    cut = asyncio.ensure_future(pump_arbiter.switch_supply(hass, entry, config, "switch.hp", False, "early_cutoff"))
    await asyncio.sleep(offset_ms / 1000.0)
    await off_restore.async_unload(hass, entry, config, final=True)   # pass 1
    await asyncio.sleep(0)
    await off_restore.async_unload(hass, entry, config, final=True)   # pass 2 (after shutdown)
    await cut
    held = await off_restore._armed_record(hass, entry)
    return hass.services.state, pump_arbiter.SUPPLY in held.armed, list(hass.services.log)

async def main():
    offs = [0, 1, 2, 4, 6, 8, 9, 11, 13, 15, 20, 30]
    left = 0
    for o in offs:
        s, armed, log = await one(o)
        bad = s == "off" and not armed
        left += bad
        print(f"offset_ms={o:>3} switch={s} supply_armed={int(armed)} calls={log} left_off={int(bad)}")
    print(f"RESULT v2_left_off_offsets={left}/{len(offs)} save_s={SAVE_S}")
asyncio.run(main())

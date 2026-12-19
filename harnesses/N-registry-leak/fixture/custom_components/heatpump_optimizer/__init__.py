from weakref import WeakKeyDictionary
from .registry import STATES, TABLE
class Coordinator:
    async def async_refresh(self):
        STATES[self] = {"value": 1.0}           # weak key, value does not reach the key
        TABLE[id(self)] = "x"
    def ping(self):
        return 1
async def async_setup_entry(hass, entry):
    entry.runtime_data = Coordinator()
    hass.data["slot"] = {entry.entry_id: "plain"}
    entry.async_on_unload(lambda: TABLE.clear())
    return True
async def async_unload_entry(hass, entry):
    return True

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "custom_components"))
class FakeState:
    def __init__(self, state, attributes=None):
        self.state, self.attributes = state, attributes or {}
class _States(dict):
    def set(self, k, v): self[k] = v
class FakeHass:
    def __init__(self):
        self.states, self.data = _States(), {}
class FakeEntry:
    def __init__(self, data, entry_id="e"):
        self.data, self.entry_id, self._on_unload = data, entry_id, []
    def async_on_unload(self, fn): self._on_unload.append(fn)
async def ha_setup_entry(integration, hass, entry):
    return await integration.async_setup_entry(hass, entry)
async def ha_unload_entry(integration, hass, entry):
    ok = await integration.async_unload_entry(hass, entry)
    while entry._on_unload:
        entry._on_unload.pop()()
    del entry.runtime_data
    return ok

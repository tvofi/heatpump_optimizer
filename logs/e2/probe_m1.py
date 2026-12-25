import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2_common import *
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.storage import Store

DOC = {"total_energy_kwh": 1234.0, "since": "2025-01-01"}

async def scenario(label, unreadable):
    c = coordinator()
    put(c._energy_store, DOC)
    real = Store.async_load
    async def broken(self):
        if unreadable and self._store_key == c._energy_store._store_key:
            raise HomeAssistantError("Error reading file: PermissionError")
        return await real(self)
    Store.async_load = broken
    try:
        await c._async_load_energy_totals()
    finally:
        Store.async_load = real
    await c._async_save_energy_totals()
    show(f"{label} total in memory", c._energy_totals["total_energy_kwh"])
    show(f"{label} total on disk after a save", disk(c._energy_store)["total_energy_kwh"])
    show(f"{label} async_read_landed (factory reset gate)", await c._energy_store.async_read_landed())

run(scenario("UNREADABLE", True))
run(scenario("ORDINARY", False))

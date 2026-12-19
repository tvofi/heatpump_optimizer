from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from . import solve_gate


class Coord(DataUpdateCoordinator):
    async def async_request_refresh(self):
        if not solve_gate.absorb_request(solve_gate.gate_for(self), self._refresh_task is not None):
            await super().async_request_refresh()

    async def _async_update_data(self):
        self._refresh_task = object()
        try:
            await self._read()
            return {}
        finally:
            await self._follow()
            self._refresh_task = None
            if solve_gate.take_trailing(solve_gate.gate_for(self)):
                self.hass.async_create_task(self.async_refresh())

    async def set_value(self, v):
        self.v = v
        await self.async_request_refresh()

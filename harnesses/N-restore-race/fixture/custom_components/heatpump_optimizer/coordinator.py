class Coord:
    def __init__(self, hass, entry):
        self._mode = "auto"
        self._spawn(self._async_load_mode())

    async def _async_load_mode(self):
        stored = await self._store.async_load()
        self._mode = stored.get("mode", "auto")

    async def async_set_mode(self, mode):
        await self._store.async_wait_for_read()
        self._mode = mode
        await self._store.async_save({"mode": mode})

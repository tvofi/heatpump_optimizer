from homeassistant.helpers.event import async_track_time_interval

from . import off_restore


async def _send(hass, entity_id, value):
    await hass.services.async_call("number", "set_value", {"entity_id": entity_id, "value": value}, blocking=True)


async def drive(hass, entry, config):
    if await off_restore.async_arm(hass, entry, config, "k"):
        await _send(hass, "number.x", 1.0)


def listen(hass, entry, config, interval):
    async def _tick(_now=None):
        await drive(hass, entry, config)

    return async_track_time_interval(hass, _tick, interval)

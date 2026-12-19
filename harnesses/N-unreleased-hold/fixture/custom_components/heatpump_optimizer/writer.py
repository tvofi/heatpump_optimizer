from . import off_restore


async def _send(hass, entity_id, value):
    await hass.services.async_call("number", "set_value", {"entity_id": entity_id, "value": value}, blocking=True)


async def drive(hass, entry, config):
    if await off_restore.async_arm(hass, entry, config, "k"):
        await _send(hass, "number.x", 1.0)

"""Minimal stand-in for ``homeassistant.helpers.translation``."""


async def async_get_translations(hass, language, category, integrations=None):
    return {}


def async_get_cached_translations(hass, language, category, integration=None):
    """What is already loaded: nothing, as ``async_get_translations`` loads nothing."""
    return {}

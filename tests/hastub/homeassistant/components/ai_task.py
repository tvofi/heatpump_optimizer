"""Stand-in for ``homeassistant.components.ai_task`` (absent at the 2025.6.0 floor).

Names and the generate_data schema follow upstream ``ai_task/const.py`` and
``services.py`` at 2026.12.x; ``tests/ha_contract.py`` pins them. Typed
installs only: a floor install has no such module, so tests that want the
floor simply do not call ``async_setup_stub``.
"""
from __future__ import annotations

import inspect
from enum import IntFlag
from types import SimpleNamespace

import voluptuous as vol

from homeassistant.core import SupportsResponse
from homeassistant.exceptions import ServiceValidationError

DOMAIN = "ai_task"
SERVICE_GENERATE_DATA = "generate_data"


class AITaskEntityFeature(IntFlag):
    GENERATE_DATA = 1
    SUPPORT_ATTACHMENTS = 2
    GENERATE_IMAGE = 4
    EVALUATE = 8


GENERATE_DATA_SCHEMA = vol.Schema(
    {
        vol.Required("task_name"): str,
        vol.Optional("entity_id"): str,
        vol.Required("instructions"): str,
        vol.Optional("structure"): dict,
        vol.Optional("attachments"): list,
    },
    extra=vol.PREVENT_EXTRA,
)


def async_setup_stub(hass, entities: dict[str, int], reply):
    """Register generate_data on ``hass`` and publish ``entities`` as states.

    ``reply(call_data)`` returns the structured ``data`` (or an awaitable of it,
    or raises). Returns the list that records each accepted call's data.
    """
    calls: list[dict] = []

    async def _handler(call):
        data = dict(call.data)
        calls.append(data)
        entity_id = data.get("entity_id")
        if not entity_id:
            raise ServiceValidationError("No entity_id provided")
        if entity_id not in entities:
            raise ServiceValidationError(f"AI Task entity {entity_id} not found")
        if not entities[entity_id] & AITaskEntityFeature.GENERATE_DATA:
            raise ServiceValidationError(f"AI Task entity {entity_id} does not support generating data")
        result = reply(data)
        if inspect.isawaitable(result):
            result = await result
        return {"conversation_id": "stub", "data": result}

    hass.services.async_register(
        DOMAIN, SERVICE_GENERATE_DATA, _handler, schema=GENERATE_DATA_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )
    for entity_id, features in entities.items():
        hass.states.set(entity_id, SimpleNamespace(state="unknown", attributes={"supported_features": features}))
    return calls

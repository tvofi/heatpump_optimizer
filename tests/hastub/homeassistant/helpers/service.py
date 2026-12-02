"""Minimal stand-in for ``homeassistant.helpers.service``: the admin gate.

Mirrors ``async_register_admin_service`` and ``_async_admin_handler`` at
2025.6.0, the floor ``hacs.json`` declares (``helpers/service.py``, wheel
sha1 ab8e0f3e28de6588d37dac4a29c5fa9d57b573c9): the handler is registered
wrapped, with the caller's ``schema`` and ``supports_response`` passed through
positionally; a call whose context carries a user id is refused with
``UnknownUser`` when the auth store has no such user and ``Unauthorized``
when the user is not an administrator; a call with no user id (an
automation, a script, the integration itself) passes; and the handler's
return value is the call's response. Upstream runs the handler through
``HassJob``/``async_run_hass_job``; the stub calls it and awaits a
coroutine, the same order of effects for the async handlers registered here.
"""
from __future__ import annotations

import inspect
from functools import partial

import voluptuous as vol

from homeassistant.core import SupportsResponse
from homeassistant.exceptions import Unauthorized, UnknownUser


async def _async_admin_handler(hass, service_func, call):
    """Run an admin service, as upstream does."""
    if call.context.user_id:
        user = await hass.auth.async_get_user(call.context.user_id)
        if user is None:
            raise UnknownUser(context=call.context)
        if not user.is_admin:
            raise Unauthorized(context=call.context)
    result = service_func(call)
    if inspect.isawaitable(result):
        return await result
    return result


def async_register_admin_service(
    hass,
    domain,
    service,
    service_func,
    schema=vol.Schema({}, extra=vol.PREVENT_EXTRA),
    supports_response=SupportsResponse.NONE,
):
    """Register a service that requires admin access."""
    hass.services.async_register(
        domain,
        service,
        partial(_async_admin_handler, hass, service_func),
        schema,
        supports_response,
    )

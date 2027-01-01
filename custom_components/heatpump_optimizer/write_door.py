"""The one door every command to a device leaves through (ADR-R13-001).

:func:`call` asks whether the entity can hear a service call, makes it, and
answers; no other module of this integration calls a service that changes
something (``tests/entities.py`` refuses one). Home Assistant drops a call to an
entity that is not available and raises nothing, so a caller records a value
only on :attr:`Sent.LANDED`.

A value is put on the entity's step and inside its range before it gets here
(``inputs.write_setpoint``). Whether a write is armed for the off restore is
``off_restore``'s, and how long a device may take to show a value is its
owner's: ``write_record.Standing`` carries the heat curve's, the valve's and the
circulation pumps', the pump arbiter has its own.
"""
from __future__ import annotations

from typing import Any

from .log_latch import log_held
from .write_record import Sent, delivers_to


async def call(hass: Any, domain: str, service: str, data: dict[str, Any]) -> Sent:
    """Make one service call; :attr:`Sent.OWED`, and nothing called, where ``data``'s entity cannot hear it.

    A call that raises raises here: the caller's restore, latch or form tells it.
    """
    entity_id = data.get("entity_id")
    if entity_id is not None and not delivers_to(hass.states.get(entity_id)):
        return Sent.OWED
    await hass.services.async_call(domain, service, data, blocking=True)
    return Sent.LANDED


async def send_command(
    hass: Any, domain: str, service: str, data: dict[str, Any], *,
    owner: Any, key: str, text: str, args: tuple[Any, ...] = (), trace: bool = False,
) -> Sent:
    """:func:`call` that never raises: a failure is :attr:`Sent.OWED`, logged once per ``owner`` and ``key`` while it lasts.

    ``text`` takes ``args`` and then the error; ``trace`` logs the start with its traceback.
    """
    try:
        sent = await call(hass, domain, service, data)
    except Exception as err:  # noqa: BLE001 - a device never breaks a cycle
        log_held(owner, key, True, text, *args, err, exc_info=err if trace else None)
        return Sent.OWED
    if sent:
        log_held(owner, key, False)
    return sent

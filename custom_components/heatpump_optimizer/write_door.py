"""The one door every command to a device leaves through (ADR-R13-001).

:func:`call` asks whether the entity can hear a service call, makes it, and
answers; no other module of this integration calls a service that changes
something (``tests/entities.py`` refuses one). Home Assistant drops a call to an
entity that is not available and raises nothing, so a caller records a value
only on :attr:`Sent.LANDED`.

A value is put on the entity's step and inside its range before it gets here
(``inputs.write_setpoint``). ``off_restore`` arms the restore of a write. How
long a device may take to show a value is its owner's: ``write_record.Standing``
carries the heat curve's, the valve's and the circulation pumps', and the pump
arbiter has its own. How often a call that raises is sent again is
:func:`owed`'s, for all but the arbiter's slots, which retry on their own pass.
"""
from __future__ import annotations

import time
from collections import deque
from collections.abc import Callable
from typing import Any
from weakref import WeakKeyDictionary

from .const import finite_float
from .log_latch import log_held
from .write_record import DAY_S, Sent, delivers_to

#: The calls that raise, per entity or topic in 24 h, that are sent again on the next minute: one plan step's minutes.
RETRIES_PER_DAY = 15
#: ``hass`` -> entity or topic -> when its calls raised in the last 24 h.
_RAISED_CALLS: WeakKeyDictionary[Any, dict[str, deque[float]]] = WeakKeyDictionary()


def _raised(hass: Any, target: str) -> deque[float]:
    """When ``target``'s calls raised in the last 24 h."""
    stamps, now = _RAISED_CALLS.setdefault(hass, {}).setdefault(target, deque()), time.time()
    while stamps and now - stamps[0] > DAY_S:
        stamps.popleft()
    return stamps


def _note_raise(hass: Any, target: str) -> None:
    """A call to ``target`` raised just now: it may have arrived or not."""
    _raised(hass, target).append(time.time())


def owed(hass: Any, *targets: Any) -> Sent:
    """What a command that did not arrive is: :attr:`Sent.OWED`, the next minute's, and :attr:`Sent.HELD`, the next step's or
    cycle's, once :data:`RETRIES_PER_DAY` calls of one of ``targets`` have raised in 24 h. An entity that is away costs no call."""
    return Sent.HELD if any(len(_raised(hass, str(target))) > RETRIES_PER_DAY for target in targets if target) else Sent.OWED


def shows(state: Any, attribute: str, sent: float, tolerance: float) -> bool:
    """Whether a set-point entity's ``state`` shows ``sent``: a thermostat in its ``temperature`` attribute, a number in the state."""
    reads = finite_float(getattr(state, "attributes", {}).get(attribute, getattr(state, "state", None)))
    return reads is not None and abs(reads - sent) <= tolerance


async def call(
    hass: Any, domain: str, service: str, data: dict[str, Any], arrived: Callable[[], bool] = lambda: False,
) -> Sent:
    """Make one service call; :attr:`Sent.OWED`, and nothing called, where ``data``'s entity cannot hear it.

    A call that raises raises here: the caller's restore, latch or form tells it. One that raised and is in force
    all the same (``arrived``: the entity reads the value sent) landed, so nobody sends it again over what happens next.
    One that read the value before the call says nothing: it may be yet to show an earlier write this one takes back.
    """
    entity_id = data.get("entity_id")
    if entity_id is not None and not delivers_to(hass.states.get(entity_id)):
        return Sent.OWED
    already = arrived()
    try:
        await hass.services.async_call(domain, service, data, blocking=True)
    except Exception:
        if arrived() and not already:
            return Sent.LANDED
        _note_raise(hass, str(entity_id or data.get("topic")))
        raise
    return Sent.LANDED


async def send_command(
    hass: Any, domain: str, service: str, data: dict[str, Any], *,
    owner: Any, key: str, text: str, args: tuple[Any, ...] = (), trace: bool = False, arrived: Callable[[], bool] = lambda: False,
) -> Sent:
    """:func:`call` that never raises: a failure is :func:`owed`, logged once per ``owner`` and ``key`` while it lasts.

    ``text`` takes ``args`` and then the error; ``trace`` logs the start with its traceback.
    """
    try:
        sent = await call(hass, domain, service, data, arrived)
    except Exception as err:  # noqa: BLE001 - a device never breaks a cycle
        log_held(owner, key, True, text, *args, err, exc_info=err if trace else None)
        return owed(hass, data.get("entity_id") or data.get("topic"))
    if sent:
        log_held(owner, key, False)
    return sent

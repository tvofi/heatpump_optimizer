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

from collections import deque
from collections.abc import Callable
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.util import dt as dt_util

from .log_latch import log_held
from .write_record import DAY_S, Sent, Standing, by_person, delivers_to

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

#: The calls that raise, per entity or topic in 24 h, that are sent again on the next minute: one plan step's minutes.
RETRIES_PER_DAY = 15
#: ``hass`` -> entity or topic -> when its calls raised in the last 24 h.
_RAISED_CALLS: WeakKeyDictionary[Any, dict[str, deque[float]]] = WeakKeyDictionary()
#: Config entry -> the entities :func:`watch_person` listens to.
_WATCHED: WeakKeyDictionary[Any, set[str]] = WeakKeyDictionary()


def _raised(hass: Any, target: str) -> deque[float]:
    """When ``target``'s calls raised in the last 24 h."""
    stamps, now = _RAISED_CALLS.setdefault(hass, {}).setdefault(target, deque()), dt_util.utcnow().timestamp()
    while stamps and now - stamps[0] > DAY_S:
        stamps.popleft()
    return stamps


def _note_raise(hass: Any, target: str) -> None:
    """A call to ``target`` raised just now: it may have arrived or not."""
    _raised(hass, target).append(dt_util.utcnow().timestamp())


def owed(hass: Any, *targets: Any) -> Sent:
    """What a command that did not arrive is: :attr:`Sent.OWED`, the next minute's, and :attr:`Sent.HELD`, the next step's or
    cycle's, once :data:`RETRIES_PER_DAY` calls of one of ``targets`` have raised in 24 h. An entity that is away costs no call."""
    return Sent.HELD if any(len(_raised(hass, str(target))) > RETRIES_PER_DAY for target in targets if target) else Sent.OWED


async def call(hass: Any, domain: str, service: str, data: dict[str, Any]) -> Sent:
    """Make one service call; :attr:`Sent.OWED`, and nothing called, where ``data``'s entity cannot hear it.

    A call that raises raises here: the caller's restore, latch or form tells it.
    """
    entity_id = data.get("entity_id")
    if entity_id is not None and not delivers_to(hass.states.get(entity_id)):
        return Sent.OWED
    try:
        await hass.services.async_call(domain, service, data, blocking=True)
    except Exception:
        _note_raise(hass, str(entity_id or data.get("topic")))
        raise
    return Sent.LANDED


async def send_command(
    hass: Any, domain: str, service: str, data: dict[str, Any], *,
    owner: Any, key: str, text: str, args: tuple[Any, ...] = (), trace: bool = False,
) -> Sent:
    """:func:`call` that never raises: a failure is :func:`owed`, logged once per ``owner`` and ``key`` while it lasts.

    ``text`` takes ``args`` and then the error; ``trace`` logs the start with its traceback.
    """
    try:
        sent = await call(hass, domain, service, data)
    except Exception as err:  # noqa: BLE001 - a device never breaks a cycle
        log_held(owner, key, True, text, *args, err, exc_info=err if trace else None)
        return owed(hass, data.get("entity_id") or data.get("topic"))
    if sent:
        log_held(owner, key, False)
    return sent


def watch_person(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, entity_id: str,
    standing: Callable[[], Standing | None], shown: Callable[[Any], Any],
) -> None:
    """Leave ``standing``'s entity to a signed-in person who changes what it shows, ``shown`` of its state.

    Read from the change itself, never from the state as it stands: a thermostat's next
    room reading is a write that names no one. One listener per entry and entity, until the entry unloads.
    """
    watched = _WATCHED.setdefault(entry, set())
    if entity_id in watched:
        return

    @callback
    def _changed(event: Any) -> None:
        old, new = event.data.get("old_state"), event.data.get("new_state")
        held = standing()
        if held is not None and by_person(new) and shown(new) != shown(old):
            held.theirs = True
    unsubscribe = async_track_state_change_event(hass, [entity_id], _changed)
    watched.add(entity_id)

    def _end() -> None:
        watched.discard(entity_id)
        unsubscribe()
    entry.async_on_unload(_end)

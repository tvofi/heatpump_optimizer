"""The pump's power switch: its one writer, and the time after which it comes on again without an order.

The time (``heat_pump_switch_return_minutes``) is the switch's own: a relay's timer, or a script on the device. With none
entered an off that stands is sent every cycle. With one it is sent again each quarter of the time, so two orders may be lost,
only while it is the optimizer's own off, and never where the switch is about to come on. Home Assistant gone, nobody sends
it, and the switch comes on. Seen once, that is the proof; until then no off is repeated, so the first long pause is the test.
"""
from __future__ import annotations

import contextlib
from collections.abc import Mapping
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.util import dt as dt_util

from . import duty_ledger, off_restore, write_door
from .arbiter_record import state_for
from .drift import stored_instant
from .entry_config import EntryConfig
from .inputs import switch_reads
from .log_latch import log_held
from .write_record import Sent, delivers_to

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

#: The hold of the power switch.
SUPPLY = "pump_arbiter_supply"
#: An off this near its end is left to run out, and a return this late is still the switch's own.
MARGIN, LATE = timedelta(minutes=2), timedelta(minutes=5)
#: How long a switch may still read on after an off.
ECHO = timedelta(seconds=60)
#: How long a seen return speaks for the switch.
PROOF_FOR = timedelta(days=60)
#: Entry -> when the off that stands was last sent.
_SENT: WeakKeyDictionary[Any, datetime] = WeakKeyDictionary()


def on_off_service(entity_id: str, on: bool) -> tuple[str, str]:
    """The ``(domain, service)`` that switches ``entity_id`` on or off (#1526).

    Routed by the target's own domain: Home Assistant resolves
    ``switch.turn_on`` only against ``switch.*`` entities, and the heat-pump
    slot also accepts ``input_boolean`` and ``climate`` targets.
    """
    return entity_id.split(".", 1)[0], "turn_on" if on else "turn_off"


async def send(hass: Any, entity_id: str, on: float) -> Sent:
    return await write_door.call(hass, *on_off_service(entity_id, bool(on)), {"entity_id": entity_id})


def limit(config: Any) -> timedelta | None:
    """The switch's own time, where one is entered for a switch that takes an off again: a helper passes no repeat on."""
    cfg = EntryConfig.from_mapping(config)
    minutes = cfg.heat_pump_switch_return_minutes
    return timedelta(minutes=minutes) if minutes and str(cfg.heat_pump_switch_entity or "").startswith("switch.") else None


def _record(entry: Any, config: Any, now: datetime, **found: bool) -> bool | None:
    """Whether the switch as entered came back by itself (``came``), lately; None not known. With ``came`` given: note it."""
    kept, cfg = off_restore.consumer_state(entry, SUPPLY), EntryConfig.from_mapping(config)
    of = {"entity": cfg.heat_pump_switch_entity, "minutes": cfg.heat_pump_switch_return_minutes}
    if found:
        kept["timer"] = {**of, "at": now.isoformat(), **found}
    row: Mapping[str, Any] = kept.get("timer") or {}
    at = stored_instant(row.get("at"))
    lately = at is not None and now - at < PROOF_FOR and of.items() <= row.items()
    return bool(row.get("came")) if lately else None


came_back = _record


def came_on(config: Any, entry: Any) -> None:
    """The held switch came on without an order or a person: the proof, where it was time."""
    sent, time, now = _SENT.pop(entry, None), limit(config), dt_util.now()
    if sent is not None and time is not None and time - MARGIN <= now - sent <= time + LATE:
        _record(entry, config, now, came=True)


def going_off(entry: Any, now: datetime) -> bool:
    """Whether a timed off was sent so lately that the switch may still read on."""
    sent = _SENT.get(entry)
    return sent is not None and now - sent < ECHO


def _last_on(entry: Any) -> bool:
    """Whether the last order that landed was our on, which the switch does not show yet."""
    return bool(getattr(off_restore.held_for(entry, SUPPLY), "written", None))


def off_again(entry: Any, config: Any, now: datetime) -> bool:
    """Whether an off goes to a switch that already reads off."""
    time, sent = limit(config), _SENT.get(entry)
    if time is None:
        return True
    if off_restore.held_for(entry, SUPPLY) is None or _last_on(entry):
        return False  # somebody else's off, or our on is on its way
    if sent is None:
        return True  # a new run: its age is unknown
    age = now - sent
    return not time - MARGIN <= age <= time + LATE and age >= (time / 4 if _record(entry, config, now) else time)


async def switch_supply(hass: Any, entry: HeatPumpOptimizerConfigEntry, config: Any, entity_id: str, on: bool, reason: str) -> Sent:
    """Write the pump's power switch (one writer; off arms :data:`SUPPLY`; notes ``reason``); errors latched.

    Armed, booked and disarmed only for a switch that hears the call; one that is away is owed (D16-s2-76).
    Before a timed off the owner's mode and set-point are lent back, as the switch comes on to what it finds."""
    if log_held(entry, f"supply_away:{entity_id}", not delivers_to(hass.states.get(entity_id)),
                "Heat pump switch %s is missing or unavailable: not switched until it is back", entity_id):
        return Sent.OWED
    if on or limit(config) is None:
        return await _order(hass, entry, config, entity_id, on, reason)
    now, coord = dt_util.now(), getattr(entry, "runtime_data", None)
    if switch_reads(hass, entity_id) is False and not _last_on(entry):
        if not off_again(entry, config, now):
            return Sent.HELD
        if (sent := _SENT.get(entry)) is not None and now - sent > (limit(config) or now - sent) + LATE:
            _record(entry, config, now, came=False)
        return await _order(hass, entry, config, entity_id, on, reason)
    async with contextlib.nullcontext() if coord is None else state_for(coord).lock:  # no pass writes between the two
        await off_restore.async_restore(hass, entry, config, off_restore.TIMED)
        return await _order(hass, entry, config, entity_id, on, reason)


async def _order(hass: Any, entry: HeatPumpOptimizerConfigEntry, config: Any, entity_id: str, on: bool, reason: str) -> Sent:
    key = f"supply_write:{entity_id}"
    try:
        async with off_restore.writing(hass, entry, SUPPLY):  # armed and sent before any restore of it
            if not await (off_restore.may_write(hass, entry) if on else off_restore.async_arm(hass, entry, config, SUPPLY)):
                return Sent.HELD
            if on:
                _SENT.pop(entry, None)  # before it is sent: its own echo is no return
            if sent := await send(hass, entity_id, on):
                if on and switch_reads(hass, entity_id):  # the hold is over: a later off is not this one
                    await off_restore.async_disarm(hass, entry, SUPPLY)
                elif not on and limit(config) is not None:
                    _SENT[entry] = dt_util.now()
                log_held(entry, key, False)
                if (coord := getattr(entry, "runtime_data", None)) is not None:
                    duty_ledger.note_write(state_for(coord), dt_util.now(), "supply", entity_id, bool(on), reason)
                await off_restore.landed(entry, SUPPLY, float(on))
            return sent
    except Exception as err:  # noqa: BLE001 -- the next tick writes again
        log_held(entry, key, True, "Error toggling heat pump switch %s: %s", entity_id, err, exc_info=err)
        return write_door.owed(hass, entity_id)


async def renew(held: Any, wiring: Any, now: datetime) -> None:
    """The minute tick: send a standing off again in time. Nothing is decided here; the cycle and the step tick own the command."""
    inp = wiring.inputs()
    switch = EntryConfig.from_mapping(inp.config).heat_pump_switch_entity
    if limit(inp.config) is None or inp.entry_released or inp.plan_stale or held.supply_held \
            or switch_reads(inp.hass, switch) is not False:
        return
    if off_again(inp.entry, inp.config, now):
        await wiring.write(False)
        held.supply_owed = False  # the next tick asks again; a retry would derive the command anew

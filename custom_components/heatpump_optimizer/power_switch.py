"""The pump's power switch: its one writer (:func:`switch_supply`).

Every order to the power switch goes through :func:`send` and :func:`switch_supply`
so one module owns the switch's domain routing (#1526), its hold (:data:`SUPPLY`),
and its error latch.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from homeassistant.util import dt as dt_util

from . import duty_ledger, off_restore, write_door
from .arbiter_record import state_for
from .inputs import switch_reads
from .log_latch import log_held
from .write_record import Sent, delivers_to

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

#: The hold of the power switch.
SUPPLY = "pump_arbiter_supply"


def on_off_service(entity_id: str, on: bool) -> tuple[str, str]:
    """The ``(domain, service)`` that switches ``entity_id`` on or off (#1526).

    Routed by the target's own domain: Home Assistant resolves
    ``switch.turn_on`` only against ``switch.*`` entities, and the heat-pump
    slot also accepts ``input_boolean`` and ``climate`` targets.
    """
    return entity_id.split(".", 1)[0], "turn_on" if on else "turn_off"


async def send(hass: Any, entity_id: str, on: float) -> Sent:
    return await write_door.call(hass, *on_off_service(entity_id, bool(on)), {"entity_id": entity_id},
                                 lambda: switch_reads(hass, entity_id) is bool(on))


async def switch_supply(hass: Any, entry: HeatPumpOptimizerConfigEntry, config: Any, entity_id: str, on: bool, reason: str) -> Sent:
    """Write the pump's power switch (one writer; off arms :data:`SUPPLY`; notes ``reason``); errors latched.

    Armed, booked and disarmed only for a switch that hears the call; one that is away is owed (D16-s2-76)."""
    key = f"supply_write:{entity_id}"
    if log_held(entry, f"supply_away:{entity_id}", not delivers_to(hass.states.get(entity_id)),
                "Heat pump switch %s is missing or unavailable: not switched until it is back", entity_id):
        return Sent.OWED
    try:
        async with off_restore.writing(hass, entry, SUPPLY):  # armed and sent before any restore of it
            if not await (off_restore.may_write(hass, entry) if on else off_restore.async_arm(hass, entry, config, SUPPLY)):
                return Sent.HELD
            if sent := await send(hass, entity_id, on):
                if on and switch_reads(hass, entity_id):  # the hold is over: a later off is not this one
                    await off_restore.async_disarm(hass, entry, SUPPLY)
                log_held(entry, key, False)
                if (coord := getattr(entry, "runtime_data", None)) is not None:
                    duty_ledger.note_write(state_for(coord), dt_util.now(), "supply", entity_id, bool(on), reason)
                await off_restore.landed(entry, SUPPLY, float(on))
            return sent
    except Exception as err:  # noqa: BLE001 -- the next tick writes again
        log_held(entry, key, True, "Error toggling heat pump switch %s: %s", entity_id, err, exc_info=err)
        return write_door.owed(hass, entity_id)

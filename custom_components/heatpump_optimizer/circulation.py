"""The circulation pumps' one owner: the write, the record of it, the restore (ADR-004).

The hot-water circulation pump follows the user's hot-water windows and the
space circulation pump the plan (``pump_schedule`` decides both; the
coordinator hands the decision here). Each is commanded once per state
change. Every write arms :mod:`off_restore` first, which captures the pump's
state before the first one. The pump is returned to that state when the
optimizer lets go, on Off and on unload, so a pump the user had switched off
stays off (hacs/default#14201). The space pump, whose command is cut from the
plan, is returned for a stale plan too. A pump whose state reads neither on nor
off is not commanded until it does: no state is known to return it to, and a
fixed one switched on a pump the user had off (D6-s6-14). A record an earlier
release armed with no state captured restores on, that release's fixed
hand-back. A restore that lands empties the record, so the
first command after it is sent whatever was last sent.

The record is kept per config entry, as :mod:`off_restore` keys everything,
so the restore reaches it with no coordinator.
"""
from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.core import HomeAssistant

from . import off_restore
from .entry_config import EntryConfig
from .inputs import delivers_to

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

_LOGGER = logging.getLogger(__name__)

#: The off-restore keys, which are also the pumps' names here.
SPACE = "circulation_space"
DHW = "circulation_dhw"
_ENTITY_OF = {SPACE: lambda c: c.space_circulation_pump_entity, DHW: lambda c: c.vvc_pump_entity}

#: Config entry -> entity -> the state last commanded; a failed command is not recorded.
_COMMANDED: WeakKeyDictionary[Any, dict[str, bool]] = WeakKeyDictionary()


def commanded(entry: HeatPumpOptimizerConfigEntry) -> dict[str, bool]:
    """The entry's record: what each pump was last told, empty before any command."""
    return _COMMANDED.setdefault(entry, {})


async def _send(hass: HomeAssistant, entity_id: str, on: float) -> None:
    await hass.services.async_call(
        "homeassistant", "turn_on" if on else "turn_off", {"entity_id": entity_id}, blocking=True,
    )


async def command(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, pump: str, on: bool, reason: str) -> None:
    """Switch ``pump`` (:data:`SPACE` or :data:`DHW`) where ``on`` is a change; never raises.

    Recorded only after the call succeeded: a command that failed (entity
    briefly unavailable) is sent again on the next cycle, not remembered as
    done. A write the restore cannot be armed for is not sent.
    """
    entity_id = _ENTITY_OF[pump](EntryConfig.from_mapping(config))
    record = commanded(entry)
    if not entity_id or record.get(entity_id) == on or not delivers_to(hass.states.get(entity_id)):
        return
    try:
        async with off_restore.writing(hass, entry, pump):  # armed and sent before any restore of it
            if not await off_restore.async_arm(hass, entry, config, pump):
                return
            await _send(hass, entity_id, on)
    except Exception as err:  # noqa: BLE001 - a pump must never kill the cycle
        _LOGGER.warning("Could not command pump %s: %s", entity_id, err)
        return
    _LOGGER.info("Pump %s → %s: %s", entity_id, "turn_on" if on else "turn_off", reason)
    record[entity_id] = on


def _reading(hass: HomeAssistant, entity_id: str) -> float | None:
    """The pump's state as a restore value: 1.0 on, 0.0 off, None for any other state."""
    return {"on": 1.0, "off": 0.0}.get(str(getattr(hass.states.get(entity_id), "state", "")))


def _pump_restored(entry: HeatPumpOptimizerConfigEntry, entity_id: str, _value: float) -> None:
    """The restore returned the pump to its prior state: the record of it goes."""
    commanded(entry).pop(entity_id, None)


def _register(pump: str, stale: bool, cooling: bool) -> None:
    def restorer(config: Any) -> off_restore.Restorer | None:
        entity_id = _ENTITY_OF[pump](EntryConfig.from_mapping(config))
        return off_restore.Restorer(
            str(entity_id), _send, baseline_of=_reading, restored=_pump_restored, unread_value=1.0,
        ) if entity_id else None

    off_restore.register_consumer(pump, restorer, _send, restored=_pump_restored, stale=stale, cooling=cooling)


_register(SPACE, stale=True, cooling=True)  # the space circuit carries the cooling
_register(DHW, stale=False, cooling=False)  # the tap-water loop, no season's

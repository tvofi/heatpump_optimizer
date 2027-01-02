"""The hold ledger's record as v12.0.0 and earlier releases saved it, read once as the one of today.

Until v12.0.0 an entry of ``off_restore``'s store that had a fixed value to go
back to was ``null`` and named no entity, and the pump's mode, set-point,
silent switch and night registers were one such entry (:data:`ROW`), what each
was written and had read before standing in the pump arbiter's store. An update
changes no option, so the config read at the first load after it still names
the entities those values were written to.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant

from . import pump_mode
from .arbiter_record import NIGHT_KEYS, SLOTS, store_of, writable
from .const import finite_float
from .entry_config import EntryConfig
from .pump_slots import HOLD_KEYS, as_held, slot_entity
from .store import load_mapping

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

#: The one entry that stood for the mode, the hot-water set-point, the silent switch and the night registers.
ROW = "pump_arbiter_row"
#: What an entry with no value went back to where its writer has no fixed one: the circulation pumps ran (D6-s6-14).
_UNREAD = {"circulation_space": 1.0, "circulation_dhw": 1.0}


def older(raw: Mapping[str, Any]) -> list[str]:
    """The keys of ``raw`` whose entry names no entity: ``null``, or a bare number. Anything else is unusable, and stays for
    the ledger to refuse: read as ``null`` it would switch on a pump that was off (D1-s2-08)."""
    armed = raw.get("armed")
    return [str(key) for key, entry in armed.items() if entry is None or finite_float(entry) is not None] if isinstance(armed, Mapping) else []


async def async_migrated(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, raw: Mapping[str, Any], factories: Mapping[str, Callable[[EntryConfig], Any]],
) -> dict[str, Any]:
    """``raw`` with each older entry as a hold on the entity the config names; one whose slot is empty was never given
    back either, and is dropped."""
    config = EntryConfig.from_mapping({**entry.data, **entry.options})
    found = older(raw)
    armed = {key: stored for key, stored in raw["armed"].items() if key not in found}
    for key in found:
        if key == ROW:
            armed |= await _slot_holds(hass, entry, config)
        elif key in factories and (made := factories[key](config)).entity_id:
            fixed = made.neutral is not None
            value = made.neutral if fixed else finite_float(raw["armed"][key])
            armed[key] = {"entity_id": made.entity_id, "value": _UNREAD.get(key) if value is None else value, "fixed": fixed}
    return {**raw, "armed": armed}


async def _slot_holds(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: EntryConfig) -> dict[str, Any]:
    """The holds :data:`ROW` stood for, one per slot the arbiter's record or that release's rule names and a service can write.

    Without the value last written: that record was saved after a call and never moved by one that raised, so it may be
    older than the pump. An exit then writes the value before once more than it may need to."""
    record = await load_mapping(store_of(hass, entry.entry_id), "the pump duty record") or {}
    written, before = (found if isinstance(found := record.get(k), Mapping) else {} for k in ("written", "night_before"))
    sent = {slot: pair[0] for slot, pair in written.items() if isinstance(pair, (list, tuple)) and pair and writable(slot, pair[0])}
    rest = _rested(hass, config, "silent" in sent) | {slot: value for slot, value in before.items() if writable(slot, value)}
    named = [slot for slot in (*SLOTS, *NIGHT_KEYS) if slot != "space_setpoint" and slot in {**rest, **sent}]
    return {HOLD_KEYS[slot]: {"entity_id": entity, "value": as_held(rest.get(slot))} for slot in named if (entity := _written_to(config, slot))}


def _written_to(config: EntryConfig, slot: str) -> str | None:
    """The slot's entity, where a service can write it: a mode may be read from a sensor."""
    entity = slot_entity(config, slot)
    return entity if entity and entity.partition(".")[0] not in ("sensor", "binary_sensor") else None


def _rested(hass: HomeAssistant, config: EntryConfig, silent: bool) -> dict[str, Any]:
    """What that release gave back whatever its record named: the configured set-point, Heating + DHW where the select
    offers it, and off for a silent switch it wrote with no reading kept."""
    select = hass.states.get(config.heat_pump_mode_entity) if config.heat_pump_mode_entity else None
    offered = not getattr(select, "attributes", {}).get("options") or pump_mode.option_for(select, pump_mode.MODE_HEAT_DHW)
    return {"mode": pump_mode.MODE_HEAT_DHW if offered else None, "dhw_setpoint": config.dhw_setpoint,
            **({"silent": False} if silent else {})}

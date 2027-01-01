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

from . import pump_mode
from .arbiter_record import NIGHT_KEYS, SLOTS, store_of, writable
from .const import finite_float
from .entry_config import EntryConfig
from .pump_slots import HOLD_KEYS, slot_entity
from .store import load_mapping

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

#: The one entry that stood for the mode, the hot-water set-point, the silent switch and the night registers.
ROW = "pump_arbiter_row"
#: What an entry with no value went back to where its writer has no fixed one: the circulation pumps ran (D6-s6-14).
_UNREAD = {"circulation_space": 1.0, "circulation_dhw": 1.0}


def older(raw: Mapping[str, Any]) -> list[str]:
    """The keys of ``raw`` whose entry names no entity."""
    armed = raw.get("armed")
    return [str(key) for key, entry in armed.items() if not isinstance(entry, Mapping)] if isinstance(armed, Mapping) else []


async def async_migrated(
    hass: Any, entry: HeatPumpOptimizerConfigEntry, raw: Mapping[str, Any], factories: Mapping[str, Callable[[EntryConfig], Any]],
) -> dict[str, Any]:
    """``raw`` with each older entry as a hold on the entity the config names; one whose slot is empty was never given
    back either, and is dropped."""
    config = EntryConfig.from_mapping({**entry.data, **entry.options})
    armed = {key: stored for key, stored in raw["armed"].items() if isinstance(stored, Mapping)}
    for key in older(raw):
        if key == ROW:
            armed |= await _row(hass, entry, config)
        elif key in factories and (made := factories[key](config)).entity_id:
            fixed = made.neutral is not None
            value = made.neutral if fixed else finite_float(raw["armed"][key])
            armed[key] = {"entity_id": made.entity_id, "value": _UNREAD.get(key) if value is None else value, "fixed": fixed}
    return {**raw, "armed": armed}


async def _row(hass: Any, entry: HeatPumpOptimizerConfigEntry, config: EntryConfig) -> dict[str, Any]:
    """The holds :data:`ROW` stood for. Mode and set-point went back to Heating + DHW and the configured set-point
    whether the arbiter's record still named a write or not; the others to what they read before, where that was kept."""
    record = await load_mapping(store_of(hass, entry.entry_id), "the pump duty record") or {}
    written, before = (found if isinstance(found := record.get(k), Mapping) else {} for k in ("written", "night_before"))
    rest: dict[str, Any] = {"mode": pump_mode.MODE_HEAT_DHW, "dhw_setpoint": config.dhw_setpoint}
    if "silent" in written:  # an older release wrote it and kept no reading: not silent
        rest["silent"] = False
    rest |= {slot: value for slot, value in before.items() if writable(slot, value)}
    holds: dict[str, Any] = {}
    for slot in (*SLOTS, *NIGHT_KEYS):
        entity, pair = slot_entity(config, slot), written.get(slot)
        sent = pair[0] if isinstance(pair, (list, tuple)) and pair and writable(slot, pair[0]) else None
        if entity and slot in HOLD_KEYS and (slot in rest or sent is not None):
            holds[HOLD_KEYS[slot]] = {"entity_id": entity, "value": _stored(rest.get(slot)), "written": _stored(sent)}
    return holds


def _stored(value: Any) -> Any:
    """A switch's flag as the number a hold keeps."""
    return float(value) if isinstance(value, bool) else value

"""The arbiter's entity slots: which entity fills one, what it reads, whether that differs, what writes it.

A slot is one value the arbiter holds on the pump: the mode, the two
set-points, the silent switch (``arbiter_record.SLOTS``) and the GCHV
night-mode registers (``arbiter_record.NIGHT_KEYS``). When and why one is
written is :mod:`pump_arbiter`'s.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant

from . import pump_mode, quiet_windows, write_door
from .arbiter_record import NIGHT_KEYS, OWN_VALUE_SLOTS, SLOTS
from .entry_config import EntryConfig
from .inputs import parse_bool, read_setpoint, write_setpoint, write_setpoint_c
from .log_latch import log_held
from .modbus_prefill import night_mode_write_ids, package_prefix

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

#: Slot -> its hold's key in :data:`off_restore.HOLDS`: one hold per slot.
HOLD_KEYS = {
    "mode": "pump_arbiter_mode",
    "dhw_setpoint": "pump_arbiter_dhw_setpoint",
    "space_setpoint": "pump_arbiter_space",
    "silent": "pump_arbiter_silent",
    "night_start_hour": "pump_arbiter_night_start_hour",
    "night_start_minute": "pump_arbiter_night_start_minute",
    "night_end_hour": "pump_arbiter_night_end_hour",
    "night_end_minute": "pump_arbiter_night_end_minute",
}

#: A set-point reading this far from the value, K, still reads as the value.
SETPOINT_TOLERANCE = 0.3

def entities(config: Any) -> dict[str, Any]:
    """Slot -> the configured entity id.

    The silent slot is the capacity-limited entity only while that entity
    is a switch the arbiter can hold. A binary sensor stays a reading.
    """
    cfg = EntryConfig.from_mapping(config)
    silent = cfg.heat_pump_capacity_limited_entity
    return {
        "mode": cfg.heat_pump_mode_entity,
        "dhw_setpoint": cfg.dhw_setpoint_entity,
        "space_setpoint": cfg.space_setpoint_entity,
        "silent": silent if quiet_windows.silent_control_usable(silent) else None,
    }


def slot_entity(config: Any, slot: str) -> Any:
    """The entity id for ``slot``, including the GCHV night-mode numbers."""
    if slot in NIGHT_KEYS:
        prefix = package_prefix(EntryConfig.from_mapping(config).heat_pump_capacity_limited_entity)
        return None if not prefix else night_mode_write_ids(prefix).get(NIGHT_KEYS[slot])
    return entities(config).get(slot)


def written_entities(config: Any) -> list[Any]:
    """Every slot's entity the settings have the arbiter write: without a silent window the silent switch and the
    night registers are the pump's own."""
    silent = quiet_windows.silent_rows(EntryConfig.from_mapping(config).quiet_silent_windows)
    return [slot_entity(config, slot) for slot in (*SLOTS, *NIGHT_KEYS) if silent or slot not in OWN_VALUE_SLOTS]


def observed(hass: HomeAssistant, config: Any, slot: str) -> Any:
    """``slot``'s reading, or ``None`` when there is none: an unavailable select is not a mode."""
    return slot_reading(hass, slot, slot_entity(config, slot))


def slot_reading(hass: HomeAssistant, slot: str, entity: Any) -> Any:
    """:func:`observed` of ``entity``, whatever the config names now."""
    raw: Any = getattr(hass.states.get(entity) if entity else None, "state", None)
    if slot in NIGHT_KEYS:
        try:
            return int(round(float(raw)))
        except (TypeError, ValueError, OverflowError):
            return None
    if slot == "mode":
        return raw if pump_mode.resolve(raw) is not None else None
    if slot == "silent":
        return None if raw is None else parse_bool(raw)
    return read_setpoint(hass, entity)


def differs(slot: str, observed: Any, value: Any) -> bool:
    """``observed`` is the select's state for the mode, degC for a set-point."""
    if slot in NIGHT_KEYS:
        if observed is None or value is None:
            return False
        return int(observed) != int(value)
    if slot == "mode":
        return bool(pump_mode.resolve(observed) != value)
    if slot == "silent":
        return bool(observed is not value)
    if observed is None or value is None:
        return False
    return bool(abs(observed - value) > SETPOINT_TOLERANCE)


def service(slot: str, state: Any, value: Any) -> tuple[str, dict[str, Any]] | None:
    """The service and its data that write ``value`` to ``slot``; ``None`` for a number, which ``inputs``' writers send."""
    if slot == "mode":
        return "select_option", {"option": pump_mode.option_for(state, value)}
    if slot == "silent":
        return ("turn_on" if value else "turn_off"), {}
    return None


def as_held(value: Any) -> Any:
    """A slot's value as its hold keeps it: the silent switch's flag as a number."""
    return float(value) if isinstance(value, bool) else value


def own_value(slot: str, hass: HomeAssistant, entity: str) -> Any:
    """What a slot goes back to, read before its first write: a select that offers Heating + DHW to that, the pump's own
    two thermostats in charge; an unread silent switch to off; any other to its reading."""
    read = as_held(slot_reading(hass, slot, entity))
    if slot != "mode":
        return 0.0 if read is None and slot == "silent" else read
    both = pump_mode.option_for(hass.states.get(entity), pump_mode.MODE_HEAT_DHW)
    return pump_mode.MODE_HEAT_DHW if both else pump_mode.resolve(read)


def cools(hass: HomeAssistant, entity: str) -> bool:
    """Whether a person turned the pump to cooling, and the mode is theirs."""
    return bool(pump_mode.capability(getattr(hass.states.get(entity), "state", None)).cooling)


async def put(slot: str, hass: HomeAssistant, entity: str, value: Any) -> Any:
    """The slot's one service call, a night register in its own unit and a set-point in degC; it may raise."""
    made = service(slot, hass.states.get(entity), value)
    if made is not None and made[1].get("option", "") is None:
        raise RuntimeError(f"the select offers no {value}")
    if made is None:
        return await (write_setpoint if slot in NIGHT_KEYS else write_setpoint_c)(hass, entity, value)
    return await write_door.call(hass, entity.split(".", 1)[0], made[0], {"entity_id": entity, **made[1]})


async def send(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, slot: str, entity: str, value: Any) -> bool:
    """:func:`put`; True once it landed. A failure is logged once and retried on the next tick."""
    try:
        if not await put(slot, hass, entity, value):
            raise RuntimeError("it is away, or takes no value on its step in its range")
    except Exception as err:  # noqa: BLE001 - retried on the next tick
        log_held(entry, f"arbiter_write:{slot}", True, "Pump duty: writing %s to %s failed: %s", value, entity, err)
        return False
    log_held(entry, f"arbiter_write:{slot}", False)
    return True

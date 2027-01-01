"""The off restore of the two numbers the cycle writes (ADR-004).

The compressor frequency (``freq_control.FrequencyWatchdog``) and the mixing
valve's target (``mixing_valve.ValveTarget``) are each restored to the
reading captured before the first write, on Off, on unload and on a stale
plan; the valve also while the pump's mode reads cooling. The frequency is
restored on a compressor declared on/off too (:func:`async_release_on_off`). A restore that
lands empties its owner's record, so the first command after it is sent
whatever was last sent.

The owners are kept per config entry, as :mod:`off_restore` keys everything,
so the restore reaches them with no coordinator.
"""
from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from . import fault_hold, mixing_valve, off_restore, write_door
from .entry_config import EntryConfig
from .freq_control import FrequencyWatchdog, stands_down_on_off
from .inputs import number_reading, read_setpoint, setpoint_grid, write_setpoint, write_setpoint_c
from .log_latch import log_held
from .write_record import NOT_HELD_RETRY_S, Sent, delivers_to

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

_LOGGER = logging.getLogger(__name__)

#: The caller's word on an arm: False once the step the value belongs to has ended.
ArmStep = Callable[[Awaitable[bool]], Awaitable[bool]]

#: The off-restore keys of the two numbers.
FREQUENCY_RESTORE = "compressor_frequency"
VALVE_RESTORE = "mixing_valve_target"


def _register_number_restore(key: str, entity_of: Any, restored: Any, write: Any, reading: Any, *, cooling: bool) -> None:
    """Register the entity ``entity_of(config)`` under ``key``; ``restored`` empties its owner's record."""
    def restorer(config: Any) -> off_restore.Restorer | None:
        entity_id = entity_of(EntryConfig.from_mapping(config))
        return off_restore.Restorer(
            str(entity_id), write, baseline_of=reading, restored=restored, write_unread=True) if entity_id else None

    off_restore.register_consumer(key, restorer, write, stale=True, cooling=cooling)


#: Config entry -> the two numbers' write owners, set by the entry's
#: coordinator (:func:`bind`).
_NUMBER_OWNERS: WeakKeyDictionary[Any, tuple[FrequencyWatchdog, mixing_valve.ValveTarget]] = WeakKeyDictionary()


def bind(entry: HeatPumpOptimizerConfigEntry, frequency: FrequencyWatchdog, valve: mixing_valve.ValveTarget) -> None:
    """Hand the entry's two write owners to their restores."""
    _NUMBER_OWNERS[entry] = (frequency, valve)


def _frequency_restored(entry: HeatPumpOptimizerConfigEntry, _entity_id: str, _value: float) -> None:
    if (owners := _NUMBER_OWNERS.get(entry)) is not None:
        owners[0].stand_easy()


def _valve_restored(entry: HeatPumpOptimizerConfigEntry, _entity_id: str, _value: float) -> None:
    if (owners := _NUMBER_OWNERS.get(entry)) is not None:
        owners[1].handed_back()


def _number_reading(hass: HomeAssistant, entity_id: str) -> float | None:
    """The entity's state as a number in its own unit, or ``None`` (``inputs.number_reading``)."""
    value: float | None = getattr(number_reading(hass, entity_id), "value", None)
    return value


_register_number_restore(FREQUENCY_RESTORE, lambda c: c.compressor_freq_entity, _frequency_restored, write_setpoint, _number_reading,
                         cooling=False)  # the compressor serves hot water in cooling too
_register_number_restore(VALVE_RESTORE, lambda c: c.mixing_valve_write_entity, _valve_restored, write_setpoint_c, read_setpoint,
                         cooling=True)  # the space circuit's


async def _valve_write_problem(hass: HomeAssistant, entity_id: str, target_c: float) -> str | None:
    """Write the valve target; ``None`` when written, else why it was not.

    A failure is swallowed into the reason, so a balky valve never breaks
    planning. The target caps what the valve delivers, so it rounds down onto
    the entity's step.
    """
    try:
        sent = await write_setpoint_c(hass, entity_id, target_c, rounding="down")
    except Exception as err:  # noqa: BLE001 - never break planning
        return f"could not be commanded: {err}"
    if sent is Sent.HELD:
        return (f"is a {entity_id.split('.', 1)[0]}; smart_write can command "
                "number, input_number and climate entities with a step inside their range")
    return None if sent else "is unavailable"


def _shown_target(state: Any) -> Any:
    """The target a valve's state shows: a climate's attribute, a number's state."""
    return (getattr(state, "attributes", None) or {}).get("temperature", getattr(state, "state", None))


async def command_valve(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: EntryConfig, valve: mixing_valve.ValveTarget,
    target_c: float, arm_step: ArmStep,
) -> Sent:
    """Write the valve target where it is due; a valve that is away is owed (D16-s2-02)."""
    entity_id = str(config.mixing_valve_write_entity)
    if not delivers_to(state := hass.states.get(entity_id)):
        return Sent.OWED
    sent = await off_restore.in_flight(hass, entry, VALVE_RESTORE, valve.command(
        target_c, lambda: arm_step(off_restore.async_arm(hass, entry, config, VALVE_RESTORE)),
        lambda value_c: _valve_write_problem(hass, entity_id, value_c), setpoint_grid(hass, entity_id),
        state, read_setpoint(hass, entity_id), dt_util.utcnow().timestamp()))
    log_held(entry, "valve_not_held", valve.standing.misses >= 2,
             "Valve write entity %s does not keep its target: sent again every %d h", entity_id, NOT_HELD_RETRY_S // 3600)
    if sent is not Sent.HELD:
        log_held(entry, "valve_write", not sent, "Valve write entity %s %s", entity_id, valve.problem)
    if sent:
        off_restore.watch_person(hass, entry, entity_id, lambda: valve.standing, _shown_target)
        _LOGGER.info("Commanded mixing valve target %.1f °C via %s", valve.commanded_c, entity_id)
    return write_door.owed(hass, entity_id) if sent is Sent.OWED else sent


async def command_frequency(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: EntryConfig, watchdog: FrequencyWatchdog,
    hz: float, arm_step: ArmStep,
) -> Sent:
    """Write the compressor frequency where it is due; a failure is logged once and owed, as is a number that is away."""
    entity_id = str(config.compressor_freq_entity)
    if not delivers_to(hass.states.get(entity_id)):
        return Sent.OWED
    try:
        sent = await off_restore.in_flight(hass, entry, FREQUENCY_RESTORE, watchdog.command(
            hz, lambda: arm_step(off_restore.async_arm(hass, entry, config, FREQUENCY_RESTORE)),
            lambda value: write_setpoint(hass, entity_id, value)))
    except Exception as err:  # noqa: BLE001 - never break the cycle
        log_held(entry, "freq_write", True, "Error commanding compressor frequency: %s", err, exc_info=err)
        return write_door.owed(hass, entity_id)
    if sent:
        log_held(entry, "freq_write", False)
        _LOGGER.info("Commanded compressor frequency %.1f Hz via %s", hz, entity_id)
    return sent


async def async_release_on_off(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any) -> None:
    """Hand back a frequency an earlier release wrote on a compressor declared on/off (D12-s3-05),
    held as every write is while a fault is latched."""
    if stands_down_on_off(config) and not fault_hold.held(entry):
        await off_restore.async_restore(hass, entry, config, "on_off", only={FREQUENCY_RESTORE: True})

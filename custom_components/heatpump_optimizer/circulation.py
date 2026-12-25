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

The space pump's tank stop (``pump_schedule.tank_stop``) is remembered here too:
whether it holds, since when, and whether it, not today's rule, is why the pump
stands. A restore and every pass that does not drive the pump forget it, so no
old stop is there when the plan returns; a restart remembers none. When Home
Assistant stops, which restores nothing, a pump only that stop holds is told to
run (:func:`async_stop`), so no house is left without circulation by a stop the
integration is no longer there to end.

The record is kept per config entry, as :mod:`off_restore` keys everything,
so the restore reaches it with no coordinator.
"""
from __future__ import annotations

import logging
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any
from weakref import WeakKeyDictionary

from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import HomeAssistant

from . import away, off_restore, pump_schedule, rooms
from .entry_config import EntryConfig
from .inputs import delivers_to
from .learning_freeze import PUMP_MIXED, PUMP_STILL

_LOGGER = logging.getLogger(__name__)

#: The off-restore keys, which are also the pumps' names here.
SPACE = "circulation_space"
DHW = "circulation_dhw"
_ENTITY_OF = {SPACE: lambda c: c.space_circulation_pump_entity, DHW: lambda c: c.vvc_pump_entity}

#: Config entry -> entity -> the state last commanded; a failed command is not recorded.
_COMMANDED: WeakKeyDictionary[Any, dict[str, bool]] = WeakKeyDictionary()


@dataclass
class _Standing:
    """Per config entry: the tank stop, and what the space pump's entity did since the last cycle."""

    tank: pump_schedule.TankStop = field(default_factory=pump_schedule.TankStop)
    #: today's rule would run the pump: the stop alone holds it
    alone: bool = False
    #: Home Assistant is stopping: the last command is on its way, no other follows it
    ending: bool = False
    #: the entity's reading and its ``last_changed`` at the last cycle
    seen: tuple[float | None, Any] = (None, None)
    #: ``learning_freeze.Facts.space_pump``
    flow: str | None = None


_STANDING: WeakKeyDictionary[Any, _Standing] = WeakKeyDictionary()


def _standing(entry: Any) -> _Standing:
    return _STANDING.setdefault(entry, _Standing())


def commanded(entry: Any) -> dict[str, bool]:
    """The entry's record: what each pump was last told, empty before any command."""
    return _COMMANDED.setdefault(entry, {})


async def _send(hass: HomeAssistant, entity_id: str, on: float) -> None:
    await hass.services.async_call(
        "homeassistant", "turn_on" if on else "turn_off", {"entity_id": entity_id}, blocking=True,
    )


async def command(hass: HomeAssistant, entry: Any, config: Any, pump: str, on: bool, reason: str) -> None:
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


def forget_stop(entry: Any) -> None:
    """The space pump is not ours to stop now: no stop, nor its clock, is remembered."""
    held = _standing(entry)
    held.tank, held.alone = pump_schedule.TankStop(), False


@dataclass(frozen=True)
class SpaceFacts:
    """What one pass decides the space pump on, gathered by the coordinator."""

    now: datetime
    result: Any
    action: Mapping[str, Any]
    params: Any
    opt_config: Any
    state: Any
    away_state: Any
    holidays: frozenset[date]
    listed: Sequence[rooms.RoomReading]
    #: the zones beside their floors now, or those of a state handed in (``pump_schedule.floor_rails``)
    rails_of: Callable[..., list[tuple[float, float]]]
    #: a configured reading's value this cycle, None unread (``InputHealth.live``)
    live: Callable[[str], float | None]
    outdoor_c: float | None
    #: boost, a fixed mode, a fault hold or a second source heating: the plan does not decide
    overridden: bool
    #: outside heat is detected now
    fired: bool


def _house(config: Any, space: SpaceFacts) -> pump_schedule.TankHouse:
    top_c, target_c = away.delivered_band(space.opt_config, space.away_state, space.now, space.holidays)
    return pump_schedule.TankHouse(
        allowed=not space.overridden and bool(space.result is not None and space.result.power_schedule),
        rails=space.rails_of(pump_schedule.read_zones(space.state, space.live, space.listed, space.params.two_floors)),
        top_c=top_c, target_c=max(target_c, rooms.highest_target_c(space.listed, top_c)), outdoor_c=space.outdoor_c,
        fired_c=pump_schedule.fired_store_c(space.params, config, space.live, space.fired),
        ceiling_c=space.params.buffer_max_temp)


async def async_drive_space(hass: HomeAssistant, entry: Any, config: Any, space: SpaceFacts) -> None:
    """The space pump's command: today's answer, less the stop a proven tank adds (``pump_schedule``)."""
    held = _standing(entry)
    if held.ending:
        return
    on, reason = pump_schedule.space_pump_follows(
        space.result, space.action, space.now, space.opt_config.dt_hours, space.rails_of(),
        space.state.outdoor_temperature)
    held.tank = pump_schedule.tank_stop(_house(config, space), held.tank, space.now) \
        if pump_schedule.tank_between(space.params, config) else pump_schedule.TankStop()
    held.alone = on and held.tank.holds
    if held.alone:
        on, reason = False, "the rooms are warm; the heat stays in the tank"
    await command(hass, entry, config, SPACE, on, reason)


def observe_flow(hass: HomeAssistant, entry: Any, config: Any, params: Any) -> None:
    """Once per cycle, before a learner asks: what the space pump did since the last one.

    The entity's reading, never the command's. Judged only behind a proven tank;
    without a pump entity too every sample is judged as if none stood."""
    held, entity_id = _standing(entry), _ENTITY_OF[SPACE](EntryConfig.from_mapping(config))
    if not entity_id or not pump_schedule.tank_between(params, config):
        held.flow = None
        return
    before = held.seen
    held.seen = now = (_reading(hass, entity_id), getattr(hass.states.get(entity_id), "last_changed", None))
    if now[0] is None or now != before:
        held.flow = PUMP_MIXED
    else:
        held.flow = None if now[0] else PUMP_STILL


def flow_of(entry: Any) -> str | None:
    """``learning_freeze.Facts.space_pump`` for ``entry``, as :func:`observe_flow` last judged it."""
    held = _STANDING.get(entry)
    return None if held is None else held.flow


def async_setup(hass: HomeAssistant, entry: Any, config: Any) -> None:
    """Hand the space pump back at Home Assistant's stop, which unloads no entry (:func:`async_stop`)."""
    async def _stop(_event: Any) -> None:
        await async_stop(hass, entry, config)

    if _ENTITY_OF[SPACE](EntryConfig.from_mapping(config)):
        entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _stop))


async def async_stop(hass: HomeAssistant, entry: Any, config: Any) -> None:
    """Tell a pump that only the tank stop holds to run; then nothing arms any more.

    From the first line no pass commands the pump, and one in flight lands first,
    so the last command it hears is this one. It is sent before
    :func:`off_restore.async_close`, which refuses every later arm."""
    held = _standing(entry)
    held.ending = True
    await off_restore.async_landed(hass, entry, SPACE)
    if not held.alone:
        held.ending = False
        return
    await command(hass, entry, config, SPACE, True, "Home Assistant is stopping")
    await off_restore.async_close(hass, entry)


def _pump_restored(entry: Any, entity_id: str, _value: float) -> None:
    """The restore returned the pump to its prior state: the record of it goes."""
    commanded(entry).pop(entity_id, None)


def _space_restored(entry: Any, entity_id: str, value: float) -> None:
    """:func:`_pump_restored`, and the tank stop with it."""
    _pump_restored(entry, entity_id, value)
    forget_stop(entry)


def _register(pump: str, stale: bool, cooling: bool, restored: off_restore.Restored = _pump_restored) -> None:
    def restorer(config: Any) -> off_restore.Restorer | None:
        entity_id = _ENTITY_OF[pump](EntryConfig.from_mapping(config))
        return off_restore.Restorer(
            str(entity_id), _send, baseline_of=_reading, restored=restored, unread_value=1.0,
        ) if entity_id else None

    off_restore.register_consumer(pump, restorer, _send, restored=restored, stale=stale, cooling=cooling)


_register(SPACE, stale=True, cooling=True, restored=_space_restored)  # the space circuit carries the cooling
_register(DHW, stale=False, cooling=False)  # the tap-water loop, no season's

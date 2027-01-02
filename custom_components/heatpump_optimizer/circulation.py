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
fixed one switched on a pump the user had off (D6-s6-14). A restore that lands empties the record, so the
first command after it is sent whatever was last sent.

Behind a proven tank the space pump also stands while the rooms are warm
(``pump_schedule.tank_stop``; R12-OWNER-CIRCULATION-PLANNING). That stop is
kept per config entry and forgotten when the pump is handed back. What the
learners are told of the pump (``learning_freeze.Facts.space_pump``) is read
from the pump entity's state, never from what was commanded.

The record is kept per config entry, as :mod:`off_restore` keys everything,
so the restore reaches it with no coordinator.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import date, datetime
import logging
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from . import away, heat_curve, off_restore, pump_schedule, rooms
from .const import CONF_OUTDOOR_TEMP_ENTITY
from .entry_config import EntryConfig
from .inputs import InputHealth
from .learning_freeze import PUMP_MIXED, PUMP_STILL
from .log_latch import log_held
from .write_door import call, send_command
from .write_record import NOT_HELD_RETRY_S, Sent, Standing, delivers_to

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry
    from .optimizer import OptimizationConfig, OptimizationResult
    from .thermal_model import ThermalParameters, ThermalState

_LOGGER = logging.getLogger(__name__)

#: The off-restore keys, which are also the pumps' names here.
SPACE = "circulation_space"
DHW = "circulation_dhw"
_ENTITY_OF = {SPACE: lambda c: c.space_circulation_pump_entity, DHW: lambda c: c.vvc_pump_entity}

#: Config entry -> entity -> the state last commanded, 1.0 on; a failed command is not recorded.
_COMMANDED: WeakKeyDictionary[Any, dict[str, Standing]] = WeakKeyDictionary()


@dataclass
class _Standing:
    """Per config entry: the tank stop."""

    tank: pump_schedule.TankStop = field(default_factory=pump_schedule.TankStop)
    #: today's rule would run the pump: the stop alone holds it
    alone: bool = False


@dataclass(frozen=True)
class _Flow:
    """Per coordinator: what the space pump's entity did since the last cycle."""

    #: the entity's reading and its ``last_changed`` at the last cycle
    seen: tuple[float | None, Any] = (None, None)
    #: ``learning_freeze.Facts.space_pump``
    told: str | None = None


_STANDING: WeakKeyDictionary[Any, _Standing] = WeakKeyDictionary()
_FLOWS: WeakKeyDictionary[Any, _Flow] = WeakKeyDictionary()


def _standing(entry: HeatPumpOptimizerConfigEntry) -> _Standing:
    return _STANDING.setdefault(entry, _Standing())


def commanded(entry: HeatPumpOptimizerConfigEntry) -> dict[str, Standing]:
    """The entry's record: what each pump was last told, empty before any command."""
    return _COMMANDED.setdefault(entry, {})


def _service(entity_id: str, on: float) -> tuple[str, str, dict[str, Any]]:
    return "homeassistant", "turn_on" if on else "turn_off", {"entity_id": entity_id}


async def _send(hass: HomeAssistant, entity_id: str, on: float) -> Sent:
    return await call(hass, *_service(entity_id, on), lambda: _reading(hass, entity_id) == on)


async def command(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, pump: str, on: bool, reason: str,
    *, _for_stop: bool = False,
) -> Sent:
    """Switch ``pump`` (:data:`SPACE` or :data:`DHW`) where ``on`` is a change or the pump lost it; never raises.

    Recorded only once it landed: a command that failed is owed to the next
    tick, not remembered as done. One the pump no longer shows is sent again
    (:meth:`.Standing.resend`), unless somebody switched it: one that kept the
    command past its grace and did not go away since was turned by hand. So was
    one that showed a command whose call raised and then another. A
    write the restore cannot be armed for is not sent.
    """
    entity_id = _ENTITY_OF[pump](EntryConfig.from_mapping(config))
    if not entity_id:
        return Sent.HELD
    state, now = hass.states.get(entity_id), dt_util.utcnow().timestamp()
    reading = _shown(state)
    if not delivers_to(state):
        return Sent.OWED
    told = commanded(entry).setdefault(entity_id, Standing())
    again = told.written == on and told.resend(state, reading, 0.0, now)
    log_held(entry, f"pump_not_held:{entity_id}", told.written == on and told.misses >= 2,
             "Pump %s does not keep what it is told: told again every %d h", entity_id, NOT_HELD_RETRY_S // 3600)
    if told.written == on and not again:
        told.asked = None
        return Sent.HELD
    off_restore.watch_switch(hass, entry, entity_id, lambda: commanded(entry).get(entity_id))
    async with off_restore.writing(hass, entry, pump):  # armed and sent before any restore of it
        if not (off_restore.take_stop(entry, pump) if _for_stop else await off_restore.async_arm(hass, entry, config, pump)):
            told.unsent()
            return Sent.HELD
        told.sending(float(on), reading, by_hand=True)
        sent = await send_command(hass, *_service(entity_id, on), owner=entry, key=f"pump_command:{entity_id}",
                          text="Could not command pump %s: %s", args=(entity_id,), arrived=lambda: _reading(hass, entity_id) == on)
    if sent:
        _LOGGER.info("Pump %s → %s: %s", entity_id, "turn_on" if on else "turn_off", reason)
        told.landed(now)
        await off_restore.landed(entry, pump, float(on))
    else:
        told.unsent(now)
    return sent


def _shown(state: Any) -> float | None:
    """What a pump's ``state`` shows: 1.0 on, 0.0 off, None for any other."""
    return {"on": 1.0, "off": 0.0}.get(str(getattr(state, "state", "")))


def _reading(hass: HomeAssistant, entity_id: str) -> float | None:
    """The pump's state as a restore value (:func:`_shown`)."""
    return _shown(hass.states.get(entity_id))


def forget_stop(entry: HeatPumpOptimizerConfigEntry) -> None:
    """The pump is handed back (Off, stale, cooling, a restore that landed): the tank stop goes."""
    held = _standing(entry)
    held.tank, held.alone = pump_schedule.TankStop(), False


def space_stands(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, entity_id: str | None) -> bool:
    """Whether ``entity_id`` stands off for a cause other than the tank stop or a person's switch-off."""
    if not entity_id or _standing(entry).alone or _reading(hass, entity_id) != 0.0:
        return False
    told = commanded(entry).get(entity_id)
    return told is None or told.written != 1.0


@dataclass(frozen=True)
class SpaceFacts:
    """What one pass knows of the space pump."""

    now: datetime
    result: OptimizationResult | None
    action: dict[str, Any]
    params: ThermalParameters
    opt_config: OptimizationConfig
    away_state: away.AwayState
    holidays: frozenset[date]
    listed: Sequence[rooms.RoomReading]
    #: the zones beside their floors
    rails: Sequence[tuple[float, float]]
    state: ThermalState
    #: the cycle's readings; None before the first
    health: InputHealth | None
    #: the forecast's outdoor temperature for now
    forecast_c: float | None
    #: outside heat is detected now
    external_heat: bool
    #: boost, a fixed mode, a fault hold or a second source heating: the plan does not decide
    overridden: bool
    #: the heat pump serves the house now, whatever the plan books: a leg kept, a frost hold, its own thermostats
    served: bool = False


def _house(config: EntryConfig, space: SpaceFacts) -> pump_schedule.TankHouse:
    """The instant :func:`pump_schedule.tank_stop` judges, from this cycle's readings alone."""
    health, params, listed = space.health or InputHealth(), space.params, space.listed
    top_c, target_c = away.delivered_band(space.opt_config, space.away_state, space.now, space.holidays)
    floor = space.rails[0][1] if space.rails else 0.0  # no zone groups here: one house, one floor
    seen = pump_schedule.read_zones(space.state, health, listed, params.two_zone_enabled)
    rails = pump_schedule.floor_rails(params, seen, (floor,), listed)
    return pump_schedule.TankHouse(
        allowed=not space.overridden and bool(space.result is not None and space.result.power_schedule),
        rails=rails,
        top_c=top_c, target_c=max(target_c, rooms.highest_target_c(listed, top_c)),
        outdoor_c=health.live(CONF_OUTDOOR_TEMP_ENTITY) if config.outdoor_temp_entity else space.forecast_c,
        fired_c=pump_schedule.fired_store_c(params, config, health, space.external_heat), ceiling_c=params.buffer_max_temp)


def _fed(config: Any, space: SpaceFacts) -> bool:
    """Whether heat reaches the rooms, or may, that no step of the plan books: then no slot is provably idle. So is a house
    no thermometer reads this cycle: its temperature is held or planned, which is no reason to stop a pump."""
    unread = space.health is not None and pump_schedule.read_zones(
        space.state, space.health, space.listed, space.params.two_zone_enabled).room_temperature is None
    return (space.served or space.overridden or space.external_heat or unread
            or pump_schedule.fed_by_a_store(space.params, config))


async def async_drive_space(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, space: SpaceFacts) -> Sent:
    """The space pump's command: today's answer, less the stop a proven tank adds (``pump_schedule``)."""
    held = _standing(entry)
    on, reason = pump_schedule.space_pump_follows(
        space.result, space.action, space.now, space.opt_config.dt_hours, space.rails,
        space.state.outdoor_temperature, curve=heat_curve.commanded(config), fed=_fed(config, space))
    held.tank = pump_schedule.tank_stop(_house(EntryConfig.from_mapping(config), space), held.tank, space.now) \
        if pump_schedule.tank_between(space.params, config) else pump_schedule.TankStop()
    held.alone = on and held.tank.holds
    if held.alone:
        on, reason = False, "the rooms are warm; the heat stays in the tank"
    return await command(hass, entry, config, SPACE, on, reason)


def _flow(hass: HomeAssistant, config: Any, params: Any, before: _Flow) -> _Flow:
    """What the space pump did since ``before`` was read: the entity's reading, never the command's.

    Judged only behind a proven tank; without a pump entity too every sample is judged as if none stood."""
    entity_id = _ENTITY_OF[SPACE](EntryConfig.from_mapping(config))
    if not entity_id or not pump_schedule.tank_between(params, config):
        return _Flow()
    seen = _reading(hass, entity_id), getattr(hass.states.get(entity_id), "last_changed", None)
    if seen[0] is None or seen != before.seen:
        return _Flow(seen, PUMP_MIXED)
    return _Flow(seen, None if seen[0] else PUMP_STILL)


def observe_flow(owner: Any, hass: HomeAssistant, config: Any, params: Any) -> None:
    """Once per cycle, before a learner asks: ``owner``'s (a coordinator's) record of :func:`_flow`."""
    _FLOWS[owner] = _flow(hass, config, params, _FLOWS.get(owner, _Flow()))


def flow_of(owner: Any) -> str | None:
    """``learning_freeze.Facts.space_pump`` for ``owner``, as :func:`observe_flow` last judged it."""
    return _FLOWS.get(owner, _Flow()).told


def async_setup(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any) -> None:
    """Hand the space pump back at Home Assistant's stop, which unloads no entry (:func:`async_stop`)."""
    async def _stop(_event: Any) -> None:
        await async_stop(hass, entry, config)

    if _ENTITY_OF[SPACE](EntryConfig.from_mapping(config)):
        entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _stop))


async def async_stop(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, *, close: bool = True) -> None:
    """Tell a pump that only the tank stop holds to run; then nothing arms any more.

    A command in flight lands first, so the last one it hears is this one: a pass
    that runs beside it finds the pump already told to stop and sends nothing.
    :func:`off_restore.async_let_go` runs this via ``before_stop`` after
    setting ``closing``. It passes ``close=False`` under one stop-time
    exemption for :data:`SPACE`. The stop listener returns if closed."""
    if not _standing(entry).alone:
        return
    if not (await off_restore.may_write(hass, entry) if close else off_restore.may_stop(entry, SPACE)):
        return
    await off_restore.async_landed(hass, entry, SPACE)
    await command(hass, entry, config, SPACE, True, "Home Assistant is stopping", _for_stop=not close)
    if close:
        await off_restore.async_close(hass, entry)


async def _before_stop(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any) -> None:
    """Run :func:`async_stop` inside :func:`off_restore.async_let_go` after arming closes."""
    await async_stop(hass, entry, config, close=False)


def _pump_restored(entry: HeatPumpOptimizerConfigEntry, entity_id: str, _value: float) -> None:
    """The restore returned the pump to its prior state: the record of it goes."""
    commanded(entry).pop(entity_id, None)


def _space_restored(entry: HeatPumpOptimizerConfigEntry, entity_id: str, value: float) -> None:
    """:func:`_pump_restored`, and the tank stop with it."""
    _pump_restored(entry, entity_id, value)
    forget_stop(entry)


def _register(
    pump: str, restored: off_restore.Restored = _pump_restored, before_stop: off_restore.BeforeStop | None = None,
) -> None:
    def restorer(config: EntryConfig) -> off_restore.Restorer:
        return off_restore.Restorer(
            str(_ENTITY_OF[pump](config) or ""), _send, baseline_of=_reading, restored=restored, before_stop=before_stop)

    off_restore.register_consumer(pump, restorer)


_register(SPACE, restored=_space_restored, before_stop=_before_stop)
_register(DHW)

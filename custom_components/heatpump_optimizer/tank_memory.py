"""The tank levels a solve starts from, and the last real reading of each tank.

``tank_levels`` takes a tank's reading, else the previous plan's own
prediction, else what :meth:`TankMemory.stand_in` answers: the last real
reading cooled to now, else a level that needs heat. A level is never left at
the model's warm constructor default on a tank the install models.
"""
from __future__ import annotations

import logging
import math
from collections.abc import Callable
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, NamedTuple

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from . import mixing_valve
from .const import typed_number
from .drift import stored_instant, utc_elapsed_seconds
from .plan_step import PLAN_STEP_MINUTES, covering_index
from .store import EntryRecord, QuarantiningStore, save_held

if TYPE_CHECKING:
    from .entry_config import EntryConfig
    from .inputs import InputReading
    from .optimizer import OptimizationResult
    from .thermal_model import ThermalParameters, ThermalState

_LOGGER = logging.getLogger(__name__)

TANK_MEMORY_STORE_VERSION = 1
#: A crash loses at most this much of the newest reading.
SAVE_EVERY_H = 0.25
_TANKS = ("dhw", "buffer")
#: A level that came from neither a reading nor a plan.
_UNMEASURED = ("kept", "assumed")

#: (level degC, source) for a tank with no reading and no plan.
Fallback = Callable[[str], "tuple[float | None, str | None]"]


class TankLevels(NamedTuple):
    """This cycle's levels, degC (``None`` leaves the state field as it is), and
    each one's source: ``read``, ``plan``, ``kept``, ``assumed`` or ``None``."""

    dhw: float | None
    buffer: float | None
    dhw_source: str | None
    buffer_source: str | None


class _Kept(NamedTuple):
    level_c: float
    at: datetime
    entity_id: str


def open_loop_plan_value(
    result: OptimizationResult | None, trajectory_attr: str, now: datetime
) -> float | None:
    """The previous plan's own prediction for ``now``, or ``None``.

    The step of ``trajectory_attr`` covering ``now``, compared as instants. No
    plan, no trajectory, a plan starting more than a step after ``now`` or one
    that has ended says nothing.
    """
    if result is None:
        return None
    trajectory = getattr(result, trajectory_attr, None) or []
    timestamps = result.timestamps or []
    if not trajectory or not timestamps:
        return None
    step_s = timedelta(minutes=PLAN_STEP_MINUTES).total_seconds()
    now_s = now.timestamp()
    starts = [ts.timestamp() for ts in timestamps]
    if now_s < starts[0]:
        return float(trajectory[0]) if starts[0] - now_s <= step_s else None
    index = covering_index(starts, now_s, step_s)
    return None if index is None else float(trajectory[index])


def _seeded(
    reading: InputReading,
    result: OptimizationResult | None,
    trajectory_attr: str,
    now: datetime,
    fallback: Fallback | None,
    tank: str,
) -> tuple[float | None, str | None]:
    """One tank's (level, source): the probe, else the plan's own, else ``fallback``."""
    if reading.ok:
        return reading.value, "read"
    planned = open_loop_plan_value(result, trajectory_attr, now)
    if planned is not None:
        return planned, "plan"
    return (None, None) if fallback is None else fallback(tank)


def tank_levels(
    combi: bool,
    dhw: InputReading,
    buffer: InputReading,
    result: OptimizationResult | None,
    now: datetime,
    fallback: Fallback | None = None,
) -> TankLevels:
    """This cycle's (hot water, buffer) levels and their sources.

    A combi store is one node, so both carry its one level: the buffer probe,
    else the hot water probe (the same water), else the plan's buffer
    trajectory, else the hot water rule of ``fallback``. Otherwise each tank
    seeds alone. Without ``fallback`` an unknown tank stays ``None``.
    """
    if combi:
        level, source = _seeded(buffer if buffer.ok else dhw, result, "buffer_temp_trajectory", now, fallback, "dhw")
        return TankLevels(level, level, source, source)
    level, source = _seeded(dhw, result, "dhw_temp_trajectory", now, fallback, "dhw")
    buffer_level, buffer_source = _seeded(buffer, result, "buffer_temp_trajectory", now, fallback, "buffer")
    return TankLevels(level, buffer_level, source, buffer_source)


def cooled(level_c: float, hours: float, rate_per_h: float, room_c: float) -> float:
    """``level_c`` after ``hours`` of standby: exponential decay to ``room_c``."""
    return room_c + (level_c - room_c) * math.exp(-rate_per_h * hours)


class TankMemory(EntryRecord):
    """Each tank's last real reading, its time and its sensor (``<entry>_tank_memory``)."""

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        super().__init__(hass, entry_id, "tank_memory")
        self.records: dict[str, _Kept] = {}
        #: The sources of the levels in the state now: (hot water, buffer).
        self.sources: tuple[str | None, str | None] = (None, None)
        #: The tanks a real reading has arrived from in this setup.
        self.read: set[str] = set()

    def store(self) -> QuarantiningStore[dict[str, Any]]:
        """The record's store."""
        return QuarantiningStore(self.hass, TANK_MEMORY_STORE_VERSION, self.key)

    async def async_restore(self) -> None:
        """The setup's read; a stamp ahead of the clock is dropped."""
        store = self.store()
        try:
            raw = await store.async_load() or {}
        except Exception as err:  # noqa: BLE001 - an unreadable record restores nothing
            _LOGGER.debug("Could not load the tank temperatures: %s", err)
            return
        for tank in _TANKS:
            saved = raw.get(tank)
            if not isinstance(saved, dict) or f"{tank}/at" in store.bounded:
                continue
            level, at, entity_id = typed_number(saved.get("level_c")), stored_instant(saved.get("at")), saved.get("entity_id")
            if level is not None and at is not None and isinstance(entity_id, str):
                self.records.setdefault(tank, _Kept(float(level), at, entity_id))

    async def async_note(self, now: datetime, readings: tuple[tuple[InputReading, str | None], ...]) -> None:
        """Keep the real readings (hot water, buffer), saved at most every :data:`SAVE_EVERY_H`."""
        taken = False
        for tank, (reading, entity_id) in zip(_TANKS, readings):
            if reading.ok and reading.value is not None and entity_id:
                self.records[tank] = _Kept(float(reading.value), now, entity_id)
                self.read.add(tank)
                taken = True
        if not taken or (
                self.saved_at is not None and 0.0 <= utc_elapsed_seconds(now, self.saved_at) < SAVE_EVERY_H * 3600.0):
            return
        payload = {tank: {"level_c": kept.level_c, "at": kept.at.isoformat(), "entity_id": kept.entity_id}
                   for tank, kept in self.records.items()}
        if await save_held(self, "the tank temperatures", lambda: self.store().async_save(payload)):
            self.saved_at = now

    def stand_in(self, params: ThermalParameters, config: EntryConfig, now: datetime) -> Fallback:
        """What a tank with no reading and no plan reads: kept and cooled, else assumed.

        A tank the install does not model stays unknown. The assumed level needs
        heat: the store temperature that delivers the hot water minimum at the
        tap, or the buffer's room temperature.
        """
        entities = {"dhw": config.dhw_temp_entity, "buffer": config.buffer_tank_temp_entity}

        def level(tank: str) -> tuple[float | None, str | None]:
            names: tuple[str, ...] = (tank,)
            if tank == "dhw":
                store = params.dhw_store
                if not params.dhw_enabled or store.capacity_kwh_per_c <= 0.0:
                    return None, None
                rate = store.ua_kw_per_c / store.capacity_kwh_per_c
                room, assumed = store.ambient_c, store.store_temp_for_tap(params.dhw_min_temp)
                if params.combi_tank_active:
                    names = _TANKS
            else:
                if (not mixing_valve.buffer_modelled(params.two_zone_enabled, params.mixing_valve_mode)
                        or params.buffer_tank_thermal_mass <= 0.0):
                    return None, None
                rate = params.buffer_tank_heat_loss_coefficient / params.buffer_tank_thermal_mass
                room = assumed = params.buffer_room_temp
            usable = [kept for name in names
                      if (kept := self.records.get(name)) is not None and kept.entity_id == entities[name]
                      and utc_elapsed_seconds(now, kept.at) >= 0.0]
            if not usable:
                return assumed, "assumed"
            kept = max(usable, key=lambda k: dt_util.as_utc(k.at))
            return cooled(kept.level_c, utc_elapsed_seconds(now, kept.at) / 3600.0, rate, room), "kept"

        return level

    async def async_fallback(
        self, config: EntryConfig, params: ThermalParameters, dhw: InputReading, buffer: InputReading,
    ) -> Fallback:
        """This record, given this cycle's real readings, as a fallback.

        Waits for the setup's read first: a save before it lands would drop it.
        """
        now = dt_util.now()
        await self.store().async_wait_for_read()
        await self.async_note(now, ((dhw, config.dhw_temp_entity), (buffer, config.buffer_tank_temp_entity)))
        return self.stand_in(params, config, now)

    def adopt(self, state: ThermalState, levels: TankLevels) -> None:
        """Put this cycle's levels in ``state``, their sources kept for :meth:`measured`."""
        self.sources = (levels.dhw_source, levels.buffer_source)
        if levels.dhw is not None:
            state.dhw_temperature = levels.dhw
        if levels.buffer is not None:
            state.buffer_tank_temperature = levels.buffer

    def measured(self, tank: int, value: float) -> float | None:
        """``value`` as publishable: ``None`` for a kept or assumed level (``tank``: 0 hot water, 1 buffer)."""
        return None if self.sources[tank] in _UNMEASURED else value

    def hot_water(self, value: float) -> float | None:
        """:meth:`measured` hot water, or ``value`` once a reading has arrived in this setup."""
        return value if "dhw" in self.read else self.measured(0, value)

    def published(self, value: float, held: float | None) -> float | None:
        """The hot water reading ``held`` from this setup, else ``value`` as :meth:`measured`."""
        return self.measured(0, value) if held is None else held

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

from . import mixing_valve, pump_schedule
from .const import CONF_BUFFER_TANK_TEMP_ENTITY, CONF_DHW_TEMP_ENTITY, MODE_OFF, typed_number
from .drift import stored_instant, utc_elapsed_seconds
from .plan_step import PLAN_STEP_MINUTES, covering_index
from .store import EntryRecord, QuarantiningStore, save_held

from .inputs import InputReading

if TYPE_CHECKING:
    from .entry_config import EntryConfig
    from .inputs import InputHealth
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
    result: OptimizationResult | None, track: str | list[float] | None, now: datetime
) -> float | None:
    """The previous plan's own prediction for ``now``, or ``None``.

    The step of ``track``, or of the plan's track of that name, covering ``now``, compared as instants. No
    plan, no trajectory, a plan starting more than a step after ``now`` or one
    that has ended says nothing.
    """
    if result is None:
        return None
    trajectory = (getattr(result, track, None) if isinstance(track, str) else track) or []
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


def _tank_seed(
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


class StoreProbes(NamedTuple):
    """Probes and fallback order for a plant's hot-water and buffer slots."""

    direct_dhw: str
    read_lower: bool
    record: tuple[str, ...]
    dhw: tuple[str, ...]
    buffer: tuple[str, ...]


def store_probes(
    one_store: bool,
    dhw_entity: str | None,
    buffer_entity: str | None,
    *,
    read_lower: bool = True,
) -> StoreProbes:
    """Single owner mapping store settings and probe IDs to read/record/fallback roles."""
    dhw_id, buf_id = dhw_entity or None, buffer_entity or None
    if not one_store:
        return StoreProbes("dhw", True, _TANKS, ("dhw",), ("buffer",))
    if read_lower and dhw_id is not None and buf_id is not None and dhw_id != buf_id:
        return StoreProbes("dhw", True, _TANKS, _TANKS, ("buffer",))
    if dhw_id is None and buf_id is None:
        return StoreProbes("dhw", False, (), (), ())
    single = "dhw" if dhw_id is not None else "buffer"
    return StoreProbes(single, False, (single,), (single,), ("buffer",) if read_lower else (single,))


def probe_readings(
    one_store: bool, dhw: InputReading, buffer: InputReading, read_lower: bool,
) -> tuple[InputReading, InputReading]:
    """The (hot water, buffer) readings a store's two levels take, for the cycle and the arbiter's live read alike."""
    probes = store_probes(one_store, dhw.entity_id, buffer.entity_id, read_lower=read_lower)
    direct = buffer if probes.direct_dhw == "buffer" else dhw
    return direct, buffer if probes.read_lower else InputReading(buffer.key, None)


def direct_dhw_reading(
    params: ThermalParameters, config: EntryConfig, health: InputHealth | None,
) -> tuple[str | None, float | None]:
    """The configured direct hot-water probe's entity id and this cycle's usable reading, or ``None``."""
    probes = store_probes(
        params.one_store, config.dhw_temp_entity, config.buffer_tank_temp_entity,
        read_lower=params.combi_read_lower_probe,
    )
    key, entity_id = (
        (CONF_BUFFER_TANK_TEMP_ENTITY, config.buffer_tank_temp_entity)
        if probes.direct_dhw == "buffer"
        else (CONF_DHW_TEMP_ENTITY, config.dhw_temp_entity)
    )
    if not entity_id:
        return None, None
    reading = health.readings.get(key) if health is not None else None
    return entity_id, reading.ok_value if reading is not None and reading.entity_id else None


def dhw_beside_floor(
    params: ThermalParameters,
    config: EntryConfig,
    health: InputHealth | None,
    mode: str,
    away_state: Any = None,
    dhw_blocked: bool = False,
) -> tuple[float | None, float, bool] | None:
    """The direct hot-water tank reading beside its floor and heat flag; None when off or unwatched."""
    entity_id, tank_c = direct_dhw_reading(params, config, health)
    if mode == MODE_OFF or not entity_id:
        return None
    return pump_schedule.measured_dhw_beside_floor(params, tank_c, away_state, dhw_blocked=dhw_blocked)


def tank_levels(
    combi: bool,
    dhw: InputReading,
    buffer: InputReading,
    result: OptimizationResult | None,
    now: datetime,
    fallback: Fallback | None = None,
    *,
    read_lower: bool = True,
) -> TankLevels:
    """This cycle's (hot water, buffer) levels and their sources.

    Each tank seeds from its own probe. A combi store asks :func:`store_probes`:
    it reads the lower probe only when ``read_lower`` is set (layered and unasked
    under Option 1B) and two distinct probes are configured. Otherwise the single
    probe (top before buffer) seeds hot water, and the buffer follows the previous
    plan or ``fallback``. Without ``fallback`` an unknown tank stays ``None``.
    """
    dhw, buffer = probe_readings(combi, dhw, buffer, read_lower)
    level, source = _tank_seed(dhw, result, "dhw_temp_trajectory", now, fallback, "dhw")
    buffer_level, buffer_source = _tank_seed(buffer, result, "buffer_temp_trajectory", now, fallback, "buffer")
    return TankLevels(level, buffer_level, source, buffer_source)


def cooled(level_c: float, hours: float, rate_per_h: float, room_c: float) -> float:
    """``level_c`` after ``hours`` of standby: exponential decay to ``room_c``."""
    return room_c + (level_c - room_c) * math.exp(-rate_per_h * hours)


class TankMemory(EntryRecord):
    """Each tank's last real reading, its time and its sensor (``<entry>_tank_memory``)."""

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        super().__init__(hass, entry_id, "tank_memory")
        self.records: dict[str, _Kept] = {}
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
        if await save_held(self, "the tank temperatures", lambda: self.store().async_save(self._document)):
            self.saved_at = now

    def _document(self) -> dict[str, Any]:
        """The record as stored."""
        return {tank: {"level_c": kept.level_c, "at": kept.at.isoformat(), "entity_id": kept.entity_id}
                for tank, kept in self.records.items()}

    def stand_in(self, params: ThermalParameters, config: EntryConfig, now: datetime) -> Fallback:
        """What a tank with no reading and no plan reads: kept and cooled, else assumed.

        A tank the install does not model stays unknown. The assumed level needs
        heat: the store temperature that delivers the hot water minimum at the
        tap, or the buffer's room temperature.
        """
        entities = {"dhw": config.dhw_temp_entity, "buffer": config.buffer_tank_temp_entity}
        probes = store_probes(
            params.one_store, config.dhw_temp_entity, config.buffer_tank_temp_entity,
            read_lower=params.combi_read_lower_probe,
        )

        def level(tank: str) -> tuple[float | None, str | None]:
            if tank == "dhw":
                store = params.dhw_store
                if not params.dhw_enabled or store.capacity_kwh_per_c <= 0.0:
                    return None, None
                rate = store.ua_kw_per_c / store.capacity_kwh_per_c
                room, assumed = store.ambient_c, store.store_temp_for_tap(params.dhw_min_temp)
                names = probes.dhw
            else:
                if (not mixing_valve.buffer_modelled(params.two_zone_enabled, params.mixing_valve_mode)
                        or params.buffer_tank_thermal_mass <= 0.0):
                    return None, None
                rate = params.buffer_tank_heat_loss_coefficient / params.buffer_tank_thermal_mass
                room = assumed = params.buffer_room_temp
                names = probes.buffer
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
        probes = store_probes(
            params.one_store, config.dhw_temp_entity, config.buffer_tank_temp_entity,
            read_lower=params.combi_read_lower_probe,
        )
        await self.async_note(now, (
            (dhw, config.dhw_temp_entity if "dhw" in probes.record else None),
            (buffer, config.buffer_tank_temp_entity if "buffer" in probes.record else None),
        ))
        return self.stand_in(params, config, now)

    def adopt(self, state: ThermalState, levels: TankLevels) -> None:
        """Put this cycle's levels in ``state``, each marked publishable or not.

        A kept or assumed level is not, unless a hot water reading has arrived in this setup.
        """
        if levels.dhw is not None:
            state.dhw_temperature = levels.dhw
        if levels.buffer is not None:
            state.buffer_tank_temperature = levels.buffer
        state.dhw_publishable = "dhw" in self.read or levels.dhw_source not in _UNMEASURED
        state.buffer_publishable = levels.buffer_source not in _UNMEASURED

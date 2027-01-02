"""Which of house, lower floor and tank were READ, now or when a plan was made.

A plan writes "0.0 below the floor" whatever it started from, and a full tank with a
dead sensor "falls" far below its floor. So the help page asks what was read when
*this* plan was made, never what answers now: a returned sensor is published before
the next plan. Pure over its arguments. In memory only.
"""
from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, NamedTuple

from . import rooms
from .drift import utc_step_starts
from .const import (
    CONF_BUFFER_TANK_TEMP_ENTITY,
    CONF_DHW_TEMP_ENTITY,
    CONF_INDOOR_TEMP_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
)
from .store_probes import store_probes

if TYPE_CHECKING:
    from .entry_config import EntryConfig
    from .inputs import InputHealth
    from .thermal_model import ThermalParameters


class PlanStart(NamedTuple):
    """Three yes or no, as they stood when a plan was made."""

    house: bool  # the house sensor, or the average of the rooms where that stands in
    lower_floor: bool
    tank: bool  # the sensor the store takes its hot water from
    #: Each plan step's ``(start, lowest allowed, wanted)``, as the plan was asked for.
    steps: tuple[tuple[datetime, float, float], ...] = ()

    def with_steps_of(self, record: Any, n_steps: int) -> PlanStart:
        """This, with the steps of the plan that was made from ``record``."""
        return self._replace(steps=steps_of(record, n_steps))


def steps_of(record: Any, n_steps: int) -> tuple[tuple[datetime, float, float], ...]:
    """The lowest and wanted room temperature in force at each step of the plan ``record`` asked for.

    Away, holiday, economy, the weekend and the mould guard are all in it; the
    plan's own safety margins are not, being no limit of the user's.
    """
    config, mould = record.config, record.inputs.limits.min_temp_floors
    out = []
    times = utc_step_starts(record.inputs.start_time, n_steps, timedelta(hours=config.dt_hours))
    for i, when in enumerate(times):
        own, hour = config.in_force_at(when), when.hour + when.minute / 60.0
        low = float(own.get_temp_bounds(hour, when)[0])
        if mould is not None and i < len(mould):
            low = max(low, float(mould[i]))
        out.append((when, round(low, 2), round(float(own.get_comfort_temp(hour, when)), 2)))
    return tuple(out)


def reading_ok(health: InputHealth | None, key: str | None) -> bool:
    """Whether ``key``'s configured entity produced a usable value.

    ``False`` for an unconfigured entity as well as for a stale, missing or
    non-numeric one, because all three publish the same thing: the thermal
    model's constructor default or its last seed, never a measurement. The
    entities gate on this so a default cannot be read as a reading.
    """
    reading = None if health is None or key is None else health.readings.get(key)
    return bool(reading is not None and reading.entity_id and reading.ok)


def tank_key(config: EntryConfig, params: ThermalParameters) -> str | None:
    """The setting whose sensor the store reads as its hot water, or None where none is set up."""
    dhw, buffer = config.dhw_temp_entity, config.buffer_tank_temp_entity
    probe = store_probes(
        params.one_store, dhw, buffer, read_lower=params.combi_read_lower_probe
    ).direct_dhw
    key, entity = (
        (CONF_BUFFER_TANK_TEMP_ENTITY, buffer) if probe == "buffer" else (CONF_DHW_TEMP_ENTITY, dhw)
    )
    return key if entity else None


def house_read(
    health: InputHealth | None, params: ThermalParameters, readings: Sequence[rooms.RoomReading]
) -> bool:
    """Whether the house is measured: by its own sensor, or by the rooms that stand in for it."""
    return reading_ok(health, CONF_INDOOR_TEMP_ENTITY) or rooms.measured_c(readings, params.two_floors) is not None


def of(
    health: InputHealth | None,
    config: EntryConfig,
    params: ThermalParameters,
    readings: Sequence[rooms.RoomReading],
) -> PlanStart:
    return PlanStart(
        house_read(health, params, readings),
        reading_ok(health, CONF_LOWER_FLOOR_TEMP_ENTITY),
        reading_ok(health, tank_key(config, params)),
    )

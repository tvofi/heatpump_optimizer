"""The shape of `plan_start.py`: which of house, lower floor and tank were READ, now or when a plan was made.

Pure over its arguments. `houses.py` wires it as the product would: `of` is asked beside the solve's record, the answer waits for the
solve in a local, and `HubWriteBuffer.commit` stores it with the plan. In memory only."""
from typing import NamedTuple

from heatpump_optimizer import rooms, tank_memory
from heatpump_optimizer.const import CONF_BUFFER_TANK_TEMP_ENTITY, CONF_DHW_TEMP_ENTITY, CONF_INDOOR_TEMP_ENTITY, CONF_LOWER_FLOOR_TEMP_ENTITY


class PlanStart(NamedTuple):
    house: bool  # the house sensor, or the average of the rooms where that stands in
    lower_floor: bool
    tank: bool  # the sensor the store takes its hot water from


def reading_ok(health, key):
    """Whether `key`'s configured entity gave a usable value: the coordinator's `_reading_ok`, moved here."""
    reading = None if health is None else health.readings.get(key)
    return bool(reading is not None and reading.entity_id and reading.ok)


def tank_key(config, params):
    """The setting whose sensor the store reads as its hot water, or None where none is set up."""
    dhw, buffer = config.dhw_temp_entity, config.buffer_tank_temp_entity
    probe = tank_memory.store_probes(params.one_store, dhw, buffer, read_lower=params.combi_read_lower_probe).direct_dhw
    key, entity = (CONF_BUFFER_TANK_TEMP_ENTITY, buffer) if probe == "buffer" else (CONF_DHW_TEMP_ENTITY, dhw)
    return key if entity else None


def of(health, config, params, readings):
    return PlanStart(reading_ok(health, CONF_INDOOR_TEMP_ENTITY) or rooms.measured_c(readings, params.two_floors) is not None,
                     reading_ok(health, CONF_LOWER_FLOOR_TEMP_ENTITY), reading_ok(health, tank_key(config, params)))

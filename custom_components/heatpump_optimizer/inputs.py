"""Guarded reads of Home Assistant states, with a staleness watchdog.

Every sensor the optimizer depends on is read through :class:`InputReader`
rather than directly from ``hass.states``. Two things are enforced here that a
bare read cannot express:

**Freshness.** ``unavailable`` and ``unknown`` are the easy failures; they are
visible and every call site already handles them. The dangerous failure is a
sensor that stops updating while continuing to report its last value. A dead
battery in a tank probe or a dropped Zigbee room sensor leaves a perfectly
valid-looking constant in the state machine indefinitely. The optimizer then
plans against a fiction — but the worse consequence is that the learners
observe a flatline, attribute it to thermal behaviour, and persist a corrupted
parameter that survives a restart. A learner that stops learning is
recoverable; one that learns from a flatline is not. So an over-age value is
reported as *missing*, and the caller is expected to freeze rather than guess.

**Units.** Power entities report W, kW or MW depending on the device, and the
internal model works in kW throughout. Assuming kW reads a 3000 W draw as
3000 kW, which would silently dominate every cost calculation. Temperature
and energy states are the same story in another unit family: the state
machine converts a device-class sensor to the instance unit system, so
``read`` takes the number with the unit it arrived in and converts °F/Wh
(and their spellings) to the degC/kWh the model works in (#961).

**Not everything is a number.** An operating mode is a word, and a defrost or
online flag is ``on``/``off``. ``read`` rejects those as ``not_numeric``, so
until v5.3.0 the only string input in the integration — the external-heat
override — was read by hand, straight out of ``hass.states``, with no
freshness guard at all. That is precisely backwards: a stuck ``on`` on a
flag that *suppresses* heating is more dangerous than a stuck temperature,
because it costs a warm house rather than a little accuracy. ``read_state``
and ``read_bool`` put strings and flags through the same guard as every
number, and produce the same :class:`InputReading` the rest of the code
already understands.
"""
from __future__ import annotations

import logging
import math
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from collections.abc import Callable, Collection, Mapping, Sequence
from types import SimpleNamespace
from typing import Any, Final, Literal, NamedTuple
from weakref import WeakKeyDictionary

from .const import (
    ENERGY_UNIT_TO_KWH,
    CONF_BUFFER_ROOM_TEMP_ENTITY,
    CONF_COMPRESSOR_FREQ_ENTITY,
    CONF_COMPRESSOR_FREQ_SENSOR,
    CONF_COP_ENTITY,
    CONF_DHW_INLET_ENTITY,
    CONF_DHW_TEMP_ENTITY,
    CONF_EXTERNAL_HEAT_ENTITY,
    CONF_FLOW_METER_ENTITY,
    CONF_GRID_FEE_ENTITY,
    CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY,
    CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
    CONF_HEAT_PUMP_DEFROST_ENTITY,
    CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY,
    CONF_HEAT_PUMP_FAULT_ENTITY,
    CONF_HEAT_PUMP_ONLINE_ENTITY,
    CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
    CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
    CONF_HOUSE_FLOW_METER_ENTITY,
    CONF_HOUSE_POWER_ENTITY,
    CONF_HOUSE_RETURN_TEMP_ENTITY,
    CONF_HOUSE_SUPPLY_TEMP_ENTITY,
    CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY,
    CONF_HYBRID_SOURCE_COST_ENTITY,
    CONF_HYBRID_SOURCE_ENABLED,
    CONF_INDOOR_HUMIDITY_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_MIXING_VALVE_MODE,
    CONF_POWER_ENTITY,
    CONF_PRICE_ENTITY,
    CONF_PV_EXPORT_PRICE_ENTITY,
    CONF_PV_FORECAST_ENTITIES,
    CONF_PV_PRODUCTION_ENTITY,
    CONF_ROOM_SOURCE_A_POWER_ENTITY,
    CONF_ROOM_SOURCE_B_POWER_ENTITY,
    CONF_THERMAL_POWER_ENTITY,
    CONF_WOOD_TANK_BOTTOM_ENTITY,
    CONF_WOOD_TANK_TOP_ENTITY,
    FLOW_UNIT_TO_KG_S,
    INPUT_MAX_AGE_MINUTES,
    INPUT_ON_CHANGE_MAX_AGE_MINUTES,
    INPUT_PLAUSIBLE_RANGE_C,
    INPUT_RANGE_TEMPERATURE_ONLY,
    MIN_RUNNING_DRAW_KW,
    POWER_UNIT_TO_KW,
    PRICE_ENERGY_TO_KWH,
    PRICE_MAJOR_SYMBOLS,
    PRICE_MINOR_UNITS,
    PRICE_SOURCE_ENTITY,
    QUIET_STORE_MAX_AGE_MINUTES,
    ROOM_AIR_RANGE_C,
    STALENESS_SCALE_MAX,
    STALENESS_SCALE_MIN,
    TEMPERATURE_UNIT_TO_C,
)
from . import grid_fee, mixing_valve
from .const import clamp, finite_float
from .drift import utc_instant
from .entry_config import EntryConfig, declared_modulation, dhw_enabled_from_config, two_zone_from_config
from .log_latch import log_held
from .payload import InputProblem
from .rooms import RoomReading, measured_c, usable_c
from .wood_fuel import wood_furnace_on
from .zone_groups import ZoneGroupSpec

_LOGGER = logging.getLogger(__name__)

_INVALID_STATES = ("unknown", "unavailable", "none", "")


class _Unbounded:
    """Sentinel for ``max_age_minutes``: read with no freshness horizon.

    Distinct from ``None``, which means "whatever :data:`INPUT_MAX_AGE_MINUTES`
    says for this key". A caller passes this when age is not evidence about
    the entity in question — the case being an entity nothing ever re-writes,
    such as an ``input_boolean`` or a template flag fed by one, where the
    timestamp records when a *person* last decided something rather than when
    the reading was last confirmed. Ageing those out turns a deliberate
    setting into no setting at all.
    """

    __slots__ = ()

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return "UNBOUNDED"


#: See :class:`_Unbounded`.
UNBOUNDED = _Unbounded()

#: The problem classes that outrank staleness. A fault code is not a
#: measurement at any age (D1-s5-52): it replaces ``stale`` and is never
#: replaced by it, where every other class found in a reading's content defers
#: to ``stale``. :func:`_set_problem` applies it at the read, and the
#: diagnostics export where it re-judges a published age.
OUTRANKS_STALE: frozenset[str] = frozenset({"implausible"})


@dataclass
class InputReading:
    """One attempt to read a configured entity."""

    key: str
    entity_id: str | None
    value: float | None = None
    #: The raw state string, for inputs whose meaning is a word rather than a
    #: number (``read_state``). ``read`` never sets it, so every existing
    #: caller sees exactly the reading it saw before.
    text: str | None = None
    #: The boolean ``text`` was interpreted as (``read_bool``).
    flag: bool | None = None
    age_minutes: float | None = None
    max_age_minutes: float | None = None
    #: ``None`` when the read succeeded, otherwise why it did not.
    problem: str | None = None
    #: No Input Problem when it fails: a value pushed on change, past its limit
    #: (:data:`QUIET_WHEN_PUSHED_KEYS`), or a slot nothing stands on (:data:`SLOT_IN_USE`).
    quiet: bool = False
    #: The state's ``unit_of_measurement`` as ``read`` found it, ``None``
    #: without one: ``value`` is already in model units, so this names the
    #: quantity, never a second conversion (#4001).
    unit: Any = None

    @property
    def ok(self) -> bool:
        """Whether the reading may be used.

        Widened in v5.3.0 from "has a number" to "has *something*", so that a
        string or a flag participates in ``InputHealth`` — and therefore in
        ``_learning_frozen`` and the diagnostics — on exactly the same terms
        as a temperature. ``read`` still populates only ``value``, so this is
        unchanged for every numeric caller.
        """
        return (
            self.value is not None or self.text is not None
        ) and self.problem is None

    @property
    def ok_value(self) -> float | None:
        """The number when the reading may be used, else ``None``."""
        return self.value if self.ok else None

    @property
    def stale(self) -> bool:
        """Whether a value was present but too old to trust."""
        return self.problem == "stale"


def _set_problem(reading: InputReading, problem: str) -> None:
    """Set a class found in a reading's content, past its age gate, by :data:`OUTRANKS_STALE`."""
    if reading.problem is None or problem in OUTRANKS_STALE:
        reading.problem = problem


@dataclass
class InputHealth:
    """A snapshot of every guarded read from one update cycle."""

    readings: dict[str, InputReading] = field(default_factory=dict)
    #: The instant the readings' ages are measured from.
    read_at: datetime | None = None

    def record(self, reading: InputReading) -> InputReading:
        self.readings[reading.key] = reading
        return reading

    @property
    def stale_keys(self) -> list[str]:
        return sorted(k for k, r in self.readings.items() if r.stale and not r.quiet)

    def live(self, key: str) -> float | None:
        """The value ``key`` read this cycle, or ``None`` unless that read is ok."""
        reading = self.readings.get(key)
        return reading.value if reading is not None and reading.ok else None

    @property
    def missing_keys(self) -> list[str]:
        """Configured entities that produced no usable value at all."""
        return sorted(
            k
            for k, r in self.readings.items()
            if r.entity_id and not r.ok and not r.stale and not r.quiet
        )

    def ages(self) -> dict[str, float]:
        return {
            k: round(r.age_minutes, 1)
            for k, r in self.readings.items()
            if r.age_minutes is not None
        }

    def details(self) -> list[InputProblem]:
        """Per-input evidence, so a user can see *why* something is flagged."""
        out: list[InputProblem] = []
        for key in sorted(self.readings):
            reading = self.readings[key]
            if not reading.entity_id or reading.ok or reading.quiet:
                continue
            out.append(
                {
                    "input": key,
                    "entity_id": reading.entity_id,
                    "problem": reading.problem,
                    "age_minutes": (
                        round(reading.age_minutes, 1)
                        if reading.age_minutes is not None
                        else None
                    ),
                    "max_age_minutes": reading.max_age_minutes,
                }
            )
        return out

    @property
    def problem_entity_ids(self) -> list[str]:
        """Entity ids of every failing input, so the flag names its sources.

        The same readings :meth:`details` reports, reduced to the identity a
        user configured. Sorted and deduplicated: one entity may fill two
        slots, and the question this answers is "which sensor do I go and
        fix", asked once per sensor.
        """
        return sorted({problem["entity_id"] for problem in self.details()})

    def problem_messages(self) -> list[str]:
        """One short line per failing input, in :meth:`details` order."""
        return [describe_problem(entry) for entry in self.details()]


def state_stamp(state: Any) -> datetime | None:
    """When Home Assistant last heard from the entity behind ``state``.

    The one stamp chain every freshness decision reads (D1-s5-01).
    ``last_reported`` first: ``last_updated`` only moves when the state
    *object* changes, so a live sensor re-reporting an unchanged value -- a
    stable tank overnight -- read as silent while a genuinely dead sensor
    looked no different. A dead sensor stops reporting too, so the
    fail-closed intent is preserved. The #775 fix taught the reader this and
    left ``age_of`` on the old chain; one owner is what stops that recurring.
    """
    stamp = (
        getattr(state, "last_reported", None)
        or getattr(state, "last_updated", None)
        or getattr(state, "last_changed", None)
    )
    return stamp if isinstance(stamp, datetime) else None


def state_age(state: Any, now: datetime) -> timedelta | None:
    """``now`` minus :func:`state_stamp`, signed, or ``None`` if unknowable.

    Negative for a stamp ahead of ``now``, which every caller must refuse
    rather than read as fresh (#775). ``None`` with no comparable pair:
    mixing naive and aware datetimes raises, and an unknown age is not the
    same as "fresh".
    """
    stamp = state_stamp(state)
    if stamp is None or stamp.tzinfo is None or now.tzinfo is None:
        return None
    return utc_instant(now) - utc_instant(stamp)


def plausible_c(key: str, value_c: float, unit: Any = None) -> bool:
    """Whether ``value_c`` lies in the physical window of what ``key`` measures.

    ``True`` for a key with no window, and for a reading of a slot in
    :data:`~.const.INPUT_RANGE_TEMPERATURE_ONLY` whose ``unit`` is neither
    absent nor a temperature: the window is a temperature window (#4001). The boundary D1-s5-52 found missing:
    a DS18B20 reports -127 degC for a lost bus and 85 degC for a power-on
    reset, both finite numbers in the right unit, and ``read`` delivered
    them as measurements to every consumer. See
    :data:`~.const.INPUT_PLAUSIBLE_RANGE_C` for the windows.
    """
    window = INPUT_PLAUSIBLE_RANGE_C.get(key)
    if window is None:
        return True
    if (key in INPUT_RANGE_TEMPERATURE_ONLY and unit is not None
            and str(unit).strip() not in TEMPERATURE_UNIT_TO_C):
        return True
    return window[0] <= value_c <= window[1]


#: The most a house's panels can give, kW: ten times the largest peak the options take.
SOLAR_MAX_KW: Final = 1000.0
#: The most a power reading can be, kW, judged after unit conversion; past it the
#: reading is a fault code or a wrong unit. Pump meter: over twice a 20 kW nameplate
#: with its elements. Room source: above the 50 kW its rated power takes. The house
#: meter has none: without its reading the fuse guard counts no other load.
INPUT_POWER_MAX_KW: Final = {
    CONF_THERMAL_POWER_ENTITY: 100.0, CONF_POWER_ENTITY: 60.0,
    CONF_ROOM_SOURCE_A_POWER_ENTITY: 60.0, CONF_ROOM_SOURCE_B_POWER_ENTITY: 60.0,
    CONF_PV_PRODUCTION_ENTITY: SOLAR_MAX_KW, CONF_PV_FORECAST_ENTITIES: SOLAR_MAX_KW,
}
#: The same for a water flow meter, kg/s (54 m3/h).
INPUT_FLOW_MAX_KG_S: Final = 15.0


def plausible_kw(key: str, kw: float) -> bool:
    """Whether ``kw`` is within what ``key`` measures; ``True`` for a key with no ceiling."""
    return kw <= INPUT_POWER_MAX_KW.get(key, math.inf)


def max_age_for(
    key: str, scale: float = 1.0, *, on_change: bool = False
) -> float | None:
    """Age limit in minutes for a configuration key, or ``None`` if unbounded.

    ``on_change`` selects :data:`~.const.INPUT_ON_CHANGE_MAX_AGE_MINUTES`, the
    limit for a source never seen re-reporting an unchanged value.
    """
    table = INPUT_ON_CHANGE_MAX_AGE_MINUTES if on_change else INPUT_MAX_AGE_MINUTES
    base = table.get(key)
    if base is None or math.isinf(base):
        return None
    return _scaled(base, scale)


def _scaled(base_minutes: float, scale: float) -> float:
    """An age limit times the user's staleness scale, clamped to its range."""
    return base_minutes * clamp(float(scale), STALENESS_SCALE_MIN, STALENESS_SCALE_MAX)


@dataclass
class _Source:
    """What one entity has shown of how it reports."""

    #: It repeated a value it already held: it polls, so silence means it stopped.
    polls: bool = False
    first: datetime | None = None
    last: datetime | None = None
    #: How long ``last`` had stood at the newest read, and the longest stand a later report ended, minutes.
    standing: float = 0.0
    silence: float = 0.0

    def see(self, stamp: datetime | None, age: float | None) -> None:
        """One read of its state, reported at ``stamp`` and ``age`` minutes old."""
        if stamp is None or age is None or age < 0.0:
            return
        if self.last is not None and utc_instant(stamp) > utc_instant(self.last):
            self.silence = max(self.silence, self.standing)
        self.first, self.last, self.standing = self.first or stamp, stamp, age

    def limit(self, floor: float) -> float | None:
        """The age past which its silence is no habit of its own, minutes; ``None`` before :data:`SILENCE_EVIDENCE`."""
        if self.first is None or self.last is None or utc_instant(self.last) - utc_instant(self.first) < SILENCE_EVIDENCE:
            return None
        return SILENCE_FACTOR * max(self.silence, floor)


#: Per ``hass``, every source read so far. A side table on boost.py's precedent, so an entity
#: whose value changed on its last write keeps the limit it earned on earlier ones.
_SOURCES: WeakKeyDictionary[Any, dict[str, _Source]] = WeakKeyDictionary()

#: The quantities that move while they are measured. A source of one that never repeats a value cannot
#: be told from one reporting on change, and had no age limit: a house meter dead at 6.4 kW was planned
#: as 6.4 kW for ever. Its own longest silence is the measure instead (:meth:`_Source.limit`).
MOVING_KEYS: frozenset[str] = frozenset({
    CONF_POWER_ENTITY, CONF_HOUSE_POWER_ENTITY, CONF_THERMAL_POWER_ENTITY, CONF_ROOM_SOURCE_A_POWER_ENTITY,
    CONF_ROOM_SOURCE_B_POWER_ENTITY, CONF_COP_ENTITY, CONF_COMPRESSOR_FREQ_ENTITY, CONF_COMPRESSOR_FREQ_SENSOR,
    CONF_FLOW_METER_ENTITY, CONF_HOUSE_FLOW_METER_ENTITY, CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
    CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_HOUSE_RETURN_TEMP_ENTITY,
})
#: How long a source is heard before its silence is judged: a day, so a night is among what it showed.
SILENCE_EVIDENCE: Final = timedelta(days=1)
#: How many times its longest silence, or the slot's polling limit where that is longer, a source may rest.
#: Wide on purpose: a live meter refused costs a cycle's figure, and its next report brings it back.
SILENCE_FACTOR: Final = 6.0


def _at_rest(state: Any) -> bool:
    """Whether ``state`` shows a machine standing still, which it may do for weeks: 0, or a standby draw."""
    value = finite_float(getattr(state, "state", None))
    kw = None if value is None else normalize_power_kw(value, state_unit(state))
    return value == 0.0 or (kw is not None and abs(kw) <= MIN_RUNNING_DRAW_KW)


#: What may go quiet past its limit without being an Input Problem (D14-s2-01): the pump's flags, pushed on
#: change and held for days, and the sensors that rest on one value for hours, as a solar meter at night. Stale
#: for their reader all the same: a flag latched on yesterday excludes no COP sample today.
QUIET_WHEN_PUSHED_KEYS: frozenset[str] = frozenset({
    CONF_HEAT_PUMP_FAULT_ENTITY, CONF_HEAT_PUMP_DEFROST_ENTITY,
    CONF_HEAT_PUMP_ONLINE_ENTITY, CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY,
    CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY, CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
    CONF_PV_PRODUCTION_ENTITY, CONF_BUFFER_ROOM_TEMP_ENTITY, CONF_INDOOR_HUMIDITY_ENTITY,
    CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
    CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_HOUSE_RETURN_TEMP_ENTITY,  # a stopped circuit's water rests at the room's
})


#: When a failing reading of an optional slot is a fault of the house: while something stands on it. A slot
#: absent here always counts. The reading itself is delivered whatever this says, so a wrong row can hide a
#: notice and never a sensor: a probe of a switched-off function goes on feeding the value it shows.
SLOT_IN_USE: Final[Mapping[str, Callable[[EntryConfig], bool]]] = {
    CONF_PRICE_ENTITY: lambda c: c.price_source == PRICE_SOURCE_ENTITY,
    CONF_PV_EXPORT_PRICE_ENTITY: lambda c: c.pv_enabled,
    CONF_PV_PRODUCTION_ENTITY: lambda c: c.pv_enabled,
    CONF_PV_FORECAST_ENTITIES: lambda c: c.pv_enabled,
    CONF_GRID_FEE_ENTITY: grid_fee.reads_entity,
    CONF_HYBRID_SOURCE_COST_ENTITY: lambda c: bool(c.get(CONF_HYBRID_SOURCE_ENABLED)),
    CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: lambda c: bool(c.get(CONF_HYBRID_SOURCE_ENABLED)),
    CONF_DHW_INLET_ENTITY: dhw_enabled_from_config,
    # The tank's own rise is evidence of a fire, hot water planned or not.
    CONF_DHW_TEMP_ENTITY: lambda c: dhw_enabled_from_config(c) or c.external_heat_detection_enabled,
    CONF_EXTERNAL_HEAT_ENTITY: lambda c: c.external_heat_detection_enabled,
    CONF_WOOD_TANK_TOP_ENTITY: lambda c: wood_furnace_on(c) or c.external_heat_detection_enabled,
    CONF_WOOD_TANK_BOTTOM_ENTITY: lambda c: wood_furnace_on(c) or c.external_heat_detection_enabled,
    CONF_BUFFER_ROOM_TEMP_ENTITY: lambda c: bool(c.buffer_tank_temp_entity) or mixing_valve.buffer_modelled(
        two_zone_from_config(c), c.get(CONF_MIXING_VALVE_MODE)),
    CONF_LOWER_FLOOR_TEMP_ENTITY: two_zone_from_config,
    # The number is the one a modulating pump is driven on; what the pump reports has a slot of its own.
    CONF_COMPRESSOR_FREQ_ENTITY: lambda c: declared_modulation(c) is not False,
}


def slot_in_use(config: Mapping[str, Any], key: str) -> bool:
    """Whether anything in the configured house stands on the optional slot ``key`` (:data:`SLOT_IN_USE`)."""
    row = SLOT_IN_USE.get(key)
    return row is None or row(EntryConfig.from_mapping(config))


def source_polls(owner: Any, entity_id: str, state: Any) -> bool:
    """Whether the source behind ``state`` has been seen re-reporting.

    Home Assistant moves ``last_reported`` past ``last_updated`` only when a
    write repeats the state it already holds, which a source reporting on
    change never sends. ``owner`` (``hass``) remembers the evidence; ``None``
    judges ``state`` alone.
    """
    reported = getattr(state, "last_reported", None)
    updated = getattr(state, "last_updated", None)
    seen = (
        isinstance(reported, datetime)
        and isinstance(updated, datetime)
        and reported > updated
    )
    if owner is None:
        return seen
    source = _SOURCES.setdefault(owner, {}).setdefault(entity_id, _Source())
    source.polls = source.polls or seen
    return source.polls


def age_limit_for(
    owner: Any, key: str, entity_id: str, state: Any, scale: float = 1.0, age_minutes: float | None = None,
) -> float | None:
    """The age limit for ``key``'s reading in ``state``, keyed on how it reports.

    The one freshness rule (R10 N-staleness, #2234): a polling source is held
    to :data:`~.const.INPUT_MAX_AGE_MINUTES`, and one seen only on change to
    :data:`~.const.INPUT_ON_CHANGE_MAX_AGE_MINUTES`, because its age measures
    how still the value is rather than whether the source is alive. Of the
    :data:`MOVING_KEYS` such a source is held to its own record instead,
    unless the value is one a machine rests at. ``age_minutes`` is this read's.
    """
    if source_polls(owner, entity_id, state):
        return max_age_for(key, scale)
    limit = max_age_for(key, scale, on_change=True)
    if owner is None or limit is not None or key not in MOVING_KEYS:
        return limit
    source = _SOURCES[owner][entity_id]
    source.see(state_stamp(state), age_minutes)
    own = None if _at_rest(state) else source.limit(INPUT_MAX_AGE_MINUTES[key])
    return None if own is None else _scaled(own, scale)


def normalize_power_kw(value: float, unit: Any) -> float | None:
    """Convert a power reading to kW using the entity's declared unit.

    An unrecognised unit returns ``None`` rather than a guess: a wrongly scaled
    power value is worse than no power value, because everything downstream
    (COP learning, peak tracking, cost reconciliation) trusts it.
    """
    if unit is None:
        # Home Assistant requires a unit on any sensor with a device class, so
        # a missing one means the entity is not really a power sensor.
        return None
    factor = POWER_UNIT_TO_KW.get(str(unit).strip())
    if factor is None:
        return None
    return value * factor


def normalize_flow_kg_s(value: float, unit: Any) -> float | None:
    """Convert a water flow reading to kg/s using the entity's declared unit.

    The flow sibling of :func:`normalize_power_kw` (#2016): an unrecognised
    unit is ``None``, because a wrongly scaled flow is a wrongly scaled heat.
    """
    if unit is None:
        return None
    factor = FLOW_UNIT_TO_KG_S.get(str(unit).strip())
    return None if factor is None else value * factor


def normalize_temperature_c(value: float, unit: Any) -> float | None:
    """Convert a temperature reading to degC using the entity's declared unit.

    The same principle as :func:`normalize_power_kw`, for the family `read`
    itself must consult (#961): the state machine hands the integration the
    instance unit system's own unit, so a US-customary Home Assistant reports
    the same physical plant in °F, and reading that number as degC published
    70.5 degC for a house at 21.4. Returns ``None`` for a unit outside the
    temperature family rather than a guess; the degC row is the identity, so
    a metric read passes through bit-for-bit.
    """
    spec = TEMPERATURE_UNIT_TO_C.get(str(unit).strip())
    if spec is None:
        return None
    offset, factor = spec
    return (value + offset) * factor


def normalize_energy_kwh(value: float, unit: Any) -> float | None:
    """Convert an energy reading to kWh using the entity's declared unit.

    The energy sibling of :func:`normalize_temperature_c` (#961): a Wh meter
    was adopted as that many kWh, three orders of magnitude, because nothing
    consulted the unit.
    """
    factor = ENERGY_UNIT_TO_KWH.get(str(unit).strip())
    if factor is None:
        return None
    return value * factor


def state_unit(state: Any) -> Any:
    """The ``unit_of_measurement`` a state declares, or ``None``."""
    return (getattr(state, "attributes", None) or {}).get("unit_of_measurement")


def state_power_kw(
    state: Any, sign: Literal["signed", "clamp", "positive"] = "signed"
) -> float | None:
    """A power entity's live state as finite kW, or ``None`` (D7-s2-61).

    The one parse of a power state outside ``InputReader`` (which adds the
    staleness of a configured input, :func:`age_limit_for`): the state must
    be a finite number, its declared unit one :func:`normalize_power_kw`
    knows, and the converted figure finite too -- a MW reading near the
    float ceiling overflows on conversion. ``sign`` is the caller's policy,
    because the meters differ in what a sign means: ``signed`` keeps it (a
    grid meter exports below zero), ``clamp`` reads a negative as 0.0 (a
    production meter's standby draw is no production), ``positive`` reads
    zero or less as no reading (a ceiling cannot be zero). A range bound is
    the caller's too, against the envelope it owns.
    """
    if state is None:
        return None
    value = finite_float(getattr(state, "state", None))
    if value is None:
        return None
    kw = normalize_power_kw(value, state_unit(state))
    if kw is None or not math.isfinite(kw):
        return None
    if sign == "clamp":
        return max(0.0, kw)
    if sign == "positive":
        return kw if kw > 0.0 else None
    return kw


def temperature_c(raw: Any, unit: Any) -> float | None:
    """A raw temperature in degC, or ``None`` if not a finite number (#1513).

    Converted when ``unit`` is a temperature unit and adopted raw otherwise,
    which is what :func:`_value_in_model_units` does for ``read`` (#961).
    """
    value = finite_float(raw)
    if value is None:
        return None
    converted = normalize_temperature_c(value, unit)
    return value if converted is None else converted


def temperature_from_c(value_c: float, unit: Any) -> float:
    """:func:`normalize_temperature_c` inverted, for a write in an entity's
    own unit; the identity for a unit outside the table."""
    spec = TEMPERATURE_UNIT_TO_C.get(str(unit).strip())
    if spec is None:
        return value_c
    offset, factor = spec
    return value_c / factor - offset


#: A set-point state that holds no reading: the entity is down or has not reported.
_NO_SETPOINT = ("unknown", "unavailable", "none", "")
#: The service, and its data key, that writes a temperature set-point, per domain.
SETPOINT_SERVICES = {
    "climate": ("set_temperature", "temperature"),
    "number": ("set_value", "value"),
    "input_number": ("set_value", "value"),
    "water_heater": ("set_temperature", "temperature"),
}
#: The attributes a set-point entity states its range in: a climate entity's
#: and a water heater's ``min_temp``/``max_temp``, every other domain's
#: ``min``/``max``.
_RANGE_KEYS = {"climate": ("min_temp", "max_temp"), "water_heater": ("min_temp", "max_temp")}
_NUMBER_RANGE_KEYS = ("min", "max")


def _instance_unit(hass: Any) -> Any:
    units = getattr(getattr(hass, "config", None), "units", None)
    return getattr(units, "temperature_unit", None)


#: Domains whose target is the ``temperature`` attribute in the instance's
#: unit system, not the state: climate and water_heater.
_ATTRIBUTE_TARGET_DOMAINS = ("climate", "water_heater")


def setpoint_unit(hass: Any, entity_id: str, state: Any) -> Any:
    """The unit a set-point entity's target and range are in, by its domain.

    A climate entity's are attributes in the instance's unit system, which
    its state never declares, so the domain decides -- not whether a target
    attribute happens to be present (D12-s3-01). Any other entity declares
    its own.
    """
    if entity_id.split(".", 1)[0] in _ATTRIBUTE_TARGET_DOMAINS:
        return _instance_unit(hass)
    return state_unit(state)


def setpoint_and_unit(hass: Any, entity_id: str | None) -> tuple[float, Any] | None:
    """The set-point in degC and the unit its entity is written in (#1513).

    A number entity's state is its value; a climate entity's state is its
    HVAC mode and its target the ``temperature`` attribute, in the
    instance's unit system.
    """
    if not entity_id:
        return None
    state = hass.states.get(entity_id)
    raw = getattr(state, "state", None)
    if raw is None or str(raw).lower() in _NO_SETPOINT:
        return None
    unit = setpoint_unit(hass, entity_id, state)
    value = temperature_c(raw, unit)
    if value is None:
        unit = _instance_unit(hass)
        attrs = getattr(state, "attributes", None) or {}
        value = temperature_c(attrs.get("temperature"), unit)
    return None if value is None else (value, unit)


def read_setpoint(hass: Any, entity_id: str | None) -> float | None:
    """The set-point in degC, or ``None`` when it cannot be read."""
    reading = setpoint_and_unit(hass, entity_id)
    return None if reading is None else reading[0]


#: Home Assistant's ``ATTR_ASSUMED_STATE``: an entity that sets it shows what
#: it was last told, not what its device reports (an ``optimistic`` template).
ASSUMED_STATE_ATTR = "assumed_state"
#: A DHW climate's ``hvac_action`` -> whether hot water is being made (#4243).
_DHW_ACTIONS = {"heating": True, "idle": False, "off": False}


def read_dhw_running(hass: Any, entity_id: str | None) -> bool | None:
    """Whether the DHW set-point entity reports hot water being made, ``None`` unread.

    Only a ``climate`` answers: its ``hvac_action`` decides (``heating``
    yes, ``idle`` or ``off`` no, any other action unread), and with none its
    HVAC mode ``off`` is no. Any other mode is unread, as an enabled
    thermostat is not a running one; so is an unavailable or unknown state.
    """
    state = hass.states.get(entity_id) if entity_id and entity_id.startswith("climate.") else None
    mode = getattr(state, "state", None)
    if mode in (None, "unavailable", "unknown"):
        return None
    action = (getattr(state, "attributes", None) or {}).get("hvac_action")
    if action is not None:
        return _DHW_ACTIONS.get(str(action))
    return False if mode == "off" else None


def reads_back(hass: Any, entity_id: str | None) -> bool:
    """Whether the entity's state is its device's reading: not when it sets ``assumed_state``."""
    state = hass.states.get(entity_id) if entity_id else None
    return (getattr(state, "attributes", None) or {}).get(ASSUMED_STATE_ATTR) is not True


#: The widest temperature difference :func:`read_temperature_delta_k` reads
#: as one, K: a larger number is a wrong entity (a tank probe, a set-point),
#: which as a start hysteresis would bar every planned charge.
TEMPERATURE_DELTA_MAX_K = 20.0


def read_temperature_delta_k(hass: Any, entity_id: str | None) -> float | None:
    """A temperature *difference* in K (a hysteresis), or ``None`` unread.

    The unit's scale without its zero: K and °C stand as they are and °F is
    scaled by 5/9, where the absolute readers (:func:`normalize_temperature_c`)
    would read 2 K as -271 °C. A state with no unit is taken as K; a unit
    outside the temperature family, a non-number, or a value outside 0 to
    :data:`TEMPERATURE_DELTA_MAX_K` is no reading.
    """
    state = hass.states.get(entity_id) if entity_id else None
    value = finite_float(getattr(state, "state", None))
    unit = str(state_unit(state) or "").strip()
    scale = (TEMPERATURE_UNIT_TO_C.get(unit) or (None, None))[1] if unit else 1.0
    if value is None or scale is None:
        return None
    delta_k = value * scale
    return delta_k if 0.0 <= delta_k <= TEMPERATURE_DELTA_MAX_K else None


def read_start_hysteresis(state: Any, hass: Any, config: Mapping[str, Any]) -> None:
    """Put the pump's own start hysteresis per duty, K, on ``state``.

    ``state`` is the cycle's ``ThermalState`` and ``config`` the entry's
    effective options: ``dhw_start_hysteresis_k`` and
    ``space_start_hysteresis_k`` take what ``dhw_hysteresis_entity`` and
    ``space_hysteresis_entity`` read (:func:`read_temperature_delta_k`), and
    ``None`` for an option left empty or an entity that does not read, so a
    reading that goes away stops binding the plan the same cycle.
    ``dhw_setpoint_grid`` takes the grid a hot-water target is written on
    (:func:`setpoint_grid`), so the plan judges a charge against the target
    the pump is handed.
    """
    cfg = EntryConfig.from_mapping(config)
    state.dhw_setpoint_grid = setpoint_grid(hass, cfg.dhw_setpoint_entity)
    state.dhw_start_hysteresis_k = read_temperature_delta_k(hass, cfg.dhw_hysteresis_entity)
    state.space_start_hysteresis_k = read_temperature_delta_k(hass, cfg.space_hysteresis_entity)


def setpoint_range_c(hass: Any, entity_id: str | None) -> tuple[float | None, float | None]:
    """The set-point entity's own (min, max) in degC, ``None`` where it states none.

    Read from the attributes its domain carries, in the unit
    :func:`setpoint_unit` writes it in (L2: a climate slot read as a number
    was never clamped).
    """
    state = hass.states.get(entity_id) if entity_id else None
    if not entity_id or state is None:
        return None, None
    unit = setpoint_unit(hass, entity_id, state)
    low, high = _own_range(entity_id, state)
    return temperature_c(low, unit), temperature_c(high, unit)


def _own_range(entity_id: str, state: Any) -> tuple[float | None, float | None]:
    """The (min, max) ``state`` states, in the entity's own unit; ``None`` for an
    end it does not state as a number."""
    attrs = getattr(state, "attributes", None) or {}
    low_key, high_key = _RANGE_KEYS.get(entity_id.split(".", 1)[0], _NUMBER_RANGE_KEYS)
    return finite_float(attrs.get(low_key)), finite_float(attrs.get(high_key))


#: The step a set-point entity that states none accepts, in its own unit:
#: whole degrees, which many pumps' set-points take and nothing else
#: (tvofi, 2026-10-19).
DEFAULT_SETPOINT_STEP = 1.0
#: The attribute a set-point entity states its step in, per domain.
_STEP_KEYS = {"climate": "target_temp_step", "water_heater": "target_temp_step"}
_NUMBER_STEP_KEY = "step"
_ROUNDINGS: dict[str, Callable[[float], int]] = {
    "nearest": round, "up": math.ceil, "down": math.floor,
}


def setpoint_step(hass: Any, entity_id: str) -> float:
    """The step the entity accepts a set-point on, in its own unit."""
    state = hass.states.get(entity_id)
    attrs = getattr(state, "attributes", None) or {}
    step = finite_float(attrs.get(_STEP_KEYS.get(entity_id.split(".", 1)[0], _NUMBER_STEP_KEY)))
    return step if step is not None and step > 0.0 else DEFAULT_SETPOINT_STEP


def _on_step(value: float, step: float, rounding: str) -> float:
    """``value`` on a multiple of ``step``, rounded as ``rounding`` says.

    A value within a millionth of a step of a multiple is that multiple,
    so a whole degree that went through a unit conversion stays whole.
    """
    ratio = value / step
    near = round(ratio)
    turns = near if abs(ratio - near) < 1e-6 else _ROUNDINGS[rounding](ratio)
    return round(turns * step, 6)


def delivers_to(state: Any) -> bool:
    """Whether Home Assistant delivers a service call to the entity: it has a
    state and that state is not ``unavailable``.

    Home Assistant's entity services skip an entity that is not available, so
    a write sent there changes nothing and is never recorded as made. An
    ``unknown`` entity is still available and takes the call (D16-s1-05).
    """
    return state is not None and str(getattr(state, "state", "")) != "unavailable"


def step_bounds(hass: Any, entity_id: str, low: float, high: float) -> tuple[float, float]:
    """The lowest and the highest multiple of the entity's step inside ``[low, high]``, in its own unit; crossed where none is."""
    step = setpoint_step(hass, entity_id)
    return _on_step(low, step, "up"), _on_step(high, step, "down")


def on_entity_grid(hass: Any, entity_id: str, value: float) -> float:
    """``value``, in the entity's own unit, on its step inside its own range.

    The nearest multiple of the entity's step (``setpoint_step``), its stated
    minimum rounded up onto the step and its maximum down, so the result is
    a value the entity accepts; crossed ends give the maximum. No unit
    conversion: the caller's value and the entity's attributes
    (:func:`_own_range`) are both in the entity's own unit.
    """
    step = setpoint_step(hass, entity_id)
    out = _on_step(float(value), step, "nearest")
    low, high = _own_range(entity_id, hass.states.get(entity_id))
    if low is not None:
        out = max(out, _on_step(low, step, "up"))
    if high is not None:
        out = min(out, _on_step(high, step, "down"))
    return out


def _setpoint_unit_of(hass: Any, entity_id: str) -> Any:
    reading = setpoint_and_unit(hass, entity_id)
    return (
        reading[1] if reading is not None
        else setpoint_unit(hass, entity_id, hass.states.get(entity_id))
    )


class SetpointGrid(NamedTuple):
    """What a write to one set-point entity lands on: its unit, step and range.

    Plain values, so a reader with no ``hass`` (the plan, through
    ``ThermalState.dhw_setpoint_grid``) puts a target on the same step the
    write does.
    """

    unit: Any
    step: float
    low_c: float | None
    high_c: float | None

    def on_step(
        self,
        value_c: float,
        *,
        rounding: str = "nearest",
        lo_c: float | None = None,
        hi_c: float | None = None,
    ) -> float:
        """``value_c`` on the entity's step, in its own unit, returned in degC.

        ``rounding`` is ``nearest``, ``up`` or ``down``; ``lo_c`` rounds up and
        ``hi_c`` down, and the result stays between them, so a caller keeps a
        floor above its gate and a ceiling inside its configured maximum while
        the levels between round to nearest, monotone in the value. The step is
        the entity's own (``setpoint_step``) in the unit the write uses
        (#2285), so a Fahrenheit entity is quantised in Fahrenheit.
        """
        out = _on_step(temperature_from_c(value_c, self.unit), self.step, rounding)
        if lo_c is not None:
            out = max(out, _on_step(temperature_from_c(lo_c, self.unit), self.step, "up"))
        if hi_c is not None:
            out = min(out, _on_step(temperature_from_c(hi_c, self.unit), self.step, "down"))
        converted = temperature_c(out, self.unit)
        return out if converted is None else converted

    def bounded(
        self,
        value: float,
        floor: float = -1e9,
        *,
        rounding: str = "nearest",
        lo: float | None = None,
        hi: float | None = None,
    ) -> float:
        """``value`` (degC) inside the entity's own range, on its step.

        ``rounding`` for the value itself, ``lo`` (a heating floor) up and
        ``hi`` (a ceiling) down, the entity's own minimum up and maximum down.
        """
        low, high = self.low_c, self.high_c
        value = max(value, floor, low if low is not None else floor)
        lows = [v for v in (lo, low) if v is not None]
        highs = [high] if high is not None else []
        # The entity's range outranks a caller's ceiling: a write under its
        # minimum on the step is refused, so a ceiling below that is dropped and
        # the minimum, rounded up onto the step, holds.
        if hi is not None and (low is None or hi >= self.on_step(low, rounding="up")):
            highs.append(hi)
        return self.on_step(
            value, rounding=rounding,
            lo_c=max(lows) if lows else None, hi_c=min(highs) if highs else None,
        )


def _grid_of(hass: Any, entity_id: str) -> SetpointGrid:
    return SetpointGrid(
        _setpoint_unit_of(hass, entity_id), setpoint_step(hass, entity_id),
        *setpoint_range_c(hass, entity_id),
    )


def setpoint_grid(hass: Any, entity_id: str | None) -> SetpointGrid | None:
    """The grid a write to ``entity_id`` lands on; ``None`` for no entity or
    one with no state, which nothing is written to."""
    if not entity_id or hass.states.get(entity_id) is None:
        return None
    return _grid_of(hass, entity_id)


def quantise_setpoint_c(
    hass: Any,
    entity_id: str,
    value_c: float,
    *,
    rounding: str = "nearest",
    lo_c: float | None = None,
    hi_c: float | None = None,
) -> float:
    """``value_c`` on the entity's step (:meth:`SetpointGrid.on_step`), degC."""
    return _grid_of(hass, entity_id).on_step(value_c, rounding=rounding, lo_c=lo_c, hi_c=hi_c)


async def write_setpoint(hass: Any, entity_id: str, value: float) -> bool:
    """Write ``value``, already in the entity's own unit, to a set-point entity.

    The one service call every set-point write goes through. The value sent
    is on the entity's step (``setpoint_step``, whole degrees where it states
    none), a whole one as an integer, which a pump that takes no decimals
    accepts. It is inside the range the entity states when written
    (:func:`on_entity_grid`, the one clamp, reading :func:`_own_range`): the
    maximum rounded down onto the step, the minimum up, whichever caller asked.
    A caller's own bound (``SetpointGrid.bounded``) is the meaning of its
    value; this one is what the entity accepts. Crossed ends send the maximum.
    ``False``, and nothing called, for a domain with no set-point service.
    """
    domain = entity_id.split(".", 1)[0]
    service = SETPOINT_SERVICES.get(domain)
    if service is None:
        return False
    sent = on_entity_grid(hass, entity_id, value)
    await hass.services.async_call(
        domain, service[0],
        {"entity_id": entity_id, service[1]: int(sent) if sent.is_integer() else sent},
        blocking=True,
    )
    return True


class NumberReading(NamedTuple):
    """A number entity read in its OWN unit: no conversion applied.

    For a target that is a difference, not a temperature (the heat-curve
    offset): the absolute helpers read a kelvin entity's -2 as -275.15 degC.
    ``value`` is None while the entity holds no reading.
    """

    value: float | None
    unit: str
    lo: float | None
    hi: float | None


def number_reading(hass: Any, entity_id: str) -> NumberReading | None:
    """The entity's reading and declared range, raw; None with no state object."""
    state = hass.states.get(entity_id)
    if state is None:
        return None
    attrs = getattr(state, "attributes", None) or {}
    raw = str(state.state).strip()
    lo, hi = (finite_float(attrs.get(key)) for key in _NUMBER_RANGE_KEYS)
    return NumberReading(
        None if raw.lower() in _NO_SETPOINT else finite_float(raw),
        str(attrs.get("unit_of_measurement") or "").strip(), lo, hi,
    )


async def write_setpoint_c(
    hass: Any, entity_id: str, value_c: float, rounding: str = "nearest"
) -> bool:
    """Write ``value_c`` degC in the unit :func:`setpoint_and_unit` reads the entity in.

    One rule for the read and the write, so a written set-point reads back as
    itself. An entity with no reading yet is written in its domain's unit.
    ``rounding`` puts it on the entity's step (``quantise_setpoint_c``): a
    caller writing a ceiling passes ``down``.
    """
    unit = _setpoint_unit_of(hass, entity_id)
    on_step = quantise_setpoint_c(hass, entity_id, value_c, rounding=rounding)
    return await write_setpoint(hass, entity_id, temperature_from_c(on_step, unit))


def normalize_price_per_kwh(value: float, unit: Any) -> float | None:
    """Convert a price to major currency per kWh using its unit (#1513).

    A price sensor declares ``<money>/<energy>``: an ISO code or a symbol is
    the major unit, a minor one (öre, cent) a hundredth of it, and the energy
    kWh, MWh or Wh. Reading öre/kWh as SEK/kWh put a Nord Pool sensor's
    ``price_in_cents`` option into the plan at 100x. No unit at all is major
    currency per kWh, which is what a unit-less template sensor has always
    meant here; a unit outside this grammar returns ``None`` rather than a
    guess. The currency itself is never converted.
    """
    if unit is None or not str(unit).strip():
        return value
    money, sep, energy = str(unit).strip().partition("/")
    per_kwh = PRICE_ENERGY_TO_KWH.get(energy.strip().lower())
    money = money.strip()
    if not sep or per_kwh is None:
        return None
    if money.lower() in PRICE_MINOR_UNITS:
        return value * per_kwh / 100.0
    major = money in PRICE_MAJOR_SYMBOLS or (
        len(money) == 3 and money.isalpha() and money.isupper()
    )
    return value * per_kwh if major else None


def price_per_kwh(raw: Any, unit: Any) -> float | None:
    """A raw price in major currency per kWh, or ``None`` if not a finite
    number before or after unit conversion. An unparseable unit keeps the raw
    number, as every install read it before; the coordinator's
    ``price_unit_unrecognised`` notice names it.
    """
    value = finite_float(raw)
    if value is None:
        return None
    converted = normalize_price_per_kwh(value, unit)
    return finite_float(value if converted is None else converted)


def reading_price(reading: InputReading) -> float | None:
    """A price entity's reading in major currency per kWh, or ``None``."""
    return None if not reading.ok or reading.value is None else price_per_kwh(reading.value, reading.unit)


def newly_read(
    key: str, view: Mapping[str, Any], current: Mapping[str, Any], reads: Callable[[Mapping[str, Any]], bool],
) -> bool:
    """Whether saving ``view`` over ``current`` makes the cycle read another entity at ``key``.

    A source is read before it is stored (#4463): when it is chosen, and when
    a save is what makes the cycle read it (``reads``, asked of a
    configuration). One already in force is not read again: a feed down for
    now does not block the page.
    """
    return bool(view.get(key) != current.get(key) or (reads(view) and not reads(current)))


def live_price_errors(
    hass: Any, submit: Mapping[str, Any], current: Mapping[str, Any], key: str,
    reads: Callable[[Mapping[str, Any]], bool], now: Callable[[], datetime],
) -> dict[str, str]:
    """The refusal of a price entity the cycle's own reader could not read, once ``newly_read``."""
    merged = {**current, **submit}
    if not merged.get(key) or not newly_read(key, merged, current, reads):
        return {}
    read = entry_reader(hass, merged, now=now).read(key)
    return {key: "price_entity_empty"} if reading_price(read) is None else {}


def _value_in_model_units(
    state: Any, value: float, reading: InputReading
) -> float:
    """The state's numeric value in the degC/kWh the model works in (#961).

    The state machine converts a device-class sensor to the instance unit
    system, so the number means whatever its unit says it means. Only the
    temperature and energy families are converted here; power stays with
    :meth:`InputReader.read_power_kw`, whose unknown-unit refusal must not
    start firing for slots it does not own. A unit outside every table is
    adopted raw — ``read`` is the generic reader and most numeric states
    carry no convertible unit at all — but noted at debug, because a
    silently raw °F was exactly the defect.
    """
    unit = state_unit(state)
    converted = normalize_temperature_c(value, unit)
    if converted is None:
        converted = normalize_energy_kwh(value, unit)
    if converted is not None:
        value = converted
    elif unit is not None and str(unit).strip() not in POWER_UNIT_TO_KW:
        _LOGGER.debug(
            "Input %s (%s) reports unit %r, which no reader converts; "
            "adopting the raw state value",
            reading.key,
            reading.entity_id,
            unit,
        )
    # R5-D1-06 (#1297): `float()` parses "nan"/"inf"/"1e999" without
    # raising, so a hostile or broken sensor state reached the thermal
    # state as a non-finite float -- a "nan" indoor temperature published
    # a failed plan with NaN savings while the cycle reported success.
    # Raising here lands in `read`'s existing not_numeric handler: refused
    # exactly like a word. One check past the conversion covers both ends: no
    # conversion turns NaN into a number, and 1e306 MWh overflows in it (#4501).
    if not math.isfinite(value):
        raise ValueError(f"non-finite state {value!r}")
    return value


#: State strings that mean "yes". Deliberately wide: the same configuration
#: slot may be filled with a ``binary_sensor`` (``on``/``off``), a ``switch``,
#: an ``input_boolean``, or a plain ``sensor`` carrying whatever word the
#: source integration happened to publish. Being strict here would not make a
#: wrong answer less likely — it would only turn a readable flag into
#: ``not_boolean`` for half the users who configure it correctly.
BOOL_TRUE: frozenset[str] = frozenset(
    {
        "on",
        "true",
        "yes",
        "1",
        "home",
        "open",
        "opened",
        "heat",
        "heating",
        "detected",
        "active",
        "enable",
        "enabled",
        "online",
        "connected",
        "running",
    }
)

#: State strings that mean "no".
BOOL_FALSE: frozenset[str] = frozenset(
    {
        "off",
        "false",
        "no",
        "0",
        "not_home",
        "closed",
        "clear",
        "idle",
        "inactive",
        "disable",
        "disabled",
        "offline",
        "disconnected",
        "standby",
        "stopped",
    }
)


#: Tokens in the two tables above that describe what a machine is DOING
#: rather than the position of a flag.
#:
#: The flag slots accept a plain ``sensor`` as well as the three real flag
#: domains, and a generic heat-pump status sensor cycling
#: ``heating``/``running``/``idle``/``defrosting`` is exactly what a user
#: drops into one. Read as flags those words are actively wrong in every
#: slot: ``idle`` in the online slot reads as "the pump is off the network"
#: and freezes every learner, ``heating`` in the fault slot reads as an
#: alarm, and ``heating`` in the defrost slot marks every heating interval a
#: defrost — excluding it from COP learning and folding it into the duty.
#:
#: A ``binary_sensor``, ``switch`` or ``input_boolean`` cannot make that
#: mistake: its state is on/off by construction. So these words are accepted
#: from those domains and refused from free-text ones, where refusing means
#: "no evidence" — which for all three flags is the pre-v5.3.0 behaviour.
AMBIGUOUS_ACTIVITY_TOKENS: frozenset[str] = frozenset(
    {"heat", "heating", "running", "active", "idle", "inactive",
     "standby", "stopped"}
)

#: Domains whose state is a flag by construction rather than free text.
FLAG_DOMAINS: tuple[str, ...] = ("binary_sensor", "switch", "input_boolean")


def is_flag_domain(entity_id: str | None) -> bool:
    """Whether this entity's state is on/off by construction."""
    return str(entity_id or "").split(".", 1)[0] in FLAG_DOMAINS


def parse_bool(raw: Any, *, strict: bool = False) -> bool | None:
    """Interpret a state string as a flag, or ``None`` if it is not one.

    Numbers are read as "non-zero means yes". That is not a guess: the Tuya
    fault DP is a code where zero means healthy and anything else is a fault,
    and the source integration's own mapping is literally ``value != 0``. A
    user who points a flag slot at the raw code sensor instead of the derived
    binary sensor must get the same answer as the binary sensor would give.
    The same rule reads the defrost DP (0/1) correctly.

    Kept module-level rather than buried in ``read_bool`` so callers with
    their own extra rule on top — the external-heat override reads a flue
    *temperature* as a threshold, which is a heuristic about one sensor and
    emphatically not a general boolean — can reuse the vocabulary without
    inheriting a numeric rule that would be wrong for them.
    """
    if isinstance(raw, bool):
        return raw
    token = str(raw).strip().lower()
    if strict and token in AMBIGUOUS_ACTIVITY_TOKENS:
        return None
    if token in BOOL_TRUE:
        return True
    if token in BOOL_FALSE:
        return False
    # Only a finite number is a code (D1-s3-01): "nan", "inf" and "1e309" are
    # no reading, not a fault or a defrost.
    number = finite_float(token)
    return None if number is None else number != 0.0


def switch_reads(hass: Any, entity_id: str) -> bool | None:
    """An on/off target's own reading (:func:`reads_on`): on, off, or ``None`` unreadable or missing."""
    return reads_on(getattr(hass.states.get(entity_id), "state", None), entity_id)


def reads_on(raw: Any, entity_id: str | None) -> bool | None:
    """Whether an on/off target's state is on: ``None`` where it says neither.

    A ``climate`` state is its HVAC mode: ``off`` is off and every other mode
    is on, whichever it is, as ``climate.turn_off`` ends any of them. Any
    other domain's state is a flag (:func:`parse_bool`).
    """
    token = str(raw).strip().lower()
    if token in _INVALID_STATES:
        return None
    return token != "off" if str(entity_id or "").startswith("climate.") else parse_bool(token)


class StateLookupHass:
    """Weak-referenceable ``hass`` shim holding only ``.states.get``."""

    __slots__ = ("states", "__weakref__")

    def __init__(self, get_state: Callable[[str], Any]) -> None:
        self.states = SimpleNamespace(get=get_state)


def entry_reader(hass: Any, config: Any, *, now: Callable[[], datetime]) -> InputReader:
    """The entity reader under the install's staleness rules: its watchdog switch and age scale.

    The one way a configured entity is read, so nothing reads with the watchdog's defaults
    (D1-s2-52). ``now`` is the caller's clock and has no default: a reader left to the host's
    judged a reading's age by another clock than the cycle it stood in (D14-s3-02).
    """
    cfg = EntryConfig.from_mapping(config or {})
    return InputReader(hass, cfg, enabled=cfg.staleness_watchdog_enabled, scale=cfg.staleness_max_age_scale, now=now)


class InputReader:
    """Reads configured entities, applying the freshness and unit guards."""

    def __init__(
        self,
        hass: Any,
        config: Mapping[str, Any],
        *,
        enabled: bool = True,
        scale: float = 1.0,
        now: Any = None,
    ) -> None:
        self.hass = hass
        self.config = config
        self.enabled = bool(enabled)
        self.scale = float(scale)
        self._now: Callable[[], datetime] | None = now
        self.health = InputHealth(read_at=self._utcnow())

    def _utcnow(self) -> datetime:
        # The caller's clock (ADR-002 part 2): the coordinator hands in Home
        # Assistant's through ``entry_reader``, so this module imports nothing
        # above the pure layer; the fallback is the standard library's.
        if callable(self._now):
            return self._now()
        return datetime.now(UTC)

    def _age_minutes(self, state: Any) -> float | None:
        """Minutes since the sensor last reported, or ``None`` if not knowable.

        Delegates to :func:`age_of`, which refuses stamps ahead of now (#775).
        """
        age = age_of(state, self._utcnow())
        return None if age is None else age.total_seconds() / 60.0

    def _begin(
        self,
        key: str,
        max_age_minutes: float | _Unbounded | None,
        entity_id: str | None,
        *,
        record: bool = True,
    ) -> tuple[InputReading, Any]:
        """Resolve the entity and reject the states no reader can use.

        The half of a read that is identical whether the value turns out to
        be a number, a word or a flag: which entity, which age limit, and the
        three ways a read fails before its content is even looked at. Shared
        so that a string input cannot quietly acquire different rules about
        ``unavailable`` from a temperature.

        Returns ``(reading, state)``; ``state`` is ``None`` exactly when
        ``reading.problem`` has already been set and the caller should return
        it as-is. Such a refusal is recorded in ``InputHealth`` here, unless
        the caller never records (``record``: :func:`read_room`,
        :func:`read_entity_state`).
        """
        entity_id = entity_id if entity_id is not None else self.config.get(key)
        # A slot an earlier release stored as a list or a dict names no entity
        # (D1-s2-05): read as unset, it no longer raises out of every cycle as a
        # state-machine key.
        if not isinstance(entity_id, str):
            entity_id = None
        # `isinstance` rather than `is UNBOUNDED`: identical for a private
        # sentinel with one instance, and it is what narrows the union so
        # the `float()` below is checked rather than suppressed.
        if isinstance(max_age_minutes, _Unbounded):
            # Recorded as "no limit" rather than as a very large one, so the
            # diagnostics say what is actually true about this read.
            limit: float | None = None
        elif max_age_minutes is not None:
            limit = float(max_age_minutes)
        else:
            limit = max_age_for(key, self.scale)
        reading = InputReading(
            key=key, entity_id=entity_id, max_age_minutes=limit,
            quiet=bool(entity_id) and not slot_in_use(self.config, key),
        )

        state = self.hass.states.get(entity_id) if entity_id else None
        if not entity_id or not has_value(state):
            reading.problem = "not_configured" if not entity_id else "missing_entity" if state is None else "unavailable"
            if record:
                self.health.record(reading)
            return reading, None

        if max_age_minutes is None:
            reading.max_age_minutes = age_limit_for(
                self.hass, key, entity_id, state, self.scale, self._age_minutes(state)
            )
        return reading, state

    def _age_gate(self, reading: InputReading, state: Any) -> None:
        """Record the reading's age and flag it stale when over the limit."""
        age = self._age_minutes(state)
        reading.age_minutes = age
        # `age is None` is fresh only when there is no comparable stamp
        # (untimestamped stubs). A future stamp is the #775 fail-open.
        future = age is None and state_age(state, self._utcnow()) is not None
        limit = reading.max_age_minutes
        # Latched per install, input and entity (the reader is rebuilt every
        # read; one key for all inputs would re-warn as they alternate), and
        # cleared by every fresh read, so a stamp ahead again warns again.
        if log_held(
            self.hass, f"future_stamp:{reading.key}:{reading.entity_id}",
            self.enabled and future,
            "Input %s (%s) has a last-reported stamp ahead of the host "
            "clock; treating as stale rather than age 0",
            reading.key,
            reading.entity_id,
        ):
            reading.problem = "stale"
            return
        if self.enabled and limit is not None and age is not None and age > limit:
            # Keep the content populated so a caller that explicitly wants the
            # last known value can still degrade gracefully, but mark it so the
            # default path treats it as absent.
            reading.problem = "stale"
            reading.quiet = reading.quiet or (reading.key in QUIET_WHEN_PUSHED_KEYS and not source_polls(
                self.hass, reading.entity_id or "", state
            ))
            _LOGGER.debug(
                "Input %s (%s) is %.0f min old, over its %.0f min limit; "
                "treating as missing",
                reading.key,
                reading.entity_id,
                age,
                limit,
            )

    def read(
        self,
        key: str,
        *,
        max_age_minutes: float | _Unbounded | None = None,
        entity_id: str | None = None,
    ) -> InputReading:
        """Read one configured numeric entity.

        ``key`` is the configuration key, which also selects the age limit.
        Temperature and energy values are converted to the model's units (#961).
        """
        reading, state = self._begin(key, max_age_minutes, entity_id)
        if state is None:
            return reading

        try:
            raw_state: Any = getattr(state, "state", None)
            value = _value_in_model_units(
                state, float(raw_state), reading
            )
        except (TypeError, ValueError):
            reading.problem = "not_numeric"
            return self.health.record(reading)

        reading.value = value
        reading.unit = state_unit(state)
        self._age_gate(reading, state)
        if not plausible_c(key, value, reading.unit):
            # A sensor fault code is not a measurement at any age: withheld
            # outright, where a stale value stays readable (D1-s5-52).
            reading.value = None
            _set_problem(reading, "implausible")
            _LOGGER.debug(
                "Input %s (%s) reads %.1f, outside %s; treating as missing",
                key,
                reading.entity_id,
                value,
                INPUT_PLAUSIBLE_RANGE_C[key],
            )
        return self.health.record(reading)

    def read_state(
        self,
        key: str,
        *,
        max_age_minutes: float | _Unbounded | None = None,
        entity_id: str | None = None,
        valid: Any = None,
    ) -> InputReading:
        """Read one configured entity whose state is a word, not a number.

        The same contract as :meth:`read` in every respect that matters —
        the same problems, the same age limit from ``INPUT_MAX_AGE_MINUTES``,
        the same ``InputHealth`` record — with the content landing in
        ``text`` instead of ``value``. An operating mode nobody has reported
        for an hour is not evidence about the pump's current state, and
        pretending otherwise is the same mistake as trusting a flatlined
        thermometer.

        ``valid``, when given, is either a container of acceptable states
        (compared case-insensitively) or a predicate. A state outside it is
        reported as ``unknown_value`` rather than passed on, so a caller
        cannot mistake an unrecognised word for a meaningful one. Staleness
        outranks it: an old unrecognised value is stale first.
        """
        reading, state = self._begin(key, max_age_minutes, entity_id)
        if state is None:
            return reading

        reading.text = str(getattr(state, "state", "")).strip()
        self._age_gate(reading, state)
        if reading.problem is None and valid is not None:
            if callable(valid):
                accepted = bool(valid(reading.text))
            else:
                accepted = reading.text.lower() in {
                    str(v).strip().lower() for v in valid
                }
            if not accepted:
                reading.problem = "unknown_value"
        return self.health.record(reading)

    def read_bool(
        self,
        key: str,
        *,
        max_age_minutes: float | _Unbounded | None = None,
        entity_id: str | None = None,
        strict: Any = None,
    ) -> InputReading:
        """Read one configured entity as a flag.

        A thin layer over :meth:`read_state` so a defrost, online or fault
        signal inherits the freshness discipline rather than being read by
        hand. ``flag`` carries the interpretation; ``text`` keeps the word it
        came from, because "which state did it actually report" is the first
        question asked of a flag that is behaving oddly.
        """
        reading = self.read_state(
            key, max_age_minutes=max_age_minutes, entity_id=entity_id
        )
        if reading.text is None:
            return reading
        # Default: strict for anything that is not a flag domain by
        # construction, so a status sensor cannot be read as a flag. Callers
        # may force it either way, but nobody has to remember to.
        strict_now = (
            is_flag_domain(reading.entity_id) is False
            if strict is None
            else bool(strict)
        )
        flag = parse_bool(reading.text, strict=strict_now)
        if flag is None:
            _set_problem(reading, "not_boolean")
            return reading
        # Set even on a stale reading, mirroring ``read`` keeping ``value``:
        # ``ok`` is already False, and a caller that deliberately wants the
        # last known flag must be able to reach it.
        reading.flag = flag
        return reading

    def read_power_kw(self, key: str) -> InputReading:
        """Read a power entity and normalise it to kW."""
        reading = self.read(key)
        if reading.value is None:
            return reading
        reading = _converted(reading, normalize_power_kw(reading.value, state_unit(self.hass.states.get(reading.entity_id))))
        if reading.value is not None and not plausible_kw(key, reading.value):
            reading.value = None
            _set_problem(reading, "implausible")
        return reading

    def read_state_power_kw(
        self, key: str, *, entity_id: str, sign: Literal["signed", "clamp", "positive"]
    ) -> float | None:
        """:func:`state_power_kw` of ``entity_id``, or ``None`` where this reader's age gate refuses it."""
        if not self.read(key, entity_id=entity_id).ok:
            return None
        kw = state_power_kw(self.hass.states.get(entity_id), sign=sign)
        return kw if kw is None or plausible_kw(key, kw) else None

    def read_flow_kg_s(self, key: str, *, min_kg_s: float | None = None) -> InputReading:
        """Read a water-flow entity and normalise it to kg/s (#2016).

        An unknown unit, a negative reading and one over
        :data:`INPUT_FLOW_MAX_KG_S` are absent, not adopted; a flow
        under ``min_kg_s``, where water must move (``flow_meter.metered_run``), is ``no_flow``.
        """
        reading = self.read(key)
        if reading.value is None:
            return reading
        reading = _converted(reading, normalize_flow_kg_s(reading.value, state_unit(self.hass.states.get(reading.entity_id))))
        if reading.value is None:
            return reading
        if not 0.0 <= reading.value <= INPUT_FLOW_MAX_KG_S:
            reading.value = None
            _set_problem(reading, "implausible")
        elif min_kg_s is not None and reading.value < min_kg_s:
            _set_problem(reading, "no_flow")
        return reading


#: The key a room reading carries: it names no configuration slot and no
#: table entry, because a room never enters ``InputHealth`` (#3616).
ROOM_READING_KEY = "room_temperature"


def _converted(reading: InputReading, value: float | None) -> InputReading:
    """``reading`` holding its unit conversion's ``value``: absent with ``None`` (no known unit) or an overflow."""
    reading.value = finite_float(value)
    if reading.value is None:
        _set_problem(reading, "unknown_unit" if value is None else "not_numeric")
    return reading


def room_temperature_c(hass: Any, entity_id: str, state: Any) -> float | None:
    """What one room thermometer's ``state`` reads, degC, by :func:`read_room`'s rule; no range and no age."""
    if entity_id.startswith("climate."):
        return temperature_c((getattr(state, "attributes", None) or {}).get("current_temperature"), _instance_unit(hass))
    return temperature_c(getattr(state, "state", None), state_unit(state))


def read_room(reader: InputReader, entity_id: str) -> RoomReading:
    """One room thermometer (#3616), through ``reader``'s entity and age stages.

    A ``climate``'s state is its HVAC mode, so its temperature and target are
    the ``current_temperature`` and ``temperature`` attributes in the
    instance's unit system -- :func:`setpoint_and_unit`'s rule -- and calling
    is ``hvac_action == "heating"``; a ``sensor`` reads its state in its own
    unit. The age limit is the indoor sensor's, a thermostat reporting on
    change; the range is a room's, :data:`~.const.ROOM_AIR_RANGE_C`.

    A module function beside the reader rather than a method of it, and never
    recorded in ``reader.health`` on any path: one dead thermostat among
    twenty is the room list's to report, not an input problem.
    """
    reading, state = reader._begin(
        ROOM_READING_KEY, _scaled(QUIET_STORE_MAX_AGE_MINUTES, reader.scale), entity_id, record=False)
    if state is None:
        return RoomReading(entity_id, None, problem=reading.problem)
    attrs = getattr(state, "attributes", None) or {}
    target, calling, mode = None, None, None
    value = room_temperature_c(reader.hass, entity_id, state)
    if entity_id.startswith("climate."):
        target = temperature_c(attrs.get("temperature"), _instance_unit(reader.hass))
        action = attrs.get("hvac_action")
        calling = None if action is None else action == "heating"
        mode = str(state.state)
    if value is None:
        reading.problem = "not_numeric"
    else:
        reader._age_gate(reading, state)
        if not ROOM_AIR_RANGE_C[0] <= value <= ROOM_AIR_RANGE_C[1]:
            value = None
            _set_problem(reading, "implausible")
    return RoomReading(entity_id, value, target, calling, mode, reading.problem)


def read_rooms(reader: InputReader, entity_ids: Collection[str]) -> tuple[RoomReading, ...]:
    """:func:`read_room` over the configured list, in its order."""
    return tuple(read_room(reader, entity_id) for entity_id in entity_ids)


def read_groups(
    reader: InputReader, groups: Sequence[ZoneGroupSpec], indoor_c: float | None, rooms: Sequence[RoomReading] = (),
) -> list[float | None]:
    """Each zone group's temperature, None where nothing in it reads.

    Its own thermometer. Without one the indoor thermometer, ``indoor_c``, stands for the
    first group, and the mean of its own rooms among ``rooms`` for any group
    (:func:`.rooms.measured_c`, with its quorum): the thermostats the page was given.
    """
    def of(i: int, group: ZoneGroupSpec) -> float | None:
        if group.sensor_entity:
            return usable_c(read_room(reader, group.sensor_entity))
        if not i and indoor_c is not None:
            return indoor_c
        return measured_c([room for room in rooms if room.entity_id in group.rooms], False)

    return [of(i, group) for i, group in enumerate(groups)]


def read_entity_state(reader: InputReader, key: str, entity_id: str) -> tuple[Any, str | None]:
    """Read one list-configured entity's state through ``reader``'s gates without recording ``InputHealth``."""
    reading, state = _entity_state_reading(reader, key, entity_id)
    return state, reading.problem


def _entity_state_reading(reader: InputReader, key: str, entity_id: str) -> tuple[InputReading, Any]:
    reading, state = reader._begin(key, None, entity_id, record=False)
    if state is not None:
        reader._age_gate(reading, state)
    return reading, state


#: The slots other passes read with readers of their own.
_SECONDARY_KEYS = (
    CONF_DHW_INLET_ENTITY, CONF_BUFFER_ROOM_TEMP_ENTITY, CONF_INDOOR_HUMIDITY_ENTITY, CONF_GRID_FEE_ENTITY,
    CONF_HYBRID_SOURCE_COST_ENTITY, CONF_PV_EXPORT_PRICE_ENTITY, CONF_COMPRESSOR_FREQ_ENTITY, CONF_COMPRESSOR_FREQ_SENSOR,
)


def record_secondary(reader: InputReader, config: EntryConfig) -> None:
    """Record in ``reader.health`` the inputs other passes read with readers of their own.

    The solve, the settlement and the frequency map read these at their own
    instants, so a dead one was in no health record and the Input Problem
    sensor read fine (D1-s2-11). A slot nothing stands on is left out
    (:data:`SLOT_IN_USE`). The forecast list shares one key, so its first failing entity
    stands for it.
    """
    for key in _SECONDARY_KEYS:
        if slot_in_use(config, key):
            reader.read(key)
    if slot_in_use(config, CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY):
        reader.read_bool(CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY, max_age_minutes=UNBOUNDED)
    if slot_in_use(config, CONF_PV_PRODUCTION_ENTITY):
        reader.read_power_kw(CONF_PV_PRODUCTION_ENTITY)
        for entity_id in config.pv_forecast_entities:
            reading = _entity_state_reading(reader, CONF_PV_FORECAST_ENTITIES, entity_id)[0]
            if reading.problem is not None:
                reader.health.record(reading)
                break


def has_value(state: Any) -> bool:
    """Whether ``state`` carries a value at all, before any guard judges it."""
    raw = getattr(state, "state", None) if state is not None else None
    return raw is not None and str(raw).lower() not in _INVALID_STATES


#: The problems a state event can show have cleared: the entity was not in the
#: state machine, or held no value. Age, plausibility and units are judged by
#: the re-read, never by the event.
RETURN_WATCHED_PROBLEMS: frozenset[str] = frozenset({"missing_entity", "unavailable"})


class InputReturnWatch:
    """Ask for a re-read as soon as an input the last read could not use returns.

    A configured entity absent at one read -- an MQTT entity discovery has not
    re-created yet when this integration starts or reloads -- otherwise stayed
    ``missing_entity`` until the next scheduled update, one
    ``optimization_interval`` later, with every learner frozen and the planner
    steering from the value pinned before it. The watch reads nothing itself:
    ``request`` asks the owner for a refresh, so the returned value passes
    every guard a scheduled read applies, and one they reject keeps the
    learners frozen.

    Its edges are injected, as the reader's clock is: ``track(entity_ids,
    action)`` subscribes ``action`` to those entities' state changes and
    returns the unsubscribe; ``request()`` asks for a refresh. So this module
    imports no Home Assistant and holds no reference to its owner.

    A request can be dropped: Home Assistant's debouncer discards a call while
    a cycle is in flight. So a return stays pending until a read has run after
    it (``arm`` is that read's snapshot), and only a re-read that ran starts the
    ``spacing_s`` hold. A second return before that read asks again; one inside
    ``spacing_s`` of a re-read asks for nothing, which bounds a sensor flapping
    between ``unavailable`` and a value at one extra update per interval.
    """

    def __init__(
        self,
        track: Callable[[list[str], Callable[[Any], None]], Callable[[], None]],
        request: Callable[[], Any],
        spacing_s: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.track = track
        self.request = request
        self.spacing_s = float(spacing_s)
        self.clock = clock
        self.released = False
        self._entities: frozenset[str] = frozenset()
        self._unsub: Callable[[], None] | None = None
        self._pending: set[str] = set()
        self._reread_at: dict[str, float] = {}

    def arm(self, health: InputHealth) -> None:
        """Take a read's snapshot: settle what it re-read, watch what it lacked."""
        if self.released:
            return
        now = self.clock()
        for entity_id in self._pending:
            self._reread_at[entity_id] = now
        self._pending.clear()
        wanted = frozenset(
            reading.entity_id
            for reading in health.readings.values()
            if reading.entity_id and reading.problem in RETURN_WATCHED_PROBLEMS
        )
        if wanted == self._entities:
            return
        self._drop()
        self._entities = wanted
        if wanted:
            self._unsub = self.track(sorted(wanted), self._on_event)

    def _on_event(self, event: Any) -> None:
        data = getattr(event, "data", {})
        entity_id = data.get("entity_id")
        if (
            self.released
            or entity_id not in self._entities
            or not has_value(data.get("new_state"))
        ):
            return
        reread = self._reread_at.get(entity_id)
        if reread is not None and self.clock() - reread < self.spacing_s:
            return
        self._pending.add(entity_id)
        self.request()

    def _drop(self) -> None:
        unsub, self._unsub = self._unsub, None
        if unsub is not None:
            unsub()

    def release(self) -> None:
        """Drop the listener for good; a later ``arm`` registers nothing (#236)."""
        self.released = True
        self._drop()
        self._entities = frozenset()
        self._pending.clear()


def health_summary(stale_keys: Collection[str], missing_keys: Collection[str]) -> str:
    """One-line description from the two sets, so the wording has one owner.

    :func:`stale_summary` reads them off an :class:`InputHealth`; the
    diagnostics read them at the export instant, where staleness is re-judged
    from an age and its own published limit and the sets are built there.
    """
    if not stale_keys and not missing_keys:
        return "ok"
    parts = []
    if stale_keys:
        parts.append(f"{len(stale_keys)} stale")
    if missing_keys:
        parts.append(f"{len(missing_keys)} missing")
    return ", ".join(parts)


def stale_summary(health: InputHealth) -> str:
    """One-line description for the diagnostic entity's state."""
    return health_summary(health.stale_keys, health.missing_keys)


#: Human wording for each reading problem, for
#: :func:`describe_problem`. Raw tokens read as codes; a user deciding
#: which sensor to go and fix is owed words. The keys are every class a
#: reading publishes (``not_configured`` never is): ``tests/debug_collect.py``
#: holds them equal to the classes this module sets, by any route, and the
#: card enumerates its own wording against them. A token outside the table
#: still renders as itself, so a failure class cannot publish nothing.
PROBLEM_WORDS: dict[str, str] = {
    "implausible": "outside its plausible range",
    "missing_entity": "entity not found",
    "no_flow": "no flow while the compressor runs",
    "not_boolean": "not a yes/no flag",
    "not_numeric": "not a number",
    "stale": "stale",
    "unavailable": "unavailable",
    "unknown_unit": "unknown unit",
    "unknown_value": "unrecognized state",
}


def describe_problem(entry: InputProblem) -> str:
    """One line for one :meth:`InputHealth.details` entry.

    ``"sensor.indoor: stale (last report 47 min)"`` -- the entity a user
    configured, the failure class in words, and the age when the class is
    staleness and the reader could measure it. Staleness is the one class
    where "how long ago" is the whole diagnosis, so it is the one class
    that carries a number.
    """
    problem = str(entry.get("problem"))
    word = PROBLEM_WORDS.get(problem, problem)
    if problem == "stale" and (age := entry.get("age_minutes")) is not None:
        return f'{entry["entity_id"]}: {word} (last report {age:.0f} min)'
    return f'{entry["entity_id"]}: {word}'


def age_of(state: Any, now: datetime) -> timedelta | None:
    """Age of a Home Assistant state object, for callers outside the reader.

    The reader's rule exactly (D1-s5-01): :func:`state_age`'s stamp chain,
    and ``None`` for a stamp ahead of ``now``, which every caller refuses.
    """
    age = state_age(state, now)
    return None if age is None or age < timedelta(0) else age

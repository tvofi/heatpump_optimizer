"""Circulation pump scheduling (item 6): stop pumping heat nobody asked for.

Two pumps, two very different risk profiles:

* **The VVC pump** (hot-water circulation loop) exists so the tap runs hot
  immediately. Outside the demand windows nobody is at the tap, and the
  loop is a radiator fed straight from the tank — often 1–2 kWh/day of
  standby loss. Running it only inside the windows, plus a lead so the
  loop is hot when the window opens, is a pure win. Worst case of a wrong
  OFF: someone waits twenty seconds for hot water.
* **The space circulation pump** moves heat from the buffer/pump to the
  emitters. A wrong OFF here can cool the house or, in winter, freeze a
  pipe. It is therefore guarded by hard rails. It is forced ON whenever the
  heat curve is driven, a zone nears its comfort floor, or it freezes
  outside. It also runs when the plan wants heat without a proven buffer
  tank that lets the loop stand. It switches off only in idle warm slots or
  behind a proven tank while rooms sit above the floor; when in doubt, it
  runs.

Both decisions are pure functions; the coordinator actuates only on
transitions, and only for entities the user explicitly configured.
"""
from __future__ import annotations

import math
from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime
from typing import Any

from .cold_watch import BELOW_K
from .const import (
    CONF_BUFFER_TANK_TEMP_ENTITY, CONF_BUFFER_TANK_VOLUME, CONF_INDOOR_TEMP_ENTITY, CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_WOOD_TANK_TOP_ENTITY, DEFAULT_AWAY_DHW_MIN_TEMP, DHW_MIXED_USE_TEMP, SPACE_PUMP_FLOOR_MARGIN_C, finite_float,
)
from .dhw_schedule import Window, hour_in_windows, hours_until_next_window, windows_in_force
from .drift import utc_elapsed_seconds
from .entry_config import EntryConfig
from .inputs import InputHealth
from .rooms import RoomReading, measured_c, usable_c
from .thermal_model import ThermalParameters, ThermalState, channel_heating_steps
from .wood_fuel import wood_furnace_on
from .zone_groups import sensor_tells, unheated_rooms, zone_temperatures

#: How far under the buffer's ceiling a store that a fire warms must stay for the pump to stand, K.
TANK_LINE_MARGIN_K = 3.0
#: The least time between two changes of the tank stop, s: a room at the top does not chatter the relay.
STOP_WAIT_S = 30 * 60.0
#: The longest one stand, s, and the run that then keeps the pump from seizing, s.
STAND_MAX_S = 24 * 3600.0
EXERCISE_S = 10 * 60.0

def vvc_should_run_at(
    now: datetime, params: Any | None, lead_minutes: float, holidays: Collection[date] = (),
) -> tuple[bool, str]:
    """``vvc_should_run`` at ``now`` on the windows in force (D17-s3-51).

    Today's windows (``dhw_schedule.windows_in_force``) decide the window,
    and tomorrow's the lead across midnight. ``params`` ``None`` is no
    schedule: hot water is always required.
    """
    if params is None:
        return vvc_should_run(now, None, lead_minutes)
    return vvc_should_run(
        now,
        windows_in_force(params, None, now, holidays),
        lead_minutes,
        windows_in_force(params, None, now, holidays, days=1),
    )


def vvc_should_run(
    now: datetime, windows: list[Window] | None, lead_minutes: float,
    tomorrow: list[Window] | None = None,
) -> tuple[bool, str]:
    """Whether the hot-water circulation loop should run right now.

    Inside a demand window, or within the lead time before one opens, the
    loop must be hot; anywhere else it is pure standby loss. With no
    schedule (``None``) hot water is "always required" and the pump is
    simply left on — the schedule can only save where a schedule exists. An
    empty list is a schedule with no window today (a day-aware spec's day
    with no segment, ``dhw_schedule.windows_in_force``): nothing to keep hot.
    ``tomorrow`` is the next day's windows, which a lead crossing midnight
    reads; ``None`` reads today's again, the every-day schedule.
    """
    if windows is None:
        return True, "no demand windows; hot water always required"
    if hour_in_windows(now.hour + now.minute / 60.0, windows):
        return True, "inside a hot-water demand window"
    lead_h = max(0.0, float(lead_minutes)) / 60.0
    # "Does any window OPEN within the lead", not "is the instant now+lead
    # inside one". Probing the single instant left a hole in the final
    # approach to any window shorter than the lead — off during exactly
    # the minutes the pre-heat exists for.
    until = hours_until_next_window(now, list(windows), tomorrow)
    if lead_h > 0.0 and until is not None and 0.0 < until <= lead_h:
        return True, f"window opens within {int(lead_minutes)} min; pre-heating the loop"
    return False, "outside every demand window"


def floor_rails(
    params: Any, state: Any, floors: Sequence[float], rooms: Iterable[RoomReading] = (),
) -> list[tuple[float, float]]:
    """Each zone's temperature beside the floor it is held to: the room, both floors, or each group an emitter
    heats. No heat of the pump's reaches a group without one, so its cold asks for none. Unread zones are left out.

    ``rooms``: the listed rooms' readings, each usable one a zone of the space pump's rail. The house
    reading can be the list's mean, which hides one cold room (D6-s6-13). With groups a room is held to
    its own group's floor, and one in no group, or in a group without an emitter, to none."""
    read = [(room.entity_id, air) for room in rooms if (air := usable_c(room)) is not None]
    if params.nzone_active:
        rows = zip(params.zone_groups, zone_temperatures(params, state)[0].tolist(), floors)
        return [(air, floor) for group, own, floor in rows if group.emitter_share > 0.0
                for air in (own, *(air for name, air in read if name in group.rooms))]
    zones = [state.room_temperature, *(air for _name, air in read)]
    if params.two_floors:
        zones += [state.upper_floor_temperature, state.lower_floor_temperature]
    return [(float(z), floors[0]) for z in zones if z is not None]


def measured_beside_floor(
    params: Any, house_c: float | None, floors: Sequence[float], rooms: Sequence[RoomReading],
) -> tuple[float | None, float]:
    """The temperature thermometers read of the house this cycle, and the floor in force where they stand, °C.

    ``house_c`` is the indoor sensor's reading, None where it gave none: it stands in the first zone. Without it, the
    listed rooms' mean, None under their quorum, beside the mean of their own zones' floors; a room in no zone is held
    to the first's. No heat of the pump's reaches a zone without an emitter, so its cold is no fault: its thermometers
    are left out, and the first zone is the first with one."""
    own = {name: floor for group, floor in zip(params.zone_groups, floors) for name in group.rooms}
    first = next((floor for group, floor in zip(params.zone_groups, floors) if group.emitter_share > 0.0), floors[0])
    if house_c is not None and sensor_tells(params.zone_groups):
        return house_c, first
    told = [room for room in rooms if room.entity_id not in unheated_rooms(params.zone_groups)]
    mean = measured_c(told, params.two_floors)
    if mean is None:
        return None, first
    beside = [own.get(room.entity_id, first) for room in told if usable_c(room) is not None]
    return mean, sum(beside) / len(beside)


def measured_dhw_beside_floor(
    params: ThermalParameters,
    tank_c: float | None,
    away_state: Any = None,
    *,
    dhw_blocked: bool = False,
) -> tuple[float | None, float, bool] | None:
    """The hot-water tank reading beside its floor and whether heat is allowed; None when hot water is off or blocked."""
    if not params.dhw_enabled or dhw_blocked:
        return None
    base = min(DHW_MIXED_USE_TEMP + BELOW_K, params.dhw_min_temp, params.dhw_tank_setpoint)
    if away_state is not None and away_state.active and not (away_state.recovery_active or away_state.dhw_recovery_active):
        return tank_c, min(base, away_state.dhw_min_temperature or DEFAULT_AWAY_DHW_MIN_TEMP), False
    return tank_c, base, True


def space_pump_should_run(
    *,
    plan_heat_now: bool,
    plan_heat_next: bool,
    curve_driven: bool,
    rails: Sequence[tuple[float, float]],
    outdoor_temp: float | None,
) -> tuple[bool, str]:
    """Whether the space circulation pump must run — rails first.

    Every rail is a reason to run; the OFF branch is reached only when
    none holds. The asymmetry is deliberate: the savings of an extra OFF
    hour are watts, the cost of a wrong OFF is a cold house or a burst
    pipe. The 0 °C rail protects the external emitter loop and reads no frost
    hold option: ``frost_hold`` keeps the unit's own power switch on, a
    separate circulation.
    """
    if plan_heat_now:
        return True, "the plan commands heat this step"
    if plan_heat_next:
        return True, "the plan commands heat next step"
    if curve_driven:
        return True, "the heat curve is being driven"
    if outdoor_temp is None:
        return True, "outdoor temperature unknown; not risking it"
    if float(outdoor_temp) < 0.0:
        return True, "freezing outside; circulation protects the pipes"
    margin = SPACE_PUMP_FLOOR_MARGIN_C
    for temp, floor in rails:
        if temp < floor + margin:
            return True, (
                f"a zone is within {margin:.1f} °C of its comfort floor"
            )
    return False, "provably idle and warm; trimming pump losses"


def tank_between(params: ThermalParameters, config: Mapping[str, Any]) -> bool:
    """Whether a tank is proven to stand between the heat pump and the space pump.

    A throttling valve and a volume worth planning around (``buffer_is_store``),
    the volume an answer the entry stores, not the form's default. Three setups
    keep today's pump. A combi store's bill rose with a standing pump. Zone groups
    have targets of their own, which one house band does not answer for. A wood
    tank the plan does not model holds heat that the plan spends as if it were not there."""
    return bool(params.buffer_is_store and CONF_BUFFER_TANK_VOLUME in config
                and not params.one_store and not params.nzone_active
                and (params.two_tank_modelled or not params.wood_tank_configured))


def read_zones(
    state: ThermalState, health: InputHealth, rooms: Sequence[RoomReading], two_floors: bool,
) -> ThermalState:
    """``state`` with every zone no thermometer reads this cycle at None, which :func:`floor_rails`
    leaves out: a held or a planned temperature is no reason to stop a pump."""
    house = health.live(CONF_INDOOR_TEMP_ENTITY) is not None or measured_c(rooms, two_floors) is not None
    lower = health.live(CONF_LOWER_FLOOR_TEMP_ENTITY) is not None
    unread: Any = None
    return replace(state, room_temperature=state.room_temperature if house else unread,
                   upper_floor_temperature=state.upper_floor_temperature if house else unread,
                   lower_floor_temperature=state.lower_floor_temperature if lower else unread)


def fired_store_c(
    params: ThermalParameters, config: Mapping[str, Any], health: InputHealth, fired: bool,
) -> float | None:
    """The top of the store that heat the optimizer does not command warms, °C, for :class:`TankHouse`.

    A wood furnace, an outside heat source or one detected now (``fired``) warms the wood tank
    where there is one, else the buffer. The heat pump stops itself, so no fire is no store."""
    if not (fired or wood_furnace_on(config) or EntryConfig.from_mapping(config).external_heat_entity):
        return -math.inf
    return health.live(CONF_WOOD_TANK_TOP_ENTITY if params.wood_tank_configured else CONF_BUFFER_TANK_TEMP_ENTITY)


@dataclass(frozen=True)
class TankHouse:
    """What :func:`tank_stop` decides on, for one instant."""

    #: :func:`tank_between`, and nothing that overrides the plan in force
    allowed: bool
    #: each read zone beside its floor, °C
    rails: Sequence[tuple[float, float]]
    #: the band's top and the day's highest target, °C (``away.delivered_band``)
    top_c: float
    target_c: float
    #: None: not read
    outdoor_c: float | None
    #: the store that heat we do not command warms, °C: None unread, ``-inf`` where there is none
    fired_c: float | None
    #: the buffer's ceiling, °C
    ceiling_c: float


@dataclass(frozen=True)
class TankStop:
    """Whether the tank stop holds the pump, and since when; ``exercising``: a long stand's run is on."""

    holds: bool = False
    since: datetime | None = None
    exercising: bool = False


def _may_stand(house: TankHouse) -> bool:
    """No reason to end a stand at once."""
    if not house.allowed or not house.rails or house.outdoor_c is None or house.fired_c is None:
        return False
    return (house.outdoor_c >= 0.0 and house.fired_c <= house.ceiling_c - TANK_LINE_MARGIN_K
            and all(temp >= floor + SPACE_PUMP_FLOOR_MARGIN_C for temp, floor in house.rails))


def _rooms_warm(house: TankHouse, begun: bool) -> bool:
    """Every zone over the day's highest target and, to begin, the warmest at the top of its band."""
    temps = [temp for temp, _floor in house.rails]
    return min(temps) > house.target_c and (begun or max(temps) >= house.top_c)


def tank_stop(house: TankHouse, was: TankStop, now: datetime) -> TankStop:
    """The stop a proven tank adds to today's answer; it never starts the pump.

    It begins with the warmest zone at the top of its band and every zone over
    the day's highest target. It holds while every zone is over that target.
    :func:`_may_stand` ends it at once. Its other changes wait
    :data:`STOP_WAIT_S`. A stand of :data:`STAND_MAX_S` is broken for
    :data:`EXERCISE_S`. A clock set back leaves the age unknowable: no wait."""
    begun = was.holds or was.exercising
    if not _may_stand(house):
        return TankStop(False, now) if begun else was
    age_s = math.inf if was.since is None else utc_elapsed_seconds(now, was.since)
    if age_s < 0.0:
        age_s = math.inf
    wanted = _rooms_warm(house, begun)
    if was.exercising:
        return was if wanted and age_s < EXERCISE_S else TankStop(wanted, now)
    if wanted and was.holds:
        return was if age_s < STAND_MAX_S else TankStop(False, now, exercising=True)
    return was if wanted == was.holds or age_s < STOP_WAIT_S else TankStop(wanted, now)


def space_pump_follows(
    result: Any, action: Mapping[str, Any], now: datetime, dt_hours: float,
    rails: Sequence[tuple[float, float]], outdoor_temp: float | None,
) -> tuple[bool, str]:
    """:func:`space_pump_should_run` at ``now`` on the plan in force and the action it was cut into."""
    idx, schedule = 0, None
    if result is not None and result.power_schedule:
        schedule = channel_heating_steps(result.power_schedule, result.dhw_power_schedule)
        if result.timestamps:
            # #1299: the plan walks real instants, not wall clocks.
            since0_h = utc_elapsed_seconds(now, result.timestamps[0]) / 3600.0
            idx = int(since0_h / max(dt_hours, 1e-6))
    heat_now, heat_next = plan_commands_heat(schedule, idx)
    return space_pump_should_run(
        plan_heat_now=heat_now, plan_heat_next=heat_next,
        curve_driven=bool(action.get("heat_pump_on")) or abs(finite_float(action.get("displace_value"), 0.0)) > 0.01,
        rails=rails, outdoor_temp=outdoor_temp,
    )


def plan_commands_heat(
    space_heating: Sequence[bool] | None, step_index: int
) -> tuple[bool, bool]:
    """(heat now, heat next step) read from the plan's space-heating steps.

    ``space_heating`` is ``thermal_model.channel_heating_steps`` over the plan's
    space and hot-water schedules, which the coordinator passes in: a space
    share on a step the plan runs no pump at commands no heat (D8-s1-01).
    """
    if not space_heating:
        return True, True  # no plan yet — the rails treat unknown as ON
    n = len(space_heating)
    idx = max(0, min(int(step_index), n - 1))
    nxt = min(idx + 1, n - 1)
    return bool(space_heating[idx]), bool(space_heating[nxt])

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
  plan wants heat now or next step, whenever the heat curve is being
  driven, whenever any zone sits close to its comfort floor, and whenever
  it is freezing outside. It switches off only in slots that are provably
  idle AND warm; when in doubt, it runs. The pump is a loss-trimming
  follower of the plan, never something the optimizer chooses.
  Behind a proven tank (:func:`tank_between`) one stop is added to that,
  and none removed: :func:`tank_stop` holds the pump while the rooms are
  warm, planned heat or not, and the heat stays in the tank. The plan is
  told where that stop will hold it (:meth:`PlannedStop.flow`), and the
  stop begins only where the plan in force is lower with it than without.

Every decision is a pure function; ``circulation`` actuates only on
transitions, and only for entities the user explicitly configured.
"""
from __future__ import annotations

import math
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime
from typing import Any

import numpy as np

from .const import (
    CONF_BUFFER_TANK_TEMP_ENTITY, CONF_BUFFER_TANK_VOLUME, CONF_INDOOR_TEMP_ENTITY, CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_WOOD_TANK_TOP_ENTITY, SPACE_PUMP_FLOOR_MARGIN_C, finite_float,
)
from .dhw_schedule import Window, hour_in_windows, hours_until_next_window, windows_in_force
from .drift import utc_elapsed_seconds
from .entry_config import EntryConfig
from .inputs import InputHealth
from .rooms import RoomReading, measured_c, usable_c
from .thermal_model import ThermalParameters, ThermalState, channel_heating_steps
from .wood_fuel import wood_furnace_on
from .zone_groups import zone_temperatures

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
    tank the plan does not model holds heat that no plan can rank a stand on."""
    return bool(params.buffer_is_store and CONF_BUFFER_TANK_VOLUME in config
                and not params.combi_tank_active and not params.nzone_active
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
    #: each read zone beside its floor, °C (:func:`floor_rails`)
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
    #: the plan in force has the stand in it, which begins only where that is lower (``OptimizationResult.pump_stands``)
    pays: bool


@dataclass(frozen=True)
class TankStop:
    """Whether the tank stop holds the pump, and since when; ``exercising``: a long stand's run is on."""

    holds: bool = False
    since: datetime | None = None
    exercising: bool = False

    @property
    def begun(self) -> bool:
        """A stand is on, its exercise run included."""
        return self.holds or self.exercising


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
    the day's highest target, where the plan finds that the stand pays
    (``TankHouse.pays``): heat held back that saves no bought heat only comes
    out later, into a day as warm. It holds while every zone is over that target.
    :func:`_may_stand` ends it at once. Its other changes wait
    :data:`STOP_WAIT_S`. A stand of :data:`STAND_MAX_S` is broken for
    :data:`EXERCISE_S`. A clock set back leaves the age unknowable: no wait."""
    if not _may_stand(house):
        return TankStop(False, now) if was.begun else was
    age_s = math.inf if was.since is None else utc_elapsed_seconds(now, was.since)
    if age_s < 0.0:
        age_s = math.inf
    wanted = (was.begun or house.pays) and _rooms_warm(house, was.begun)
    if was.exercising:
        return was if wanted and age_s < EXERCISE_S else TankStop(wanted, now)
    if wanted and was.holds:
        return was if age_s < STAND_MAX_S else TankStop(False, now, exercising=True)
    return was if wanted == was.holds or age_s < STOP_WAIT_S else TankStop(wanted, now)


@dataclass(frozen=True)
class PlannedStop:
    """The tank stop as a plan meets it, for a house whose pump it may hold now (``circulation.planned_stop_of``)."""

    #: the stop that holds as the plan begins
    was: TankStop
    #: the zones a thermometer reads: ``room``, or ``upper`` and ``lower``
    zones: tuple[str, ...]
    #: the plan's store that a fire warms, ``wood`` or ``buffer``; None where none does
    fired: str | None
    #: the highest target a listed room asks for, °C (``rooms.highest_target_c``)
    asked_c: float
    ceiling_c: float

    @staticmethod
    def fired_store(params: ThermalParameters) -> str:
        """The plan's store a fire warms: a plan that models one tank has all its heat there."""
        return "wood" if params.two_tank_modelled else "buffer"

    def keeps(self, running: Any, still: Any, better: Callable[[Any, Any], Any]) -> bool:
        """Whether the plan with the stand, ``still``, ships over ``running``: a stand begins only where it is
        the lower by ``better``, whose ties go to its first. One that has begun stays in every later plan until
        the rooms end it: the hot water planned since counts on the heat it keeps."""
        return self.was.begun or better(running, still) is still

    def flow(self, h: Any, plan: Any) -> np.ndarray | None:
        """1 where the pump runs and 0 where :func:`tank_stop` holds it, per step of ``plan``'s
        own rooms over the horizon ``h``; None where it holds it nowhere."""
        day = max(1, round(24.0 / h.dt))
        goals = [max(self.asked_c, float(np.max(np.take(h.comfort_targets, range(i, i + day), mode="wrap")))) for i in range(h.n_steps)]
        track = {"room": plan.room_temp_trajectory, "upper": plan.upper_temp_trajectory, "lower": plan.lower_temp_trajectory,
                 "wood": plan.wood_temp_trajectory, "buffer": plan.buffer_temp_trajectory}
        fired = (track[self.fired] or [None] * h.n_steps) if self.fired else [-math.inf] * h.n_steps
        held, flow = self.was, np.ones(h.n_steps)
        for i, when in enumerate(h.timestamps):
            held = tank_stop(TankHouse(
                allowed=True, rails=[(track[zone][i], h.temp_min_bounds[i]) for zone in self.zones], top_c=h.temp_max_bounds[i],
                target_c=goals[i], outdoor_c=h.outdoor_temps[i], fired_c=fired[i], ceiling_c=self.ceiling_c,
                pays=True), held, when)  # the solve ranks the day with this stand against the day without
            flow[i] = 0.0 if held.holds else 1.0
        return None if flow.all() else flow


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
    space and hot-water schedules (:func:`space_pump_follows`): a space
    share on a step the plan runs no pump at commands no heat (D8-s1-01).
    """
    if not space_heating:
        return True, True  # no plan yet — the rails treat unknown as ON
    n = len(space_heating)
    idx = max(0, min(int(step_index), n - 1))
    nxt = min(idx + 1, n - 1)
    return bool(space_heating[idx]), bool(space_heating[nxt])

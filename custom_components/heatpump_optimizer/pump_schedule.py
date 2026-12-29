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
  follower of the plan, never something the optimizer reasons about.

Both decisions are pure functions; the coordinator actuates only on
transitions, and only for entities the user explicitly configured.
"""
from __future__ import annotations

from collections.abc import Collection, Iterable, Sequence
from datetime import date, datetime
from typing import Any

from .const import SPACE_PUMP_FLOOR_MARGIN_C
from .dhw_schedule import Window, hour_in_windows, hours_until_next_window, windows_in_force
from .rooms import RoomReading, usable_c
from .zone_groups import zone_temperatures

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

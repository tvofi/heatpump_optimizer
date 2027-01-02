"""Away / holiday mode with deadline-driven recovery.

A week away is the single largest saving a heating system can offer: a deep
setback plus hot water held only at its away minimum; the legionella cycle
keeps its usual interval.

What makes this more than an ``input_number`` is the **return time**. Knowing
when the house must be comfortable again lets the optimizer buy the recovery
heat in the cheapest hours beforehand instead of panic-heating on arrival at
whatever the spot price happens to be. That is exactly the machinery the DHW
planner already has for guaranteed slots, applied to the building.

Away state can come from a ``person``/``device_tracker``, a calendar entry, or
a plain ``input_boolean``, and the return time from a ``datetime`` helper or
the end of the calendar event.

**A wrong return time is a comfort failure the user will notice**, so recovery
is deliberately early: the plan holds the configured band from a margin before
the stated return, and picks the cheapest hours before that to get there. A
return past the end of the plan is served by a ramp that starts a full
estimated recovery plus the margin ahead, the estimate itself rounded up.
"""
from __future__ import annotations

from collections.abc import Awaitable, Callable, Coroutine, Mapping
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, Any, Protocol

import numpy as np
from homeassistant.core import callback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.util import dt as dt_util

from .accuracy import utc_elapsed_seconds
from .dhw_charges import run_levels
from .drift import stored_instant, utc_shift, utc_step_starts
from .entry_config import EntryConfig
from .inputs import parse_bool
from .payload import AwayView
from .store import QuarantiningStore, load_mapping, save_held
from .thermal_model import charge_below_kw, power_for_heat_kw
from .zone_solver import ZoneComfort, own_figures, widened_floor, with_house_band, zone_configs

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry
    from .optimizer import OptimizationConfig

from . import wishes
from .const import (
    MODE_AUTO,
    MODE_BOOST,
    MODE_COMFORT,
    CONF_AWAY_ENABLED,
    CONF_AWAY_PRESENCE_ENTITY,
    CONF_AWAY_RETURN_ENTITY,
    DEFAULT_AWAY_DHW_MIN_TEMP,
    DEFAULT_AWAY_ENABLED,
    DEFAULT_AWAY_TEMPERATURE,
    DOMAIN,
)

AWAY_STORE_VERSION = 1
OMIT = object()

# Extra margin on top of the estimated recovery time. Arriving to a house that
# is half a degree warm costs a little; arriving to a cold one is the failure
# the whole feature is judged on.
RECOVERY_MARGIN_HOURS = 1.0
# Recovery is never planned to take longer than this, regardless of what the
# thermal model says; beyond it the estimate is dominated by model error.
MAX_RECOVERY_HOURS = 24.0


@dataclass
class AwayConfig:
    """Configuration of away behaviour."""

    #: Entity whose state indicates absence (``person``, ``device_tracker``,
    #: ``calendar`` or a class-less occupancy ``binary_sensor``).
    presence_entity: str | None = None
    #: Setback targets while away.
    away_temperature: float = 16.0
    away_dhw_min_temperature: float = 20.0


@dataclass
class AwayState:
    """Resolved away state for this update cycle."""

    active: bool = False
    source: str = "none"
    return_time: datetime | None = None
    hours_until_return: float | None = None
    #: True once the plan should be buying recovery heat rather than coasting.
    recovery_active: bool = False
    #: True once the tank's own reheat must start (:func:`with_tank_recovery`).
    dhw_recovery_active: bool = False
    recovery_hours: float | None = None
    target_temperature: float | None = None
    #: The away target itself; recovery overwrites ``target_temperature``.
    setback_temperature: float | None = None
    dhw_min_temperature: float | None = None
    #: The return time set with no switch pressed: the next press ends then, and a presence entity's absence reads it.
    next_return_iso: str | None = None
    migrated_helpers: bool = False

    def as_dict(self, wish: wishes.Wish | None = None) -> AwayView:
        return {
            "away_active": self.active,
            "away_source": self.source,
            "away_return_time": (
                self.return_time.isoformat() if self.return_time else None
            ),
            "away_hours_until_return": (
                round(self.hours_until_return, 2)
                if self.hours_until_return is not None
                else None
            ),
            "away_recovery_active": self.recovery_active,
            "away_recovery_hours": (
                round(self.recovery_hours, 2)
                if self.recovery_hours is not None
                else None
            ),
            "away_target_temperature": self.target_temperature,
            "away_dhw_min_temperature": self.dhw_min_temperature,
            "away_override_active": wish is not None,
            "away_override_return_time": self.return_iso(wish),
        }

    def return_iso(self, wish: wishes.Wish | None) -> str | None:
        """The return time shown: the switch's own while it is on."""
        if wish is None:
            return self.next_return_iso
        return wish.until.isoformat() if wish.until else None


class _SetbackConfig(Protocol):
    horizon_hours: float
    target_temp: float
    min_temp: float
    comfort_temp_day: float
    comfort_temp_night: float
    comfort_temp_day_weekend: float | None
    comfort_temp_night_weekend: float | None
    holiday_comfort_day: float | None
    holiday_comfort_night: float | None


class _SetbackThermal(Protocol):
    dhw_min_temp: float
    dhw_idle_min_temp: float


class _AwayCoord(Protocol):
    hass: Any
    entry: Any


#: The coordinator's entity reader, passed in (#1739): the one
#: coordinator-owned capability the one-off helper migration needs.
EntityReader = Callable[[str | None], tuple[str | None, dict[str, Any]]]

#: Hours full power takes to reach the given target, awaited: the coordinator
#: runs :func:`estimate_recovery_hours` in its process worker (P10,
#: D14-s1-01), since a cold house simulates up to ``MAX_RECOVERY_HOURS`` of
#: model steps and the resolve sits inline in the update cycle.
RecoveryEstimate = Callable[[float], Awaitable[float]]


# Binary sensor device classes whose ON means "somebody is home" — the inverse
# of a toggle. Motion is deliberately absent: a momentary motion sensor going
# quiet is far too weak a signal to deep-setback a house on.
_PRESENCE_DEVICE_CLASSES = ("presence", "occupancy")


def interpret_presence(
    raw: str | None,
    entity_id: str | None,
    attributes: dict[str, Any] | None = None,
) -> bool | None:
    """Map an entity state to "is the house empty?".

    The polarity depends on the domain, which is the whole reason this is not a
    one-liner at the call site: ``person.someone`` is ``not_home`` when away,
    an ``input_boolean.holiday_mode`` is ``on`` when away, and a
    ``binary_sensor`` with a presence device class is ``on`` when somebody is
    *home*. Getting any of these backwards deep-setbacks an occupied house.
    """
    if raw is None:
        return None
    value = str(raw).strip().lower()
    if value in ("unknown", "unavailable", ""):
        return None

    domain = (entity_id or "").split(".")[0]

    if domain in ("person", "device_tracker"):
        if value in ("not_home", "away"):
            return True
        if value == "home":
            return False
        # A named zone ("work", "school") is still not home.
        return True

    if domain == "calendar":
        # A calendar event named "holiday" being *on* means away.
        return value == "on"

    if domain == "binary_sensor":
        device_class = str((attributes or {}).get("device_class", "")).lower()
        if device_class in _PRESENCE_DEVICE_CLASSES:
            # Presence semantics: on = detected = home.
            parsed = parse_bool(value, strict=True)
            return None if parsed is None else not parsed

    # A textual sensor may speak the person vocabulary instead.
    if value in ("not_home", "away"):
        return True
    if value == "home":
        return False
    # An input_boolean called "away mode" is on when away.
    return parse_bool(value, strict=True)


def _away_of(entity_id: str, state: Any) -> bool:
    """Whether ``state`` reads as away, as :func:`resolve` would read it (None: home)."""
    attrs = dict(getattr(state, "attributes", None) or {})
    return interpret_presence(getattr(state, "state", None), entity_id, attrs) is True


def watch_away_inputs(
    hass: Any, entry: HeatPumpOptimizerConfigEntry, config: EntryConfig, refresh: Callable[[], Coroutine[Any, Any, None]]
) -> None:
    """Replan as soon as the presence entity or the holiday calendar changes what it means.

    Without it either reached the plan only at the next scheduled update, one
    ``optimization_interval`` later. A change that leaves its reading where it
    was (a zone renamed, an attribute rewritten) asks for nothing. ``refresh``
    is the coordinator's debounced ``async_request_refresh``, the one the away
    switch calls. An unconfigured slot registers nothing; the entry's unload
    drops each listener.
    """
    on_unload = getattr(entry, "async_on_unload", None)
    if on_unload is None:
        return
    reads: dict[str | None, Callable[[str, Any], object]] = {
        config.away_presence_entity: _away_of,
        config.holiday_calendar_entity: lambda _eid, st: _holiday_days(st, dt_util.now()),
    }
    for entity_id, read in reads.items():
        if entity_id:
            on_unload(_watch(hass, entry, entity_id, read, refresh))


def _watch(
    hass: Any, entry: HeatPumpOptimizerConfigEntry, entity_id: str, read: Callable[[str, Any], object],
    refresh: Callable[[], Coroutine[Any, Any, None]],
) -> Callable[[], None]:
    @callback
    def _changed(event: Any) -> None:
        data = getattr(event, "data", {})
        if read(entity_id, data.get("old_state")) != read(entity_id, data.get("new_state")):
            # A background task: Home Assistant's start-up never waits on the solve it runs.
            entry.async_create_background_task(hass, refresh(), name="heatpump_optimizer_away_refresh")

    return async_track_state_change_event(hass, [entity_id], _changed)


def estimate_recovery_hours(
    model: Any,
    thermal_state: Any,
    target_temp: float,
    outdoor_temp: float,
    step_hours: float = 0.25,
) -> float:
    """How long full power takes to bring the house back up, in hours.

    Simulated through the real thermal model rather than a lumped formula.
    The heat has to pass through the slab — all of it in single-zone mode,
    most of it in two-zone — and the slab must overshoot the room to push
    heat into it at all. A lump over the room mass alone ignored both, and
    under-estimated recovery by more than half: measured with the default
    single-zone house, the lump said 4.4 h where the real ramp needs 10.3 h,
    leaving the house about 3 °C cold at the stated return.

    An underpowered pump never reaches the target and simply runs into the
    ``MAX_RECOVERY_HOURS`` cap, which preserves the old behaviour of starting
    as early as allowed and letting the comfort penalty do the rest.
    """
    if target_temp - float(thermal_state.room_temperature) <= 0.05:
        return 0.0
    sim = replace(thermal_state)
    max_power = float(model.params.max_electrical_power)
    steps = max(1, int(round(MAX_RECOVERY_HOURS / max(step_hours, 1e-3))))
    for i in range(steps):
        if sim.room_temperature >= target_temp:
            return i * step_hours
        sim = model.simulate_step(
            sim, max_power, outdoor_temp, dt_hours=step_hours
        )
    return MAX_RECOVERY_HOURS


def tank_recovery_hours(model: Any, thermal_state: Any) -> float:
    """How long the plan's hot-water run power takes to bring the tank back to its configured minimum, in hours.

    The rooms' estimate says nothing of it: a warm house needs no recovery,
    and its tank may still stand at the away minimum.
    """
    p = model.params
    if not p.dhw_enabled:
        return 0.0
    store = p.dhw_store
    floor = store.store_temp_for_tap(p.dhw_min_temp)
    heat = store.capacity_kwh_per_c * (floor - float(thermal_state.dhw_temperature))
    if not heat > 0.0:
        return 0.0
    heat += charge_below_kw(p, heat)  # a combi store's heating part takes its share of the same charge
    cop = max(float(model.compute_cop_dhw(thermal_state.outdoor_temperature, floor)), 1.0)
    run_kw = run_levels(p.max_electrical_power, p.min_electrical_power, False, None, None)[0]
    return min(MAX_RECOVERY_HOURS, power_for_heat_kw(p, cop, heat) / run_kw)


def with_tank_recovery(state: AwayState, model: Any, thermal_state: Any, held: AwayState) -> AwayState:
    """``state`` with the hot water's own recovery started its reheat and the margin before the return.

    Once started it lasts while the stated return is ``held``'s, the last
    resolve's: a tank that warms faster than estimated is not stopped half way.
    """
    left = state.hours_until_return
    return replace(state, dhw_recovery_active=left is not None and (
        (held.dhw_recovery_active and held.return_time == state.return_time)
        or left <= tank_recovery_hours(model, thermal_state) + RECOVERY_MARGIN_HOURS))


def mode_in_force(mode: str, state: AwayState) -> str:
    """The mode a cycle runs: an empty house in Comfort or Boost is planned as Auto plans it."""
    return MODE_AUTO if state.active and mode in (MODE_COMFORT, MODE_BOOST) else mode


def migrate_helper_override(
    presence_entity: str | None,
    presence_raw: str | None,
    presence_attributes: dict[str, Any] | None,
    return_raw: str | None,
) -> dict[str, Any]:
    """One-shot copy of the old helper pair into the service store."""
    drop_presence = bool(
        presence_entity and str(presence_entity).startswith("input_boolean.")
    )
    active = False
    if drop_presence:
        active = interpret_presence(
            presence_raw, presence_entity, presence_attributes
        ) is True
    parsed = parse_return_time(return_raw)
    return {
        "active": active,
        "return_time": parsed.isoformat() if parsed else None,
        "drop_presence": drop_presence,
    }


def empty_override() -> dict[str, Any]:
    return {"active": False, "return_time": None, "migrated_helpers": False}


def config_from_mapping(config: Mapping[str, Any]) -> AwayConfig:
    parsed = EntryConfig.from_mapping(config)
    return AwayConfig(
        presence_entity=config.get(CONF_AWAY_PRESENCE_ENTITY),
        away_temperature=parsed.away_temperature,
        away_dhw_min_temperature=parsed.away_dhw_min_temperature,
    )


#: Every comfort number a solve reads. The weekend and holiday pairs replace
#: the day/night pair per step (``OptimizationConfig._comfort_pair``), so a
#: setback that left them configured would be undone on those dates; None
#: (unconfigured) is not a band and stays out.
_OPT_FIELDS = (
    "target_temp", "min_temp", "comfort_temp_day", "comfort_temp_night",
    "comfort_temp_day_weekend", "comfort_temp_night_weekend",
    "holiday_comfort_day", "holiday_comfort_night",
)
_DHW_FIELDS = ("dhw_min_temp", "dhw_idle_min_temp")


def _planned_end(opt_config: _SetbackConfig, state: AwayState) -> datetime | None:
    """When the setback ends inside the plan: ``RECOVERY_MARGIN_HOURS`` before
    the return, or None where the plan does not reach it or it has passed."""
    if state.return_time is None or state.hours_until_return is None:
        return None
    hours = state.hours_until_return - RECOVERY_MARGIN_HOURS
    if not 0.0 < hours <= opt_config.horizon_hours:
        return None
    return utc_shift(state.return_time, timedelta(hours=-RECOVERY_MARGIN_HOURS))


def _setback_target(opt_config: _SetbackConfig, state: AwayState | None) -> float | None:
    """The comfort target the setback holds now, or None while none is in
    force. Recovery ends it at once only where the plan cannot see the return."""
    if state is None or not state.active:
        return None
    if state.recovery_active and _planned_end(opt_config, state) is None:
        return None
    return state.setback_temperature or state.target_temperature or DEFAULT_AWAY_TEMPERATURE


def setback_floor_c(opt_config: _SetbackConfig, state: AwayState | None) -> float | None:
    """The floor ``solve_bands`` holds now for the setback, °C, before any
    widening; None when no setback is in force."""
    target = _setback_target(opt_config, state)
    return None if target is None else min(opt_config.min_temp, target)


def floor_drop_c(opt_config: _SetbackConfig, state: AwayState | None) -> float | None:
    """How far the setback lowers the configured floor, °C; None when no
    setback is in force."""
    floor = setback_floor_c(opt_config, state)
    return None if floor is None else opt_config.min_temp - floor


def _setback_fields(opt_config: _SetbackConfig, state: AwayState | None) -> dict[str, float]:
    """``solve_bands``' comfort fields before any widening: the configured ones, set back while away."""
    config = {
        n: v for n in _OPT_FIELDS if (v := getattr(opt_config, n)) is not None
    }
    if (target := _setback_target(opt_config, state)) is None:
        return config
    return {
        **dict.fromkeys(config, target),
        "target_temp": min(config["target_temp"], target),
        "min_temp": min(config["min_temp"], target),
    }


def delivered_floors_c(
    opt_config: OptimizationConfig, state: AwayState | None, when: datetime,
    holidays: frozenset[date], outdoor_c: float | None,
    mold_series: Callable[[np.ndarray], np.ndarray | None],
) -> tuple[float, ...]:
    """``delivered_floor_c`` for each zone group, on its own figures; the house's one without groups."""
    if not opt_config.zones:
        return (delivered_floor_c(opt_config, state, when, holidays, outdoor_c, mold_series),)
    return tuple(delivered_floor_c(own, state, when, holidays, outdoor_c, mold_series) for own in zone_configs(opt_config))


def delivered_floor_c(
    opt_config: OptimizationConfig, state: AwayState | None, when: datetime,
    holidays: frozenset[date], outdoor_c: float | None,
    mold_series: Callable[[np.ndarray], np.ndarray | None],
) -> float:
    """The comfort floor the space pump's and the power guard's rails hold at
    ``when``, °C. It is the configured minimum, lowered only by a setback the
    solve delivers: away's (``solve_bands``), or a holiday date's saved target
    (``OptimizationConfig.holiday_setback``). It never reads below the mold
    guard's floor at ``outdoor_c`` (``mold_series``; None: no guard). An
    unknown outdoor reading lowers nothing. Economy's and an open window's
    widening stay inside the solve."""
    if outdoor_c is None:
        return opt_config.min_temp
    bands = _setback_fields(opt_config, state)
    config = replace(opt_config, holiday_dates=holidays, holiday_comfort_day=bands.get("holiday_comfort_day"),
                     holiday_comfort_night=bands.get("holiday_comfort_night"))
    floor = bands["min_temp"]
    if (setback := config.holiday_setback(when.hour + when.minute / 60.0, when)) is not None:
        floor = min(floor, setback)
    if (mold := mold_series(np.array([float(outdoor_c)]))) is not None:
        floor = max(floor, float(mold[0]))
    return min(floor, opt_config.min_temp)


def _widened(config: dict[str, float], widen_by: tuple[float, ...]) -> dict[str, float]:
    """``config`` with its floor lowered by each of ``widen_by`` (``solve_bands``)."""
    if not widen_by:
        return config
    floor = config["min_temp"]
    return {**config, "unwidened_min_temp": floor, "min_temp": widened_floor(floor, widen_by)}


def _solve_fields(
    opt_config: OptimizationConfig, zones: tuple[ZoneComfort, ...], state: AwayState | None, widen_by: tuple[float, ...],
) -> dict[str, Any]:
    """``solve_bands``' comfort fields under ``state``: the house's, and with zone
    groups ``zone_bands``, per group the fields its own figures decide under the
    same rules (``zone_solver.own_figures``)."""
    config: dict[str, Any] = _widened(_setback_fields(opt_config, state), widen_by)
    if zones:
        target = _setback_target(opt_config, state)
        config["zone_bands"] = tuple(own_figures(opt_config, zone, target, widen_by) for zone in zones)
    return config


def _planned_fields(
    opt_config: OptimizationConfig,
    state: AwayState | None,
    widen_by: tuple[float, ...],
    zones: tuple[ZoneComfort, ...] | None = None,
) -> dict[str, Any]:
    """:func:`solve_bands`'s config fields over the whole plan: a return it reaches ends the setback inside it."""
    if zones is None:
        zones = tuple(with_house_band(opt_config, zone) for zone in getattr(opt_config, "zones", ()))
    fields: dict[str, Any] = _solve_fields(opt_config, zones, state, widen_by)
    if _setback_target(opt_config, state) is None:
        return fields
    assert state is not None
    fields["asked"] = {}  # nobody is home to be warm: what was asked waits
    if (until := _planned_end(opt_config, state)) is None:
        return fields
    return {**_solve_fields(opt_config, zones, None, widen_by), "away_until": until, "away_band": fields}


def delivered_band(
    opt_config: OptimizationConfig, state: AwayState | None, now: datetime, holidays: frozenset[date],
) -> tuple[float, float]:
    """The band's top and the highest comfort target of the 24 h from ``now``, °C, as the solve
    holds them: set back while away, the configured ones from the planned end of it."""
    config = replace(opt_config, holiday_dates=holidays, **_planned_fields(opt_config, state, ()))
    return config.max_temp, max(
        own.in_force_at(when).get_comfort_temp(when.hour + when.minute / 60.0, when)
        for own in (config, *(zone_configs(config) if config.asked else ()))
        for when in utc_step_starts(now, 96, timedelta(minutes=15)))


def solve_bands(
    opt_config: OptimizationConfig,
    thermal_params: _SetbackThermal,
    state: AwayState | None = None,
    widen_by: tuple[float, ...] = (),
) -> tuple[dict[str, Any], dict[str, float | None]]:
    """The comfort fields one solve plans with, as values (#1736).

    The configured ones, set back while away. A return the plan reaches ends
    the setback inside it. The fields are then the configured ones, with the
    set-back ones as ``away_band`` for the steps before ``away_until``. The
    solve buys the recovery heat in the cheapest hours before the return.
    A return it does not reach leaves one band for the whole plan, the
    configured one once recovery is active. Hot water has one band per plan
    and gets its configured minimum back when recovery starts, or the tank's own reheat.
    A set-back solve also plans no hot-water draws, learned target or margin.
    Each of ``widen_by`` -- economy, an open window -- then lowers the
    floor, never below ``ECONOMY_ABSOLUTE_FLOOR`` and never raising one
    already under it (#4430). The pre-widening floor rides along as
    ``unwidened_min_temp`` so ``get_temp_bounds`` stops widened night
    floors at the absolute one. With zone groups both the fields and
    ``away_band`` carry the groups' own. Returned as the configuration's fields and
    the thermal parameters'; nothing is written into the objects they were
    read from, so nothing is unwound after the solve and a write landing
    while it runs survives (#1517).
    """
    zones = tuple(with_house_band(opt_config, zone) for zone in getattr(opt_config, "zones", ()))
    config = _planned_fields(opt_config, state, widen_by, zones)
    floors = dict(zip(_DHW_FIELDS, (thermal_params.dhw_min_temp, thermal_params.dhw_idle_min_temp)))
    dhw: dict[str, float | None] = {**floors}
    if state is None or not state.active:
        return config, dhw
    if not (state.recovery_active or state.dhw_recovery_active):
        floor = state.dhw_min_temperature or DEFAULT_AWAY_DHW_MIN_TEMP
        dhw = {**{n: min(v, floor) for n, v in floors.items()},
               "dhw_daily_consumption": 0.0, "dhw_window_ready_energy": None, "dhw_ready_margin_c": 0.0}
    if zones:
        config["zones"] = zones  # their bands at home, which the set-back figures no longer give (``zone_away_drops``)
    return config, dhw


def _away_store(coord: _AwayCoord) -> QuarantiningStore[dict[str, Any]]:
    return QuarantiningStore(
        coord.hass,
        AWAY_STORE_VERSION,
        f"{DOMAIN}_{coord.entry.entry_id}_away",
        lead=None,  # a user-set return time: no system bound governs it
    )


def _override_payload(state: AwayState) -> dict[str, Any]:
    return {
        "active": False,  # the switch is a wish since v12.1; an older release reads it here
        "return_time": state.next_return_iso,
        "wish": True,  # an older release's write loses it: its word on the switch is then the newer
        "migrated_helpers": bool(state.migrated_helpers),
    }


def apply_override_payload(coord: Any, state: AwayState, payload: dict[str, Any]) -> AwayState:
    """The stored switch onto the book; ``state`` with the time set ahead in it, itself not written."""
    parsed = parse_return_time(payload.get("return_time"))
    on = payload.get("active") is True  # pressed under a release that kept the switch here
    if on:
        wishes.book_of(coord).put(wishes.Wish(wishes.AWAY, wishes.HOUSE, None, parsed))
    return replace(state, next_return_iso=parsed.isoformat() if parsed and not on else None,
                   migrated_helpers=bool(payload.get("migrated_helpers")))


def wish_of(coord: Any) -> wishes.Wish | None:
    """The away switch of ``coord``, while it is on."""
    return wishes.book_of(coord).get(wishes.AWAY, wishes.HOUSE)


def press(coord: Any, state: AwayState, active: bool | None, return_time: Any, now: datetime,
          finish: Callable[[str, str, datetime], object]) -> AwayState:
    """One call of ``set_away`` onto the book; what ``state`` keeps of it is the time set ahead of a press."""
    held = wish_of(coord)
    on = active if active is not None else held is not None
    until = None if active is False else parse_return_time(state.return_iso(held) if return_time is OMIT else return_time)
    wish = wishes.Wish(wishes.AWAY, wishes.HOUSE, None, until)
    if on and not wish.ended(now):
        wishes.book_of(coord).put(wish)
    else:
        finish(wishes.AWAY, wishes.HOUSE, now)
    return replace(state, next_return_iso=None if on or until is None else until.isoformat())


def published_under(state: AwayState, wish: wishes.Wish | None, view: Mapping[str, Any]) -> bool:
    """Whether ``view``, a published payload, was built under ``state``'s override."""
    return (bool(view.get("away_override_active")) == (wish is not None)
            and parse_return_time(view.get("away_override_return_time")) == parse_return_time(state.return_iso(wish)))


async def persist_override(coord: _AwayCoord, state: AwayState) -> None:
    """Save ``state`` -- the coordinator's away state, passed in (#1739)."""
    await save_held(
        coord, "away override", lambda: _away_store(coord).async_save(_override_payload(state)),
    )


async def restore_override(
    coord: _AwayCoord,
    adopt: Callable[[dict[str, Any]], AwayState],
    config: Mapping[str, Any],
    read_entity: EntityReader,
) -> bool:
    """Load the stored override and hand it to ``adopt``, which publishes it (#1739); whether this store is to be
    written once the record is saved.

    ``config`` and ``read_entity`` serve the one-off helper migration, which
    reads the configured presence and return entities exactly once.
    """
    raw = await load_mapping(_away_store(coord), "away override")
    payload = empty_override()
    # The flag only gates the one-off migration and is no part of the override:
    # an unreadable one re-runs the migration, which then keeps the stored
    # override rather than overwrite it from the helpers.
    unreadable = raw is not None and not isinstance(raw.get("migrated_helpers", False), bool)
    if raw is not None:
        payload["active"] = raw.get("active") is True
        parsed = parse_return_time(raw.get("return_time"))
        payload["return_time"] = parsed.isoformat() if parsed else None
        payload["migrated_helpers"] = bool(raw.get("migrated_helpers"))
    migrated = payload["migrated_helpers"]
    if not migrated:
        stored = {k: payload[k] for k in ("active", "return_time")}
        payload = await _migrate_helpers(coord, config, read_entity, payload)
        if unreadable:
            payload.update(stored)
    adopt(payload)
    return not migrated or (raw or {}).get("wish") is not True


async def _migrate_helpers(
    coord: _AwayCoord,
    config: Mapping[str, Any],
    read_entity: EntityReader,
    payload: dict[str, Any],
) -> dict[str, Any]:
    cfg = EntryConfig.from_mapping(config)
    presence = cfg.away_presence_entity
    presence_raw, presence_attrs = read_entity(presence)
    return_raw, _ = read_entity(cfg.away_return_entity)
    mig = migrate_helper_override(
        presence, presence_raw, presence_attrs, return_raw
    )
    payload["active"] = mig["active"]
    payload["return_time"] = mig["return_time"]
    payload["migrated_helpers"] = True
    options = dict(getattr(coord.entry, "options", {}) or {})
    changed = False
    if CONF_AWAY_ENABLED in options or CONF_AWAY_RETURN_ENTITY in options:
        options.pop(CONF_AWAY_ENABLED, DEFAULT_AWAY_ENABLED)
        options.pop(CONF_AWAY_RETURN_ENTITY, None)
        changed = True
    if mig["drop_presence"] and CONF_AWAY_PRESENCE_ENTITY in options:
        options.pop(CONF_AWAY_PRESENCE_ENTITY, None)
        changed = True
    if changed:
        updater = getattr(coord.hass.config_entries, "async_update_entry", None)
        if updater is not None:
            updater(coord.entry, options=options)
    return payload


def set_back(opt_config: OptimizationConfig, state: AwayState | None) -> bool:
    """Whether the plan is set back now: away, and not yet heating for the return."""
    return _setback_target(opt_config, state) is not None


def comfort_lookup(
    opt_config: OptimizationConfig,
    hass: Any,
    holiday_entity: str | None,
    now: datetime,
) -> Callable[[datetime], float]:
    """Comfort target in force at an instant, including holiday overrides."""
    opt = replace(opt_config, holiday_dates=holiday_dates(hass, holiday_entity, now))

    def _at(when: datetime) -> float:
        local = dt_util.as_local(when) if when.tzinfo is not None else when
        return opt.get_comfort_temp(local.hour + local.minute / 60.0, when=local)

    return _at


async def _apply_return(
    state: AwayState,
    return_time: datetime | None,
    now: datetime,
    comfort_temp: float,
    estimate_recovery: RecoveryEstimate,
    comfort_at: Callable[[datetime], float] | None = None,
) -> None:
    if return_time is None:
        return
    if return_time.tzinfo is None and now.tzinfo is not None:
        return_time = return_time.replace(tzinfo=now.tzinfo)
    state.return_time = return_time
    target = comfort_temp if comfort_at is None else comfort_at(return_time)
    hours_left = utc_elapsed_seconds(return_time, now) / 3600.0
    state.hours_until_return = hours_left
    recovery_hours = await estimate_recovery(target)
    state.recovery_hours = recovery_hours
    if hours_left <= recovery_hours + RECOVERY_MARGIN_HOURS:
        state.recovery_active = True
        state.target_temperature = target


async def resolve(
    config: AwayConfig,
    *,
    now: datetime,
    presence_raw: str | None,
    presence_attributes: dict[str, Any] | None,
    return_raw: str | None,
    comfort_temp: float,
    estimate_recovery: RecoveryEstimate,
    override_active: bool = False,
    override_return_time: datetime | None = None,
    comfort_at: Callable[[datetime], float] | None = None,
) -> AwayState:
    """Work out whether we are away, and whether recovery should start."""
    state = AwayState()
    if override_active:
        state.active = True
        state.source = "service"
        state.target_temperature = state.setback_temperature = config.away_temperature
        state.dhw_min_temperature = config.away_dhw_min_temperature
        await _apply_return(
            state, override_return_time, now, comfort_temp, estimate_recovery, comfort_at
        )
        return state

    away = interpret_presence(
        presence_raw, config.presence_entity, presence_attributes
    )
    if not away:
        return state

    state.active = True
    state.source = config.presence_entity or "manual"
    state.target_temperature = state.setback_temperature = config.away_temperature
    state.dhw_min_temperature = config.away_dhw_min_temperature

    return_time = parse_return_time(return_raw)
    if return_time is None and presence_attributes:
        # A calendar event carries its own end time, which is a better return
        # estimate than anything the user would type twice.
        for key in ("end_time", "end", "next_event_end"):
            candidate = presence_attributes.get(key)
            if candidate:
                return_time = parse_return_time(str(candidate))
                if return_time is not None:
                    break
    if return_time is None:
        return_time = override_return_time
    await _apply_return(
        state, return_time, now, comfort_temp, estimate_recovery, comfort_at
    )
    return state


def _holiday_span(attrs: Mapping[str, Any], now: datetime) -> tuple[date, date]:
    start = parse_return_time(
        str(attrs.get("start_time") or attrs.get("start") or "")
    )
    end = parse_return_time(str(attrs.get("end_time") or attrs.get("end") or ""))
    if start is None:
        start = now
    if end is None:
        end = now
    first = start.date()
    last = end.date()
    if end.time() == datetime.min.time() and end > start:
        last = last - timedelta(days=1)
    if last < first:
        last = first
    return first, last


def holiday_dates(
    hass: Any, entity_id: str | None, now: datetime
) -> frozenset[date]:
    """Dates a dedicated holiday calendar covers. Empty when it is off."""
    if not entity_id or hass is None:
        return frozenset()
    states = getattr(hass, "states", None)
    if states is None:
        return frozenset()
    return _holiday_days(states.get(entity_id), now)


def _holiday_days(state: Any, now: datetime) -> frozenset[date]:
    """The dates one calendar state covers: none unless it is on (None: off)."""
    if str(getattr(state, "state", "")).strip().lower() != "on":
        return frozenset()
    first, last = _holiday_span(getattr(state, "attributes", None) or {}, now)
    days: set[date] = set()
    cursor = first
    while cursor <= last:
        days.add(cursor)
        cursor += timedelta(days=1)
        if len(days) > 31:
            break
    return frozenset(days)


def clears_return_time(raw: Any) -> bool:
    """Whether ``raw`` is the absent return time: empty, or an unknown state."""
    return not raw or str(raw).strip().lower() in ("unknown", "unavailable", "")


def parse_return_time(raw: str | None) -> datetime | None:
    """The return instant ``raw`` names; ``None`` when it clears it or does not parse.

    The one parser of a return time (ADR-008): the restore, the helper
    entities, the coordinator, the datetime entity and the ``set_away``
    service, which refuses a value that neither clears nor parses
    (D10-s1-01) rather than storing it as the absent time.
    """
    if clears_return_time(raw):
        return None
    value = str(raw).strip()
    # A typed time has no offset (the card's datetime-local, a time typed
    # into the service form): it is the user's wall clock, so it loads in
    # their zone.
    return stored_instant(value, dt_util.DEFAULT_TIME_ZONE)

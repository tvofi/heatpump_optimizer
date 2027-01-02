"""How the house is, in one line (ADR-R13-011): the one place that decides it. Prototype, not production code.

The line is one state of a short list, worst first. Its sentence is that state's text in the translations, so the
card, a phone and a voice assistant say the same words, each in its reader's language. Every fact comes from the
module that owns it; nothing is judged here a second time. Free of Home Assistant imports.
"""
from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta
from typing import Any, Final, NamedTuple

from custom_components.heatpump_optimizer.const import (
    CONF_INDOOR_TEMP_ENTITY, CONF_LOWER_FLOOR_TEMP_ENTITY, CONF_PV_PRODUCTION_ENTITY, CONF_ROOM_TEMPERATURE_ENTITIES, CONF_ZONE_GROUPS, MODE_OFF, SOLVING_MODES,
)
from custom_components.heatpump_optimizer.plan_rows import horizon_of
from custom_components.heatpump_optimizer.plan_step import PLAN_STEP
from custom_components.heatpump_optimizer.thermal_model import is_sunlit_interval, probe_install

#: How often the line is read again beside the updates: a cycle that hangs sends none.
REREAD: Final = timedelta(minutes=10)

#: The line's states, worst first.
STATES: Final = ("too_cold", "act_now", "off", "starting", "no_plan", "cannot_see", "look",
                 "room_not_measured", "unwatched", "away", "learning", "well")
#: The states that ask something of the owner. In every other one nothing is wrong.
ASKS: Final = frozenset({"too_cold", "act_now", "no_plan", "cannot_see", "look"})
#: What a standing notice makes of the line, by the longest key its text's key starts with; None: a question or an offer
#: about the settings, which is counted and changes nothing. In production this is a column of ``messages.MESSAGES``.
SAYS: Final[Mapping[str, str | None]] = {
    "house_cold": "too_cold",
    "pump_fault_hold": "act_now", "pump_mode_cooling": "act_now", "dhw_disinfection_switch_lost": "act_now",
    "no_plan_after_start": "no_plan",
    "price_feed_stale": "cannot_see", "price_unit_unrecognised": "cannot_see", "floor_return_silent": "cannot_see",
    "pump_mode_unreadable": "cannot_see", "space_setpoint_unreadable": "cannot_see",
    "cold_unwatched": None, "grid_fee_": None, "valve_target_above_comfort": None, "comfort_band_contradiction": None,
    "quiet_silent_not_enforced": None, "setup_check_": None, "emitter_kind_unknown": None, "combi_store_layered": None,
    "scenario_external_offer": None,
    "dhw_legionella_unverified": None, "dhw_legionella_above_setpoint": None,     # both stand for good in a healthy house
}


def says(key: str) -> str | None:
    """What a notice makes of the line: ``look`` where the table names nothing else."""
    found = max((k for k in SAYS if key.startswith(k)), key=len, default=None)
    return "look" if found is None else SAYS[found]


class Facts(NamedTuple):
    """What the line is read from, each from its owner."""

    solving: bool = True               #: the mode makes plans (``const.SOLVING_MODES``)
    off: bool = False                  #: the optimizer is off
    heard: bool = True                 #: the last update succeeded and is not past the plan's own age limit
    planned: bool = True               #: a plan speaks for now (``entity.has_plan``)
    tried: bool = True                 #: a plan has been solved since the start
    measured: bool | None = True       #: the house's thermometers read; None: none is chosen
    silent: tuple[str, ...] = ()       #: input slots that give no usable reading now
    notices: Mapping[str, bool] = {}   #: what stands, or stood before a restart and is not judged again yet, by the key of its text: does the owner ignore it
    away: bool = False
    unwatched: bool = False            #: the cold alarm can never judge this house (``notifier.cold_gap``)
    room_read: bool = True             #: a thermometer gave the plan its rooms' start
    learned: bool = True               #: the house's heat loss is measured, or no meter is there to measure it by (``probe_install``)


class Line(NamedTuple):
    """The state, and what stands behind it: notice ids or input slots."""

    state: str
    because: tuple[str, ...] = ()


def line(f: Facts) -> Line:
    """The first state that holds. Ignoring a notice silences it, but for the cold house: that is measured now."""
    by: dict[str | None, tuple[str, ...]] = {}
    for key, ignored in f.notices.items():
        word = says(key)
        if not ignored or word == "too_cold":
            by[word] = (*by.get(word, ()), key)
    waited = any(says(key) == "no_plan" for key in f.notices)     # ignored or not, the time for a first plan is over
    none = f.solving and not f.planned
    first = none and not f.tried and not waited     # the first plan since the start is still being made
    unread = (*f.silent, *by.get("cannot_see", ()))
    asked = (
        ("too_cold", "too_cold" in by, by.get("too_cold", ())),
        ("act_now", "act_now" in by, by.get("act_now", ())),
        ("off", f.off, ()),
        ("cannot_see", not f.heard, ()),
        ("starting", first and not by.keys() & {"cannot_see", "look"}, ()),     # what stood before a restart is said at once
        ("no_plan", none and not first, by.get("no_plan", ())),
        ("cannot_see", bool(unread) or f.measured is False, unread),
        ("look", "look" in by, by.get("look", ())),
        ("room_not_measured", f.measured is None, ()),
        ("unwatched", f.unwatched, ()),
        ("away", f.away, ()),
        ("learning", not f.learned, ()),
    )
    return next((Line(state, why) for state, holds, why in asked if holds), Line("well"))


def _rooms(config: Any, room_c: float | None, silent_rooms: tuple[str, ...], gap: str | None) -> tuple[bool | None, set[str]]:
    """Whether a room is read, None where no sensor is chosen, and which are silent; rooms the alarm cannot use are not."""
    if not (any(config.get(key) for key in (CONF_INDOOR_TEMP_ENTITY, CONF_ROOM_TEMPERATURE_ENTITIES, CONF_LOWER_FLOOR_TEMP_ENTITY))
            or any(zone.get("sensor_entity") for zone in config.get(CONF_ZONE_GROUPS) or ())):
        return None, set()
    dark = room_c is None and gap != "cold_unwatched"
    return not dark, (set(silent_rooms) or {CONF_INDOOR_TEMP_ENTITY}) if dark else set()


def resting(data: Mapping[str, Any]) -> set[str]:
    """Stands in for ``inputs.resting``: what may be silent now in a healthy house. An inverter reads unavailable all night."""
    return set() if is_sunlit_interval(data.get("solar_radiation")) else {CONF_PV_PRODUCTION_ENTITY}


def facts(
    data: Mapping[str, Any], config: Any, notices: Mapping[str, bool], now: datetime, *,
    answered: bool, limit_minutes: float | None, planned: bool, room_c: float | None, silent_rooms: tuple[str, ...] = (), gap: str | None = None,
) -> Facts:
    """The facts of this moment: the payload's, the notices', and what the caller asked each owner."""
    meter = probe_install(config)
    measured, silent = _rooms(config, room_c, silent_rooms, gap)
    silent |= {problem["input"] for problem in data.get("input_problems") or ()} - resting(data)
    read_at = data.get("input_ages_at")
    late = read_at is not None and limit_minutes is not None and now - read_at > timedelta(minutes=limit_minutes)
    forecast = ("weather_entity",) if data.get("weather_forecast_stale_hours") is not None else ()
    return Facts(
        solving=data.get("mode") in SOLVING_MODES, off=data.get("mode") == MODE_OFF,
        heard=answered and not late, planned=planned, tried=data.get("optimization_status") != "not_run",
        measured=measured, silent=(*sorted(silent), *forecast), unwatched=gap is not None, room_read=room_c is not None,
        notices=notices, away=bool(data.get("away_active")),
        learned=bool(data.get("house_heat_loss_learned")) or not (meter.measured_power or meter.measured_heat),
    )


def _ahead(h: Mapping[str, Any], series: str, now: datetime) -> list[tuple[str, float]]:
    """The planned values from the step that covers ``now`` to a day on, each with its time; the first one's is ``now``."""
    rows = [(t, c) for t, c in zip(h.get("t", ()), h.get(series, ()))
            if now - PLAN_STEP < datetime.fromisoformat(t) < now + timedelta(hours=24)]
    return [(t if i else "now", c) for i, (t, c) in enumerate(rows) if c is not None]


def _heating(data: Mapping[str, Any], now: datetime) -> str:
    """When the plan next heats the rooms: ``now``, a time, or ``resting``."""
    runs = [run for run in (data.get("space_plan") or {}).get("slots", ()) if datetime.fromisoformat(run["end"]) > now]
    opens = runs[0]["start"] if runs else "resting"
    return "now" if runs and datetime.fromisoformat(opens) <= now else opens


def figures(data: Mapping[str, Any], f: Facts, now: datetime, *, ready_c: float | None = None) -> dict[str, Any]:
    """The next day as the plan in force has it; a temperature only where its own sensor is read."""
    if not (f.heard and f.planned):
        return {}
    h, out = horizon_of(data), {}
    if f.room_read and (rooms := [c for _, c in _ahead(h, "room", now)]):
        out["next_day"] = [round(min(rooms), 1), round(max(rooms), 1)]
    if data.get("dhw_enabled") and (data.get("reading_ok") or {}).get("dhw_temperature"):
        warm = [t for t, c in _ahead(h, "dhw_temp", now) if c >= (data["dhw_min_temperature"] if ready_c is None else ready_c)]     # ready_c: DhwStore.store_temp_for_tap
        out |= {"hot_water_ready": t for t in warm[:1]}
    if f.solving and h.get("t"):
        out["heating_next"] = _heating(data, now)
    return out


def plan_speaks(data: Mapping[str, Any]) -> bool:
    """Stands in for ``entity.has_plan``, which the message path's base does not hold yet."""
    return data.get("optimization_status") != "not_run" and not data.get("plan_stale")

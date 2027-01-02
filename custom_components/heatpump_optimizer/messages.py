"""The one table of what the owner is told: how urgent it is, which group it belongs to, what its button opens.

A notice stands in Repairs while its cause lasts (``issues.set_issue`` reads its row); an event is only told. The
urgency of a row is one rule. ``act_now``: heat or hot water is failing now and the program cannot end it. ``log``:
the program has dealt with it, and nothing waits for the owner. ``look``: all else.

Free of Home Assistant imports.
"""
from __future__ import annotations

from collections.abc import Container, Mapping
from datetime import datetime, timedelta
from functools import lru_cache
from math import inf
from typing import Final, Literal, NamedTuple

from .dhw_schedule import DHWWindowError, Window, hours_until_next_window, parse_weekly_windows, parse_windows, windows_for_day

Urgency = Literal["act_now", "look", "log"]
#: The page a message's button opens: Repairs, which has a notice's whole text, or the integration's own.
Button = Literal["repairs", "integration"]


class Row(NamedTuple):
    """How one kind of message is told."""

    kind: Literal["notice", "event"]
    urgency: Urgency
    group: str
    button: Button | None = None
    #: a log row's line, English as all of the log, filled from the notice's placeholders
    line: str = ""


def _notice(urgency: Urgency, group: str) -> Row:
    return Row("notice", urgency, group, "repairs")


def _event(group: str) -> Row:
    return Row("event", "look", group, "integration")


def _log(group: str, line: str) -> Row:
    return Row("notice", "log", group, line=line)


#: By the id of a notice or an event; the longest key an id starts with is its row.
MESSAGES: Final[Mapping[str, Row]] = {
    "house_cold": _notice("act_now", "house"),
    "plan_below_comfort_floor": _notice("look", "house"),
    "comfort": _event("house"),
    "pump_fault_hold": _notice("act_now", "pump"),
    "pump_mode_cooling": _notice("act_now", "pump"),
    "pump_": _notice("look", "pump"),
    "freq_watchdog": _notice("look", "pump"),
    "cop_degradation": _notice("look", "pump"),
    "dhw_disinfection_switch_lost": _notice("act_now", "hot_water"),
    "dhw_": _notice("look", "hot_water"),
    "plan_below_hot_water_floor": _notice("look", "hot_water"),
    "price_": _notice("look", "prices"),
    "solve_failures": _notice("look", "plan"),
    "no_plan_after_start": _notice("look", "plan"),
    "plan_stale": _event("plan"),
    "store_version": _notice("look", "plan"),
    "accuracy_drift": _notice("look", "plan"),
    "solve_shortened": _log(
        "plan", "This computer is too slow for a full plan: the last 48 plans were shortened. They are complete and keep "
        "your temperatures, but can cost slightly more"),
    "solve_worker_fallback": _log(
        "plan", "The separate solver process cannot be used ({cause}). Plans are calculated inside Home Assistant instead: "
        "they are correct, but Home Assistant can be slow while one is calculated"),
    "manual_plan": _event("manual"),
    "floor_return_silent": _notice("look", "sensors"),
    "input_stale": _event("sensors"),
    "cold_unwatched": _notice("look", "sensors"),
    "cold_unread": _notice("look", "sensors"),
    "space_setpoint_unreadable": _notice("look", "sensors"),
    "lower_floor_modelled": _log(
        "sensors", "The downstairs temperature is calculated, not measured: no lower floor temperature sensor is chosen "
        "under Sensors and entities"),
    "receipt": _event("money"),
    "grid_fee_": _notice("look", "settings"),
    "valve_target_above_comfort": _notice("look", "settings"),
    "comfort_band_contradiction": _notice("look", "settings"),
    "quiet_silent_not_enforced": _notice("look", "settings"),
    "setup_check_": _notice("look", "settings"),
    "emitter_kind_unknown": _notice("look", "settings"),
    "combi_store_layered": _notice("look", "settings"),
    "scenario_external_offer": _notice("look", "settings"),
    "setting_": _notice("look", "settings"),
}

#: A notice no row names, left by another version: its group is one no switch of the blueprint sends.
UNLISTED: Final = _notice("look", "other")


@lru_cache(maxsize=256)  # each check asks in each cycle
def row_of(key: str) -> Row:
    """The row of a message's id, or of its text's key."""
    return MESSAGES.get(max((k for k in MESSAGES if key.startswith(k)), key=len, default=""), UNLISTED)


#: What a row says already, by id: the one above is the cause or the better words of the one below, so the one below
#: is not sent while the one above stands. Nothing else silences a message.
EXPLAINS: Final[Mapping[str, tuple[str, ...]]] = {
    "house_cold": ("plan_below_comfort_floor", "comfort"),
    "plan_below_comfort_floor": ("comfort",),
}

#: How long the cause of a ``look`` message stands before it is told: a failed price read, a sensor away for a cycle and a
#: plan that dips under a floor for one end by themselves. What must be acted on now is told at once.
STEADY: Final = timedelta(hours=1)
#: The ids with a wait of their own, by prefix. One reading raises the cooling notice, where the other urgent ones have
#: their own clock. What is no cause that lasts but one instant waits for nothing: a step safety released from a manual
#: plan, which the plan's end would overtake, and a month that closed. A silent thermometer has had its hour.
WAITS: Final[Mapping[str, timedelta]] = {
    "pump_mode_cooling": timedelta(minutes=10), "manual_plan": timedelta(0), "receipt": timedelta(0), "cold_unread": timedelta(0)}


def stands_for(key: str) -> timedelta:
    """How long the cause of ``key`` stands before it is told."""
    otherwise = timedelta(0) if row_of(key).urgency == "act_now" else STEADY
    return next((wait for prefix, wait in WAITS.items() if key.startswith(prefix)), otherwise)


#: A message told again while its cause is measured to stand, by id: how long after each telling, the last one for all
#: that follow. The first message can be lost, to a network that starts after the same power cut or to an automation
#: that loads late: an hour later most are back. Twice a day after that: three messages in a cold house's first day,
#: two in each later one.
AGAIN: Final[Mapping[str, tuple[timedelta, ...]]] = {"house_cold": (timedelta(hours=1), timedelta(hours=12))}


def again_after(key: str, times: int) -> timedelta | None:
    """How long after its ``times``-th telling ``key`` is told again; None for a message told once."""
    waits = AGAIN.get(key)
    return None if waits is None else waits[min(times, len(waits)) - 1]


#: How often an urgent message is urgent. What is said again after that is a reminder, and can wait for the morning.
URGED: Final = 2


def urgency_of(key: str, times: int) -> Urgency:
    """The urgency of ``key`` at its ``times``-th telling."""
    urgency = row_of(key).urgency
    return "look" if urgency == "act_now" and times > URGED else urgency


def _between(windows: list[Window]) -> list[Window]:
    """The hours of a day outside ``windows``, which are in order and do not overlap."""
    edges = [0.0, *(edge for window in windows for edge in window), 24.0]
    return [(start, end) for start, end in zip(edges[::2], edges[1::2]) if end > start]


def held_h(urgency: str, spec: str, now: datetime) -> float:
    """How much longer only ``act_now`` goes out, in real hours: 0 while every message does.

    ``urgency`` is the least urgent kind the owner wants on the phone; ``spec`` the hours in which the rest waits, in the hot
    water time frames' grammar. What waits is not told, so at the end it goes out if it still stands.
    """
    if urgency == "act_now":
        return inf
    try:
        every_day, weekly = parse_windows(spec), parse_weekly_windows(spec)
    except DHWWindowError:  # a store edited by hand: what cannot be read holds nothing back
        return 0.0
    today, tomorrow = (_between(windows_for_day(weekly, day.weekday(), every_day)) for day in (now, now + timedelta(days=1)))
    left = hours_until_next_window(now, today, tomorrow)
    return 24.0 if left is None else left


def due(
    standing: Mapping[str, str], sent: Mapping[str, str], late: Container[str] = (), fresh: Container[str] = (),
    hold: bool = False,
) -> list[list[str]]:
    """What to send now, trouble first: each ``act_now`` by itself, and what else is new as one message a group.

    ``standing`` and ``sent`` map a message's id to the key of its occurrence; ``late`` are ids to tell again, ``fresh`` those
    whose cause has not stood for its :func:`stands_for`. ``hold``: only ``act_now`` goes out (:func:`held_h`); the rest stays due.
    """
    explained = {below for above in standing for below in EXPLAINS.get(above, ())}
    new = [k for k, occurrence in standing.items()
           if row_of(k).urgency in (("act_now",) if hold else ("act_now", "look")) and k not in explained and (k in late or sent.get(k) != occurrence and k not in fresh)]
    urgent = [[k] for k in new if row_of(k).urgency == "act_now"]
    groups: dict[str, list[str]] = {}
    for k in new:
        if row_of(k).urgency != "act_now":
            groups.setdefault(row_of(k).group, []).append(k)
    return urgent + list(groups.values())

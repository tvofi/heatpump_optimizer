"""How the house is, in one line (ADR-R13-011): the one place that decides it. Prototype, not production code.

The line is one state of a short list, worst first. Its sentence is that state's text in the translations, so the
card, a phone and a voice assistant say the same words, each in its reader's language. Every fact comes from the
module that owns it; nothing is judged here a second time. Free of Home Assistant imports.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Final, NamedTuple

#: The line's states, worst first.
STATES: Final = ("too_cold", "act_now", "off", "starting", "no_plan", "cannot_see", "look",
                 "room_not_measured", "away", "learning", "well")
#: The states that ask something of the owner. In every other one nothing is wrong.
ASKS: Final = frozenset({"too_cold", "act_now", "no_plan", "cannot_see", "look"})
#: What a standing notice makes of the line, by the longest key its id starts with; None: a question or an offer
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
    notices: Mapping[str, bool] = {}   #: what stands, by id: does the owner ignore it
    away: bool = False
    learned: bool = True               #: the house's heat loss is measured, or no meter is there to measure it by (``probe_install``)


class Line(NamedTuple):
    """The state, and what stands behind it: notice ids or input slots."""

    state: str
    because: tuple[str, ...] = ()


def line(f: Facts) -> Line:
    """The first state that holds. Ignoring a notice silences a ``look`` only: what must be acted on has not ended."""
    by: dict[str | None, tuple[str, ...]] = {}
    for key, ignored in f.notices.items():
        word = says(key)
        if not ignored or word in ("too_cold", "act_now", "no_plan"):
            by[word] = (*by.get(word, ()), key)
    none = f.solving and not f.planned
    unread = (*f.silent, *(("room",) if f.measured is False else ()), *by.get("cannot_see", ()))
    asked = (
        ("too_cold", "too_cold" in by, by.get("too_cold", ())),
        ("act_now", "act_now" in by, by.get("act_now", ())),
        ("off", f.off, ()),
        ("cannot_see", not f.heard, ("update",)),
        ("starting", none and not f.tried and "no_plan" not in by, ()),
        ("no_plan", none, by.get("no_plan", ())),
        ("cannot_see", bool(unread), unread),
        ("look", "look" in by, by.get("look", ())),
        ("room_not_measured", f.measured is None, ()),
        ("away", f.away, ()),
        ("learning", not f.learned, ()),
    )
    return next((Line(state, why) for state, holds, why in asked if holds), Line("well"))

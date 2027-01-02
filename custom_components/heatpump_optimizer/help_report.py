"""What leaves the house when an administrator copies the help page's report.

Only a (row, code, field) named in :data:`REPORT` is printed: a number, or a word of
the program's own closed set. Any other word is printed as "other". Sensor and room
names, the pump's fault text, times, hours and the away state are on no list, nor are
the parts that say them (``your_choice`` away, ``holds`` quiet); a low room
temperature is, and may hint at an absence. English only: it is written for
whoever helps.
"""
from __future__ import annotations

from collections.abc import Collection, Mapping
from typing import Any

from .help_checks import PAGE_ROWS, Part

NUM, CODE = "number", "code"
_SAYS_AWAY = frozenset(("away", "away_recovery"))
_ANY_ROW = ("unproved", "check_failed", "old")
_ROOM = {"n": NUM, "c": NUM}
_PLAN: dict[str, dict[str, str]] = {
    "no_plan": {}, "calculated": {}, "kept": {},
    "no_limit": {"low": NUM, "lo": NUM}, "under": {"low": NUM, "lo": NUM},
    "breach": {"gap": NUM, "causes": CODE}, "breach_unknown": {"gap": NUM},
    "breach_calculated": {"gap": NUM, "causes": CODE}, "breach_calculated_unknown": {"gap": NUM},
}
REPORT: dict[str, dict[str, dict[str, str]]] = {
    "run_pump": {
        "off": {}, "update_failed": {}, "settings": {}, "plans_only": {}, "plans_only_bare": {}, "stale": {},
        "path_silent": {"path": CODE}, "path_unread": {"path": CODE}, "commands": {"path": CODE},
    },
    "plan": {
        "update_failed": {}, "mode": {"mode": CODE}, "failed": {"n": NUM}, "none": {}, "stale": {"age": NUM},
        "short": {}, "made": {"age": NUM}, "rough": {"age": NUM},
    },
    "prices": {
        "no_record": {}, "price_failed": {"n": NUM, "error": CODE}, "price_failing": {"n": NUM, "error": CODE}, "none": {},
        "known": {"hours": NUM},
    },
    "forecast": {
        "no_record": {}, "weather_failed": {"n": NUM}, "weather_failing": {"n": NUM}, "reaches": {"hours": NUM},
        "sun_failed": {"n": NUM}, "sun_failing": {"n": NUM}, "sun": {},
    },
    "sensors": {
        "unread": {}, "none": {}, "problem": {"role": CODE, "problem": CODE, "age": NUM},
        "problem_now": {"role": CODE, "problem": CODE}, "room_dead": {"n": NUM, "problem": CODE},
        "quiet": {"role": CODE}, "no_answer": {"role": CODE}, "group_silent": {"n": NUM}, "seen": {"n": NUM},
    },
    "why_heat": {"no_plan": {}, "heat": {"reason": CODE}},
    "why_water": {"no_plan": {}, "no_tank": {}, "water": {"reason": CODE}},
    "obeyed": {
        "plans_only": {}, "not_checked": {}, "ignored": {"slots": CODE},
        "missed": {"n": NUM, "m": NUM, "last": CODE, "start": NUM}, "missed_nostart": {"n": NUM, "m": NUM, "last": CODE},
        "unmeasured": {}, "unmeasured_wait": {}, "delivered": {"n": NUM, "m": NUM}, "delivered_part": {"n": NUM, "m": NUM},
    },
    "pump": {
        "no_sensor": {}, "silent": {"sensor": CODE}, "online": {}, "fault": {}, "online_ok": {}, "fault_ok": {},
        "mode_silent": {}, "cooling": {}, "space_blocked": {}, "dhw_blocked": {}, "mode_ok": {},
    },
    "holds": {
        "frost": {}, "frost_no_reading": {}, "frost_unread": {}, "frost_off": {}, "fault": {}, "warm_enough": {},
        "limit": {"limit": NUM}, "no_peak_yet": {}, "no_meter": {"limit": NUM}, "free": {"kw": NUM, "limit": NUM},
        "peak": {"kw": NUM}, "none_set": {},
    },
    "your_choice": {
        "no_plan": {}, "own_plan": {}, "no_own_plan": {}, "asked": {"what": CODE}, "none_asked": {},
        "test": {"phase": CODE}, "no_test": {},
    },
    "other_heat": {"waits": {}, "ignored": {}, "none_seen": {}, "unread": {}, "second": {}, "none": {}},
    "rooms": {
        "no_sensor": {}, "silent": {}, "groups_floor": {},
        "now": {"zone": CODE, "c": NUM, "lo": NUM, "wanted": NUM}, "below": {"zone": CODE, "c": NUM, "lo": NUM},
        "zone_now": {"zone": CODE, "c": NUM}, "average": {"c": NUM, "lo": NUM}, "average_low": {"c": NUM, "lo": NUM},
        "average_only": {"c": NUM}, "room": {**_ROOM, "wanted": NUM}, "room_bare": _ROOM, "room_below": {**_ROOM, "lo": NUM},
        "room_dead": {"n": NUM, "problem": CODE}, "group_now": {**_ROOM, "lo": NUM}, "group_below": {**_ROOM, "lo": NUM},
        "group_silent": {"n": NUM},
    },
    "learned": {"unread": {}, "changed": {}, "paused": {"reason": CODE}, "as_learned": {"n": NUM}, "learning": {"n": NUM}},
    "hot_water": {
        "no_tank": {}, "unread": {}, "silent": {}, "no_sensor": {}, "below": {"c": NUM, "need": NUM},
        "now": {"c": NUM, "need": NUM, "minutes": NUM}, "now_plain": {"c": NUM, "need": NUM}, "start": {"start": NUM},
        "use": {"kwh": NUM}, "known_weakness": {},
    },
    "setup": {
        "assumed": {"n": NUM}, "not_run": {}, "finding": {"rule": CODE}, "too_little": {"n": NUM},
        "no_finding": {"n": NUM, "open": NUM},
    },
    "plan_cold": {**_PLAN, "groups": {}, "combi_cooler": {}, "kept_upper": {}, "lower_under": {"low": NUM, "lo": NUM}},
    "plan_dhw": {**_PLAN, "no_tank": {}},
    "starts": {"unread": {}, "month": {"n": NUM}, "planned": {"n": NUM}, "start_free": {}, "switch_free": {}},
    "electric": {"no_sensor": {}, "silent": {"sensor": CODE}, "on": {"sensor": CODE}, "off_now": {"sensor": CODE}},
    "valve": {"none": {}, "no_plan": {}, "set": {"c": NUM, "best": NUM}, "best": {"best": NUM}},
    "bacteria": {"no_tank": {}, "off": {}, "switch": {}, "overdue": {"hours": NUM}, "unseen": {}, "done": {"hours": NUM}},
    "saving": {"none": {}, "not_comparable": {}, "month": {"money": NUM, "pct": NUM}},
    "efficiency": {"no_meter": {}, "unmeasured": {"refusal": CODE}, "lower": {}, "last": {"cop": NUM}, "as_before": {"cop": NUM}},
    "refused": {"unread": {}, "refused": {"action": CODE, "reason": CODE}, "none": {}},
    "notices": {"no_record": {}, "open": {"notice": CODE}, "none": {}},
}
_FOOT = (
    "Always left out: sensor and room names, the pump's own fault text, the hours of its windows and of hot water, "
    "and whether you are or were away."
)


def _shown(kind: str, value: Any, codes: Collection[str]) -> str | None:
    if value is None or isinstance(value, bool):
        return None
    if kind == NUM:
        return f"{value:g}" if isinstance(value, (int, float)) else None
    words = [str(word) for word in (value if isinstance(value, list) else [value])]
    return ", ".join(word if word in codes and word not in _SAYS_AWAY else "other" for word in words)


def _report_line(row_id: str, part: Part, codes: Collection[str]) -> str | None:
    """One part, or None where nothing of it may leave."""
    fields = {} if part.code in _ANY_ROW else REPORT.get(row_id, {}).get(part.code)
    if fields is None:
        return None
    shown = [
        f"{field}={text}" for field, kind in fields.items()
        if (text := _shown(kind, part.values.get(field), codes)) is not None
    ]
    return f"{part.result:<17} {row_id}.{part.code} {' '.join(shown)}".rstrip()


def report_text(page: Mapping[str, tuple[str, list[Part]]], codes: Collection[str], version: str) -> str:
    """The text to copy. ``codes`` is the closed set of the program's own words."""
    lines = [_report_line(row_id, part, codes) for row_id, _s, _j in PAGE_ROWS for part in page[row_id][1]]
    return "\n".join([f"Heat pump optimizer {version}", *(line for line in lines if line is not None), _FOOT])

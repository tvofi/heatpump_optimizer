"""the one table of what the owner is told. Pure: no Home Assistant import."""
from __future__ import annotations
from collections.abc import Mapping
from typing import Final, Literal, NamedTuple

Urgency = Literal["act_now", "look", "log"]
RANK: Final = {"act_now": 0, "look": 1, "log": 2}


class Row(NamedTuple):
    kind: Literal["notice", "event"]   # shown in Repairs while it stands, or only told
    urgency: Urgency
    group: str
    button: str | None                 # the page its button opens


def _n(urgency, group, button="repairs"): return Row("notice", urgency, group, button)
def _e(urgency, group, button="device"): return Row("event", urgency, group, button)


#: By issue id or message id; a longer key wins over its own prefix.
MESSAGES: Final[dict[str, Row]] = {
    "house_cold": _n("act_now", "house"), "pump_fault_hold": _n("act_now", "pump"),
    "pump_mode_cooling": _n("act_now", "pump"), "dhw_disinfection_switch_lost": _n("act_now", "hot_water"),
    "plan_below_comfort_floor": _n("look", "house"), "comfort": _e("look", "house"),
    "plan_below_hot_water_floor": _n("look", "hot_water"), "dhw_": _n("look", "hot_water"),
    "pump_": _n("look", "pump"), "freq_watchdog": _n("look", "pump"), "cop_degradation": _n("look", "pump"),
    "price_": _n("look", "prices"),
    "solve_failures": _n("look", "plan"), "no_plan_after_start": _n("look", "plan"), "plan_stale": _e("look", "plan"),
    "store_version": _n("look", "plan"), "accuracy_drift": _n("look", "plan"), "manual_plan": _e("look", "manual"),
    "floor_return_silent": _n("look", "sensors"), "input_stale": _e("look", "sensors"), "cold_unwatched": _n("look", "sensors"),
    "space_setpoint_unreadable": _n("look", "sensors"),
    "receipt": _e("look", "money"),
    "grid_fee_": _n("look", "settings"), "valve_target_above_comfort": _n("look", "settings"),
    "comfort_band_contradiction": _n("look", "settings"), "quiet_silent_not_enforced": _n("look", "settings"),
    "setup_check_": _n("look", "settings"), "emitter_kind_unknown": _n("look", "settings"),
    "combi_store_layered": _n("look", "settings"), "scenario_external_offer": _n("look", "settings"),
    "solve_shortened": _n("log", "plan"), "solve_worker_fallback": _n("log", "plan"), "lower_floor_modelled": _n("log", "sensors"),
}

UNLISTED: Final = _n("look", "other")


def row_of(key: str) -> Row:
    """``key``'s row; a notice no row names (one an older version left) belongs to no group a switch sends."""
    return MESSAGES.get(max((k for k in MESSAGES if key.startswith(k)), key=len, default=""), UNLISTED)


def due(standing: Mapping[str, str], sent: Mapping[str, str]) -> list[str]:
    """What to send now, trouble first: each act-now; of the rest one a group, and none where the group has more urgent.

    Both map a message's id to the key of its occurrence.
    """
    heads: set[str] = set()
    out: list[str] = []
    for key in sorted(standing, key=lambda k: RANK[row_of(k).urgency]):
        row = row_of(key)
        if row.urgency == "log" or (row.urgency != "act_now" and row.group in heads):
            continue
        heads.add(row.group)
        if sent.get(key) != standing[key]:
            out.append(key)
    return out

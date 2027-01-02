"""What a plan that breaches a floor says about it: the figure's one reader, and the limits behind it.

The optimizer owns the figures (``HeatPumpOptimizer._publish_breach_reports``):
the worst shortfall under the comfort floor and under the hot-water
requirement, in ``predictive_info`` only while a limit is in force. This module
adds which limit held the pump back (``publish_causes``), and is the only
reader of both for the plan sensors' attributes and the repair notice, so the
two surfaces cannot disagree on the number or on when it is worth a notice.

Free of Home Assistant imports: the solve worker imports it. The notice itself
is raised in ``issues.note_plan_breaches``.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Final, TypedDict

import numpy as np

from .const import SOLVING_MODES
from .payload import REASON_IDLE_FUSE, REASON_PUMP_MODE

#: A shortfall the plan is told about as a notice, K. Under it a plan that rides
#: its floor (the solver trades tenths of a degree) would raise one every day.
NOTICE_ABOVE_K: Final = 0.5
#: How near its ceiling a step's planned power counts as held by it, kW.
_AT_CEILING_KW: Final = 0.02
#: The cause a quiet Off window is published under. The other causes are the
#: plan rows' own reason codes (``payload``).
CAUSE_QUIET_OFF: Final = "quiet_off"

#: Each plan sensor's kind: its figure's key in ``predictive_info``, and its notice.
_FIGURE: Final = {"space": "power_cap_breach_c", "dhw": "dhw_floor_breach_c"}
_CAUSES: Final = {"space": "power_cap_breach_causes", "dhw": "dhw_floor_breach_causes"}
ISSUES: Final = {"space": "plan_below_comfort_floor", "dhw": "plan_below_hot_water_floor"}


class FloorBreach(TypedDict):
    """One channel's worst planned shortfall, K, and the limits that held the pump back in it.

    ``floor_breach_causes`` is empty when the plan cannot tell: the limit in
    force was not binding while the temperature was under the floor.
    """

    floor_breach_c: float
    floor_breach_causes: list[str]


@dataclass(frozen=True)
class Limits:
    """The limits one solve ran under, its arrays covering every step of the plan.

    ``floor_kw`` is the least a pump that cannot modulate runs at, else ``None``.
    """

    caps_kw: np.ndarray | None
    cap_reasons: np.ndarray | None
    off_steps: np.ndarray | None
    max_kw: float
    floor_kw: float | None


def _held_by(step: int, planned_kw: float, limits: Limits) -> str | None:
    """The limit holding the pump back at ``step``, or ``None``: an Off window, else a ceiling the plan runs at or cannot start under."""
    if limits.off_steps is not None and limits.off_steps[step]:
        return CAUSE_QUIET_OFF
    if limits.caps_kw is None:
        return None
    cap = float(limits.caps_kw[step])
    room_left = (limits.floor_kw or 0.0) <= cap and planned_kw < cap - _AT_CEILING_KW
    if room_left or cap >= limits.max_kw - _AT_CEILING_KW:
        return None
    return REASON_IDLE_FUSE if limits.cap_reasons is None else str(limits.cap_reasons[step])


def _binding(gaps: np.ndarray, planned_kw: np.ndarray, blocked: bool, limits: Limits) -> list[str]:
    """The limits holding the pump back from the start of the worst breach to its worst step.

    Only those steps: a limit that bound before the temperature went under, or
    after its lowest point, is not known to be why.
    """
    if not gaps.size or float(np.max(gaps)) <= 0.0:
        return []
    if blocked:
        return [REASON_PUMP_MODE]
    worst = int(np.argmax(gaps))
    held = np.flatnonzero(gaps[:worst] <= 0.0)
    first = int(held[-1]) + 1 if held.size else 0
    return sorted({by for i in range(first, worst + 1) if (by := _held_by(i, float(planned_kw[i]), limits)) is not None})


def publish_causes(result: Any, room_gaps: np.ndarray | None, tank_gaps: np.ndarray | None, limits: Limits) -> None:
    """Name the limits behind each breach in ``result.predictive_info``, beside its figure.

    The hot-water figure is the mode block's until here; a cap or an Off window
    that holds a charge back leaves the same cold tank, so its shortfall is
    published too, once a limit is known to be behind it. Nothing is added
    without a breach: a plan that holds its floors publishes what it did before.
    """
    info = result.predictive_info
    space = np.asarray(result.power_schedule, dtype=float)
    hot = np.asarray(result.dhw_power_schedule or np.zeros_like(space), dtype=float)
    for kind, gaps in (("space", room_gaps), ("dhw", tank_gaps)):
        if gaps is None:
            continue
        causes = _binding(gaps, space + hot, bool(info.get(f"mode_blocked_{kind}")), limits)
        if causes:
            info.setdefault(_FIGURE[kind], round(float(np.max(gaps)), 3))
            info[_CAUSES[kind]] = causes


def breach_of(data: Mapping[str, Any] | None, kind: str) -> FloorBreach | None:
    """The breach of plan ``kind`` (``space``, ``dhw``) in the published payload ``data``.

    ``None`` with no limit in force on it, and in a mode that does not solve:
    the figures there are the last solve's, of a plan the pump no longer follows.
    """
    if not data or data.get("mode_in_force", data.get("mode")) not in SOLVING_MODES:
        return None
    info = data.get("predictive_info") or {}
    figure = info.get(_FIGURE[kind])
    if not isinstance(figure, float):
        return None
    causes = info.get(_CAUSES[kind])
    return {
        "floor_breach_c": round(figure, 2),
        "floor_breach_causes": [str(c) for c in causes] if isinstance(causes, list) else [],
    }


def notice(breach: FloorBreach | None, kind: str) -> str | None:
    """The notice text a breach needs, ``None`` while it needs none.

    One limit is named; for none known, or several, the text names none and
    points at the plan sensor's list.
    """
    if breach is None or breach["floor_breach_c"] <= NOTICE_ABOVE_K:
        return None
    causes = breach["floor_breach_causes"]
    return f"{ISSUES[kind]}_{causes[0]}" if len(causes) == 1 else ISSUES[kind]

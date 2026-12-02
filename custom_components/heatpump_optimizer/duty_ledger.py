"""The pump arbiter's step verdicts: what the pump did over one step, against the plan.

``pump_arbiter`` folds each pass into the step's ledger row (:func:`observe`);
the row is closed here. A rise of :data:`TANK_RISE_C` over the step is hot
water. Each step closes on one of :data:`VERDICTS`:

* ``delivered``, ``space-instead``, ``dhw-instead`` or ``idle-instead``;
* ``no-rise``: a measured hot-water run, read from the mode, whose tank was
  read at both ends and rose less than :data:`TANK_RISE_C`;
* ``not-startable``: a hot-water step left idle on a tank at or above the
  pump's own start temperature, the step's target less ``dhw_hysteresis_entity``;
* ``incomplete``: the passes did not cover the step (:data:`CLOSE_GRACE`);
* ``device-fault``: a pass inside the step found the pump's fault alarm
  holding actuation (``fault_hold``);
* ``frost-hold``: a pass inside the step kept the pump on against the plan
  (``frost_hold``), unless the step is also ``device-fault``;
* ``unknown`` (no power meter and no tank rise) or ``baseline``.
 A concurrent Heating + DHW run reads as
hot water; a big draw can hide a tank rise. A row is closed when its step
ends, so the step in which a long fault began keeps its own verdict.

A closed row is plain JSON, kept on the arbiter's record across a restart
(``arbiter_record``); :func:`restored_row` admits a stored one. Pure: a pass
in, a row out.
"""
from __future__ import annotations

import logging
from collections.abc import Iterable
from datetime import datetime, timedelta, tzinfo
from typing import Any

from .drift import stored_instant, utc_elapsed_seconds, utc_shift
from .plan_step import PLAN_STEP_MINUTES, plan_step_start

#: A tank rise over one step that reads as hot water, K.
TANK_RISE_C = 0.5
#: How long into a step the meter still reads the last step (#2492 carry 8).
#: The supply tick writes the switch in the step's first tick, and the
#: arbiter's tick in that same minute reads the draw from before the write.
RUN_SETTLE = timedelta(minutes=1)
#: How far from a step's edge a pass still covers it: two of the arbiter's
#: one-minute ticks, so one missed tick does not void a step.
CLOSE_GRACE = timedelta(minutes=2)
#: Every verdict a closed row carries.
VERDICTS = ("delivered", "no-rise", "space-instead", "dhw-instead", "idle-instead", "not-startable",
            "device-fault", "frost-hold", "incomplete", "unknown", "baseline")
#: Why a supply or mode write landed (#3849 case 5). A supply write names
#: the source of its ``on`` (the plan's step, a boost, the cut action) or the
#: gate that changed it. A mode write names its caller: the step's row, the
#: lead ahead of a switch-on, or the off restore.
WRITE_REASONS = ("plan", "boost", "action", "early_cutoff", "supply_hold", "frost_hold",
                 "step", "lead", "release")
#: Verdicts that carry no ``writes``: the step did what the plan or a hold asked.
_KEPT = frozenset(("delivered", "frost-hold", "baseline"))


_LOGGER = logging.getLogger(__name__)


def note_write(held: Any, at: datetime, slot: str, entity_id: str, value: Any, reason: str) -> None:
    """Record a supply or mode write that landed, for the row of the step it landed in."""
    held.writes.append((at, slot, value, reason))
    _LOGGER.debug("Pump duty: wrote %s to %s (%s) in the step from %s", value, entity_id, reason,
                  plan_step_start(at).isoformat())


def observe(held: Any, inp: Any, duty: str | None, now: datetime, *, ran: bool | None,
            dhw_mode: bool, start_below: Any, faulted: bool, frost: bool = False) -> dict[str, Any] | None:
    """Fold this pass into the current step's row; the row it closed, or ``None``.

    ``planned`` is re-frozen whenever a new plan is adopted inside the step.
    The cycle's re-solve can move a slot onto the current step, and the
    switch is written from that plan, so the step is scored against the
    plan that actuated it, not the one in force at its first tick. ``ran`` is
    ``None`` with no meter reading, or one inside :data:`RUN_SETTLE` of the
    step's start, which folds into neither ``measured`` nor ``ran``. The
    minutes the mode read hot water are weighted by the time to the next
    pass, since a pass runs on the tick and on every watched state change.
    """
    held.last_duty = duty
    start = plan_step_start(now)
    tank = getattr(inp.state, "dhw_temperature", None)
    row, closed = held.step, None
    if row is None or row["start"] != start:
        if row is not None:
            closed = close(row, now, tank, held.writes)
            held.log.append(closed)
        held.step = row = {"start": start, "planned": duty, "plan": inp.plan, "tank": tank,
                           "measured": False, "ran": False, "dhw_mode": False, "faulted": False, "frost": False,
                           "first": now, "dhw_s": 0.0, "seen_s": 0.0}
        row["start_below"] = start_below
    else:
        _advance(row, now)
        if row["plan"] is not inp.plan:
            row["planned"], row["plan"] = duty, inp.plan
    row["last"], row["tank_last"], row["dhw_last"] = now, tank, dhw_mode
    if ran is not None and now - start >= RUN_SETTLE:
        row["measured"] = True
        row["ran"] = row["ran"] or ran
    row["dhw_mode"] = row["dhw_mode"] or dhw_mode
    row["faulted"] = row.get("faulted", False) or faulted
    row["frost"] = row.get("frost", False) or frost
    return closed


def _advance(row: dict[str, Any], until: datetime) -> None:
    """Credit the time since the row's last pass to what that pass read."""
    span = max(0.0, utc_elapsed_seconds(until, row["last"]))
    row["seen_s"] += span
    if row["dhw_last"]:
        row["dhw_s"] += span


def close(row: dict[str, Any], at: datetime, tank: Any, writes: Iterable[tuple[Any, ...]] = ()) -> dict[str, Any]:
    """Close ``row`` on a pass at ``at`` in a later step, which read ``tank``.

    The close is timely when ``at`` lies within :data:`CLOSE_GRACE` past the
    step's end: the row's tank at close is then ``tank``, and its last pass's
    reading holds to the end. Otherwise the row's evidence ends at its last
    pass and its tank at close is that pass's reading, never a later step's.
    A row whose evidence misses either edge by more than :data:`CLOSE_GRACE`
    is not covered. ``writes`` are the arbiter's landed writes as
    ``(at, slot, value, reason)``; those inside the step ride on a row the
    plan's command did not hold.
    """
    grace = CLOSE_GRACE.total_seconds()
    end = utc_shift(row["start"], timedelta(minutes=PLAN_STEP_MINUTES))
    timely = 0.0 <= utc_elapsed_seconds(at, end) <= grace
    if timely:
        _advance(row, end)
    covered = (utc_elapsed_seconds(row["first"], row["start"]) <= grace
               and (timely or utc_elapsed_seconds(end, row["last"]) <= grace))
    closed = step_verdict(row, tank if timely else row["tank_last"], covered=covered)
    closed["dhw_min"], closed["seen_min"] = round(row["dhw_s"] / 60), round(row["seen_s"] / 60)
    if closed["verdict"] not in _KEPT:
        inside = ((utc_elapsed_seconds(when, row["start"]), *rest) for when, *rest in writes)
        closed["writes"] = [[int(s // 60), slot, value, reason] for s, slot, value, reason in inside
                            if 0.0 <= s < PLAN_STEP_MINUTES * 60]
    return closed


def _not_startable(row: dict[str, Any]) -> bool:
    """Whether the step's tank opened at or above the pump's start temperature.

    Its own hysteresis then kept the pump off, so an idle hot-water step says
    nothing about whether the pump obeys the plan (Bankaifan, #3440).
    """
    start, tank = row.get("start_below"), row["tank"]
    return start is not None and tank is not None and float(tank) >= start


def _actual(row: dict[str, Any], rose: bool) -> str | None:
    """What the pump did: a measured run is hot water on a tank rise or the
    mode's reading, else heating; unmeasured, only a tank rise is seen."""
    if row["measured"]:
        return ("dhw" if rose or row["dhw_mode"] else "space") if row["ran"] else "idle"
    return "dhw" if rose else None


def _against_plan(row: dict[str, Any], planned: str, actual: str, flat: bool) -> str:
    """The verdict of a covered step the pump was seen in, against its plan.

    ``flat``: the tank was read at both ends and rose less than
    :data:`TANK_RISE_C`, so a hot-water run read from the mode alone is
    ``no-rise`` (Bankaifan, #3805: 28.11. 21:30, flat at 45.3 degC over a 9
    min run). With no tank reading at either end the mode decides, as the
    tank sensor is optional.
    """
    if planned in ("dhw", "both") and actual == "dhw" and flat:
        return "no-rise"
    if actual == planned or (planned == "both" and actual != "idle"):
        return "delivered"
    if planned == "dhw" and actual == "idle" and _not_startable(row):
        return "not-startable"
    return f"{actual}-instead"


def step_verdict(row: dict[str, Any], tank: Any, *, covered: bool = True) -> dict[str, Any]:
    """What the pump did over one step, against what the plan wanted; ``tank`` is the reading at its close."""
    read = None not in (tank, row["tank"])
    rose = read and float(tank) - float(row["tank"]) >= TANK_RISE_C
    actual, planned = _actual(row, rose), row["planned"]
    if row.get("faulted"):
        verdict = "device-fault"  # a pass held actuation on the pump's fault alarm (fault_hold)
    elif row.get("frost"):
        verdict = "frost-hold"  # held on against the plan's idle step (frost_hold)
    elif planned is None:
        verdict = "baseline"
    elif not covered:
        verdict = "incomplete"
    elif actual is None:
        verdict = "unknown"
    else:
        verdict = _against_plan(row, planned, actual, read and not rose)
    return {"start": row["start"].isoformat(), "planned": planned, "actual": actual,
            "verdict": verdict, "tank_open": row["tank"], "tank_close": tank}


def restored_row(raw: Any, path: str, bounded: Iterable[str], zone: tzinfo | None) -> dict[str, Any] | None:
    """A stored closed row the ledger could have written at ``path``, or ``None``.

    Its verdict is one of :data:`VERDICTS`, and its ``start`` parses in
    ``zone`` and lies on the step grid. That start was not clamped by the
    store's load either (``bounded``). A row stamped ahead of a clock moved
    back reads as now after the clamp, so a not-after-now test alone keeps it.
    """
    if not isinstance(raw, dict) or raw.get("verdict") not in VERDICTS or f"{path}/start" in bounded:
        return None
    start = stored_instant(raw.get("start"), zone)
    return dict(raw) if start is not None and start == plan_step_start(start) else None

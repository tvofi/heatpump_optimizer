"""Duty-switch restart learning: does a duty switch stop a running compressor?

Design: ``docs/design/2026-11-10-duty-switch-restart-learning/design.md``,
part A. On some pumps a mode write from hot water to heating while the
compressor runs stops it: the controller judges the heating request on a
return the hot-water leg has just heated. Whether it does, and for how long
the pump then stays off, is learned per install and per direction. It is
recorded, persisted and published on the compressor-starts sensor. Its
latches are read twice, through one leg rule: the arbiter's split of a both
step (:func:`served_leg`, part B) and the planner (:func:`planner_fields`),
which prices the switch through ``duty_legs``; both feed
``duty_legs.leg_rule`` the same pairs and unlatched mask
(:meth:`DutySwitchLearner.split`), so the plan prices the legs the arbiter
serves. The planner prices a direction before its latch too, at the shrunk
estimate (:attr:`Direction.priced`, issue 3849); the legs move on a latch only. A factory reset voids the store
like every other learned estimate.

**Observe** (:class:`DutySwitchLearner`, no Home Assistant object). An
episode opens at a landed mode write between the two single duties while the
compressor runs (:meth:`DutySwitchLearner.mode_write`), when the source leg
counts (:func:`_heated`), the target duty has demand and the plan keeps it
on. Inside :data:`STOP_WINDOW_S` it closes **stopped** on a stop edge, **kept**
at expiry, and **void** when anything else could explain a stop
(:meth:`SwitchContext.void_cause`, another mode write, a person's change, a
lost running signal). A stop's off time runs to the next start edge and is
censored by any write of the arbiter, or the supply switch, in between.

**The running signal** is ``running_signal``'s, the one owner of the
listener and its debounced edges in every duty mode. While the arbiter listens
the record subscribes to its edges (:func:`attach`), which never trigger an
arbiter pass; the pass (:func:`note_pass`) confirms a pending edge. Everything
below the registry takes the pump's :class:`_Record`, never the coordinator.

**Estimate.** Per direction two decayed counts, ``k`` stops over ``n``
episodes (stored as the stopped and the kept weight), half-life :data:`HALF_LIFE_DAYS`: decay scales both alike, so
``p = k / n`` never moves with age and only ``n`` falls. ``usable`` latches on
at a decayed weight of :data:`N_ON`, not a count (five stops ten hours apart
weigh under five, and a sixth latches), spanning :data:`SPAN_DAYS_ON` days with ``p`` at
:data:`P_ON`, and off under :data:`N_OFF` or :data:`P_OFF`. The span is of
the evidence that still weighs: under :data:`SPAN_FLOOR_N` the days are
forgotten with it. Every threshold
here is a named constant from one day on one install, not a measurement.
``n`` is held at :data:`N_CAP` by scaling both counts alike at a booking and
on each decay, so a record stored over it is held to it by the first pass,
evidence from before a firmware change is outvoted in a bounded number of
episodes and an install that stops switching unlatches in a bounded time.
"""
from __future__ import annotations

import copy
import math
from dataclasses import dataclass, field, replace
from datetime import date, datetime
from typing import Any, Callable
from weakref import WeakKeyDictionary

from homeassistant.util import dt as dt_util

from . import dhw_approach, dhw_start, duty_legs, pump_mode, pump_signals, running_signal
from .const import CONF_BUFFER_TANK_TEMP_ENTITY, CONF_DHW_TEMP_ENTITY, CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, DOMAIN, finite_float
from .plan_step import PLAN_STEP_MINUTES, plan_step_index
from .inputs import read_dhw_running, reads_back, source_polls
from .drift import stored_instant, utc_elapsed_seconds
from .store import QuarantiningStore, load_mapping, save_held
from .thermal_model import plan_step_runs, planned_draw_runs


#: The learned directions: the single duty switched from, then to.
DIRECTIONS = ("dhw_space", "space_dhw")
_DIRECTION = {(pump_mode.MODE_DHW, pump_mode.MODE_HEAT): "dhw_space",
              (pump_mode.MODE_HEAT, pump_mode.MODE_DHW): "space_dhw"}
#: Seconds after the write inside which a stop is the switch's.
STOP_WINDOW_S = 180.0
#: Kelvin the inlet must sit over the space circuit's water set-point for the
#: hot-water leg to have heated the circuit; without an inlet reading or a
#: water set-point (an indoor-unit set-point is a room temperature, which the
#: water is always over), and into hot water (whose inlet is never over a
#: set-point), the source leg's least seconds.
HEATED_MARGIN_K = 2.0
SOURCE_LEG_MIN_S = 60.0
HALF_LIFE_DAYS = 14.0
N_ON, N_OFF = 5.0, 2.5
#: The most decayed episodes a direction holds, twice the on-threshold, kept
#: by scaling both counts alike (``p`` does not move): a direction the split
#: avoids gets no episode, and from the cap ``n`` is under :data:`N_OFF` two
#: half-lives after its last one, so the default split runs and re-tests it.
#: With every later episode kept, ``p`` falls from 1 by 10/11 per booking and
#: is under :data:`P_OFF` at the thirteenth.
N_CAP = 2.0 * N_ON
P_ON, P_OFF = 0.5, 0.3
SPAN_DAYS_ON = 2
#: Decayed episodes under which a direction's days span nothing any more: one
#: episode a half-life old. Without it the first day never moved, and a year-old
#: episode made six stops on one day read as a year's span.
SPAN_FLOOR_N = 0.5
#: Kept episodes an unlatched direction's price is shrunk by: ``k / (n + PRIOR_N)``.
#: No evidence prices nothing. It is :data:`N_ON`, so a direction that stopped
#: at every switch is priced at half when it reaches the latch's weight.
PRIOR_N = N_ON
OFF_SAMPLES_MAX = 32
#: Load bounds: a count or an off time past these was not written here.
_N_MAX = 1e6
_OFF_MAX_S = 86400.0
_TALLY_MAX = 10**9
STORE_VERSION = 1
_TALLIES = ("stopped", "kept", "void", "censored")
_ROW_KEYS = frozenset(("k", "kept_w", "decayed_at", "first_day", "last_day", "usable", "off_s", *_TALLIES))


@dataclass(frozen=True)
class SwitchContext:
    """What the arbiter read on one pass or at one mode write.

    The first block can explain a compressor stop without the switch; the
    second says what the arbiter itself wrote; the third is read at a mode
    write only and gates whether the switch counts.
    """

    supply_on: bool = True
    #: Auto or Economy under duty control: the plan is what commands.
    plan_control: bool = True
    defrosting: bool = False
    disinfecting: bool = False
    boost_held: bool = False
    #: A backup heater or the hot-water booster element reads on.
    electric_heat: bool = False
    fault: bool = False
    #: The frost hold serves the pass (``frost_hold``): no plan and no person asks for its heating.
    frost_held: bool = False
    #: The power-feedback loop moved the space target off today's open-loop one.
    loop_moved: bool = False

    #: When the mode record was written (``None``: dropped, a person's change),
    #: and the latest write over every slot.
    mode_written_at: datetime | None = None
    last_write_at: datetime | None = None

    inlet_c: float | None = None
    #: The space set-point where it is a water temperature (unit flow or
    #: return); ``None`` on an indoor-unit set-point, a room temperature.
    water_setpoint_c: float | None = None
    source_leg_s: float | None = None
    target_demand: bool = False
    plan_stays: bool = False

    #: The hot-water approach's readings (:func:`approach_inputs`): supply and
    #: tank in °C, each with its age and whether its source was seen polling.
    supply_c: float | None = None
    supply_age_min: float | None = None
    supply_polls: bool = False
    tank_c: float | None = None
    tank_age_min: float | None = None
    tank_polls: bool = False

    def approach_void(self) -> bool:
        """Whether a hot-water approach episode is dropped: :meth:`void_cause`
        but the power-feedback loop, which moves the space target and not a
        hot-water leg's supply."""
        return self.void_cause() not in (None, "feedback_loop")

    def void_cause(self) -> str | None:
        """The first reading that could stop the compressor by itself."""
        causes = (
            ("supply_off", not self.supply_on), ("not_plan_control", not self.plan_control),
            ("defrost", self.defrosting), ("disinfection", self.disinfecting),
            ("boost", self.boost_held), ("electric_heat", self.electric_heat),
            ("fault", self.fault), ("feedback_loop", self.loop_moved),
        )
        return next((name for name, on in causes if on), None)


def _heated(direction: str, ctx: SwitchContext) -> bool:
    """Whether the source leg counts as having set the circuit up for a stop."""
    if direction == "dhw_space" and ctx.inlet_c is not None and ctx.water_setpoint_c is not None:
        return ctx.inlet_c - ctx.water_setpoint_c >= HEATED_MARGIN_K
    return ctx.source_leg_s is not None and ctx.source_leg_s >= SOURCE_LEG_MIN_S


@dataclass
class Direction:
    """One direction's decayed evidence, latch, off times and tallies."""

    #: Decayed weight of the stopped and of the kept episodes. Two addends,
    #: not ``k`` and ``n``: every stored pair is then a valid one.
    k: float = 0.0
    kept_w: float = 0.0
    decayed_at: datetime | None = None
    first_day: date | None = None
    last_day: date | None = None
    usable: bool = False
    off_s: list[float] = field(default_factory=list)
    stopped: int = 0
    kept: int = 0
    void: int = 0
    censored: int = 0

    @property
    def n(self) -> float:
        return self.k + self.kept_w

    @property
    def p(self) -> float:
        return self.k / self.n if self.n > 0.0 else 0.0

    @property
    def priced(self) -> float:
        """The stop probability the planner prices: ``p`` once latched, else
        ``k`` shrunk by :data:`PRIOR_N` kept episodes (issue 3849: three stops
        in three switches priced nothing until the latch)."""
        return self.p if self.usable else self.k / (self.n + PRIOR_N)

    @property
    def span_days(self) -> int:
        return 0 if self.first_day is None or self.last_day is None else (self.last_day - self.first_day).days + 1

    @property
    def median_off_s(self) -> float | None:
        offs = sorted(self.off_s)
        return (offs[(len(offs) - 1) // 2] + offs[len(offs) // 2]) / 2.0 if offs else None

    def weights(self, when: datetime) -> tuple[float, float]:
        """``(k, n)`` as of ``when``; a stamp ahead of ``when`` decays nothing."""
        if self.decayed_at is None:
            return self.k, self.n
        age_s = max(0.0, utc_elapsed_seconds(when, self.decayed_at))
        factor = 0.5 ** (age_s / (HALF_LIFE_DAYS * 86400.0))
        return self.k * factor, self.n * factor

    def decay(self, when: datetime) -> bool:
        """Age the counts to ``when``; whether the latch or the span's days moved."""
        n = self.n
        factor = min(self.weights(when)[1], N_CAP) / n if n > 0.0 else 1.0
        self.k, self.kept_w = self.k * factor, self.kept_w * factor
        if self.decayed_at is None or utc_elapsed_seconds(when, self.decayed_at) > 0.0:
            self.decayed_at = when
        aged_out = self.first_day is not None and self.n < SPAN_FLOOR_N
        if aged_out:
            self.first_day = self.last_day = None
        return self._latch() or aged_out

    def _latch(self) -> bool:
        was = self.usable
        if was:
            self.usable = not (self.n < N_OFF or self.p < P_OFF)
        else:
            self.usable = self.n >= N_ON and self.p >= P_ON and self.span_days >= SPAN_DAYS_ON
        return self.usable != was

    def book(self, when: datetime, stopped: bool, off_s: float | None) -> None:
        self.decay(when)
        self.k, self.kept_w = self.k + (1.0 if stopped else 0.0), self.kept_w + (0.0 if stopped else 1.0)
        day = when.date()
        self.first_day, self.last_day = self.first_day or day, max(self.last_day or day, day)
        if not stopped:
            self.kept += 1
        else:
            self.stopped += 1
            if off_s is None:
                self.censored += 1
            else:
                self.off_s = [*self.off_s, off_s][-OFF_SAMPLES_MAX:]
        scale = min(1.0, N_CAP / self.n)
        self.k, self.kept_w = self.k * scale, self.kept_w * scale
        self._latch()

    def stored_row(self) -> dict[str, Any]:
        return {
            "k": self.k, "kept_w": self.kept_w,
            "decayed_at": None if self.decayed_at is None else self.decayed_at.isoformat(),
            "first_day": None if self.first_day is None else self.first_day.isoformat(),
            "last_day": None if self.last_day is None else self.last_day.isoformat(),
            "usable": self.usable, "off_s": list(self.off_s),
            "stopped": self.stopped, "kept": self.kept, "void": self.void, "censored": self.censored,
        }

    @classmethod
    def from_row(cls, row: Any) -> "Direction":
        """The stored row, or ``ValueError`` on any shape or bound it could not have written."""
        if not isinstance(row, dict) or set(row) != _ROW_KEYS or not all(
                check(row[key]) for key, check in _ROW_CHECKS.items()):
            raise ValueError("row")
        stamp = row["decayed_at"]
        decayed_at = None if stamp is None else stored_instant(stamp)
        first, last = (None if row[key] is None else date.fromisoformat(row[key])
                       for key in ("first_day", "last_day"))
        if (stamp is None) != (decayed_at is None) or (first is None) != (last is None) or (
                first is not None and last is not None and first > last):
            raise ValueError("stamps")
        return cls(float(row["k"]), float(row["kept_w"]), decayed_at, first, last, row["usable"],
                   [float(o) for o in row["off_s"]], *(row[t] for t in _TALLIES))


def _stored_number(value: Any, hi: float = math.inf) -> bool:
    return (isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
            and 0.0 <= value <= hi)


def _tally(value: Any) -> bool:
    return isinstance(value, int) and _stored_number(value, _TALLY_MAX)


#: What each stored leaf must be before it is parsed; the stamps are parsed after.
_ROW_CHECKS: dict[str, Callable[[Any], bool]] = {
    "k": lambda v: _stored_number(v, _N_MAX), "kept_w": lambda v: _stored_number(v, _N_MAX),
    "off_s": lambda v: isinstance(v, list) and len(v) <= OFF_SAMPLES_MAX and all(_stored_number(o, _OFF_MAX_S) for o in v),
    "usable": lambda v: isinstance(v, bool),
    **{t: _tally for t in _TALLIES},
}


@dataclass
class Episode:
    at: datetime
    direction: str
    stop_at: datetime | None = None
    #: The stop was void-checked on the pass after it.
    checked: bool = False


@dataclass
class DutySwitchLearner:
    """Episodes and estimate for one pump. Every method returns whether the
    stored record changed."""

    directions: dict[str, Direction] = field(default_factory=lambda: {d: Direction() for d in DIRECTIONS})
    episode: Episode | None = None
    approach: dhw_approach.Approach = field(default_factory=dhw_approach.Approach)

    def mode_write(self, when: datetime, old: Any, new: Any, running: bool, ctx: SwitchContext,
                   opens: bool = True) -> bool:
        """A mode write landed: it ends an open episode, and may open one.

        A re-send (``old`` unknown or equal to ``new``) opens nothing, nor
        does a write keeping a duty already observed under way (``opens``
        False): it switches nothing on the pump.
        """
        changed = self._interrupt()
        direction = _DIRECTION.get((old, new))
        if (opens and direction is not None and running and _heated(direction, ctx) and ctx.target_demand
                and ctx.plan_stays and ctx.void_cause() is None):
            self.episode = Episode(when, direction)
        return changed

    def _interrupt(self) -> bool:
        ep = self.episode
        if ep is None:
            return False
        return self._void(ep) if ep.stop_at is None else self._close(ep, True, None)

    def edge(self, when: datetime, running: bool | None) -> bool:
        """A confirmed edge of the running class, at the time it began."""
        ep = self.episode
        if ep is None:
            return False
        if running is None:
            # No signal is never "stopped"; a stop already attributed keeps its count.
            return self._close(ep, True, None) if ep.checked else self._void(ep)
        if ep.stop_at is not None:
            return self._close(ep, True, utc_elapsed_seconds(when, ep.stop_at)) if running else False
        since_s = utc_elapsed_seconds(when, ep.at)
        if running:
            return False
        if since_s < 0.0:
            return self._void(ep)  # it had stopped before the write
        if since_s > STOP_WINDOW_S:
            return self._close(ep, False, None)
        ep.stop_at = when
        return False

    def note_pass(self, when: datetime, ctx: SwitchContext, pending: bool) -> bool:
        """One arbiter pass: age the latches, void, expire or censor the episode.

        ``pending`` is whether a change of the running class awaits its
        debounce. A lost signal is a confirmed edge (:meth:`edge`), never
        this call's to judge.
        """
        changed = any([d.decay(when) for d in self.directions.values()])
        ep = self.episode
        if ep is None:
            return changed
        explained = ctx.void_cause() is not None or ctx.mode_written_at != ep.at
        if ep.stop_at is None:
            if explained:
                return self._void(ep)
            if not pending and utc_elapsed_seconds(when, ep.at) >= STOP_WINDOW_S:
                return self._close(ep, False, None)
            return changed
        if not ep.checked:
            ep.checked = True
            if explained:
                return self._void(ep)
        wrote = ctx.last_write_at is not None and utc_elapsed_seconds(ctx.last_write_at, ep.stop_at) > 0.0
        if wrote or explained:
            return self._close(ep, True, None)
        return changed

    def _void(self, ep: Episode) -> bool:
        self.episode = None
        self.directions[ep.direction].void += 1
        return True

    def _close(self, ep: Episode, stopped: bool, off_s: float | None) -> bool:
        self.episode = None
        self.directions[ep.direction].book(ep.at, stopped, off_s)
        return True

    def published(self, when: datetime) -> dict[str, float]:
        """Counts and durations per direction, flat and numeric. A direction
        nothing was observed in publishes no key, and no off time yet is no
        key: an install that never switches duty while running reads as before.

        Age alone moves ``n`` only, and only by a whole episode: ``n`` is the
        whole episodes still weighing, and ``p`` does not decay (``k`` is ``p``
        times ``n``, so it is not published)."""
        out: dict[str, float] = {}
        for name, d in self.directions.items():
            if not (d.stopped or d.kept or d.void):
                continue
            row: dict[str, float | None] = {
                "p": round(d.p, 2), "n": float(math.floor(d.weights(when)[1])),
                "stopped": d.stopped, "kept": d.kept, "void": d.void, "censored": d.censored,
                "median_off_s": None if d.median_off_s is None else round(d.median_off_s, 1),
                "span_days": d.span_days,
            }
            out.update({f"duty_switch_{name}_{key}": value for key, value in row.items() if value is not None})
        if not self.approach.empty:
            out.update(dhw_approach_minutes=round(self.approach.minutes, 2),
                       dhw_approach_kept=len(self.approach.samples), dhw_approach_short=self.approach.short)
        return out

    def planner_pairs(self) -> tuple[tuple[float, float], tuple[float, float]]:
        """Per direction, in :data:`DIRECTIONS`' order: the stop probability
        (:attr:`Direction.priced`) and the median off seconds the planner
        prices a switch by. No off time unless the direction's latch is on,
        nor while every stop's was censored."""
        ds: Direction = self.directions[DIRECTIONS[0]]
        sd: Direction = self.directions[DIRECTIONS[1]]
        offs = [(d.median_off_s or 0.0) if d.usable else 0.0 for d in (ds, sd)]
        return (ds.priced, sd.priced), (offs[0], offs[1])

    def unlatched(self) -> tuple[bool, bool]:
        """Per direction, whether its latch is off: priced, never leg-moving."""
        return not self.directions[DIRECTIONS[0]].usable, not self.directions[DIRECTIONS[1]].usable

    def split(self) -> duty_legs.LegRule:
        """The leg rule a both step is served by: ``duty_legs.leg_rule`` of
        :meth:`planner_pairs` and :meth:`unlatched`, what the planner prices,
        so planner and arbiter read one rule. It moves on the latches only: an
        unlatched direction's shrunk estimate is priced and masked, so
        evidence accruing faster on one set-point unit than another moves
        nothing here until a latch moves. With no latch on this is
        ``duty_legs.DEFAULT_RULE``: hot water first for its share."""
        return duty_legs.leg_rule(*self.planner_pairs(), self.unlatched())

    def config_fields(self) -> dict[str, tuple[Any, Any]]:
        """The ``OptimizationConfig`` fields of :meth:`planner_pairs` and :meth:`unlatched`."""
        stops, off_s = self.planner_pairs()
        return {"duty_switch_stop_probability": stops, "duty_switch_off_seconds": off_s,
                "duty_switch_unlatched": self.unlatched()}

    def stored_record(self) -> dict[str, Any]:
        """The directions, and the approach once it holds anything (an older record reads as before)."""
        record: dict[str, Any] = {"directions": {name: d.stored_row() for name, d in self.directions.items()}}
        if not self.approach.empty:
            record["dhw_approach"] = self.approach.stored()
        return record

    @classmethod
    def from_record(cls, data: Any) -> "DutySwitchLearner":
        """The stored learner, or an empty one on any invalid shape or bound.

        ``QuarantiningStore`` scrubs a poisoned leaf to a default and does not
        reject, so a record is whole or it is not read: a half-kept row would
        be evidence nobody observed.
        """
        try:
            rows = data["directions"]
            if not isinstance(rows, dict) or set(rows) != set(DIRECTIONS):
                raise ValueError("directions")
            approach = dhw_approach.Approach.from_stored(data.get("dhw_approach"))
            return cls({name: Direction.from_row(rows[name]) for name in DIRECTIONS}, approach=approach)
        except (TypeError, KeyError, ValueError, OverflowError):
            return cls()


# -- the Home Assistant edge: subscription, store, per-coordinator record -----

@dataclass
class _Record:
    """One pump's learner, its running signal and store."""

    hass: Any
    store: Any
    learner: DutySwitchLearner = field(default_factory=DutySwitchLearner)
    signal: running_signal.Signal = field(default_factory=running_signal.Signal)
    loaded: bool = False
    dirty: bool = False
    #: The both step whose legs were decided, and the legs, latched so
    #: neither the tick nor a re-solve inside the step flips them.
    order: tuple[datetime, duty_legs.Legs] | None = None
    #: Whether the compressor ran as the last scheduled solve started (:func:`running_now`).
    solved_running: bool = False
    #: Whether a hot-water charge ran as it started (:func:`solve_fields`); none solved yet keeps the default.
    solved_charge: bool = True
    #: The landed mode the pump is in, since when, and the mode before it: the
    #: one record of mode legs (R11-OWNER-MODE-LEGS), heard from every landed
    #: mode write and kept in memory only, so a restart holds nothing.
    leg: tuple[Any, datetime, Any] | None = None
    #: Whether :attr:`leg` keeps a duty the actual-duty role observed under
    #: way (:func:`_kept_leg`): it then holds only while that role reads it.
    leg_observed: bool = False
    #: Whether :attr:`leg` is heating the frost hold began and neither the plan nor a person has asked for since
    #: (:func:`note_asked`): :func:`_kept_leg` gives it no shortest run.
    leg_frost: bool = False
    #: The observed duty and its start a pass's :func:`_kept_leg` kept, and
    #: that pass's time: what :func:`note_mode_write` records a write of it by.
    observed_keep: tuple[str, datetime, datetime] | None = None
    #: The pass whose :func:`_kept_leg` last kept heating against the plan's hot water (``flow_anchor.asked_kw``).
    kept_at: datetime | None = None
    #: The hot-water level of the plan's charge last served, kW, and that pass's time (:func:`carried`).
    charge_kw: tuple[float, datetime] | None = None
    #: The leg code the last solve started in (:func:`planner_fields`): its
    #: plan's step 0 has that on its left, for the arbiter as for the planner.
    solve_before: int = duty_legs.IDLE
    #: Whether the compressor read settled stopped as that solve started: its step 0 is entered from a stop.
    solve_stopped: bool = False
    #: The open hot-water approach episode (memory only: a restart drops it),
    #: the approach latched at the last solve, and the
    #: hot-water minimum it served.
    approach_ep: dhw_approach.Episode | None = None
    approach_min: float = 0.0
    served_dhw_min: float = 0.0
    combi: bool = False
    #: Written by :func:`note_charge`, memory only. Whether the planned hot-water run being served is one the pump makes
    #: (``None``: no run), and the plan step it was judged on. Whether a charge runs (``None`` outside Control), and the
    #: tank's highest reading in it, °C.
    run_open: bool | None = None
    run_step: datetime | None = None
    charge: bool | None = None
    charge_peak_c: float | None = None

    def drop_episodes(self) -> None:
        """Drop the open switch and approach episodes uncounted."""
        self.learner.episode = self.approach_ep = None

    def feed(self, edge: tuple[datetime, bool | None] | None) -> None:
        """Hand a confirmed edge, if any, to the learner."""
        if edge is not None:
            self.dirty = self.learner.edge(*edge) or self.dirty


_RECORDS: WeakKeyDictionary[Any, _Record] = WeakKeyDictionary()


def record_for(coord: Any) -> _Record:
    """The pump's record, made on first use; one config entry is one pump."""
    rec = _RECORDS.get(coord)
    if rec is None:
        rec = _RECORDS[coord] = _Record(coord.hass, QuarantiningStore(
            coord.hass, STORE_VERSION, f"{DOMAIN}_{coord.entry.entry_id}_duty_switch"),
            signal=running_signal.signal_for(coord))
    return rec


def attach(rec: _Record) -> None:
    """Hear the running signal's confirmed edges from now on; idempotent."""
    running_signal.subscribe(rec.signal, rec.feed)


def detach(coord: Any) -> None:
    """Stop hearing the edges; an open episode is dropped uncounted. The signal is the module's."""
    rec = _RECORDS.get(coord)
    if rec is not None:
        running_signal.unsubscribe(rec.signal, rec.feed)
        rec.drop_episodes()


def note_mode_write(rec: _Record, when: datetime, old: Any, new: Any, ctx: SwitchContext) -> None:
    """The arbiter's mode write landed: a new leg if the mode moved. A report before the load is learned from by nothing.

    A write of the duty this pass's :func:`_kept_leg` kept from the
    actual-duty role starts its leg at the observed start, with no mode
    before it, and opens no learner episode, nor a hot-water approach one.
    """
    keep, rec.observed_keep = rec.observed_keep, None
    seen = keep[1] if keep is not None and keep[2] == when and pump_mode.SINGLE_DUTY.get(new) == keep[0] else None
    entering = new == pump_mode.MODE_DHW and (rec.leg is None or rec.leg[0] != new) and seen is None
    if rec.leg is None or rec.leg[0] != new:
        rec.leg = (new, when, old if rec.leg is None else rec.leg[0]) if seen is None else (new, seen, None)
        rec.leg_observed, rec.leg_frost = seen is not None, ctx.frost_held
    if not rec.loaded:
        return
    _approach_write(rec, when, new, entering, ctx)
    running = running_signal.running_now(rec.signal) is True
    rec.dirty = rec.learner.mode_write(when, old, new, running, ctx, opens=seen is None) or rec.dirty


def note_asked(rec: _Record, served: str | None, frost_held: bool) -> None:
    """This pass serves ``served``: heating with no frost hold is the plan's or a person's from here on."""
    if served == "space" and not frost_held:
        rec.leg_frost = False


async def note_pass(rec: _Record, when: datetime, ctx: SwitchContext) -> None:
    """Each arbiter pass: load once, confirm a pending edge, judge the episode, save a change."""
    await _load(rec)
    running_signal.confirm(rec.signal, when)
    rec.dirty = rec.learner.note_pass(when, ctx, rec.signal.tracker.pending is not None) or rec.dirty
    _approach_pass(rec, when, ctx)
    if rec.dirty:
        await _persist(rec)


def _approach_write(rec: _Record, when: datetime, new: Any, entering: bool, ctx: SwitchContext) -> None:
    """A mode write leaving hot water books the open episode censored at its duration; entering it may open one.

    An episode opens with a hot-water minimum served (0 with the configured
    one off), nothing in :meth:`SwitchContext.approach_void`,
    and the supply read below the tank.
    """
    ep = rec.approach_ep
    if ep is not None and new != pump_mode.MODE_DHW:
        rec.approach_ep, minutes = None, utc_elapsed_seconds(when, ep.at) / 60.0
        if minutes >= 0.0:
            rec.learner.approach.book_leg(minutes, False, ep.from_stop, ep.served)
            rec.dirty = True
    if (entering and rec.served_dhw_min > 0.0 and not ctx.approach_void() and ctx.supply_c is not None
            and ctx.tank_c is not None and ctx.supply_c < ctx.tank_c):
        rec.approach_ep = dhw_approach.Episode(
            when, running_signal.running_now(rec.signal) is False, rec.served_dhw_min)


def _approach_pass(rec: _Record, when: datetime, ctx: SwitchContext) -> None:
    """Each pass: drop the open episode on a void, book it passed at the first comparison stamped after entry."""
    ep = rec.approach_ep
    if ep is None:
        return
    if ctx.approach_void():
        rec.approach_ep = None
        return
    minutes = dhw_approach.passed_minutes(ep, when, (ctx.supply_c, ctx.supply_age_min, ctx.supply_polls),
                                          (ctx.tank_c, ctx.tank_age_min, ctx.tank_polls))
    if minutes is not None:
        rec.approach_ep = None
        rec.learner.approach.book_leg(minutes, True, ep.from_stop, ep.served)
        rec.dirty = True


def approach_inputs(reader: Any) -> dict[str, Any]:
    """The :class:`SwitchContext` fields of the approach, read through ``reader`` (°C, #961).

    The tank is the configured hot-water probe.
    """
    supply, tank = reader.read(CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY), reader.read(CONF_DHW_TEMP_ENTITY)
    return {"supply_c": supply.ok_value, "supply_age_min": supply.age_minutes, "supply_polls": _polls(reader, supply),
            "tank_c": tank.ok_value, "tank_age_min": tank.age_minutes, "tank_polls": _polls(reader, tank)}


def _polls(reader: Any, reading: Any) -> bool:
    entity_id = reading.entity_id
    return entity_id is not None and source_polls(reader.hass, entity_id, reader.hass.states.get(entity_id))


async def _load(rec: _Record) -> None:
    """Read the stored learner once; a failed read starts it from nothing, in memory.

    The store surfaces the failure, and saves nothing over a document it could
    not read or a newer release wrote, so the stored learner waits for a restart.
    """
    if not rec.loaded:
        raw = await load_mapping(rec.store, "the duty-switch record")
        rec.learner, rec.loaded = DutySwitchLearner.from_record(raw), True


async def _persist(rec: _Record) -> None:
    if await save_held(
        rec.store, "the duty-switch record", lambda: rec.store.async_save(rec.learner.stored_record()),
    ):
        rec.dirty = False  # a failed save stays dirty: saved on the next pass


def learned_payload(rec: _Record) -> dict[str, Any] | None:
    """The learner for the weekly snapshot; ``None`` until it is read, or while it stands in for a record that
    could not be, when it holds nothing a restore may apply."""
    return rec.learner.stored_record() if rec.loaded and not rec.store.keeps_document() else None


def restore_learned(rec: _Record, raw: Any) -> None:
    """The learner as a snapshot held it; an episode open under the replaced one is dropped uncounted."""
    rec.drop_episodes()
    rec.learner, rec.loaded, rec.dirty = DutySwitchLearner.from_record(raw), True, True


async def async_load(rec: _Record) -> None:
    """Read the record at setup: a snapshot taken before the first pass holds it too."""
    await _load(rec)


async def async_save_record(rec: _Record) -> None:
    """Save a learner that was read; one never read would write an empty record over the stored one."""
    if rec.loaded:
        await _persist(rec)


def starts_attributes(coord: Any) -> dict[str, float]:
    """The compressor-starts sensor's duty-switch attributes; a pump never arbitrated reads empty."""
    rec = _RECORDS.get(coord)
    return (rec.learner if rec is not None else DutySwitchLearner()).published(dt_util.now())


_LEG_CODE = {pump_mode.MODE_HEAT: duty_legs.SPACE, pump_mode.MODE_DHW: duty_legs.DHW}


def leg_rule(rec: _Record, cfg: Any) -> duty_legs.LegRule:
    """The rule a pass serves legs by: :meth:`DutySwitchLearner.split`, or
    ``duty_legs.DEFAULT_RULE`` while the record is not loaded (as before the
    learner existed), with the entry's minimum legs and the last solve's left
    neighbour, so arbiter and planner read one rule."""
    split = rec.learner.split() if rec.loaded else duty_legs.DEFAULT_RULE
    return duty_legs.entry_rule(split, cfg, rec.solve_before, rec.solve_stopped, rec.approach_min)


def _plan_legs(result: Any, rule: duty_legs.LegRule, step_min: float) -> tuple[duty_legs.Legs, ...]:
    """Every step's legs of the plan, the hot-water plan padded with zeros to the space one's length."""
    space = list(result.power_schedule or [])
    dhw = (list(getattr(result, "dhw_power_schedule", None) or []) + [0.0] * len(space))[:len(space)]
    return duty_legs.plan_legs(space, dhw, getattr(result, "duty_floor_kw", None), rule, step_min)


def _level_rule(rec: _Record | None, cfg: Any) -> duty_legs.LegRule:
    if cfg is None:
        return duty_legs.DEFAULT_RULE
    return leg_rule(rec, cfg) if rec is not None else duty_legs.entry_rule(duty_legs.DEFAULT_RULE, cfg, duty_legs.IDLE, False)


def _step_order(result: Any, i: int, rec: _Record | None, legs: tuple[Any, ...]) -> Any:
    stamps = getattr(result, "timestamps", None) or ()
    if rec is not None and rec.loaded and i < len(stamps) and rec.order is not None and rec.order[0] == stamps[i]:
        return rec.order[1]
    return legs[i]


def heating_level_kw(result: Any, i: int, rec: _Record | None = None, cfg: Any = None) -> float | None:
    """The level step ``i``'s heating leg runs at, kW: ``space + dhw`` on a split two-leg step (#4654, #4656),
    matching ``duty_legs.delivered_space`` and ``heat_price.space_heat_cops``; else ``space`` (``None`` if absent)."""
    legs = _plan_legs(result, _level_rule(rec, cfg), PLAN_STEP_MINUTES)
    if i >= len(legs):
        return None
    s = finite_float(result.power_schedule[i])
    dhw = getattr(result, "dhw_power_schedule", None) or ()
    w = finite_float(dhw[i]) if i < len(dhw) else None
    floor = getattr(result, "duty_floor_kw", None)
    if s is not None and w is not None and len(_step_order(result, i, rec, legs)) == 2:
        if planned_draw_runs(s, modulation_floor=floor) and planned_draw_runs(w, modulation_floor=floor):
            return s + w
    return s


def served_leg(rec: _Record, result: Any, i: int, duty: str | None, now: datetime, cfg: Any,
               step_min: float, observed: tuple[str, datetime | None] | None = None) -> str | None:
    """The duty plan step ``i`` of ``result`` serves at ``now``, ``duty`` being the step's.

    A both step serves its first leg for that leg's minutes, then its last,
    the legs being ``duty_legs.plan_legs`` under :func:`leg_rule`, decided
    once per step of ``step_min`` minutes (a record not loaded latches
    nothing). Then the minimum legs (:func:`_kept_leg`) may keep the leg the
    pump is in, ``observed`` being the actual-duty role's duty and its start.
    """
    start, rule = result.timestamps[i], leg_rule(rec, cfg)
    legs = _plan_legs(result, rule, step_min)
    if duty == "both" and rec.loaded and (rec.order is None or rec.order[0] != start):
        rec.order = (start, legs[i])
    if rec.order is not None and rec.order[0] == start:
        legs = (*legs[:i], rec.order[1], *legs[i + 1:])
    if duty == "both":
        duty = legs[i][0][0] if utc_elapsed_seconds(now, start) < legs[i][0][1] * 60.0 else legs[i][-1][0]
    shut = duty == "space" and _room_kw(result, i) == 0.0  # a limit or an order ends hot water, its minimum leg with it
    served = duty if shut else _kept_leg(rec, duty, now, rule, legs[i:], start, observed)
    if served == "dhw":
        planned = sum((getattr(result, "dhw_power_schedule", None) or [])[i:i + 1])  # 0 where a minimum leg keeps the charge
        rec.charge_kw = (planned or (rec.charge_kw or (0.0, now))[0], now)
    return served


def _room_kw(plan: Any, i: int) -> float | None:
    """The most hot water may draw in step ``i`` under the bounds ``plan`` was solved with, kW; ``None`` with none given."""
    room = getattr(plan, "dhw_room_kw", None) or ()
    return float(room[i]) if i < len(room) else None


def _going_kw(rec: _Record, plan: Any, i: int) -> float:
    """The level the charge ``rec`` is in may go on at in step ``i`` of ``plan``, kW: its own, within the step's room; 0 with none."""
    if rec.leg is None or rec.charge_kw is None or pump_mode.SINGLE_DUTY.get(rec.leg[0]) != "dhw" or rec.charge_kw[1] < rec.leg[1]:
        return 0.0
    return min(rec.charge_kw[0], _room_kw(plan, i) or 0.0)


def carried(rec: _Record, plan: Any, now: datetime, cfg: Any) -> Any:
    """``plan`` with the charge that runs kept on through an idle step until its shortest run is over (#5079); else itself.

    What the minimum leg is to a step planned as heating, for a plan that went idle under a charge: every reader of the
    control's inputs, mode, set-points and supply alike, sees the charge. Only a charge the plan started is carried:
    one a boost or a cycle entered ends with it. Nor is one carried past a limit or an order: it draws no more than the
    step's own bounds leave hot water (:func:`_room_kw`), and ends where they leave none, or are not known.
    """
    i = None if plan is None else plan_step_index(plan, now)
    if i is None or rec.leg is None or not (kw := _going_kw(rec, plan, i)):
        return plan
    dhw = list(plan.dhw_power_schedule or ())
    if i >= len(dhw) or not 0.0 <= utc_elapsed_seconds(now, rec.leg[1]) < leg_rule(rec, cfg).dhw_min * 60.0 or plan_step_runs(plan, i):
        return plan
    kept = copy.copy(plan)
    kept.dhw_power_schedule = [*dhw[:i], kw, *dhw[i + 1:]]
    if runs := list(getattr(plan, "heat_pump_on_schedule", None) or ()):
        kept.heat_pump_on_schedule = [*runs[:i], True, *runs[i + 1:]]
    return kept


def served_plan(rec: _Record, plan: Any, now: datetime) -> Any:
    """``plan`` without the hot-water run a pass judged closed (:func:`note_charge`), from the step judged to the run's end.

    Draw and on-flag go together: the supply reads the flag, and either half left alone switches the pump on for
    nothing (#5083). A step whose space draw runs the pump by itself keeps its flag. Only read here, never judged: a
    step no pass has judged yet stands as booked.
    """
    i = None if plan is None or rec.run_open is not False else plan_step_index(plan, now)
    if i is None or plan.timestamps[i] != rec.run_step:
        return plan
    served, dhw, floor = copy.copy(plan), list(plan.dhw_power_schedule or ()), getattr(plan, "duty_floor_kw", None)
    served.dhw_power_schedule = kept = dhw_start.without_run(dhw, i)
    if runs := list(getattr(plan, "heat_pump_on_schedule", None) or ()):
        served.heat_pump_on_schedule = [
            on and (k >= len(dhw) or kept[k] == dhw[k] or planned_draw_runs(plan.power_schedule[k], modulation_floor=floor))
            for k, on in enumerate(runs)]
    return served


def plans(rec: _Record, plan: Any, now: datetime, cfg: Any, blocked: bool = False) -> dict[str, Any]:
    """The plan every reader of the control's inputs takes, and the one it was ``booked`` as: :func:`carried`, then :func:`served_plan`.

    ``blocked`` is a person's block of hot water, which no plan sees: nothing is carried past it. Built with every
    snapshot, so a record with neither a leg to carry nor a closed run asks neither.
    """
    booked = plan if blocked or rec.leg is None else carried(rec, plan, now, cfg)
    return {"plan": booked if rec.run_open is not False else served_plan(rec, booked, now), "booked": booked}


def _kept_leg(rec: _Record, wanted: str | None, now: datetime, rule: duty_legs.LegRule,
              legs: tuple[duty_legs.Legs, ...], start: datetime,
              observed: tuple[str, datetime | None] | None = None) -> str | None:
    """``wanted``, or the single duty the pump is in while the minimum legs keep it.

    A hot-water leg is kept while younger than ``rule.dhw_min``, and a heating
    leg entered from hot water while younger than ``rule.heat_min``, unless it
    is the frost hold's alone (:attr:`_Record.leg_frost`). Nor is the leg left
    for a duty the plan (``legs``, from the step starting at ``start``) gives
    less than that duty's minimum, within
    ``duty_legs.LEG_TOLERANCE_MINUTES`` (:func:`_planned_minutes`). Hot water the
    plan made long enough is entered however late the plan or the pass came:
    its minimum carries it into the next step (#5079). A minimum of 0 keeps
    nothing. Only a single duty is kept or entered: idle, both and the
    baseline pass through, and a leg whose age is unknowable (a stamp ahead
    of now) holds nothing. The leg is :func:`_current_leg`'s; one it takes
    from ``observed`` is marked on ``rec`` when kept (:func:`note_mode_write`).
    """
    leg = _current_leg(rec, now, observed)
    if leg is None or wanted not in ("space", "dhw") or leg[0] == wanted:
        return wanted
    current, since, previous, seen = leg
    age_min = utc_elapsed_seconds(now, since) / 60.0
    keep = rule.dhw_min if current == "dhw" else rule.heat_min if previous == pump_mode.MODE_DHW and not rec.leg_frost else 0.0
    need = rule.dhw_min if wanted == "dhw" else rule.heat_min
    if 0.0 <= age_min < keep or duty_legs.short_of(_planned_minutes(legs, start, now, wanted), need):
        rec.observed_keep = (current, since, now) if seen else None
        rec.kept_at = now if current == "space" else None
        return current
    return wanted


def _current_leg(rec: _Record, now: datetime, observed: tuple[str, datetime | None] | None
                 ) -> tuple[str, datetime, Any, bool] | None:
    """The leg the minimum legs judge: duty, start, mode before it, whether taken from ``observed``.

    The written single-duty leg first; one kept from the actual-duty role
    ends once the role reads another duty or idle (a defrost, or no reading,
    leaves it to its age). With no single duty written, the observed
    ``space`` or ``dhw`` from its start, with no mode before it; a start
    ahead of now is no observation.
    """
    duty, since = observed if observed is not None else (None, None)
    leg = rec.leg
    current = None if leg is None else pump_mode.SINGLE_DUTY.get(leg[0])
    if leg is not None and current is not None:
        released = rec.leg_observed and duty not in (current, "defrost", None)
        return None if released else (current, leg[1], leg[2], False)
    if duty not in ("space", "dhw") or since is None or utc_elapsed_seconds(now, since) < 0.0:
        return None
    return duty, since, None, True


def _planned_minutes(legs: tuple[duty_legs.Legs, ...], start: datetime, now: datetime, duty: str) -> float:
    """Minutes the plan gives the run of ``duty`` covering ``now``, idle continuing it; 0 with none, unbounded past the plan's end.

    Hot water is read whole, from ``start`` where ``legs`` begin, however late a cold tank or a slow solve came (#5079).
    Heating with hot water after it is read by what is left, a pass up to a minute late allowed (#4401):
    a few minutes of it in between would make two charges of one.
    """
    elapsed, at, begun = utc_elapsed_seconds(now, start) / 60.0, 0.0, None
    for leg, minutes in (leg for step in legs for leg in step):
        if leg in (duty, "idle"):
            begun = at if begun is None else begun
        elif at + minutes > elapsed:
            begun = max(begun, elapsed - 1.0) if begun is not None and duty == "space" else begun
            return 0.0 if at <= elapsed or begun is None else at - begun
        else:
            begun = None
        at += minutes
    return math.inf


def running_now(rec: _Record, action: Any) -> bool:
    """Whether the compressor runs as a scheduled solve starts, for the plan's start count.

    The running signal's settled class with no change pending
    (:func:`running_signal.running_now`); otherwise the executing step's
    planned draw (``action``, the coordinator's current one) by the plan's
    own running rule. Never the
    start counter, which follows one sample per interval. The record keeps
    the reading (``solved_running``) for a solve compared against that plan:
    a what-if's start count stands beside the live plan's on the card, and
    read afresh, a compressor that started in between would move it by one.
    """
    running = running_signal.running_now(rec.signal)
    if running is None:
        running = planned_draw_runs(float(action.get("power", 0.0)), float(action.get("dhw_power", 0.0)))
    rec.solved_running = running
    return running


def _step_fresh(run_step: datetime | None, step: datetime | None) -> bool:
    return (run_step is not None and step is not None
            and 0.0 <= utc_elapsed_seconds(step, run_step) <= PLAN_STEP_MINUTES * 60.0)


def _update_run_open(rec: _Record, tank: float | None, below_c: float | None, read: bool,
                     step: datetime | None, hold_at: datetime | None) -> None:
    if hold_at is not None:
        if rec.run_open is False or (rec.run_open is True and not _step_fresh(rec.run_step, hold_at)):
            rec.run_open = rec.run_step = None
        return
    if rec.run_open is None or step != rec.run_step:
        rec.run_open = None if step is None else dhw_start.charge_open(rec.run_open is True, tank, below_c, read)
    rec.run_step = step


def note_charge(rec: _Record, reader: Any, entities: Any, combi: bool, off: bool,
                below_c: float | None, top_c: float, step: datetime | None, *, hold_at: datetime | None = None) -> None:
    """Write the one flag a charge runs by, and whether the run the plan asks for on ``step`` (``None``: asks for none) is open.

    The pump's own report decides: the actual-duty role, then the hot-water climate, then :func:`_class_charge`.
    With none, its thermostat rule does (``dhw_start.charge_lasts``); where the tank or ``below_c`` is unread, the plan's
    own run is taken as a charge. ``state.dhw_temperature`` is no reading: with no probe it carries the plan's trajectory
    (``coordinator.tank_levels``). A run is judged once per step, as the plan books the other steps' heat to the house.
    With ``hold_at`` (boost or disinfection), a closed latch or a stale/ahead open run clears rather than opening anew.
    """
    keys = (CONF_DHW_TEMP_ENTITY, *((CONF_BUFFER_TANK_TEMP_ENTITY,) if combi else ()))
    tank = next((r.value for r in map(reader.read, keys) if r.ok), None)
    duty = pump_signals.read_duty(reader)[0]
    read = duty == "dhw" if duty in ("dhw", "space", "idle") else read_dhw_running(rec.hass, entities["dhw_setpoint"])
    read = _class_charge(rec, entities["mode"], off) if read is None else read
    if read is None:
        read = _fallback_charge(rec, tank, below_c, top_c, step)
    rec.charge = read
    rec.charge_peak_c = max(tank, rec.charge_peak_c or tank) if read and tank is not None else None
    _update_run_open(rec, tank, below_c, read, step, hold_at)


def _fallback_charge(rec: _Record, tank: float | None, below_c: float | None, top_c: float,
                     step: datetime | None) -> bool:
    """Whether a charge runs without a pump report: the plan's own run when tank or ``below_c`` is unread,
    else ``dhw_start.charge_lasts``."""
    if tank is None or below_c is None:
        return step is not None and (step != rec.run_step or rec.run_open is not False)
    return dhw_start.charge_lasts(rec.charge_peak_c, tank, below_c, top_c)


def _class_charge(rec: _Record, mode_id: str | None, off: bool) -> bool | None:
    """The compressor's class with the mode select: no charge on a pump ``off``, stopped or in a mode
    without hot water; one on a running pump whose own reading is hot water only; else ``None``."""
    pending, running = rec.signal.tracker.pending, running_signal.running_now(rec.signal)
    running = pending[0] if pending is not None else running
    mode = pump_mode.capability(getattr(rec.hass.states.get(mode_id) if mode_id else None, "state", None))
    if off or running is False or (mode.known and not mode.dhw):
        return False
    return True if running and mode.known and not mode.space_heat and reads_back(rec.hass, mode_id) else None


def drop_run(rec: _Record, control: bool) -> None:
    """Forget the run and the charge where no Control pass judges them."""
    if not control:
        rec.run_open = rec.run_step = rec.charge = rec.charge_peak_c = None


def solve_fields(rec: _Record, state: Any, signals: Any, action: Any,
                 observed: tuple[str, datetime | None] | None = None) -> dict[str, Any]:
    """A scheduled solve's ``SolveInputs`` fields ``state``, with its charge flag, and
    ``compressor_running`` (:func:`running_now`); the record keeps both.

    Under Control the flag is :func:`note_charge`'s. Elsewhere no pass writes
    one, and it is ``pump_signals.with_dhw_under_way``'s on the newest
    reading, where a change pending is the class it changes to. So a stop not
    yet held the debounce ends the charge, though the start count keeps the
    planned draw. With no class read (none configured, unavailable, the
    element's draw, or before the first edge) the flag reads
    :func:`running_now`'s planned draw. A hot-water leg then keeps its first
    step's charge, which no reading can tell from one refused. ``observed``
    is the actual-duty role's duty and start (``pump_signals.observed_duty``);
    its duty decides where the role reads one.
    """
    if rec.run_open is False:
        action = {**action, "dhw_power": 0.0}  # a run the arbiter does not serve draws nothing
    running = running_now(rec, action)
    if rec.charge is None:
        pending = rec.signal.tracker.pending
        newest = running if pending is None or pending[0] is None else pending[0]
        state = pump_signals.with_dhw_under_way(state, signals, newest, action, observed[0] if observed else None)
    else:
        state = replace(state, dhw_charge_under_way=rec.charge)
    rec.solved_charge = state.dhw_charge_under_way
    return {"state": state, "compressor_running": running}


def solved_fields(rec: Any, state: Any) -> dict[str, Any]:
    """A what-if's ``state`` (a copy) and ``compressor_running``: the last scheduled solve's (:func:`solve_fields`).

    Its start count and kept first-step charge stand beside that plan's on the
    card, so both are read as that solve read them, never afresh.
    """
    return {"state": replace(state, dhw_charge_under_way=rec.solved_charge), "compressor_running": rec.solved_running}


def planner_fields(coord: Any, cfg: Any) -> dict[str, Any]:
    """The ``OptimizationConfig`` fields a solve prices duty switches and serves legs by (:func:`_fields`)."""
    return _fields(_RECORDS.get(coord), cfg)


def _fields(rec: _Record | None, cfg: Any) -> dict[str, Any]:
    """The pump's pairs, unlatched mask and minimum legs; a pump never arbitrated reads zero pairs and starts idle.

    The leg the pump is in is kept as the solve's left neighbour
    (``solve_before``), and whether the compressor reads settled stopped
    (``solve_stopped``; an unknown or pending class is not), which the
    arbiter's :func:`leg_rule` reads back.
    """
    fields: dict[str, Any] = (rec.learner if rec is not None else DutySwitchLearner()).config_fields()
    before = duty_legs.IDLE if rec is None or rec.leg is None else _LEG_CODE.get(rec.leg[0], duty_legs.IDLE)
    stopped = rec is not None and running_signal.running_now(rec.signal) is False
    approach = 0.0 if rec is None else rec.learner.approach.minutes
    if rec is not None:
        rec.solve_before, rec.solve_stopped, rec.approach_min = before, stopped, approach
        rec.served_dhw_min = duty_legs.entry_rule(duty_legs.DEFAULT_RULE, cfg, before, stopped, approach).dhw_min
    return {**fields, "mode_leg_heat_min_minutes": cfg.mode_leg_heat_min_minutes,
            "mode_leg_dhw_min_minutes": cfg.mode_leg_dhw_min_minutes, "duty_leg_before": before,
            "duty_leg_stopped": stopped, "dhw_approach_minutes": approach}

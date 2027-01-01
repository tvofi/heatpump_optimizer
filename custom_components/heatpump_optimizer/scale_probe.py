"""Whether the pump's draw answers the HEAT it is asked for, found out by experiment.

Without a heat reading the COP learner reads metered over asked power, and that
is an efficiency only where the draw follows the heat ask: a pump that sets its
own power, or draws the electrical power it is asked for, would walk the COP
scale to a clamp (owner ruling D4, #5133). The learner moves the scale itself
and looks whether the draw answers: ``ScaleDither`` is the experiment,
``ScaleProbe`` one question and its verdict, and ``HeatAsk`` asks it of space
heating and of hot water apart, on the one scale they share. A pump may answer
in the one and run its own programme in the other.
"""
from __future__ import annotations

import math
import random
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Deque, Sequence

import numpy as np

from .const import COP_SCALE_MAX, COP_SCALE_MIN, finite_float
from .draw_range import (
    ASK_FOLLOWS,
    ASK_IGNORED,
    ASK_PENDING,
    ASK_UNOBTAINABLE,
    FOLLOW_ASK_SPAN,
    FOLLOW_SLOPE_MIN,
    MIN_SAMPLES,
    WINDOW,
    DrawRange,
    ask_evidence,
    asks_state,
)
from .drift import utc_elapsed_seconds

#: How long an interval waits in ``accuracy.MeasuredCop.held`` for that evidence, where
#: the heat is measured, before it is judged without it: the span of
#: ``draw_range.WINDOW``, a week of the default cycle. Elsewhere the longest a
#: dither pair or a parked probe waits.
COP_HOLD_HORIZON_S = 7 * 86400.0
#: How many standard errors of the mean pair contrast ``ScaleDither.verdict``
#: keeps between that mean and ``draw_range.FOLLOW_SLOPE_MIN`` before it
#: decides. It looks after every pair, so the bound prices repeated looks: a
#: draw swinging on its own across the pairs reads either way only by a
#: three-sigma run of the coin.
FOLLOW_BOUND_Z = 3.0
#: The fewest pairs ``ScaleDither.verdict`` decides on where the draw follows
#: the electrical ask: metered over asked scatters by the meter alone there.
FOLLOW_MIN_PAIRS = 8


def student_bound(z: float, dof: int) -> float:
    """``z`` standard errors, widened for a deviation estimated on ``dof`` degrees of
    freedom: Student's t at the same probability, its expansion to ``1/dof**2``, which
    at 3 and 7 reads 4.42 for 4.53."""
    return z + (z ** 3 + z) / (4.0 * dof) + (5.0 * z ** 5 + 16.0 * z ** 3 + 3.0 * z) / (96.0 * dof ** 2)


#: The seed of ``ScaleDither.coin``: any fixed one. The coin has to be
#: independent of the draw, not secret, and a fixed seed re-measures alike.
DITHER_SEED = 3662
#: How many probes in a row :meth:`ScaleProbe.reset` may end with no pair
#: read before the next one parks on its first row (``ScaleProbe.voided``):
#: a plan that re-prices its ask against the dithered scale spans the window
#: by the dither's own step, the evidence turns obtainable and resets the
#: probe, and the asks go flat again, without end (carry 6 of
#: R11-OUTSIDE-SELF-SETTING-PUMP; BLOCKED.md departure B1).
PROBE_VOID_CAP = 3


@dataclass(frozen=True)
class CopInterval:
    """One interval as the COP fold's tail reads it, and what it was read against.

    What ``accuracy.MeasuredCop.judge_ratio`` judges, and what it holds when the
    judgement must wait: the plan's ask and the metered draw, the reference
    ``ThermalLearning._cop_reference`` returned, the COP scale the ask was
    priced at, and when. A held interval folds later against ``cop_scale``,
    never the scale of the day it is released: its draw was a reading of the
    plan that scale priced.
    """

    asked_kw: float
    drawn_kw: float
    reference: tuple[float | None, bool, float | None]
    cop_scale: float
    at: datetime
    #: Whether it made hot water; None: as the curve of ``reference`` says.
    made_dhw: bool | None = None

    @property
    def hot(self) -> bool:
        """Whether the interval made hot water, not space heat."""
        return self.reference[1] if self.made_dhw is None else self.made_dhw

    @property
    def ratio(self) -> float:
        """Metered over asked."""
        return float(self.drawn_kw) / max(self.asked_kw, 1e-6)

    @property
    def heat_ask_kw(self) -> float:
        """The heat the plan asked for: the ask at the scale that priced it."""
        return float(self.asked_kw) * float(self.cop_scale)


@dataclass
class ScaleDither:
    """A randomized two-level experiment on the COP scale: does the draw answer it?

    Under flat asks the heat ask (``CopInterval.heat_ask_kw``) moves only as
    the scale does, and a scale folded from the draw is the draw's own past,
    so no statistic on such rows tells a draw that follows from one that
    swings on its own (fix review 1 of #3662). Here the learner moves the
    scale itself: rows come in pairs, one at each of :meth:`levels`, in an
    order ``coin`` draws per pair. A pair's contrast is the change of log
    drawn between its rows over ``log FOLLOW_ASK_SPAN``, signed by the coin:
    1 for a draw that follows the heat ask, 0 on average for one that does
    not, whatever its own period, because the coin did not see it.

    A slot is one row of a pair: (pair number, coin, second of its pair).
    :meth:`step` hands out the slot each next interval runs under and
    :meth:`take` takes the row that interval produced, one cycle later. The
    step cannot wait for that row, so it hands out the slot after the one
    running; where the running slot's row turns out not to have been read, the
    step hands the missed slot out again and holds it until a row is read
    under it (``holding``): a read cycle that admits no row stretches the pair
    instead of voiding it (BLOCKED.md departure A, approved by the
    orchestrator's ruling on handoff-wip/r11-outside-self-setting-pump-p2).
    """

    coin: random.Random = field(default_factory=lambda: random.Random(DITHER_SEED))
    #: One per completed pair, oldest first.
    contrasts: list[float] = field(default_factory=list)
    #: Rows read since the last :meth:`clear`, in a pair or not.
    rows: int = 0
    #: The pair in flight, (number, coin); None: none, the scale waits at the
    #: base until a row is read.
    pair: tuple[int, int] | None = None
    #: The pair's first row, awaiting its second.
    first: CopInterval | None = None
    #: When the pair in flight began: its start, or the row that completed the one before.
    since: datetime | None = None
    #: The coin of the pair after it, drawn once that pair's first slot is handed out ahead.
    after: int | None = None
    #: The slot of the interval the next row reads, and of the one running after it.
    reading: tuple[int, int, bool] | None = None
    ahead: tuple[int, int, bool] | None = None
    #: ``ahead`` re-runs a slot whose row was not read: hand it out until one is.
    holding: bool = False
    #: A row was read since the last :meth:`step`.
    admitted: bool = False

    def clear(self) -> None:
        """Forget every row and pair; the coin keeps its place."""
        self.contrasts, self.rows = [], 0
        self._void()

    def rest(self) -> None:
        """Stop for a while, its pairs kept: a scattered draw needs more of
        them than one window holds."""
        self.rows = 0
        self._void()

    def _void(self) -> None:
        """End the pair in flight: the scale waits at the base until a row is read."""
        self.pair = self.first = self.since = self.after = self.reading = self.ahead = None
        self.holding = self.admitted = False

    @staticmethod
    def levels(base: float) -> tuple[float, float]:
        """The two scales a pair runs at, low then high: ``FOLLOW_ASK_SPAN``
        apart, centred on ``base`` (+-7.2 %), or ``base`` and one full step
        to the open side where the centred pair would pass a clamp."""
        half = math.sqrt(FOLLOW_ASK_SPAN)
        if base / half < COP_SCALE_MIN:
            return base, base * FOLLOW_ASK_SPAN
        if base * half > COP_SCALE_MAX:
            return base / FOLLOW_ASK_SPAN, base
        return base / half, base * half

    def _want(self) -> tuple[int, int, bool] | None:
        """The slot the pair in flight still needs a row for."""
        return None if self.pair is None else (*self.pair, self.first is not None)

    def _next(self, slot: tuple[int, int, bool]) -> tuple[int, int, bool]:
        """The slot after ``slot``: its pair's second, or the next pair's first."""
        number, coin, second = slot
        if not second:
            return number, coin, True
        if self.after is None:
            self.after = self.coin.choice((-1, 1))
        return number + 1, self.after, False

    def step(self, base: float, read: bool, now: datetime) -> float:
        """The scale the next interval runs under.

        ``read``: no frozen or unread cycle came since the last step;
        otherwise the pair in flight is void and the scale waits at ``base``
        until a row is read again. So it is once the pair has run past
        ``COP_HOLD_HORIZON_S`` from its first row (from ``since``, before one
        is read, or an unknowable age). Else the slot after
        the one running, unless the running one is a slot handed out again
        because its first run read no row: that one is held.
        """
        admitted, self.admitted = self.admitted, False
        started = self.since if self.first is None else self.first.at
        if not read or (started is not None and not 0.0 <= utc_elapsed_seconds(now, started) <= COP_HOLD_HORIZON_S):
            self._void()
            return base
        if self.pair is None:
            if not admitted:
                return base
            self.pair, self.since = (0, self.coin.choice((-1, 1))), now
        number, coin = self.pair
        want, running = (number, coin, self.first is not None), self.ahead
        self.reading = running
        if running == want:
            self.ahead = want if self.holding else self._next(want)
        else:
            self.holding = running is not None and running == self._next(want)
            self.ahead = want
        coin, second = self.ahead[1:]
        return self.levels(base)[(coin > 0) != second]

    def take(self, row: CopInterval, draw_follows_ask: bool = False) -> None:
        """Take the row of the interval :meth:`step` set up a cycle ago.

        Only a row read under the slot the pair still needs counts towards
        it; any other (a slot handed out ahead of a row that was not read, or
        a held slot's second run) is a row and nothing more. A pair's second
        row adds its contrast, unless the heat asks of the two rows moved by
        less than ``FOLLOW_SLOPE_MIN`` of the step in the coin's direction: a
        plan that re-priced its ask against the dithered scale kept the heat
        ask flat, and there even a draw that follows would read under the
        threshold. Such a pair is void. Where the evidence says the draw
        follows the electrical ask (``draw_follows_ask``) no pair is: metered
        over asked stands in for the draw there. It moves with the scale where
        the pump delivers the heat asked and stands still where it only draws
        the power asked, however far the asks themselves moved.
        """
        self.rows, self.admitted = self.rows + 1, True
        if self.reading is None or self.reading != self._want():
            return
        number, coin, _ = self.reading
        first = self.first
        if first is None:
            self.first = row
            return
        self.pair, self.first, self.since = (number + 1, self.after if self.after is not None else self.coin.choice((-1, 1))), None, row.at
        self.after = None
        step = math.log(FOLLOW_ASK_SPAN)
        if draw_follows_ask:
            self.contrasts.append(coin * math.log(first.ratio / row.ratio) / step)
        elif coin * math.log(first.heat_ask_kw / row.heat_ask_kw) >= FOLLOW_SLOPE_MIN * step:
            self.contrasts.append(coin * math.log(first.drawn_kw / row.drawn_kw) / step)

    def verdict(self, draw_follows_ask: bool = False) -> str:
        """``ASK_FOLLOWS`` or ``ASK_IGNORED`` once ``MIN_SAMPLES`` rows stand
        in pairs and the mean contrast is ``FOLLOW_BOUND_Z`` standard errors
        clear of ``FOLLOW_SLOPE_MIN`` on that side; ``ASK_PENDING`` until then.
        Where ``draw_follows_ask`` ``FOLLOW_MIN_PAIRS`` do, at :func:`student_bound`'s."""
        pairs = len(self.contrasts)
        if pairs < (FOLLOW_MIN_PAIRS if draw_follows_ask else MIN_SAMPLES / 2):
            return ASK_PENDING
        mean = float(np.mean(self.contrasts))
        bound = (student_bound(FOLLOW_BOUND_Z, pairs - 1) if draw_follows_ask else FOLLOW_BOUND_Z) * float(np.std(self.contrasts, ddof=1)) / math.sqrt(len(self.contrasts))
        if mean - bound >= FOLLOW_SLOPE_MIN:
            return ASK_FOLLOWS
        return ASK_IGNORED if mean + bound <= FOLLOW_SLOPE_MIN else ASK_PENDING


@dataclass
class ScaleProbe:
    """Whether the draw follows the HEAT ask, ``asked_kw x cop_scale``, and
    the scale owed while that is being found out.

    ``dither`` is the experiment that tells them apart,
    around ``base``, the scale the first admitted row was priced at. While
    ``response`` is pending no admitted row folds (``MeasuredCop.judge_ratio``),
    so the scale moves only as the probe moves it: :meth:`owed_scale` is the
    scale it owes each cycle -- a dither level; ``base`` once it reads follows,
    after ``draw_range.WINDOW`` undecided rows (``parked_at``: no dither until
    ``COP_HOLD_HORIZON_S`` has passed) and on a :meth:`reset`; the configured
    scale once it reads ignored (``restore_due``). ``response`` persists, and
    ``base`` beside it while pending, and the finished pairs: a restart costs
    the pair in flight.

    A verdict is asked again after ``WINDOW`` more rows, when the draws that
    gave it are gone: a pump or its control may have been replaced. It stands
    meanwhile, and where the new question ends undecided.
    """

    #: ``ASK_PENDING``, then ``ASK_FOLLOWS`` or ``ASK_IGNORED`` once ``dither``
    #: judges it (:meth:`admit`); only :meth:`reset` clears it.
    response: str = ASK_PENDING
    dither: ScaleDither = field(default_factory=ScaleDither)
    #: The scale the probe dithers around and returns to; None: no probe runs.
    base: float | None = None
    #: The scale is owed the configured one: the draw ignores the heat ask, so
    #: every fold since configuration read a draw the scale did not move; or
    #: the probe's first row was read at a clamp, where the scale cannot span.
    restore_due: bool = False
    #: The probe re-seeded at a clamp since its last reset: once, so a
    #: configured scale at a clamp is probed from there instead of re-seeding forever.
    reseeded: bool = False
    #: The scale is owed this one, once: the base of a probe that read
    #: follows, or that a reset ended.
    owed: float | None = None
    #: When the probe stopped undecided; None while it runs.
    parked_at: datetime | None = None
    #: Probes a reset ended with no pair read, in a row (:meth:`reset`): at
    #: ``PROBE_VOID_CAP`` the next one parks on its first row. Not persisted.
    voided: int = 0
    #: The scale :meth:`owed_scale` last returned (None: none it still holds),
    #: and whether it returned one this cycle.
    level: float | None = None
    moved: bool = False
    #: Rows read since the verdict.
    since: int = 0

    @property
    def running(self) -> bool:
        """A question is being asked: the scale is the experiment's to move."""
        return self.base is not None and self.parked_at is None

    def admit(self, row: CopInterval, draw_follows_ask: bool = False, capped: bool = False) -> str:
        """Admit ``row``; the verdict after it (``draw_follows_ask``: :meth:`ScaleDither.take`'s).
        A ``capped`` row (``draw_range.near_top``) is read by no pair, which waits for one that can answer.

        A verdict keeps no row until it is asked again, nor does a restore
        not yet applied. The first row read at a clamp (``COP_SCALE_MIN``/``COP_SCALE_MAX``) is
        kept by none: the restore falls due and the probe starts from the
        configured scale, once per reset. Otherwise the first row's scale
        is the probe's ``base`` and ``dither`` reads every row. Its verdict
        ends the probe: follows owes ``base`` back, ignored makes the restore
        due. ``WINDOW`` rows with neither park it (``parked_at``), and a
        parked probe reads nothing; it goes on from the pairs it has.
        """
        if self.restore_due:
            return self.response
        if self.base is None:
            if self.response != ASK_PENDING:
                self.since += 1
                if self.since < WINDOW:
                    return self.response
                self.since = 0
                self.dither.clear()
            elif not self.reseeded and not COP_SCALE_MIN < row.cop_scale < COP_SCALE_MAX:
                self.reseeded = self.restore_due = True
                return ASK_PENDING
            self.base = float(row.cop_scale)
            if self.voided >= PROBE_VOID_CAP:
                self.parked_at = row.at
        if capped or self.parked_at is not None:
            return self.response
        self.dither.take(row, draw_follows_ask)
        verdict = self.dither.verdict(draw_follows_ask)
        if verdict == ASK_PENDING:
            if self.dither.rows < WINDOW:
                return self.response
            self.dither.rest()
            if self.response == ASK_PENDING:
                self.parked_at = row.at
            else:
                self.owed, self.base = self.base, None
            return self.response
        self.response = verdict
        if self.response == ASK_FOLLOWS:
            self.owed, self.base = self.base, None
        else:
            self.restore_due, self.base = True, None
        self.dither.clear()
        return self.response

    def owed_scale(self, configured: Callable[[], float], now: datetime, read: bool = True) -> float | None:
        """The COP scale the probe owes this cycle, or None: the scale stands.

        Called once on every cycle a scale may move (past the freeze gate),
        ahead of the cycle's own judgement. ``configured`` reads the configured
        scale, called only where a restore is due; a restore that re-seeds a pending
        probe makes it the probe's ``base``. Then, in order: a scale owed
        once (``owed``); nothing where no probe runs; ``base`` while the
        probe is parked, which re-arms once ``COP_HOLD_HORIZON_S`` has passed
        (or the wait is unknowable, ``parked_at`` ahead of ``now``); else the
        next dither level (``ScaleDither.step``; ``read``: no frozen or unread
        cycle came since). A scale already in force is not returned again
        (``level``); ``moved`` says one was.
        """
        want = self._owed(configured, now, read)
        self.dither.admitted = False  # read by the step alone, and only this cycle
        self.moved = want is not None and want != self.level
        self.level = want
        return want if self.moved else None

    def _owed(self, configured: Callable[[], float], now: datetime, read: bool) -> float | None:
        """:meth:`owed_scale`'s rule: the scale the probe wants in force, or None."""
        if self.restore_due:
            self.restore_due, self.owed, self.level = False, None, None
            scale = float(np.clip(configured(), COP_SCALE_MIN, COP_SCALE_MAX))
            if self.response == ASK_PENDING:
                self.base = scale
            return scale
        if self.owed is not None:
            want, self.owed, self.level = self.owed, None, None
            return want
        if self.base is None:
            return None
        if self.parked_at is not None:
            if 0.0 <= utc_elapsed_seconds(now, self.parked_at) <= COP_HOLD_HORIZON_S:
                return self.base
            self.parked_at, self.voided = None, 0
        return self.dither.step(self.base, read, now)

    def reset(self, measured_heat: bool) -> None:
        """The window's evidence, or measured heat, governs again: the verdict
        and the experiment clear, and a running probe's ``base`` falls owed.
        A due restore survives it, but not measured heat, whose folds are no ratio's.
        A running probe that read no pair counts towards ``PROBE_VOID_CAP``; one that read a pair clears the count."""
        if self.base is not None and self.parked_at is None:
            self.voided = 0 if self.dither.contrasts else self.voided + 1
        self.owed = self.base if self.owed is None else self.owed
        self.base = self.parked_at = None
        self.dither.clear()
        self.response, self.reseeded, self.since = ASK_PENDING, False, 0
        self.restore_due = self.restore_due and not measured_heat

    def as_dict(self) -> dict[str, Any]:
        """The verdict, a running probe's ``base``, and once there are any the
        rows since the verdict and the finished pairs. A scale still owed is
        the ``base`` to return to."""
        kept = {"scale_since": self.since, "scale_pairs": [round(c, 4) for c in self.dither.contrasts[-WINDOW:]]}
        base = self.base if self.owed is None else self.owed
        return {"scale_response": self.response, "scale_base": base, **{k: v for k, v in kept.items() if v}}

    @classmethod
    def from_dict(cls, raw: Any) -> ScaleProbe:
        """A stored verdict; absent or unreadable, pending.

        A stored ``ASK_IGNORED`` loads with the restore due, so a save between
        the latch and the restore it owes loses neither (restoring the
        configured scale twice is restoring it once). A stored ``base`` loads
        where it is a scale the clamps admit: the stored COP scale may be a
        dither level, and :meth:`owed_scale` returns to ``base`` on the first
        cycle. A pending question goes on from there with its pairs; one asked
        again under a standing verdict starts over.
        """
        probe = cls()
        if not isinstance(raw, dict):
            return probe
        response, base = raw.get("scale_response"), finite_float(raw.get("scale_base"))
        if isinstance(response, str) and response in (ASK_FOLLOWS, ASK_IGNORED):
            probe.response = response
        if base is not None and not COP_SCALE_MIN <= base <= COP_SCALE_MAX:
            base = None
        if probe.response == ASK_PENDING:
            probe.base, probe.dither.contrasts = base, _stored_reals(raw.get("scale_pairs"))
        else:
            probe.owed, probe.restore_due = base, base is None and probe.response == ASK_IGNORED
            probe.since = int(min(max(finite_float(raw.get("scale_since")) or 0.0, 0.0), WINDOW))
        return probe


def _stored_reals(raw: Any) -> list[float]:
    """A stored list of finite numbers; one unreadable entry drops the list."""
    values = [finite_float(v) for v in raw] if isinstance(raw, list) else []
    return [] if None in values else [float(v) for v in values if v is not None][-WINDOW:]


@dataclass
class HeatAsk:
    """The question asked of ``space`` heating and of ``hot_water`` apart, on one COP scale.

    One probe runs at a time: the scale is one, and a pair is two rows of one
    kind. While it runs no row of either kind folds (:attr:`busy`). The space
    draws' own evidence is the running-draw window's; hot water gives that none,
    so its rows are ``judged`` here by the same rule, and stored.
    """

    space: ScaleProbe = field(default_factory=ScaleProbe)
    hot_water: ScaleProbe = field(default_factory=ScaleProbe)
    #: The judged hot-water rows' ``(drawn, asked)``.
    judged: Deque[tuple[float, float]] = field(default_factory=lambda: deque(maxlen=WINDOW))

    def of(self, hot: bool) -> ScaleProbe:
        """The probe of that kind of run."""
        return self.hot_water if hot else self.space

    @property
    def busy(self) -> bool:
        """The scale in force is the experiment's, or it still owes one: no row folds."""
        return self.owes or self.space.moved or self.hot_water.moved

    @property
    def owes(self) -> bool:
        """A probe runs, or its scale is not back yet: the folds would start from the wrong one."""
        return any(p.running or p.owed is not None for p in (self.space, self.hot_water))

    @property
    def progress(self) -> tuple[Any, ...]:
        """What a restart would lose, in steps worth a save."""
        probes = (self.space, self.hot_water)
        return *((p.response, len(p.dither.contrasts)) for p in probes), len(self.judged) // 8 if len(self.judged) < WINDOW else WINDOW

    def note(self, row: CopInterval) -> None:
        """Keep a judged hot-water row's draw beside its ask."""
        if row.hot:
            self.judged.append((row.drawn_kw, row.asked_kw))

    def evidence(self, draw: DrawRange | None, params: Any, hot: bool) -> str:
        """Whether that kind's draw follows the electrical ask (``draw_range.ask_evidence``);
        while nothing says, a probe begun or decided goes on."""
        if draw is None:
            return ASK_UNOBTAINABLE
        run = [pair for pair in self.judged if pair[1] >= params.min_electrical_power]
        state = asks_state(run, full=len(self.judged) >= WINDOW) if hot else ask_evidence(draw)
        probe = self.of(hot)
        begun = probe.base is not None or probe.response != ASK_PENDING
        return ASK_UNOBTAINABLE if state == ASK_PENDING and begun else state

    def admit(self, row: CopInterval, draw_follows_ask: bool, capped: bool) -> str:
        """:meth:`ScaleProbe.admit` on the row's own probe; its verdict so far while the other runs.

        A draw that ignores the ask restores the configured scale only where
        the other kind does not follow: there the scale was learned on rows
        that do. A parked probe goes on from the scale the other leaves."""
        probe, other = self.of(row.hot), self.of(not row.hot)
        for parked in (probe, other):
            if parked.parked_at is not None:
                parked.base = parked.level = float(row.cop_scale)
        if other.running:
            return probe.response
        base = probe.base
        response = probe.admit(row, draw_follows_ask, capped)
        if response == ASK_IGNORED and probe.restore_due and other.response == ASK_FOLLOWS:
            probe.restore_due, probe.owed = False, base
        return response

    def owed_scale(self, configured: Callable[[], float], now: datetime, read: bool) -> float | None:
        """:meth:`ScaleProbe.owed_scale` of the probe whose turn it is: one that owes a scale, else the one running."""
        probes = (self.space, self.hot_water)
        lead: ScaleProbe = next((p for p in probes if p.restore_due or p.owed is not None),
                    next((p for p in probes if p.running), next((p for p in probes if p.base is not None), self.space)))
        for probe in probes:
            if probe is not lead:
                probe.dither.admitted, probe.moved, probe.level = False, False, None
        return lead.owed_scale(configured, now, read)

    def as_dict(self) -> dict[str, Any]:
        """Space heating's probe in the record's own keys, hot water's beside it once it has anything."""
        pairs: Sequence[tuple[float, float]] = self.judged
        hot = {**self.hot_water.as_dict(), "drawn": [round(d, 3) for d, _ in pairs], "asked": [round(a, 3) for _, a in pairs]}
        return {**self.space.as_dict(), **({"hot_water": hot} if pairs else {})}

    @classmethod
    def from_dict(cls, raw: Any) -> HeatAsk:
        """What :meth:`as_dict` stored; a part that does not read starts over."""
        hot = raw.get("hot_water") if isinstance(raw, dict) else None
        asks = cls(ScaleProbe.from_dict(raw), ScaleProbe.from_dict(hot))
        if ASK_FOLLOWS in (asks.space.response, asks.hot_water.response):  # the scale was learned on those rows
            asks.space.restore_due = asks.hot_water.restore_due = False
        if isinstance(hot, dict):
            asks.judged.extend(zip(_stored_reals(hot.get("drawn")), _stored_reals(hot.get("asked"))))
        return asks

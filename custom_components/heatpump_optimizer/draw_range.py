"""The electrical draw the pump is metered running at, and the plan's clamp to it.

The planner books ``min_electrical_power``..``max_electrical_power`` as the
draw a step may run at and credits COP times that draw as delivered heat.
Nothing checked those two figures against the meter: a pump whose configured
maximum is several times its real running draw had every plan book levels it
never reached, and the heat they were credited with was never delivered.

``DrawRange`` keeps the running samples -- the metered draw beside the space
level the plan asked for -- and judges whether the plan and the meter
disagree (``engaged``); ``planned_range`` is the metered range that judgement
would clamp to, published in diagnostics and read by no solve. The range a
solve books is ``solve_band``'s: the configured figures, or the ceiling
store's learned top where the experiment metered the pump below them.
``is_running_space`` is the one filter saying which intervals are running
samples, from values the coordinator reads (it alone can see the meter, the
freezes, a resistive element and the defrost window). Nothing here takes the
coordinator.

**Why evidence, and a latch.** A pump in mild weather runs well below its
rating, so a low running ceiling alone is not a contradiction of the
configuration: a pump that realizes what it is asked must plan exactly as
before. The clamp engages only once the plan and the meter disagree -- the
plan asked a running level the pump did not draw, or the pump drew well
above a running level it was asked -- in a share of running samples. Once
engaged the plan no longer asks above the clamp, so that same evidence
fades from the window; re-testing it would release the clamp and re-book the
fiction a window later. So it latches for the configuration it judged. Nor
can the metered range release it: a pump that never needs its lowest level
shows a running floor above the configured one however right that is. A
changed configuration is what releases it, with fresh evidence: the samples
it judged were asked by a plan priced on the old figures.
"""
from __future__ import annotations

import math
from collections import deque
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any, Deque, NamedTuple

import numpy as np

from . import runs
from .approach import BIN_MIN, ApproachProfile, entry_levels, ramp_levels, stored_config
from .const import DEFAULT_HEAT_PUMP_MIN_POWER, finite_float, typed_number
from .drift import utc_elapsed_seconds
from .thermal_model import InstallCapability, on_threshold_kw, planned_draw_runs

#: A metered draw at or below this is standby, circulation and controller
#: draw, not the compressor running: it says nothing about the run range.
RUNNING_FLOOR_KW = 0.25
#: Running samples kept: a week of the default half-hour cycle running
#: around the clock, so a season's change in draw walks the window.
WINDOW = 336
#: The clamp waits for this many running samples (a day of continuous
#: running at the default cadence); until then the configured values stand.
MIN_SAMPLES = 48
#: The run range is these percentiles of the running draws, so a meter glitch
#: or a start-up ramp in under a tenth of samples cannot move either end.
LOW_PERCENTILE = 10.0
HIGH_PERCENTILE = 90.0
#: A sample disagrees with the plan when one of asked and drawn exceeds the
#: other by this factor ...
DISAGREE_FACTOR = 1.25
#: ... and the clamp engages when this share of running samples disagree.
DISAGREE_SHARE = 0.25
#: Each configured end stands while the metered end is within this share of
#: it: a correctly configured pump keeps its configured figures.
AGREE_TOLERANCE = 0.15
#: While no run has taught the floor, it may sit anywhere up to this multiple
#: of the configured minimum (``_near_floor``): the mirror of
#: ``on_threshold_kw``, which counts a run from half of it.
UNTAUGHT_FLOOR_FACTOR = 2.0
#: ``follows_ask``: the asked running levels must span this ratio (90th over
#: 10th percentile) before the window can say whether the draw follows them;
#: a flat ask is no test of following.
FOLLOW_ASK_SPAN = 1.15
#: ... and the draw follows when the slope of log drawn on log asked is at
#: least this, and its level holds (``ask_evidence``). A draw proportional
#: to its ask has slope 1, an efficiency shift included (it scales every draw
#: alike); a draw the pump's own controller sets has slope 0 whatever its
#: level. Halfway between the two.
FOLLOW_SLOPE_MIN = 0.5
#: A stored ask is rounded to this, kW, and the learned floor is not: an ask
#: this little under the floor is an ask at it.
ASK_ROUNDING_KW = 0.001
#: ``ask_evidence``'s four states. ``ASK_FOLLOWS`` and ``ASK_IGNORED`` are the
#: evidence itself. ``ASK_UNOBTAINABLE``: this window will not say -- no window,
#: asks that never moved, or a full window the plan hardly ever asked to run.
#: ``ASK_PENDING``: the window is still filling and may yet say.
ASK_FOLLOWS = "follows"
ASK_IGNORED = "does_not_follow"
ASK_UNOBTAINABLE = "unobtainable"
ASK_PENDING = "pending"
#: Idle draws kept: a day of the default cycle. The meter of an idle pump
#: reads the circulation pump, a crankcase heater and the controller, which on
#: some pumps sit above ``RUNNING_FLOOR_KW``. An install the arbiter commands
#: through a flow set-point (``command``) is idle while the held set-point is
#: the gate (``is_idle_reading``); every other surface while the plan asks
#: nothing (``is_plan_idle_reading``).
IDLE_WINDOW = 48
#: The idle draw is the median of at least this many idle readings ...
MIN_IDLE = 12
#: ... and a sample at or below this multiple of it is that draw, not the
#: compressor: it is no evidence about the run range.
IDLE_MARGIN = 1.25
#: With no configured minimum the idle raise of ``meter_on_kw`` stops here, kW:
#: half the default minimum. No standby is this high, and a pump running on its
#: own while the gate is held, whose draw reads as idle, runs above it.
UNSET_MIN_IDLE_CAP_KW = 0.5 * DEFAULT_HEAT_PUMP_MIN_POWER
#: A set-point within this of the ceiling commanded full power: the
#: arbiter writes on the entity's step and rounds the ceiling down.
CEILING_TOLERANCE_K = 0.5
#: A set-point within this of the gate commanded no heat.
GATE_TOLERANCE_K = 0.25
#: The ceiling store (R10-CEILING-PROBE): the draws of intervals the
#: system-identification experiment commanded at the ceiling set-point. The
#: window cannot learn the pump's top from them -- a set-point install's plan
#: rarely writes the ceiling, and a run of them would trip the latch -- so
#: they are kept apart, and their median is the learned top, published raw.
#: Whether it agrees with the configured maximum is R10-COP-GATE's to judge.
CEILING_WINDOW = 48
#: The learned top waits for this many store samples (three default probe
#: runs of four step intervals each) ...
CEILING_MIN_SAMPLES = 12
#: ... and lapses this many days after the newest, so a mild-night top is
#: re-measured rather than kept into a cold season.
CEILING_LAPSE_DAYS = 45.0
#: An ordinary interval written at the ceiling that draws more than
#: AGREE_TOLERANCE above the learned top is an overdraw; this many since the
#: store's newest sample drop the store: the pump has shown it draws more.
CEILING_OVERDRAWS = 2
#: The steady-run map rows (``MapRows``): one per steady run of arbiter
#: passes holding one written set-point, level, duty and origin. Kept apart
#: from the window: the latch and the draw-floor judgement read the window's
#: interval pairs, never a row. Two weeks of half-hour rows, a design
#: constant not keyed to the configured range.
MAP_ROWS = 672
#: A run closes after this long, minutes, and the next pass opens another ...
SEGMENT_MAX_MIN = 30
#: ... its first minutes are the response settling, and dropped ...
SEGMENT_SETTLE_MIN = 3
#: ... and it is a row only with at least this many steady minutes left.
SEGMENT_STEADY_MIN = 2
#: A row's fields, each stored as one comma-separated column string.
MAP_COLUMNS = (
    "start_min", "steady_min", "written_c", "gate_c", "ceiling_c", "floor_c",
    "level_kw", "band_low_kw", "band_high_kw", "heat_ceiling_c", "inlet_mean_c",
    "inlet_change_k", "outdoor_c", "drawn_mean_kw", "drawn_spread_kw", "origin", "duty",
)
#: The two text columns; every other cell is a number or empty (unread).
_MAP_TEXT = ("origin", "duty")
#: The origin of a pass the power-response sweep commanded
#: (``pump_arbiter.pass_origin`` decides it; ``fold`` routes on it), and the
#: two sources of a ceiling-store sample: the ceiling probe, or a sweep's
#: band-top level.
ORIGIN_SWEEP = "sweep"
SOURCE_PROBE = "probe"
SOURCE_SWEEP = ORIGIN_SWEEP
#: Sweep passes further apart than this are two sweeps, minutes: a sweep's
#: passes are a minute apart, and its hot-water stand-down keeps the origin.
SWEEP_GAP_MIN = SEGMENT_MAX_MIN
#: A stored running sample's columns in ``diagnostics_view``: the first two
#: always, the commanded pair only where the window's commands are known.
WINDOW_COLUMNS = ("drawn_kw", "asked_kw", "written_c", "ceiling_c")


@dataclass(frozen=True)
class PassRecord:
    """One arbitration pass under Control on a flow set-point install.

    Built by ``pump_arbiter`` (its ``ArbiterState.last_pass``), which alone
    decides ``origin``; read here, where it becomes map rows. The map's
    inputs are the ones ``pump_arbiter._flow_target`` mapped the level on:
    the level and band, kW, the heat ceiling and the modulation floor, °C.
    ``None`` is a value not read.
    """

    at: Any
    written_c: float
    gate_c: float
    ceiling_c: float
    floor_c: float | None
    level_kw: float | None
    band_low_kw: float | None
    band_high_kw: float | None
    heat_ceiling_c: float | None
    inlet_c: float | None
    drawn_kw: float | None
    outdoor_c: float | None
    duty: str | None
    mode: str | None
    defrost: bool
    origin: str

    def run_key(self) -> tuple[Any, ...]:
        """What one run holds fixed: a change in any of it closes the run."""
        return (self.written_c, self.level_kw, self.duty, self.origin)


def _mean(values: list[float]) -> float | None:
    return float(np.mean(values)) if values else None


def _segment_row(passes: list[PassRecord]) -> tuple[Any, ...] | None:
    """The map row of one closed run, or ``None`` with too few steady minutes.

    The map's inputs are the first pass's, the one whose write the run held;
    inlet, draw and outdoor are over the steady passes, those at least
    ``SEGMENT_SETTLE_MIN`` after the run opened.
    """
    first = passes[0]
    steady = [p for p in passes if utc_elapsed_seconds(p.at, first.at) >= SEGMENT_SETTLE_MIN * 60.0]
    if len(steady) < SEGMENT_STEADY_MIN:
        return None
    inlets = [p.inlet_c for p in steady if p.inlet_c is not None]
    drawn = [p.drawn_kw for p in steady if p.drawn_kw is not None]
    return (
        int(first.at.timestamp() // 60), len(steady), first.written_c, first.gate_c,
        first.ceiling_c, first.floor_c, first.level_kw, first.band_low_kw, first.band_high_kw,
        first.heat_ceiling_c, _mean(inlets), inlets[-1] - inlets[0] if inlets else None,
        _mean([p.outdoor_c for p in steady if p.outdoor_c is not None]), _mean(drawn),
        max(drawn) - min(drawn) if drawn else None, first.origin, first.duty,
    )


def _cell(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    return str(int(value)) if isinstance(value, int) else repr(round(float(value), 3))


@dataclass
class MapRows:
    """The set-point-to-draw map's evidence: closed steady runs as rows.

    ``take_pass`` takes each pass and closes runs on a change of ``PassRecord.run_key``,
    a defrost pass, a compressor stop (a draw at or under ``RUNNING_FLOOR_KW``,
    or none read) and ``SEGMENT_MAX_MIN``. A closed run waits in ``closed``
    for the next ``fold``, which keeps the space-only ones as ``rows`` unless
    its interval was frozen or distorted. The open run and ``closed`` are not
    persisted: a reload drops them.
    """

    rows: Deque[tuple[Any, ...]] = field(default_factory=lambda: deque(maxlen=MAP_ROWS))
    open: list[PassRecord] = field(default_factory=list)
    closed: Deque[tuple[Any, ...]] = field(default_factory=lambda: deque(maxlen=MAP_ROWS))
    #: A sweep pass arrived since the last commit (``commit_runs`` reads and clears it).
    sweep_seen: bool = False
    #: The last sweep's record (``SweepRun``); persisted beside the rows.
    sweep: "SweepRun | None" = None

    def _close(self) -> None:
        row = _segment_row(self.open) if self.open else None
        if row is not None:
            self.closed.append(row)
        self.open = []

    def take_pass(self, rec: PassRecord | None) -> None:
        """Fold one pass (``None``: no Control pass on a set-point) into the open run."""
        if rec is None:
            self._close()
            return
        self.sweep = _sweep_pass(self.sweep, rec)
        self.sweep_seen = self.sweep_seen or rec.origin == ORIGIN_SWEEP
        stopped = rec.defrost or rec.drawn_kw is None or rec.drawn_kw <= RUNNING_FLOOR_KW
        first = self.open[0] if self.open else None
        if stopped or first is None or first.run_key() != rec.run_key() or (
                utc_elapsed_seconds(rec.at, first.at) >= SEGMENT_MAX_MIN * 60.0):
            self._close()
        if stopped:
            return
        if self.open and int(rec.at.timestamp() // 60) == int(self.open[-1].at.timestamp() // 60):
            return  # one pass a minute: a listener's extra pass weighs nothing
        self.open.append(rec)

    def commit_runs(self, keep: bool) -> bool:
        """The next fold's commit: the closed space-only runs become rows,
        unless ``keep`` is False (the interval was frozen or distorted).
        Returns whether a sweep pass arrived since the last commit: the
        interval now folding is then a sweep's."""
        if keep:
            self.rows.extend(r for r in self.closed if r[-1] == "space")
        self.closed.clear()
        sweep, self.sweep_seen = self.sweep_seen, False
        return sweep

    def as_columns(self) -> dict[str, str]:
        return {name: ",".join(_cell(r[i]) for r in self.rows) for i, name in enumerate(MAP_COLUMNS)}


@dataclass
class SweepRun:
    """One power-response sweep as its passes showed it: when it started,
    the last pass, the energy metered between its passes, and each level it
    commanded as ``(level_kw, band_low_kw, band_high_kw, written_c)``.

    The levels are kept apart from the rows because a level whose compressor
    never ran steadily leaves no row, and the yield must show it as a level
    with no steady minutes (``sweep_yield``).
    """

    start_s: float
    last_s: float
    kwh: float = 0.0
    levels: list[tuple[float, float, float, float]] = field(default_factory=list)
    #: The last sweep pass's meter reading while the sweep is still running
    #: (the next pass closes its minute); never persisted.
    open_kw: float | None = None

    def take_pass(self, rec: PassRecord) -> None:
        """Fold one pass, the sweep's or the one that ends it.

        The energy is each sweep pass's meter reading held until the next
        pass, whatever the duty, so a hot-water stand-down's draw is in it:
        it is what the sweep cost, not what its levels drew.
        """
        at = rec.at.timestamp()
        if self.open_kw is not None and at - self.last_s <= SWEEP_GAP_MIN * 60.0:
            # A pass stamped behind the last one held its reading for no time.
            self.kwh += self.open_kw * max(at - self.last_s, 0.0) / 3600.0
        if rec.origin != ORIGIN_SWEEP:
            self.open_kw = None
            return
        self.last_s, self.open_kw = max(at, self.last_s), rec.drawn_kw
        level = _level_of(rec)
        if level is not None and all(seen[0] != level[0] for seen in self.levels):
            self.levels.append(level)

    def as_dict(self) -> dict[str, Any]:
        return {"start_s": self.start_s, "last_s": self.last_s, "kwh": round(self.kwh, 4),
                "levels": [list(level) for level in self.levels]}


def _level_of(rec: PassRecord) -> tuple[float, float, float, float] | None:
    """A sweep pass's ``(level_kw, band_low_kw, band_high_kw, written_c)``,
    or ``None`` where it held no level: another duty, or the map unread."""
    if rec.duty != "space" or rec.level_kw is None or rec.band_low_kw is None or rec.band_high_kw is None:
        return None
    return rec.level_kw, rec.band_low_kw, rec.band_high_kw, rec.written_c


def _sweep_pass(run: SweepRun | None, rec: PassRecord) -> SweepRun | None:
    """The sweep on record after one pass: a sweep pass joins ``run``, or
    opens a new one after ``SWEEP_GAP_MIN``; any other pass ends the running one."""
    if rec.origin == ORIGIN_SWEEP and (run is None or rec.at.timestamp() - run.last_s > SWEEP_GAP_MIN * 60.0):
        run = SweepRun(rec.at.timestamp(), rec.at.timestamp())
    if run is not None:
        run.take_pass(rec)
    return run


def _stored_sweep(raw: Any) -> SweepRun | None:
    """A stored record's last sweep, or ``None`` where it does not read whole."""
    try:
        levels = [(float(kw), float(low), float(high), float(c)) for kw, low, high, c in raw["levels"]]
        run = SweepRun(float(raw["start_s"]), float(raw["last_s"]), float(raw["kwh"]), levels)
    except (TypeError, ValueError, OverflowError, KeyError):
        return None  # a level of any other length does not unpack
    numbers = [run.start_s, run.last_s, run.kwh, *(v for level in levels for v in level)]
    return run if bool(np.isfinite(numbers).all()) else None


def _sweep_row_at(row: tuple[Any, ...], level_kw: float) -> bool:
    """A sweep's row at one level, kW, to a stored cell's three decimals."""
    return row[15] == ORIGIN_SWEEP and row[6] is not None and round(row[6], 3) == round(level_kw, 3)


def sweep_rows_at(draw: "DrawRange | None", level_kw: float) -> int:
    """How many sweep rows ``draw`` holds for one level, kW."""
    return sum(1 for r in (() if draw is None else draw.map.rows) if _sweep_row_at(r, level_kw))


def sweep_yield(draw: "DrawRange") -> dict[str, Any] | None:
    """The last sweep's yield, or ``None`` with none on record.

    Per commanded level, in run order: its fraction of the band, the
    set-point held for it, and over its rows since the sweep started the
    steady minutes with their drawn and inlet means (minute-weighted). A
    level that kept no steady run reads zero minutes and no means: a
    collapsed sweep shows as such levels, never as points. ``metered_kwh``
    is the meter over the whole sweep (``_sweep_pass``).
    """
    run = draw.map.sweep
    if run is None:
        return None
    levels = []
    for level_kw, low_kw, high_kw, written_c in run.levels:
        rows = [r for r in draw.map.rows if _sweep_row_at(r, level_kw) and r[0] >= run.start_s // 60]
        minutes = sum(r[1] for r in rows)

        def mean(col: int) -> float | None:
            cells = [(r[col], r[1]) for r in rows if r[col] is not None]
            return round(sum(v * n for v, n in cells) / sum(n for _, n in cells), 3) if cells else None

        levels.append({
            "fraction": round((level_kw - low_kw) / (high_kw - low_kw), 3) if high_kw > low_kw else None,
            "level_kw": round(level_kw, 3), "held_c": written_c, "steady_minutes": minutes,
            "drawn_mean_kw": mean(13), "inlet_mean_c": mean(10),
        })
    return {"started_s": run.start_s, "metered_kwh": round(run.kwh, 3), "levels": levels}


def _stored_map(data: Any, now_min: float) -> MapRows:
    """A stored record's map rows; a record without them reads empty.

    Every column is split, an empty string being one unread cell (the record
    is written only with rows). Columns of unequal length cannot be aligned
    and are all dropped; a row with an unreadable number is dropped alone,
    as is one starting after ``now_min``: a clock ahead stamped it (#4482).
    """
    out = MapRows()
    out.sweep = _stored_sweep(data.get("sweep")) if isinstance(data, dict) else None
    raw = data.get("map_rows") if isinstance(data, dict) else None
    cols = [raw.get(name) if isinstance(raw, dict) else None for name in MAP_COLUMNS]
    split = [c.split(",") for c in cols if isinstance(c, str)]
    if len(split) != len(MAP_COLUMNS):
        return out
    if len({len(c) for c in split}) != 1:
        return out
    for cells in zip(*split):
        try:
            row = tuple(_map_cell(name, cell) for name, cell in zip(MAP_COLUMNS, cells))
        except (ValueError, OverflowError):
            continue
        if row[0] <= now_min:
            out.rows.append(row)
    return out


def _map_cell(name: str, cell: str) -> Any:
    """One stored cell: text kept, empty unread, else a finite number (the
    first two columns whole minutes, never unread); anything else raises
    ``ValueError``."""
    if name in _MAP_TEXT:
        return cell
    if cell == "" and name not in MAP_COLUMNS[:2]:
        return None
    value = int(cell) if name in MAP_COLUMNS[:2] else float(cell)
    if not np.isfinite(value):
        raise ValueError(cell)
    return value


def note_pass(draw: "DrawRange | None", rec: PassRecord | None) -> None:
    """Hand one arbitration pass to ``draw``'s map rows (none: nothing kept)."""
    if draw is not None:
        draw.map.take_pass(rec)


@dataclass
class DrawRange:
    """Running draw samples and the latched clamp they justify.

    For a consumer reading ``engaged`` (the nameplate notice, the COP floor):
    it says the plan's running levels and the meter disagree, not that a
    configured figure is wrong. A correctly sized pump whose draw follows the
    level it is asked never engages; one whose own controller ignores that
    level engages, sized correctly or not
    (``dev/audit/harnesses/draw_range_evidence.py``, shape ``mild-indep``).
    """

    #: ``(drawn_kw, asked_kw)`` per running sample, oldest first.
    samples: Deque[tuple[float, float]] = field(
        default_factory=lambda: deque(maxlen=WINDOW)
    )
    engaged: bool = False
    #: The configured ``(min, max)`` the samples and the latch belong to.
    config: tuple[float, float] | None = None
    #: Beside each sample, ``(written_c, ceiling_c)`` -- the flow set-point
    #: the arbiter held and the ceiling it writes at full power -- or
    #: ``None`` where nothing commanded the draw (the pump's own choice).
    commands: Deque[tuple[float, float] | None] = field(
        default_factory=lambda: deque(maxlen=WINDOW)
    )
    #: Whether ``commands`` describes ``samples``: False for a record stored
    #: before the commands were, whose evidence a commanded install drops.
    commands_known: bool = True
    #: Metered draw while the held set-point was the gate, oldest first.
    idle: Deque[float] = field(default_factory=lambda: deque(maxlen=IDLE_WINDOW))
    #: ``(drawn_kw, epoch_s, source)`` per ceiling-store sample, oldest first:
    #: one interval an experiment commanded at the ceiling, by the ceiling
    #: probe or a sweep's band-top level (``SOURCE_*``). The timestamps are
    #: the run delimiter and, the probe's alone, its persisted clock. Not keyed to
    #: ``config``: the store meters the pump at the ceiling set-point, which
    #: the configured power range does not set, so a reconfiguration keeps it.
    ceiling: Deque[tuple[float, float, str]] = field(
        default_factory=lambda: deque(maxlen=CEILING_WINDOW)
    )
    #: Overdraws of the learned top since the store's newest sample.
    overdraws: int = 0
    #: Ordinary runs have shown the store's median to be the pump's top as well as its floor
    #: (:func:`_bears_top`). Kept: a plan that books that top asks for no more, so the window
    #: forgets what showed it. A record stored before this was kept has it set: the top it
    #: booked stands until runs draw more.
    top_borne: bool = False
    #: The learned floor, kW (``update_floor``), or ``None``: the configured
    #: minimum is the floor in force. Keyed to ``config``, as the samples are.
    floor_kw: float | None = None
    #: Samples appended since ``floor_kw`` last moved, at most ``WINDOW``.
    floor_since: int = 0
    #: The steady-run map rows: never read by the window or the latch.
    map: MapRows = field(default_factory=MapRows)
    approach: ApproachProfile = field(default_factory=ApproachProfile)

    def idle_kw(self) -> float | None:
        """The learned idle draw, or ``None`` while too few readings."""
        return float(np.median(self.idle)) if len(self.idle) >= MIN_IDLE else None

    def above_idle_kw(self) -> float:
        """A draw at or below this is the idle draw: no evidence."""
        idle = self.idle_kw()
        return 0.0 if idle is None else IDLE_MARGIN * idle

    def ceiling_since(self) -> float | None:
        """The newest ceiling-store sample's epoch seconds, or ``None``."""
        return self.ceiling[-1][1] if self.ceiling else None

    def probe_since(self) -> float | None:
        """The newest PROBE sample's epoch seconds, or ``None``: the ceiling
        probe's clock (``sysid.armable``), which a sweep's sample never moves.
        The learned top's lapse and the solve band read ``ceiling_since``."""
        return max((t for _, t, source in self.ceiling if source == SOURCE_PROBE), default=None)

    def learned_max_kw(self, now_s: float, cfg_min_kw: float | None = None) -> float | None:
        """The ceiling store's median draw, kW: the learned top, raw.

        ``None`` below ``CEILING_MIN_SAMPLES`` samples, past
        ``CEILING_LAPSE_DAYS`` after the newest, or with the newest ahead of
        ``now_s``. No comparison with the configured maximum: that ruling is
        R10-COP-GATE's, so its reason can tell a top that agrees from a store
        still waiting for samples. Every sample counts once, whichever run
        took it. ``cfg_min_kw`` as in :func:`ceiling_contradicted`.
        """
        newest = self.ceiling_since()
        if len(self.ceiling) < CEILING_MIN_SAMPLES or newest is None:
            return None
        if not 0.0 <= now_s - newest <= CEILING_LAPSE_DAYS * 86400.0:
            return None  # lapsed, or stamped ahead of the clock: age unknowable
        return None if ceiling_contradicted(self, cfg_min_kw) else self._ceiling_median()

    def _ceiling_median(self) -> float:
        return float(np.median([d for d, *_ in self.ceiling]))

    def takes_ceiling(self, drawn_kw: float, command: Any) -> bool:
        """An experiment's interval is store evidence: the ceiling written
        (``command``, a ``pump_arbiter.FlowCommand``), and the compressor
        running above the idle draw."""
        return (
            command is not None
            and command.written_c >= command.ceiling_c - CEILING_TOLERANCE_K
            and drawn_kw > self.above_idle_kw()
        )

    def observe_ceiling(self, drawn_kw: float, when_s: float, source: str = SOURCE_PROBE) -> None:
        """Fold one ceiling-commanded experiment interval into the store."""
        self.ceiling.append((float(drawn_kw), float(when_s), source))
        self.overdraws = 0

    def _overdrawn(self, drawn_kw: float, command: tuple[float, float] | None) -> None:
        """Count an ordinary ceiling-written draw above the learned top."""
        at_ceiling = command is not None and command[0] >= command[1] - CEILING_TOLERANCE_K
        if not at_ceiling or len(self.ceiling) < CEILING_MIN_SAMPLES:
            return
        if drawn_kw > (1.0 + AGREE_TOLERANCE) * self._ceiling_median():
            self.overdraws += 1
        if self.overdraws >= CEILING_OVERDRAWS:
            self.ceiling.clear()
            self.overdraws, self.top_borne = 0, False

    def _evidence(self, start: int = 0) -> list[tuple[float, float, bool]]:
        """``(drawn, asked, full)`` per sample that is the compressor running.

        A sample at or below ``IDLE_MARGIN`` times the learned idle draw is
        the idle draw, and is no evidence. ``full``: the command could have
        drawn the maximum -- the ceiling was written, or nothing commanded the
        draw. A sub-ceiling set-point caps what the pump draws (R10-SETPOINT-
        BOOST), so a draw under one says nothing about the pump's maximum: the
        window would otherwise learn the set-points it was written.
        """
        above = self.above_idle_kw()
        return [
            (d, a, cmd is None or cmd[0] >= cmd[1] - CEILING_TOLERANCE_K)
            for (d, a), cmd in list(zip(self.samples, self._aligned()))[start:]
            if d > above
        ]

    def _aligned(self) -> list[tuple[float, float] | None]:
        cmds = list(self.commands)
        return cmds if len(cmds) == len(self.samples) else [None] * len(self.samples)

    def _run_asked(
        self, *, ask: tuple[float, float] = (0.0, np.inf), last: int = WINDOW,
    ) -> list[tuple[float, float]]:
        """``(drawn, asked)`` per evidence sample the plan asked to RUN.

        An ask at or above the window's configured minimum, and above zero.
        Below the minimum the plan books a duty-cycle average (``_disagrees``),
        whose draw is no reading of the running pump: not of whether it
        follows its ask, and not of how little it draws while running.
        ``ask`` bounds the asks kept and ``last`` the trailing samples read.
        """
        floor = self.config[0] if self.config is not None else 0.0
        start = len(self.samples) - min(last, len(self.samples))
        return [
            (d, a) for d, a, _ in self._evidence(start)
            if a >= floor and a > 0.0 and ask[0] <= a <= ask[1]
        ]

    def observed(self) -> tuple[float, float | None] | None:
        """``(low, high)`` metered running draw, or ``None`` while too few.

        ``high`` is ``None`` while fewer than ``MIN_SAMPLES`` samples could
        have drawn the maximum (``_evidence``).
        """
        evidence = self._evidence()
        if len(evidence) < MIN_SAMPLES:
            return None
        drawn = np.fromiter((e[0] for e in evidence), dtype=float)
        full = np.fromiter((e[0] for e in evidence if e[2]), dtype=float)
        low = float(np.percentile(drawn, LOW_PERCENTILE))
        high = float(np.percentile(full, HIGH_PERCENTILE)) if full.size >= MIN_SAMPLES else None
        return low, high

    def _metered_range(
        self, cfg_min: float, cfg_max: float
    ) -> tuple[float, float] | None:
        """The configured range with each contradicted end replaced."""
        seen = self.observed()
        if seen is None:
            return None
        low, high = seen
        top = high if high is not None and high < (1.0 - AGREE_TOLERANCE) * cfg_max else cfg_max
        bottom = cfg_min if abs(low - cfg_min) <= AGREE_TOLERANCE * cfg_min else low
        return min(bottom, top), top

    def _disagrees(self, cfg_min: float) -> bool:
        """Enough running samples where the plan and the meter disagree.

        Only a running level at or above the configured floor is a level the
        pump was asked to RUN at; below it the plan books a duty-cycle average,
        which a running pump overdraws by design. A pump drawing less than it was asked counts only where the command
        could have drawn the maximum (``_evidence``).
        """
        evidence = self._evidence()
        disagree = sum(
            1 for d, a, full in evidence
            if a >= cfg_min
            and ((full and a > DISAGREE_FACTOR * d) or d > DISAGREE_FACTOR * a)
        )
        return len(evidence) >= MIN_SAMPLES and disagree >= DISAGREE_SHARE * len(evidence)

    def observe(
        self, drawn_kw: float, asked_kw: float, cfg_min: float, cfg_max: float,
        command: tuple[float, float] | None = None,
    ) -> None:
        """Fold one running sample and update the latch.

        ``command`` is the sample's ``(written_c, ceiling_c)``. A commanded
        sample meeting evidence stored without commands drops it, as a
        changed configuration does: what capped those draws is unknown.
        """
        configured = (float(cfg_min), float(cfg_max))
        legacy = command is not None and not self.commands_known
        if self.config != configured or legacy:
            self.samples.clear()
            self.commands.clear()
            self.engaged = False
            self.floor_kw = self.floor_kw if self.config == configured else None
            self.config, self.floor_since = configured, 0
        self.commands_known = True
        self.samples.append((float(drawn_kw), float(asked_kw)))
        self.commands.append(command)
        self.floor_since = min(self.floor_since + 1, WINDOW)
        update_floor(self)
        self._overdrawn(float(drawn_kw), command)
        if len(self.ceiling) >= CEILING_MIN_SAMPLES and (borne := _bears_top(self, self._ceiling_median())) is not None:
            self.top_borne = borne
        if self._disagrees(cfg_min):
            self.engaged = True

    def observe_idle(self, drawn_kw: float) -> None:
        """Fold one idle reading (``is_idle_reading``, ``is_plan_idle_reading``)."""
        self.idle.append(float(drawn_kw))

    def planned(
        self, cfg_min: float, cfg_max: float
    ) -> tuple[float, float] | None:
        """``(min, max)`` the plan may book, or ``None``: configured stands."""
        if not self.engaged or self.config != (float(cfg_min), float(cfg_max)):
            return None
        metered = self._metered_range(cfg_min, cfg_max)
        if metered is None or metered == (cfg_min, cfg_max):
            return None
        return metered

    def summary(self) -> dict[str, Any]:
        """The learned values, for the diagnostics download."""
        seen = self.observed()
        return {
            "running_samples": len(self.samples),
            "observed_min_kw": None if seen is None else round(seen[0], 3),
            "observed_max_kw": None if seen is None or seen[1] is None else round(seen[1], 3),
            "idle_kw": None if (idle := self.idle_kw()) is None else round(idle, 3),
            "engaged": self.engaged,
            "ceiling_samples": len(self.ceiling),
        }

    def as_dict(self) -> dict[str, Any]:
        rows = [
            [round(d, 3), round(a, 3)] + ([None, None] if cmd is None else [cmd[0], cmd[1]])
            for (d, a), cmd in zip(self.samples, self._aligned())
        ]
        return {
            "samples": rows if self.commands_known else [r[:2] for r in rows],
            "engaged": self.engaged,
            # Absent, not null, on a store-only record: nothing keyed it yet.
            **({} if self.config is None else {"config": list(self.config)}),
            "idle": [round(v, 3) for v in self.idle],
            # A probe's row keeps its two cells: a store with no sweep is unchanged.
            "ceiling": [[round(d, 3), t] + ([] if source == SOURCE_PROBE else [source]) for d, t, source in self.ceiling],
            "overdraws": self.overdraws,
            "floor_since": self.floor_since,
            **({"top_borne": self.top_borne} if len(self.ceiling) >= CEILING_MIN_SAMPLES else {}),
            **({} if self.floor_kw is None else {"floor_kw": self.floor_kw}),
            # Absent with no rows: a store that never kept one is unchanged.
            **({"map_rows": self.map.as_columns()} if self.map.rows else {}),
            **({"approach": self.approach.as_dict()} if self.approach.config is not None else {}),
            **({} if self.map.sweep is None else {"sweep": self.map.sweep.as_dict()}),
        }

    @classmethod
    def from_dict(cls, data: Any, now_min: float = math.inf) -> "DrawRange":
        """A stored range; an unreadable sample is dropped, not the record.

        The configuration is the window's key: samples and latch are judged
        against it, so without a readable one they are dropped and the
        evidence starts afresh -- never samples with nothing to judge them
        against, which a reader of ``samples`` alone would misjudge. The
        ceiling store is not keyed to it, and is kept.
        """
        out = cls()
        out.ceiling.extend(_stored_ceiling(data))
        out.overdraws = _stored_overdraws(data)
        out.top_borne = len(out.ceiling) >= CEILING_MIN_SAMPLES and data.get("top_borne", True) is True
        out.map = _stored_map(data, now_min)
        out.approach = ApproachProfile.of_record(data)
        config = stored_config(data)
        if config is None:
            return out
        out.config = lo, _ = config
        out.engaged = data.get("engaged") is True
        raw = data.get("samples")
        rows = raw if isinstance(raw, list) else []
        # A record whose rows carry no command cells predates them.
        out.commands_known = not rows or all(
            isinstance(r, list) and len(r) >= 4 for r in rows
        )
        for entry in rows:
            try:
                drawn, asked = float(entry[0]), float(entry[1])
            except (TypeError, ValueError, OverflowError, IndexError, KeyError):
                continue
            if np.isfinite(drawn) and np.isfinite(asked) and drawn > RUNNING_FLOOR_KW and asked >= 0.0:
                out.samples.append((drawn, asked))
                out.commands.append(_command_cells(entry))
        out.idle.extend(_stored_idle(data.get("idle")))
        out.floor_kw, out.floor_since = _stored_floor(data, lo, len(out.samples))
        return out


def _idle_raise_kw(draw: DrawRange | None, params: Any) -> float:
    """``IDLE_MARGIN`` times the learned idle draw (``DrawRange.idle_kw``), 0 while none is, but
    never above a configured minimum: a pump at its modulation floor is running. With no
    minimum (0) it stops at ``UNSET_MIN_IDLE_CAP_KW``: a pump that runs on its own while the
    gate is held folds its draw in as idle (``is_idle_reading``)."""
    idle = None if draw is None else draw.idle_kw()
    return 0.0 if idle is None else min(IDLE_MARGIN * idle, float(params.min_electrical_power) or UNSET_MIN_IDLE_CAP_KW)


def above_standby_kw(draw: DrawRange | None, params: Any) -> float:
    """The MEASURED draw from which the meter reads more than standby, circulation and the
    controller, kW: ``RUNNING_FLOOR_KW`` or the learned idle's raise. The window's samples are
    not judged by it: they are what can show the configured minimum wrong."""
    return max(RUNNING_FLOOR_KW, _idle_raise_kw(draw, params))


def meter_on_kw(draw: DrawRange | None, params: Any) -> float:
    """The MEASURED draw at or above which the compressor counts as running, kW:
    ``thermal_model.on_threshold_kw`` or the learned idle's raise, and with no minimum set
    :func:`above_standby_kw`. The one threshold the start counter's signal
    (``running_signal.source``) and the arbiter's ledger (``ran_kw``) read.
    """
    if not params.min_electrical_power:
        return above_standby_kw(draw, params)
    return max(float(on_threshold_kw(params)), _idle_raise_kw(draw, params))


def running_kw(draw: DrawRange | None, drawn_kw: float, params: Any) -> float:
    """``drawn_kw`` where it is more than standby (:func:`above_standby_kw`), else ``0.0``.

    Under :func:`meter_on_kw` the two readers part on purpose. Heat is booked, since the minimum
    may be entered too high, or ``drawn_kw`` be the mean of a cycle the pump ran part of. No
    start is counted, since it may be a standby not learned yet. They part too under ``RUNNING_FLOOR_KW``
    with a minimum below twice that, where a run is counted and no heat booked."""
    return float(drawn_kw) if drawn_kw >= above_standby_kw(draw, params) else 0.0


def at_rest(draw: DrawRange | None, drawn_kw: float, params: Any) -> bool:
    """Whether ``drawn_kw`` is the pump's own resting draw as it has shown it: within its
    learned idle draw's margin, and under what counts as running (:func:`meter_on_kw`).
    A pump that runs by itself while the gate is held is not at rest."""
    return draw is not None and drawn_kw <= draw.above_idle_kw() and drawn_kw < meter_on_kw(draw, params)


def space_share(space_kw: float, dhw_kw: float) -> float:
    """The space circuit's share of one metered sum, by the plan's own split.

    A plan that asked nothing gives the whole reading to space.
    """
    total = space_kw + dhw_kw
    return space_kw / total if total > 1e-6 else 1.0


def space_draw_kw(
    draw: DrawRange | None,
    drawn_kw: float | None,
    split: tuple[float, float],
    params: Any,
    *,
    shared: bool,
    space_served: bool,
) -> float | None:
    """The space circuit's metered draw over one interval, or ``None``.

    The running draw apportioned by ``split``, the interval's (space, hot
    water) weights: the mode dwell's hours where observed, else the plan's ask
    as the pump could serve it. ``None`` with no reading, or one a
    resistive element ``shared``; ``0.0`` while the pump's mode heats no
    rooms. Not gated on the pump drawing what it was asked: a pump drawing
    less is what this measures.
    """
    if drawn_kw is None or shared:
        return None
    return running_kw(draw, drawn_kw, params) * space_share(*split) if space_served else 0.0


def _stored_idle(raw: Any) -> list[float]:
    """The readable idle readings of a stored record; a bad one is dropped."""
    return [
        float(v) for v in (raw if isinstance(raw, list) else ())
        if isinstance(v, (int, float)) and not isinstance(v, bool)
        and np.isfinite(v) and v >= 0.0
    ]


def _stored_ceiling(data: Any) -> list[tuple[float, float, str]]:
    """The readable ceiling-store rows of a stored record; a bad one is dropped.
    A row of two cells, as stored before the source was, is the probe's."""
    raw = data.get("ceiling") if isinstance(data, dict) else None
    rows = []
    for entry in raw if isinstance(raw, list) else ():
        try:
            drawn, when = float(entry[0]), float(entry[1])
        except (TypeError, ValueError, OverflowError, IndexError, KeyError):
            continue
        source = entry[2] if len(entry) > 2 else SOURCE_PROBE
        if np.isfinite(drawn) and np.isfinite(when) and drawn > RUNNING_FLOOR_KW and source in (SOURCE_PROBE, SOURCE_SWEEP):
            rows.append((drawn, when, source))
    return rows


def _stored_overdraws(data: Any) -> int:
    """A stored record's overdraw count; anything but a count reads 0."""
    raw = data.get("overdraws") if isinstance(data, dict) else None
    return max(raw, 0) if type(raw) is int else 0


def _stored_floor(data: dict[str, Any], cfg_min: float, rows: int) -> tuple[float | None, int]:
    """A stored record's learned floor and its since-count, clamped to ``rows``.

    A floor that is no number, or not above the configured minimum it was
    learned over, reads unset; an absent or unreadable count reads 0.
    """
    raw, since = data.get("floor_kw"), data.get("floor_since")
    floor = finite_float(typed_number(raw))
    keep = floor is not None and floor > cfg_min
    return (floor if keep else None), (min(max(since, 0), rows) if type(since) is int else 0)


def _command_cells(entry: Sequence[Any]) -> tuple[float, float] | None:
    """A stored row's ``(written_c, ceiling_c)``, or ``None``."""
    try:
        written, ceiling = float(entry[2]), float(entry[3])
    except (TypeError, ValueError, OverflowError, IndexError, KeyError):
        return None
    return (written, ceiling) if np.isfinite(written) and np.isfinite(ceiling) else None


def ask_evidence(draw: DrawRange | None) -> str:
    """Whether the metered draw follows the running level the plan asks.

    One of the ``ASK_*`` states, judged on the run-asked pairs
    (``DrawRange._run_asked``). With ``MIN_SAMPLES`` of them whose asks span
    ``FOLLOW_ASK_SPAN`` the slope of log drawn on log asked decides
    (``FOLLOW_SLOPE_MIN``), and so does the level: the draw follows only where
    one ratio of drawn to asked holds across the span, its fitted value at the
    span's top and low end within ``DISAGREE_FACTOR`` of each other. The
    COP learner reads a departure as an efficiency shift on ``ASK_FOLLOWS``,
    and a shift scales every draw alike; a slope of 0.7 over asks spanning
    3.9 moved the level from 2.1 to 1.4 times the ask. Without that
    evidence the state says whether to wait for it: ``ASK_PENDING`` while
    the window is still filling, else
    ``ASK_UNOBTAINABLE`` -- no window at all, asks that never moved, or a
    full window (``WINDOW`` samples) that holds too few run-asked pairs, which
    more of the same operation will not change.
    """
    if draw is None:
        return ASK_UNOBTAINABLE
    state = _asks_state(draw._run_asked(), full=len(draw.samples) >= WINDOW)
    if state != ASK_IGNORED or draw.floor_kw is None:
        return state
    # The pump draws its floor on an ask under it, which ignores no ask: those
    # pairs refuse nothing once the rest can judge (D2-s4-79).
    at_floor = _asks_state(draw._run_asked(ask=(draw.floor_kw - ASK_ROUNDING_KW, np.inf)), full=False)
    return at_floor if at_floor == ASK_FOLLOWS else state


def _asks_state(run_asked: list[tuple[float, float]], *, full: bool) -> str:
    """:func:`ask_evidence` of these ``(drawn, asked)`` pairs; ``full``: the window they came from is."""
    pairs = np.array(run_asked, dtype=float).reshape(-1, 2)
    if len(pairs) < MIN_SAMPLES:
        return ASK_UNOBTAINABLE if full else ASK_PENDING
    low, high = np.percentile(pairs[:, 1], (LOW_PERCENTILE, HIGH_PERCENTILE))
    if high < FOLLOW_ASK_SPAN * low:
        return ASK_UNOBTAINABLE
    asked, drawn = np.log(pairs[:, 1]), np.log(pairs[:, 0])
    asked = asked - asked.mean()
    slope = float(np.dot(asked, drawn - drawn.mean()) / np.dot(asked, asked))
    # The level: drawn over asked on the fitted line moves by this factor
    # from the span's low end to its top. One efficiency shift is one level
    # at every ask; a level that moves is the pump's own map, not efficiency.
    level_moves = float(high / low) ** abs(1.0 - slope)
    return ASK_FOLLOWS if slope >= FOLLOW_SLOPE_MIN and level_moves <= DISAGREE_FACTOR else ASK_IGNORED


def follows_ask(draw: DrawRange | None) -> bool | None:
    """``ask_evidence`` as a tri-state: True, False, or ``None`` without it.

    ``None`` covers both waiting states: fewer than ``MIN_SAMPLES`` running
    samples asked at or above the configured floor, or asks that never moved
    (``FOLLOW_ASK_SPAN``). The COP learner, whose ratio of drawn to asked is an
    efficiency reading only where the draw follows the ask, reads the state
    itself (``MeasuredCop.judge_ratio``); diagnostics publish this.
    """
    return {ASK_FOLLOWS: True, ASK_IGNORED: False}.get(ask_evidence(draw))


def power_floor_kw(draw: DrawRange | None, params: Any) -> float:
    """The draw under which a COP or flow-lift sample says little, kW.

    ``flow_lift_power_floor_kw``, the configured figure, capped by the low end
    (``LOW_PERCENTILE``) of the draws the window metered under a run ask
    (``DrawRange._run_asked``), and never under ``on_threshold_kw``: a
    modulation floor configured above what the pump draws while running would
    otherwise refuse every interval (#2066). The one floor the COP fold, the
    flow-lift fold and the diagnostics read. The configured figure stands, bit
    for bit, with no window, with fewer than ``MIN_SAMPLES`` run-asked pairs,
    with a window keyed to another configured range (its samples were asked
    under other figures, and ``DrawRange.observe`` drops them at the next
    sample), and with no modulation floor configured: there every ask is a run
    ask and no figure is overstated. A draw under an ask below the configured
    minimum never moves it: that is a duty-cycle average, the draw the floor
    exists to refuse.
    """
    floor = float(params.flow_lift_power_floor_kw)
    cfg_min, cfg_max = float(params.min_electrical_power), float(params.max_electrical_power)
    if draw is None or cfg_min <= 0.0 or draw.config != (cfg_min, cfg_max):
        return floor
    low_kw = _low_end_kw([d for d, _ in draw._run_asked()])
    if low_kw is None:
        return floor
    return max(float(on_threshold_kw(params)), min(floor, low_kw))


def _low_end_kw(drawn: list[float]) -> float | None:
    """The ``LOW_PERCENTILE`` of ``drawn``, or ``None`` under ``MIN_SAMPLES``:
    the one statistic of a window's low end."""
    return float(np.percentile(drawn, LOW_PERCENTILE)) if len(drawn) >= MIN_SAMPLES else None


def floor_in_force_kw(draw: DrawRange) -> float:
    """The learned floor where set, else the window's configured minimum."""
    cfg_min = draw.config[0] if draw.config is not None else 0.0
    return cfg_min if draw.floor_kw is None else draw.floor_kw


def at_running_floor(draw: DrawRange, drawn_kw: float | None, cfg_min_kw: float) -> bool:
    """Whether an experiment's draw sat at the running floor in force (D2-s3-09).

    Within ``AGREE_TOLERANCE`` above :func:`floor_in_force_kw`, or under it:
    the house's load was below the pump's minimum, so the compressor ran its
    floor whatever the ceiling set-point asked, and the draw says nothing of
    the top. Stored as one, it narrowed the band every solve books.
    ``cfg_min_kw`` is the live configured minimum: the floor of a record with
    no window, or one keyed to another range (D2-k3-14).
    """
    keyed = draw.config is not None and draw.config[0] == float(cfg_min_kw)
    floor = floor_in_force_kw(draw) if keyed else float(cfg_min_kw)
    return drawn_kw is not None and floor > 0.0 and drawn_kw <= (1.0 + AGREE_TOLERANCE) * floor


def ceiling_contradicted(draw: DrawRange, cfg_min_kw: float | None = None) -> bool:
    """Whether the ceiling store's median is the house's load, not the top: its own samples
    overdraw it (D2-k3-14), or it may be the running floor (:func:`_near_floor`) and no run has
    shown it is the top as well (``DrawRange.top_borne``, D2-s4-04).

    ``cfg_min_kw``: the configured minimum, else the window's own.

    The store's sibling of :func:`at_running_floor`, for a censored draw no
    floor tells: load only bounds a ceiling-commanded draw below the top, so
    every store sample is a lower bound on it. ``CEILING_OVERDRAWS`` samples
    above the median by more than ``AGREE_TOLERANCE`` show the pump draws more,
    and the median is the house's load, not the top. Read on a store of at
    least ``CEILING_MIN_SAMPLES`` samples.

    It is silent on fewer such samples: draws held at the load, clear of the
    floor in force, leave the store a pump with that low a top leaves. Their
    median is learned until two ordinary ceiling-written intervals overdraw
    it (``DrawRange._overdrawn``).
    """
    median = draw._ceiling_median()
    if _near_floor(draw, median, cfg_min_kw) and not draw.top_borne:
        return True
    bound = (1.0 + AGREE_TOLERANCE) * median
    return sum(1 for d, *_ in draw.ceiling if d > bound) >= CEILING_OVERDRAWS


def _near_floor(draw: DrawRange, kw: float, cfg_min_kw: float | None) -> bool:
    """Whether ``kw`` may be the pump's running floor: within ``AGREE_TOLERANCE`` of the
    floor in force or, while no run asked at it has taught one (:func:`floor_evidence`),
    up to ``UNTAUGHT_FLOOR_FACTOR`` times the configured minimum, which may be set too low."""
    window_min = 0.0 if draw.config is None else draw.config[0]
    minimum = window_min if cfg_min_kw is None else float(cfg_min_kw)
    if draw.config is not None and window_min == minimum and (draw.floor_kw is not None or floor_evidence(draw)[0] is not None):
        return kw <= (1.0 + AGREE_TOLERANCE) * floor_in_force_kw(draw)
    return kw <= UNTAUGHT_FLOOR_FACTOR * minimum


def _bears_top(draw: DrawRange, kw: float) -> bool | None:
    """Whether ordinary runs show ``kw`` to be the pump's top: ``MIN_SAMPLES`` of them under a
    command that could have drawn the maximum (``DrawRange._evidence``) were asked for clearly
    more and drew no more. ``False`` once ``CEILING_OVERDRAWS`` drew more, ``None`` while
    neither holds. An ask at the floor that draws the floor says nothing of the top."""
    limit = (1.0 + AGREE_TOLERANCE) * kw
    runs = draw._evidence()
    if sum(1 for d, *_ in runs if d > limit) >= CEILING_OVERDRAWS:
        return False
    return True if sum(1 for _, a, full in runs if full and a > limit) >= MIN_SAMPLES else None


def floor_evidence(draw: DrawRange) -> tuple[float | None, int]:
    """``(low end, pairs)`` of the runs asked at the floor in force since it
    last moved (``floor_since``): asks within ``AGREE_TOLERANCE`` of it.

    Only these runs say what the pump draws at the floor the plan uses: a run
    asked higher draws more by asking more, so a cold week of high asks
    cannot raise the floor; and a plan floored at f asks f whenever it wants
    its least, so moving the floor keeps generating the evidence it rests on.
    """
    f = floor_in_force_kw(draw)
    pairs = draw._run_asked(
        ask=((1.0 - AGREE_TOLERANCE) * f, (1.0 + AGREE_TOLERANCE) * f), last=draw.floor_since,
    )
    return _low_end_kw([d for d, _ in pairs]), len(pairs)


def update_floor(draw: DrawRange) -> None:
    """Move the learned floor where its evidence leaves the floor in force.

    The low end above (1 + ``AGREE_TOLERANCE``) times the floor in force
    raises the floor to it; below (1 - ``AGREE_TOLERANCE``) times it lowers
    it, or clears it where it is within ``AGREE_TOLERANCE`` above the
    configured minimum or under it: the configured minimum stands. Otherwise,
    and while too few pairs, the floor holds: no age lapses it. A move
    restarts the count, so a new floor reads only runs asked at it.
    """
    f = floor_in_force_kw(draw)
    low, _ = floor_evidence(draw)
    if low is None or (1.0 - AGREE_TOLERANCE) * f <= low <= (1.0 + AGREE_TOLERANCE) * f:
        return
    cfg_min = draw.config[0] if draw.config is not None else 0.0
    moved = low if low > (1.0 + AGREE_TOLERANCE) * cfg_min else None
    if moved != draw.floor_kw:
        draw.floor_kw, draw.floor_since = moved, 0


def is_running_space(
    drawn_kw: float | None,
    space_kw: float,
    dhw_kw: float,
    *,
    frozen: bool,
    distorted: bool,
    defrost: bool,
) -> bool:
    """One interval is a running sample: the compressor running the space
    level the plan asked for, and nothing else on the meter.

    * a metered draw above standby (``RUNNING_FLOOR_KW``), while the plan
      had the space circuit running -- ``planned_draw_runs`` on the space
      level alone, with no modulation floor: the question is whether the plan
      asked the circuit to run, not whether a switch surface could realize it;
    * no hot water asked: a charge runs at another flow temperature, and
      the plan's DHW level is a configured figure, not this range;
    * the learners not frozen on the meter -- a stale meter, a live
      defrost, an external heat source (``frozen``);
    * no resistive element and no capped compressor on the meter
      (``distorted``);
    * no defrost in the interval just closed, where a flag can say so
      (``defrost``).
    """
    return (
        drawn_kw is not None
        and drawn_kw > RUNNING_FLOOR_KW
        and planned_draw_runs(space_kw, modulation_floor=0.0)
        and not planned_draw_runs(dhw_kw, modulation_floor=0.0)
        and not (frozen or distorted or defrost)
    )


def is_idle_reading(dhw_kw: float, command: Any, *, blocked: bool) -> bool:
    """One interval's meter reading is an idle reading: the held set-point
    was the gate and no hot water was asked, with nothing ``blocked`` on the
    meter (a freeze, a distortion or a defrost)."""
    return (
        not blocked and command is not None
        and command.written_c <= command.gate_c + GATE_TOLERANCE_K
        and not planned_draw_runs(dhw_kw, modulation_floor=0.0)
    )


def is_plan_idle_reading(drawn_kw: float, split: tuple[float, float], min_kw: float, *, blocked: bool) -> bool:
    """One interval's meter reading is an idle reading on a surface no flow
    set-point commands: the plan asked neither circuit to run, nothing is
    ``blocked`` on the meter, and ``IDLE_MARGIN`` times the reading is under
    the configured minimum ``min_kw``. A reading reaching it may be the
    compressor at its modulation floor, or a pump that runs on its own whatever
    the plan asks, so the learned floor never refuses a draw at the minimum."""
    return (
        not blocked
        and not planned_draw_runs(*split)
        and IDLE_MARGIN * drawn_kw < min_kw
    )


def fold(
    draw: DrawRange,
    drawn_kw: float | None,
    split: tuple[float, float],
    params: Any,
    *,
    frozen: bool,
    distorted: bool,
    defrost: bool,
    command: Any = None,
    ceiling_frozen: bool = False,
    span: Span | None = None,
) -> None:
    """Fold one interval into ``draw`` when it is a running sample.

    ``split`` is the plan's (space, hot water) ask as the pump can serve
    it; ``params`` the LIVE parameters, whose configured range the latch is
    keyed to. ``command`` is the flow set-point the arbiter holds
    (``pump_arbiter.flow_command``: ``written_c``, ``gate_c``,
    ``ceiling_c``), or ``None`` where nothing commands the draw. An interval
    held at the gate with no hot water asked is an idle reading; with
    ``span.plan_idle`` (an install no flow set-point drives), one
    :func:`is_plan_idle_reading` names is.

    ``span.experiment``: the system-identification experiment commanded the
    interval -- the mode the interval's own action carried, captured beside
    its split and command, never the action adopted since; its start keys the
    ceiling store's sample. Such an interval that
    ``takes_ceiling`` goes to the ceiling store and NOT to the window, so no
    experiment's draw can trip the window's latch; every other interval
    folds into the window as before. ``ceiling_frozen`` refuses that store
    sample alone (D2-s3-09, :func:`at_running_floor`): it is dropped, never
    handed to the window either.

    First, whatever this interval: the map runs closed since the last fold
    become rows (``MapRows.commit_runs``) unless ``frozen`` or ``distorted``;
    they never reach the window.

    A sweep's interval is one any of whose passes the sweep commanded
    (``MapRows.commit_runs`` says so). It is the one place decided here to
    feed the map rows. It also feeds the ceiling store where it ``takes_ceiling``
    (its band-top level, the probe's command exactly). It feeds nothing else:
    never the window, whose latch and draw-floor judgement read the plan's
    asks, and never an idle reading. Nor is it an approach sample, whose entry
    and wind-down read the plan's asks too; it moves only the approach's run clock.

    Then, given a ``span`` (the interval's start and end, epoch seconds),
    the approach learner folds it (:func:`note_approach`). A wind-down is no
    idle reading. A sample inside the learned approach adds no pair to the
    window, where it would read as a pump that ignores its ask. A
    ``span.charged`` interval (a dwell that saw hot water) moves only the
    approach's run clock: a charge before a space run leaves the run an entry.
    """
    sweep = draw.map.commit_runs(keep=not (frozen or distorted))
    if span is not None and span.charged:
        note_approach(draw, None, split, params, span, sample=False)
        return
    experiment_s = span.start_s if span is not None and span.experiment else None
    blocked = frozen or distorted or defrost
    running = is_running_space(drawn_kw, *split, frozen=frozen, distorted=distorted, defrost=defrost)
    kind = None if span is None else note_approach(
        draw, drawn_kw, split, params, span, sample=not sweep and (running or not blocked))
    reading = None if kind else drawn_kw
    if span is not None and span.plan_idle:
        idle = reading is not None and is_plan_idle_reading(
            reading, split, float(params.min_electrical_power), blocked=blocked)
    else:
        idle = is_idle_reading(split[1], command, blocked=blocked)
    _fold_window(
        draw, reading, split, params, idle=idle, running=running,
        command=command, experiment_s=experiment_s, ceiling_frozen=ceiling_frozen, sweep=sweep)


def _fold_window(
    draw: DrawRange,
    drawn_kw: float | None,
    split: tuple[float, float],
    params: Any,
    *,
    idle: bool,
    running: bool,
    command: Any = None,
    experiment_s: float | None = None,
    ceiling_frozen: bool = False,
    sweep: bool = False,
) -> None:
    """:func:`fold`'s window, idle and ceiling arms, the map rows already
    committed: the interval as a running sample (``running``,
    :func:`is_running_space`), an idle reading (``idle``, which :func:`fold`
    decided), or a ceiling-store sample. ``drawn_kw`` is ``None`` after the
    approach took the interval; ``sweep`` marks a sweep's interval.
    """
    space = split[0]
    if drawn_kw is None:
        return
    if not sweep and idle:
        draw.observe_idle(drawn_kw)
    if not running:
        return
    if experiment_s is not None and draw.takes_ceiling(drawn_kw, command):
        if not ceiling_frozen:
            draw.observe_ceiling(drawn_kw, experiment_s, SOURCE_SWEEP if sweep else SOURCE_PROBE)
    elif not sweep:
        draw.observe(
            drawn_kw, space, params.min_electrical_power, params.max_electrical_power,
            None if command is None else (command.written_c, command.ceiling_c),
        )


class Span(NamedTuple):
    """One settled interval for :func:`fold`: its start and end, epoch
    seconds, and whether its dwell saw hot water."""

    start_s: float
    end_s: float
    charged: bool = False
    #: The system-identification experiment commanded it (``fold``'s ceiling arm).
    experiment: bool = False
    #: No flow set-point drives the install (``thermal_model.flow_setpoint_driven``
    #: false): an interval the plan asked nothing of is an idle reading
    #: (``is_plan_idle_reading``), not only one held at the gate.
    plan_idle: bool = False


def inside_approach(draw: DrawRange | None) -> float | None:
    """The draw :func:`expect` expected of the interval in hand where it sits
    inside a run's learned approach, kW, else ``None``."""
    return None if draw is None else draw.approach.expected_kw


def approach_floor_kw(draw: DrawRange, params: Any) -> float:
    """The floor an approach is read against: the learned floor where set,
    else the live configured minimum (the window may be keyed to none yet)."""
    return float(params.min_electrical_power) if draw.floor_kw is None else draw.floor_kw


def note_approach(
    draw: DrawRange, drawn_kw: float | None, split: tuple[float, float], params: Any,
    span: Span | tuple[float, float], *, sample: bool,
) -> str | None:
    """Fold one interval into the approach learner and move its run clock:
    ``"ramp"`` for a wind-down sample, ``"inside"`` for an entry sample at an
    age the learned profile still covers, else ``None``. Every paired interval
    comes here, a hot-water one with ``drawn_kw`` ``None``, so a charge before
    a space run leaves the run an entry."""
    floor = approach_floor_kw(draw, params)
    configured = (float(params.min_electrical_power), float(params.max_electrical_power))
    return draw.approach.observe(
        drawn_kw, split, floor, span[0], span[1], sample=sample, standby_kw=RUNNING_FLOOR_KW,
        tolerance=AGREE_TOLERANCE, config=configured,
    )


def solve_approach(draw: DrawRange | None, params: Any, now_s: float) -> runs.Approach | None:
    """The learned approach a solve at ``now_s`` reads (``runs.received``),
    or ``None``: no evidence above the floor, or evidence keyed to another
    configured range."""
    if draw is None or draw.approach.config != (float(params.min_electrical_power), float(params.max_electrical_power)):
        return None
    floor = approach_floor_kw(draw, params)
    entry = entry_levels(draw.approach, floor, AGREE_TOLERANCE)
    ramp = ramp_levels(draw.approach, floor, AGREE_TOLERANCE)
    if entry.size == 0 and ramp.size == 0:
        return None
    return runs.Approach(entry, ramp, draw.approach.age_h(now_s), BIN_MIN / 60.0)


def expect(
    draw: DrawRange, split: tuple[float, float], params: Any, now_s: float, dt_h: float,
) -> float:
    """The draw the plan expects of the meter over the live step, kW: the
    shipped total plus the learned approach's excess at the live age
    (``runs.received`` on that step); with none, the shipped total. Kept on
    the profile while the step sits inside the approach, for the interval's
    readers when it settles (:func:`inside_approach`)."""
    space, dhw = split
    got = runs.received(
        np.array([float(space)]), dhw, solve_approach(draw, params, now_s),
        dt=dt_h, p_max=params.max_electrical_power)
    excess = float(got[0]) - float(space)
    total = float(space) + float(dhw) + excess
    return draw.approach.expect(total, inside=excess > 0.0)


def received_schedule(draw: DrawRange | None, params: Any, space: Any, dhw: Any, now: Any, dt_h: float) -> Any:
    """A published space schedule as the pump draws it (``runs.received``):
    the array the objective costed, for a reader that prices or compares it.
    ``now``: the solve's time, a timezone-aware datetime."""
    if not space:
        return space
    return runs.received(np.asarray(space, dtype=float), np.asarray(dhw if dhw else 0.0, dtype=float), solve_approach(draw, params, now.timestamp()), dt=dt_h, p_max=params.max_electrical_power)


def planned_range(
    draw: DrawRange, params: Any, cap: InstallCapability
) -> tuple[float, float] | None:
    """The window's latched ``(min, max)``, or ``None``: diagnostics only.

    No solve reads it: the range a solve books is ``solve_band``'s. Kept as
    the window's view beside the ceiling store's in ``diagnostics_view``.

    ``None`` until ``draw`` has the evidence, and always where the plan writes the power itself
    (``plan_writes_power``): there the metered draw is the plan's own echo.
    On an install that can duty-cycle the min end stays configured: a level
    below it is an average over the step, which a pump running at its metered
    floor for part of the step delivers, so raising the floor would change a
    correctly configured install's plan.
    """
    if cap.plan_writes_power():
        return None
    cfg_min = float(params.min_electrical_power)
    cfg_max = float(params.max_electrical_power)
    metered = draw.planned(cfg_min, cfg_max)
    if metered is None:
        return None
    low, high = metered
    if cap.can_duty_cycle():
        low = min(cfg_min, high)
    return None if (low, high) == (cfg_min, cfg_max) else (low, high)


def diagnostics_view(
    draw: DrawRange, params: Any, cap: InstallCapability, now_s: float
) -> dict[str, Any]:
    """The learned values, the range they would clamp the plan to, and the
    ceiling store's learned top beside it (outside the latch)."""
    view = draw.summary()
    effective = planned_range(draw, params, cap)
    learned = draw.learned_max_kw(now_s, float(params.min_electrical_power))
    view["effective_min_kw"] = None if effective is None else round(effective[0], 3)
    view["effective_max_kw"] = None if effective is None else round(effective[1], 3)
    view["learned_max_kw"] = None if learned is None else round(learned, 3)
    view["last_sweep"] = sweep_yield(draw)
    # The rows a band fit reads, taken from the store record itself so the two
    # cannot disagree, and absent when empty: one comma-joined string per column,
    # which the download writes on one line.
    stored = draw.as_dict()
    if "map_rows" in stored:
        view["map_rows"] = stored["map_rows"]
    if stored["samples"]:
        view["window_rows"] = {
            name: ",".join(_cell(cell) for cell in column)
            for name, column in zip(WINDOW_COLUMNS, zip(*stored["samples"]))}
    return view


@dataclass(frozen=True)
class SolveBand:
    """The draw range one solve books, and which top it used and why.

    The coordinator computes it once per solve and stamps it on the plan
    (``OptimizationResult.solve_band``), so the arbiter maps a plan's steps
    by the band they were solved on, never a recomputed one.
    """

    configured_max_kw: float
    max_kw: float
    min_kw: float
    source: str
    reason: str
    #: The learned top (or the store's sample count while awaiting it) and
    #: the newest sample's epoch seconds: the reason's evidence.
    learned_max_kw: float | None = None
    samples: int = 0
    since_s: float | None = None
    #: The bottom end's counterparts (R11-OUTSIDE-HONEST-METERED-FLOOR): the
    #: configured minimum, which minimum the plan booked and why, the learned
    #: floor raw (``update_floor``) and the pairs at the floor in force.
    configured_min_kw: float = 0.0
    min_source: str = "configured"
    min_reason: str = "awaiting"
    learned_min_kw: float | None = None
    min_samples: int = 0
    #: The learned approach's entry energy above the floor this solve booked
    #: per run out of a pause, kWh (``solve_approach``), or ``None``.
    approach_kwh: float | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "configured_max_kw": round(self.configured_max_kw, 3),
            "planned_max_kw": round(self.max_kw, 3),
            "planned_min_kw": round(self.min_kw, 3),
            "source": self.source,
            "reason": self.reason,
            "learned_max_kw": None if self.learned_max_kw is None else round(self.learned_max_kw, 3),
            "samples": self.samples,
            "since_s": self.since_s,
            "configured_min_kw": round(self.configured_min_kw, 3),
            "min_source": self.min_source,
            "min_reason": self.min_reason,
            "learned_min_kw": None if self.learned_min_kw is None else round(self.learned_min_kw, 3),
            "min_samples": self.min_samples,
            "approach_kwh": None if self.approach_kwh is None else round(self.approach_kwh, 3),
        }


def solve_band(
    draw: DrawRange, params: Any, cap: InstallCapability, now_s: float,
    *, applies_floor: bool = False,
) -> SolveBand:
    """The ``(min, max)`` a solve books: the configured figures, the ceiling
    store's learned top where it measured the pump below them, and the
    learned floor where ``applies_floor`` and the window learned one.

    The top only ever comes down (a learned top above the configured one
    books the configured one: less heat, never fictional heat), and only by
    more than ``AGREE_TOLERANCE``, so a correctly configured pump keeps its
    figures. The bottom end comes up to the learned floor (``update_floor``),
    held at or under the top, only where the caller says the plan's levels
    are clamped to the band (``applies_floor``): a plan that cycles the pump
    below its minimum books no level the floor would change. Where the plan
    writes the power itself the draw is the plan's echo and the configured
    figures stand. The hub keeps the configured figures: a caller applies
    ``max_kw`` and ``min_kw`` to its solve copy only.
    """
    cfg_min = float(params.min_electrical_power)
    cfg_max = float(params.max_electrical_power)
    since = draw.ceiling_since()
    samples = len(draw.ceiling)
    bottom = _bottom_fields(draw, cfg_min, cfg_max, cap.plan_writes_power(), applies_floor)
    floor = bottom["learned_min_kw"] if bottom["min_source"] == "metered" else None
    entry = solve_approach(draw, params, now_s)
    bottom["approach_kwh"] = None if entry is None else entry.entry_kwh(approach_floor_kw(draw, params), cfg_max)

    def band(top: float, source: str, reason: str, learned: float | None = None) -> SolveBand:
        min_kw = cfg_min if floor is None and source == "configured" else min(floor or cfg_min, top)
        return SolveBand(cfg_max, top, min_kw, source, reason, learned, samples, since, **bottom)

    if cap.plan_writes_power():
        return band(cfg_max, "configured", "plan_writes_power")
    learned = draw.learned_max_kw(now_s, cfg_min)
    if learned is None:
        if samples < CEILING_MIN_SAMPLES:
            return band(cfg_max, "configured", "awaiting_probe")
        return band(cfg_max, "configured", "contradicted" if ceiling_contradicted(draw, cfg_min) else "lapsed")
    if learned >= (1.0 - AGREE_TOLERANCE) * cfg_max:
        return band(cfg_max, "configured", "not_below_configured", learned)
    return band(learned, "ceiling_probe", "measured_below_configured", learned)


def _bottom_fields(
    draw: DrawRange, cfg_min: float, cfg_max: float, echo: bool, applies_floor: bool,
) -> dict[str, Any]:
    """``SolveBand``'s bottom-end fields: the learned floor of a window keyed to
    this configured range, the pairs at the floor in force, and which minimum
    a solve books and why (``echo``: the plan writes the power itself)."""
    keyed = draw.config == (cfg_min, cfg_max)
    floor = draw.floor_kw if keyed else None
    low, pairs = floor_evidence(draw) if keyed else (None, 0)
    if echo:
        reason = "plan_writes_power"
    elif floor is None:
        reason = "awaiting" if low is None else "unexceeded"
    else:
        reason = "measured" if applies_floor else "cycled"
    return {
        "configured_min_kw": cfg_min, "learned_min_kw": floor, "min_samples": pairs,
        "min_source": "metered" if reason == "measured" else "configured", "min_reason": reason,
    }


#: Shared COP observability labels, kept in this HA-free module so
#: setup_check stays outside the Home Assistant import closure (ADR-002).
COP_HEAT_METERED = "heat_metered"
COP_NO_ELECTRIC = "no_electric_meter"
COP_SENSOR = "sensor"

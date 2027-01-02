"""Which interval a learner may ingest: the one freeze predicate (ADR-008).

Pure: the coordinator builds :class:`Facts` once per ask from the cycle's
own state, the module owning each piece of local evidence computes it into
:class:`Evidence`, and :func:`reason` answers. No learner holds a facts
value; a learner states only which kind of sample it folds (:class:`Sample`)
and, where it keeps a baseline of its own, when that was taken (``drift.departed``).

Fail closed. A learner that pauses for an hour loses an hour of
convergence; a learner that trains on a flatline or on heat it did not
supply corrupts a parameter that is persisted to disk.

The order is the root-cause order: a reason earlier in :func:`reason`
outranks every later one, so the reason reported is the one a user should
look at first. Reason strings are displayed (``learner_progress.pauses``,
the freeze notes) and are kept verbatim.
"""

from __future__ import annotations

import enum
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any
from weakref import WeakKeyDictionary

from .drift import departed, not_ahead, utc_elapsed_seconds, utc_instant, utc_shift

REASON_EXTERNAL_HEAT = "external_heat_source"
REASON_DEFROSTING = "defrosting"
#: The one of ``Facts.signals`` that says nothing against the sensors.
REASON_COOLING = "pump_cooling"
REASON_OFFLINE = "pump_offline"
REASON_VENTILATION = "ventilation"
REASON_AWAY = "away"
REASON_AWAY_RECOVERY = "away_recovery"
REASON_UNPLANNED_CHARGE = "unplanned_charge"
REASON_DUTY_MISSED = "duty_missed"
REASON_AT_RUNNING_FLOOR = "at_running_floor"
REASON_CHARGE_OPEN = "charge_open"
REASON_ASK_IGNORED = "ask_ignored"
REASON_HYBRID_SOURCE = "hybrid_source"
REASON_HYBRID_STORE_CHARGE = "hybrid_store_charge"
REASON_HYBRID_OWNS_DHW = "hybrid_owns_dhw"
REASON_ROOM_SOURCE_UNMODELLED = "room_source_unmodelled"
REASON_ROOM_SOURCE = "room_source"
REASON_SPACE_PUMP_STILL = "space_pump_still"
REASON_SPACE_PUMP_MIXED = "space_pump_mixed"
#: ``Facts.space_pump``: the pump stood all through, or it changed or was not read
PUMP_STILL = "still"
PUMP_MIXED = "mixed"
ROOM_HEAT_UNSEEN = "unseen"
ROOM_HEAT_ACCOUNTED = "accounted"
ROOM_HEAT_EXCLUDED = "excluded"


class Sample(enum.Enum):
    """The kind of sample a learner folds; it decides which reasons refuse it."""

    #: a plant reading with no room air in it (tank standby)
    PLANT = "plant"
    #: a space store's reading, or the supply's lift over a store the pump charges (D7-s2-02, D7-s2-03)
    STORE = "store"
    #: a room-air reading (the fabric learners)
    ROOM_AIR = "room_air"
    #: a property of the occupied house (internal gains, the quiet-comfort evidence)
    OCCUPANCY = "occupancy"
    #: the comfort a resident reads (the curve learner)
    COMFORT = "comfort"
    #: heat the plan put into space heating, attributed by its split
    SPACE_HEAT = "space_heat"
    #: the pump's own supply water or draw at this read, against what the space plan asked of it (the heat curve's
    #: offset, a COP with no metered heat)
    PUMP_READING = "pump_reading"
    #: a tick of the system-identification experiment, whose fit reads the room against the heat it asked for
    EXPERIMENT = "experiment"
    #: the plan's space heat on metered heat: no room air in the sample (R10-COP-GATE item E)
    METERED_SPACE_HEAT = "metered_space_heat"
    #: a running-draw ceiling sample of a draw-range experiment
    CEILING = "ceiling"
    #: the tank's draws and usage hours (no room air; occupied)
    TANK_DRAW = "tank_draw"
    #: the defrost derate's delivered-over-asked ratio
    DELIVERED_RATIO = "delivered_ratio"


#: The plan's space heat with no meter on it: replayed over the interval, read at its end, or asked by an experiment.
_UNMETERED_SPACE = frozenset({Sample.SPACE_HEAT, Sample.PUMP_READING, Sample.EXPERIMENT})
#: Kinds a room source falsifies: every one the room's own air decides.
_ROOM_KINDS = frozenset({Sample.ROOM_AIR, Sample.OCCUPANCY, Sample.COMFORT}) | _UNMETERED_SPACE
#: Kinds that take the interval's heat for the house's: a tank charge nobody asked for falsifies them, as does a gap.
_SPACE_KINDS = frozenset({Sample.SPACE_HEAT, Sample.PUMP_READING, Sample.METERED_SPACE_HEAT, Sample.STORE, Sample.DELIVERED_RATIO})
#: Kinds the open-window detector refuses: every one with room air in it.
_ROOM_AIR_KINDS = _ROOM_KINDS | {Sample.CEILING}
#: Kinds that read the pump's water or the room at one instant: a defrost spoils them until the water has recovered.
#: Every kind but these and the metered heat replays the interval, whose derate carries the defrost's loss, or reads
#: a room or an idle tank.
_INSTANT_KINDS = frozenset({Sample.STORE, Sample.PUMP_READING, Sample.CEILING, Sample.COMFORT})
#: Kinds a defrost refuses only while it stands. What an ended one cost is in the metered heat, and below 0 degC
#: nothing else brings it into the COP; an experiment runs for hours, and would never end in frost.
_STANDING_KINDS = _INSTANT_KINDS | {Sample.METERED_SPACE_HEAT, Sample.EXPERIMENT}
#: Kinds an away period falsifies: the occupancy-borne ones.
_AWAY_KINDS = frozenset({Sample.OCCUPANCY, Sample.COMFORT, Sample.TANK_DRAW})
#: Kinds a standing space pump falsifies: each replays or scores heat the plan
#: believes reached a room. The comfort and the occupancy kind go with them: a
#: room warm with no water moving says nothing of the curve, nor that the
#: resident is content with what the plan did (R12-OWNER-CIRCULATION-PLANNING).
_PUMPED_KINDS = _ROOM_KINDS | {Sample.METERED_SPACE_HEAT}


@dataclass(frozen=True)
class Facts:
    """The cycle's plant-wide facts, built by the coordinator per ask."""

    external_heat: bool = False
    #: ``PumpSignals.freeze_reason``: online, fault, cooling mode
    signals: str | None = None
    #: a defrost stands now, or stood since the sample opened and too recently (:data:`DEFROST_RECOVERY`)
    defrosting: bool = False
    defrosted: bool = False
    #: configured readings that are unusable: key -> problem
    unusable: Mapping[str, str] = field(default_factory=dict)
    #: room readings that are not the room (``room_trust``): key -> reason
    misplaced: Mapping[str, str] = field(default_factory=dict)
    ventilation: bool = False
    #: the boost freeze's reason while it holds, else None
    boost: str | None = None
    #: the early cut, the supply hold or the unmetered power (``_tail_freeze``)
    tail: str | None = None
    away: bool = False
    away_recovery: bool = False
    #: ``hybrid_source``: the source delivers, manual control is on, or its availability is unknown or stale
    hybrid_source: bool = False
    #: ``hybrid_source``: the modelled source charge into a store is above zero
    hybrid_store_charge: bool = False
    #: ``hybrid_source``: the source owns hot water and is available
    hybrid_owns_dhw: bool = False
    #: ``room_source``: any slot delivered a mean above the 0.05 kW noise floor
    room_source_releasing: bool = False
    #: ``room_source``: a probe is stale or unreadable, or a flag was on past 12 h
    room_source_unknown: bool = False
    #: ``circulation.flow_of``: :data:`PUMP_STILL`, :data:`PUMP_MIXED`, or None: it ran, or no tank is proven to stand between
    space_pump: str | None = None


@dataclass(frozen=True)
class Evidence:
    """The interval's local evidence, each field computed by the module holding its inputs."""

    #: ``heat_energy``: an unobserved interval the plan put no hot water in, over which the tank rose
    unplanned_charge: bool = False
    #: ``heat_energy``: the duty reading of this house missed the interval, so nobody knows what it served
    duty_missed: bool = False
    #: ``draw_range``: the experiment's draw sat at the running floor in force
    at_running_floor: bool = False
    #: ``dhw_learning``: the interval starts or ends on a heated sample of an open charge
    charge_open: bool = False
    #: ``accuracy``: ``MeasuredCop.scale_response`` reads the ask ignored
    ask_ignored: bool = False
    #: ``room_source``: whether the caller accounts for (or ignores) room-source heat
    room_heat: str = ROOM_HEAT_UNSEEN


NO_EVIDENCE = Evidence()
ACCOUNTED_ROOM_EVIDENCE = Evidence(room_heat=ROOM_HEAT_ACCOUNTED)
EXCLUDED_ROOM_EVIDENCE = Evidence(room_heat=ROOM_HEAT_EXCLUDED)


def cop_sample(metered: bool) -> Sample:
    """The kind of a COP sample: its heat ``metered``, or the draw alone read against the ask."""
    return Sample.METERED_SPACE_HEAT if metered else Sample.PUMP_READING


#: The additive reasons, after the shared ones and in this order: each with
#: the kinds it refuses and the fact or evidence that raises it. An away
#: setback sits below the floor the curve tracker reads and the recovery
#: climbs back through it, so the recovery refuses the comfort kind alone.
_ADDITIVE: tuple[tuple[str, frozenset[Sample], Callable[[Facts, Evidence], bool]], ...] = (
    (REASON_AWAY, _AWAY_KINDS, lambda f, e: f.away),
    (REASON_AWAY_RECOVERY, frozenset({Sample.COMFORT}), lambda f, e: f.away_recovery),
    # A second heat source (#4001): heat the pump did not supply, so every
    # kind with the house's response in it idles (design 558aa60aa6 4a, D8).
    (REASON_HYBRID_SOURCE, _PUMPED_KINDS | {Sample.STORE}, lambda f, e: f.hybrid_source),
    (REASON_HYBRID_STORE_CHARGE, frozenset({Sample.PLANT, Sample.STORE}), lambda f, e: f.hybrid_store_charge),
    (REASON_HYBRID_OWNS_DHW, frozenset({Sample.TANK_DRAW, Sample.PLANT}), lambda f, e: f.hybrid_owns_dhw),
    (REASON_ROOM_SOURCE_UNMODELLED, _ROOM_KINDS,
     lambda f, e: f.room_source_unknown and e.room_heat != ROOM_HEAT_EXCLUDED),
    (REASON_ROOM_SOURCE, _ROOM_KINDS,
     lambda f, e: f.room_source_releasing and e.room_heat == ROOM_HEAT_UNSEEN),
    # The delivered ratio reads the whole meter against a space ask: a tank charge is no derate (#3760).
    (REASON_UNPLANNED_CHARGE, _SPACE_KINDS | {Sample.EXPERIMENT}, lambda f, e: e.unplanned_charge),
    # An excursion that is over ends no experiment, which runs for hours; each of its ticks is one sample of many.
    (REASON_DUTY_MISSED, _SPACE_KINDS, lambda f, e: e.duty_missed),
    (REASON_AT_RUNNING_FLOOR, frozenset({Sample.CEILING}), lambda f, e: e.at_running_floor),
    (REASON_CHARGE_OPEN, frozenset({Sample.TANK_DRAW}), lambda f, e: e.charge_open),
    (REASON_ASK_IGNORED, frozenset({Sample.DELIVERED_RATIO}), lambda f, e: e.ask_ignored),
    # ``_unpumped`` holds these two for every other kind; the ratio skips the shared reasons.
    (REASON_SPACE_PUMP_STILL, frozenset({Sample.DELIVERED_RATIO}), lambda f, e: f.space_pump == PUMP_STILL),
    (REASON_SPACE_PUMP_MIXED, frozenset({Sample.DELIVERED_RATIO}), lambda f, e: f.space_pump == PUMP_MIXED),
)


def reason(
    facts: Facts, keys: tuple[str, ...], sample: Sample, evidence: Evidence = NO_EVIDENCE
) -> str | None:
    """Why a ``sample`` over ``keys`` must not be folded this interval, or ``None``.

    The delivered ratio answers its own reason alone (#944): the caller's
    power gate owns the shared reasons and exempts ``defrosting``, the
    derate's own input.
    """
    if sample is not Sample.DELIVERED_RATIO:
        shared = _shared(facts, keys, sample)
        if shared is not None:
            return shared
    return next(
        (why for why, kinds, raised in _ADDITIVE if sample in kinds and raised(facts, evidence)),
        None,
    )


def off_plan(why: str | None) -> bool:
    """Whether a room sample refused for ``why`` saw other heat than the plan's.

    A defrost and a still space pump are the pump's ordinary running, and a
    reading that cannot be used (``problem:key``) says nothing of the heat.
    """
    return why is not None and ":" not in why and why not in (
        REASON_DEFROSTING, REASON_SPACE_PUMP_STILL, REASON_SPACE_PUMP_MIXED)


def sensors_unsound(facts: Facts, keys: tuple[str, ...]) -> str | None:
    """Why the readings themselves cannot be trusted, or ``None``: a fault, an offline pump, an unusable reading.

    What the plant did (a defrost, a boost, cooling) is no fault of a sensor (#5412)."""
    if facts.signals is not None and facts.signals != REASON_COOLING:
        return facts.signals
    return next((f"{facts.unusable[k]}:{k}" for k in keys if k in facts.unusable), None)


#: How long after a defrost the pump's water is still not its steady running's.
DEFROST_RECOVERY = timedelta(minutes=30)
#: Of a sample's own length, what a state seen only between reads may have stood in it: the sample is not further off than that.
STOOD_SHARE = 0.05
#: A state that keeps passing between reads for longer than this, hours, is a signal that flaps.
FLAP_BLIND_H = 3.0
#: ... where it passes at least this often, hours. Offline is the connection's word and not the pump's, so it may come seldom.
FLAP_GAP_H, OFFLINE_GAP_H = 1.0, 3.0


class Stood:
    """When each plant state that refuses a sample last stood: a sample asks with its own opening (:meth:`since`).

    Told by the cycle's own read (:meth:`observe`) and by the state changes
    between two reads (:meth:`saw`), the only sight of a state that came and
    went there (#5347). What came and went counts by how long it stood: twenty
    seconds offline falsify no hour. A signal that flaps (``FLAP_BLIND_H``) says
    nothing of the pump, and until a read finds it standing it counts for
    nothing, or a house with a poor connection would never learn. A defrost is
    no such signal and counts however short: the water is cold for long after.
    """

    def __init__(self) -> None:
        #: Per state, the last read that found it; of a defrost, the last instant it was seen at all.
        self._seen: dict[str, datetime] = {}
        #: Per state, each time it came and went between two reads in the last day: (began, ended).
        self._passed: dict[str, list[tuple[datetime, datetime]]] = {}
        self._at: datetime | None = None

    def saw(self, why: str, began: datetime | None, ended: datetime) -> None:
        """``why`` stood up to ``ended``, where it stopped or changed its word; an unknown beginning (``None``) is the last read's."""
        if why == REASON_DEFROSTING:
            self._seen[why] = ended
        spans, began = self._passed.setdefault(why, []), began or self._at or ended
        spans.append((max(began, spans[-1][1], key=utc_instant) if spans else began, ended))

    def observe(self, now: datetime, standing: Iterable[str]) -> None:
        """Close the interval ending at this cycle's read, ``standing`` being what it found.

        A mark ahead of ``now`` (the clock was set back) is taken as now, and ages from here."""
        self._at, stands = now, dict.fromkeys(standing, now)
        self._seen = {why: not_ahead(at, now) or now for why, at in self._seen.items()} | stands
        back = {why: [(began, min(ended, now)) for began, ended in spans if utc_elapsed_seconds(now, ended) < 86400.0]
                for why, spans in self._passed.items()}
        self._passed = {why: spans for why, spans in back.items() if spans and why not in stands}

    def since(self, opened: datetime, now: datetime) -> frozenset[str]:
        """The states that stood at ``opened`` or after it; a defrost, within ``DEFROST_RECOVERY`` of ``now`` too.

        So a long interval looks no further back for one than a short interval does."""
        recovering = utc_shift(now, -DEFROST_RECOVERY)
        recent = max(opened, recovering, key=utc_instant)
        found = {why for why, at in self._seen.items() if departed(((why, at),), recent if why == REASON_DEFROSTING else opened)}
        return frozenset(found | {why for why in self._passed if why != REASON_DEFROSTING and self._falsifies(why, opened, now)})

    def passed(self, why: str | None) -> bool:
        """Whether ``why`` is such a state and this cycle's read did not find it: it came and went."""
        return why is not None and (why in self._seen or why in self._passed) and self._seen.get(why) != self._at

    def still(self, why: str | None) -> str | None:
        """``why``, unless it is a state that has passed."""
        return None if self.passed(why) else why

    def _falsifies(self, why: str, opened: datetime, now: datetime) -> bool:
        """Whether ``why`` stood between reads for more than ``STOOD_SHARE`` of the sample opened at ``opened``, and does not flap."""
        spans = self._passed[why]
        stood = sum(max(0.0, utc_elapsed_seconds(ended, max(began, opened, key=utc_instant))) for began, ended in spans)
        if stood <= STOOD_SHARE * utc_elapsed_seconds(now, opened):
            return False
        run, gap = (began := spans[-1][1]), OFFLINE_GAP_H if why == REASON_OFFLINE else FLAP_GAP_H
        for _, ended in reversed(spans):
            if utc_elapsed_seconds(began, ended) > gap * 3600.0:
                break
            began = ended
        return utc_elapsed_seconds(run, began) <= FLAP_BLIND_H * 3600.0


_STOOD: WeakKeyDictionary[Any, Stood] = WeakKeyDictionary()


def stood_of(coord: Any) -> Stood:
    """The marks of ``coord``'s pump, made on first use."""
    return _STOOD.get(coord) or _STOOD.setdefault(coord, Stood())


def _unpumped(facts: Facts, sample: Sample) -> str | None:
    """Why the space pump refuses ``sample``. A store reads its own water, so it is refused only
    over a change: a stand is as good a window for it as a run."""
    if facts.space_pump == PUMP_MIXED and (sample in _PUMPED_KINDS or sample is Sample.STORE):
        return REASON_SPACE_PUMP_MIXED
    return REASON_SPACE_PUMP_STILL if facts.space_pump == PUMP_STILL and sample in _PUMPED_KINDS else None


def _shared(facts: Facts, keys: tuple[str, ...], sample: Sample) -> str | None:
    """The reasons every kind but the delivered ratio answers, in root-cause order."""
    if facts.external_heat:
        return REASON_EXTERNAL_HEAT
    # v5.3.0: the plant-wide freezes, from the heat pump's own signals.
    # They have a shape the key loop below cannot express: that loop asks
    # "is the reading the caller named unusable" and freezes on the
    # *absence* of a measurement, while these freeze on the *presence*
    # of one -- the online flag says False, the fault flag says True,
    # the mode says cooling. Each is a healthy, fresh reading that
    # happens to be bad news and makes the whole interval misleading
    # rather than one sensor unreadable, so they are not scoped to the
    # caller's keys either, and they sit ahead of the key loop as the
    # root cause when both fire: reporting the symptom would send a
    # user looking at the wrong thing. See ``pump_signals.py`` for why
    # the absence of these signals never freezes anything.
    if facts.signals is not None:
        return facts.signals
    # #944 (round-4 D7-03): a fourth presence condition, kept out of
    # ``freeze_reason`` because the derate still folds these intervals
    # (the settlement exempts the reason it causes). A defrost reverses
    # the cycle -- the interval's heat is negative while the learners
    # replay the commanded power as if it had flowed -- and happens
    # below the frost band too, where the COP learner's guard ends.
    if facts.defrosting and sample in _STANDING_KINDS or facts.defrosted and sample in _INSTANT_KINDS:
        return REASON_DEFROSTING
    # An unusable input outranks ventilation deliberately: the heat-loss
    # learner treats "ventilation" as a pass-through to keep feeding
    # the detector, and a flatline fed through that pass would
    # drive the very detector that froze everything. With the input
    # check first, the latch simply holds until real data returns.
    #
    # v5.1.3: freeze on ANY unusable reading, not only ``stale``.
    # ``_update_current_state`` deliberately PINS the last good value when
    # a read fails: right for the *input*, fatal for a *learner*, which
    # then reads a frozen number as thermal behaviour and persists it (a
    # dropped Zigbee sensor walked the house heat-loss scale from 1.0 to
    # ~0.37 inside 48 h). The coordinator lists a reading here only when it
    # has an entity: a slot the user never configured reads
    # ``not_configured`` with none and must NOT freeze learning.
    for key in keys:
        problem = facts.unusable.get(key)
        if problem is not None:
            return f"{problem}:{key}"
        if sample in _ROOM_AIR_KINDS and key in facts.misplaced:
            return f"{facts.misplaced[key]}:{key}"
    # Ahead of "ventilation", which the heat-loss learner looks past to feed
    # the detector: a tripped detector fed the replay of heat that never
    # reached the room would eat hours in which nothing was observed.
    if (unpumped := _unpumped(facts, sample)) is not None:
        return unpumped
    # #26: training on an open window teaches a phantom heat loss the
    # house does not have -- measured in degC-scale residuals, far above
    # any learning signal. A sample with no room air in it is untouched.
    if sample in _ROOM_AIR_KINDS and facts.ventilation:
        return REASON_VENTILATION
    # #1935: boost space heating -- either surface -- actuates heat the
    # plan's trajectory never assumed, so every residual is warm-side
    # garbage. Ranked below "ventilation" deliberately: that is the one
    # reason the heat-loss learner looks past (its pass-through feeds the
    # window CUSUM), and a boost window must not starve the detector.
    if facts.boost is not None:
        return facts.boost
    # The early cut, then the held supply write, then the unmetered power
    # (``coordinator._tail_freeze``): each an interval that did not run the
    # commanded power.
    return facts.tail

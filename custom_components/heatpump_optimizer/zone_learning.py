"""Each zone's own share of the house's heat loss, learned from its own thermometer.

``house_heat_loss_scale`` owns the level. On one or two floors it is fitted on
the first zone, the one the indoor thermometer reads, and on zone groups on the
heat balance of the whole house. Every zone after the first that has a thermometer
fits one ratio on its configured loss. The conductance between zones is
declared and never fitted.

A replay on fixed heat shares books the heat of a closed group to an open one.
So with zone groups each group's share is weighed by the part of the interval
its rooms called (``replay_params``), in every replay. Where any group's calling
is unknown the shares stay as configured, and only the level learns.

``GroupWatch`` holds what the cycles saw of the groups. The rest is values in,
values out: the coordinator asks the freeze question, replays the interval,
applies and saves.
"""
from __future__ import annotations

from collections import deque
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime
from typing import Any, NamedTuple
from weakref import WeakKeyDictionary

import numpy as np

from .const import (
    CONF_LOWER_FLOOR_TEMP_ENTITY, DEFAULT_LOWER_FLOOR_LOSS_RATIO, LOWER_FLOOR_LOSS_RATIO_MAX, LOWER_FLOOR_LOSS_RATIO_MIN,
)
from . import mixing_valve, room_history
from .fabric_learning import (
    HOUSE_LOSS_ALPHA, HOUSE_LOSS_MIN_DELTA, LEARNER_TRUST_REGION, loss_residual_rejected, reanchor_zones, sensor_changed,
)
from .rooms import RoomReading
from .thermal_model import ThermalParameters, ThermalState, is_sunlit_interval, learner_newton_step
from .zone_groups import ZoneGroupSpec, house_temperatures, zone_arrays, zone_temperatures

#: The lower floor's key among the splits. No group id has a space, so no group can take it.
LOWER = "lower floor"


class Split(NamedTuple):
    """One zone's learned ratio on its configured loss, and the samples behind it."""

    ratio: float = DEFAULT_LOWER_FLOOR_LOSS_RATIO
    samples: int = 0


class SplitZone(NamedTuple):
    """A zone whose ratio can be measured: its loss, its mass and its temperature's place in a state.

    ``sensor_keys`` are the entry's inputs whose loss freezes it; a group's
    thermometer is none of them, and ``index`` is that group's.
    """

    zone_id: str
    base_u: float
    capacity: float
    sensor_keys: tuple[str, ...] = ()
    index: int = 0

    def air_c(self, state: ThermalState) -> float:
        return state.zone_temperatures[self.index] if self.index and state.zone_temperatures else state.lower_floor_temperature


def split_zones(params: ThermalParameters, config: Any) -> tuple[SplitZone, ...]:
    """The zones after the first that have their own thermometer: groups, or the lower floor, or none."""
    if params.nzone_active:
        return tuple(
            SplitZone(group.group_id, base, group.thermal_mass_kwh_per_k, index=i)
            for i, (group, base) in enumerate(zip(params.zone_groups, params.zone_loss_bases)) if i and group.sensor_entity)
    if not params.two_zone_enabled or not config.lower_floor_temp_entity:
        return ()
    return (SplitZone(LOWER, params.lower_floor_heat_loss, params.lower_floor_thermal_mass, (CONF_LOWER_FLOOR_TEMP_ENTITY,)),)


def clipped(ratio: float) -> float:
    return float(np.clip(ratio, LOWER_FLOOR_LOSS_RATIO_MIN, LOWER_FLOOR_LOSS_RATIO_MAX))


def measurable(
    zones: Sequence[SplitZone], opening: ThermalState, held: Mapping[str, str] | None = None,
) -> tuple[SplitZone, ...]:
    """The zones a dark interval opened far enough above the outdoor temperature to fit, less those ``held`` back."""
    if is_sunlit_interval(opening.solar_radiation):
        return ()
    return tuple(z for z in zones if z.zone_id not in (held or {}) and not z.air_c(opening) - opening.outdoor_temperature < HOUSE_LOSS_MIN_DELTA)


def fold_splits(
    zones: Sequence[SplitZone], held: Mapping[str, Split], scale: float,
    opening: ThermalState, observed: ThermalState, predicted: ThermalState, dt_h: float,
) -> Iterator[tuple[str, Split, float, float]]:
    """``(zone, new split, residual, target ratio)`` of each zone the interval teaches."""
    for zone in zones:
        residual = zone.air_c(observed) - zone.air_c(predicted)
        if not np.isfinite(residual) or loss_residual_rejected(residual, f"{zone.zone_id} loss"):
            continue
        was = held.get(zone.zone_id, Split())
        step = learner_newton_step(
            was.ratio, zone.base_u * scale, zone.capacity, residual,
            zone.air_c(opening) - opening.outdoor_temperature, dt_h,
            trust_region=LEARNER_TRUST_REGION, alpha=HOUSE_LOSS_ALPHA)
        if step is not None:
            yield zone.zone_id, Split(clipped(step[1]), was.samples + 1), residual, step[0]


class _Cycle(NamedTuple):
    """What one cycle saw: when, and per group the part of its rooms calling, None where unknown."""

    at: datetime
    calls: tuple[float | None, ...]
    read: tuple[bool, ...]


class GroupWatch:
    """What the cycles saw of one house's groups, and the one replay its learners share."""

    def __init__(self) -> None:
        #: Longer than any learned interval: ten hours of the shortest cycles.
        self.cycles: deque[_Cycle] = deque(maxlen=64)
        self.calls: tuple[float | None, ...] = ()
        self.read: tuple[bool, ...] = ()
        #: Why each group's ratio stands still, ``code:group``; a group that learns is absent.
        self.held: dict[str, str] = {}
        self.replayed: tuple[tuple[Any, ...], Any] | None = None

    def observe(
        self, state: ThermalState, params: ThermalParameters, temps: Sequence[float | None], rooms: Sequence[RoomReading],
    ) -> None:
        """This cycle's readings, onto ``state``: a group nothing reads keeps the temperature it had."""
        carried, _slab = zone_temperatures(params, state)
        state.zone_temperatures = tuple(float(c if t is None else t) for t, c in zip(temps, carried.tolist()))
        self.read, self.calls = tuple(t is not None for t in temps), group_calls(params.zone_groups, rooms)

    def close(self, at: datetime) -> None:
        """Keep this cycle's readings as the opening of the interval that starts ``at``."""
        self.cycles.append(_Cycle(at.astimezone(UTC), self.calls, self.read))

    def over(self, start: datetime, end: datetime) -> tuple[tuple[float | None, ...], tuple[bool, ...]]:
        """Each group's calling from ``start`` to ``end``, and whether its thermometer read at both.

        A cycle's calling holds until the next cycle. Unknown in any part is unknown.
        """
        start, end = start.astimezone(UTC), end.astimezone(UTC)
        opened = max((i for i, c in enumerate(self.cycles) if c.at <= start), default=None)
        if opened is None:
            return (None,) * len(self.read), (False,) * len(self.read)
        rows = [c for i, c in enumerate(self.cycles) if i >= opened and (i <= opened or c.at < end)]
        edges = [start, *(c.at for c in rows[1:]), max(end, rows[-1].at)]
        spans = [(b - a).total_seconds() for a, b in zip(edges, edges[1:])]
        weights = np.array(spans) / sum(spans) if sum(spans) > 0.0 else np.eye(len(rows))[-1]
        calls = tuple(
            None if None in column else float(np.dot(weights, column)) for column in zip(*(c.calls for c in rows)))
        return calls, tuple(a and b for a, b in zip(rows[0].read, self.read))


_WATCHES: WeakKeyDictionary[Any, GroupWatch] = WeakKeyDictionary()


def watch_of(owner: Any) -> GroupWatch:
    """``owner``'s (a coordinator's) record, made on first use."""
    return _WATCHES.setdefault(owner, GroupWatch())


def group_calls(groups: Sequence[ZoneGroupSpec], readings: Sequence[RoomReading]) -> tuple[float | None, ...]:
    """The part of each group's thermostats that call for heat now; None where one does not say, or it has none.

    A plain sensor says nothing beside a thermostat. A group without an emitter takes no heat, so it is known.
    """
    said = {r.entity_id: r.calling if r.problem is None else None for r in readings if r.entity_id.startswith("climate.")}

    def share(group: ZoneGroupSpec) -> float | None:
        if not group.emitter_share:
            return 1.0
        calls = [said.get(room) for room in group.rooms if room.startswith("climate.")]
        return sum(map(bool, calls)) / len(calls) if calls and None not in calls else None

    return tuple(share(group) for group in groups)


def replay_params(params: ThermalParameters, calls: Sequence[float | None]) -> ThermalParameters:
    """``params`` with each group's heat weighed by its calling, for a replay; as they are where one is unknown.

    Behind a valve a closed circuit draws nothing, so the open ones'
    conductance is the open part of the design's. With no group calling, the heat splits as configured.
    """
    known = [c for c in calls if c is not None]
    shares = [g.emitter_share * c for g, c in zip(params.zone_groups, known)]
    if len(known) != len(params.zone_groups) or not sum(shares) > 0.0:
        return params
    open_part = sum(shares) / sum(g.emitter_share for g in params.zone_groups)
    return replace(
        params, zone_groups=tuple(replace(g, emitter_share=kw) for g, kw in zip(params.zone_groups, shares)),
        emitter_design_delta_t=params.emitter_design_delta_t / (
            open_part if mixing_valve.is_throttling(params.mixing_valve_mode) else 1.0))


def carried(params: ThermalParameters, state: ThermalState, end: ThermalState | None, read: Sequence[bool]) -> ThermalState:
    """``state`` with what no thermometer gives, at the replay's ``end``: each slab, and the air of the groups not ``read``.

    Without a replay the slabs are the house's one again.
    """
    if end is None or end.zone_temperatures is None:
        return replace(state, zone_slab_temperatures=None)
    air, _slab = zone_temperatures(params, state)
    return replace(
        state, zone_slab_temperatures=end.zone_slab_temperatures,
        zone_temperatures=tuple(float(own if ok else model) for own, model, ok in zip(air, end.zone_temperatures, read)))


def house_slab_c(params: ThermalParameters, state: ThermalState) -> float | None:
    """The groups' slabs as the house's one, by mass; None with no slab, or none carried yet."""
    if state.zone_slab_temperatures is None:
        return None
    slab = house_temperatures(zone_arrays(params.zone_groups), *zone_temperatures(params, state))[3]
    return None if slab is None else float(slab)


def held_back(
    params: ThermalParameters, calls: Sequence[float | None], read: Sequence[bool], report: Mapping[str, Any] | None,
) -> dict[str, str]:
    """The groups after the first whose ratio may not learn, each with why: ``code:group``, the group that holds it back.

    ``calls`` and ``read`` are ``GroupWatch.over``'s, ``report`` the cached :func:`report`. A group beside an unread one would book that one's error as
    its own loss. A group with an emitter learns at ``separable`` alone.
    """
    groups = params.zone_groups
    unknown = next((g.group_id for g, c in zip(groups, calls) if c is None), None)
    joined = zone_arrays(groups).conductance > 0.0
    verdicts = {} if report is None else report["groups"]
    held = {}
    for i, group in enumerate(groups[1:], 1):
        own = group.group_id
        unread = next((groups[j].group_id for j in np.flatnonzero(joined[i]) if not read[j]), None)
        verdict = verdicts.get(own, {})
        code = verdict.get("verdict", "short_history") if group.emitter_share else "separable"
        why = ("no_sensor", own) if not group.sensor_entity else ("unread", own) if not read[i] else (
            "neighbour_unread", unread) if unread is not None else ("calling_unknown", unknown) if unknown is not None else (
            code, verdict.get("collinear_with") or own)
        if why[0] != "separable":
            held[own] = ":".join(why)
    return held


def _mean_of(columns: Sequence[np.ndarray]) -> np.ndarray:
    """The mean of the values that are there, row by row; NaN where none is."""
    there = ~np.isnan(columns)
    n = there.sum(axis=0)
    return np.divide(np.where(there, columns, 0.0).sum(axis=0), n, out=np.full(n.shape, np.nan), where=n > 0)


#: Two groups whose calling moves together this closely are named in the report.
_PAIR_R = 0.7


def group_identifiability_report(history: room_history.History, groups: Sequence[ZoneGroupSpec]) -> dict[str, Any]:
    """``room_history.identifiability_report``, and with groups the same question of each group's rooms averaged.

    ``groups`` holds, by id, the verdict and its figures, None where the
    verdict came before them. ``a_per_h`` is a fitted rate and not the group's loss over its mass.
    """
    rooms = room_history.identifiability_report(history)
    if not groups:
        return rooms
    mapped = {g.group_id: [history.rooms[room] for room in g.rooms if room in history.rooms] for g in groups}
    mapped = {name: columns for name, columns in mapped.items() if columns}
    calls = {name: _mean_of([room_history.call_fractions(c["call"]) for c in columns]) for name, columns in mapped.items()}
    r = room_history.correlations(calls)
    names = list(calls)

    def group_row(group: ZoneGroupSpec) -> dict[str, Any]:
        name = group.group_id
        row: dict[str, Any] = {
            "verdict": "no_history" if group.rooms else "no_rooms",
            "source": "rooms" if name in calls else "sensor_only" if group.sensor_entity else "none",
            "pairs": 0, "call_share": None, "max_collinear_r": None, "collinear_with": None,
            "a_per_h": None, "b_k_per_h": None, "t": None}
        if name not in calls:
            return row
        temps = _mean_of([np.array([np.nan if v is None else v for v in c["t"]], dtype=float) for c in mapped[name]])
        found = room_history.separability(history, name, [None if np.isnan(t) else t for t in temps.tolist()], calls, r)
        share, others = calls[name][~np.isnan(calls[name])], r[names.index(name)][~np.isnan(r[names.index(name)])]
        return {
            **row, **{key: found[key] for key in ("pairs", "a_per_h", "b_k_per_h", "t") if key in found},
            "verdict": found["code"], "collinear_with": found.get("with"),
            "call_share": round(float(share.mean()), 3) if share.size else None,
            "max_collinear_r": round(float(others.max()), 3) if others.size else None}

    pairs = sorted(
        ((-float(r[i, j]), i, j) for i in range(len(names)) for j in range(i + 1, len(names)) if r[i, j] >= _PAIR_R))
    return {**rooms, "groups": {g.group_id: group_row(g) for g in groups}, "collinear_pairs": [
        {"a": names[i], "b": names[j], "r": round(-minus, 3)} for minus, i, j in pairs[:32]]}


def stored_splits(stored: Mapping[str, Any], groups: Sequence[ZoneGroupSpec]) -> dict[str, Split]:
    """Each group's split as saved, one per group after the first; a group the store does not hold starts unlearned."""

    def read(key: str) -> Mapping[str, Any]:
        held = stored.get(f"zone_loss_{key}")
        return held if isinstance(held, Mapping) else {}

    ratios, samples = read("ratios"), read("samples")
    return {g.group_id: Split(clipped(float(ratios[g.group_id])), int(samples.get(g.group_id, 0)))
            if g.group_id in ratios else Split() for g in groups[1:]}


def saved_splits(params: ThermalParameters, splits: Mapping[str, Split]) -> dict[str, Any]:
    """The groups' splits and what they were fitted against, as the store keeps them; nothing without groups."""
    if not params.nzone_active:
        return {}
    rows = [(g, base, splits.get(g.group_id, Split())) for g, base in zip(params.zone_groups, params.zone_loss_bases)][1:]
    return {
        "zone_loss_ratios": {g.group_id: split.ratio for g, _base, split in rows},
        "zone_loss_samples": {g.group_id: split.samples for g, _base, split in rows},
        "zone_loss_anchors": {g.group_id: base for g, base, _split in rows},
        "zone_loss_entities": {g.group_id: g.sensor_entity for g, _base, _split in rows},
    }


def published(params: ThermalParameters, splits: Mapping[str, Split]) -> dict[str, Any]:
    """The thermal parameters ``splits`` stand for."""
    return {"lower_floor_loss_ratio": splits[LOWER].ratio, **({} if not params.nzone_active else {
        "zone_loss_ratios": (1.0, *(splits.get(g.group_id, Split()).ratio for g in params.zone_groups[1:]))})}


def swapped_groups(params: ThermalParameters, stored: Mapping[str, Any]) -> tuple[str, ...]:
    """The groups whose thermometer is another one than their stored ratio was fitted on."""
    was = stored.get("zone_loss_entities")
    return tuple(g.group_id for g in params.zone_groups[1:] if isinstance(was, Mapping)
                 and sensor_changed(was.get(g.group_id), g.sensor_entity or ""))


def reanchor_groups(
    params: ThermalParameters, level: tuple[float, int], splits: Mapping[str, Split], stored: Mapping[str, Any],
    total_then: float, void: bool,
) -> tuple[tuple[float, int], dict[str, Split]] | None:
    """The level and the groups' splits against the losses now configured (``reanchor_zones``); ``None`` below the gate.

    ``total_then`` is the house's stored total at the ratios in ``splits``. A
    group the store has no loss for counts within the first zone's, which only the level reads.
    """
    held = stored.get("zone_loss_anchors")
    then = held if isinstance(held, Mapping) else {}
    groups = params.zone_groups[1:]
    new = reanchor_zones(
        level, {g.group_id: splits[g.group_id] for g in groups},
        (total_then, tuple(float(then.get(g.group_id) or 0.0) for g in groups)),
        (params.house_heat_loss_base, params.zone_loss_bases[1:]), void)
    return None if new is None else (new[0], {name: Split(*split) for name, split in new[1].items()})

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

import copy
from collections import deque
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import Any, NamedTuple
from weakref import WeakKeyDictionary

import numpy as np

from .const import (
    CONF_LOWER_FLOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, DEFAULT_LOWER_FLOOR_LOSS_RATIO, HEAT_LOSS_LEARNERS, LOWER_FLOOR_LOSS_RATIO_MAX,
    LOWER_FLOOR_LOSS_RATIO_MIN, finite_float,
)
from . import mixing_valve, room_history
from .fabric_learning import (
    HOUSE_LOSS_ALPHA, HOUSE_LOSS_MIN_DELTA, LEARNER_TRUST_REGION, loss_residual_rejected, reanchor_zones, sensor_changed, swapped_learners,
)
from .rooms import RoomReading
from .thermal_model import (
    ThermalModel, ThermalParameters, ThermalState, heat_loss_basis_voids, is_sunlit_interval, learner_newton_step,
)
from .zone_groups import ZoneGroupSpec, house_temperatures, zone_arrays, zone_temperatures

#: The lower floor's key among the splits. No group id has a space, so no group can take it, as one could take ``lower``.
LOWER = "lower floor"


class Split(NamedTuple):
    """One zone's learned ratio on its configured loss, and the samples behind it."""

    ratio: float = DEFAULT_LOWER_FLOOR_LOSS_RATIO
    samples: int = 0


class SplitZone(NamedTuple):
    """A zone whose ratio can be measured: its loss, its mass and its temperature's place in a state.

    ``sensor_keys`` are the entry's inputs whose loss freezes it; a group's
    thermometer is none of them. ``place`` is the zone's among ``ThermalParameters.zones``.
    """

    zone_id: str
    base_u: float
    capacity: float
    sensor_keys: tuple[str, ...] = ()
    place: int = 0

    def air_c(self, state: ThermalState) -> float:
        return state.zone_temperatures[self.place] if self.place and state.zone_temperatures else state.lower_floor_temperature


def split_keys(params: ThermalParameters) -> tuple[str, ...]:
    """The key each zone after the first has among the splits: a group's id, and ``LOWER`` for the lower floor."""
    return tuple(g.group_id for g in params.zone_groups[1:]) or (LOWER,) * (len(params.zones) - 1)


def inputs_set(key: str, config: Any) -> bool:
    """Whether the entry names the thermometer the zone at ``key`` needs of it: the lower floor's. A group names its own."""
    return key != LOWER or bool(config.lower_floor_temp_entity)


def split_zones(params: ThermalParameters, config: Any) -> tuple[SplitZone, ...]:
    """The zones after the first that have their own thermometer."""
    rows = zip(split_keys(params), params.zones[1:], params.zone_loss_bases[1:])
    return tuple(
        SplitZone(key, base, zone.thermal_mass_kwh_per_k, (CONF_LOWER_FLOOR_TEMP_ENTITY,) if key == LOWER else (), place)
        for place, (key, zone, base) in enumerate(rows, 1)
        if inputs_set(key, config) and (key == LOWER or zone.sensor_entity))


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
    """What one cycle saw: when, as seconds since 1970, and per group the part of its rooms calling, None where unknown."""

    at: float
    calls: tuple[float | None, ...]
    read: tuple[bool, ...]


class GroupWatch:
    """What the cycles saw of one house's groups, and what holds their ratios back."""

    def __init__(self) -> None:
        #: Longer than any learned interval: ten hours of the shortest cycles.
        self.cycles: deque[_Cycle] = deque(maxlen=64)
        self.calls: tuple[float | None, ...] = ()
        self.read: tuple[bool, ...] = ()
        #: What the plan reads of each group this cycle, whoever may learn from it.
        self.seen: tuple[float | None, ...] = ()
        #: Why each group's ratio stands still, ``code:group``; a group that learns is absent.
        self.held: dict[str, str] = {}

    def observe(
        self, state: ThermalState, params: ThermalParameters, temps: Sequence[tuple[float | None, bool]], rooms: Sequence[RoomReading],
    ) -> None:
        """This cycle's readings (``inputs.read_groups``), onto ``state``: a group nothing reads keeps the temperature it had.

        Nothing without groups. ``read`` is the learners' answer, not the plan's."""
        if not params.nzone_active:
            return
        if state.zone_temperatures is not None or any(t is not None for t, _whole in temps):  # before the first reading a zone has none
            carried, _slab = zone_temperatures(params, state)
            state.zone_temperatures = tuple(float(c if t is None else t) for (t, _whole), c in zip(temps, carried.tolist()))
        self.seen = tuple(t for t, _whole in temps)
        self.read, self.calls = tuple(whole for _t, whole in temps), group_calls(params.zone_groups, rooms)

    def close(self, at: datetime) -> None:
        """Keep this cycle's readings as the opening of the interval that starts ``at``."""
        self.cycles.append(_Cycle(at.timestamp(), self.calls, self.read))

    def hold(self, params: ThermalParameters, start: datetime, end: datetime, report: Mapping[str, Any] | None) -> dict[str, str]:
        """What holds each group's ratio back over an interval (``held_back``), kept for the card's rows."""
        self.held = held_back(params, *self.over(start, end), report) if params.nzone_active else {}
        return self.held

    def over(self, start: datetime, end: datetime) -> tuple[tuple[float | None, ...], tuple[bool, ...]]:
        """Each group's calling from ``start`` to ``end``, and whether its thermometer read at both.

        A cycle's calling holds until the next cycle. Unknown in any part is unknown.
        """
        rows, weights = self._rows(start.timestamp(), end.timestamp())
        if not rows:
            return (None,) * len(self.read), (False,) * len(self.read)
        calls = tuple(None if None in column else float(np.dot(weights, column)) for column in zip(*(c.calls for c in rows)))
        return calls, tuple(a and b for a, b in zip(rows[0].read, self.read))

    def _rows(self, start: float, end: float) -> tuple[list[_Cycle], np.ndarray]:
        """The cycles in force from ``start`` to ``end`` and the part of it each holds; none from before the record."""
        opened = max((i for i, c in enumerate(self.cycles) if c.at <= start), default=None)
        if opened is None:
            return [], np.zeros(0)
        rows = [c for i, c in enumerate(self.cycles) if i >= opened and (i <= opened or c.at < end)]
        spans = np.diff([start, *(c.at for c in rows[1:]), end])
        return rows, spans / spans.sum() if spans.sum() > 0.0 else np.eye(len(rows))[-1]


_WATCHES: WeakKeyDictionary[Any, GroupWatch] = WeakKeyDictionary()


def watch_of(owner: Any, params: ThermalParameters) -> GroupWatch:
    """``owner``'s (a coordinator's) record, made on first use; without zone groups an empty one."""
    return _WATCHES.setdefault(owner, GroupWatch()) if params.nzone_active else GroupWatch()


def group_calls(groups: Sequence[ZoneGroupSpec], readings: Sequence[RoomReading]) -> tuple[float | None, ...]:
    """The part of each group's thermostats that call for heat now; None where one does not say, or it has none.

    A plain sensor says nothing beside a thermostat. A group without an emitter takes no heat, so it is known.
    """
    said = {r.entity_id: r.calling if r.problem is None else None for r in readings}

    def share(group: ZoneGroupSpec) -> float | None:
        if not group.emitter_share:
            return 1.0
        calls = [said.get(room) for room in group.rooms if room.startswith("climate.")]
        return sum(map(bool, calls)) / len(calls) if calls and None not in calls else None

    return tuple(share(group) for group in groups)


def _apply_replay_open(params: ThermalParameters, shares: list[float], known: list[float], throttled: bool, learned: bool) -> ThermalParameters:
    if not sum(shares) > 0.0:
        if not (learned and throttled):
            return params
        return replace(
            params, emitter_open_part=0.0,
            zone_water_moves=tuple((g.group_id, False) for g in params.zone_groups),
            zone_open_parts=tuple((g.group_id, 0.0) for g in params.zone_groups),
        )
    open_part = sum(shares) / sum(g.emitter_share for g in params.zone_groups)
    moves = tuple((g.group_id, c > 0.0) for g, c in zip(params.zone_groups, known)) if throttled else ()
    open_parts = tuple((g.group_id, float(c)) for g, c in zip(params.zone_groups, known)) if throttled else ()
    return replace(
        params, zone_groups=tuple(replace(g, emitter_share=kw) for g, kw in zip(params.zone_groups, shares)),
        emitter_open_part=open_part if throttled else 1.0, zone_water_moves=moves, zone_open_parts=open_parts)


def replay_params(params: ThermalParameters, calls: Sequence[float | None]) -> ThermalParameters:
    """``params`` with each group's heat weighed by its calling, for a replay; as they are where one is unknown.

    Behind a valve a closed circuit draws nothing through ``zone_water_moves``, and
    ``emitter_open_part`` scales the open circuits in the owner's list. With no group
    calling and learned emitters present, every group is closed so it draws 0; without
    learned emitters, the heat splits as configured.
    """
    known = [c for c in calls if c is not None]
    if len(known) != len(params.zone_groups):
        return params
    shares = [g.emitter_share * c for g, c in zip(params.zone_groups, known)]
    return _apply_replay_open(params, shares, known, mixing_valve.is_throttling(params.mixing_valve_mode),
                              bool(params.emitter_output) or params.emitter_evidence > 0.0)


def replay_model(owner: Any, live: ThermalModel, interval: Any) -> ThermalModel:
    """``live``'s copy for a replay of ``owner``'s ``interval``: with zone groups, its heat split by who called."""
    model = copy.deepcopy(live)
    if model.params.nzone_active:
        opened = interval.start.astimezone(UTC)
        calls, _read = watch_of(owner, model.params).over(opened, opened + timedelta(hours=interval.dt_h))
        model.params = replay_params(model.params, calls)
    return model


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


def carry(
    params: ThermalParameters, baseline: ThermalState | None, slabs_c: Mapping[str, float], seen: Sequence[float | None] = (),
) -> dict[str, Any]:
    """The state's fields the interval's replays give: the unsensed house's slabs, by field, and the zone groups' as carried in ``baseline``.

    A group the plan reads (``seen``) keeps its reading, though the learners' baseline may hold the model's.
    """
    fields: dict[str, Any] = {**slabs_c}
    if params.nzone_active and baseline is not None:
        air = baseline.zone_temperatures
        if air is not None and seen:
            air = tuple(own if read is None else read for own, read in zip(air, seen))
        fields |= {"zone_temperatures": air, "zone_slab_temperatures": baseline.zone_slab_temperatures}
    return fields


def house_slab_c(params: ThermalParameters, state: ThermalState | None) -> float | None:
    """The groups' slabs as the house's one, by mass; None with no slab, or none carried yet."""
    if state is None or not params.nzone_active or state.zone_slab_temperatures is None:
        return None
    slab = house_temperatures(zone_arrays(params.zone_groups), *zone_temperatures(params, state))[3]
    return None if slab is None else float(slab)


def held_back(
    params: ThermalParameters, calls: Sequence[float | None], read: Sequence[bool], report: Mapping[str, Any] | None,
) -> dict[str, str]:
    """The groups after the first whose ratio may not learn, each with why: ``code:group``, the group that holds it back.

    ``calls`` and ``read`` are ``GroupWatch.over``'s, ``report`` the cached
    :func:`group_identifiability_report`. A group with an emitter learns at ``separable`` alone.
    """
    groups = params.zone_groups
    unknown = next((g.group_id for g, c in zip(groups, calls) if c is None), None)
    verdicts = {} if report is None else report["groups"]
    held = {}
    for i, group in enumerate(groups[1:], 1):
        own = group.group_id
        verdict = verdicts.get(own, {})
        code = verdict.get("verdict", "short_history") if group.emitter_share else "separable"
        why = ("no_sensor", own) if not group.sensor_entity else ("unread", own) if not read[i] else (
            "calling_unknown", unknown) if unknown is not None else (code, verdict.get("collinear_with") or own)
        if why[0] != "separable":
            held[own] = ":".join(why)
    return held


def _mean_of(columns: Sequence[np.ndarray]) -> np.ndarray:
    """The mean of the values that are there, row by row; NaN where none is."""
    there = ~np.isnan(np.asarray(columns))
    n = there.sum(axis=0)
    mean: np.ndarray = np.divide(np.where(there, columns, 0.0).sum(axis=0), n, out=np.full(n.shape, np.nan), where=n > 0)
    return mean


def _group_row(
    history: room_history.History, group: ZoneGroupSpec, columns: Sequence[Mapping[str, Sequence[Any]]],
    calls: Mapping[str, np.ndarray], r: np.ndarray,
) -> dict[str, Any]:
    """One group's verdict and figures from its rooms' ``columns``; without any, why there is none."""
    name = group.group_id
    if not columns:
        return {
            "verdict": "no_history" if group.rooms else "no_rooms", "source": "sensor_only" if group.sensor_entity else "none", "pairs": 0,
            **dict.fromkeys(("call_share", "max_collinear_r", "collinear_with", "a_per_h", "b_k_per_h", "t"))}
    temps = _mean_of([np.array([np.nan if v is None else v for v in c["t"]], dtype=float) for c in columns])
    found = room_history.separability(history, name, [None if np.isnan(t) else t for t in temps.tolist()], calls, r)
    own = r[list(calls).index(name)]
    share, others = calls[name][~np.isnan(calls[name])], own[~np.isnan(own)]
    return {
        "verdict": found["code"], "source": "rooms", "pairs": found.get("pairs", 0),
        "call_share": round(float(share.mean()), 3) if share.size else None,
        "max_collinear_r": round(float(others.max()), 3) if others.size else None, "collinear_with": found.get("with"),
        **{key: found.get(key) for key in ("a_per_h", "b_k_per_h", "t")}}


def group_identifiability_report(history: room_history.History, groups: Sequence[ZoneGroupSpec]) -> dict[str, Any]:
    """``room_history.identifiability_report``, and with groups the same question of each group's rooms averaged.

    ``groups`` holds, by id, the verdict and its figures, None where the
    verdict came before them. ``a_per_h`` is a fitted rate and not the group's loss over its mass.
    """
    rooms = room_history.identifiability_report(history)
    if not groups:
        return rooms
    mapped = {g.group_id: [history.rooms[room] for room in g.rooms if room in history.rooms] for g in groups}
    calls = {name: _mean_of([room_history.call_fractions(c["call"]) for c in columns]) for name, columns in mapped.items() if columns}
    r = room_history.correlations(calls)
    return {**rooms, "groups": {g.group_id: _group_row(history, g, mapped[g.group_id], calls, r) for g in groups}}


def stored_splits(stored: Mapping[str, Any], groups: Sequence[ZoneGroupSpec]) -> dict[str, Split]:
    """Each group's split as saved, one per group after the first; a group the store does not hold, or not readably, starts unlearned.

    The count is held to what a fold could have written, as the other learners' is (D1-s2-03).
    """

    def read(key: str) -> Mapping[str, Any]:
        held = stored.get(f"zone_loss_{key}")
        return held if isinstance(held, Mapping) else {}

    def split(name: str) -> Split:
        ratio, count = finite_float(ratios.get(name)), finite_float(samples.get(name, 0))
        if ratio is None or count is None or not 0.0 <= count <= 2**31:
            return Split()
        return Split(clipped(ratio), int(count))

    ratios, samples = read("ratios"), read("samples")
    return {g.group_id: split(g.group_id) for g in groups[1:]}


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


def swapped(stored: Mapping[str, Any], live: Mapping[str, Any]) -> tuple[list[str], list[str]]:
    """The heat-loss learners, and the zone groups, fitted on another thermometer than the one in force.

    ``stored`` is the thermal store, ``live`` the anchors of the configuration; the outdoor sensor is every group's too.
    """
    now, house, was = live["heat_loss_zone_entities"], stored.get("heat_loss_zone_entities"), stored.get("zone_loss_entities")
    outdoor = isinstance(house, Mapping) and sensor_changed(house.get(CONF_OUTDOOR_TEMP_ENTITY), now[CONF_OUTDOOR_TEMP_ENTITY])
    fitted = swapped_learners(house, now)
    return [name for name in HEAT_LOSS_LEARNERS if name in fitted], [
        group for group, entity in live.get("zone_loss_entities", {}).items()
        if outdoor or (isinstance(was, Mapping) and sensor_changed(was.get(group), entity or ""))]


def reanchored(
    level: tuple[float, int], splits: Mapping[str, Split], was: Mapping[str, float], stored: Mapping[str, Any], live: Mapping[str, Any],
) -> tuple[tuple[float, int], dict[str, Split]] | None:
    """The level and the zones' splits against the losses now configured (``reanchor_zones``); ``None`` below the gate.

    ``stored`` and ``live`` hold the losses the learners were fitted against and
    those in force, as the store does. The stored total is at the ratios ``was``,
    those from before a void. A zone the store has no loss for counts within the first
    one's, which only the level reads: a new group, and the lower floor of a total saved with groups.
    """
    if "zone_loss_anchors" in live:
        held, now = stored.get("zone_loss_anchors"), live["zone_loss_anchors"]
    else:
        held = {} if "zone_loss_anchors" in stored else {LOWER: stored.get("lower_floor_loss_anchor")}
        now = {LOWER: live["lower_floor_loss_anchor"] or 0.0}
    then = {zone: finite_float(held.get(zone) if isinstance(held, Mapping) else None, 0.0) for zone in now}
    total = finite_float(stored.get("house_heat_loss_anchor"), 0.0)
    for zone, loss in then.items():
        total -= loss * (was[zone] - splits[zone].ratio)
    new = reanchor_zones(
        level, {zone: splits[zone] for zone in now}, (total, tuple(then.values())), (live["house_heat_loss_anchor"], tuple(now.values())),
        heat_loss_basis_voids(stored.get("house_heat_loss_basis"), live["house_heat_loss_basis"]))
    return None if new is None else (new[0], {zone: Split(*split) for zone, split in new[1].items()})


#: Behind a valve with more than one circuit, a zone loss ratio learns only where
#: its emitter gave less than this share of the zone's heat loss (design section 6).
QUARTER_EMITTER_SHARE = 0.25


def emitter_under_quarter(
    params: ThermalParameters, zone: SplitZone, opening: ThermalState, emitter_kw: float | None,
) -> bool:
    """True when ``zone``'s emitter gave under a quarter of its configured loss, or the rule does not apply."""
    if emitter_kw is None or not mixing_valve.is_throttling(params.mixing_valve_mode):
        return True
    circuit_count = len(params.zone_groups) if params.nzone_active else (2 if params.two_zone_enabled else 1)
    if circuit_count <= 1:
        return True
    loss_kw = zone.base_u * params.house_heat_loss_scale * max(0.0, zone.air_c(opening) - opening.outdoor_temperature)
    if loss_kw <= 1e-9:
        return True
    return emitter_kw < QUARTER_EMITTER_SHARE * loss_kw


def _group_node_temp(g: Any, i: int, state: ThermalState) -> float:
    temps, slabs = state.zone_temperatures or (), state.zone_slab_temperatures or ()
    if g.emitter_kind == "slab" and i < len(slabs):
        return slabs[i]
    return temps[i] if i < len(temps) else state.room_temperature


def _circuit_heat_kw(params: ThermalParameters, state: ThermalState, water_c: float, nodes: Sequence[float], c: Any, steepening: Any, floor_kind: str) -> float:
    air = (state.upper_floor_temperature, state.lower_floor_temperature)[c.zone] if params.two_zone_enabled else state.room_temperature
    node = nodes[c.zone] if c.kind == floor_kind and c.slab is not None else air
    excess = max(0.0, (state.buffer_tank_temperature if params.slab_fed_direct and c.slab is not None else water_c) - node)
    return float(c.ua * excess * float(steepening(excess, c.bend)))


def zone_emitter_heat_kw(params: ThermalParameters, state: ThermalState, water_c: float | None) -> dict[str, float]:
    """Estimated emitter heat per zone at ``water_c`` using the owner's conductances."""
    if water_c is None or not mixing_valve.is_throttling(params.mixing_valve_mode):
        return {}
    from .emitters import EMITTER_FLOOR, circuit_nodes, emitter_circuits, floor_slabs, steepening, zone_conductances, zone_ids
    if params.nzone_active:
        return {
            g.group_id: max(0.0, ua * max(0.0, water_c - _group_node_temp(g, i, state)))
            for i, (g, ua) in enumerate(zip(params.zone_groups, zone_conductances(params)))
        }
    ids, nodes = zone_ids(params.two_zone_enabled), circuit_nodes(floor_slabs(params), state)
    out: dict[str, float] = {zid: 0.0 for zid in ids}
    for c in emitter_circuits(params):
        out[ids[c.zone]] += _circuit_heat_kw(params, state, water_c, nodes, c, steepening, EMITTER_FLOOR)
    return out


def quarter_zones(open_: tuple[SplitZone, ...], params: ThermalParameters, state: ThermalState) -> tuple[SplitZone, ...]:
    """Filter ``open_`` through the quarter rule when learned emitter outputs are active behind a valve."""
    if not params.emitter_output:
        return open_
    water_c = state.buffer_tank_temperature if mixing_valve.is_throttling(params.mixing_valve_mode) else None
    zone_kw = zone_emitter_heat_kw(params, state, water_c)
    return tuple(z for z in open_ if emitter_under_quarter(params, z, state, zone_kw.get("lower" if z.zone_id == LOWER else z.zone_id)))


def separable_zones(owner: Any, params: ThermalParameters) -> tuple[bool, ...]:
    """Per-zone separability verdict for ``emitter_learning`` source 2."""
    if params.nzone_active:
        held = watch_of(owner, params).held
        return tuple(i == 0 or g.group_id not in held for i, g in enumerate(params.zone_groups))
    return (True, True) if params.two_zone_enabled else (True,)

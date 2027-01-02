"""The solver's arithmetic over the zones of a house: any number of groups, or its older one or two floors.

THE FIGURES. A group may store its own day, night, lowest and highest
temperature (``zone_groups.ZoneGroupSpec``). ``own_figures`` states what those
figures decide in one solve, after the rules of a mode, and ``zone_configs``
reads them back as one configuration per group. A figure the group does not
store is not in its entry, so it follows the house, whatever writes the
house's figure later. ``with_house_band`` gives a zone the editor saved the
house's margins about its own target.

THE TABLE. ``zone_table`` states the house as rows, one per zone, and the cost,
the stored heat and the reference thermostat run over the rows. The rows of a
house without groups carry the parameters' own figures, and every sum keeps
the order the two-floor code had: the floats are the goldens'.

Pure: no Home Assistant import and no state. It imports neither the optimizer
nor the thermal model at runtime.
"""
from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

import numpy as np

from .batchmath import padded_nonneg, rounded_hinge, row_sums
from .comfort_floor import BAND_GAP_C, HOUSE, FloorRaise, LoopTops, comfort_bounds, stacked_raises
from .const import ECONOMY_ABSOLUTE_FLOOR
from .drift import utc_elapsed_seconds
from .emitters import circuit_nodes, floor_slabs, house_emitters, zone_heat
from .zone_groups import legacy_zone_groups, with_zone_temperatures, zone_arrays, zone_place, zone_temperatures

if TYPE_CHECKING:
    from .optimizer import OptimizationConfig, _Horizon
    from .thermal_model import ThermalModel, ThermalParameters, ThermalState
    from .zone_groups import ZoneGroupSpec

#: A comfort target, the house's one or one per zone group; and a step's
#: outdoor temperature, wind, rain and sun, as the forecast has them.
Target = float | tuple[float, ...]
StepWeather = tuple[float, float, float, float]

#: The targets a group's own day or night figure decides: the everyday, the
#: weekend and the holiday one, and what else follows the day.
_DAY_TARGETS = ("comfort_temp_day", "comfort_temp_day_weekend", "holiday_comfort_day", "target_temp")
_NIGHT_TARGETS = ("comfort_temp_night", "comfort_temp_night_weekend", "holiday_comfort_night")


def schedule_targets(config: OptimizationConfig) -> dict[str, float]:
    """Every comfort target ``config`` sets, by its field: the target, day and
    night, and the weekend and holiday overrides that replace them on their days."""
    targets = {
        "target_temp": config.target_temp,
        "comfort_temp_day": config.comfort_temp_day, "comfort_temp_night": config.comfort_temp_night,
        "comfort_temp_day_weekend": config.comfort_temp_day_weekend,
        "comfort_temp_night_weekend": config.comfort_temp_night_weekend,
        "holiday_comfort_day": config.holiday_comfort_day, "holiday_comfort_night": config.holiday_comfort_night,
    }
    return {name: value for name, value in targets.items() if value is not None}


@dataclass(frozen=True)
class ZoneComfort:
    """What a solve reads of one stored group's comfort, °C; None: the house's own."""

    group_id: str
    rooms: tuple[str, ...] = ()
    day_c: float | None = None
    night_c: float | None = None
    min_c: float | None = None
    max_c: float | None = None
    heated: bool = True
    from_house: bool = False


def zone_comforts(groups: Iterable[ZoneGroupSpec]) -> tuple[ZoneComfort, ...]:
    return tuple(ZoneComfort(
        g.group_id, g.rooms, g.comfort_day_c, g.comfort_night_c, g.comfort_min_c, g.comfort_max_c,
        g.emitter_share > 0.0, g.from_house,
    ) for g in groups)


def with_house_band(config: OptimizationConfig, zone: ZoneComfort) -> ZoneComfort:
    """``zone`` with the band its own day target has in the house ``config`` states, before any mode.

    The house's own margins, moved to the target, which holds the night too
    where the zone has no night figure. A zone that is not ``from_house``, or has no
    day target, is returned as it is. One without an emitter may be as warm as the
    house: its neighbours warm it whatever its target, so a lower ceiling has
    the plan let the heated rooms go cold to cool it.
    """
    day = zone.day_c
    if day is None or not zone.from_house:
        return zone
    night = day if zone.night_c is None else zone.night_c
    below = max(0.0, config.comfort_temp_night - config.min_temp)
    above = max(0.0, config.max_temp - config.comfort_temp_day)
    return replace(
        zone, night_c=night, min_c=min(day, night) - below,
        max_c=max(day, night) + above if zone.heated else max(day, night, config.max_temp))


def widened_floor(floor: float, widen_by: tuple[float, ...]) -> float:
    """``floor`` lowered by each of ``widen_by``, never below
    ``ECONOMY_ABSOLUTE_FLOOR`` and never raising one already under it (#4430)."""
    return min(floor, max(ECONOMY_ABSOLUTE_FLOOR, floor - sum(widen_by)))


def _band_edges(config: OptimizationConfig, zone: ZoneComfort) -> tuple[float, float]:
    """The lowest and highest temperature ``zone``'s figures stay inside: its
    own, and the house's for one it does not store, ``BAND_GAP_C`` from its own."""
    low, high = zone.min_c, zone.max_c
    if low is None:
        low = config.min_temp if high is None else min(config.min_temp, high - BAND_GAP_C)
    if high is None:
        high = config.max_temp if zone.min_c is None else max(config.max_temp, low + BAND_GAP_C)
    return low, high


def own_figures(
    config: OptimizationConfig, zone: ZoneComfort, away_target: float | None, widen_by: tuple[float, ...],
) -> dict[str, float]:
    """The fields of ``config`` that the figures ``zone`` stores decide, and only those.

    ``config`` holds the house's figures before any mode. The group's figure
    is kept inside its bounds. Its weekend figure and ``target_temp`` stand as
    far from the house's as its everyday figure does. A holiday figure never
    raises it. ``away_target`` then caps them all, and last ``widen_by`` lowers
    a stored minimum.

    ``mold_cap_c`` caps the mold guard's floor at the group's target before
    away, so leaving does not disarm the guard. Without a day figure it is the
    stored maximum: the guard's series arrives cut at the house's target.
    """
    low, high = zone.min_c, zone.max_c
    bottom, top = _band_edges(config, zone)

    def inside(value: float) -> float:
        return min(max(value, bottom), top)

    out: dict[str, float] = {} if low is None else {"min_temp": low}
    house = schedule_targets(config)
    for own, (everyday, weekend, holiday, *day_only) in ((zone.day_c, _DAY_TARGETS), (zone.night_c, _NIGHT_TARGETS)):
        if own is None:
            continue
        moved = own - house[everyday]
        out[everyday] = inside(own)
        if weekend in house:
            out[weekend] = inside(house[weekend] + moved)
        if holiday in house:
            out[holiday] = min(house[holiday], out[everyday])
        for name in day_only:
            out[name] = inside(house[name] + moved)
    mold_cap = out.get("target_temp", high)
    if away_target is not None:
        out = {name: min(value, away_target) for name, value in out.items()}
    if widen_by and low is not None:
        out["unwidened_min_temp"] = out["min_temp"]
        out["min_temp"] = widened_floor(out["min_temp"], widen_by)
    if high is not None:
        out["max_temp"] = high
    if mold_cap is not None:
        out["mold_cap_c"] = mold_cap
    return out


def _entries(config: OptimizationConfig) -> tuple[Mapping[str, float], ...]:
    """Each group's entry: ``solve_bands``', or without bands the one no mode touched.

    ``zone_shift_c`` has already moved ``config``'s own targets. The entry is
    taken from where they stood, because its reader adds the shift.
    """
    if config.zone_bands:
        return config.zone_bands
    if shift := config.zone_shift_c:
        stood: dict[str, Any] = {name: value - shift for name, value in schedule_targets(config).items()}
        config = replace(config, **stood)
    return tuple(own_figures(config, with_house_band(config, zone), None, ()) for zone in config.zones)


def _band(
    config: OptimizationConfig, entry: Mapping[str, float], low: float | None, high: float | None,
) -> dict[str, float | None]:
    if low is not None:
        return {
            "min_temp": entry["min_temp"], "unwidened_min_temp": entry.get("unwidened_min_temp"),
            "max_temp": max(config.max_temp, low + BAND_GAP_C) if high is None else high}
    if high is None:
        return {}
    unwidened = config.unwidened_min_temp
    return {
        "min_temp": min(config.min_temp, high - BAND_GAP_C),
        "unwidened_min_temp": None if unwidened is None else min(unwidened, high - BAND_GAP_C),
        "max_temp": high}


def _zone_fields(config: OptimizationConfig, entry: Mapping[str, float]) -> dict[str, Any]:
    """The fields of ``config`` as the group of ``entry`` reads them: the entry's figure where the group's own
    decides one, else ``config``'s inside the bounds the group stores. That clip
    comes before the shift, or it would undo a tile's degree."""
    shift, house = config.zone_shift_c, schedule_targets(config)
    low, high = entry.get("unwidened_min_temp", entry.get("min_temp")), entry.get("max_temp")

    def kept(name: str) -> float | None:
        if (value := house.get(name)) is None:
            return None
        asked = value - shift
        floor = -math.inf if low is None or name.startswith("holiday") else low
        inside = min(max(asked, floor), math.inf if high is None else high)
        return float(value if inside == asked else inside + shift)

    out: dict[str, Any] = {}
    for names in (_DAY_TARGETS, _NIGHT_TARGETS):
        if names[0] not in entry:
            out |= {name: kept(name) for name in names}
        else:
            out |= {name: entry[name] + shift if name in entry else None for name in names}
    out |= _band(config, entry, low, high)
    return out


def _until_return(config: OptimizationConfig) -> OptimizationConfig:
    """``config`` as it stands before a return inside the plan (``in_force_at``); without one, itself."""
    until = config.away_until
    return config if until is None else config.in_force_at(until - timedelta(days=1))


def zone_configs(config: OptimizationConfig) -> tuple[OptimizationConfig, ...]:
    """One configuration per stored group, each with the comfort that group is
    held to, a mode and an override included; ``()`` on a house without groups.
    Where the plan reaches a return, each also has its own set-back fields for
    the steps before it (``away_band``)."""
    # Its own wish, else the house's. The neighbours would pay for a zone without an emitter: it reads none.
    own = tuple(replace(config, **_zone_fields(config, entry), house=config, asked_row=(k,), asked_as=(zone_place(zone.group_id), HOUSE) if zone.heated else ())
                for k, (zone, entry) in enumerate(zip(config.zones, _entries(config))))
    if (gone := _until_return(config)) is config:
        return own
    return tuple(replace(after, away_band={**config.away_band, **_zone_fields(gone, entry)})
                 for after, entry in zip(own, _entries(gone)))


def with_loop(
    config: OptimizationConfig, p: ThermalParameters, state: ThermalState, outdoor: Sequence[float] | np.ndarray, now: datetime,
) -> OptimizationConfig:
    """``config`` with where the one loop ends a warmer wish (``comfort_floor.LoopTops``), one stretch per end asked for.
    A stretch is what even heat from now to its end makes of each room, stopped as the first one is at its own warmest.
    Each room's temperature is linear in that heat. Itself where nothing is asked, or one room is all there is."""
    if not config.asked or len(rows := zone_table(p)) < 2:
        return config
    groups = p.zone_groups or legacy_zone_groups(p)
    ends = sorted({w.until for w in config.asked.values() if w.until is not None}, key=datetime.timestamp)
    endless = any(w.until is None for w in config.asked.values())
    mass, flow, steady, push = _even_heat(rows, zone_arrays(groups).emitter_share, p, float(np.mean(outdoor)))
    n, per_step = len(rows), mass / config.dt_hours
    step = np.linalg.inv(np.diag(per_step) + flow)
    unheated, per_kw, done = np.concatenate(zone_state(p, state)), np.zeros(2 * n), 0
    warmest = np.array([own.max_temp for own in zone_configs(config)] or [config.max_temp] * n)
    stretches = []
    for until in [*ends, None] if endless else ends:
        lasts = config.horizon_hours if until is None else min(config.horizon_hours, utc_elapsed_seconds(until, now) / 3600.0)
        steps = max(1, math.ceil(lasts / config.dt_hours))
        for _ in range(done, steps):
            unheated, per_kw = step @ (per_step * unheated + steady), step @ (per_step * per_kw + push)
        done = steps
        heat = (warmest - unheated[:n]) / np.maximum(per_kw[:n], 1e-9)
        stretches.append(LoopTops(tuple((unheated + max(heat.min(), 0.0) * per_kw)[:n].tolist()), int(heat.argmin()), until))
    return replace(config, asked_loop=tuple(stretches))


def _even_heat(
    rows: Sequence[Zone], share: np.ndarray, p: ThermalParameters, out_mean: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Every air, then every slab: mass, kWh/K, exchange, kW/K, what the weather and the gains give, and where 1 kW of the
    loop goes, kW. A row without a slab has one that nothing feeds."""
    n = len(rows)
    mass = np.array([row.air_mass for row in rows] + [row.slab_mass if row.slab else 1.0 for row in rows])
    flow, steady, push = np.zeros((2 * n, 2 * n)), np.zeros(2 * n), np.zeros(2 * n)
    for k, row in enumerate(rows):
        lost = row.ua * p.house_heat_loss_scale
        steady[k], push[k + n if row.slab else k] = lost * out_mean + p.internal_gains * row.gain_share, share[k]
        slab_kw = row.slab_transfer if row.slab else 0.0
        flow[k, k] = lost + slab_kw + sum(kw for _, kw in row.neighbours)
        flow[k, k + n] = flow[k + n, k] = -slab_kw
        flow[k + n, k + n] = slab_kw
        for j, kw in row.neighbours:
            flow[k, j] = -kw
    return mass, flow, steady, push


def zone_mold_floors(config: OptimizationConfig, floors: np.ndarray | None) -> list[np.ndarray | None]:
    """The mold guard's ``floors`` per group, cut at the group's own target before away."""
    caps = [entry.get("mold_cap_c") for entry in _entries(config)]
    return [floors if floors is None or cap is None else np.minimum(floors, cap + config.zone_shift_c) for cap in caps]


def zone_away_drops(config: OptimizationConfig, house_drop: float | None) -> list[float | None]:
    """How far away lowered each group's floor, before any widening, where it
    lowered the house's by ``house_drop``; None for each while no setback is in force."""
    if house_drop is None:
        return [None] * len(config.zones)
    config = _until_return(config)

    def before(floor: float) -> float:
        return floor if floor_c is None else floor_c

    drops: list[float | None] = []
    for zone, own in zip(config.zones, zone_configs(config)):
        floor_c = zone.min_c
        after = own.min_temp if own.unwidened_min_temp is None else own.unwidened_min_temp
        house = config.min_temp if config.unwidened_min_temp is None else config.unwidened_min_temp
        top = before(house + house_drop)
        if floor_c is None and zone.max_c is not None:
            top = min(top, zone.max_c - BAND_GAP_C)
        drops.append(max(0.0, top - after))
    return drops


@dataclass(frozen=True, slots=True)
class Zone:
    """One row of the zone table. The names are its tracks in a simulated batch
    and its keys among the settlement's caps.

    Masses are kWh/K, 0 for a slab the row has not; the slab's transfer, the
    loss ``ua`` (after the learned split, before the learned scale) and each
    neighbour's exchange, by its row, are kW/K. The cost weights add up to 1
    and weigh the quadratic breach and the pull. ``exposure`` is the row's part
    of the wind and rain the house stands in. ``heated``: the row has an emitter.
    """

    air: str
    air_cap: str
    slab: str | None
    air_mass: float
    slab_mass: float
    slab_transfer: float
    ua: float
    cost_weight: float
    solar_share: float
    gain_share: float
    exposure: float
    heated: bool
    neighbours: tuple[tuple[int, float], ...]


_ZONE_TABLE_MEMO: list[Any] = [None, ()]


def zone_table(p: ThermalParameters) -> tuple[Zone, ...]:
    key = (p.zone_groups, tuple(p.zone_heat_losses) if p.nzone_active else (), p.two_zone_enabled, p.room_thermal_mass,
           p.slab_thermal_mass, p.zone_emitters, p.heated_area_m2, p.heat_loss_coefficient, p.slab_heat_transfer, p.upper_floor_thermal_mass,
           p.lower_floor_thermal_mass, p.upper_floor_heat_loss, p.lower_floor_heat_loss_learned,
           p.radiator_power_fraction, p.solar_upper_fraction, p.upper_floor_area_ratio, p.inter_zone_transfer, p.slab_fed_direct, p.upper_slab_fit, p.upper_floor_emitter, p.lower_floor_emitter)
    if key == _ZONE_TABLE_MEMO[0]:
        cached: tuple[Zone, ...] = _ZONE_TABLE_MEMO[1]
        return cached
    groups = p.zone_groups or legacy_zone_groups(p)
    arrays = zone_arrays(groups)
    neighbours = [tuple((j, g) for j, g in enumerate(row) if g != 0.0) for row in arrays.conductance.tolist()]
    if p.nzone_active:
        table = tuple(Zone(f"air:{g.group_id}", f"air:{g.group_id}", f"slab:{g.group_id}" if slab else None,
                           g.thermal_mass_kwh_per_k, g.slab_mass_kwh_per_k, g.slab_transfer_kw_per_k if slab else 1.0,
                           ua, area, solar, area, g.exposure_factor, g.emitter_share > 0.0, near)
                      for g, slab, ua, area, solar, near in zip(
                          groups, arrays.is_slab.tolist(), p.zone_heat_losses, arrays.area_share.tolist(), arrays.solar_share.tolist(), neighbours))
    else:
        names, losses = (("upper", "lower"), (p.upper_floor_heat_loss, p.lower_floor_heat_loss_learned)) if p.two_zone_enabled else (("room",), (p.heat_loss_coefficient,))
        table = tuple(Zone(name, "room", slab.cap if slab is not None else None, g.thermal_mass_kwh_per_k, g.slab_mass_kwh_per_k,
                           slab.transfer if slab is not None else 1.0, ua, 1.0 / len(groups), g.solar_share, g.area_share, g.exposure_factor, True, near)
                      for name, g, slab, ua, near in zip(names, groups, floor_slabs(p), losses, neighbours))
    _ZONE_TABLE_MEMO[:] = [key, table]
    return table


def per_zone(target: Target, zones: Sequence[Zone]) -> tuple[float, ...]:
    return target if isinstance(target, tuple) else (target,) * len(zones)


def zone_state(p: ThermalParameters, state: ThermalState) -> tuple[list[float], list[float]]:
    """Each row's air and slab temperature in ``state``; a row without a slab repeats a figure nothing reads."""
    if p.nzone_active:
        air, slab = zone_temperatures(p, state)
        return air.tolist(), slab.tolist()
    air_c = [state.upper_floor_temperature, state.lower_floor_temperature] if p.two_zone_enabled else [state.room_temperature]
    slabs = floor_slabs(p)
    return air_c, list(circuit_nodes(slabs, state))


def zone_room_heat(zones: Sequence[Zone], columns: Sequence[float]) -> tuple[float, ...]:
    """The rooms' own heat per row, kW: a figure per row as given, and two
    floors' over another number of rows summed and shared by area."""
    if len(columns) == len(zones):
        return tuple(columns)
    total = 0.0
    for kw in columns:
        total = total + kw
    return tuple(total * zone.gain_share for zone in zones)


def _exchange_kw(zone: Zone, own: float, air: Sequence[float]) -> float:
    """What the other rows give this one at ``air`` when it stands at ``own``, kW."""
    gained = 0.0
    for j, conductance in zone.neighbours:
        gained = gained + conductance * (air[j] - own)
    return gained


def comfort_terms(
    air: np.ndarray, comfort: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray],
    zones: Sequence[Zone], weight: float, prices: tuple[float, float], width: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """The breach penalty and the pull to the target of ``[B, K, n]`` air, one entry per plan.

    ``comfort`` is the target, the floor, the ceiling and the pull's band,
    ``[K, n]`` or one series for every row. ``prices`` is what a kelvin-step
    under the floor, beside its square, and a full band off the target cost; ``width`` rounds the
    bounds' corners (``batchmath.rounded_hinge``). A kelvin over the ceiling costs half the square of one
    under the floor, and no linear price. The quadratic breach
    and the pull are averaged by the rows' cost weights. The linear price is
    not: a small cold room pays it whole. A row without an emitter is pulled up
    to its target and never down: only colder neighbours could cool it. The additions run left to right in
    the rows' order, which the two floors' floats need.
    """
    target, low, high, band = (np.broadcast_to(np.asarray(x, dtype=float), (air.shape[1], air.shape[2])) for x in comfort)
    breach_price, pull = prices
    plans, _, n = air.shape
    half = 0.5 * max(width, 0.0)
    # Keep both scratch buffers below glibc's mmap threshold (~96 KB at n=96) and inside L2 cache.
    chunk = max(1, 12288 // max(n, 1))
    buf, tmp = np.empty((min(plans, chunk), n)), np.empty((min(plans, chunk), n))
    quadratic, linear, near = np.zeros(plans), np.zeros(plans), np.zeros(plans)
    for k, zone in enumerate(zones):
        low_k, high_k, target_k, band_k = low[k], high[k], target[k], band[k]
        w_q = zone.cost_weight
        for start in range(0, plans, chunk):
            stop = min(plans, start + chunk)
            span = stop - start
            ak = air[start:stop, k, :]
            b, t = buf[:span], tmp[:span]
            np.subtract(low_k, ak, out=b)
            if not np.all(b <= -half):
                rounded_hinge(b, width, t, b)
                linear[start:stop] += row_sums(t)
                np.multiply(t, t, out=t)
                quadratic[start:stop] += w_q * row_sums(t) * 10.0
            np.subtract(ak, high_k, out=b)
            if not np.all(b <= -half):
                rounded_hinge(b, width, t, b)
                np.multiply(t, t, out=t)
                quadratic[start:stop] += w_q * row_sums(t) * 5.0
            np.subtract(ak, target_k, out=b)
            np.divide(b, band_k, out=b)
            if not zone.heated:
                np.minimum(b, 0.0, out=b)
            np.multiply(b, b, out=b)
            near[start:stop] += w_q * row_sums(b)
    return weight * quadratic + weight * linear * breach_price, pull * weight * near


def warmer_target(one: Target, other: Target) -> Target:
    if isinstance(one, tuple) and isinstance(other, tuple):
        return tuple(max(a, b) for a, b in zip(one, other))
    assert not isinstance(one, tuple) and not isinstance(other, tuple)  # one house has one shape
    return max(one, other)


def stores(zones: Sequence[Zone]) -> list[tuple[float, str, str]]:
    return [(z.air_mass, z.air, z.air_cap) for z in zones] + [
        (z.slab_mass, z.slab, z.slab) for z in zones if z.slab is not None]


def stored_heat_kwh(p: ThermalParameters, state: ThermalState, caps: Mapping[str, float]) -> float:
    """The building's heat in ``state``, each store no warmer than its cap: the slabs, then the airs."""
    zones = zone_table(p)
    air, slab = zone_state(p, state)

    def capped(value: float, key: str) -> float:
        cap = caps.get(key)
        return value if cap is None else min(value, cap)

    total = 0.0
    for zone, value in zip(zones, slab):
        if zone.slab is not None:
            total = total + zone.slab_mass * capped(value, zone.slab)
    for zone, value in zip(zones, air):
        total = total + zone.air_mass * capped(value, zone.air_cap)
    return total


def named_tracks(p: ThermalParameters, tracks: Mapping[str, Any]) -> Mapping[str, Any]:
    """``simulate_trajectory_batch``'s tracks, the groups' own under their rows' names as well."""
    if not p.nzone_active:
        return tracks
    named = dict(tracks)
    for k, zone in enumerate(zone_table(p)):
        named[zone.air] = tracks["zone_air"][:, k]
        if zone.slab is not None:
            named[zone.slab] = tracks["zone_slab"][:, k]
    return named


def zone_caps(
    p: ThermalParameters, target: Target, out_mean: float, room_kw: Sequence[float] | None = None,
) -> dict[str, float]:
    """The temperature past which each row's air and slab hold no useful heat.

    The air's is its own target. A slab has to run above its room to heat it,
    so its cap is the temperature that sustains the row's own target at
    ``out_mean``, the heat its neighbours take included. The store water that
    feeds it is the upper bound: a weak slab transfer raises the cap without
    limit, to a heat no slab can hold (#87).
    """
    zones = zone_table(p)
    targets = per_zone(target, zones)
    room = None if room_kw is None else zone_room_heat(zones, room_kw)
    caps: dict[str, float] = {}
    for k, (zone, own) in enumerate(zip(zones, targets)):
        caps[zone.air_cap] = own
        if zone.slab is None:
            continue
        need = (zone.ua * p.house_heat_loss_scale * (own - out_mean) - p.internal_gains * zone.gain_share
                - _exchange_kw(zone, own, targets))
        if room is not None:
            need -= max(0.0, room[k])
        caps[zone.slab] = min(own + max(0.0, need) / zone.slab_transfer, p.buffer_max_temp)
    return caps


def demand_terms(
    model: ThermalModel, zones: Sequence[Zone], wind: float, rain: float, sun: float,
) -> list[tuple[float, float, float]]:
    """``(u, a, b)`` per row: its steady need at ``T``, exchange aside, is ``u*(T - out) - a - b`` kW."""
    solar, gains = model.compute_solar_gain(sun), model.params.internal_gains
    return [(
        model.effective_heat_loss_coefficient(zone.ua, wind * zone.exposure, rain * zone.exposure),
        solar * zone.solar_share, gains * zone.gain_share,
    ) for zone in zones]


def _slab_parts(p: ThermalParameters, n: int) -> tuple[float, ...]:
    """Share of each zone's heat that enters its slab (1.0 when a zone has one circuit or nzone_active)."""
    if p.nzone_active or (house := house_emitters(p)).alone:
        return (1.0,) * n
    return tuple(1.0 - a / kw if kw else 1.0 for kw, a in zip(*zone_heat(house, [c.share for c in house.circuits])))


def thermostat_demand_kw(
    model: ThermalModel, state: ThermalState, target: Target, weather: StepWeather, dt: float,
) -> float:
    """The heat a thermostat's emitters need this step, summed over the rows, kW.

    A row with a direct emitter reaches its air within the step, so its need
    is met directly, the pull-back on any drift included. A slab is driven to
    the temperature that sustains its room and charged over the step. One
    control cannot hold every row exactly, which is true of the real system
    as well: the sum is what an outdoor-reset curve on one valve would ask.
    """
    p = model.params
    zones = zone_table(p)
    out, *sky = weather
    air, slab = zone_state(p, state)
    parts = _slab_parts(p, len(zones))
    total = 0.0
    for k, (zone, own, part, (u, a, b)) in enumerate(zip(zones, per_zone(target, zones), parts, demand_terms(model, zones, *sky))):
        need = u * (own - out) - a - b - _exchange_kw(zone, air[k], air)
        if zone.slab is None:
            need = need + zone.air_mass * (own - air[k]) / dt
        else:
            pos = max(0.0, need)
            goal = own + pos * part / zone.slab_transfer + 2.0 * (own - air[k])
            need = (1.0 - part) * pos + zone.slab_transfer * (slab[k] - air[k]) + zone.slab_mass * (goal - slab[k]) / dt
        total = total + max(0.0, need)
    return total


def shortfall_kw(
    model: ThermalModel, target: Target, air: tuple[Sequence[float], Sequence[float]], weather: StepWeather,
    room_kw: Sequence[float] | None,
) -> float:
    """The heat a plan left out by standing under ``target`` this step, kW.

    ``air`` is the zones' temperatures at the step's two ends, and a zone's
    share is its steady need at its target less that at their midpoint. The
    groups are all judged; a house without groups by its slab-fed zone alone,
    as its published history has been.
    """
    zones = zone_table(model.params)
    out, *sky = weather
    room = (0.0,) * len(zones) if room_kw is None else zone_room_heat(zones, room_kw)
    judged = range(len(zones)) if model.params.nzone_active else range(len(zones) - 1, len(zones))
    terms, targets = demand_terms(model, zones, *sky), per_zone(target, zones)
    short = 0.0
    for k, before, after in zip(judged, *air):
        u, a, b = terms[k]
        asked = u * (targets[k] - out) - a - b - room[k]
        given = u * (0.5 * (before + after) - out) - a - b - room[k]
        short = short + (max(asked, 0.0) - max(given, 0.0))
    return short


def zone_bounds(
    config: OptimizationConfig, steps: list[tuple[float, datetime | None]], min_temp_margins: np.ndarray | None,
    min_temp_floors: np.ndarray | None, zone_lifts: np.ndarray | None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, FloorRaise]:
    """``comfort_floor.comfort_bounds`` of every group, each series ``[K, n]``, one row per group: its own targets
    and bounds, and its own room lift from ``zone_lifts``."""
    margins = np.zeros(len(steps)) if min_temp_margins is None else padded_nonneg(min_temp_margins, len(steps))
    targets, lows, highs, raises = zip(*(
        comfort_bounds(
            own, steps, min_temp_margins if zone_lifts is None else margins + zone_lifts[k], mold,
            None if zone_lifts is None else zone_lifts[k])
        for k, (own, mold) in enumerate(zip(zone_configs(config), zone_mold_floors(config, min_temp_floors)))))
    return np.array(targets), np.array(lows), np.array(highs), stacked_raises(raises)


def held_zones(
    model: ThermalModel, state: ThermalState, weather: StepWeather, target: Target,
) -> ThermalState:
    """``state`` with every row's air at its ``target`` and its slab at the
    temperature that delivers the row's steady need there, its exchange with
    the others included: the cascade's own slab target with no pull-back."""
    p = model.params
    zones = zone_table(p)
    out, *sky = weather
    air = per_zone(target, zones)
    parts = _slab_parts(p, len(zones))
    slab = [
        own + max(0.0, u * (own - out) - a - b - _exchange_kw(zone, own, air)) * part / zone.slab_transfer
        if zone.slab is not None else own
        for zone, own, part, (u, a, b) in zip(zones, air, parts, demand_terms(model, zones, *sky))]
    return with_zone_temperatures(p, state, np.array(air), np.array(slab))


def own_temperatures(p: ThermalParameters, held: ThermalState) -> Target:
    return tuple(zone_state(p, held)[0]) if p.nzone_active else held.room_temperature


def steady_loss_kw(p: ThermalParameters, target: Target, out_mean: Any) -> Any:
    if isinstance(target, tuple):
        lost = 0.0
        for zone, own in zip(zone_table(p), target):
            lost = lost + zone.ua * p.house_heat_loss_scale * (own - out_mean)
        return lost
    return p.house_heat_loss_base * p.house_heat_loss_scale * (target - out_mean)


def ua_mean(p: ThermalParameters, target: Target) -> float:
    """``target`` as one figure for the house: its groups' weighed by their loss."""
    if not isinstance(target, tuple):
        return target
    losses = [zone.ua for zone in zone_table(p)]
    return sum(ua * own for ua, own in zip(losses, target)) / sum(losses)


def _binding(air: np.ndarray, floors: np.ndarray) -> np.ndarray:
    binding: np.ndarray = np.argmin(air[:, 1:] - floors, axis=0)
    return binding


def binding_room(air: np.ndarray, floors: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The binding group's temperature, ``[n + 1]``, and its floor, ``[n]``, of
    ``[K, n + 1]`` air and ``[K, n]`` floors."""
    group = _binding(air, floors)
    steps = np.arange(group.size)
    return np.concatenate([air[group[:1], 0], air[group, steps + 1]]), floors[group, steps]


def binding_view(h: _Horizon, air: np.ndarray) -> _Horizon:
    group = _binding(air, h.temp_min_bounds)
    steps = np.arange(group.size)

    def bound(series: np.ndarray) -> np.ndarray:
        picked: np.ndarray = series[group, steps]
        return picked

    def bound_if(series: np.ndarray | None) -> np.ndarray | None:
        return None if series is None else bound(series)

    return replace(
        h, comfort_targets=bound(h.comfort_targets), temp_min_bounds=bound(h.temp_min_bounds),
        temp_max_bounds=bound(h.temp_max_bounds), away_floor_drops=bound_if(h.away_floor_drops),
        floor_raise=None if h.floor_raise is None else FloorRaise(
            bound(h.floor_raise.configured), bound(h.floor_raise.raised_by), bound_if(h.floor_raise.room_lifts),
            bound(h.floor_raise.unasked)))

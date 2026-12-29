"""Per-zone emitter strength learner driven by the store's heat balance and daily zone use.

One dimensionless strength factor per zone (0.1 to 5.0 times its first value),
for any number of zones and any mix of emitter kinds within a zone. Inside a
mixed zone the entered proportions between kinds stay as configured.

Source 1 (the store's energy balance) pins the house's total draw without
reading room slopes, so 0.5 K room sensors suffice and other learners' room
freezes do not stop it. Source 2 (each read, separable zone's daily heat use)
separates the zones while obeying the loss learner's freeze and using the
configured loss times the house level, never the learned zone ratio.
Source 3 uses thermostat-closing reports when available (a closed zone draws
a tenth).

Pure: no Home Assistant import and no coordinator reference.
``ThermalLearning`` owns one instance, persists it under ``emitter_output``,
and publishes the learned factors into ``ThermalParameters``.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Callable, NamedTuple

import numpy as np

from . import mixing_valve, slab_seed
from .const import (
    CONF_BUFFER_TANK_TEMP_ENTITY, CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_INDOOR_TEMP_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY, CONF_SPACE_PUMP_ENTITY,
    CONF_VALVE_OUTLET_TEMP_ENTITY, CONF_WOOD_TANK_BOTTOM_ENTITY, CONF_WOOD_TANK_TOP_ENTITY,
)
from .emitters import (
    EMITTER_FLOOR, EMITTER_RADIATORS, LAWS, buffer_capacity,
    emitter_ends, floor_slabs, heat_shares, nzone_first_ua, steepening, zone_entries, zone_ids,
)
from .external_heat import wood_surplus_k
from .valve_store import buffer_loss_kw

if TYPE_CHECKING:
    from .thermal_model import ThermalParameters

#: Multiplier bounds relative to each zone's first value.
SCALE_MIN, SCALE_MAX = 0.1, 5.0
#: Prior relative uncertainty on the starting value (Part 1's position or 1.0).
PRIOR_REL_SD = 0.7
#: Within-house zone deviation SD around the shared house scale (Sherman-Morrison prior).
ZONE_PRIOR_SD = 0.25
#: Persisted payload schema version (v2 stores data precision only, separated from A_0).
EMITTER_SCHEMA_VERSION = 2
#: Negative eigenvalue cutoff below which a legacy/corrupted matrix resets to zeros.
_LEGACY_PSD_TOL = 1e-4
#: Store-balance window bounds (hours) and minimum draw (kWh).
WINDOW_MIN_H, WINDOW_MAX_H, WINDOW_MIN_KWH = 0.99, 6.0, 0.5
#: Daily per-zone balance window (hours).
DAY_WINDOW_H = 24.0
#: Rest after a missing reading or gap (hours), and maximum step gap (hours).
SETTLE_H, MAX_GAP_H = 2.0, 1.25
#: Store-balance observation error: base kWh, draw fraction, and correlation factor.
STORE_ERR_BASE_KWH, STORE_ERR_DRAW_FRAC, STORE_CORR_FACTOR = 0.1, 0.15, 9.0
#: Daily zone-use relative errors (loss, exchange), half-step sensor K, and repeat factor.
LOSS_ERR_FRAC, EXCHANGE_ERR_FRAC, HALF_STEP_K, DAY_CORR_FACTOR = 0.3, 0.7, 0.25, 7.0
#: Huber outlier guard for daily open-door anomalies: trigger and clip in sigma units.
HUBER_TRIGGER_SIGMA, HUBER_CLIP_SIGMA = 3.5, 2.5
#: A closed thermostat leaves this share of open-circuit emitter draw.
CLOSED_THERMOSTAT_PART = 0.1
#: One-year exponential forgetting half-life (hours).
HALF_LIFE_H = 365.0 * 24.0
#: Added relative uncertainty in the radiator exponent away from mean learned excess.
EXPONENT_SD = 0.1
#: Pump-state disagreement threshold: windows per state and relative leftover gap.
DISAGREE_MIN_WINDOWS, DISAGREE_MAX_GAP = 10, 0.30
#: Tank rise with pump off that signals unmetered heat entering the store (K).
UNMETERED_RISE_K = 0.05
#: Relative uncertainty above which a zone is reported as ``total_only``.
TOTAL_ONLY_SD = 0.30
#: Minimum observation count required alongside posterior SD <= TOTAL_ONLY_SD for status="learned".
MIN_LEARNED_COUNT = 3
#: Water temperatures published in diagnostics (°C, at a 21 °C room).
PUBLISH_WATER_C = (35.0, 45.0, 55.0)
PUBLISH_ROOM_C = 21.0
#: Projected coordinate-descent sweeps for bounded least squares.
_CD_SWEEPS = 60


class ZoneSpec(NamedTuple):
    """Static physical description of one zone seen by the emitter learner."""

    zone_id: str
    first_values: tuple[tuple[str, float, float], ...]  # (kind, ua_first_at_30k, bend)
    air_mass_kwh_per_k: float
    configured_loss_kw_per_k: float
    internal_gain_kw: float
    slab_mass_kwh_per_k: float = 0.0
    slab_transfer_kw_per_k: float = 0.0
    direct_to_tank: bool = False
    sized: bool = False

    @property
    def has_slab(self) -> bool:
        return self.slab_mass_kwh_per_k > 0.0 and self.slab_transfer_kw_per_k > 0.0

    @property
    def first_total(self) -> float:
        return sum(ua for _, ua, _ in self.first_values)

    @property
    def ua_fingerprint(self) -> tuple[float, ...]:
        return tuple(round(ua, 8) for _, ua, _ in self.first_values)


class Sample(NamedTuple):
    """One cycle's readings handed to :meth:`EmitterLearner.observe`."""

    hour: float
    tank_c: float | None
    outlet_c: float | None
    rooms_c: tuple[float | None, ...]
    outdoor_c: float
    pump_heat_kw: float | None
    pump_on: bool
    has_heat_meter: bool
    has_outlet: bool
    tank_capacity_kwh_per_k: float
    tank_loss_kw: float
    house_loss_scale: float
    exchange_kw_per_k: tuple[tuple[float, ...], ...]
    water_moves: tuple[bool, ...]
    #: Observed valve opening or confirmed thermostat action in [0, 1]; never an unconfirmed command.
    thermostat_open: tuple[float | None, ...]
    separable: tuple[bool, ...]
    refused: bool = False
    room_frozen: bool = False
    reading_valid: bool = True
    unmetered_heat: bool = False
    store_stopped_reason: str | None = None


@dataclass
class _StoreWindow:
    start_h: float
    start_tank_c: float
    unit_kwh: np.ndarray
    heat_kwh: float = 0.0
    loss_kwh: float = 0.0
    rad_excess_num: float = 0.0
    rad_excess_den: float = 0.0
    excess_max: float = 0.0
    on_kwh: float = 0.0
    off_seen: bool = False


@dataclass
class _DayWindow:
    start_h: float
    start_rooms: list[float | None]
    start_slabs: list[float | None]
    unit_kwh: np.ndarray
    loss_kwh: np.ndarray
    ex_kwh: np.ndarray
    gains_kwh: np.ndarray


def solve_bounded(
    a_mat: np.ndarray, b_vec: np.ndarray, lo: float = SCALE_MIN, hi: float = SCALE_MAX,
) -> np.ndarray:
    """Minimize ``0.5 * x' A x - b' x`` subject to ``lo <= x <= hi``."""
    n = len(b_vec)
    if n == 0:
        return np.zeros(0)
    try:
        x = np.clip(np.linalg.solve(a_mat, b_vec), lo, hi)
    except np.linalg.LinAlgError:
        x = np.clip(b_vec / np.maximum(np.diag(a_mat), 1e-12), lo, hi)
    if n == 1:
        return np.asarray(x, dtype=float)
    for _ in range(_CD_SWEEPS):
        for i in range(n):
            diag = float(a_mat[i, i])
            if diag <= 1e-18:
                continue
            off = float(a_mat[i] @ x) - diag * float(x[i])
            x[i] = float(np.clip((float(b_vec[i]) - off) / diag, lo, hi))
    return np.asarray(x, dtype=float)


def zone_specs(p: ThermalParameters) -> tuple[ZoneSpec, ...]:
    """Build per-zone static specs in zone order from ``ThermalParameters``."""
    if p.nzone_active:
        return _nzone_specs(p)
    ids, floors, shares, entries = zone_ids(p.two_zone_enabled), floor_slabs(p), heat_shares(p), zone_entries(p)
    first_tail = list(emitter_ends(p)[1][-sum(len(e) for e in entries):])
    air_masses = (p.upper_floor_thermal_mass, p.lower_floor_thermal_mass) if p.two_zone_enabled else (p.room_thermal_mass,)
    losses = (p.upper_floor_heat_loss, p.lower_floor_heat_loss) if p.two_zone_enabled else (p.heat_loss_coefficient,)
    idx = 0
    out: list[ZoneSpec] = []
    for k, (zid, z_entries, share, slab) in enumerate(zip(ids, entries, shares, floors)):
        circuits = tuple((one.kind, float(first_tail[idx + j]), LAWS[one.kind].bend) for j, one in enumerate(z_entries))
        idx += len(z_entries)
        out.append(ZoneSpec(
            zone_id=zid, first_values=circuits,
            air_mass_kwh_per_k=float(air_masses[k]),
            configured_loss_kw_per_k=float(losses[k]),
            internal_gain_kw=float(p.internal_gains * share),
            slab_mass_kwh_per_k=float(slab.mass) if slab is not None else 0.0,
            slab_transfer_kw_per_k=float(slab.transfer) if slab is not None else 0.0,
            direct_to_tank=bool(p.slab_fed_direct and slab is not None),
            sized=any(one.size is not None for one in z_entries),
        ))
    return tuple(out)


def _nzone_specs(p: ThermalParameters) -> tuple[ZoneSpec, ...]:
    groups = p.zone_groups
    total_loss = sum(g.ua_share for g in groups) or 1.0
    total_area = sum(g.area_share for g in groups) or float(len(groups) or 1)
    out: list[ZoneSpec] = []
    for g in groups:
        is_slab = g.emitter_kind == "slab"
        kind = EMITTER_FLOOR if is_slab else EMITTER_RADIATORS
        ua1 = nzone_first_ua(p, g)
        out.append(ZoneSpec(
            zone_id=g.group_id,
            first_values=((kind, float(ua1), LAWS[kind].bend),),
            air_mass_kwh_per_k=float(g.thermal_mass_kwh_per_k),
            configured_loss_kw_per_k=float(p.heat_loss_coefficient * g.ua_share / total_loss),
            internal_gain_kw=float(p.internal_gains * g.area_share / total_area),
            slab_mass_kwh_per_k=float(g.slab_mass_kwh_per_k) if is_slab else 0.0,
            slab_transfer_kw_per_k=float(g.slab_transfer_kw_per_k) if is_slab else 0.0,
            direct_to_tank=bool(g.bypasses_valve),
        ))
    return tuple(out)


def seed_scales_from_evidence(raw_evidence: Any, p: ThermalParameters) -> dict[str, float] | None:
    """One-time conversion of Part 1's stored ``emitter_evidence`` position into zone factors."""
    if not isinstance(raw_evidence, dict):
        return None
    try:
        pos = float(raw_evidence["position"])
    except (KeyError, TypeError, ValueError):
        return None
    if not math.isfinite(pos) or pos <= 0.0:
        return None
    pos = min(1.0, pos)
    specs, (today_all, first_all), entries = zone_specs(p), emitter_ends(p), zone_entries(p)
    n_tot = sum(len(e) for e in entries)
    if len(today_all) < n_tot or len(first_all) < n_tot:
        return None
    today_tail, first_tail = today_all[-n_tot:], first_all[-n_tot:]
    out: dict[str, float] = {}
    idx = 0
    for spec, z_entries in zip(specs, entries):
        num = sum((max(float(today_tail[idx + j]), 1e-9) ** (1.0 - pos)) * (max(float(first_tail[idx + j]), 1e-9) ** pos) for j in range(len(z_entries)))
        den = sum(max(float(first_tail[idx + j]), 1e-9) for j in range(len(z_entries)))
        idx += len(z_entries)
        if den > 0.0:
            out[spec.zone_id] = float(np.clip(num / den, SCALE_MIN, SCALE_MAX))
    return out or None


def _zone_unit_draw(
    spec: ZoneSpec, water_c: float, air_c: float, slab_c: float | None, open_part: float,
) -> tuple[float, float, float, float]:
    """Return ``(total_kw, slab_kw, rad_kw, rad_excess_weighted)`` at scale 1.0."""
    if open_part <= 0.0:
        return 0.0, 0.0, 0.0, 0.0
    total = slab_kw = rad_kw = rad_xw = 0.0
    for kind, ua1, bend in spec.first_values:
        node_c = slab_c if (kind == EMITTER_FLOOR and slab_c is not None) else air_c
        excess = max(0.0, water_c - node_c)
        kw = ua1 * excess * float(steepening(excess, bend)) * open_part
        total += kw
        if kind == EMITTER_FLOOR:
            slab_kw += kw
        elif bend > 0.0:
            rad_kw += kw
            rad_xw += kw * excess
    return total, slab_kw, rad_kw, rad_xw


def _exchange_matrix(p: ThermalParameters) -> tuple[tuple[float, ...], ...]:
    if p.nzone_active:
        ids = {g.group_id: i for i, g in enumerate(p.zone_groups)}
        n = len(p.zone_groups)
        mat = [[0.0] * n for _ in range(n)]
        for i, g in enumerate(p.zone_groups):
            for other, cond in g.adjacency:
                j = ids.get(other)
                if j is not None and j != i:
                    mat[i][j] = mat[j][i] = float(cond)
        return tuple(tuple(row) for row in mat)
    return ((0.0, float(p.inter_zone_transfer)), (float(p.inter_zone_transfer), 0.0)) if p.two_zone_enabled else ((0.0,),)


def make_sample(
    p: ThermalParameters, hour: float, *, tank_c: float | None, outlet_c: float | None,
    rooms_c: tuple[float | None, ...], outdoor_c: float, pump_heat_kw: float | None,
    pump_on: bool, has_heat_meter: bool, has_outlet: bool,
    water_moves: tuple[bool, ...] | None = None,
    thermostat_open: tuple[float | None, ...] | None = None,
    separable: tuple[bool, ...] | None = None,
    refused: bool = False, room_frozen: bool = False, reading_valid: bool = True,
    unmetered_heat: bool = False, store_stopped_reason: str | None = None,
) -> Sample:
    """Build a :class:`Sample` using ``p``'s tank capacity, standing loss, and exchange."""
    k = len(zone_specs(p))
    return Sample(
        hour=hour, tank_c=tank_c, outlet_c=outlet_c, rooms_c=rooms_c, outdoor_c=outdoor_c,
        pump_heat_kw=pump_heat_kw, pump_on=pump_on, has_heat_meter=has_heat_meter, has_outlet=has_outlet,
        tank_capacity_kwh_per_k=buffer_capacity(p),
        tank_loss_kw=float(buffer_loss_kw(p, tank_c)) if tank_c is not None else 0.0,
        house_loss_scale=float(p.house_heat_loss_scale),
        exchange_kw_per_k=_exchange_matrix(p),
        water_moves=(True,) * k if water_moves is None else water_moves,
        thermostat_open=(None,) * k if thermostat_open is None else thermostat_open,
        separable=(True,) * k if separable is None else separable,
        refused=refused, room_frozen=room_frozen, reading_valid=reading_valid,
        unmetered_heat=unmetered_heat, store_stopped_reason=store_stopped_reason,
    )


def _observed_open(value: Any) -> float | None:
    """Return a validated observed valve opening or action fraction in ``[0, 1]``, else ``None``."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    fval = float(value)
    return fval if math.isfinite(fval) and 0.0 <= fval <= 1.0 else None


def _nzone_vectors(params: ThermalParameters, state: Any, watch: Any) -> tuple[tuple[float | None, ...], tuple[float | None, ...], tuple[bool, ...]]:
    """Extract room temperatures, observed valve/call telemetry (never unconfirmed commands), and flow flags."""
    groups = params.zone_groups
    temps = tuple(state.zone_temperatures or ())
    read = tuple(watch.read) if watch is not None else ()
    # watch.calls carries observed hvac_action / valve state from GroupWatch -> RoomReading, never commands.
    raw_calls = tuple(watch.calls) if watch is not None else ()
    rooms = tuple(
        temps[k] if k < len(temps) and k < len(read) and read[k] else None
        for k in range(len(groups))
    )
    calls: tuple[float | None, ...] = tuple(
        _observed_open(raw_calls[k]) if k < len(raw_calls) else None
        for k in range(len(groups))
    )
    moves = tuple((c is None or c > 0.0) and g.group_id not in params.still_fans for g, c in zip(groups, calls))
    return rooms, calls, moves


def _read_zone_vectors(
    params: ThermalParameters, state: Any, reader: Any, cfg: Any, watch: Any,
) -> tuple[tuple[float | None, ...], tuple[float | None, ...], tuple[bool, ...]]:
    if params.nzone_active:
        rooms, calls, moves = _nzone_vectors(params, state, watch)
    elif params.two_zone_enabled:
        rooms = (
            state.upper_floor_temperature if reader.read(CONF_INDOOR_TEMP_ENTITY).ok else None,
            state.lower_floor_temperature if reader.read(CONF_LOWER_FLOOR_TEMP_ENTITY).ok else None,
        )
        calls, moves = (None, None), ("upper" not in params.still_fans, "lower" not in params.still_fans)
    else:
        rooms = (state.room_temperature if reader.read(CONF_INDOOR_TEMP_ENTITY).ok else None,)
        calls, moves = (None,), ("house" not in params.still_fans,)
    pump_read = reader.read_bool(CONF_SPACE_PUMP_ENTITY) if cfg.space_circulation_pump_entity else None
    stopped = slab_seed.loop_stopped(reader) or (pump_read is not None and pump_read.ok and pump_read.flag is False)
    return rooms, calls, tuple(False for _ in moves) if stopped else moves


def _read_outlet(reader: Any) -> tuple[Any, bool]:
    outlet = reader.read(CONF_VALVE_OUTLET_TEMP_ENTITY)
    if outlet.problem == "not_configured":
        outlet = reader.read(CONF_HOUSE_SUPPLY_TEMP_ENTITY)
    return outlet, outlet.problem != "not_configured" and outlet.ok_value is not None


def _cycle_stop_and_refused(params: ThermalParameters, has_outlet: bool, served: Any, immersion: bool, defrost: bool, wood: bool, fire: bool = False, cooling: bool = False) -> tuple[str | None, bool]:
    stop_reason = "no_valve" if not mixing_valve.is_throttling(params.mixing_valve_mode) else ("no_outlet" if not has_outlet else None)
    mixed = (served.dhw > 0.0 and params.dhw_combi_tank_enabled) or (served.space > 0.0 and served.dhw > 0.0)
    return stop_reason, bool(immersion or defrost or params.second_source or mixed or wood or fire or cooling)


def build_cycle_sample(
    params: ThermalParameters, state: Any, cfg: Any, reader: Any, *,
    hour: float, heat_kw: float | None, has_meter: bool, pump_on: bool,
    served: Any, immersion: bool, defrost: bool, room_frozen: bool,
    watch: Any, separable: tuple[bool, ...], fire: bool = False, cooling: bool = False,
) -> Sample:
    """Assemble one coordinator cycle's :class:`Sample` outside ``ThermalLearning``."""
    tank_c = reader.read(CONF_BUFFER_TANK_TEMP_ENTITY).ok_value
    outlet, has_outlet = _read_outlet(reader)
    if heat_kw is not None and served.space <= 0.0 < served.dhw:
        heat_kw = 0.0
    wood = (wood_surplus_k(reader.read(CONF_WOOD_TANK_TOP_ENTITY).ok_value, reader.read(CONF_WOOD_TANK_BOTTOM_ENTITY).ok_value, tank_c) or 0.0) > 0.0
    stop_reason, refused = _cycle_stop_and_refused(params, has_outlet, served, immersion, defrost, wood, fire, cooling)
    rooms_c, calls, water_moves = _read_zone_vectors(params, state, reader, cfg, watch)
    return make_sample(
        params, hour, tank_c=tank_c, outlet_c=outlet.ok_value, rooms_c=rooms_c, outdoor_c=state.outdoor_temperature,
        pump_heat_kw=heat_kw, pump_on=pump_on, has_heat_meter=has_meter, has_outlet=has_outlet,
        water_moves=water_moves, thermostat_open=calls, separable=separable,
        refused=refused, room_frozen=room_frozen,
        reading_valid=tank_c is not None and outlet.ok_value is not None,
        unmetered_heat=immersion or wood or fire, store_stopped_reason=stop_reason,
    )


def _prior_mats(prior_scales: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Sherman-Morrison hierarchical partial-pooling prior ``(A_0, b_0)`` with exact K=1 parity."""
    k = len(prior_scales)
    if k == 0:
        return np.zeros((0, 0), dtype=float), np.zeros(0, dtype=float)
    if k == 1:
        a0 = np.array([[1.0 / (PRIOR_REL_SD ** 2)]], dtype=float)
        return a0, a0 @ prior_scales
    sigma_z2 = ZONE_PRIOR_SD ** 2
    sigma_h2 = max(0.0, PRIOR_REL_SD ** 2 - sigma_z2)
    coeff = sigma_h2 / (sigma_z2 + k * sigma_h2)
    a0 = (np.eye(k, dtype=float) - coeff * np.ones((k, k), dtype=float)) / sigma_z2
    return a0, a0 @ prior_scales


def _posterior_mats(lr: EmitterLearner) -> tuple[np.ndarray, np.ndarray]:
    """Combine on-demand hierarchical prior with persisted data-only normal equations."""
    a0, b0 = _prior_mats(lr._prior_scales)
    return a0 + lr.A_data, b0 + lr.B_data


def _fade(lr: EmitterLearner, now_h: float) -> None:
    if lr._last_h is not None and now_h > lr._last_h:
        w = 0.5 ** ((now_h - lr._last_h) / HALF_LIFE_H)
        lr.A_data = lr.A_data * w
        lr.B_data = lr.B_data * w
    lr._last_h = now_h


def _clear_counts(lr: EmitterLearner, n_zones: int) -> None:
    lr.count, lr.zone_counts = 0, [0] * n_zones
    lr.excess_sum = lr.excess_weight = lr.excess_max = 0.0


def _sync_specs(lr: EmitterLearner, specs: tuple[ZoneSpec, ...], prior_override: dict[str, float] | None = None) -> None:
    ids = tuple(s.zone_id for s in specs)
    if ids != lr.zone_ids:
        lr.zone_ids, lr._specs = ids, specs
        lr._fingerprints = {s.zone_id: s.ua_fingerprint for s in specs}
        lr._prior_scales = np.array([
            float(np.clip(prior_override[z], SCALE_MIN, SCALE_MAX)) if prior_override and z in prior_override else 1.0
            for z in ids
        ], dtype=float)
        lr.scales = lr._prior_scales.copy()
        lr.A_data = np.zeros((len(ids), len(ids)), dtype=float)
        lr.B_data = np.zeros(len(ids), dtype=float)
        _clear_counts(lr, len(ids))
        lr.on_residuals.clear()
        lr.off_residuals.clear()
        lr.states_disagree = False
        lr._slabs_c.clear()
        lr._store_win = lr._day_win = lr._last_h = lr._draw_kw = None
        return
    lr._specs = specs
    changed = [i for i, s in enumerate(specs) if lr._fingerprints.get(s.zone_id) != s.ua_fingerprint]
    if changed:
        _reset_changed_zones(lr, specs, changed)


def _reset_changed_zones(lr: EmitterLearner, specs: tuple[ZoneSpec, ...], changed: list[int]) -> None:
    for i in changed:
        lr._fingerprints[specs[i].zone_id] = specs[i].ua_fingerprint
        lr._prior_scales[i] = 1.0
        lr.A_data[i, :] = lr.A_data[:, i] = 0.0
        lr.B_data[i] = 0.0
        lr.zone_counts[i] = 0
        lr._slabs_c.pop(i, None)
    lr.scales = solve_bounded(*_posterior_mats(lr))
    lr._store_win = lr._day_win = None


def _open_parts(specs: tuple[ZoneSpec, ...], s: Sample) -> list[float]:
    return [
        0.0 if not s.water_moves[k] else (CLOSED_THERMOSTAT_PART if (to := s.thermostat_open[k]) is not None and to <= CLOSED_THERMOSTAT_PART else 1.0)
        for k in range(len(specs))
    ]


def _carry_slabs(lr: EmitterLearner, specs: tuple[ZoneSpec, ...], s: Sample, dt_h: float, open_parts: list[float]) -> list[float]:
    """Advance each slab using the measured draw times its modelled share, never the learned value."""
    assert s.outlet_c is not None and s.tank_c is not None
    rooms = [r if (r := s.rooms_c[k]) is not None else PUBLISH_ROOM_C for k in range(len(specs))]
    nodes = [lr._slabs_c.get(k, rooms[k] + 1.5) for k in range(len(specs))]
    draws = [
        _zone_unit_draw(sp, s.tank_c if sp.direct_to_tank else s.outlet_c, rooms[k], nodes[k] if sp.has_slab else None, open_parts[k])
        for k, sp in enumerate(specs)
    ]
    tot_kw = sum(float(lr.scales[k]) * draws[k][0] for k in range(len(specs)))
    for k, sp in enumerate(specs):
        if not sp.has_slab:
            continue
        if dt_h > 0.0:
            q_in = (lr._draw_kw * (float(lr.scales[k]) * draws[k][1] / tot_kw if tot_kw > 1e-6 else 0.0)
                    if lr._draw_kw is not None else sp.configured_loss_kw_per_k * s.house_loss_scale * max(0.0, rooms[k] - s.outdoor_c))
            settled = rooms[k] + q_in / sp.slab_transfer_kw_per_k
            nodes[k] = float(settled + (nodes[k] - settled) * math.exp(-sp.slab_transfer_kw_per_k * dt_h / sp.slab_mass_kwh_per_k))
        lr._slabs_c[k] = nodes[k]
    return nodes


def _step_units(specs: tuple[ZoneSpec, ...], s: Sample, nodes: list[float], open_parts: list[float]) -> tuple[np.ndarray, float, float]:
    assert s.tank_c is not None and s.outlet_c is not None
    unit = np.zeros(len(specs), dtype=float)
    rad_xw = rad_kw = 0.0
    for k, sp in enumerate(specs):
        room = r if (r := s.rooms_c[k]) is not None else PUBLISH_ROOM_C
        q1, _, rk, xw = _zone_unit_draw(sp, s.tank_c if sp.direct_to_tank else s.outlet_c, room, nodes[k] if sp.has_slab else None, open_parts[k])
        unit[k] = q1
        rad_kw += rk
        rad_xw += xw
    return unit, rad_xw, rad_kw


def _void_learner(lr: EmitterLearner, why: str) -> bool:
    lr._store_win = lr._day_win = None
    lr.reason = "states_disagree" if lr.states_disagree else why
    return False


def _gate_reason(lr: EmitterLearner, s: Sample, dt_h: float, prev_tank: float | None, prev_pump: bool) -> tuple[bool, str | None]:
    if not s.has_outlet:
        return True, "no_outlet"
    if s.store_stopped_reason is not None:
        return True, s.store_stopped_reason
    if not s.reading_valid or s.tank_c is None or s.outlet_c is None or not 0.0 <= dt_h <= MAX_GAP_H:
        lr._resume_h = s.hour + SETTLE_H
        return True, "collecting"
    unmetered = s.unmetered_heat or (not prev_pump and not s.pump_on and prev_tank is not None and s.tank_c > prev_tank + UNMETERED_RISE_K)
    if s.refused or not any(s.water_moves) or unmetered or s.hour < lr._resume_h:
        return True, "collecting"
    return False, None


def _record_state_residual(lr: EmitterLearner, w: _StoreWindow, drawn: float) -> None:
    if drawn <= 0.0:
        return
    rel = (drawn - float(w.unit_kwh @ lr.scales)) / drawn
    if w.on_kwh > 0.25 * drawn and not w.off_seen:
        lr.on_residuals = (lr.on_residuals + [rel])[-50:]
    elif w.on_kwh <= 1e-6 and w.off_seen:
        lr.off_residuals = (lr.off_residuals + [rel])[-50:]
    if len(lr.on_residuals) >= DISAGREE_MIN_WINDOWS and len(lr.off_residuals) >= DISAGREE_MIN_WINDOWS:
        lr.states_disagree = abs(sum(lr.on_residuals) / len(lr.on_residuals) - sum(lr.off_residuals) / len(lr.off_residuals)) > DISAGREE_MAX_GAP


def _update_window_excess(specs: tuple[ZoneSpec, ...], s: Sample, w: _StoreWindow) -> None:
    if s.outlet_c is None or s.tank_c is None:
        return
    for k, sp in enumerate(specs):
        if any(b > 0.0 for _, _, b in sp.first_values):
            room = r if (r := s.rooms_c[k]) is not None else PUBLISH_ROOM_C
            w.excess_max = max(w.excess_max, max(0.0, (s.tank_c if sp.direct_to_tank else s.outlet_c) - room))


def _step_store(lr: EmitterLearner, s: Sample, dt_h: float, unit_kw: np.ndarray, rad_xw: float, rad_kw: float) -> bool:
    assert s.tank_c is not None
    w = lr._store_win
    if w is None:
        lr._store_win = _StoreWindow(s.hour, s.tank_c, np.zeros(len(unit_kw), dtype=float))
        return False
    heat = float(s.pump_heat_kw or 0.0)
    w.unit_kwh += unit_kw * dt_h
    w.heat_kwh += heat * dt_h
    w.loss_kwh += s.tank_loss_kw * dt_h
    w.rad_excess_num += rad_xw * dt_h
    w.rad_excess_den += rad_kw * dt_h
    w.on_kwh += heat * dt_h if s.pump_on else 0.0
    w.off_seen |= not s.pump_on
    _update_window_excess(lr._specs, s, w)
    el = s.hour - w.start_h
    drawn = w.heat_kwh - w.loss_kwh - s.tank_capacity_kwh_per_k * (s.tank_c - w.start_tank_c)
    if el < WINDOW_MIN_H or drawn <= max(s.tank_capacity_kwh_per_k, WINDOW_MIN_KWH):
        if el >= WINDOW_MAX_H:
            lr._store_win = _StoreWindow(s.hour, s.tank_c, np.zeros(len(unit_kw), dtype=float))
        return False
    return _commit_store_window(lr, s, w, el, drawn)


def _commit_store_window(lr: EmitterLearner, s: Sample, w: _StoreWindow, el: float, drawn: float) -> bool:
    assert s.tank_c is not None
    lr._store_win = _StoreWindow(s.hour, s.tank_c, np.zeros(len(w.unit_kwh), dtype=float))
    _record_state_residual(lr, w, drawn)
    if lr.states_disagree:
        return False
    _fade(lr, s.hour)
    h_vec = w.unit_kwh
    var = STORE_CORR_FACTOR * ((STORE_ERR_BASE_KWH + STORE_ERR_DRAW_FRAC * drawn) ** 2)
    lr.A_data = lr.A_data + np.outer(h_vec, h_vec) / var
    lr.B_data = lr.B_data + h_vec * drawn / var
    lr.scales = solve_bounded(*_posterior_mats(lr))
    lr.count += 1
    lr._draw_kw = drawn / el
    lr.excess_sum += w.rad_excess_num
    lr.excess_weight += w.rad_excess_den
    lr.excess_max = max(lr.excess_max, w.excess_max)
    return True


def _new_day_win(specs: tuple[ZoneSpec, ...], s: Sample, nodes: list[float]) -> _DayWindow:
    n = len(specs)
    return _DayWindow(
        s.hour, list(s.rooms_c), [nodes[k] if specs[k].has_slab else None for k in range(n)],
        np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n),
    )


def _accumulate_day(specs: tuple[ZoneSpec, ...], s: Sample, w: _DayWindow, dt_h: float, unit_kw: np.ndarray) -> None:
    w.unit_kwh += unit_kw * dt_h
    for k, sp in enumerate(specs):
        tk = s.rooms_c[k]
        if tk is None:
            w.start_rooms[k] = None
            continue
        w.loss_kwh[k] += sp.configured_loss_kw_per_k * s.house_loss_scale * (tk - s.outdoor_c) * dt_h
        w.ex_kwh[k] += sum(c * (tk - rj) for c, rj in zip(s.exchange_kw_per_k[k], s.rooms_c) if c and rj is not None) * dt_h
        w.gains_kwh[k] += sp.internal_gain_kw * dt_h


def _huber_weight(residual: float, sigma: float) -> float:
    """Huber weight down-weighting daily residuals past ``HUBER_TRIGGER_SIGMA * sigma``."""
    abs_r = abs(residual)
    if sigma <= 0.0 or abs_r <= HUBER_TRIGGER_SIGMA * sigma:
        return 1.0
    return min(1.0, HUBER_CLIP_SIGMA * sigma / abs_r)


def _commit_day(lr: EmitterLearner, specs: tuple[ZoneSpec, ...], s: Sample, w: _DayWindow, nodes: list[float]) -> bool:
    if lr.states_disagree:
        return False
    updated = False
    _fade(lr, s.hour)
    for k, sp in enumerate(specs):
        t_start, t_end = w.start_rooms[k], s.rooms_c[k]
        if t_start is None or t_end is None or not s.separable[k] or w.unit_kwh[k] <= 0.0:
            continue
        slab_delta = sp.slab_mass_kwh_per_k * (nodes[k] - ss) if sp.has_slab and (ss := w.start_slabs[k]) is not None else 0.0
        used = w.loss_kwh[k] + w.ex_kwh[k] - w.gains_kwh[k] + sp.air_mass_kwh_per_k * (t_end - t_start) + slab_delta
        if used <= 0.0:
            continue
        step_kwh = HALF_STEP_K * math.sqrt(2.0) * sp.air_mass_kwh_per_k
        var = ((LOSS_ERR_FRAC * w.loss_kwh[k]) ** 2 + (EXCHANGE_ERR_FRAC * w.ex_kwh[k]) ** 2 + step_kwh ** 2) * DAY_CORR_FACTOR
        h_k = float(w.unit_kwh[k])
        huber_w = _huber_weight(used - h_k * float(lr.scales[k]), math.sqrt(var))
        lr.A_data[k, k] += huber_w * (h_k * h_k) / var
        lr.B_data[k] += huber_w * (h_k * used) / var
        lr.zone_counts[k] += 1
        updated = True
    if updated:
        lr.scales = solve_bounded(*_posterior_mats(lr))
    return updated


def _step_day(lr: EmitterLearner, specs: tuple[ZoneSpec, ...], s: Sample, dt_h: float, unit_kw: np.ndarray, nodes: list[float]) -> bool:
    if lr._day_win is None:
        lr._day_win = _new_day_win(specs, s, nodes)
        return False
    w = lr._day_win
    _accumulate_day(specs, s, w, dt_h, unit_kw)
    if s.hour - w.start_h < DAY_WINDOW_H - 1e-6:
        return False
    lr._day_win = _new_day_win(specs, s, nodes)
    return _commit_day(lr, specs, s, w, nodes)


def _update_reason(lr: EmitterLearner) -> None:
    if lr.states_disagree:
        lr.reason = "states_disagree"
    elif lr.count == 0 and not any(lr.zone_counts):
        lr.reason = "collecting"
    else:
        lr.reason = "total_only" if any(sd > TOTAL_ONLY_SD for sd in lr.rel_uncertainties()) else None


def _observe_sample(lr: EmitterLearner, p: ThermalParameters, s: Sample) -> bool:
    specs = zone_specs(p)
    _sync_specs(lr, specs)
    lr._last_separable, lr._last_rooms_read = s.separable, tuple(r is not None for r in s.rooms_c)
    lr._last_calling_known = tuple(t is not None for t in s.thermostat_open)
    dt_h = 0.0 if lr._last_obs_h is None else s.hour - lr._last_obs_h
    prev_tank, prev_pump = lr._last_tank_c, lr._last_pump_on
    lr._last_obs_h, lr._last_tank_c, lr._last_pump_on = s.hour, s.tank_c, s.pump_on
    blocked, why = _gate_reason(lr, s, dt_h, prev_tank, prev_pump)
    if blocked:
        return _void_learner(lr, why or "collecting")
    open_parts = _open_parts(specs, s)
    nodes = _carry_slabs(lr, specs, s, dt_h, open_parts)
    unit_kw, rad_xw, rad_kw = _step_units(specs, s, nodes, open_parts)
    closed = _step_day(lr, specs, s, dt_h, unit_kw, nodes) if not s.room_frozen else _drop_day(lr)
    if (s.pump_on and not s.has_heat_meter) or (s.pump_heat_kw is None and s.pump_on):
        lr._store_win = None
        if lr.count == 0 and not any(lr.zone_counts):
            lr.reason = "collecting"
        return closed
    closed |= _step_store(lr, s, dt_h, unit_kw, rad_xw, rad_kw)
    _update_reason(lr)
    return closed


def _drop_day(lr: EmitterLearner) -> bool:
    lr._day_win = None
    return False


def _learner_as_dict(lr: EmitterLearner) -> dict[str, Any]:
    if not lr.zone_ids:
        return {}
    zones = {
        zid: {
            "value": round(float(lr.scales[k]), 6),
            "first_value": round(float(lr._specs[k].first_total), 6),
            "count": int(lr.zone_counts[k]),
            "excess_max": round(float(lr.excess_max), 3),
            "fingerprint": list(lr._fingerprints.get(zid, ())),
        }
        for k, zid in enumerate(lr.zone_ids)
    }
    return {
        "schema_version": EMITTER_SCHEMA_VERSION,
        "prior_split": True,
        "zones": zones, "count": int(lr.count),
        "prior_scales": [round(float(x), 6) for x in lr._prior_scales],
        "A_data": [[round(float(v), 6) for v in row] for row in lr.A_data],
        "B_data": [round(float(v), 6) for v in lr.B_data],
        "excess_sum": round(float(lr.excess_sum), 4),
        "excess_weight": round(float(lr.excess_weight), 4),
        "excess_max": round(float(lr.excess_max), 3),
        "states_disagree": bool(lr.states_disagree),
        "on_residuals": [round(float(x), 4) for x in lr.on_residuals[-50:]],
        "off_residuals": [round(float(x), 4) for x in lr.off_residuals[-50:]],
        "seeded_from_evidence": bool(lr.seeded_from_evidence),
    }


def _project_psd(mat: np.ndarray) -> tuple[np.ndarray, bool]:
    """Symmetrize and project PSD; return ``(zeros, True)`` if minimum eigenvalue < ``-_LEGACY_PSD_TOL``."""
    sym = 0.5 * (mat + mat.T)
    eigvals, eigvecs = np.linalg.eigh(sym)
    if float(eigvals.min()) < -_LEGACY_PSD_TOL:
        return np.zeros_like(sym), True
    return np.asarray((eigvecs * np.maximum(eigvals, 0.0)) @ eigvecs.T, dtype=float), False


def _parse_matrices(raw: dict[str, Any], n: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, bool]:
    prior = np.array(raw["prior_scales"], dtype=float)
    if prior.shape != (n,) or not np.isfinite(prior).all():
        raise ValueError("invalid prior_scales")
    prior_clipped = np.clip(prior, SCALE_MIN, SCALE_MAX)
    is_v2 = "A_data" in raw
    a_raw = np.array(raw["A_data" if is_v2 else "precision"], dtype=float)
    b_raw = np.array(raw["B_data" if is_v2 else "rhs"], dtype=float)
    if a_raw.shape != (n, n) or b_raw.shape != (n,):
        raise ValueError("shape mismatch")
    if not (np.isfinite(a_raw).all() and np.isfinite(b_raw).all()):
        raise ValueError("non-finite")
    if not is_v2:
        inv_var = 1.0 / (PRIOR_REL_SD ** 2)
        a_raw = 0.5 * (a_raw + a_raw.T) - np.diag(np.full(n, inv_var, dtype=float))
        b_raw = b_raw - inv_var * prior_clipped
    a_data, was_reset = _project_psd(a_raw)
    b_data = np.zeros(n, dtype=float) if was_reset else b_raw
    return a_data, b_data, prior_clipped, was_reset


def _load_learner(lr: EmitterLearner, raw: Any, p: ThermalParameters, raw_evidence: Any = None) -> None:
    specs = zone_specs(p)
    if not isinstance(raw, dict) or not raw.get("zones"):
        _sync_specs(lr, specs)
        lr.seed_from_evidence(raw_evidence, p)
        return
    ids, zones = tuple(s.zone_id for s in specs), raw.get("zones")
    if not isinstance(zones, dict) or set(zones) != set(ids):
        _sync_specs(lr, specs)
        return
    try:
        a_data, b_data, prior, was_reset = _parse_matrices(raw, len(ids))
        lr.zone_ids, lr._specs = ids, specs
        lr._fingerprints = {zid: tuple(float(x) for x in zones[zid].get("fingerprint", ())) for zid in ids}
        lr._prior_scales = prior
        lr.A_data, lr.B_data = a_data, b_data
        lr.scales = solve_bounded(*_posterior_mats(lr))
        if was_reset:
            _clear_counts(lr, len(ids))
            lr.seeded_from_evidence = False
        else:
            lr.count = max(0, int(raw.get("count", 0)))
            lr.zone_counts = [max(0, int(zones[zid].get("count", 0))) for zid in ids]
            lr.excess_sum = max(0.0, float(raw.get("excess_sum", 0.0)))
            lr.excess_weight = max(0.0, float(raw.get("excess_weight", 0.0)))
            lr.excess_max = max(0.0, float(raw.get("excess_max", 0.0)))
            lr.seeded_from_evidence = bool(raw.get("seeded_from_evidence", False))
        lr.states_disagree = bool(raw.get("states_disagree", False))
        lr.on_residuals = [float(x) for x in raw.get("on_residuals", ()) if math.isfinite(float(x))][-50:]
        lr.off_residuals = [float(x) for x in raw.get("off_residuals", ()) if math.isfinite(float(x))][-50:]
        _sync_specs(lr, specs)
        _update_reason(lr)
    except (KeyError, TypeError, ValueError, OverflowError):
        _sync_specs(lr, specs)


def _zone_status(lr: EmitterLearner, k: int, sd: float) -> str:
    """Return ``"learned"``, ``"pooled"`` (shrunk via ``A_0``), or ``"prior"``."""
    n_zones = len(lr.zone_ids)
    obs_count = (lr.count + lr.zone_counts[k]) if n_zones == 1 else lr.zone_counts[k]
    if sd <= TOTAL_ONLY_SD and obs_count >= MIN_LEARNED_COUNT:
        return "learned"
    has_house_data = lr.count > 0 or any(lr.zone_counts) or bool(lr.A_data.size and np.any(lr.A_data > 0.0))
    return "pooled" if (n_zones > 1 and has_house_data) else "prior"


def _zone_diag_row(lr: EmitterLearner, k: int, spec: ZoneSpec, sd: float) -> dict[str, Any]:
    has_learned = lr.count > 0 or lr.zone_counts[k] > 0
    help_hint: str | None = None
    if lr.states_disagree:
        why: str | None = "states_disagree"
    elif lr.reason == "no_outlet":
        why = "no_outlet"
    elif sd > TOTAL_ONLY_SD and has_learned:
        why = "total_only"
        help_hint = (
            "no_sensor" if k < len(lr._last_rooms_read) and not lr._last_rooms_read[k]
            else ("calling_unknown" if k < len(lr._last_calling_known) and not lr._last_calling_known[k] else None)
        )
    else:
        why = None if has_learned else lr.reason
    return {
        "zone_id": spec.zone_id, "scale": round(float(lr.scales[k]), 4),
        "value": round(float(lr.scales[k]) * spec.first_total, 4),
        "first_value": round(float(spec.first_total), 4), "uncertainty": round(float(sd), 4),
        "source": "learned" if has_learned else ("size" if spec.sized else "first_value"),
        "status": _zone_status(lr, k, sd),
        "count": int(lr.count), "zone_count": int(lr.zone_counts[k]), "reason": why, "help": help_hint,
        "learned_up_to_c": round(PUBLISH_ROOM_C + lr.excess_max, 1) if lr.excess_max > 0.0 else None,
    }


def _diagnostics_view(lr: EmitterLearner, p: ThermalParameters) -> dict[str, Any]:
    lr.ensure_specs(p)
    rows = [_zone_diag_row(lr, k, sp, sd) for k, (sp, sd) in enumerate(zip(lr._specs, lr.rel_uncertainties()))]
    outputs = {f"{int(w)}c": {"kw": round(kw, 4), "rel_sd": round(sd, 4)} for w in PUBLISH_WATER_C for kw, sd in (lr.output_at(w),)}
    disagree = (
        {"on_mean": round(sum(lr.on_residuals) / len(lr.on_residuals), 4), "off_mean": round(sum(lr.off_residuals) / len(lr.off_residuals), 4)}
        if lr.states_disagree and lr.on_residuals and lr.off_residuals else None
    )
    return {
        "zones": rows, "stands_still": lr.reason, "windows": int(lr.count),
        "excess_avg_k": round(lr.excess_avg_k, 2), "excess_max_k": round(lr.excess_max, 2),
        "learned_up_to_c": round(PUBLISH_ROOM_C + lr.excess_max, 1) if lr.excess_max > 0.0 else None,
        "outputs_at_c": outputs, "states_disagree": disagree,
    }


class EmitterLearner:
    """Per-zone Bayesian least-squares learner on top of each zone's first values."""

    def __init__(self) -> None:
        self.zone_ids: tuple[str, ...] = ()
        self._specs: tuple[ZoneSpec, ...] = ()
        self._fingerprints: dict[str, tuple[float, ...]] = {}
        self._prior_scales: np.ndarray = np.zeros(0, dtype=float)
        self.scales: np.ndarray = np.zeros(0, dtype=float)
        self.A_data: np.ndarray = np.zeros((0, 0), dtype=float)
        self.B_data: np.ndarray = np.zeros(0, dtype=float)
        self.count: int = 0
        self.zone_counts: list[int] = []
        self.excess_sum: float = 0.0
        self.excess_weight: float = 0.0
        self.excess_max: float = 0.0
        self.on_residuals: list[float] = []
        self.off_residuals: list[float] = []
        self.states_disagree: bool = False
        self.reason: str | None = "collecting"
        self.seeded_from_evidence: bool = False
        self._last_h: float | None = None
        self._last_obs_h: float | None = None
        self._last_tank_c: float | None = None
        self._last_pump_on: bool = False
        self._resume_h: float = -math.inf
        self._slabs_c: dict[int, float] = {}
        self._draw_kw: float | None = None
        self._store_win: _StoreWindow | None = None
        self._day_win: _DayWindow | None = None
        self._last_separable: tuple[bool, ...] = ()
        self._last_rooms_read: tuple[bool, ...] = ()
        self._last_calling_known: tuple[bool, ...] = ()

    def ensure_specs(self, p: ThermalParameters) -> None:
        _sync_specs(self, zone_specs(p))

    def seed_from_evidence(self, raw_evidence: Any, p: ThermalParameters) -> bool:
        """Read Part 1's stored position once when ``emitter_output`` is not yet stored."""
        if self.seeded_from_evidence or self.count > 0 or any(self.zone_counts):
            return False
        seeded = seed_scales_from_evidence(raw_evidence, p)
        if not seeded:
            return False
        self.zone_ids = ()
        _sync_specs(self, zone_specs(p), prior_override=seeded)
        self.seeded_from_evidence = True
        return True

    def strengths(self, p: ThermalParameters) -> tuple[tuple[str, float], ...]:
        self.ensure_specs(p)
        return tuple((zid, float(sc)) for zid, sc in zip(self.zone_ids, self.scales))

    def observe(self, p: ThermalParameters, s: Sample) -> bool:
        return _observe_sample(self, p, s)

    def covariance(self) -> np.ndarray:
        if len(self._prior_scales) == 0:
            return np.zeros((0, 0), dtype=float)
        a_post, _ = _posterior_mats(self)
        try:
            return np.asarray(np.linalg.inv(a_post), dtype=float)
        except np.linalg.LinAlgError:
            return np.diag(1.0 / np.maximum(np.diag(a_post), 1e-12))

    def rel_uncertainties(self) -> list[float]:
        cov = self.covariance()
        return [float(math.sqrt(max(0.0, cov[k, k])) / max(float(self.scales[k]), 1e-6)) for k in range(len(self.scales))]

    @property
    def excess_avg_k(self) -> float:
        return self.excess_sum / self.excess_weight if self.excess_weight > 0.0 else 0.0

    def output_at(self, water_c: float, room_c: float = PUBLISH_ROOM_C) -> tuple[float, float]:
        if not self._specs:
            return 0.0, 0.0
        draws = [_zone_unit_draw(sp, water_c, room_c, room_c + 2.0 if sp.has_slab else None, 1.0) for sp in self._specs]
        h_vec = np.array([d[0] for d in draws], dtype=float)
        q_rad = sum(float(self.scales[k]) * draws[k][2] for k in range(len(self._specs)))
        total = float(h_vec @ self.scales)
        if total <= 1e-9:
            return 0.0, 0.0
        var = max(0.0, float(h_vec @ self.covariance() @ h_vec))
        if self.excess_weight > 0.0 and q_rad > 0.0:
            exp_term = q_rad * EXPONENT_SD * abs(math.log(max(water_c - room_c, 1e-3) / max(self.excess_avg_k, 1.0)))
            var += exp_term * exp_term
        return total, float(math.sqrt(var) / total)

    def as_dict(self) -> dict[str, Any]:
        return _learner_as_dict(self)

    def load(self, raw: Any, p: ThermalParameters, raw_evidence: Any = None) -> None:
        _load_learner(self, raw, p, raw_evidence)

    def diagnostics_view(self, p: ThermalParameters) -> dict[str, Any]:
        return _diagnostics_view(self, p)

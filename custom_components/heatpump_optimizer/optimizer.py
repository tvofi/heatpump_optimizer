"""Model Predictive Control optimizer for heat pump cost minimization.

Plans the heat pump's power schedule over the forecast horizon (24 h by
default, 15-minute steps) against forecast prices and weather, re-solved every
update interval with only the first step ever acted on.

**How the solve is structured.** Hot water is a deferrable on/off load, so it
is planned first by a linear program plus a cheapest-first repair against the
real tank simulation (`dhw_planner.DhwPlanner`); a gradient solver would
smear it into an unrealizable trickle. Space heating is then optimized around
the fixed DHW blocks by multi-start L-BFGS-B, and one co-optimization pass
re-plans hot water against the solved space profile where the two competed
for the compressor.

**What the space objective actually minimizes:**

    grid_cost(P_space + P_dhw)        piecewise in PV surplus, × price_weight
    + comfort terms                   pull-to-target, floor/ceiling penalties
    + (starts + capacity tariff)      × price_weight
    + terminal cost                   value of heat stored at the horizon end

Every term but the comfort penalties is in currency. There used to be one more
— a `0.01 · Σ ΔP²` smoothness regulariser — and it was removed in v3.9.0
because it was priced in invented units and cost real money: about 5 % of the
two-zone winter bill, at no reduction in compressor starts. Discouraging
chatter is `cycling_cost`'s job, and that is denominated in currency per
start, so the trade against electricity is one the user can read.

subject to 0 ≤ P_space[k] ≤ P_max − P_dhw[k] (the pump can be off; values
below its modulation floor read as duty cycling within the step, unless a
start has a price or the install probe says the write surface cannot realize
that (``clamp_planned_levels``): the plan is then committed to runs in
``{0} ∪ [p_min, p_max]``, ``_commit_runs``) and the
thermal dynamics of the configured model. Comfort bounds are soft penalties,
not constraints — a hard band could make a cold morning infeasible.

Weather anticipation is emergent rather than a separate term: the trajectory
simulation applies forecast solar gain and wind/rain loss factors at each
step, so heating before a sunny spell or coasting into a windy evening prices
itself.
"""
from __future__ import annotations

import contextlib
import importlib
import logging
import math
import time as _time_mod
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta
from functools import partial
from collections.abc import Mapping, Sequence
from types import SimpleNamespace
from typing import Any, Callable, Iterable, NamedTuple

import numpy as np
from scipy.optimize import minimize

from . import heat_price, mixing_valve, pv, slot_drivers
from .const import (
    DEFAULT_CYCLING_COST,
    DEFAULT_PRICE_RISK_LAMBDA,
    DEFAULT_TANK_ROOM_TEMP, ECONOMY_ABSOLUTE_FLOOR, HYBRID_SOURCE,
    PUMP_DUTY_MODES, WOOD_TANK_MAX_TEMP,
)
from .batchmath import row_sums
from .zone_groups import sum_groups
from .dhw_charges import ChargeRuns, descend_quietened, known_build, repair_caps, run_levels
from .dhw_planner import DhwPlanner, hot_water_breach_cost, hot_water_gaps, shortfall_price
from .drift import utc_step_starts
from .ledger import savings_pct
from .plan_slots import restate_dhw_cost
from .published_plan import dhw_plan_info
from .entry_config import EntryConfig
from .fd_gradient import batch_fd_gradient as _batch_fd_gradient, run_once as _run_once
from .manual_plan import _pin_is_free
from .comfort_floor import mark_room_floor, raised_floor
from .payload import (
    CurrentAction,
    IDLE_REASONS,
    REASON_COMFORT_FLOOR,
    REASON_CHEAP_PRICE,
    REASON_PREHEAT_WEATHER,
    REASON_SCHEDULED,
    REASON_TERMINAL_VALUE,
    REASON_SOLAR_SURPLUS,
    REASON_DHW_WINDOW,
    REASON_DHW_READY,
    REASON_DHW_PREHEAT,
    REASON_LEGIONELLA,
    REASON_IDLE,
    REASON_IDLE_OTHER,
    REASON_IDLE_FUSE,
    REASON_IDLE_SOLAR,
    REASON_IDLE_DEARER,
    REASON_IDLE_COASTING,
    REASON_MANUAL,
    REASON_PUMP_MODE,
    mark_cap_reasons,
)
from .wood_fuel import WOOD_SOURCE
from .zone_solver import (
    Target, ZoneComfort, binding_room, binding_view, comfort_terms, demand_terms, held_zones, named_tracks,
    own_temperatures, shortfall_kw, steady_loss_kw, stored_heat_kwh, stores, thermostat_demand_kw, ua_mean,
    zone_caps, zone_comforts, zone_configs, zone_mold_floors, zone_state, zone_table,
)
from .thermal_model import (
    CHANNEL_ACTIVE_KW,
    ThermalModel,
    ThermalParameters,
    ThermalState,
    WeatherSeries,
    mean_humidity,
    step_humidity,
    channel_heating_draw, channel_heating_steps,
    refill_power_kwh,
    combi_dhw_net_series,
    combi_space_net_kw,
    levels_clamped,
    plan_step_runs,
    planned_draw_runs,
    planned_draws_run,
    delivered_heat_kw,
    project_planned_levels,
    project_space_against,
    weather_or_calm,
    power_for_heat_kw,
    added_power_for_heat_per_cop_kw,
)
from .valve_store import (
    HELD_BISECTIONS, SecondSource, buffer_loss_kw, cap_deferred_cost, end_price, fuel_cost, fuel_report, priced_source,
    settled_floors, source_planned_sek, valve_charge_demand, valve_hold_temperature, valve_top_draw, valve_top_equilibrium,
)
from .tariff import (
    CapacityTariff,
    DESCENT_HINGE_KW,
    PeakBilling,
    billed_windows,
    metering_windows,
    peak_cost,
    peak_cost_batch,
    peak_cost_smooth,
    plan_window_days,
    realised_peak,
    window_factors,
)
from .dhw_schedule import weekdays_before_steps
from . import duty_legs, heat_energy, plan_breach, runs
from .lockstep import evaluations_in_order, ranked_starts, run_in_order

_LOGGER = logging.getLogger(__name__)

#: The share of the horizon's cheapest steps stored heat is bought back in:
#: the settlement's refill price is that quantile of the window's prices, and
#: under a part-load derate its refill rate is the heat spread over that share.
_REFILL_PRICE_QUANTILE = 0.25


def _duty_floor(opt: HeatPumpOptimizer) -> float | None:
    """``p_min`` on a clamped install, else ``None`` (the duty-cycle reading)."""
    return (
        float(opt.model.params.min_electrical_power)
        if opt.config.clamp_planned_levels
        else None
    )


def _realize_draw(
    clamp: bool,
    space: np.ndarray,
    dhw: np.ndarray | None,
    p_min: float,
    p_max: float,
) -> tuple[np.ndarray, np.ndarray | None]:
    """Space and, when present, DHW at the power the write surface can deliver: identity unless the install
    cannot duty-cycle."""
    if dhw is None:
        return (project_planned_levels(space, p_min, p_max) if clamp else space), None
    return _realize_joint(clamp, space, dhw, p_min, p_max)


def _realize_joint(
    clamp: bool,
    space: np.ndarray,
    dhw: np.ndarray,
    p_min: float,
    p_max: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Space and DHW as :func:`_realize_draw` ships them, DHW present.

    On a clamped install one compressor serves both channels: DHW ships as
    its own projection and space projects against it (#3289), so the total
    never exceeds ``p_max`` nor runs below ``p_min``.
    """
    if not clamp:
        return space, dhw
    tank = project_planned_levels(dhw, p_min, p_max)
    return project_space_against(space, tank, p_min, p_max), tank


def _engaged(opt: HeatPumpOptimizer) -> bool:
    """A start has a price, or the install cannot duty-cycle: the solve plans runs.

    Engaged, a solve descends on the relaxed objective and ships the best of
    :func:`_commit_runs`' candidates; unengaged it is the duty-cycle reading,
    with no start term to price.
    """
    return opt.config.start_price > 0 or opt.config.clamp_planned_levels


def _charge_runs(opt: HeatPumpOptimizer, running: bool) -> ChargeRuns | None:
    """What an engaged solve hands the hot-water planner so its charges ship
    as runs too (``dhw_charges.commit_charges``); ``None`` unengaged."""
    if not _engaged(opt):
        return None
    return ChargeRuns(opt.config.start_price, running, opt.config.clamp_planned_levels)


#: The objectives a multi-start descends on in place of the true one
#: (:func:`_descent_pair`): without the start term, and without the
#: duty-switch term as well.
_RELAXED, _UNPRICED = "relaxed", "unpriced"
#: A stage call's descent arms beside ``_UNPRICED`` (:func:`_relaxed_plans`), and the undescended all-off arm.
_BOTH, _OPERAND, _OFF = "both", "operand", "off"


def _first_solve_branches(opt: HeatPumpOptimizer, space_pins: Any, dhw_pins: Any, repairs_caps: bool) -> bool:
    """Whether a cycle's first solve runs each descent arm through every stage
    call (R11-SEAM-solver-coopt): a stop is priced, and no pin release or cap
    repair re-solves under other constraints after it."""
    return (opt.config.start_price > 0 and _priced_stops(opt) is not None and space_pins is None
            and dhw_pins is None and not repairs_caps)


def _descent_pair(
    opt: HeatPumpOptimizer, objective: Callable[..., float], objective_batch: Callable[..., np.ndarray],
    descent: str = _RELAXED,
) -> tuple[Callable[..., float], Callable[..., np.ndarray]]:
    """The objective and batch twin a solve's multi-start descends on.

    An engaged solve's are the relaxed pair, without the start term: a step's
    start share ``a[k] * (1 - r[k-1])`` is a product of two neighbouring
    unknowns, so its gradient in either is zero wherever the other sits at
    its end, and a descent priced with it stays where its start lay
    (measured by Bankaifan, pull request 3529). The duty-switch operand
    stays: every summand of it is a level or the smaller of two, never a
    product. Unengaged, the pair handed in.
    """
    if not _engaged(opt):
        return objective, objective_batch
    return partial(objective, descent=descent), partial(objective_batch, descent=descent)


#: Finished descents of one hot-water solve by everything they read (#4590).
_DescentMemo = dict[tuple[Any, ...], Any]


def _descend(
    opt: HeatPumpOptimizer, scope: _Scope, starts: list[np.ndarray], dhw_plan: np.ndarray,
    descent: str, memo: _DescentMemo | None,
) -> Any:
    """One multi-start on ``descent``, or the finished one ``memo`` holds for the same inputs.

    A branched first solve re-descends from the same start for each arm; the
    descent is deterministic, so a hit is the result a second run would return.
    """
    bounds, objective, objective_batch, avail = scope
    key = (descent, tuple(bounds), None if avail is None else avail.tobytes(),
           dhw_plan.tobytes(), tuple(x.tobytes() for x in starts))
    if memo is not None and key in memo:
        return memo[key]
    pair = _descent_pair(opt, objective, objective_batch, descent)
    res = _multi_start_minimize(
        pair[0], starts, bounds, args=(dhw_plan,), maxiter=300, batch_objective=pair[1],
        free_batch=partial(pair[1], held=False),
        **({"move_starts": partial(_with_group_continuation, opt, 0, pair, bounds, args=(dhw_plan,))}
           if opt.model.params.nzone_active else {}))
    opt._evaluations += res.evaluations
    if memo is not None:
        memo[key] = res
    return res


def _committed_ends(opt: HeatPumpOptimizer, res: Any) -> np.ndarray:
    """What the candidate stage commits of a multi-start: its winner, or every end where a start costs.

    The ends are a row each, best first. The descents ran without the start cost, which is worth
    more than they differ by, so their order, down to the CPU's rounding, is not the plans' order.
    """
    return np.asarray(res.ends if opt.config.start_price > 0 else res.x, dtype=float)


def _relaxed_plans(
    opt: HeatPumpOptimizer, rescope: Callable[[np.ndarray | None], tuple[np.ndarray, _Scope]],
    scope: _Scope, headroom: np.ndarray, starts: list[np.ndarray], dhw_plan: np.ndarray,
    arm: str = _BOTH, memo: _DescentMemo | None = None, quieten: bool = False,
) -> tuple[Any, list[np.ndarray]]:
    """The multi-start's result for a space solve beside ``dhw_plan``, and the
    relaxed plans the candidate stage commits.

    The first is that result. Where a switch has a price (a stop is learned
    and a start costs) the solve adds the plan a solve that prices no stop
    descends to, in the bound no stop cuts: the relaxed descent weighs a switch at the combined draw and the
    true objective in starts, so the descent that avoids a switch can commit
    to a plan the true objective scores above the one that kept it (measured
    on R10-DUTY-SWITCH-PLANNER-PRICE's fixture). The true objective judges
    the candidates of both. ``arm`` drops one descent where a stop is priced
    (R11-SEAM-solver-coopt); the result is then that descent's own.
    ``quieten`` sends each descent through ``descend_quietened``.
    """
    def descend(at: _Scope, begin: list[np.ndarray], descent: str) -> Any:
        if not quieten:
            return _descend(opt, at, begin, dhw_plan, descent, memo)
        return descend_quietened(lambda x: _descend(opt, at, x, dhw_plan, descent, memo), begin, dhw_plan, _lower_bound_start(at[0]))
    priced = opt.config.start_price > 0 and _priced_stops(opt) is not None
    res, plans = None, []
    if arm != _UNPRICED or not priced:
        res = descend(scope, starts, _RELAXED)
        plans.append(np.clip(_committed_ends(opt, res), 0.0, headroom))
    if arm != _OPERAND and priced:
        free_room, free = rescope(None)
        free_res = descend(free, [np.minimum(x, free_room) for x in starts], _UNPRICED)
        plans.append(np.clip(_committed_ends(opt, free_res), 0.0, free_room))
        res = free_res if res is None else res
    return res, plans


def _priced_stops(opt: HeatPumpOptimizer) -> tuple[float, float] | None:
    """The learned stop probability per switch direction, latched or not, ``None`` when none stops.

    The lost running time is charged on this alone; the price is this times
    ``start_price``, so an install that prices no start prices no switch.
    """
    stops = duty_legs.priced_pair(opt.config.duty_switch_stop_probability, 1.0)
    return stops if max(stops) > 0 else None


def _leg_rule(opt: HeatPumpOptimizer) -> duty_legs.LegRule:
    """The leg rule the arbiter serves a both step by: the latched pairs and the minimum legs this solve prices."""
    return duty_legs.entry_rule(duty_legs.leg_rule(
        _priced_stops(opt) or (0.0, 0.0), duty_legs.priced_pair(opt.config.duty_switch_off_seconds),
        opt.config.duty_switch_unlatched), opt.config, opt.config.duty_leg_before, opt.config.duty_leg_stopped,
        opt.config.dhw_approach_minutes)._replace(served=opt.config.serves_duty_legs)


def _stop_availability(
    opt: HeatPumpOptimizer, start: np.ndarray, dhw_plan: np.ndarray, p_max: float
) -> np.ndarray | None:
    """The running share a priced stop and the minimum legs leave each step of the profile a solve starts from.

    Read on the levels that profile ships, so the charged step holds a
    heating leg the arbiter serves. ``None`` unless a stop with a measured off
    time is priced or a minimum leg moves heating minutes: the caller then
    makes today's calls.
    """
    stops = _priced_stops(opt)
    lost = 0.0 if stops is None else duty_legs.lost_share(stops, duty_legs.priced_pair(opt.config.duty_switch_off_seconds))
    space, tank = _realize_joint(
        opt.config.clamp_planned_levels,
        np.minimum(start, np.maximum(0.0, p_max - dhw_plan)),
        dhw_plan, opt.model.params.min_electrical_power, p_max,
    )
    return duty_legs.availability(space, tank, lost, _duty_floor(opt), _leg_rule(opt))


def _with_stop_availability(
    opt: HeatPumpOptimizer,
    start: np.ndarray | None,
    dhw_plan: np.ndarray,
    p_max: float,
    objective: Callable[..., float],
    objective_batch: Callable[..., np.ndarray],
) -> tuple[np.ndarray, Callable[..., float], Callable[..., np.ndarray]]:
    """What a priced stop changes about one space solve: its bound and its objectives.

    The heat pump serves one circuit at a time, so a DHW block eats into the
    capacity available for space heating during that step, and a stop after
    it into the step that follows. The availability vector is constant for
    the solve and is kept on the optimizer beside the requirement, so the
    plan that is adopted publishes with the vector it was scored with. With
    none, the bound is ``p_max - dhw`` and the objectives the ones handed in;
    so with no ``start``, the solve of an install that prices no stop.
    """
    avail = opt._space_avail = None if start is None else _stop_availability(opt, start, dhw_plan, p_max)
    headroom = duty_legs.space_headroom(p_max, dhw_plan, avail, _duty_floor(opt))
    if avail is None:
        return headroom, objective, objective_batch
    return headroom, partial(objective, avail=avail), partial(objective_batch, avail=avail)


def _at_exo(
    exo: np.ndarray | None, serve: bool, requirement: np.ndarray | None,
    scalar: Callable[..., float], batch: Callable[..., np.ndarray],
) -> tuple[Callable[..., float], Callable[..., np.ndarray]]:
    """An objective and its twin beside a combi store's exogenous flux, the store's shortfall under the hot-water
    ``requirement`` priced where the solve is to ``serve`` it. As they stand without a flux."""
    if exo is None:
        return scalar, batch
    beside = {"buffer_exo_kw": exo, "store_requirement": requirement if serve else None}
    return partial(scalar, **beside), partial(batch, **beside)


def _beside_key(exo: np.ndarray | None, serve: bool, requirement: np.ndarray | None) -> tuple[bytes | None, ...]:
    """What ``_at_exo`` binds, as a key."""
    return tuple(None if bound is None else bound.tobytes() for bound in (exo, requirement if serve else None))


def _store_short(requirement: np.ndarray | None, temps: np.ndarray, prices: np.ndarray) -> Any:
    """A combi store's shortfall under the hot-water ``requirement`` at the ranking's price: one walk's, or each
    row's of a batch; ``None`` where nothing is priced. No dead band of ``SHORTFALL_K``: a descent stops on its step."""
    if requirement is None:
        return None
    short = [float(np.sum(np.maximum(0.0, hot_water_gaps(requirement, row)))) for row in np.atleast_2d(temps)]
    return shortfall_price(prices) * (short[0] if temps.ndim == 1 else np.array(short))


def _plus_term(total: Any, term: Any) -> Any:
    """``total`` plus ``term`` where there is one: a level cost and its start or duty-switch
    term, or the space draw and the hot water's, whose sum the grid sees (one compressor)."""
    return total if term is None else total + term


def _shipped_and_received(
    opt: HeatPumpOptimizer,
    space: np.ndarray,
    dhw: np.ndarray | None,
    avail: np.ndarray | None,
    descent: str | None = None,
) -> tuple[np.ndarray, np.ndarray | None, np.ndarray, np.ndarray, np.ndarray]:
    """The level each circuit ships at, the space draw the house receives, and
    the combined grid draw of each: at the shipped level, then as received.

    The two differ where a run's first steps or a pause's draw the learned
    approach (``runs.received``, true objective only). They differ too where a
    priced stop then keeps the compressor off for part of a step
    (``duty_legs.delivered_space``). With neither, the received draw is the
    shipped array itself, the same object. Space is
    scored as it stands, and what stands is a committed plan
    (:func:`_commit_runs`); hot water is its planner's, so a clamped install's
    ships as its projection, which a descent leaves out.
    """
    if dhw is not None and opt.config.clamp_planned_levels and not descent:
        dhw = project_planned_levels(
            dhw, opt.model.params.min_electrical_power, opt.model.params.max_electrical_power)
    received = space if descent else runs.received(space, 0.0 if dhw is None else dhw, opt._approach, dt=opt.config.dt_hours, p_max=opt.model.params.max_electrical_power)
    if avail is not None and dhw is not None:
        received = duty_legs.delivered_space(received, dhw, avail, _duty_floor(opt))
    combined = _plus_term(space, dhw)
    return space, dhw, received, combined, combined if received is space else _plus_term(received, dhw)


def _switch_cost_fn(
    opt: HeatPumpOptimizer,
) -> Callable[..., Any]:
    """The duty-switch term of shipped plans, beside the start term.

    One entry per row of a ``[B, n]`` batch, a float for one plan: the
    one-row case of the same reduction, so the two agree bit for bit.
    ``None`` when no direction is priced or there is no hot-water plan, and
    :func:`_plus_term` then adds no operand at all. The true
    objective weighs a pair at ``p_max`` times the running share, in starts:
    a boundary's start share is ``1 - r`` and its switch weight at most
    ``p * r``, so one stop is never priced twice. The relaxed descent weighs
    it at the combined draw, which is never more and has a slope above the
    floor, where the running share is flat; the unpriced descent has none.
    """
    stops, floor, rule = _priced_stops(opt), _duty_floor(opt), _leg_rule(opt)
    p_max, cost = opt.model.params.max_electrical_power, opt.config.start_price
    p_min = opt.model.params.min_electrical_power

    def switch_cost(space: np.ndarray, dhw: np.ndarray | None, descent: str | None = None) -> Any:
        if stops is None or dhw is None or not cost > 0 or descent == _UNPRICED:
            return None
        rows = np.atleast_2d(space)
        term = cost * duty_legs.switch_weights_batch(
            rows, dhw, stops, p_max, floor, rule,
            level=None if descent else p_max * runs.running_share(rows + dhw, p_min))
        return term if np.ndim(space) == 2 else float(term[0])

    return switch_cost


def _start_cost_fn(opt: HeatPumpOptimizer, running: bool) -> Callable[[np.ndarray, str | None], Any]:
    """The start term: ``start_price`` per start of the combined draw (``runs``).

    One entry per row of a ``[B, n]`` batch, a float for one plan. ``None``
    at zero cost and on a descent (:func:`_descent_pair`), and
    :func:`_plus_term` then adds no operand.
    """
    cost, p_min = opt.config.start_price, opt.model.params.min_electrical_power

    def start_cost(power: np.ndarray, descent: str | None) -> Any:
        if descent or not cost > 0:
            return None
        count = runs.start_count_batch if np.ndim(power) == 2 else runs.start_count
        return cost * count(power, p_min, running)

    return start_cost


def _no_hot_water(h: _Horizon, pinned: bool = True) -> np.ndarray:
    """The steps hot water may not run at: the pump's mode makes none, an off window, or, where ``pinned``, a manual plan's hold,
    which a due disinfection cycle with no other stretch in time releases first."""
    shut: np.ndarray = np.full(h.n_steps, bool(h.dhw_blocked)) | (_padded(h.off_steps, h.n_steps) > 0.0)
    return shut | (_padded(h.dhw_pins, h.n_steps) < 0.5) if pinned else shut


def _cycle_pinned(planner: DhwPlanner, h: _Horizon) -> np.ndarray | None:
    """The steps a manual plan holds hot water off or heating on at, which a combi store's disinfection cycle keeps out of where it
    can: the first take no charge, the second are written the water the emitters need. ``None`` off combi and without such a plan."""
    if h.dhw_pins is None and h.space_pins is None or not planner.model.params.dhw_store.limited:
        return None
    pinned: np.ndarray = (_padded(h.dhw_pins, h.n_steps) < 0.5) | (_padded(h.space_pins, h.n_steps) >= 0.5)
    return pinned


def _cycle_releases(opt: HeatPumpOptimizer, pins: np.ndarray) -> list[int]:
    """The held-off steps of a manual plan a combi store's due disinfection cycle takes: those the requirement asks for more than the
    everyday limit at, which the planner does only where no stretch beside the pins is in time."""
    store, need = opt.model.params.dhw_store, opt._dhw_requirement
    if need is None or not store.limited:
        return []
    m = min(pins.size, need.size)
    return [int(i) for i in np.flatnonzero((pins[:m] < 0.5) & (np.asarray(need)[:m] > store.charge_max_temp + 1e-6))]


def _within_the_plant(h: _Horizon, space: np.ndarray, dhw: np.ndarray, p_max: float) -> tuple[np.ndarray, np.ndarray]:
    """What every combi plan ships through: no hot water where none may run, and no step over the pump's maximum or its cap."""
    dhw = np.where(_no_hot_water(h)[:dhw.size], 0.0, dhw)
    return _left_beside(h, space, dhw, p_max), dhw


def _dhw_build(
    planner: DhwPlanner, h: _Horizon, p_max: float, **extra: Any
) -> tuple[Any, np.ndarray]:
    """One hot-water build, with what every pass of a solve hands the planner.

    The external ceiling goes per step (``dhw_charges.run_levels``): a
    step it leaves no running level is off for hot water, through the same
    forced-off door as a quiet window's OFF steps (#1910), and the rest bound
    the block by their minimum. The mode's block rides every build (#1747): a
    replan without it plans hot water the mode cannot make, and masks the
    breach.
    """
    return planner._build_dhw_requirements(
        h,
        p_max=p_max,
        cycle_pinned=_cycle_pinned(planner, h),
        run_caps=h.power_caps_extra,
        blocked=h.dhw_blocked,
        off_steps=h.off_steps,
        **extra,
    )


def _avoid_priced_switches(
    opt: HeatPumpOptimizer,
    h: _Horizon,
    planner: DhwPlanner,
    solve_space: Callable[..., Any],
    objective: Callable[..., float],
    p_max: float,
    incumbent: tuple[np.ndarray, np.ndarray, str],
    wood_temps: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray, str]:
    """Try one hot-water plan placed where no priced switch follows it.

    Where the block sits is combinatorial, so it is taken by candidate and
    score, as ``_co_optimize`` takes its own: hot water is banned from the
    steps whose heating would make the switch, and the plan is adopted only
    if it ranks lower (``_hot_water_better``), keeps off every banned step a
    manual pin does not force on, and holds its own requirement wherever the
    incumbent holds its. A refused candidate leaves the incumbent's
    requirement and availability in place. Not on a combi store, whose
    hot-water plan is a feasibility repair and never a scored candidate.
    Built at ``wood_temps`` where given, else at the zero-power coil forecast.
    """
    space, dhw, _ = incumbent
    stops = _priced_stops(opt)
    if stops is None or not opt.config.start_price > 0 or opt.model.params.dhw_store.combi:
        return incumbent
    floor = _duty_floor(opt)
    shipped, tank, _ = _walk_inputs(opt, space, dhw, p_max)
    kept_avail, kept_requirement = opt._space_avail, opt._dhw_requirement
    if kept_requirement is None or not duty_legs.switch_weight(shipped, tank, stops, p_max, floor, _leg_rule(opt)) > 0:
        return incumbent
    try:
        ban = duty_legs.switch_ban(shipped, stops, floor, _leg_rule(opt))
        plan, requirement = _dhw_build(
            planner, h, p_max, placement_ban=ban,
            wood_temps=planner._dhw_coil_wood_forecast(h) if wood_temps is None else wood_temps,
        )
        forced_on = (
            np.zeros(ban.shape, dtype=bool) if h.dhw_pins is None
            else np.nan_to_num(_padded(h.dhw_pins, ban.size)) >= 0.5
        )

        def first_short(
            schedule: np.ndarray, floor_temps: np.ndarray, excused: set[int]
        ) -> tuple[Any, int | None]:
            """The planner's own tank walk and shortfall rule, past ``excused`` steps."""
            temps, _, step = planner._dhw_shortfall(
                temps_of.get(id(schedule)), schedule, h.initial_state.dhw_temperature,
                h.outdoor_temps, plan.draw_rates, h.dt, h.humidity, floor_temps, excused,
            )
            temps_of[id(schedule)] = temps
            return temps, step

        # The steps the incumbent is itself short on excuse the candidate there.
        temps_of: dict[int, Any] = {}
        unheld: set[int] = set()
        while (step := first_short(dhw, kept_requirement, unheld)[1]) is not None:
            unheld.add(step)
        if (
            not np.any(plan.schedule[ban & ~forced_on] > 0)
            and first_short(plan.schedule, requirement, unheld)[1] is None
        ):
            kept = float(objective(space, dhw, None, kept_avail)), space, dhw, kept_requirement
            candidate_space, candidate_status, score = solve_space(plan.schedule, space)
            if not _failed(candidate_status) and _hot_water_better(opt, h, plan.draw_rates, kept,
                                 (score, candidate_space, plan.schedule, requirement)):
                opt._dhw_requirement = requirement
                return candidate_space, plan.schedule, candidate_status
    except Exception as err:  # noqa: BLE001 - a candidate is optional: the incumbent stands
        _LOGGER.debug("Duty-switch candidate pass skipped: %s", err)
    opt._space_avail = kept_avail
    return incumbent


#: How many of :func:`_commit_runs`' candidates get their levels re-solved,
#: best first: a constant from the contributor's spike on one install. Every
#: candidate is scored as it stands in one batch; a re-solve moves levels
#: inside a candidate's runs and costs an L-BFGS-B run.
_RESOLVED_CANDIDATES = 2


def _projection(
    opt: HeatPumpOptimizer, space: np.ndarray, dhw: np.ndarray | None,
    hi: np.ndarray, cycled: np.ndarray,
) -> np.ndarray:
    """The per-step projection of a relaxed space plan: each level under the
    floor raised to it on its own, what a clamped install shipped before
    runs were committed. On an install that can duty-cycle, a step its cap
    cannot raise is switched off, or kept where cycling under the cap is the
    only way it delivers (``cycled``)."""
    p_min, p_max = opt.model.params.min_electrical_power, opt.model.params.max_electrical_power
    if opt.config.clamp_planned_levels:
        return _realize_draw(True, space, dhw, p_min, p_max)[0]
    raised = project_space_against(space, 0.0 if dhw is None else dhw, runs.floor_kw(p_min), p_max)
    return np.where(cycled, space, np.where(raised > hi, 0.0, raised))


def _run_plans(
    opt: HeatPumpOptimizer, h: _Horizon, space: np.ndarray, other: np.ndarray,
    lo: np.ndarray, hi: np.ndarray, cycled: np.ndarray,
) -> list[np.ndarray]:
    """:func:`_commit_runs`' candidates beside the projection.

    Each band's ``runs.commit`` mask of the combined draw, at the relaxed
    levels with a step the mask adds at the floor, and the relaxed plan
    itself where it already runs. ``other`` is the hot water beside the
    plan. A committed space step runs at the floor or above on its own;
    beside a hot-water charge, only where the relaxed plan asked for half
    the floor. A forced-on pin, an off window and a cap under the floor are
    held by every mask.
    """
    floor = runs.floor_kw(opt.model.params.min_electrical_power)
    heats = (hi >= floor) & ((other <= 0.0) | (space >= floor / 2.0))
    masks = runs.candidates(
        space + other, h.prices, floor, hi + other, opt.config.start_price,
        dt=h.dt, running=h.compressor_running, entry_kwh=0.0 if opt._approach is None else opt._approach.entry_kwh(floor, opt.model.params.max_electrical_power),
        forced=np.where((other > 0.0) | (lo > 0.0), 1.0, np.where(hi + other <= 0.0, 0.0, np.nan)),
    )
    idle = np.where(cycled, space, lo)
    plans = [np.where(m & heats, np.clip(space, np.maximum(lo, floor), hi), idle) for m in masks]
    if runs.realizable(np.where(cycled, 0.0, space), floor):
        plans.append(space)
    return plans


def _run_bounds(
    plan: np.ndarray, lo: np.ndarray, hi: np.ndarray, floor: float,
) -> list[tuple[float, float]]:
    """The bounds a candidate's levels are re-solved in: its runs as pins.

    Built by ``_apply_pins_to_bounds`` from the mask and never through the
    horizon's manual pins, whose safety release would report a committed
    step as a released pin. A step that is neither off nor at the floor
    (cycled under a cap, or beside a charge) is held as it stands, so the
    start count is constant inside the bounds.
    """
    on, off = plan >= floor - 1e-9, plan <= 0.0
    pinned = _apply_pins_to_bounds(
        list(zip(lo.tolist(), hi.tolist())), np.where(on, 1.0, np.where(off, 0.0, np.nan)), floor)
    return [b if on[i] or off[i] else (float(plan[i]), float(plan[i])) for i, b in enumerate(pinned)]


#: What one space solve is bounded and scored by: its bounds, its objective
#: and batch twin, and the availability vector the two carry.
_Scope = tuple[list[tuple[float, float]], Callable[..., float], Callable[..., np.ndarray], "np.ndarray | None"]


def _space_scope(
    opt: HeatPumpOptimizer, h: _Horizon, start: np.ndarray | None, dhw_plan: np.ndarray, p_max: float,
    objective: Callable[..., float], objective_batch: Callable[..., np.ndarray],
) -> tuple[np.ndarray, _Scope]:
    """Space heating's headroom beside ``dhw_plan`` for a solve started from
    ``start``, and the scope that solve is held to, pins applied. With no
    ``start``, those of a solve that prices no stop."""
    headroom, objective, objective_batch = _with_stop_availability(
        opt, start, dhw_plan, p_max, objective, objective_batch)
    if h.power_caps is not None:
        headroom = np.minimum(headroom, h.power_caps)
    if h.power_caps_extra is not None:
        # power_caps bounds space heating alone, so during a DHW block
        # space + DHW could still exceed an external *total* cap. The
        # fuse guard's whole promise is that total draw stays under
        # the limit, so subtract the block from the cap here too.
        headroom = np.minimum(headroom, np.maximum(0.0, h.power_caps_extra - dhw_plan))
    # Manual space pins apply here just as in the DHW-free path. Forcing
    # a step on raises its lower bound, but only as far as the headroom
    # the DHW block left it — a slot the user pinned for both channels
    # cannot demand more than the compressor has.
    bounds = _apply_pins_to_bounds(
        [(0.0, float(v)) for v in headroom], h.space_pins, opt._pin_on_power(p_max))
    return headroom, (bounds, objective, objective_batch, opt._space_avail)


def _stage_box(
    opt: HeatPumpOptimizer, bounds: list[tuple[float, float]], dhw: np.ndarray | None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """A scope's bounds as the candidate stage reads them, the hot water
    beside the plan, and the steps that stay as solved.

    On a clamped install the tank ships as its projection, and space may not
    pass what that leaves. Under a cap below the floor an install that can
    duty-cycle delivers only by cycling: such a step stays as solved, in
    every candidate.
    """
    p_min, p_max = opt.model.params.min_electrical_power, opt.model.params.max_electrical_power
    lo, hi = (np.array(b, dtype=float) for b in zip(*bounds))
    other = np.zeros_like(hi)
    if dhw is not None:
        other = project_planned_levels(dhw, p_min, p_max) if opt.config.clamp_planned_levels else dhw
        hi = np.minimum(hi, np.maximum(p_max - other, 0.0))
        lo = np.minimum(lo, hi)
    cycled = (not opt.config.clamp_planned_levels) & (other <= 0.0) & (hi < runs.floor_kw(p_min))
    return lo, hi, other, cycled


def _resolved_runs(
    opt: HeatPumpOptimizer, dhw: np.ndarray | None, maxiter: int,
    scoped: list[tuple[np.ndarray, _Scope]],
) -> tuple[float, np.ndarray, _Scope] | None:
    """The best of one L-BFGS-B run per plan, each inside its own runs
    (:func:`_run_bounds`) and scope, polished once: its score, the plan and
    the scope it was scored in; a run's memo serves its polish. A plan whose
    runs fix every level is scored already: ``None`` when no plan has another."""
    floor, args = runs.floor_kw(opt.model.params.min_electrical_power), () if dhw is None else (dhw,)
    found = []
    for plan, scope in scoped:
        lo, hi, _, _ = _stage_box(opt, scope[0], dhw)
        box, memo = _run_bounds(plan, lo, hi, floor), dict[bytes, Any]()
        if not any(b[0] < b[1] for b in box):
            continue
        run = _lbfgsb_run(scope[1], scope[2], plan, box, args, maxiter, memo)
        found.append((float(scope[1](np.asarray(run.x, dtype=float), *args)), run, box, scope, memo))
    if not found:
        return None
    _, run, box, scope, memo = min(found, key=lambda c: c[0])
    x = np.asarray(_lbfgsb_restart(run, scope[1], box, args, maxiter, scope[2], memo).x, dtype=float)
    return float(scope[1](x, *args)), x, scope


def _best_runs(
    opt: HeatPumpOptimizer, h: _Horizon, scope: _Scope, space: np.ndarray, dhw: np.ndarray | None,
    maxiter: int, rescope: Callable[[np.ndarray], _Scope] | None,
) -> tuple[float, np.ndarray, _Scope]:
    """The lowest-scoring committed form of one relaxed plan, or of a
    descent's ends, a row each: its score, the plan and the scope it was
    scored in.

    Every end's projection and :func:`_run_plans`' candidates are scored
    together on the true objective, start term included, and the best
    :data:`_RESOLVED_CANDIDATES` have their levels re-solved inside their
    own runs (:func:`_resolved_runs`). ``rescope`` gives each candidate the
    scope of a solve started from it, and holds it to that bound: a priced
    stop's lost running time belongs to the switches the candidate makes,
    which are not those of the relaxed solve's start.
    """
    args = () if dhw is None else (dhw,)
    lo, hi, other, cycled = _stage_box(opt, scope[0], dhw)
    plans = [x for end in np.atleast_2d(space) for x in (
        _projection(opt, end, dhw, hi, cycled), *_run_plans(opt, h, end, other, lo, hi, cycled))]
    plans = [x for i, x in enumerate(plans) if not any(np.array_equal(x, y) for y in plans[:i])]
    if rescope is None:
        scoped = [(x, scope) for x in plans]
        scores = np.asarray(scope[2](np.array(plans), *args), dtype=float)
    else:
        scopes = [rescope(x) for x in plans]
        scoped = [(np.clip(x, *_stage_box(opt, sc[0], dhw)[:2]), sc) for x, sc in zip(plans, scopes)]
        scores = np.array([float(sc[1](x, *args)) for x, sc in scoped])
    order = np.argsort(scores, kind="stable")
    resolved = _resolved_runs(opt, dhw, maxiter, [scoped[i] for i in order[:_RESOLVED_CANDIDATES]])
    return min([(float(scores[order[0]]), *scoped[order[0]]), *([resolved] if resolved else [])], key=lambda c: c[0])


def _commit_runs(
    opt: HeatPumpOptimizer,
    h: _Horizon,
    scope: _Scope,
    relaxed: list[np.ndarray],
    dhw: np.ndarray | None,
    maxiter: int,
    rescope: Callable[[np.ndarray], _Scope] | None = None,
) -> tuple[np.ndarray, _Scope]:
    """A solve's relaxed plans as runs the pump can run, and the scope the
    plan that ships was scored in (Bankaifan, pull request 3529).

    Identity on the first relaxed plan unengaged; an engaged solve always
    prices a start (:attr:`OptimizationConfig.start_price`). Each relaxed plan is committed
    on its own (:func:`_best_runs`) and the lowest score ships: a committed
    plan never scores above the first plan's projection, one more relaxed
    plan never raises the score, and a failure anywhere in this stage ships
    that projection.
    """
    if not _engaged(opt):
        return relaxed[0], scope
    _, hi, _, cycled = _stage_box(opt, scope[0], dhw)
    first = _projection(opt, np.atleast_2d(relaxed[0])[0], dhw, hi, cycled)
    try:
        return min((_best_runs(opt, h, scope, space, dhw, maxiter, rescope) for space in relaxed),
                   key=lambda c: c[0])[1:]
    except Exception as err:  # noqa: BLE001 - the stage is optional: the projection ships
        _LOGGER.debug("Committing runs failed, the projection ships: %s", err)
        return first, scope


def _served_space(
    opt: HeatPumpOptimizer, space: np.ndarray, scope: _Scope, dhw: np.ndarray, maxiter: int,
) -> tuple[np.ndarray, _Scope]:
    """A solved space plan whose every heating draw is served (``duty_legs.serve_solved``), and its scope."""
    def around(served: np.ndarray, bounds: list[tuple[float, float]]) -> np.ndarray:
        if _engaged(opt):
            solved = _resolved_runs(opt, dhw, maxiter, [(served, (bounds, *scope[1:]))])
            return served if solved is None else solved[1]
        run = _lbfgsb_run(scope[1], scope[2], served, bounds, (dhw,), maxiter, dict[bytes, Any]())
        return np.asarray(run.x, dtype=float)
    space, bounds = duty_legs.serve_solved(space, scope[0], dhw, _duty_floor(opt), _leg_rule(opt), around)
    return space, (bounds, *scope[1:])


def _padded_nonneg(values: Any, n_steps: int) -> np.ndarray:
    """A per-step series clipped at zero and fitted to the horizon: cut to
    ``n_steps``, or padded with zeros when the forecast is shorter."""
    head = np.clip(np.asarray(values, dtype=float), 0.0, None)[:n_steps]
    return np.pad(head, (0, n_steps - head.size))


def _padded_mask(mask: Any, n_steps: int) -> np.ndarray | None:
    """A per-step boolean mask fitted to the horizon, or ``None`` when empty.

    ``None`` when the input is ``None`` or marks no step at all, so a caller
    gating on it ("an off window in force") reads the absence of the window
    rather than an all-False array (#1910). Cut to ``n_steps`` like the
    series above; a short mask pads False — steps the caller never named
    are not in any window.
    """
    if mask is None:
        return None
    head = np.asarray(mask, dtype=bool)[:n_steps]
    head = np.pad(head, (0, n_steps - head.size))
    return head if bool(np.any(head)) else None


def _publish_quiet_actions(
    result: OptimizationResult,
    quiet_actions: np.ndarray | None,
    n_steps: int,
) -> None:
    """The resolved per-step quiet action onto ``predictive_info`` (#1910).

    One int per step (0 none, 1 silent, 2 off), published only when a
    window was in force — absent entirely otherwise, which keeps every
    other install's payload byte-identical.
    """
    if quiet_actions is None:
        return
    result.predictive_info["quiet_actions"] = [
        int(a) for a in np.asarray(quiet_actions)[:n_steps]
    ]


def _holiday_flags_for(
    step_datetimes: list[datetime], holiday_dates: frozenset[date]
) -> np.ndarray | None:
    if not holiday_dates:
        return None
    return np.array(
        [False] + [d.date() in holiday_dates for d in step_datetimes]
    )


def _baseline_power_list(baseline_power: np.ndarray | None) -> list[float]:
    if baseline_power is None:
        return []
    return [float(v) for v in np.asarray(baseline_power, dtype=float)]


def _weather_loss_factors(
    model: ThermalModel, wind_speeds: np.ndarray, precipitation: np.ndarray, n_steps: int
) -> np.ndarray:
    """Each step's heat loss over the same house's calm, dry loss: the weather's share alone.

    Dividing by the unscaled nameplate instead let the learned
    `house_heat_loss_scale` through, so a house that learned a scale above 1.1
    read as "weather turning" under a flat forecast, and every heating step
    said preheat_weather (live defect, tvofi 2026-10-30).
    """
    base_loss = max(model.params.heat_loss_coefficient, 0.001)
    calm_loss = max(model.effective_heat_loss_coefficient(base_loss), 1e-9)
    return np.array([
        model.effective_heat_loss_coefficient(base_loss, wind_speeds[i], precipitation[i])
        / calm_loss
        for i in range(n_steps)
    ])


def _baseline_target(comfort_targets: np.ndarray | None, i: int, default: Target) -> Target:
    """The thermostat's setpoint at step ``i``: the comfort schedule's, else ``default``."""
    target: Target = _baseline_targets(comfort_targets, i + 1, default)[i]
    return target


def _baseline_targets(
    comfort_targets: np.ndarray | None, n_steps: int, default: Target
) -> list[Any]:
    """The thermostat's setpoint for each of ``n_steps``, built at once: the
    comfort schedule's where it reaches, else ``default``. With zone groups a
    step's setpoint is one figure per group."""
    if isinstance(default, tuple):
        return list(zip(*(
            _baseline_targets(None if comfort_targets is None else comfort_targets[k], n_steps, own)
            for k, own in enumerate(default))))
    targets = np.full(n_steps, default, dtype=float)
    if comfort_targets is not None:
        held = np.asarray(comfort_targets, dtype=float)[:n_steps]
        targets[: len(held)] = held
    return targets.tolist()


def _floor_demand_at_target(
    model: ThermalModel,
    target: float,
    outdoor_temp: float,
    wind_speed: float,
    precipitation: float,
    solar_radiation: float,
) -> float:
    """Thermal kW the slab-fed zone needs to sit at ``target``, zones equal.

    Single-zone that is the room; two-zone the lower floor, whose inter-zone
    exchange is zero with both floors at ``target``.
    """
    u, a, b = demand_terms(model, zone_table(model.params), wind_speed, precipitation, solar_radiation)[-1]
    return u * (target - outdoor_temp) - a - b


def _float_list(values: Any, keep: bool = True) -> list[float]:
    """``values`` as plain floats, pickle-safe for the process route; ``[]`` when absent or not ``keep``."""
    return [float(v) for v in values] if values is not None and keep else []


def _settlement_schedule(
    opt: "HeatPumpOptimizer",
    h: "_Horizon",
    trajectories: tuple[Any, ...],
    buffer_temps: np.ndarray | None,
    baseline_power: np.ndarray | None,
    zone_walk: tuple[np.ndarray, np.ndarray] | None = None,
) -> list[CurrentAction]:
    """Per step, the savings settlement's readings: the thermostat's
    ``baseline_kw``, the store's heat change ``stored_kw_th``, the comfort
    shortfall ``comfort_kw`` (kW_e) and the ``steady_cop``.

    The month row settles the house's stored heat (owner ruling,
    2026-11-04): heat the plan drew from the house is heat it did not
    buy, and a thermostat held at the target draws none. Each step books
    its own change of ``_stored_thermal_energy``, so the steps telescope
    to the store's change over the row. Uncapped, unlike the horizon's
    settlement: each plan's caps follow its own mean outdoor, and a cap
    that moves between plans breaks the telescope (a slab charged above
    one plan's cap and drawn under the next one's books only the draw).
    Passive heat telescopes out the same way. The wood tank, whose
    trajectory the result does not carry per boundary, stays at its start
    temperature here and books nothing.

    Thermal, converted by the row at one COP (``ledger.savings_months``):
    at each step's own COP a store charged in a warm hour and drawn in a
    cold one would book the COP-timing saving back as a draw.

    The comfort shortfall is the steady thermostat at the step's comfort
    target less at the room the plan delivered (the slab-fed zone, at
    the step's midpoint), through ``shortfall_kw``: what the
    plan saved by delivering less comfort than the schedule. Published
    beside the saving, never netted out of it. With zone groups it is the
    sum of theirs, each at its own target; ``zone_walk`` is their air and
    slab over the horizon, ``[K, n + 1]``.

    The comfort shortfall converts at the step's steady COP, the one the
    thermostat's steady demand is bought at.
    """
    room_temps, slab_temps, upper_temps, lower_temps = trajectories
    model = opt.model
    p = model.params
    hums = (
        [None] * h.n_steps if h.humidity is None
        else np.asarray(h.humidity, dtype=float).tolist()
    )
    targets = _baseline_targets(h.comfort_targets, h.n_steps, opt.target)
    room_heat_series = getattr(h, "room_heat_kw", None)

    def _l(x: Any) -> list[Any]:
        return list(np.asarray(x, dtype=float).tolist())

    tracks: dict[str, list[Any]] = {"room_temperature": _l(room_temps), "slab_temperature": _l(slab_temps)}
    if p.two_zone_enabled:
        tracks |= {"upper_floor_temperature": _l(upper_temps), "lower_floor_temperature": _l(lower_temps)}
    if buffer_temps is not None and len(buffer_temps) > h.n_steps:
        tracks["buffer_tank_temperature"] = _l(buffer_temps)
    air = [[value] for value in tracks["lower_floor_temperature" if p.two_zone_enabled else "room_temperature"]]
    if zone_walk is not None:
        air, slab = (_l(track.T) for track in zone_walk)
        tracks |= {"zone_temperatures": [tuple(row) for row in air], "zone_slab_temperatures": [tuple(row) for row in slab]}
    outs = _l(h.outdoor_temps)
    winds = _l(h.wind_speeds)
    precs = _l(h.precipitation)
    suns = _l(h.solar_radiation)
    baseline = _baseline_power_list(baseline_power)
    schedule: list[CurrentAction] = []
    compute_cop = model.compute_cop
    dt = h.dt
    n_base = len(baseline)

    def stored_at(j: int) -> float:
        return opt._stored_thermal_energy(replace(h.initial_state, **{name: track[j] for name, track in tracks.items()}))

    before = stored_at(0)
    for i in range(h.n_steps):
        out = outs[i]
        cop = max(compute_cop(out, humidity=hums[i]), 1e-3)
        after = stored_at(i + 1)
        short = shortfall_kw(
            model, targets[i], (air[i], air[i + 1]), (out, winds[i], precs[i], suns[i]),
            None if room_heat_series is None else _l(room_heat_series[i]))
        step: CurrentAction = {
            "stored_kw_th": (after - before) / dt,
            "comfort_kw": short / cop,
            "steady_cop": cop,
        }
        if i < n_base:
            step["baseline_kw"] = baseline[i]
        schedule.append(step)
        before = after
    return schedule


def _settlement_at(result: "OptimizationResult", i: int) -> CurrentAction:
    """Step ``i``'s savings settlement readings, for the current action.

    A result built without the schedule (by hand, or restored from before it
    existed) still carries its thermostat baseline.
    """
    if i < len(result.settlement_schedule):
        return result.settlement_schedule[i]
    if i < len(result.baseline_power_schedule):
        return {"baseline_kw": float(result.baseline_power_schedule[i])}
    return {}


#: The wood side of a reference that has none: colder than any zone it could feed.
_NO_WOOD_TANK_C = 0.0


def _sharing_wood_side(reference: ThermalState, plan: ThermalState) -> ThermalState:
    """The reference with the plan's wood side: heat wood left, or brought, is no store to settle."""
    return replace(reference, wood_tank_temperature=plan.wood_tank_temperature)


def _wood_covered_share(model: ThermalModel, state: ThermalState, reference_kwh: float, target: float) -> float:
    """The share of the reference's kWh the plan's measured wood tank could cover.

    The reference has no wood and the plan's house does, so its starts anchor on
    what that house buys. Starts only: it decides nothing the reference reports.
    """
    p = model.params
    if not p.two_tank_modelled or state.wood_tank_temperature is None or reference_kwh <= 0.0:
        return 0.0
    usable_kwh_th = p.wood_tank_thermal_mass * max(0.0, state.wood_tank_temperature - target)
    return min(1.0, usable_kwh_th / p.cop_nominal_floored / reference_kwh)


def _first_step_weather(weather: WeatherSeries) -> tuple[float, float, float, float]:
    """Outdoor °C, wind, rain and sun of the horizon's first step."""
    assert weather.wind_speeds is not None and weather.precipitation is not None
    assert weather.solar_radiation is not None
    return (float(weather.outdoor_temps[0]), float(weather.wind_speeds[0]),
            float(weather.precipitation[0]), float(weather.solar_radiation[0]))


def _level_held_state(
    model: ThermalModel, state: ThermalState, weather: WeatherSeries, target: Target
) -> ThermalState:
    """``state`` as a thermostat holding ``target`` all along would have it (#2255).

    The zones at ``target`` (``held_zones``), each group at its own, so the first step draws the
    steady holding power. Behind a valve its tank sits at the temperature
    that delivers the need, whatever the plan left in the measured one.
    Where the reference cannot deliver that steady heat at ``target`` --
    either bound its own step clips at (``_held_unreachable``) -- a
    thermostat running all along has sagged to where it can: the zones sit
    at the highest temperature the step can hold, an equilibrium, so the
    booked steps draw no stored heat (R10-SAV-VALUATION-RESIDUE). The sag caps
    each group at its own target: shifted alike, a cold group would leave the
    others heat to draw at the low end, where the search needs none drawn.
    Every other field stays as measured.
    """
    if not len(weather.outdoor_temps):
        return state
    outdoor, wind, rain, _ = weather0 = _first_step_weather(weather)
    humidity = None if weather.humidity is None else float(weather.humidity[0])
    p = model.params
    valved = mixing_valve.is_throttling(p.mixing_valve_mode)

    def need(h: ThermalState) -> float:
        # The zones' own temperatures as their targets: no pull-back, the steady need.
        return _emitter_need(model, h, own_temperatures(p, h), *weather0, 0.25, p.slab_heat_transfer_floored)

    def held_at(temp: float) -> ThermalState:
        h = held_zones(model, state, weather0, tuple(
            min(own, temp) for own in target) if isinstance(target, tuple) else temp)
        if valved and (h_need := need(h)) > 0.0:
            h.buffer_tank_temperature = valve_hold_temperature(
                model, h, h_need, outdoor, wind, rain)
        return h

    def unreachable(h: ThermalState) -> bool:
        return _held_unreachable(model, h, need(h), weather0, humidity)

    coldest, warmest = (min(target), max(target)) if isinstance(target, tuple) else (target, target)
    held = held_at(warmest)
    if unreachable(held):
        held = _held_at_valve_top(model, held, need(held), weather0, humidity) or _held_bisected(
            held_at, unreachable, min(outdoor, coldest), warmest)
    if p.two_tank_modelled:
        # The reference has no wood: below every zone the valve takes nothing
        # from this side (``wood_share`` 0), so the step is the plain valve's.
        held.wood_tank_temperature = _NO_WOOD_TANK_C
    return held


def _thermostat_held_state(
    model: ThermalModel, state: ThermalState, weather: WeatherSeries, target: Target, dt: float = 0.25,
) -> ThermalState:
    """``_level_held_state``, its floors where the plant holds them (ADR-R12-052).

    One pump cannot hold both floors at ``target``: started level they drift
    apart, and the saving booked the drift. A two-zone house that needs heat
    starts where its own step, ``dt`` hours long, would leave it, and so does
    one of zone groups, a group no emitter heats among them."""
    held = _level_held_state(model, state, weather, target)
    if not (model.params.several_zones and len(weather.outdoor_temps)):
        return held
    weather0, k_slab = _first_step_weather(weather), model.params.slab_heat_transfer_floored
    humidity = None if weather.humidity is None else float(weather.humidity[0])
    if _emitter_need(
            model, held_zones(model, held, weather0, target), target, *weather0, dt, k_slab) <= 0.0:
        return held
    rated_kw = model.params.max_electrical_power * _reference_cop(model, held, weather0[0], humidity)
    return settled_floors(model, held, weather0, rated_kw, lambda h, made: (
        _thermostat_demand(model, h, target, *weather0, dt, k_slab) >= made
        and not _pump_unreachable(model, h, made, weather0[0], humidity)))


def _held_reference(
    model: ThermalModel, state: ThermalState, weather: WeatherSeries,
    comfort_targets: np.ndarray | None, default_target: Target, dt: float,
) -> ThermalState:
    """``state`` as a thermostat holding the solve's own schedule would have it, wood side as measured.

    The one reference both the settlement's start gap and a held-start solve
    (``SolveInputs.held_start``, #2257) use, so that solve's gap is zero.
    """
    return _sharing_wood_side(_thermostat_held_state(
        model, state, weather, _baseline_target(comfort_targets, 0, default_target), dt,
    ), state)


def _held_bisected(
    held_at: Callable[[float], ThermalState], unreachable: Callable[[ThermalState], bool],
    lo: float, hi: float,
) -> ThermalState:
    """The zones held at the highest temperature in ``[lo, hi]`` the step can
    hold: unreachable needs heat, so the outdoor ``lo`` is below the warmest target ``hi``."""
    for _ in range(HELD_BISECTIONS):
        mid = 0.5 * (lo + hi)
        lo, hi = (lo, mid) if unreachable(held_at(mid)) else (mid, hi)
    return held_at(lo)


def _held_at_valve_top(
    model: ThermalModel, held: ThermalState, need_kw: float,
    weather0: tuple[float, float, float, float], humidity: float | None,
) -> ThermalState | None:
    """A house of several zones behind a valve whose curve cannot deliver ``need_kw``,
    the held zones' steady need at the target:
    the plant's own ceiling (``valve_top_equilibrium``), floors apart, its
    tank ``held``'s, already at the curve's top -- or ``None`` where the pump cannot
    make it, or on any other house, which the level-zone bisection holds
    (Carry 9: the floors held level sat below this ceiling, and the
    reference's day warmed to it). A group the curve would heat past its own
    target is not held there: its thermostat shuts it."""
    p = model.params
    outdoor, wind, rain, solar = weather0
    if not (p.several_zones and mixing_valve.is_throttling(p.mixing_valve_mode)
            and need_kw > valve_top_draw(model, held, outdoor, wind, rain)):
        return None
    top = valve_top_equilibrium(model, held, outdoor, wind, rain, solar)
    if top is None or p.nzone_active and any(
            t > own for t, own in zip(zone_state(p, top)[0], zone_state(p, held)[0])):
        return None
    made = valve_charge_demand(
        model, top, valve_top_draw(model, top, outdoor, wind, rain), outdoor, wind, rain, math.inf)
    return None if _pump_unreachable(model, top, made, outdoor, humidity) else top


def _pump_unreachable(
    model: ThermalModel, held: ThermalState, made_kw: float, outdoor: float,
    humidity: float | None,
) -> bool:
    """Whether making ``made_kw`` of heat at the step's own COP
    (``_reference_cop``, defrost and part-load included) needs a draw past
    ``max_electrical_power``, where the step clips."""
    cop = _reference_cop(model, held, outdoor, humidity)
    p = model.params
    return bool(power_for_heat_kw(p, cop, made_kw) > p.max_electrical_power)


def _held_unreachable(
    model: ThermalModel, held: ThermalState, need_kw: float,
    weather0: tuple[float, float, float, float], humidity: float | None,
) -> bool:
    """Whether the reference's own step cannot deliver ``need_kw``, the held
    zones' steady emitter need, from ``held``: every bound on the heat it
    delivers (R10-SAV-VALUATION-RESIDUE).

    Behind a valve, the curve's top draw (``valve_top_draw``): a hotter tank
    reaches no emitter. On every install, the pump: the steady heat the
    step makes (``_thermostat_demand``, the tank's standing loss on top)
    needs a draw past ``max_electrical_power`` at the step's own COP
    (``_reference_cop``, defrost and part-load included), where the step
    clips. Nothing else bounds it: the wood side is off in the reference and
    ``buffer_max_temp`` caps the curve's top.
    """
    p = model.params
    outdoor, wind, rain, _ = weather0
    if mixing_valve.is_throttling(p.mixing_valve_mode) and need_kw > valve_top_draw(
            model, held, outdoor, wind, rain):
        return True
    made = _thermostat_demand(
        model, held, own_temperatures(p, held), *weather0, 0.25, p.slab_heat_transfer_floored)
    return _pump_unreachable(model, held, made, outdoor, humidity)


def _thermostat_demand_single(
    model: ThermalModel,
    state: ThermalState,
    target: float,
    outdoor_temp: float,
    wind_speed: float,
    precipitation: float,
    solar_radiation: float,
    dt: float,
    k_slab: float,
) -> float:
    """Thermal power a thermostat needs this step in the single-zone model.

    ``k_slab`` is ``slab_heat_transfer_floored``, read once per horizon.
    """
    p = model.params

    q_demand = _floor_demand_at_target(
        model, target, outdoor_temp, wind_speed, precipitation, solar_radiation
    )
    # Slab temperature that delivers exactly that, plus a pull-back term
    # if the room has drifted away from the setpoint.
    slab_target = (
        target
        + max(0.0, q_demand) / k_slab
        + 2.0 * (target - state.room_temperature)
    )

    q_slab_to_room = k_slab * (state.slab_temperature - state.room_temperature)
    return q_slab_to_room + p.slab_thermal_mass * (
        slab_target - state.slab_temperature
    ) / dt


def _reference_cop(
    model: ThermalModel, state: ThermalState, outdoor_temp: float,
    humidity: float | None,
) -> float:
    """The COP the reference's step prices its draw at, as the step does:
    behind a valve the tank is the flow temperature."""
    valved = mixing_valve.is_throttling(model.params.mixing_valve_mode)
    return model.marginal_cop(outdoor_temp, "buffer", state.buffer_tank_temperature if valved else None, humidity)


def _emitter_need(
    model: ThermalModel,
    state: ThermalState,
    target: Target,
    outdoor_temp: float,
    wind_speed: float,
    precipitation: float,
    solar_radiation: float,
    dt: float,
    k_slab: float,
) -> float:
    """Thermal power the emitters need this step to hold ``target``, the tank aside.

    One zone without groups keeps its own form: it does not clamp at zero, and
    its caller does.
    """
    weather = (outdoor_temp, wind_speed, precipitation, solar_radiation)
    if isinstance(target, tuple) or model.params.several_zones:
        return thermostat_demand_kw(model, state, target, weather, dt)
    return _thermostat_demand_single(model, state, target, *weather, dt, k_slab)


def _thermostat_demand(
    model: ThermalModel,
    state: ThermalState,
    target: Target,
    outdoor_temp: float,
    wind_speed: float,
    precipitation: float,
    solar_radiation: float,
    dt: float,
    k_slab: float,
) -> float:
    """Thermal power the reference thermostat's pump makes this step.

    The zoning's demand is what the emitters need. Behind a valve the pump
    charges the tank, never the emitters, so the need goes through the tank
    law the step's own draw inverts (``valve_charge_demand``). Unvalved, the
    reference of several zones also replaces what the buffer tank leaks so it does
    not sag over the day.
    """
    p = model.params
    need = _emitter_need(
        model, state, target, outdoor_temp, wind_speed, precipitation,
        solar_radiation, dt, k_slab,
    )
    if mixing_valve.is_throttling(p.mixing_valve_mode):
        return valve_charge_demand(
            model, state, need, outdoor_temp, wind_speed, precipitation, dt
        )
    if p.several_zones:
        need += max(0.0, buffer_loss_kw(p, state.buffer_tank_temperature))
    return need


# The comfort penalty on breaching the user's minimum temperature is quadratic,
# which means its gradient vanishes as the violation approaches zero: a 0.05 C
# breach costs almost nothing while the electricity it saves is worth real
# money, so the solver settles just under the bound. Adding a small linear term
# gives the penalty a non-zero slope at the boundary, which is the standard
# exact penalty construction and pins the trajectory to the floor instead of
# just below it. Tuned to the smallest value that removes the residual
# violations across the validation scenarios; larger values buy nothing and
# start holding a wasteful margin above the floor.
_COMFORT_FLOOR_L1 = 2.0

#: What a kelvin over a room's maximum weighs, squared and as such (``comfort_terms``). A combi store with a circuit piped straight to
#: it weighs it as before a zone's maximum was priced in full (#4450): that circuit's room is as warm as the store its hot water needs.
_WARM, _WARM_PIPED_THROUGH = (10.0, 1.0), (5.0, 0.0)

#: The rounding of the bounds' corners in the run that moves a start, K.
_CONTINUATION_WIDTH_K = 0.1
#: How many moved starts descend on the true objective, the lowest first.
_CONTINUATION_KEPT = 2

# Strength of the pull towards the comfort *target*, as distinct from the
# penalty for breaching the user's *bounds*. Halved in v3.9.0 after measuring
# what the old strength cost: on the winter scenario the plan spent 28.55 SEK
# instead of 23.28 -- 18 % of the bill -- buying an average 0.32 K of warmth
# above what the band required, while never coming near the floor. Below half
# the saving plateaus (23.28 at every lower value tested), so this is the point
# where the money stops improving and a real preference for the setpoint is
# still expressed. Several zones average it by their cost weights.
_COMFORT_PULL = 0.025

# The low-energy bang-bang seed (R1-D0-01): the historical candidates all
# anchored to the same TOTAL energy (the baseline's), and on
# arbitrage-structured prices all three refined into one basin -- measured
# by the audit at a 0.52-0.55 energy-fraction cluster, leaving strictly
# cheaper comfort-feasible plans unfound (1.1-1.6 % net on adversarial
# shapes, with a different step-0 action so MPC re-planning does not mask
# it). This seed buys only the cheapest ~35 % of that energy: a genuinely
# different basin the solver can climb out of cheaply when comfort wants
# more, but which wins outright when pre-heating less is the better plan.
_LOW_ENERGY_START_FRACTION = 0.35

# The deep low-energy bang-bang seed (round 7 D0-01, #1447). The seed above
# brackets the two-store shape; on the default two-zone winter cell it does
# not bracket the OPTIMUM, which sits below both anchors: measured, the
# objective's best point is at 0.20x the baseline energy (77.543533 against
# production's 77.884228, 0.4374 % of the shipped objective, 1.060 SEK/day),
# and the 0.35x seed is not merely unhelpful there -- refined it lands at
# 79.12, a worse basin than the shipped plan, and the smooth/baseline/1.0x
# seeds all refine into the ~77.88 basin. Pre-heating less and buying the
# shortfall later is cheaper because the day's price curve is steeper than
# the stores' round-trip loss. Under-heating is a priced decision, not a
# comfort one: the anchor is climbed out of at no comfort cost (0.0
# degree-steps of floor violation on both arms of the harness), and at flat
# prices the same seed stops beating production (gap 0.0000 %), which is the
# null control separating a price gap from a comfort or cycling artefact.
# The 0.20 fraction is the ladder's measured winner, not a fitted value: the
# 0.10 anchor does not beat it on the cell the harness drives.
#
# TWO-ZONE ONLY, and the reach is the point. The anchor is appended in
# `_optimize_space_only` only under `two_zone_enabled`, because the
# single-zone plan is the state the solve certificate's recorded claims are
# calibrated on and this seed moves it to a different local optimum on some
# runners and not others: measured, the certificate's own grid reads
# `one|shoulder|winter_cold`'s ladder gap at 0.73 % here and closed on CI's
# runner, which is a claim that can be neither kept nor withdrawn. Restricting
# the reach leaves every single-zone solve byte-identical, so those claims keep
# their calibration, and the finding's own fix scope asks for the two-zone
# path. The two-zone cell carries the same portability limit and states it
# where it is measured -- see `_CERT_BARS` in tests/optimality.py.
_DEEP_LOW_ENERGY_START_FRACTION = 0.20

# Resolved by name, not imported: threadpoolctl publishes no py.typed and no
# stub distribution exists, so a static import is an `import-untyped` error
# with no annotation that reaches it -- while the try/except below already
# says this dependency is optional and looked up at runtime.
#
# ONE controller, built here, after numpy and scipy have loaded their BLAS.
# ``threadpool_limits(limits=1)`` builds a fresh ``ThreadpoolController`` on
# every call: a rescan of every shared library the process has loaded, CPU
# paid on each of a solve's minimize calls, and fresh ``ctypes.CDLL`` handles
# whose runtime-built symbol names (``f"{prefix}openblas_...{suffix}"``) are
# interned on lookup and freed with the handle. That churn -- and, off Linux
# on Python 3.14, the first call's ``ctypes.util`` import -- fills the
# interpreter-wide interned-string table until it is rebuilt in one ~1.8 MiB
# step, which the stress memory probe charged to whichever scenario's solve
# crossed it (R10-HOTFIX-STRESS-MEM-PEAK). Built once, the scan and the
# handles are paid at import, and ``limit`` per call only sets and restores
# the thread counts through the handles it already holds.
try:  # pragma: no cover - present via the manifest requirement
    _blas_threads: Any = importlib.import_module(
        "threadpoolctl"
    ).ThreadpoolController()
except (ImportError, AttributeError):  # bare test imports without the requirement
    _blas_threads = None


def _one_blas_thread() -> Any:
    """BLAS held to one thread, and given back; nested, the outermost gives it back."""
    return contextlib.nullcontext() if _blas_threads is None else _blas_threads.limit(limits=1)


def _scoped_minimize(*args: Any, **kwargs: Any) -> Any:
    """``minimize`` with BLAS threads pinned to one for the call's duration.

    The arrays here are 96 steps, far below any threshold where BLAS
    parallelism repays its synchronisation, and the unscoped pool sized to
    the machine's core count spent ~21% of solve CPU spinning (issue #88) --
    CPU a Raspberry-Pi-class host running all of Home Assistant does not
    have. Scoped to the call and never process-wide, because other
    components share this interpreter; a bare environment-variable set would
    be both process-wide and too late (numpy is long since imported). The
    pin reaches the libraries ``_blas_threads`` saw at import -- numpy's and
    scipy's own, which are the ones this call runs on.
    Identical results by construction: no operation at these sizes is
    threaded, which is precisely why the threads were pure overhead.
    """
    with _one_blas_thread():
        return minimize(*args, **kwargs)


def _fused_value_and_gradient(
    batch_objective: Callable[..., Any],
    bounds: list[tuple[float, float]],
    fd_eps: float,
) -> Callable[..., tuple[float, np.ndarray]]:
    """An L-BFGS-B ``fun`` for ``jac=True``: ``f(x)`` and its gradient, one batch.

    L-BFGS-B asks for the value and the gradient at every point it visits.
    Taking the value from the scalar objective cost ~19-26x a batched row,
    9-19 % of the solve (R9 D9-s1-02); here it is one extra row, ``x``
    itself, at the head of the gradient's batch. The batched rows are
    bitwise the scalar objective (the batched simulation's contract, #97),
    so the value, the gradient and the iterate path are the ones the scalar
    value produced.
    """
    def value_and_gradient(x: np.ndarray, *a: Any) -> tuple[float, np.ndarray]:
        _gil_yield()
        values: list[float] = []

        def centred(rows: np.ndarray, *b: Any) -> Any:
            out = batch_objective(rows, *b)
            values.append(float(out[0]))
            return out

        grad = _batch_fd_gradient(centred, a, x, None, fd_eps, bounds)
        return values[-1], grad

    return value_and_gradient


#: L-BFGS-B's finite-difference step: the ``eps`` option scipy's own
#: estimate uses, and the step the fused batch gradient must replicate to
#: keep the iterate path (#97). Read by ``_lbfgsb_run`` alone, for both, so
#: the two cannot disagree (R10-SOLVER review O2).
_LBFGSB_FD_EPS = 1e-4


def _lbfgsb_run(
    objective: Callable[..., float],
    batch_objective: Callable[..., Any] | None,
    x0: np.ndarray,
    bounds: list[tuple[float, float]],
    args: tuple[Any, ...],
    maxiter: int,
    memo: dict[bytes, Any] | None = None,
) -> Any:
    """One L-BFGS-B run from ``x0``, on the fused batch wherever it can serve.

    The one place a solve's runs are spelled -- the multi-start's starts and
    polishes, and the two runs that move a start (the relaxed duty-cycle
    candidate and the two-zone continuation) -- so every one takes its value
    and gradient from the same batch, with the same stop and the same
    finite-difference step. ``memo`` (``_memoized_value_and_gradient``) is one
    ``_multi_start_minimize`` call's, or one re-solve's shared with its polish;
    ``None`` for a run that moves a start, whose objective is not the call's.

    The batched jac (#97, widened by D9-01) serves non-uniform bounds
    (``_bounds_supported_by_batch``): ``_batch_fd_gradient`` replicates
    scipy's own 2-point ``approx_derivative`` (abs_step=eps, the settings
    L-BFGS-B passes) per variable, the one-sided bounds rule and the
    zero-step fallback included, so the iterate path does not move (pinned
    per variable by tests/features.py::_grad_parity). A fixed variable
    (lb == ub) gets an exact 0.0 rather than scipy's 0/0 NaN, the only entry
    that ever differs and one whose value the bounds already decide.

    scipy calls the gradient at every trial point, so a supplied jac removes
    96/97 of ALL evaluations, not just of the gradient's own, and the value
    rides in the same batch (R9 D9-s1-02), so the run makes no scalar
    evaluation. The two start-moving runs took the value from the scalar
    objective twice per gradient -- once as ``fun``, once as the
    difference's base -- until R10 D9-s1-01; bitwise the batched row, so
    fusing them moved no iterate.
    """
    fun: Callable[..., Any] = objective
    jac: bool | None = None
    if batch_objective is not None and _bounds_supported_by_batch(bounds):
        fun = _memoized_value_and_gradient(
            batch_objective, bounds, _LBFGSB_FD_EPS, memo,
        )
        jac = True
    return _run_once(  # ``memo`` marks a run whose objective is fixed: not one moving a start
        _scoped_minimize, batch_objective if jac and memo is not None else None, fun, x0, args=args, jac=jac, method="L-BFGS-B", bounds=bounds,
        options={"maxiter": maxiter, "ftol": 1e-6, "eps": _LBFGSB_FD_EPS},
    )


#: The evaluation memo's LRU bound: most-recent ``x`` points remembered
#: per ``_multi_start_minimize`` call. Measured, not guessed: the heaviest
#: stress scenario's repeat reuse distance p99 is 111 evaluations (27 % of
#: its batch evaluations are repeats) and its whole solve holds 585
#: distinct points, so the bound prices the memo at under 1 MiB of
#: retained keys and values where the row-matrix key it replaces retained
#: 27-41 MiB against 3.5 MiB recorded traced peaks.
_EVAL_MEMO_MAX_ENTRIES = 512


def _memoized_value_and_gradient(
    batch_objective: Callable[..., Any],
    bounds: list[tuple[float, float]],
    fd_eps: float,
    memo: dict[bytes, Any] | None,
) -> Callable[..., Any]:
    """The fused L-BFGS-B ``fun``, its answers remembered in ``memo`` if given.

    Serves one ``_multi_start_minimize`` call or ``_resolved_runs`` re-solve
    and its polish, where the batched objective, the bounds and ``fd_eps``
    are fixed and the objective is pure in ``x``:
    candidates that share a basin walk L-BFGS-B to points an earlier
    start or polish already evaluated bit-for-bit -- measured on the #1935
    replay's solver, ~4 % of a solve's fused evaluations are exact repeats
    sitting across ``_scoped_minimize`` invocations, where scipy's own
    per-run cache cannot see them. The key is ``x`` itself (the scoring
    memo in ``_multi_start_minimize`` keys the same way, #288): the row
    matrix is a pure function of ``x`` under the call's fixed bounds and
    ``fd_eps``, so a hit is the ``(value, gradient)`` the earlier
    evaluation computed, to the bit. Every consumer of the two reads them
    (L-BFGS-B's Fortran core copies both into its own work arrays); none
    writes them, which is the contract that lets the cached pair be
    handed back without a copy. The memo dies with the call: no answer
    crosses a solve, and the half-priced continuation evaluations run
    before this wrapper exists, so they can never be served to the
    full-priced loop.

    Bounded to ``_EVAL_MEMO_MAX_ENTRIES`` most-recent points, because the
    key it retains is the whole of the per-solve memory the memo costs
    (the row-matrix key this replaces held ~37-75 KiB per entry and blew
    the stress gate's recorded per-scenario traced peaks 3.5 -> 27-41 MiB;
    an ``x`` key is ~0.8 KiB, and the four blown scenarios' peaks return
    to their recorded values under the bound). The bound is sized to the
    measured reuse structure, not to the budget alone: repeats come from
    a start or polish re-walking the previous walk's points, so the reuse
    distance is one walk -- measured p99 = 111 evaluations on
    heavy_old/shoulder, where 27 % of a solve's batch evaluations are
    repeats -- and costs only the repeats whose original sits further
    back than that: 2 of the #1935 replay's channel-arm 11,311. Evicted
    is the least recently used entry.
    """
    plain = _fused_value_and_gradient(batch_objective, bounds, fd_eps)
    if memo is None:
        return plain

    def fun(x: np.ndarray, *a: Any) -> Any:
        key = np.asarray(x, dtype=float).tobytes()
        hit = memo.get(key)
        if hit is not None:
            memo[key] = memo.pop(key)
            return hit
        out = plain(x, *a)
        memo[key] = out
        if len(memo) > _EVAL_MEMO_MAX_ENTRIES:
            memo.pop(next(iter(memo)))
        return out

    return fun


def _bounds_supported_by_batch(bounds: list[tuple[float, float]]) -> bool:
    """Whether the batched jac may serve a solve with these bounds.

    The batched finite-difference gradient (``_batch_fd_gradient``) is a
    vectorized replica of scipy's own 2-point ``approx_derivative``. Where it
    serves a solve, it is bitwise-identical to scipy's estimate on every jac
    evaluation -- verified directly at uniform, per-step-capped and
    DHW-pinned-headroom bounds, and end-to-end by the schedule race in
    ``tests/optimality.py``. Serving those shapes is the point of D9-01: any
    DHW block pins the space bounds unevenly, so the old uniform-bounds-only
    gate left the fast path unreachable for real users (38 of 39 DHW-enabled
    golden scenarios; the default two-zone DHW solve was 941,472
    simulate_step calls, x40 the batched cost).

    A zero-range entry (``lo == hi``) is served too: a fuse guard, a one-slot
    manual plan and the fuse advisor's shadow solve all pin steps, and one such
    bound used to put the whole solve on scalar differences, 31.5x the cost
    (D9-01). At a fixed variable the divided difference is 0/0, and a NaN in a
    supplied jac kills L-BFGS-B in its first line search, so
    ``_batch_fd_gradient`` returns that variable's true derivative, 0.0.

    ``lo > hi`` and non-finite bounds are still refused: L-BFGS-B could not
    solve those on any path. This function stays the single, documented gate,
    so any bound class that ever proves impossible to serve has exactly one
    place to be carved out and explained.
    """
    if not bounds:
        return False
    for lo, hi in bounds:
        if not (np.isfinite(lo) and np.isfinite(hi)):
            return False
        if lo > hi:
            return False
    return True


#: Adopt the restart only when it beats the prior by a real relative drop.
#: L-BFGS-B's own ``ftol`` is 1e-6, and keeping every such tick moved plans
#: between platforms. 2e-5 sits in the widest quiet band of the polished
#: improvements over the 50 golden solves (none from 4.83e-6 to 3.67e-5), so
#: no last-decimal drift flips a decision, and it keeps every gap round 5
#: found worth up to 1.17% of the objective (#1207, #1208).
_LBFGSB_RESTART_KEEP_REL = 2e-5


def _lbfgsb_restart(
    best: Any,
    objective: Callable[..., float],
    bounds: list[tuple[float, float]],
    args: tuple[Any, ...],
    maxiter: int,
    batch_objective: Callable[..., Any] | None,
    memo: dict[bytes, Any] | None = None,
) -> Any:
    """Restart L-BFGS-B from its own returned point. No new seed (#826).

    ``memo`` is the calling ``_multi_start_minimize``'s evaluation memo, so
    a polish that starts where an earlier start or polish already stood
    revalues nothing.
    """
    _time_mod.sleep(0.002)
    try:
        polished = _lbfgsb_run(
            objective, batch_objective, np.asarray(best.x, dtype=float),
            bounds, args, maxiter, memo,
        )
    except Exception:  # pragma: no cover - solver blow-up
        _LOGGER.debug("L-BFGS-B restart failed; the start's own point kept", exc_info=True)
        return best
    score = float(objective(polished.x, *args))
    prior = float(objective(best.x, *args))
    scale = max(abs(prior), 1e-12)
    if np.isfinite(score) and (prior - score) > _LBFGSB_RESTART_KEEP_REL * scale:
        return polished
    return best


class _Descents:
    """One multi-start's runs, on ``free``, the batch with the supply ceiling lifted, until one ends on refused heat.

    Refused heat warms nothing, so under the law a start over the ceiling
    crosses a flat stretch. ``objective`` keeps the law: where it reads
    ``free``'s own value at the point a run ended on, refusing the plan's heat
    changes no cost there and the run stands. Else that start runs again under
    the law, and so does every later one: the solve is then the law's own
    (#4859). With no ``law`` batch there is nothing to lift, and scipy
    differences ``objective`` itself."""

    def __init__(self, objective: Any, law: Any, free: Any, bounds: list[tuple[float, float]], args: tuple[Any, ...], maxiter: int) -> None:
        self.objective, self.law, self.scope = objective, law, (bounds, args, maxiter)
        self.batch = law if law is None or free is None or not _bounds_supported_by_batch(bounds) else free
        self.memo: dict[bytes, Any] = {}
        self.lifted, self.lawful = 0, 0  # evaluations of the runs without the ceiling and under it, their restarts aside

    def run(self, x0: np.ndarray) -> Any:
        bounds, args, maxiter = self.scope
        while True:
            res = _lbfgsb_run(self.objective, self.batch, x0, bounds, args, maxiter, self.memo)
            evaluations = int(getattr(res, "nfev", 0))
            self.lifted, self.lawful = (
                (self.lifted, self.lawful + evaluations) if self.batch is self.law else (self.lifted + evaluations, self.lawful))
            res = _lbfgsb_restart(res, self.objective, bounds, args, maxiter, self.batch, self.memo)
            if self.batch is self.law:
                return res
            # The memo's value, not ``res.fun``: after a failed line search that is another point's.
            seen = self.memo.get(np.asarray(res.x, dtype=float).tobytes())
            free = self.batch(np.asarray(res.x)[None, :], *args)[0] if seen is None else seen[0]
            if free == self.objective(res.x, *args):
                return res
            self.batch, self.memo = self.law, {}


def _with_continuation(
    opt: HeatPumpOptimizer, pair: tuple[Any, Any], bounds: list[tuple[float, float]],
    cands: list[np.ndarray], maxiter: int,
) -> list[np.ndarray]:
    """Continuation for a two-zone solve's starts (R9-F2.1).

    A comfort bound's price has a corner at the bound, and a cheap plan
    rides the floor for hours, so a descent stops where some step's
    corner refuses the joint move that would pay, a different stop from
    each start. Every start is therefore first refined with the corners
    rounded over ``_CONTINUATION_WIDTH_K`` (one L-BFGS-B run each in the
    multi-start's budget). The true objective descends from the lowest
    ``_CONTINUATION_KEPT`` and alone judges what ships: a moved start ends
    near its own score, so the rest cost a descent and win nothing.
    """
    params = opt.model.params
    if not params.several_zones:
        return cands
    opt._breach_width_k = _CONTINUATION_WIDTH_K
    try:
        moved = [np.asarray(_lbfgsb_run(*pair, start, bounds, (), maxiter).x, dtype=float) for start in cands]
    finally:
        opt._breach_width_k = 0.0
    return sorted(moved, key=pair[0])[:_CONTINUATION_KEPT]


def _with_group_continuation(
    opt: HeatPumpOptimizer, first: int, pair: tuple[Any, Any], bounds: list[tuple[float, float]],
    cands: list[np.ndarray], maxiter: int, args: tuple[Any, ...] = (),
) -> list[np.ndarray]:
    """Continuation for the starts of a solve with zone groups (R12-NZONE-SOLVER).

    Each zone pays the full linear floor price, so K groups raise it K times over
    one zone's, and a descent that crosses the floor bends away from the basin a
    lower price reaches. So every start descends at the K-th part, where the house
    is priced as one zone is. The best of those joins the starts BESIDE the plain
    guess, never in its place: from a low tank that basin is the worse (#3881).
    """
    params = opt.model.params
    if not params.several_zones:
        return cands
    batch = lambda *a, **k: pair[1](*a, **k)  # its own, or ``run_once`` answers the full price with these descents
    opt._floor_l1_scale = 1.0 / len(zone_table(params))
    try:
        best = _multi_start_minimize(pair[0], cands, bounds, args, maxiter, batch, free_batch=partial(batch, held=False))
    finally:
        opt._floor_l1_scale = 1.0
    return [np.asarray(best.x, dtype=float), cands[first]]


def _gil_yield() -> None:
    """Release the GIL for one scheduler tick, from INSIDE a solve.

    A single L-BFGS-B run is tens of milliseconds of contiguous Python (each
    objective evaluation simulates the horizon, each batched gradient runs one
    vectorized batch), so it holds the GIL even on an executor thread and
    starves a co-located event loop. The between-run ``sleep``s cannot bound
    that hold: they sit *between* runs, and the gap is set by the longest
    run, not by what happens between runs (round 6 D9-01). A zero-length
    sleep drops and re-acquires the GIL with no measurable delay, which is
    exactly the yield a loop's 1 ms heartbeat needs, and it changes no
    number. Inert on the shipped path, where the solve runs in a separate
    interpreter, but that path does not need the yield.
    """
    _time_mod.sleep(0)


def _multi_start_minimize(
    objective: Callable[..., float],
    candidates: list[np.ndarray],
    bounds: list[tuple[float, float]],
    args: tuple[Any, ...] = (),
    maxiter: int = 300,
    batch_objective: Callable[..., Any] | None = None,
    move_starts: Callable[[list[np.ndarray], int], list[np.ndarray]] = (
        lambda candidates, maxiter: candidates
    ),
    free_batch: Callable[..., Any] | None = None,
) -> Any:
    """Run L-BFGS-B from several starting points and keep the best result.

    The space heating objective is not convex: the price signal creates
    several distinct "charge here, coast there" patterns, each locally
    optimal, so one guess can stop at a schedule random perturbation beats.
    The candidates are scored on the objective, which only ranks them, and
    every one is then refined, side by side (``lockstep``); the lowest ships.

    The one-entry memo (#288) holds the last scalar value at an ``x``, the
    key alone, ``args`` being fixed for this call.
    """
    candidates = move_starts(list(candidates), maxiter)
    _memo_key = None
    _memo_val = None

    def memoized(x: np.ndarray, *a: Any) -> float:
        nonlocal _memo_key, _memo_val
        _gil_yield()
        key = np.asarray(x, dtype=float).tobytes()
        if key != _memo_key:
            _memo_key = key
            _memo_val = float(objective(x, *a))
        return _memo_val

    starts = ranked_starts(lambda guess: float(memoized(guess, *args)), candidates)

    kept: dict[int, _Descents] = {}  # by start: one that runs again takes the place of its first run

    def descend(index: int, law: bool, shared: Any) -> tuple[Any, bool]:
        own = kept[index] = _Descents(memoized, shared(batch_objective), None if law else shared(free_batch), bounds, args, maxiter)
        batch = own.batch
        return own.run(starts[index]), law or own.batch is not batch

    ended: list[tuple[float, Any]] = []
    last_error: Exception | None = None
    with _one_blas_thread():  # runs that overlap would give back each other's count
        outcomes = run_in_order(descend, len(starts))
    for outcome in outcomes:
        if isinstance(outcome, Exception):
            last_error = outcome
            continue
        res, _ = outcome
        # Every solved candidate is polished (``_Descents.run``), not only the
        # raw best: that shipped up to 1.40% above the best the same starts
        # reach (#1208). The polish is about a third of the solve; every
        # cheaper form measured moved the shipped plan (#1463).
        score = float(memoized(res.x, *args))
        if np.isfinite(score):
            ended.append((score, res))
    if not ended:
        raise last_error or ValueError("all starting points failed")
    ended.sort(key=lambda end: end[0])
    best = ended[0][1]
    best.fun = ended[0][0]  # a failed line search leaves another point's value
    best.evaluations = evaluations_in_order([kept[index] for index in sorted(kept)])
    best.ends = np.array(_unique_starts([np.asarray(res.x, dtype=float) for _, res in ended]))
    return best


#: Below this horizon-mean price (SEK/kWh) the smooth guess's normalisation
#: is meaningless: a negative mean flips its sign — the cheapest (most
#: negative) steps clip to the LOW floor and the guess starts inverted — and
#: a near-zero mean divides by ~1e-6 and saturates the clip into bang-bang
#: at arbitrary steps. Real Nordic spring days do average below zero.
PRICE_MEAN_GUESS_EPS = 1e-3


def _cycle_need(opt: HeatPumpOptimizer) -> np.ndarray | None:
    """The hot-water requirement where a disinfection cycle takes it over a combi store's everyday limit, else ``None``. A step the
    cycle may not run at (``_no_hot_water``) asks for nothing here."""
    store, need = opt.model.params.dhw_store, opt._dhw_requirement
    if not store.limited or need is None or float(np.max(need)) <= store.charge_max_temp:
        return None
    return need if opt._cycle_off is None else np.where(opt._cycle_off, 0.0, need[:opt._cycle_off.size])


def _with_buffer_exo(
    opt: HeatPumpOptimizer, weather: WeatherSeries, buffer_exo_kw: np.ndarray | None, dhw_power_kw: np.ndarray | None = None,
) -> WeatherSeries:
    """``weather`` carrying the hot-water plan's draw, a combi store's flux and what a disinfection cycle asks of it, or as
    it is with none of them."""
    need = _cycle_need(opt)
    if buffer_exo_kw is None and dhw_power_kw is None and need is None:
        return weather
    return replace(weather, buffer_exo_kw=buffer_exo_kw, dhw_power_kw=dhw_power_kw, store_need_c=need)


def _combi_dhw_exo(
    model: ThermalModel, h: _Horizon, schedule: np.ndarray, draw_rates: np.ndarray,
    tank_exo_kw: np.ndarray | None = None, space_kw: np.ndarray | None = None,
) -> np.ndarray | None:
    """The hot-water side's net flux into a combi store along ``schedule``'s
    own store walk (``combi_dhw_net_series``), the series the space solve
    takes as ``buffer_exo_kw``; ``None`` off combi (R10-COMBI-TANK, Solver).
    ``space_kw`` is the space plan beside it, where one is fixed (#4656); a
    descent's is its unknown, and the hot-water draw is then the level."""
    p = model.params
    if not p.combi_tank_active:
        return None
    temps = model.simulate_dhw_only(
        initial_temp=float(h.initial_state.dhw_temperature), dhw_power_schedule=schedule,
        outdoor_temps=h.outdoor_temps, draw_rates=draw_rates, dt_hours=h.dt,
        humidity=h.humidity, exo_kw=tank_exo_kw,
    )
    return combi_dhw_net_series(model, temps, schedule, draw_rates, h.outdoor_temps, h.humidity, dt_hours=h.dt,
                                level_kw=None if space_kw is None else space_kw + schedule, space_net_kw=tank_exo_kw)


#: Cap on the combi flux exchange's rounds, each a DHW plan build: each
#: re-plans hot water against the space side's net flux under the previous
#: round's plan (the `exchange` harness arm in
#: dev/audit/harnesses/r10_combi_tank.py prints the rounds a plan takes).
_COMBI_EXCHANGE_ROUNDS = 12
#: The rounds of a store the user's limit does not bind (``ThermalParameters.combi_store_limited``). They need not settle: each
#: serves more hot water from a store that heats the rooms more, and the plans of that piping have always stopped here.
_FREE_EXCHANGE_ROUNDS = 4
#: How much further under the requirement the committed plan's store may
#: fall than the exchange's own plan and still ship, K: the planners'
#: shortfall tolerance.
_COMBI_COMMIT_SLACK_K = 0.05


def _pump_top(h: _Horizon, p_max: float, n: int) -> np.ndarray:
    """The most both sides together may draw, kW per step: the pump's maximum, or a step's external cap. Not ``h.power_caps``, which are
    heating's ceilings and which the cap repair lowers."""
    top: np.ndarray = np.fmin(np.full(n, p_max), _padded(h.power_caps_extra, n))
    return top


def _left_beside(h: _Horizon, space: np.ndarray, dhw: np.ndarray, p_max: float) -> np.ndarray:
    """The space plan ``dhw`` leaves the pump the power for: on a combi store the heat is the same store's either way."""
    kept: np.ndarray = np.minimum(space, np.maximum(0.0, _pump_top(h, p_max, space.size) - dhw[:space.size]))
    return kept


def _hot_store_draw(model: ThermalModel, h: _Horizon, space: np.ndarray) -> np.ndarray:
    """The net flux of ``space`` and the emitters into a combi store at its cycle's temperature, kW per step: what a store kept at its
    maximum by more heat than any house draws loses to them, which its refused heat tells."""
    store, fed = model.params.dhw_store, 100.0
    _, _, _, _, tank, refused, _, _ = model.simulate_trajectory(
        initial_state=h.initial_state, power_schedule=0.0 * space, dt_hours=h.dt, valve_targets=h.valve_targets, step_hours=h.step_hours,
        weather=replace(WeatherSeries.from_horizon(h), buffer_exo_kw=np.full(space.size, fed)))
    cop = np.array([model.marginal_cop(float(h.outdoor_temps[i]), "buffer", store.rating_max_temp, step_humidity(h.humidity, i)) for i in range(space.size)])
    return combi_space_net_kw(store, tank, fed - np.asarray(refused), h.dt) + space * cop


def _cycle_flux(opt: HeatPumpOptimizer, h: _Horizon, space: np.ndarray, draw_rates: np.ndarray, p_max: float) -> np.ndarray | None:
    """The space side's net flux into a combi store while hot water runs at a block's full power in every step and ``space`` takes
    what that leaves the pump: how soon a disinfection cycle can be hot. ``None`` where none is due over the everyday limit."""
    model, store = opt.model, opt.model.params.dhw_store
    if not store.limited or opt._dhw_requirement is None or float(np.max(opt._dhw_requirement)) <= store.charge_max_temp:
        return None
    may = np.ones(space.size, dtype=bool) if opt._cycle_off is None else ~opt._cycle_off
    dhw = may * run_levels(p_max, model.params.min_electrical_power, opt.config.clamp_planned_levels, h.power_caps_extra, h.off_steps)[0]
    left = _left_beside(h, space, dhw, p_max)
    tank = model.simulate_trajectory_with_dhw(
        initial_state=h.initial_state, space_power_schedule=left, dhw_power_schedule=dhw, dt_hours=h.dt, step_hours=h.step_hours,
        weather=replace(WeatherSeries.from_horizon(h), store_need_c=np.where(may, store.rating_max_temp, 0.0)),
        dhw_draw_rates=draw_rates, valve_targets=h.valve_targets)[5]
    flux = combi_space_net_kw(store, tank, combi_dhw_net_series(
        model, tank, dhw, draw_rates, h.outdoor_temps, h.humidity, dt_hours=h.dt, level_kw=left + dhw), h.dt)
    hot = np.flatnonzero(tank[1:] >= store.rating_max_temp - 0.05)
    if hot.size:  # at its rating the store refuses heat, and what the emitters draw no longer shows in it: a cycle placed later reads that draw
        flux[hot[0]:] = _hot_store_draw(model, h, left)[hot[0]:]
    return flux


def _combi_flux_exchange(
    opt: HeatPumpOptimizer, h: _Horizon, planner: DhwPlanner, space_power: np.ndarray,
    dhw_power: np.ndarray, draw_rates: np.ndarray, p_max: float,
) -> np.ndarray:
    """The hot-water plan for a combi store, re-planned against the fixed
    space plan's net flux into it until it stops moving (R10-COMBI-TANK,
    Solver): the space step takes the DHW side's flux as ``buffer_exo_kw``,
    the DHW recursions take the space side's as ``tank_exo_kw``, so the heat
    either side moves, and the standing loss, is counted once.

    A feasibility repair, never a scored candidate: the first plan's store
    breaches the hot-water floor the space side drains, so its score bounds
    nothing, and a space re-solve would draw the repair straight back out.

    The planner's store walk under that flux is not the walk of both plans
    together, so a later round can drop a charge the store needs. The plan
    that misses least on the joint walk is taken (``_walked_breach``), the
    entry plan among them and the latest on a tie.

    The rounds exchange uncommitted plans, whose levels move with the flux,
    from a planner handed no runs to commit. On a solve that plans runs, one
    more build commits the charges (``dhw_charges.commit_charges``), and is
    kept only where it misses no more and the store, walked under the flux
    it leaves, falls no further under the requirement than the taken plan.
    """
    model, store = opt.model, opt.model.params.dhw_store
    weather = WeatherSeries.from_horizon(h)

    def beside(schedule: np.ndarray) -> np.ndarray:
        """The space plan ``schedule`` leaves the pump the power for."""
        return _left_beside(h, space_power, schedule, p_max) if store.limited else space_power

    def net_under(schedule: np.ndarray, prior: np.ndarray | None) -> np.ndarray:
        """The space side's net flux into the store beside ``schedule``."""
        dhw_exo = _combi_dhw_exo(model, h, schedule, draw_rates, prior, space_kw=beside(schedule))
        buffer_temps = model.simulate_trajectory(
            initial_state=h.initial_state, power_schedule=beside(schedule),
            weather=_with_buffer_exo(opt, weather, dhw_exo, schedule), dt_hours=h.dt,
            valve_targets=h.valve_targets, step_hours=h.step_hours)[4]
        return combi_space_net_kw(store, buffer_temps, dhw_exo, h.dt)

    def build(by: DhwPlanner, space_net: np.ndarray) -> np.ndarray:
        opt._combi_dhw_fraction = heat_energy.combi_dhw_fraction(draw_rates, space_net, h.dt)
        plan, opt._dhw_requirement = known_build(
            _dhw_build, by, h, p_max, space_demand=space_power, tank_exo_kw=space_net, cycle_exo_kw=fastest)
        return np.asarray(plan.schedule)

    def walked(schedule: np.ndarray) -> tuple[float, np.ndarray, tuple[Any, ...]]:
        """A plan's priced shortfall beside the space plan, the plan and the state its build left."""
        return _walked_breach(opt, h, draw_rates, beside(schedule), schedule, opt._dhw_requirement), schedule, _arm_state(opt)

    fastest = _cycle_flux(opt, h, space_power, draw_rates, p_max)
    levels = DhwPlanner(opt.model, opt.config, opt._pv_surplus, opt._price_known)
    levels.builds = planner.builds
    space_net, best = None, walked(dhw_power)
    for _ in range(_COMBI_EXCHANGE_ROUNDS if store.limited else _FREE_EXCHANGE_ROUNDS):
        space_net = net_under(dhw_power, space_net)
        plan = build(levels, space_net)
        settled = np.allclose(plan, dhw_power, atol=1e-4)
        dhw_power = dhw_power if settled else plan
        if store.limited:
            best = min(walked(dhw_power), best, key=lambda taken: taken[0])
        if settled:
            break
    if store.limited:
        if best[1] is not dhw_power:
            dhw_power = best[1]
            space_net = net_under(dhw_power, space_net)
        _arm_state(opt, best[2])
        if opt._combi_dhw_fraction is None and space_net is not None:  # the entry plan, taken: no build of the exchange was its own
            opt._combi_dhw_fraction = heat_energy.combi_dhw_fraction(draw_rates, space_net, h.dt)
    if planner.charge_runs is None or space_net is None:
        return dhw_power
    committed = build(planner, space_net)

    def short(schedule: np.ndarray, net: np.ndarray) -> float:
        """How far the store falls under the requirement at worst, K."""
        sized = planner.beside(space_power if model.params.cop_partload_derate else None)
        gaps = sized._dhw_shortfall(
            None, schedule, float(h.initial_state.dhw_temperature), h.outdoor_temps, draw_rates,
            h.dt, h.humidity, np.asarray(opt._dhw_requirement), set(), net)[1]
        return float(np.max(gaps))

    kept = short(committed, net_under(committed, space_net)) <= short(dhw_power, space_net) + _COMBI_COMMIT_SLACK_K
    return committed if kept and (not store.limited or walked(committed)[0] <= best[0]) else dhw_power


def _price_guess_weights(prices: np.ndarray) -> np.ndarray:
    """Per-step initial-guess weight in [0.2, 1.0], high where cheap.

    On any meaningfully positive horizon mean this is the historical smooth
    mean-normalised guess, arithmetic untouched so every normal solve starts
    from bit-identical floats. Otherwise the same [0.2, 1.0] band is filled
    by price rank — relative ordering is all the guess exists to encode, and
    ranks keep it under any sign or scale. Shift-by-min would not: it warps
    the relative spacing the clip band then quantises.
    """
    if float(np.mean(prices)) > PRICE_MEAN_GUESS_EPS:
        smooth: np.ndarray = np.clip(1.5 - prices / (np.mean(prices) + 1e-6), 0.2, 1.0)
        return smooth
    ranks = np.argsort(np.argsort(prices)).astype(float)
    return 1.0 - 0.8 * ranks / float(max(len(prices) - 1, 1))


def _cap_tighten_starts(
    prev: np.ndarray,
    power_caps: np.ndarray,
    prices: np.ndarray,
    dt: float,
    p_max: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Starting points for a buffer-cap re-solve (#234)."""
    clipped = np.minimum(np.asarray(prev, dtype=float), power_caps)
    energy = float(np.sum(clipped) * dt)
    return clipped, np.minimum(_price_ranked_start(prices, energy, p_max, dt), power_caps)


def _arm_state(opt: HeatPumpOptimizer, state: tuple[Any, ...] | None = None) -> tuple[Any, ...]:
    """What a descent arm leaves (``_lowest_arm``): the space availability, the hot-water
    requirement and the combi hot-water fraction, set to ``state`` first where given."""
    if state is not None:
        opt._space_avail, opt._dhw_requirement, opt._combi_dhw_fraction = state
    return opt._space_avail, opt._dhw_requirement, opt._combi_dhw_fraction


def _lowest_arm(opt: HeatPumpOptimizer, through: Callable[[str], Any], branch: bool) -> Any:
    """Runs the all-off arm, then the both arm ``through`` every stage call and, on a ``branch``, each arm
    alone. The lowest ships, its ``_arm_state`` restored; ties go to a descended arm, among them to the both
    arm. The all-off arm, "optimal" whatever broke, is ranked neither withdrawn nor against a failed solve (D0-s3-02)."""
    entry = _arm_state(opt)
    off = through(_OFF)
    _arm_state(opt, entry)
    shipped = through(_BOTH)
    for arm in (_OPERAND, _UNPRICED) if branch else ():
        _arm_state(opt, entry)
        shipped = _better_objective(shipped, through(arm))
    shipped = shipped if off is None or _failed(shipped.status) else _better_objective(shipped, off)
    _arm_state(opt, shipped.kept)
    return shipped


def _served_arm(opt: HeatPumpOptimizer, through: Callable[..., Any], entry: tuple[Any, ...], shipped: Any, served: bool = False) -> Any:
    """``shipped``, or a lower arm that prices what it misses. On a combi store the space side fills the store
    the hot water draws from and its solve does not see the requirement. So where ``shipped`` misses it, an arm
    from the ``entry`` state and ``shipped``'s space plan prices the shortfall there and competes; where a miss is
    left, one that solves ``again`` beside the exchanged hot water, whose planner misreads the shared store.
    None runs where a circuit drinks the store's water around the valve: what holds such a store hot goes into its floor.
    A ``served`` plan came from the first of them, which is not run twice."""
    p = opt.model.params
    for again in (False, True) if p.dhw_store.limited else ():
        if shipped.dhw_breach_cost > 0.0 and (again or not served):
            _arm_state(opt, entry)
            shipped = _better_objective(shipped, through(_BOTH, serve=shipped.space, again=again))
            _arm_state(opt, shipped.kept)
    return shipped


def _shipped_arm(opt: HeatPumpOptimizer, through: Callable[..., Any], branch: bool, serve_from: np.ndarray | None) -> Any:
    """The arm that ships: ``_served_arm`` on the lowest arm, or on the serving arm alone from ``serve_from``.
    A lowest arm it replaced leaves its space plan as ``unpriced``."""
    entry = _arm_state(opt)
    if serve_from is not None:
        return _served_arm(opt, through, entry, through(_BOTH, serve=serve_from), True)
    lowest = _lowest_arm(opt, through, branch)
    shipped = _served_arm(opt, through, entry, lowest)
    if shipped is not lowest:
        shipped.unpriced = lowest.space
    return shipped


def _rooms(opt: HeatPumpOptimizer, walk: Any) -> np.ndarray:
    """The rooms' air on a walk, ``[rooms, n]``."""
    return np.array(walk[2:4] if opt.model.params.two_zone_enabled else walk[:1])[:, 1:]


def _air(opt: HeatPumpOptimizer, h: _Horizon, plan: Any) -> np.ndarray:
    """The rooms' air on an arm's published walk, the groups' own where the house has them."""
    zones = opt._zone_walk(h, plan.heat, plan.flux, plan.dhw)
    return _rooms(opt, plan.walk) if zones is None else zones[0][:, 1:]


def _latest_charges(
    opt: HeatPumpOptimizer, h: _Horizon, draw_rates: Any, need: np.ndarray, floor: np.ndarray, shipped: Any, p_max: float,
) -> tuple[np.ndarray, np.ndarray] | None:
    """Space and hot-water plans that charge a combi store as late as ``need`` and the rooms' ``floor`` allow and heat for nothing
    else, ``None`` where that cannot serve both.

    The store feeds the rooms, more the hotter it stands, so heat charged for the tap in a cheap hour is gone into them by the
    time the tap asks. Placed by price alone it is bought twice, and on a mild day it takes the rooms over their maximum. Each round
    walks the plan and serves the first step still short from the latest steps with power left, none over the
    store's limit or under the pump's lowest draw. Where they cannot serve it, ``shipped``'s plan stands for the first sixth of the way there,
    then the second, and the rest is charged late. Behind the pump's outlet limit the
    heating side carries the charge: the hot-water side's stops at what lifts the store to the limit with no heat drawn meanwhile."""
    p, n = opt.model.params, h.n_steps
    store, weather = p.dhw_store, _with_buffer_exo(opt, WeatherSeries.from_horizon(h), None)
    left = np.where(_no_hot_water(h), 0.0, _pump_top(h, p_max, n))
    legs, taken = np.zeros((2, n)), 0
    last, lacked, bought = -1, 0.0, 0.0  # the last round's step, what it lacked and what was bought for it
    for _ in range(n + n // 2):  # a day that is served takes a third of these; one that is not, all of them
        opt._evaluations += 1
        walk = opt.model.simulate_trajectory_with_dhw(
            initial_state=h.initial_state, space_power_schedule=legs[0], dhw_power_schedule=legs[1], weather=weather,
            step_hours=h.step_hours, dt_hours=h.dt, dhw_draw_rates=draw_rates, valve_targets=h.valve_targets)
        tank, colder = walk[4], np.max(floor - _rooms(opt, walk), axis=0)
        cold = colder > 0.045
        short = np.flatnonzero((need[:n] - tank[1:] > 0.005) | cold)
        if not short.size:
            return legs[0], legs[1]
        k = int(short[0])
        top = np.maximum(store.charge_max_temp, need[:k + 1])
        head = np.minimum.accumulate((top - tank[1:k + 2])[::-1])[::-1]  # what a step may add without lifting a later one over the limit
        room = (left[:k + 1] > 1e-3) & (head > 0.002)
        if not np.any(room[taken:]):
            if k < taken:
                return None
            taken = min(k + 1, taken + max(1, (k + 1) // 6))
            legs[:, taken:], legs[:, :taken], left[:taken] = 0.0, np.stack([shipped.space, shipped.dhw])[:, :taken], 0.0
            continue

        def kw_per_k(i: int) -> float:
            """The draw that warms the store by a kelvin in step ``i``, from where it stands: a colder store takes less."""
            cop = opt.model.marginal_cop(float(h.outdoor_temps[i]), "dhw", float(tank[i]), step_humidity(h.humidity, i))
            return store.capacity_kwh_per_c / h.dt / max(float(cop), 1.0)
        lacks = float(colder[k]) - 0.04 if cold[k] else float(need[k] - tank[k + 1])
        asked = 0.0 if cold[k] else lacks * kw_per_k(k)
        if k == last:  # bought for once already: at what that brought, at most four times as much
            asked = bought * min(max(lacks, 0.0) / max(lacked - lacks, 1e-9), 4.0)
        last, lacked, asked = k, lacks, max(asked, 0.05)
        warms = bool(cold[k]) or p.pump_max_outlet_c is not None and bool(need[k] <= store.charge_max_temp)
        bought = 0.0
        for j in np.flatnonzero(room)[::-1]:
            fits = min(asked, float(head[j]) * kw_per_k(int(j)))
            added = min(max(fits, p.min_electrical_power - float(legs[0, j] + legs[1, j])), float(left[j]))
            legs[0 if warms else 1, j] += added
            left[j], asked, bought = left[j] - added, asked - added, bought + added
            if asked <= 0.0:
                break
    return None


def _without_warm_price(opt: HeatPumpOptimizer, h: _Horizon, plan: Any, air: np.ndarray) -> float:
    """``plan``'s whole price with a kelvin over a room's maximum at the price it had before it was priced in full (#4450)."""
    over = np.maximum(air - h.temp_max_bounds, 0.0)
    share = np.array([zone.cost_weight for zone in zone_table(opt.model.params)]) if len(over) > 1 else np.ones(1)
    (square, line), (was_square, was_line) = _WARM, _WARM_PIPED_THROUGH
    less = (square - was_square) * float(share @ (over ** 2).sum(axis=1)) + (line - was_line) * _COMFORT_FLOOR_L1 * opt._floor_l1_scale * float(over.sum())
    return float(plan.objective_value) + float(plan.dhw_breach_cost) - opt.config.comfort_weight * less


def _late_arm(opt: HeatPumpOptimizer, h: _Horizon, planner: DhwPlanner, draw_rates: Any, through: Callable[..., Any], shipped: Any, p_max: float) -> Any:
    """``shipped``, or the plan of ``_latest_charges`` where the whole price is lower with no more hot water missed and no room longer
    under its minimum; and from that one, the space solve's descent, held to the hot water, on the same terms. Lower at the price of
    warmth it had before #4450 too: a room a little cooler does not buy a much larger bill. Asked only where the store also feeds the rooms and the shipped plan, solved, takes one over its maximum, on
    a day with no pin and no charge runs to commit."""
    if (not opt.model.params.dhw_store.limited or _failed(shipped.status) or planner.charge_runs is not None
            or h.space_pins is not None or h.dhw_pins is not None):
        return shipped
    air = _air(opt, h, shipped)
    if not np.any(air > h.temp_max_bounds + 0.02):
        return shipped
    floor, bar = np.minimum(h.temp_min_bounds, np.min(air, axis=0)), _without_warm_price(opt, h, shipped, air)
    _arm_state(opt, shipped.kept)
    late = _latest_charges(opt, h, draw_rates, np.asarray(opt._dhw_requirement), floor, shipped, p_max)
    entry = shipped.kept
    for again in (False, True) if late is not None else ():
        _arm_state(opt, entry)
        opt._space_avail = _stop_availability(opt, *late, p_max)
        plan = through(_BOTH, given=late, again=again)
        air = _air(opt, h, plan)
        colder = float(np.maximum(floor - air, 0.0).sum()) * h.dt > 0.04  # kelvin-hours, over every room
        if colder or plan.dhw_breach_cost > shipped.dhw_breach_cost or _better_objective(shipped, plan) is not plan or (
                before := _without_warm_price(opt, h, plan, air)) >= bar:
            continue
        plan.unpriced, shipped, bar = shipped.unpriced, plan, before
    _arm_state(opt, shipped.kept)
    return shipped


def _walked_breach(opt: HeatPumpOptimizer, h: _Horizon, draw_rates: Any, space: Any, dhw: Any, requirement: Any) -> float:
    """The priced hot-water shortfall under ``requirement`` of the tank walk ``space`` and ``dhw`` realize together."""
    p = opt.model.params
    space, dhw = _realize_joint(opt.config.clamp_planned_levels, space, dhw, p.min_electrical_power, p.max_electrical_power)
    tank = opt.model.simulate_trajectory_with_dhw(
        initial_state=h.initial_state, space_power_schedule=space, dhw_power_schedule=dhw, dt_hours=h.dt,
        weather=_with_buffer_exo(opt, WeatherSeries.from_horizon(h), None), step_hours=h.step_hours, dhw_draw_rates=draw_rates,
        valve_targets=h.valve_targets)[4]
    return hot_water_breach_cost(requirement, tank, h.prices) * opt.config.price_weight


def _hot_water_better(opt: HeatPumpOptimizer, h: _Horizon, draw_rates: Any, incumbent: tuple[Any, ...], candidate: tuple[Any, ...]) -> bool:
    """Whether ``candidate`` ranks below ``incumbent``, each ``(score, space, hot water, requirement)``: the score plus
    the priced shortfall of its published tank walk, at both legs' level, the tank the planner sizes for. At a derate
    ``_better_objective`` prices the hot water at its own draw, so a shared step's loss never outbids comfort."""
    def total(score: float, *plan: Any) -> float:
        return score + _walked_breach(opt, h, draw_rates, *plan)

    return total(*candidate) < total(*incumbent) - 1e-9


def _walk_inputs(opt: HeatPumpOptimizer, space: np.ndarray, dhw: np.ndarray, p_max: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """W(S, D): the levels :func:`_realize_joint` ships and the space heat the walk receives through the
    vector the adopted solve scored with, never a rebuilt one (:func:`_shipped_and_received`)."""
    space, dhw = _realize_joint(opt.config.clamp_planned_levels, space, dhw, opt.model.params.min_electrical_power, p_max)
    space = duty_legs.served_heating(space, dhw, _duty_floor(opt), _leg_rule(opt))
    return space, dhw, _shipped_and_received(opt, space, dhw, opt._space_avail)[2]


def _dhw_shortfall_k(requirement: Any, trajectory: Any) -> float:
    """The worst shortfall, K, of a DHW trajectory under its per-step requirement; 0.0 where it never falls
    under or either is absent. As the space trajectory, index 0 is the initial tank, not a planned one."""
    return 0.0 if requirement is None or trajectory is None else float(np.max(hot_water_gaps(requirement, trajectory), initial=0.0))

_SELF_PRICED_ROUNDS = 3  #: rounds the all-off arm's hot water gets to price itself at its own walk
_DESCENDED_PRICING_ROUNDS = 6  #: outer space+dhw rounds for descended arms before fixed-space re-pricing


def _coopt_due(arm: str, wood: np.ndarray | None) -> bool:
    """Whether ``_co_optimize`` runs for ``arm`` given entry ``wood`` (skipped on descended coil arms)."""
    return arm == _OFF or wood is None


def _self_priced_rounds(
    opt: HeatPumpOptimizer, h: _Horizon, planner: DhwPlanner, space_of: Callable[..., Any],
    p_max: float, plan: tuple[np.ndarray, np.ndarray, str], ban: Any,
) -> SimpleNamespace:
    """Descended-arm self-pricing rounds on a coil; ships last round (or unchanged schedule) with requirement set."""
    space, dhw, status = plan
    walked, score = _walk_inputs(opt, space, dhw, p_max), None
    for step in range(_DESCENDED_PRICING_ROUNDS + 3):
        headroom = duty_legs.space_headroom(p_max, dhw, opt._space_avail, _duty_floor(opt))
        assert (wt := planner._dhw_coil_wood_forecast(h, walked[2], walked[1])) is not None
        built, requirement = _dhw_build(
            planner, h, p_max, space_demand=np.where((dhw > 1e-6) & (space >= headroom - 1e-3), p_max, space),
            wood_temps=wt, placement_ban=ban)
        if np.array_equal(built.schedule, dhw):
            dhw = built.schedule
            break
        dhw = built.schedule
        space, status, score = space_of(dhw, space) if step < _DESCENDED_PRICING_ROUNDS else (space, status, None)
        prior, walked = walked, _walk_inputs(opt, space, dhw, p_max)
        assert (wt_after := planner._dhw_coil_wood_forecast(h, walked[2], walked[1])) is not None
        if (np.allclose(walked[1], prior[1], atol=1e-4) or step >= _DESCENDED_PRICING_ROUNDS) and np.allclose(
                wt_after, wt, atol=1e-2):
            break
    else:
        _LOGGER.debug("Descended hot water unconverged: W moved %.6f", np.max(np.abs(np.r_[walked[1:]] - np.r_[prior[1:]])))
    opt._dhw_requirement = requirement
    return SimpleNamespace(score=score, plan=(space, dhw, status), requirement=requirement,
                           draws=built.draw_rates, walked=walked, avail=opt._space_avail)


def _self_priced_descent(
    opt: HeatPumpOptimizer, h: _Horizon, planner: DhwPlanner, space_of: Callable[..., Any],
    objective: Callable[..., float], p_max: float, plan: tuple[np.ndarray, np.ndarray, str],
) -> tuple[np.ndarray, np.ndarray, np.ndarray, str]:
    """A descended arm's self-priced walk on a coil, never withdrawn: loop A, switch candidate at W, loop B."""
    entry = _arm_state(opt)
    kept = _self_priced_rounds(opt, h, planner, space_of, p_max, plan, None)
    if _failed(kept.plan[2]) and not _failed(plan[2]):
        _arm_state(opt, entry)
        return (*_walk_inputs(opt, *plan[:2], p_max), plan[2])
    moved = _avoid_priced_switches(
        opt, h, planner, space_of, objective, p_max, kept.plan,
        wood_temps=planner._dhw_coil_wood_forecast(h, kept.walked[2], kept.walked[1]),
    )
    if moved is not kept.plan:
        assert (stops := _priced_stops(opt)) is not None
        ban = duty_legs.switch_ban(kept.walked[0], stops, _duty_floor(opt), _leg_rule(opt))
        cand = _self_priced_rounds(opt, h, planner, space_of, p_max, moved, ban)
        kept_score = float(objective(*kept.plan[:2], None, kept.avail)) if kept.score is None else kept.score
        cand_score = float(objective(*cand.plan[:2], None, cand.avail)) if cand.score is None else cand.score
        if not _failed(cand.plan[2]) and _hot_water_better(opt, h, cand.draws, (kept_score, *kept.plan[:2], kept.requirement),
                             (cand_score, *cand.plan[:2], cand.requirement)):
            return (*cand.walked, cand.plan[2])
    opt._space_avail, opt._dhw_requirement = kept.avail, kept.requirement
    return (*kept.walked, kept.plan[2])


def _taken_kw(model: ThermalModel, weather: WeatherSeries, i: int, level_kw: float, refused_kw: float, beside_kw: float) -> float:
    """The draw at step ``i`` whose heat a full store takes, of ``level_kw`` beside ``beside_kw`` of hot water, where it
    refused ``refused_kw``: at the marginal COP the terminal and deferred valuations also read."""
    cop = max(model.marginal_cop(
        float(weather.outdoor_temps[i]), "buffer", store_temp=model.params.buffer_store_max_c, humidity=step_humidity(weather.humidity, i)), 1e-6)
    return level_kw + float(added_power_for_heat_per_cop_kw(model.params, level_kw, -refused_kw / cop, cop, beside_kw))


def _held_at_limit(opt: HeatPumpOptimizer, h: _Horizon, draw_rates: Any, space: np.ndarray, dhw: np.ndarray) -> np.ndarray:
    """``dhw`` less the draw that charges a combi store over its everyday limit on the walk ``space`` and it make
    together, which the planner's own walk does not see. Up to a booked disinfection cycle's last step, the only one that asks
    for a rating over the limit, the plan is left as it is. A step cut under the pump's lowest draw is off. Each round cuts the
    first step over the limit, as the ones after it start cooler for it."""
    p = opt.model.params
    limit, top = p.dhw_store.charge_max_temp, p.dhw_store.rating_max_temp
    cycle = np.flatnonzero(np.asarray(opt._dhw_requirement, dtype=float) >= top - 1e-6) if top > limit else ()
    first, dhw = int(cycle[-1]) + 1 if len(cycle) else 0, dhw.copy()
    weather = _with_buffer_exo(opt, WeatherSeries.from_horizon(h), None)
    for _ in range(dhw.size):
        tank = opt.model.simulate_trajectory_with_dhw(
            initial_state=h.initial_state, space_power_schedule=space, dhw_power_schedule=dhw, weather=weather,
            step_hours=h.step_hours, dt_hours=h.dt, dhw_draw_rates=draw_rates, valve_targets=h.valve_targets)[4]
        high = tank[1:] - np.maximum(limit, tank[:-1])
        steps = [k for k in np.flatnonzero((high > 0.02) & (dhw > 1e-6)) if k >= first]
        if not steps:
            break
        k = int(steps[0])
        cop = max(opt.model.marginal_cop(float(h.outdoor_temps[k]), "dhw", float(tank[k]), step_humidity(h.humidity, k)), 1e-6)
        excess = float(high[k]) * p.dhw_store.capacity_kwh_per_c / h.dt
        kept = float(dhw[k]) + float(added_power_for_heat_per_cop_kw(p, float(dhw[k]), -excess / cop, cop, float(space[k])))
        dhw[k] = kept if kept >= p.min_electrical_power else 0.0
    return dhw


def _shipped_cycle(opt: HeatPumpOptimizer, plan: Any, hours: np.ndarray) -> Any:
    """The entry hot-water ``plan`` with the disinfection step and hour of the plan that ships: a combi store's cycle moves with
    the flux exchange, and its last requirement holds it."""
    need, store = _cycle_need(opt), opt.model.params.dhw_store
    if need is None or float(np.max(need)) <= store.charge_max_temp:
        moved = store.limited and store.rating_max_temp > store.charge_max_temp
        return replace(plan, legionella_due=False, legionella_step=None, legionella_hour=None) if moved else plan
    step = int(np.argmax(np.asarray(need) >= float(np.max(need)) - 1e-6))
    return replace(plan, legionella_due=True, legionella_step=step, legionella_hour=float(hours[step] % 24.0))


def _cycle_reasons(opt: HeatPumpOptimizer, reasons: list[str], dhw: np.ndarray | None) -> list[str]:
    """``reasons`` with a combi store's disinfection on the charging steps that take it over the everyday limit, and on no other: what
    a step's reason writes to the pump is the cycle's temperature, and a run may go on long after the cycle."""
    need = _cycle_need(opt)
    if need is None or dhw is None:
        return reasons
    limit = opt.model.params.dhw_store.charge_max_temp + 1e-6
    return [REASON_LEGIONELLA if heats and asked > limit else reason
            for reason, heats, asked in zip(reasons, channel_heating_steps(dhw), need, strict=False)]


def _cycle_as_hot_water(opt: HeatPumpOptimizer, space: np.ndarray, dhw: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """``space`` and ``dhw`` with the heating draw at the steps a disinfection cycle asks a combi store over its everyday
    limit booked as hot water. The heat is the store's either way, at the store's own efficiency; but heating is written the water
    the emitters need, and only a hot-water step the cycle's temperature."""
    need = _cycle_need(opt)
    if need is None:
        return space, dhw
    over = np.asarray(need[:space.size]) > opt.model.params.dhw_store.charge_max_temp + 1e-6
    return np.where(over, 0.0, space), np.where(over, dhw + space, dhw)


def _cycle_served(opt: HeatPumpOptimizer, h: _Horizon, draw_rates: Any, space: np.ndarray, dhw: np.ndarray, p_max: float) -> np.ndarray:
    """``dhw`` raised toward the pump's maximum at the steps a disinfection cycle takes a combi store over its everyday limit, as far as
    their walk falls short: the planner's block runs at 0.8 of it, which on a cold day can leave the store hanging under the cycle."""
    p, need = opt.model.params, _cycle_need(opt)
    if need is None:
        return dhw
    need, dhw, weather = np.asarray(need)[:dhw.size], dhw.copy(), _with_buffer_exo(opt, WeatherSeries.from_horizon(h), None)
    room = np.where(need > p.dhw_store.charge_max_temp + 1e-6, _pump_top(h, p_max, dhw.size) - space - dhw, 0.0)
    for _ in range(2 * dhw.size):
        tank = opt.model.simulate_trajectory_with_dhw(
            initial_state=h.initial_state, space_power_schedule=space, dhw_power_schedule=dhw, weather=weather,
            step_hours=h.step_hours, dt_hours=h.dt, dhw_draw_rates=draw_rates, valve_targets=h.valve_targets)[4]
        short = np.flatnonzero((need - tank[1:] > 0.02) & (np.cumsum(room > 1e-6) > 0) & (need > p.dhw_store.charge_max_temp + 1e-6))
        steps = np.flatnonzero(room[:int(short[0]) + 1] > 1e-6) if short.size else short
        if not steps.size:
            break
        k = int(steps[-1])
        cop = max(opt.model.marginal_cop(float(h.outdoor_temps[k]), "dhw", float(tank[k]), step_humidity(h.humidity, k)), 1e-6)
        asked = float(added_power_for_heat_per_cop_kw(
            p, float(dhw[k]), float(need[short[0]] - tank[short[0] + 1]) * p.dhw_store.capacity_kwh_per_c / h.dt / cop, cop, float(space[k])))
        added = min(float(room[k]), max(asked, 0.05))
        dhw[k], room[k] = dhw[k] + added, room[k] - added
    return dhw


def _unrefused(opt: HeatPumpOptimizer, h: _Horizon, space: np.ndarray, heat: np.ndarray, dhw: np.ndarray, flux: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """``space`` less the draw whose heat a combi store at its limit refuses beside ``dhw``, and the steps it refuses at.
    The descents leave some: the store stands at its limit either way, so only the price moves, and beside a miss that is
    small. No step goes under a clamped pump's floor."""
    weather = _with_buffer_exo(opt, WeatherSeries.from_horizon(h), flux, dhw)
    refused = opt.model.simulate_trajectory(
        initial_state=h.initial_state, power_schedule=heat, weather=weather, dt_hours=h.dt, valve_targets=h.valve_targets,
        step_hours=h.step_hours)[5]
    full = np.asarray(refused) > 1e-6
    taken, floor = space.copy(), _duty_floor(opt) or 0.0
    for i in np.flatnonzero(full):
        taken[i] = min(space[i], max(floor, _taken_kw(opt.model, weather, int(i), float(heat[i]), float(refused[i]), float(dhw[i]))))
    return taken, full


def _published_walk(
    opt: HeatPumpOptimizer, h: _Horizon, planner: DhwPlanner, space_of: Callable[..., Any], objective: Callable[..., float],
    p_max: float, plan: tuple[np.ndarray, np.ndarray, str], arm: str, wood: np.ndarray | None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, str] | None:
    """An arm's published (space, dhw, heat, status): past the priced-switch candidate, at W. The all-off arm on
    a coil (an entry ``wood`` forecast) builds at the coil read of its last walk inputs and re-scopes until W
    repeats, so the build it ships, its own last, is priced at the pair it publishes. If W does not repeat within
    the rounds it returns ``None``: the arm is withdrawn, never ranked (D0-s3-02). A descended arm on a coil
    prices itself through :func:`_self_priced_descent` and is never withdrawn."""
    space, dhw, status = plan
    if arm != _OFF or wood is None:
        if wood is not None:
            return _self_priced_descent(opt, h, planner, space_of, objective, p_max, plan)
        space, dhw, status = _avoid_priced_switches(opt, h, planner, space_of, objective, p_max, plan)
        return (*_walk_inputs(opt, space, dhw, p_max), status)
    walked = _walk_inputs(opt, space, dhw, p_max)
    for _ in range(_SELF_PRICED_ROUNDS):
        built, requirement = _dhw_build(
            planner, h, p_max, space_demand=space, wood_temps=planner._dhw_coil_wood_forecast(h, walked[2], walked[1]))
        space, status, _ = space_of(built.schedule, None)
        prior, walked = walked, _walk_inputs(opt, space, built.schedule, p_max)
        if np.allclose(walked[1], prior[1], atol=1e-4) and np.allclose(walked[2], prior[2], atol=1e-6):
            opt._dhw_requirement = requirement
            return (*walked, status)
    return None


def _failed(status: str) -> bool:
    """Whether a solve ended without a plan of its own: what it hands back is its first guess, which replaces no plan that solved."""
    return status.startswith("failed")


def _better_objective(left: Any, right: Any) -> Any:
    """The plan with the lower finite ``objective_value`` plus ``dhw_breach_cost``; ties keep ``left``.
    A plan whose solve failed never displaces one that solved."""
    lo, ro = (np.inf if _failed(plan.status) else float(plan.objective_value) + plan.dhw_breach_cost
              for plan in (left, right))
    if np.isfinite(ro) and (not np.isfinite(lo) or ro < lo - 1e-9):
        return right
    return left


def _lower_bound_start(bounds: list[tuple[float, float]]) -> np.ndarray:
    """The all-off plan, every step at its lower bound: zero where free, a forced-on pin's floor where one
    holds (D0-s3-02). Every other start buys energy, so a day whose optimum buys none (negative prices
    on a storage plant, a house the wood tank carries) is reached only if a descent finds it."""
    return np.array([low for low, _ in bounds], dtype=float)


def _space_only_starts(
    model: ThermalModel,
    state: ThermalState,
    target: float,
    initial_power: np.ndarray,
    reference_power: np.ndarray,
    prices: np.ndarray,
    bounds: list[tuple[float, float]],
    p_max: float,
    dt: float,
) -> list[np.ndarray]:
    """The space-only solve's multi-start set, the initial guess first.

    The smooth price-weighted guess, a bang-bang schedule that buys the
    cheapest steps first, the reference thermostat's own schedule, and the
    low-energy bang-bang seeds (R1-D0-01 and R7-D0-01 -- see the two
    fractions' comments for why the same-energy candidates all refine into
    one basin on arbitrage prices, and why 0.35x alone does not bracket the
    optimum's energy); the deep low-energy anchor is two-zone only, see its
    own comment for why the reach is deliberately this narrow. See
    ``_multi_start_minimize`` for why one guess is not enough.

    The seeds scale with the share of the reference the wood tank covers,
    so a tank covering it whole collapses them onto zero (D0-s2-01): the
    price-ranked seeds are therefore also drawn at the reference's own
    energy, and the all-off start brackets the set from below (D0-s3-02).
    Byte-identical starts are kept once: with no wood cover the
    reference-energy seeds are the scaled ones, and with whole cover the
    scaled seeds and the all-off start are one zero schedule, each copy of
    which would pay a full descent and polish to reach the same plan.
    """
    reference_kwh = float(np.sum(reference_power) * dt)
    covered = _wood_covered_share(model, state, reference_kwh, target)
    seed_power = reference_power * (1.0 - covered)
    energy = float(np.sum(seed_power) * dt)
    fractions = (_LOW_ENERGY_START_FRACTION,) + (
        (_DEEP_LOW_ENERGY_START_FRACTION,) if model.params.several_zones else ()
    )
    return _unique_starts([
        initial_power, _price_ranked_start(prices, energy, p_max, dt), seed_power,
        *(_price_ranked_start(prices, energy * f, p_max, dt) for f in fractions),
        *(_price_ranked_start(prices, reference_kwh * f, p_max, dt) for f in (1.0, *fractions)),
        _lower_bound_start(bounds)])


def _dhw_space_starts(guess: np.ndarray, init_base: np.ndarray, reference_power: np.ndarray,
                      headroom: np.ndarray, prices: np.ndarray, p_max: float, dt: float, two_zone: bool) -> list[np.ndarray]:
    """The DHW path's first space multi-start set, the guess first, each inside ``headroom``.

    The guess anchors bang-bang starts at 1.0x, 0.35x (R1-D0-01) and, two-zone only, 0.20x; half
    headroom sits beside them and the all-off plan is ``_lowest_arm``'s arm (D0-s3-02). The
    reference anchors 0.35x and 0.20x (D0-s1-01); without them two-zone days shipped 0.758, 0.231
    (winter) and 0.173 (flat) above them, and a single-zone away day 0.099 above the 0.35x.
    The guess stays: dropped, a priced-stops day at -8 degC shipped a worse first solve
    (``r11_two_descent_arm_scan.py``).
    """
    def ranked(energy_kwh: float) -> np.ndarray:
        return np.asarray(np.minimum(_price_ranked_start(prices, energy_kwh, p_max, dt), headroom), dtype=float)

    energy = float(np.sum(np.minimum(init_base, headroom)) * dt)
    ref_kwh = float(np.sum(np.minimum(reference_power[: len(headroom)], headroom)) * dt)
    return _unique_starts([
        guess, ranked(energy), headroom * 0.5, ranked(energy * _LOW_ENERGY_START_FRACTION),
        ranked(ref_kwh * _LOW_ENERGY_START_FRACTION),
        *((ranked(energy * _DEEP_LOW_ENERGY_START_FRACTION),) if two_zone else ()),
        ranked(ref_kwh * _DEEP_LOW_ENERGY_START_FRACTION)])


def _unique_starts(starts: list[np.ndarray]) -> list[np.ndarray]:
    """``starts`` with each byte-identical copy after the first dropped: a copy
    pays a full descent and polish to reach the plan its first copy reaches."""
    unique: dict[bytes, np.ndarray] = {}
    for start in starts:
        unique.setdefault(np.asarray(start, dtype=float).tobytes(), start)
    return list(unique.values())


def _price_ranked_start(
    prices: np.ndarray, energy_kwh: float, p_max: float, dt: float
) -> np.ndarray:
    """A bang-bang schedule that buys the cheapest steps first.

    This is the shape a cost-minimal plan takes when comfort is not binding,
    and it is structurally very different from the smooth price-weighted guess,
    which is what makes it useful as a second starting point.
    """
    schedule = np.zeros_like(prices, dtype=float)
    if energy_kwh <= 0 or p_max <= 0 or dt <= 0:
        return schedule
    remaining = float(energy_kwh)
    for idx in np.argsort(prices):
        if remaining <= 0:
            break
        take = min(p_max, remaining / dt)
        schedule[idx] = take
        remaining -= take * dt
    return schedule


def _capped_value(value: float, caps: Mapping[str, float], cap_key: str) -> float:
    """``value`` capped at ``caps[cap_key]`` when that store carries a cap."""
    cap = caps.get(cap_key)
    return min(value, cap) if cap is not None else value


# ---------------------------------------------------------------------------
# Compressor cycling and capacity tariff
# ---------------------------------------------------------------------------


# Below this a pump's modulation band is too narrow to grade a step by: a
# fixed-speed pump (min == max power) is either off or at its one power.
_MIN_MODULATION_BAND_KW = 0.1


def _power_fraction(power: float, params: ThermalParameters) -> float:
    """Where a planned power sits in the pump's modulation band, in [0, 1].

    The one normalisation the setpoint, displace and action sites share. Four
    inline copies floored a zero band at 0.1 kW, which on a fixed-speed pump
    read a full-power step as 0 and an idle one as -60, and the published one
    did not clip (R9 D12-s2-03). With no band to grade, a step is graded
    against the pump's one running power instead.
    """
    p_min = params.min_electrical_power
    p_max = params.max_electrical_power
    if p_max - p_min >= _MIN_MODULATION_BAND_KW:
        low, band = p_min, p_max - p_min
    elif p_max > 0:
        low, band = 0.0, p_max
    else:
        return 0.0
    return float(min(1.0, max(0.0, (power - low) / band)))


# ---------------------------------------------------------------------------
# Plan reason codes (item 16): the codes and which of them mean idle are the
# payload's vocabulary (``IDLE_REASONS``), because the settlement reads the
# same grouping to decide whether a step's reason can explain a metered draw.
# ---------------------------------------------------------------------------


def _padded(values: np.ndarray | None, n: int) -> np.ndarray:
    """``values`` as ``n`` floats, NaN past its end, so no comparison holds there."""
    out = np.full(n, np.nan)
    if values is not None:
        m = min(n, len(values))
        out[:m] = np.asarray(values[:m], dtype=float)
    return out


def idle_codes(
    n: int,
    power: np.ndarray,
    prices: np.ndarray | None,
    level: np.ndarray | None,
    floor: np.ndarray | None,
    surplus: np.ndarray | None,
    other: np.ndarray | None,
    caps: np.ndarray | None,
    threshold: float,
) -> list[str]:
    """The exact idle sub-code for each of steps ``0..n-1``, ``idle`` where none applies.

    Ranked, highest first. The other channel drawing, and a fuse cap that
    leaves no electrical room, are limits the plan did not choose. Waiting for
    solar and a price above every hour that ran are choices. Coasting is what
    is left when the temperature is simply above the floor.

    Whole-channel arrays, read once: a classifier calls this once per plan,
    not once per idle step, because each test reads the channel's runs or its
    dearest used price, which do not depend on the step.
    """
    if n <= 0:
        return []
    codes = np.full(n, REASON_IDLE, dtype=object)
    idx = np.arange(n)
    pw = np.asarray(power, dtype=float)
    # Coasting: the step's temperature is clear of the floor the plan was
    # holding. ``level`` has the initial state at index 0, so step i reads
    # index i + 1, clamped to the last sample.
    if level is not None and floor is not None and len(level):
        lv = np.asarray(level, dtype=float)
        codes[lv[np.minimum(idx + 1, len(lv) - 1)] > _padded(floor, n) + 0.15] = REASON_IDLE_COASTING
    # Dearer: the step costs more than every hour the channel actually ran.
    if prices is not None and len(pw):
        m = min(len(pw), len(prices))
        used = np.asarray(prices[:m], dtype=float)[pw[:m] > threshold]
        if used.size:
            codes[_padded(prices, n) > np.max(used)] = REASON_IDLE_DEARER
    # Solar: no surplus at the step, and surplus at a step before the
    # channel's next run (a run is any step not at or under the threshold).
    if surplus is not None:
        sp = _padded(surplus, n)
        runs = np.flatnonzero(~(pw <= threshold))
        sunny = np.flatnonzero(np.asarray(surplus, dtype=float) > 1e-6)
        nxt_run = np.append(runs, len(pw))[np.searchsorted(runs, idx, side="right")]
        nxt_sun = np.append(sunny, np.iinfo(np.int64).max)[np.searchsorted(sunny, idx, side="right")]
        codes[~(sp > 1e-6) & (nxt_sun < nxt_run)] = REASON_IDLE_SOLAR
    codes[_padded(caps, n) <= threshold] = REASON_IDLE_FUSE
    codes[_padded(other, n) > threshold] = REASON_IDLE_OTHER
    return list(codes.tolist())


def _idle_caps(caps: np.ndarray | None, floor: float | None) -> np.ndarray | None:
    """``caps`` as the idle classifiers read them: a cap under a clamped
    pump's ``floor`` leaves no level to run at, so it reads 0 (``idle_fuse``)."""
    under = runs.off_under_floor(None, caps, floor)
    return caps if under is None or caps is None else np.where(under, 0.0, caps)


def _heating_draws(
    power: np.ndarray, other: np.ndarray | None
) -> tuple[np.ndarray, np.ndarray | None]:
    """Both channels' draws as the classifiers read them: each on its own heating steps."""
    if other is None:
        return channel_heating_draw(power), None
    return channel_heating_draw(power, other), channel_heating_draw(other, power)


def classify_space_steps(
    power: np.ndarray,
    prices: np.ndarray,
    room_temps: np.ndarray,
    temp_min_bounds: np.ndarray,
    heat_loss_factors: np.ndarray,
    surplus: np.ndarray | None,
    n_steps: int,
    threshold: float = CHANNEL_ACTIVE_KW,
    *,
    idle: IdleContext | None = None,
    outlook: slot_drivers.WeatherOutlook = slot_drivers.WeatherOutlook(),
) -> list[str]:
    """Why each space-heating step is where it is.

    A slot may be cheapest-price, comfort-floor, weather pre-heat, terminal
    value, solar self-consumption or simply scheduled; the reason tells an
    unexpected slot from a bug.

    The classification is a post-hoc reading of the solved plan rather than
    something the solver emits, because the objective is a single scalar and
    there is no point in the LP at which one term "wins". Ranked, so the most
    specific explanation is the one reported. Of ``idle`` only ``other`` and
    ``caps`` are read: the rest are this function's own arguments.
    """
    reasons: list[str] = []
    if n_steps == 0:
        return reasons
    beside = idle or IdleContext()
    total = power if beside.other is None else power + beside.other
    power, other = _heating_draws(power, beside.other)
    cheap_cut, dearest = (float(np.percentile(prices, 35)), float(np.max(prices))) if len(prices) else (0.0, 0.0)
    harsher = slot_drivers.harsher_ahead(heat_loss_factors, outlook.outdoor, outlook.targets, n_steps, outlook.dt_hours)
    harsher &= slot_drivers.stores_heat(room_temps, n_steps)
    sunny = slot_drivers.solar_steps(surplus, total, n_steps)
    codes = idle_codes(
        n_steps, power, prices, room_temps, temp_min_bounds, surplus, other, beside.caps, threshold,
    )
    for i in range(n_steps):
        if power[i] <= threshold:
            reasons.append(codes[i])
            continue
        # Closest to a hard requirement wins: at or below the comfort floor,
        # the plan has no choice.
        room = room_temps[i + 1] if i + 1 < len(room_temps) else room_temps[-1]
        if room <= temp_min_bounds[i] + 0.15:
            reasons.append(REASON_COMFORT_FLOOR)
            continue
        if sunny[i]:
            reasons.append(REASON_SOLAR_SURPLUS)
            continue
        if i >= n_steps - max(1, int(0.08 * n_steps)):
            reasons.append(REASON_TERMINAL_VALUE)
            continue
        # Most nights are colder than the day before: a price below the day's explains such a step first.
        if harsher[i] and not prices[i] <= cheap_cut < dearest:
            reasons.append(REASON_PREHEAT_WEATHER)
            continue
        if prices[i] <= cheap_cut:
            reasons.append(REASON_CHEAP_PRICE)
            continue
        # Nothing more specific applies: an ordinary step keeping the house at
        # target. `preheat_weather` is reserved for the heat-loss branch above,
        # which is the only one that has actually looked at the weather.
        reasons.append(REASON_SCHEDULED)
    return reasons


class EndGap(NamedTuple):
    """The end's stored-heat settlement as the start's side reads it."""

    #: The house's end, within its caps.
    cost: float
    #: The same gap uncapped.
    held_over: float = 0.0


@dataclass(frozen=True)
class IdleContext:
    """The arrays an idle sub-code is read from, absent when the caller has none."""

    prices: np.ndarray | None = None
    level: np.ndarray | None = None
    floor: np.ndarray | None = None
    surplus: np.ndarray | None = None
    other: np.ndarray | None = None
    caps: np.ndarray | None = None


def _legionella_block(powered: np.ndarray, step: int | None) -> range:
    """The powered run holding ``step``: the run-up and hold are the cycle, so all carry its reason."""
    if step is None or not 0 <= step < len(powered) or not powered[step]:
        return range(0)
    off = np.flatnonzero(~np.asarray(powered, dtype=bool))
    return range(int(off[off < step].max(initial=-1)) + 1, int(off[off > step].min(initial=len(powered))))


def classify_dhw_steps(
    power: np.ndarray,
    in_window: np.ndarray,
    ready_temps: np.ndarray,
    legionella_step: int | None,
    n_steps: int,
    threshold: float = CHANNEL_ACTIVE_KW,
    idle: IdleContext | None = None,
) -> list[str]:
    """Why each hot-water step is where it is; idle steps take space heating's sub-codes."""
    ctx = idle or IdleContext()
    reasons: list[str] = []
    power, other = _heating_draws(power, ctx.other)
    codes = idle_codes(
        n_steps, power, ctx.prices, ctx.level, ctx.floor, ctx.surplus,
        other, ctx.caps, threshold,
    )
    legionella_block = _legionella_block(power[:n_steps] > threshold, legionella_step)
    for i in range(n_steps):
        if power[i] <= threshold:
            reasons.append(codes[i])
            continue
        if i in legionella_block:
            reasons.append(REASON_LEGIONELLA)
            continue
        if i < len(ready_temps) and ready_temps[i] > 0:
            reasons.append(REASON_DHW_READY)
            continue
        if i < len(in_window) and in_window[i]:
            reasons.append(REASON_DHW_WINDOW)
            continue
        reasons.append(REASON_DHW_PREHEAT)
    return reasons


# ---------------------------------------------------------------------------
# Manual plan override (pinning when the pump runs)
# ---------------------------------------------------------------------------
#
# A user who hand-arranges their day pins individual steps on or off. The pin
# arrays are floats — NaN means "leave it to the optimizer", 0 forces the step
# off, 1 forces it on — so a whole channel is a single array the solver bounds
# can be built from directly. See ``manual_plan.py`` for how they are produced.

#: How many times a manual plan may be repaired before its forced-off slots are
#: abandoned entirely. Each round costs a full solve, so this trades run time
#: against how precisely an unsafe plan can be salvaged.
_SAFETY_REPAIR_ROUNDS = 3

#: Reasons a pinned-on step keeps rather than being relabelled manual: they are
#: hard requirements it would have run for regardless of the pin.
_MANUAL_KEEP_REASONS = frozenset(
    {REASON_IDLE, REASON_COMFORT_FLOOR, REASON_LEGIONELLA}
)


def _apply_pins_to_bounds(
    bounds: list[tuple[float, float]],
    pins: np.ndarray | None,
    min_on_power: float,
) -> list[tuple[float, float]]:
    """Rewrite per-step solver bounds so pinned steps run or stay off.

    A forced-off step is clamped shut. A forced-on step has its *lower* bound
    raised to ``min_on_power`` so L-BFGS-B must actually run it, while its upper
    bound is left alone — the user pinned *when* the pump runs, not *how hard*,
    so the magnitude is still the optimizer's to choose. The lower bound is
    clamped to the existing upper bound because that upper bound can legitimately
    be zero (the other channel has taken all the capacity), and a lower bound
    above the upper bound makes the solve diverge.
    """
    if pins is None:
        return bounds
    out = list(bounds)
    for i in range(min(len(out), len(pins))):
        pin = float(pins[i])
        if _pin_is_free(pin):
            continue
        _low, high = out[i]
        if pin >= 0.5:
            out[i] = (min(min_on_power, high), high)
        else:
            out[i] = (0.0, 0.0)
    return out


def _mark_blocked_reasons(reasons: list[str], blocked: bool) -> list[str]:
    """Relabel a mode-blocked channel's empty steps from ``idle``.

    Only the empty ones, and only a channel the mode actually blocked. A
    blocked channel should be empty everywhere — the suppression is enforced
    at the bounds and, for hot water, again as a hard zeroing — so anything
    still carrying power here is a bug, and painting it ``pump_mode`` would
    hide the bug behind a plausible label. Leaving it as whatever the
    classifier said keeps the contradiction visible.
    """
    if not blocked:
        return reasons
    return [
        REASON_PUMP_MODE if reason in IDLE_REASONS else reason
        for reason in reasons
    ]


def _dhw_reason_list(
    h: _Horizon,
    space_power: np.ndarray,
    dhw_power: np.ndarray | None,
    dhw_temps: np.ndarray | None,
    in_window: np.ndarray | None,
    ready: np.ndarray | None,
    legionella_step: int | None,
    floors: np.ndarray | None,
    surplus: np.ndarray | None,
    caps: np.ndarray | None,
) -> list[str]:
    """Hot-water reasons for a result, including when the caller has no windows.

    Any result carrying hot-water power publishes a reason; idle steps get the
    sub-codes even with no demand windows to pass.
    """
    if dhw_power is None:
        return []
    n = h.n_steps
    window = in_window if in_window is not None else np.zeros(n, dtype=bool)
    ready_arr = ready if ready is not None else np.zeros(n)
    return _mark_blocked_reasons(
        _mark_manual_reasons(
            mark_cap_reasons(classify_dhw_steps(
                dhw_power, window, ready_arr, legionella_step, n,
                idle=IdleContext(prices=h.prices, level=dhw_temps, floor=floors, surplus=surplus, other=space_power, caps=caps),
            ), h.power_caps_reasons),
            h.dhw_pins,
        ),
        h.dhw_blocked,
    )


def _mark_manual_reasons(
    reasons: list[str], pins: np.ndarray | None
) -> list[str]:
    """Relabel steps the manual plan forced on, unless a hard reason applies.

    A forced-on step that would have run anyway — because it is at the comfort
    floor or is the legionella cycle — keeps that more specific reason; every
    other running forced-on step is attributed to the manual plan.
    """
    if pins is None:
        return reasons
    out = list(reasons)
    for i in range(min(len(out), len(pins))):
        pin = float(pins[i])
        if _pin_is_free(pin) or pin < 0.5:
            continue
        if out[i] not in _MANUAL_KEEP_REASONS:
            out[i] = REASON_MANUAL
    return out


@dataclass
class OptimizationResult:
    """Result of the MPC optimization."""

    power_schedule: list[float]  # kW electrical per time step (space heating)
    room_temp_trajectory: list[float]  # °C predicted avg room temp
    slab_temp_trajectory: list[float]  # °C predicted slab temp
    timestamps: list[datetime]  # timestamp for each step
    prices: list[float]  # electricity price per step
    predicted_cost: float  # total cost in currency units
    baseline_cost: float  # cost with constant-temp strategy
    predicted_savings: float  # savings vs baseline
    savings_percentage: float | None  # percent, not a fraction; ``ledger.savings_pct``
    optimal_setpoints: list[float]  # recommended setpoints per step
    status: str  # optimization status
    solve_time_ms: float = 0.0
    # Cost of restoring heat the plan left unstored at the end of the horizon.
    # Excluded from predicted_cost (which is what will actually be spent in the
    # window) but charged against the savings so borrowed heat is not counted
    # as a saving.
    deferred_energy_cost: float = 0.0
    # Per heat source, its planned fuel over the horizon (``_planned_fuel_sek``):
    # charged against the savings, never part of predicted_cost.
    fuel_cost: dict[str, float] = field(default_factory=dict)

    # Outdoor temperature actually used for each step, so consumers can plot
    # the plan against the weather it was made for.
    outdoor_temps: list[float] = field(default_factory=list)

    displace_schedule: list[float] = field(default_factory=list)
    heat_pump_on_schedule: list[bool] = field(default_factory=list)

    # The planned buffer-tank temperature, one entry per step boundary. Empty
    # only on a single-zone install without a throttling mixing valve, where
    # the model does not advance the buffer tank. It is the only view anyone --
    # a sensor, the card, a test -- has of whether the plan moves the tank.
    buffer_temp_trajectory: list[float] = field(default_factory=list)
    # The valve target the plan wants at each step, fully resolved. Non-empty
    # only in smart_write mode when a hold schedule beat the fixed target on
    # the objective: low between charging and the price peak so the tank keeps
    # its heat, back to the working target through the peak. The actuator
    # writes the current step's entry each cycle.
    valve_target_schedule: list[float] = field(default_factory=list)
    # The planned wood-tank temperature, one entry per step boundary. Empty
    # unless the two-tank topology is modelled (issue #40) — mirrors
    # buffer_temp_trajectory as the only external view of the wood store.
    wood_temp_trajectory: list[float] = field(default_factory=list)
    # The achieved objective value of this plan, for candidate comparison --
    # two solves under different valve schedules are two controls priced by
    # the same physics, so the smaller wins. NaN when a solve failed. At most
    # each descent arm's alone on a solve ``_first_solve_branches`` admits (the
    # hold candidate keeps it); elsewhere, each stage call's lower descent.
    objective_value: float = float("nan")
    # The walk's hot-water shortfall, money (``hot_water_breach_cost``): ranked beside
    # ``objective_value`` by ``_better_objective``, never in it; zero off a hot-water solve.
    dhw_breach_cost: float = 0.0
    # The space plan the ordinary arms shipped where ``_served_arm`` replaced it: the cap repair's start
    # (``dhw_charges.cap_round``). ``None`` where they made this plan.
    unpriced_space: np.ndarray | None = None
    # On a combi store, the steps whose heat the full store refused, already taken off this plan
    # (``_unrefused``): the cap repair lowers their ceilings. ``None`` elsewhere.
    full_steps: np.ndarray | None = None
    # Two-zone trajectories
    upper_temp_trajectory: list[float] = field(default_factory=list)
    lower_temp_trajectory: list[float] = field(default_factory=list)
    #: Each zone group's air by its id, in the groups' order; empty without groups.
    zone_temps: dict[str, list[float]] = field(default_factory=dict)
    #: The priced second source (#4001): its planned kW per step and the fuel
    #: it costs over the horizon, money, never in ``predicted_cost``; both
    #: ``None`` without a source.
    source_kw_schedule: list[float] | None = None
    source_fuel_cost: float | None = None
    solar_gain_trajectory: list[float] = field(default_factory=list)
    upper_setpoints: list[float] = field(default_factory=list)
    lower_setpoints: list[float] = field(default_factory=list)

    dhw_power_schedule: list[float] = field(default_factory=list)
    # Thermostat-baseline electrical kW per step (space + DHW). Settlement
    # reads the current step; must be a pickle-safe list for the process route.
    baseline_power_schedule: list[float] = field(default_factory=list)
    # Per step, the savings settlement's readings, keyed as the ledger's
    # ``SETTLEMENT_KEYS``; the current action carries the step's
    # (R10-SAV-COMFORT; ``_settlement_schedule``, ``_settlement_at``).
    settlement_schedule: list[CurrentAction] = field(default_factory=list)
    dhw_temp_trajectory: list[float] = field(default_factory=list)
    dhw_heating_cost: float = 0.0
    #: ``heat_energy.combi_dhw_fraction`` of this solve; ``None`` off a combi store.
    combi_dhw_fraction: float | None = None
    #: Per step, the COP the plan priced each channel's heat at (``heat_price``; #4167); empty without one.
    space_cop: list[float] = field(default_factory=list)
    dhw_cop: list[float] = field(default_factory=list)

    predictive_info: dict[str, Any] = field(default_factory=dict)

    # --- Plan reason codes (item 16) -----------------------------------
    #: Per-step explanation of why the plan does what it does.
    space_reasons: list[str] = field(default_factory=list)
    dhw_reasons: list[str] = field(default_factory=list)
    #: Driver code -> one signed weight per step, percent of that step's push
    #: towards running (``slot_drivers.space_drivers``; R10-WHY-NOW-WIDGET).
    space_drivers: dict[str, list[float]] = field(default_factory=dict)

    # --- Price provenance (item 7) -------------------------------------
    #: True where the price came from the published market data, False where
    #: it came from the learned diurnal prior. A plan that looks identical
    #: whether or not it rests on real prices cannot be audited.
    price_known: list[bool] = field(default_factory=list)

    # --- Capacity tariff and cycling (items 8, 10) ---------------------
    #: Peak the plan would set, in kW at the house connection.
    projected_peak_kw: float = 0.0
    #: Cost of that peak above what the month has already committed to.
    peak_cost: float = 0.0
    compressor_starts: int = 0

    # --- PV self-consumption (item 9) ----------------------------------
    #: Forecast surplus (production minus baseline load) per step, kW.
    pv_surplus: list[float] = field(default_factory=list)
    #: The export price this solve charged covered energy at.
    pv_export_price: float = 0.0
    #: Heat pump energy served from surplus rather than imported, kWh.
    pv_self_consumed_kwh: float = 0.0

    # --- Manual plan override ------------------------------------------
    #: True when a manual plan pinned any step in this solve.
    manual_pins_active: bool = False
    #: Steps whose forced-off pin had to be released for safety (comfort floor,
    #: tank minimum or legionella), so the UI can show where the plan yielded.
    manual_released_space: list[int] = field(default_factory=list)
    manual_released_dhw: list[int] = field(default_factory=list)

    # --- Heat pump operating mode (v5.3.0) ------------------------------
    #: True when the pump's observed mode made this channel unplannable for
    #: the whole horizon. Unlike a manual pin these are never released for
    #: safety: releasing them would put back power the hardware refuses to
    #: draw, so the plan would report heat that cannot arrive. The channel's
    #: floor is left unmet and *visible* instead.
    #:
    #: Also mirrored into ``predictive_info`` when true, because that is the
    #: dict the coordinator actually publishes; a field only the solver could
    #: see would make "the plan is empty and nothing says why" a supported
    #: outcome. Only when true, so a plan with no mode entity carries no new
    #: keys at all.
    mode_blocked_space: bool = False
    mode_blocked_dhw: bool = False
    #: ``p_min`` when this solve projected unrealizable levels (#1955).
    #: Absent (None) keeps ``step_duty``'s duty-cycle reading. Not a
    #: caller argument: the plan carries the floor it was solved under.
    duty_floor_kw: float | None = None
    #: ``draw_range.SolveBand.as_dict()`` of the band this plan was solved
    #: on, stamped by the coordinator; empty means the hub's configured band.
    #: The arbiter maps the plan's steps by it (R10-COP-GATE part D).
    solve_band: dict[str, Any] = field(default_factory=dict)

    def zone_trajectories(self, two_zone: bool) -> tuple[list[float], list[float]] | None:
        """The (upper, lower) floor trajectories, or None on one zone.

        The one answer to "does this plan have floors" (D12-s1-01): the
        model's flag, not the lists alone, because a single-zone solve
        fills both lists with the room's trajectory. ``two_zone`` is the
        model's ``two_zone_enabled``; a two-zone plan missing either list
        has no floors to show either, and neither does one of zone groups.
        """
        if self.zone_temps or not (two_zone and self.upper_temp_trajectory and self.lower_temp_trajectory):
            return None
        return self.upper_temp_trajectory, self.lower_temp_trajectory

    def sensor_trajectory(self, two_zone: bool) -> list[float]:
        """The trajectory the indoor sensor reads (#2238 P3's one owner).

        In two-zone mode the sensor sits on the upper floor, so its
        trajectory is the upper one when the plan carries its floors;
        otherwise the room's. With zone groups it is the first group's.
        """
        if self.zone_temps:
            return next(iter(self.zone_temps.values()))
        zones = self.zone_trajectories(two_zone)
        return zones[0] if zones is not None else self.room_temp_trajectory


#: Currency per start a clamped install plans at when it prices no start
#: (owner ruling Q2, R11-OUTSIDE-HONEST-STARTS-RUNS-P3). A clamped plan is
#: committed to whole runs, and at no start price nothing stops that commit
#: from shipping more starts than the duty-cycle plan it replaced; this is the
#: smallest value on the ``defaults`` ladder of
#: ``dev/audit/harnesses/r11_honest_starts_runs.py`` that returns both
#: regressed rows to their start count before that commit, without lowering the
#: lowest room. A configured price above zero is used as configured.
CLAMPED_DEFAULT_START_PRICE: float = 0.1


@dataclass
class OptimizationConfig:
    """Configuration for the optimizer."""

    target_temp: float = 21.0
    min_temp: float = 19.0
    max_temp: float = 23.0
    comfort_temp_day: float = 21.0
    comfort_temp_night: float = 19.5
    day_start_hour: int = 7
    day_end_hour: int = 22
    comfort_temp_day_weekend: float | None = None
    comfort_temp_night_weekend: float | None = None
    day_start_hour_weekend: int | None = None
    day_end_hour_weekend: int | None = None
    holiday_comfort_day: float | None = None
    holiday_comfort_night: float | None = None
    holiday_day_start_hour: int | None = None
    holiday_day_end_hour: int | None = None
    holiday_dates: frozenset[date] = field(default_factory=frozenset)
    unwidened_min_temp: float | None = None  # °C before solve_bands widening; None: unwidened
    #: The comfort fields in force before ``away_until`` (``away.solve_bands``); None: no return in the plan.
    away_until: datetime | None = None
    away_band: Mapping[str, Any] = field(default_factory=dict)
    zones: tuple[ZoneComfort, ...] = ()  # the stored groups' own figures; empty: the house is all there is
    zone_bands: tuple[dict[str, float], ...] = ()  # solve_bands' fields per group; empty: none applied
    zone_shift_c: float = 0.0  # °C a degree tile moves every group's own targets

    horizon_hours: float = 24.0
    time_step_minutes: float = 15.0
    price_weight: float = 1.0
    comfort_weight: float = 5.0

    # --- Compressor cycling (item 10) ---------------------------------
    # Every compressor start has real costs: oil dilution and wear, the loss
    # while the system re-establishes steady state, and on some units a
    # defrost penalty.
    #
    # Priced as the plan's start count (``runs.start_count``) on candidates
    # committed to runs after a relaxed solve (``_commit_runs``), rather than
    # as a minimum-runtime constraint: that would make it a MILP, which is not
    # affordable inside a 30-second Home Assistant update on the hardware
    # this usually runs on.
    #: Currency the user configured for one compressor start; every solve
    #: prices ``start_price``, which reads it.
    #: Mirrors ``const.DEFAULT_CYCLING_COST`` rather than restating it, so the
    #: objective a harness builds directly is the objective that ships. The two
    #: had silently drifted apart once before, which meant the tests were
    #: measuring a slightly different optimizer from the integration.
    cycling_cost: float = DEFAULT_CYCLING_COST
    #: Per direction (hot water to heating, heating to hot water): the learned
    #: probability that a duty switch stops the compressor, the seconds it then
    #: stays off, and whether its latch is off (priced, moving no leg). Zeros
    #: price nothing and leave every plan as it was; ``duty_legs`` owns them.
    duty_switch_stop_probability: tuple[float, float] = (0.0, 0.0)
    duty_switch_off_seconds: tuple[float, float] = (0.0, 0.0)
    duty_switch_unlatched: tuple[bool, bool] = (False, False)
    #: The minimum mode legs (``duty_legs.LegRule``), minutes, 0 off, the
    #: leg code the pump is in as the solve starts, whether it is stopped, and the approach.
    mode_leg_heat_min_minutes: float = 0.0
    mode_leg_dhw_min_minutes: float = 0.0
    duty_leg_before: int = 0
    duty_leg_stopped: bool = False
    dhw_approach_minutes: float = 0.0

    # --- Capacity tariff (item 8) --------------------------------------
    #: Currency per kW of new monthly peak, already divided by the number of
    #: peaks the DSO averages. Zero disables the term entirely.
    peak_price_per_kw: float = 0.0
    #: The level above which a new peak would raise the bill, in kW.
    peak_threshold_kw: float = 0.0
    peak_window_minutes: int = 60
    #: How many of the month's highest peaks the DSO averages for the bill.
    peak_count: int = 3
    #: The averaged peaks fall on different days (#1512): a plan day
    #: contributes its highest window only.
    peak_distinct_days: bool = True
    #: Today's already-billed (ordinal, kW) peak under distinct_days (#4663).
    peak_today: tuple[int, float] | None = None
    #: Whole-house load excluding the heat pump, per step, in kW.
    baseline_load_kw: Any = None

    # --- PV self-consumption (item 9) -----------------------------------
    #: What an exported kWh earns, in the currency of the import price. With
    #: forecast surplus available, consumption up to it is priced at this
    #: rather than at the import price; see `_energy_cost_fn` below.
    pv_export_price: float = 0.0

    # --- Effekttariff masks (#13) --------------------------------------
    #: Months the capacity tariff applies in at all; empty = every month.
    peak_months: Any = frozenset()
    #: Peak-hour windows (dhw_schedule ``Window`` tuples); empty = always.
    peak_hours: Any = ()
    peak_weekdays_only: bool = False
    #: What an off-peak window's kW counts at; 1.0 = the flat model.
    peak_offpeak_factor: float = 1.0

    # --- Risk-adjusted unknown-horizon pricing (#34) --------------------
    #: Premium multiplier on the prior's per-step dispersion. Zero prices
    #: prior-filled steps at the mean, exactly as before.
    price_risk_lambda: float = DEFAULT_PRICE_RISK_LAMBDA

    #: Project a planned level in ``(0, p_min)`` up to ``p_min`` (#1955).
    #: Default off: a direct config and a fully metered install keep the
    #: duty-cycle bounds, so their plans stay byte-identical.
    clamp_planned_levels: bool = False
    #: The entry lets the arbiter command the pump's duty: a both step runs only the legs it serves (#4655).
    serves_duty_legs: bool = False

    @property
    def start_price(self) -> float:
        """Currency one planned compressor start costs: what every solve prices.

        The configured ``cycling_cost``, except on a clamped install that
        prices no start, which plans at :data:`CLAMPED_DEFAULT_START_PRICE`.
        """
        if self.clamp_planned_levels and not self.cycling_cost > 0:
            return CLAMPED_DEFAULT_START_PRICE
        return self.cycling_cost

    @property
    def n_steps(self) -> int:
        """Number of optimization steps."""
        return int(self.horizon_hours * 60 / self.time_step_minutes)

    @property
    def dt_hours(self) -> float:
        """Time step in hours."""
        return self.time_step_minutes / 60.0

    @classmethod
    def from_mapping(cls, config: Mapping[str, Any]) -> "OptimizationConfig":
        """Build from the entry's configuration, through its one parse."""
        cfg = EntryConfig.from_mapping(config)
        return cls(
            target_temp=cfg.target_temperature,
            min_temp=cfg.min_temperature,
            max_temp=cfg.max_temperature,
            comfort_temp_day=cfg.comfort_temp_day,
            comfort_temp_night=cfg.comfort_temp_night,
            day_start_hour=cfg.day_start_hour,
            day_end_hour=cfg.day_end_hour,
            comfort_temp_day_weekend=cfg.comfort_temp_day_weekend,
            comfort_temp_night_weekend=cfg.comfort_temp_night_weekend,
            day_start_hour_weekend=cfg.day_start_hour_weekend,
            day_end_hour_weekend=cfg.day_end_hour_weekend,
            holiday_comfort_day=cfg.holiday_comfort_temp_day,
            holiday_comfort_night=cfg.holiday_comfort_temp_night,
            holiday_day_start_hour=cfg.holiday_day_start_hour,
            holiday_day_end_hour=cfg.holiday_day_end_hour,
            price_weight=cfg.price_weight,
            comfort_weight=cfg.comfort_weight,
            clamp_planned_levels=levels_clamped(cfg),
            serves_duty_legs=cfg.pump_duty_mode == PUMP_DUTY_MODES[2],
            zones=zone_comforts(cfg.zone_groups),
        )

    def _comfort_pair(
        self, when: datetime | None
    ) -> tuple[float, float, int, int]:
        day, night = self.comfort_temp_day, self.comfort_temp_night
        start, end = self.day_start_hour, self.day_end_hour
        # A holiday profile wins over a weekend one; each unset field keeps the everyday value.
        if when is not None and when.date() in self.holiday_dates:
            o_day, o_night, o_start, o_end = (
                self.holiday_comfort_day, self.holiday_comfort_night,
                self.holiday_day_start_hour, self.holiday_day_end_hour)
        elif when is not None and when.weekday() >= 5:
            o_day, o_night, o_start, o_end = (
                self.comfort_temp_day_weekend, self.comfort_temp_night_weekend,
                self.day_start_hour_weekend, self.day_end_hour_weekend)
        else:
            return day, night, start, end
        return (day if o_day is None else o_day, night if o_night is None else o_night,
                start if o_start is None else o_start, end if o_end is None else o_end)

    def in_force_at(self, when: datetime | None) -> "OptimizationConfig":
        """The configuration a step at ``when`` is planned with: set back until ``away_until``."""
        if self.away_until is None or when is None or when.timestamp() >= self.away_until.timestamp():
            return self
        return replace(self, **self.away_band, away_until=None)

    def get_comfort_temp(
        self, hour: float, when: datetime | None = None
    ) -> float:
        """Get comfort temperature for a given hour of day."""
        day, night, start, end = self._comfort_pair(when)
        if start <= hour < end:
            return day
        return night

    def get_temp_bounds(
        self, hour: float, when: datetime | None = None
    ) -> tuple[float, float]:
        """Get temperature bounds for a given hour; a holiday setback below the floor wins."""
        _day, _night, start, end = self._comfort_pair(when)
        day = start <= hour < end
        floor = self.min_temp if day else self.min_temp - 0.5
        if not day and self.unwidened_min_temp is not None:  # widened night floor stops at 15 C (#4430)
            floor = max(floor, min(ECONOMY_ABSOLUTE_FLOOR, self.unwidened_min_temp - 0.5))
        return (floor if (setback := self.holiday_setback(hour, when)) is None else min(floor, setback), self.max_temp)

    def holiday_setback(self, hour: float, when: datetime | None) -> float | None:
        """The saved holiday target for ``hour``'s period on a holiday date, else None."""
        if when is None or when.date() not in self.holiday_dates:
            return None
        _day, _night, start, end = self._comfort_pair(when)
        return self.holiday_comfort_day if start <= hour < end else self.holiday_comfort_night

    def baseline_load_array(self, n_steps: int) -> np.ndarray:
        """Per-step whole-house baseline load, padded or truncated to fit."""
        if self.baseline_load_kw is None:
            return np.zeros(n_steps, dtype=float)
        values = np.asarray(self.baseline_load_kw, dtype=float).ravel()
        if values.size == 0:
            return np.zeros(n_steps, dtype=float)
        if values.size >= n_steps:
            return values[:n_steps]
        return np.concatenate(
            [values, np.full(n_steps - values.size, float(values[-1]))]
        )


def _solver_status(
    result: Any, objective: Callable[..., float], initial_guess: np.ndarray
) -> str:
    """Classify a SciPy result, tolerating benign line-search aborts.

    L-BFGS-B reports ABNORMAL_TERMINATION_IN_LNSRCH whenever the line search
    cannot make further progress. On a flat price curve the cost surface is
    genuinely degenerate along the arbitrage direction, so this fires routinely
    even though the returned point is perfectly good. Surfacing that to the
    user as "suboptimal" is misleading, so only call it suboptimal when the
    solver actually failed to improve on the starting point.
    """
    if result.success:
        return "optimal"
    try:
        if objective(result.x) <= objective(initial_guess):
            return "optimal"
    except Exception:  # pragma: no cover - defensive
        _LOGGER.debug("Solver status comparison raised", exc_info=True)
    return f"suboptimal ({result.message})"


@dataclass(frozen=True)
class _Horizon:
    """Everything about one solve that both optimization paths need.

    One place to add a per-solve input, so the two paths' objectives read the same ones.
    Frozen because nothing downstream should be rewriting the horizon it was
    handed; a path that wants a variation makes its own.
    """

    initial_state: ThermalState
    #: The prices the objective weighs: the input plus the risk premium
    #: ``_stash_price_horizon`` adds on guessed steps (#34). Never a money
    #: figure: those read ``money_prices``.
    prices: np.ndarray
    outdoor_temps: np.ndarray
    wind_speeds: np.ndarray
    precipitation: np.ndarray
    solar_radiation: np.ndarray
    start_time: datetime
    n_steps: int
    dt: float
    comfort_targets: np.ndarray
    temp_min_bounds: np.ndarray
    temp_max_bounds: np.ndarray
    step_hours: np.ndarray
    solar_gains: np.ndarray
    heat_loss_factors: np.ndarray
    forecast: dict[str, Any]
    t_start: float
    #: Optional per-step manual pins, one array per channel, or ``None`` when
    #: that channel is fully automatic. Encoding: NaN free, 0 off, 1 on.
    space_pins: np.ndarray | None = None
    dhw_pins: np.ndarray | None = None
    #: Weekday lookup for weekly DHW windows (#3), n+1 entries (entry i is
    #: the weekday of the step before step i), or None on a flat spec.
    step_weekdays: np.ndarray | None = None
    #: Parallel to ``step_weekdays``: True when that step's date is a
    #: holiday-profile day. None when no holiday calendar is on.
    holiday_flags: np.ndarray | None = None
    #: Optional per-step ceiling on space-heating power, kW. The pin encoding
    #: can force a step on or off but cannot say "at most this much", which is
    #: what the buffer tank's hard temperature cap needs: the tighten-and-
    #: re-solve loop in ``optimize`` lowers entries here at steps that charged
    #: a full tank. ``None`` means the nameplate maximum everywhere.
    power_caps: np.ndarray | None = None
    #: Optional per-step *total electrical* ceiling, kW — the fuse guard and
    #: shadow solves (item 3). ``power_caps`` above bounds space heating
    #: alone; this one bounds space **plus** hot water, so the DHW planner
    #: and ``solve_space`` both have to respect it. Already clipped to ≥ 0
    #: and padded to ``n_steps``. ``None`` means uncapped.
    power_caps_extra: np.ndarray | None = None
    power_caps_reasons: np.ndarray | None = None
    #: Optional per-step forecast of free thermal input, kW — a wood furnace
    #: burn (item 28). Both objectives and the savings baseline simulate with
    #: it, so the plan defers electric heat the furnace is already providing
    #: and the reference thermostat is granted the same free heat rather than
    #: booking it as savings. ``None`` means none.
    external_heat_kw: np.ndarray | None = None
    room_heat_kw: np.ndarray | None = None
    #: The priced source and its cost per kWh of heat per step
    #: (``valve_store.priced_source``, #4001); ``None`` off.
    second_source: SecondSource | None = None
    source_cost: np.ndarray | None = None
    #: Per heat source, its fuel cost per kWh of heat (``ForecastSeries``).
    fuel_sek_per_kwh: Mapping[str, float | None] | None = None
    #: Optional per-step mixing-valve target schedule, fully resolved. Only
    #: the objectives simulate with it — the savings baseline is a thermostat
    #: and a thermostat does not schedule a valve. ``None`` means the static
    #: configured target, which is byte-for-byte the previous behaviour.
    valve_targets: np.ndarray | None = None
    #: Optional forecast relative humidity per step (#21), for the defrost
    #: derate; NaN marks unknown steps. ``None`` falls back to the single
    #: ambient value, which is byte-for-byte the previous behaviour.
    humidity: np.ndarray | None = None
    #: The observed operating mode has made a channel undeliverable for the
    #: whole horizon (v5.3.0). Carried rather than derived so the reason
    #: codes can say *why* a channel is empty; the actual suppression is
    #: already in ``power_caps`` (space) and the DHW forced-off mask.
    space_blocked: bool = False
    dhw_blocked: bool = False
    #: #1910 (SW-1): steps inside a quiet Off window — no space heat and no
    #: hot-water charge there (decision D1). Space rides a deliberate,
    #: unfloored zero entry in the caps array; hot water enters the planner's
    #: forced-off door, the same one manual pins and a blocked mode use, so
    #: the energy those steps would have carried is re-bought in the steps
    #: that remain (pre-heating) rather than deleted. ``None`` is
    #: byte-for-byte the previous behaviour.
    off_steps: np.ndarray | None = None
    #: #1910: the resolved quiet-window action per step (0 none, 1 silent,
    #: 2 off), carried for publication only — the caps and the mask above
    #: are what the solve itself reads. ``None`` when no window is in force.
    quiet_actions: np.ndarray | None = None
    #: Extra L-BFGS-B starting points for a cap-tightened re-solve (#234).
    #: Prepended ahead of the usual candidates so the solver can escape the
    #: kink at a lowered ceiling instead of re-descending onto it.
    extra_starts: tuple[np.ndarray, ...] | None = None
    #: What ``slot_drivers`` reads and the solve does not (R10-WHY-NOW-WIDGET):
    #: the comfort floor before the mold guard, the mold floor padded to the
    #: horizon, and the floor the away setback and holiday profile took off.
    #: ``room_lifts`` is the part of ``temp_min_bounds`` the room lift raised (#3616).
    comfort_floors: np.ndarray | None = None
    mold_floors: np.ndarray | None = None
    away_floor_drops: np.ndarray | None = None
    room_lifts: np.ndarray | None = None
    #: The input prices before the risk premium, what a bill pays (D2-s3-01).
    #: ``None`` means ``prices`` carries no premium.
    raw_prices: np.ndarray | None = None

    @property
    def money_prices(self) -> np.ndarray:
        """The prices every published money figure is booked on: the input's.

        The premium is a solver preference, not a price anyone pays, so it
        stays in the objective and out of the plan's cost, the reference's,
        the settlement and the published price series.
        """
        return self.prices if self.raw_prices is None else self.raw_prices
    compressor_running: bool = False
    branch_descents: bool = False
    #: The space plan a cap repair's round starts the serving arm alone from (``_shipped_arm``).
    serve_from: np.ndarray | None = None

    @property
    def timestamps(self) -> list[datetime]:
        return utc_step_starts(self.start_time, self.n_steps, timedelta(hours=self.dt))


@dataclass(frozen=True, kw_only=True)
class ForecastSeries:
    """The per-step series one solve plans against, each named (#1736).

    Most are same-shape float arrays, so the positional signature they used
    to travel in would have taken a transposition silently. ``None`` keeps
    each one's neutral default: no wind, rain, sun, surplus, free heat or
    price dispersion, every price published, the ambient humidity.
    """

    prices: np.ndarray
    outdoor_temps: np.ndarray
    wind_speeds: np.ndarray | None = None
    precipitation: np.ndarray | None = None
    solar_radiation: np.ndarray | None = None
    price_known: np.ndarray | None = None
    pv_surplus: np.ndarray | None = None
    price_sigma: np.ndarray | None = None
    humidity: np.ndarray | None = None
    external_heat_kw: np.ndarray | None = None
    room_heat_kw: np.ndarray | None = None
    #: A priced second heat source (R11-OUTSIDE-HYBRID-SOURCE-P2, #4001,
    #: Markus8510) and its fuel cost per step, money per kWh of heat. The
    #: source is planned only with a cost; ``None`` is off.
    second_source: SecondSource | None = None
    source_cost: np.ndarray | None = None
    #: Per heat source besides the pump and the priced one (``source_cost``),
    #: its fuel cost per kWh of heat, which the saving subtracts (owner ruling,
    #: 2026-12-02) and the objective never weighs; a source absent or ``None``
    #: adds none. ``wood_fuel.WOOD_SOURCE`` is wood's, ``external_heat_kw`` its heat.
    fuel_sek_per_kwh: Mapping[str, float | None] | None = None


def _planned_fuel_sek(h: _Horizon, source_kw: np.ndarray | None = None) -> dict[str, float]:
    """Each priced source's fuel over the horizon: its cost per kWh times the
    heat it is planned to deliver, the series the kernel saw. One entry per
    supplier in ``heat_kw``; a supplier registers its planned heat there."""
    heat_kw: dict[str, np.ndarray | None] = {WOOD_SOURCE: h.external_heat_kw, HYBRID_SOURCE: source_kw}
    costs = {**(h.fuel_sek_per_kwh or {}), **({} if (sc := getattr(h, "source_cost", None)) is None else {HYBRID_SOURCE: sc})}
    return {
        source: source_planned_sek(cost, heat, h.dt) if (heat := heat_kw[source]) is not None else 0.0
        for source, cost in costs.items()
        if cost is not None and source in heat_kw
    }


@dataclass(frozen=True, kw_only=True)
class SolveLimits:
    """What bounds one solve beyond its configuration: the manual pins, the
    electrical ceiling, the comfort floor's two adjustments and the pump's
    blocked channels. The defaults bound nothing."""

    space_pins: np.ndarray | None = None
    dhw_pins: np.ndarray | None = None
    power_caps_extra: np.ndarray | None = None
    power_caps_reasons: np.ndarray | None = None
    min_temp_margins: np.ndarray | None = None
    min_temp_floors: np.ndarray | None = None
    space_blocked: bool = False
    dhw_blocked: bool = False
    off_steps: np.ndarray | None = None
    quiet_actions: np.ndarray | None = None
    #: The configured floor less the one the away setback solves against, °C,
    #: for the steps it is in force; None when it is in force at none. Read by the why-now drivers
    #: only: the setback itself is already in the configuration's bounds.
    away_floor_drop_c: float | None = None
    #: The room lift per step, °C (``rooms.floor_limits``); None when no step
    #: is lifted. Read for attribution only: the lift is already in
    #: ``min_temp_margins``. ``zone_lifts`` is each zone group's own, ``[K, n]``
    #: °C, on top of ``min_temp_margins``.
    room_lifts: np.ndarray | None = None
    zone_lifts: np.ndarray | None = None


@dataclass(frozen=True, kw_only=True)
class SolveInputs:
    """Everything ``HeatPumpOptimizer.optimize`` plans from besides its own
    model and configuration, built once per solve and never written."""

    state: ThermalState
    forecast: ForecastSeries
    start_time: datetime | None = None
    limits: SolveLimits = field(default_factory=SolveLimits)
    #: #2257: plan from the house as a thermostat holding this solve's own
    #: schedule would have it (``_held_reference``), not as measured, so the
    #: cost carries no one-off coast or heat-up. The what-if's steady pair.
    held_start: bool = False
    #: The compressor runs at solve time: a run that continues from it is no
    #: start, in the start term and in the published count alike.
    compressor_running: bool = False
    approach: runs.Approach | None = None  # a run's learned first steps, read as received draw


def _horizon_weather(series: ForecastSeries, n_steps: int) -> WeatherSeries:
    """A forecast's weather as one solve reads it, ``n_steps`` long: calm, dry
    and dark where a series is missing, the rest cut to the horizon."""
    wind_speeds, precipitation, solar_radiation = weather_or_calm(
        n_steps, series.wind_speeds, series.precipitation, series.solar_radiation
    )
    # Forecast humidity (#21), normalised to horizon length; short series pad
    # with NaN, which the model reads as "unknown, use the ambient value" —
    # never as 0 % humidity. An all-NaN series is the same as none at all,
    # and dropping it keeps the objective's inner loop free of per-step
    # lookups that can only fall back.
    humidity = series.humidity
    if humidity is not None:
        hum = np.asarray(humidity, dtype=float)
        if hum.size < n_steps:
            hum = np.concatenate([hum, np.full(n_steps - hum.size, np.nan)])
        humidity = hum[:n_steps]
        if not np.any(np.isfinite(humidity)):
            humidity = None
    # Free-heat forecast, normalised to horizon length like the arrays above.
    # All-zero is the same as none at all, and is treated so.
    external_heat_kw = series.external_heat_kw
    if external_heat_kw is not None:
        external_heat_kw = _padded_nonneg(external_heat_kw, n_steps)
        if not np.any(external_heat_kw > 0.0):
            external_heat_kw = None
    # The room sources' heat likewise, a column per zone however many there are.
    room_heat_kw = getattr(series, "room_heat_kw", None)
    if room_heat_kw is not None:
        rk = np.asarray(room_heat_kw, dtype=float)
        room_heat_kw = None
        if rk.ndim == 2 and np.any((rk := rk[:n_steps]) > 0.0):
            room_heat_kw = np.maximum(0.0, np.vstack([rk, np.zeros((n_steps - len(rk), rk.shape[1]))]))
    return WeatherSeries(
        outdoor_temps=series.outdoor_temps[:n_steps], wind_speeds=wind_speeds[:n_steps],
        precipitation=precipitation[:n_steps], solar_radiation=solar_radiation[:n_steps],
        humidity=humidity, external_heat_kw=external_heat_kw, room_heat_kw=room_heat_kw,
        second_source=priced_source(series.second_source, series.source_cost, n_steps)[0],
    )


def _step_clock(start_time: datetime, n_steps: int, dt: float) -> tuple[list[datetime], np.ndarray]:
    """Each step's start and its hour of day, which the comfort schedule keys off."""
    step_datetimes = utc_step_starts(start_time, n_steps, timedelta(hours=dt))
    return step_datetimes, np.array([d.hour + d.minute / 60.0 for d in step_datetimes])


def _day_mean_weather(weather: WeatherSeries, n_steps: int) -> WeatherSeries:
    """``weather`` over its first ``n_steps`` with each series at its mean there:
    a day with no hour's weather in it. An unknown humidity stays unknown."""
    def flat(values: Any) -> Any:
        if values is None:
            return None
        head = np.asarray(values, dtype=float)[:n_steps]
        known = head[np.isfinite(head)]
        return np.full(n_steps, float(np.mean(known)) if known.size else np.nan)

    rk_src = getattr(weather, "room_heat_kw", None)
    rk_mean = None if rk_src is None else np.column_stack([flat(column) for column in rk_src.T])
    return WeatherSeries(
        outdoor_temps=flat(weather.outdoor_temps), wind_speeds=flat(weather.wind_speeds),
        precipitation=flat(weather.precipitation), solar_radiation=flat(weather.solar_radiation),
        humidity=flat(weather.humidity), external_heat_kw=flat(weather.external_heat_kw),
        room_heat_kw=rk_mean,
    )


def hold_demand_kw(
    params: ThermalParameters,
    target: Target,
    out_mean: float,
    solar_mean: float = 0.0,
) -> float:
    """Net thermal power the house needs to hold target, kW, never negative.

    Deliberately NOT shared with ``slab_settlement_cap``, which computes a
    similar-looking number for a different question and must keep doing so.
    That one sizes how hot the slab has to run, so in two-zone mode it uses
    the lower zone's loss and gains alone — the slab feeds only the lower
    zone. This one asks how fast the buffer tank drains, and the tank sits
    upstream of the mixing valve feeding both zones, so it is whole-house.
    Collapsing the two would either inflate the slab ceiling by the upper
    zone's demand or understate the tank's drain rate; they are two laws that
    happen to rhyme, not one law written twice.

    ``solar_mean`` is likewise opt-in rather than always-on. The slab ceiling
    deliberately ignores solar (a worst case within the horizon); the
    survival term must not, because free gain genuinely displaces the demand
    the stored heat is waiting for, and omitting it credits storage on a
    sunny summer day.

    Zero means the house does not need bought heat at all at this weather —
    gains alone hold the target — which is a real and common summer state,
    not a degenerate one. Callers must handle it rather than dividing by it.
    """
    return max(
        0.0,
        float(steady_loss_kw(params, target, out_mean))
        - params.internal_gains
        - max(0.0, float(solar_mean)),
    )


def stored_heat_survival(
    ua: float, cap: float, demand: float, ambient: float = DEFAULT_TANK_ROOM_TEMP
) -> float:
    """Fraction of tank heat left at the horizon end the next window can use.

    The terminal cost credits a full tank as heat the next window does not
    have to buy. That is only true if the next window *spends* it. A tank
    loses to ambient at ``UA`` whether or not anyone draws on it, so heat put
    in against a demand that will not arrive for days is largely gone before
    it is wanted — and crediting it at face value is what had the optimizer
    buying space heat in July, when the house was coasting six degrees clear
    of its comfort floor and the credit was the only term with a gradient.

    A mixed tank drained steadily at ``demand`` empties in
    ``C (cap - ambient) / demand`` hours, so the average kWh in it is spent at
    half that. Decaying over that time with the tank's own time constant
    ``tau = C / UA`` cancels ``C`` entirely:

        survival = exp(-UA (cap - ambient) / (2 demand))

    which is ``exp(-half the drain time / tau)`` — how many time constants
    pass before the heat is used. It depends only on the weather and the
    hardware, never on the end temperature the solver is choosing, so the
    terminal cost stays linear in that end temperature and the gradient keeps
    pointing the same way; making the discount itself a function of the
    decision variable would give the term a second-order kink for no physical
    gain.

    Winter is untouched by construction: at a 750 L tank's learned UA and a
    house drawing ~4.7 kW the discount is under 3%. It only bites when the
    demand it is divided by collapses, which is exactly the case it exists
    for.

    ``UA`` is the *learned* standby loss (``buffer_cooling_rate``, fitted by
    the coordinator from observed cooling and clamped to this tank's
    insulation bounds), so a well-insulated accumulator is discounted far
    less than a bare cylinder — the discount is this tank's physics, not a
    tuning constant.
    """
    if ua <= 0.0:
        return 1.0
    span = cap - ambient
    if span <= 0.0:
        return 1.0
    if demand <= 0.0:
        # No demand at all: the hold time is unbounded and every stored kWh
        # leaks away before it is ever spent.
        return 0.0
    # Capped before exp() so a near-zero demand underflows to 0.0 cleanly
    # rather than raising.
    return float(math.exp(-min(0.5 * ua * span / demand, 700.0)))


def _deduct_room_heat(q_raw: float, room_heat_kw: Sequence[float] | None) -> float:
    if room_heat_kw is not None:
        gain = 0.0
        for kw in room_heat_kw:
            gain = gain + float(kw)
        q_raw -= max(0.0, gain)
    return max(0.0, q_raw)


def slab_settlement_cap(
    params: ThermalParameters, target: float, out_mean: float,
    room_heat_kw: Sequence[float] | None = None,
) -> float:
    """The slab temperature above which stored heat is worth nothing.

    The slab has to run above the room to push heat into it, so its useful
    ceiling is the temperature that *sustains* the target at the weather in
    front of it, not the target itself. Above that the extra degrees buy
    nothing the plan can spend, so settling them up would credit a plan for
    being pointlessly hot.

    Module level, and public, because the settlement is no longer its only
    reader: the virtual battery view reports the slab's usable capacity and
    state of charge, and used a `comfort_max + 6` magic offset to do it —
    a fixed 29.0 °C against this function's weather-dependent 24.5-28.5,
    overstating usable capacity by around a quarter and understating the
    charge in it by the same. One formula, both readers.

    Bounded above by the plant: the slab is fed by store water that
    ``buffer_max_temp`` caps, so it cannot stand above that however weak
    the coupling. Without the bound the term grows without limit as
    ``slab_heat_transfer`` falls — roughly 195 °C at ``presets.derive``'s
    own floor — crediting heat no slab can physically hold. The bound
    rides existing configuration rather than a constant, so a future
    ceiling change moves it (issue #87).
    """
    caps = zone_caps(params, target, out_mean, room_heat_kw)
    if not params.nzone_active:
        return caps["slab"]
    slabs = [(zone.slab_mass, caps[zone.slab]) for zone in zone_table(params) if zone.slab is not None]
    return sum(mass * cap for mass, cap in slabs) / sum(mass for mass, _ in slabs) if slabs else target


def _refill_price(prices: np.ndarray) -> float:
    """The price stored heat is bought back at: the window's
    ``_REFILL_PRICE_QUANTILE`` price, its cheap tail, not its mean."""
    return float(np.percentile(prices, 100.0 * _REFILL_PRICE_QUANTILE))


def _refill_law(
    params: ThermalParameters, n_steps: int, dt_hours: float
) -> Callable[[float, float], float] | None:
    """The part-load law both ends of the stored-heat settlement buy heat back
    at (``_terminal_cost`` in the objective, ``_deferred_energy_cost`` in the
    savings), or ``None`` with no derate.

    The stated refill rate: the heat spread evenly over the cheapest quarter
    of the horizon -- the hours the 25th-percentile refill price is drawn
    from. A small refill duty-cycles at the floor and pays no derate; one
    above it pays the band's (``refill_power_kwh``).
    """
    if not params.cop_partload_derate:
        return None
    hours = _REFILL_PRICE_QUANTILE * n_steps * dt_hours
    return lambda heat_per_cop, heat: refill_power_kwh(params, heat_per_cop, hours, heat)


def _bought_back(
    params: ThermalParameters, heat_per_cop: float, heat: float, n_steps: int, dt_hours: float
) -> float:
    """``heat`` kWh, ``heat_per_cop`` of it over COP, as the electrical kWh
    ``_refill_law`` buys it back at; itself with no derate."""
    law = _refill_law(params, n_steps, dt_hours)
    return heat_per_cop if law is None else law(heat_per_cop, heat)


def _source_capped(
    row_cost: Callable[[Iterable[float]], float], source_price: float,
    term_values: Iterable[float],
) -> float:
    """One plan's terminal cost, at most the source's price for the heat:
    the deficit is bought back at the cheaper of the pump and the source
    (#4001). Both twins run it per row, so they agree bit for bit."""
    values = list(term_values)
    return min(row_cost(values), source_price * sum(values))


def _tank_cop(
    model: ThermalModel, store: str, outdoor: float, humidity: float | None,
) -> Callable[[float | None], float]:
    """``marginal_cop`` of one tank as a function of its temperature alone."""
    return lambda temp: model.marginal_cop(outdoor, store, store_temp=temp, humidity=humidity)


def _terminal_row_cost(
    refill_price: float,
    cop_end: float,
    buffer_per_cop: Callable[[float], float] | None,
    stores: tuple[tuple[float, str, float, float], ...],
    refill: Callable[[float, float], float] | None = None,
) -> tuple[Callable[[Iterable[float]], float], tuple[tuple[float, str, float], ...]]:
    """The terminal cost of ONE plan, from its end-of-horizon temperatures.

    ``refill`` converts the deficit's heat over COP to the electrical kWh
    that buys it back (``refill_power_kwh`` at the refill hours) under a
    part-load derate; ``None`` (no derate) keeps the linear arithmetic bit
    for bit.

    Returns the shared per-plan accumulation and the per-store term
    specification (``mass * survival`` folded, with the store's name and
    cap) the caller builds that plan's terms from. The terms are exact IEEE
    arithmetic, so the scalar closure builds them in Python and the batch
    twin elementwise with the same bits. The ACCUMULATION is one function
    both twins run once per plan (#948): builtin ``sum`` is compensated
    (Neumaier) on CPython 3.12+, which no vectorized accumulation reproduces.
    """
    terms = tuple(
        (mass * survival, name, cap) for mass, name, cap, survival in stores
    )
    is_buffer = tuple(name == "buffer" for _, name, _ in terms)

    def row_cost(term_values: Iterable[float]) -> float:
        # The buffer's deficit converts at the COP of the temperatures it spans
        # (``buffer_per_cop``); everything else at the plain curve. ``None``
        # where the two do not differ, so every unthrottled configuration
        # keeps the single-sum arithmetic -- and therefore the solver's
        # descent path -- bit for bit.
        if buffer_per_cop is not None:
            deficit = 0.0
            buffer_deficit = 0.0
            for buffered, term in zip(is_buffer, term_values):
                if buffered:
                    buffer_deficit += term
                else:
                    deficit += term
            per_cop = deficit / max(cop_end, 1e-6) + buffer_per_cop(buffer_deficit)
            return refill_price * (per_cop if refill is None else refill(per_cop, deficit + buffer_deficit))
        deficit = sum(term_values)
        if refill is not None:
            return refill_price * refill(deficit / max(cop_end, 1e-6), deficit)
        return refill_price * deficit / max(cop_end, 1e-6)

    return row_cost, terms


def _judged(result: OptimizationResult, two_zone: bool, floors: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The temperature a plan is held to a floor by, and that floor: the indoor
    sensor's, or where the zone groups have a floor each the binding group's at each step."""
    if np.ndim(floors) > 1:
        return binding_room(np.array(list(result.zone_temps.values())), floors)
    return np.asarray(result.sensor_trajectory(two_zone), dtype=float), floors


def _comfort_bounds(
    config: OptimizationConfig, steps: list[tuple[float, datetime | None]], min_temp_margins: np.ndarray | None,
    min_temp_floors: np.ndarray | None, room_lifts: np.ndarray | None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, tuple[np.ndarray, np.ndarray | None, np.ndarray | None]]:
    n_steps = len(steps)
    held = [(config.in_force_at(when), hour, when) for hour, when in steps]
    comfort_targets = np.array([own.get_comfort_temp(hour, when) for own, hour, when in held])
    low, temp_max_bounds = np.array([own.get_temp_bounds(hour, when) for own, hour, when in held]).T
    margins = None if min_temp_margins is None else _padded_nonneg(min_temp_margins, n_steps)
    temp_min_bounds, comfort_floors, mold_floors = raised_floor(
        low, temp_max_bounds, margins, min_temp_floors, n_steps)
    lifts = None
    if room_lifts is not None:  # the same arithmetic on the margins less the lift, clipped at 0
        lifts = temp_min_bounds - raised_floor(low, temp_max_bounds, _padded_nonneg(
            (0.0 if margins is None else margins) - _padded_nonneg(room_lifts, n_steps), n_steps),
            min_temp_floors, n_steps)[0]  # >= 0: each step is monotone in the margins
    return comfort_targets, temp_min_bounds, temp_max_bounds, (comfort_floors, mold_floors, lifts)


class HeatPumpOptimizer:
    """MPC-based heat pump cost optimizer with predictive weather anticipation and DHW."""

    #: The width a comfort breach's kink is rounded over, K: none, but for the
    #: run that moves a start (``_with_continuation``).
    _breach_width_k = 0.0
    #: A zone group's linear floor price, as a fraction of its own: 1.0, but for
    #: the run that moves the starts (``_with_group_continuation``).
    _floor_l1_scale = 1.0
    #: Objective evaluations the current ``optimize``'s descents have taken.
    _evaluations = 0

    def __init__(
        self,
        thermal_model: ThermalModel,
        config: OptimizationConfig,
    ) -> None:
        """Initialize the optimizer."""
        self.model = thermal_model
        groups = () if config.zones else zone_comforts(thermal_model.params.zone_groups)
        self.config = replace(config, zones=groups) if groups else config
        # Populated per solve by ``optimize``; kept as attributes so the two
        # solve paths can reach them without threading five more parameters
        # through their already long signatures.
        self._price_known: np.ndarray | None = None
        self._pv_surplus: np.ndarray | None = None
        # The requirement the last DHW build returned, for the safety-release
        # loop: the tank temperature the plan must keep the DHW trajectory
        # above. Assigned at each build, so the last build of a solve wins.
        self._dhw_requirement: np.ndarray | None = None
        self._cycle_off: np.ndarray | None = None  #: ``_no_hot_water`` of the solve in hand, on a combi store
        #: ``heat_energy.combi_dhw_fraction`` on the combi flux exchange's settled space flux.
        self._combi_dhw_fraction: float | None = None
        #: The ``duty_legs.availability`` vector the last space solve scored
        #: with, riding beside its plan; ``None`` when no stop is charged.
        self._space_avail: np.ndarray | None = None
        self._approach: runs.Approach | None = None
        #: The solve's starting buffer temperature; floors the settlement
        #: value cap so pre-stored heat cannot be drained for free.
        self._initial_buffer_temp: float | None = None

    # ------------------------------------------------------------------
    # Shared cost terms
    # ------------------------------------------------------------------

    def _anticipatory_weights(
        self,
        n_steps: int,
        dt: float,
        solar_gains: np.ndarray,
        heat_loss_factors: np.ndarray,
    ) -> np.ndarray:
        """Warm-start shaping for the *initial guess* only.

        A cheap forecast-aware nudge: start the solver lower where sun is
        coming and higher where the weather is about to turn, so L-BFGS-B
        begins near the shape of the answer.

        These weights used to scale the comfort-violation penalty as well,
        which discounted a real breach of the user's minimum temperature
        because the sun might come out later. That is backwards — if the sun
        does arrive, the simulated trajectory is not cold and no penalty arises
        anyway, so the discount could only ever buy under-heating.
        """
        weights = np.ones(n_steps)
        lookahead = int(8 / dt)
        for i in range(n_steps):
            end = min(i + lookahead, n_steps)
            if end <= i:
                continue
            future_solar = np.mean(solar_gains[i:end])
            if future_solar > 0.5:  # > 0.5 kW solar gain is significant
                weights[i] *= max(0.6, 1.0 - future_solar * 0.3)
            future_loss = np.mean(heat_loss_factors[i:end])
            if future_loss > 1.1:
                weights[i] *= min(1.5, future_loss)
        return weights

    def _comfort_terms(
        self,
        room_temps: np.ndarray,
        upper_temps: np.ndarray,
        lower_temps: np.ndarray,
        comfort_targets: np.ndarray,
        temp_min_bounds: np.ndarray,
        temp_max_bounds: np.ndarray,
        comfort_band: np.ndarray,
    ) -> tuple[float, float]:
        """The comfort penalty and the pull-to-target cost.

        Returns them separately because they mean different things: the first
        is the price of breaching the user's bounds, the second is a mild
        preference for sitting near the target inside them.

        Two-zone overshoot, quadratic undershoot and pull are *averaged* over
        the zones: summed, they set ``comfort_weight`` twice as high as
        configured. A bound's linear price is not averaged: each zone's kelvin
        under ``min_temp`` or over ``max_temp`` pays the full
        ``_COMFORT_FLOOR_L1``, as a single-zone room's does. At half, the
        solver bought the breach back (R9 D2-s2-81, #4450).

        **The pull is deliberately weak.** The user states a *band*, and the
        band is what the plan owes them; the target is a preference inside it.
        At twice the strength it cost 18 % of a winter bill to hold the house
        0.32 K warmer, never near the floor; ``comfort_weight`` is the knob for
        anyone who wants that.
        """
        penalty, comfort_cost = self._comfort_terms_batch(
            np.asarray(room_temps, dtype=float)[None, :],
            np.asarray(upper_temps, dtype=float)[None, :],
            np.asarray(lower_temps, dtype=float)[None, :],
            comfort_targets, temp_min_bounds, temp_max_bounds, comfort_band,
        )
        return float(penalty[0]), float(comfort_cost[0])

    def _comfort_terms_batch(
        self,
        room_temps: np.ndarray,
        upper_temps: np.ndarray,
        lower_temps: np.ndarray,
        comfort_targets: np.ndarray,
        temp_min_bounds: np.ndarray,
        temp_max_bounds: np.ndarray,
        comfort_band: np.ndarray,
        zone_air: np.ndarray | None = None,
    ) -> tuple[np.ndarray, np.ndarray]:
        """``_comfort_terms`` for a [B, n+1] trajectory batch, one entry per row.

        Every per-element operation is elementwise across the batch and every
        sum is ``row_sums`` (batchmath), so a row is the one-row call ``_comfort_terms``
        makes, bit for bit, on every numpy backend and in either memory
        order. The per-row loop this replaced (#948) held the same contract
        by re-running the scalar body B times, which cost 13-32 % of a solve
        (R9 D9-s1-01). See ``_comfort_terms`` for what the two terms mean and
        why the pull is deliberately weak. ``zone_air`` is the groups' air,
        ``[B, K, n + 1]``, and the bounds then one series per group.
        """
        weight = self.config.comfort_weight
        params = self.model.params
        if zone_air is None and params.several_zones:
            zone_air = np.stack([upper_temps, lower_temps], axis=1)
        if zone_air is not None:
            return comfort_terms(
                zone_air[:, :, 1:], (comfort_targets, temp_min_bounds, temp_max_bounds, comfort_band),
                zone_table(params), weight, (_COMFORT_FLOOR_L1 * self._floor_l1_scale, _COMFORT_PULL),
                self._breach_width_k, _WARM_PIPED_THROUGH if params.combi_store_piped_through else _WARM)

        room_t = room_temps[:, 1:]
        undershoot, overshoot = np.maximum(0, temp_min_bounds - room_t), np.maximum(0, room_t - temp_max_bounds)
        penalty = weight * (
            row_sums(undershoot ** 2) * 10.0
            + row_sums(overshoot ** 2) * 10.0
            + row_sums(undershoot) * _COMFORT_FLOOR_L1
            + row_sums(overshoot) * _COMFORT_FLOOR_L1
        )
        comfort_cost = (
            _COMFORT_PULL
            * weight
            * row_sums(((room_t - comfort_targets) / comfort_band) ** 2)
        )
        return penalty, comfort_cost

    def _cost_terms_batch(
        self,
        traj: dict[str, np.ndarray],
        grid_power: np.ndarray,
        *,
        level_cost: np.ndarray,
        energy_cost_of: Callable[[np.ndarray], Any],
        terminal_cost_batch: Callable[[Mapping[str, np.ndarray]], np.ndarray],
        comfort: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray],
        fuel_cost_of: Callable[[np.ndarray], float] | None = None,
    ) -> np.ndarray:
        """The batched objective's cost half: every term, once per batch (#948).

        ``objective_batch``'s two twins vectorized the simulation (#97) and
        then re-computed these terms in a Python loop over the B rows; here
        each term is one reduction over the whole batch, in the scalar
        objective's own addition order, so every row equals ``objective``
        on the same schedule bit for bit -- pinned on the production
        closures by tests/features.py (#948 section).

        ``grid_power`` is what the grid sees per row -- the space schedule
        alone on the space-only path, space plus the DHW plan on the DHW
        path -- because the energy, cycling and capacity terms are
        properties of the combined draw, while the comfort and terminal
        terms read ``traj``, which the space schedule alone produces.
        ``level_cost`` is what the caller priced on the shipped level, which
        a priced stop makes differ from that draw: cycling, capacity, switches.
        ``comfort`` is ``_comfort_terms``'s arguments past the temperatures.
        """
        weight = self.config.price_weight
        penalty, comfort_cost = self._comfort_terms_batch(
            traj["room"], traj["upper"], traj["lower"], *comfort, zone_air=traj.get("zone_air"))
        energy = energy_cost_of(grid_power) * weight
        if fuel_cost_of is not None:  # per row, the scalar objective's own function (#4001)
            energy = energy + np.array([fuel_cost_of(row) for row in traj["source"]]) * weight
        # ``np.asarray`` on the sum is a no-op view: it types the value
        # without touching a bit of it.
        return np.asarray(
            energy
            + penalty
            + comfort_cost
            + level_cost * weight
            + terminal_cost_batch(named_tracks(self.model.params, traj))
        )

    def _buffer_survival(
        self,
        outdoor_temps: np.ndarray,
        solar_gains: np.ndarray | None,
        cap: float | None,
        room_heat_kw: np.ndarray | None = None,
    ) -> float:
        """The buffer tank's terminal-credit discount for this horizon.

        Returns 1.0 — today's behaviour exactly — whenever the tank is not a
        store, so the no-valve and small-tank paths stay byte-for-byte
        identical. ``solar_gains`` is optional so a caller without a forecast
        degrades to the no-solar answer (a smaller discount) rather than
        crashing; that is the conservative direction.
        """
        params = self.model.params
        if not params.buffer_is_store or cap is None:
            return 1.0
        solar_mean = (
            float(np.mean(solar_gains))
            if solar_gains is not None and len(solar_gains)
            else 0.0
        )
        room_mean = (
            float(np.mean(sum_groups(np.asarray(room_heat_kw, dtype=float))))
            if room_heat_kw is not None and len(room_heat_kw) else 0.0
        )
        demand = hold_demand_kw(
            params,
            self.target,
            float(np.mean(outdoor_temps)),
            solar_mean,
        )
        if room_mean > 0.0:
            demand = max(0.0, demand - room_mean)
        return stored_heat_survival(
            params.buffer_tank_heat_loss_coefficient, float(cap), demand, params.buffer_room_temp,
        )

    def _terminal_cost(
        self,
        prices: np.ndarray,
        outdoor_temps: np.ndarray,
        solar_gains: np.ndarray | None = None,
        humidity: np.ndarray | None = None,
        source_price: float | None = None,
        room_heat_kw: np.ndarray | None = None,
    ) -> tuple[Callable[..., float], Callable[[Mapping[str, np.ndarray]], np.ndarray]]:
        """Price the heat the plan leaves unstored at the end of the horizon.

        Nothing beyond the horizon is scored, so without this the optimizer
        always dumps the last couple of hours: it coasts the house down because
        the resulting cold never appears in the objective. That both breaches
        the comfort floor at the tail of the plan and reports a saving that was
        really borrowed heat.

        Returns the scalar closure and, beside it, its batch twin (#948):
        both run ONE shared per-plan function — the accumulation at the
        heart of the scalar closure — so neither the per-store constants,
        nor their order, nor a single floating-point operation can drift
        between the objective and the batched objective it serves. The
        per-plan construction is not a style choice: the store
        accumulation is a REDUCTION whose scalar form is Python's builtin
        ``sum``, which on CPython 3.12+ is Neumaier-compensated — a
        different float, by design, from the plain left-to-right
        accumulation a vectorized twin would compute, on exactly the ulp
        the solver's iterate path amplifies (round 7 of this branch: the
        race diverged on CI's 3.14 runner and on no 3.11 seat, because
        3.11's ``sum`` is plain accumulation). See ``_terminal_row_cost``
        and ``_terminal_cost_batch`` for the two sides of that contract.

        The shortfall is priced against the same reference the savings
        settle-up uses — the 25th-percentile price and the mean-outdoor COP,
        capped at ``source_price``, a priced source's cost per kWh of heat
        at the last step (``valve_store.end_price``, #4001) —
        exactly as ``_deferred_energy_cost`` prices it — so the plan and the
        reported savings agree. Scaled by ``price_weight`` because the energy
        term is: an unscaled terminal cost at a non-default weight changes the
        exchange rate between buying heat now and buying it back later, which
        re-creates the tail-dumping this term exists to prevent.

        The building mass refills at the plain curve. The buffer tank refills
        at the flow-derated COP of every temperature it spans from the plan's
        end to its cap (``heat_price.tank_span_per_cop``, ADR-R12-052), as the
        simulation charges it. The plain curve under-credits a charge and the
        cap's COP over-credits it, so either moves plans no price paid for.
        """
        caps = self._settlement_caps(outdoor_temps, humidity=humidity, room_heat_kw=room_heat_kw)
        refill_price = _refill_price(prices) * self.config.price_weight
        # How much of what the tank holds the next window actually gets to
        # spend. Every building store settles at 1.0: their cap IS the comfort
        # target, so heat credited there is heat serving the objective
        # directly, not speculative storage waiting for a demand that may not
        # come. Only the tank is an intermediate store, and only the tank can
        # be charged with no comfort consequence at all.
        buffer_survival = self._buffer_survival(outdoor_temps, solar_gains, caps.get("buffer"), room_heat_kw)
        out_mean = float(np.mean(outdoor_temps))
        hum_mean = mean_humidity(humidity)
        cop_end = self.model.compute_cop(out_mean, humidity=hum_mean)
        params = self.model.params
        cop_at = _tank_cop(self.model, "buffer", out_mean, hum_mean)
        # `None`, the historical arithmetic, whenever no valve throttles (the
        # `cop_flow_carnot` gate) or the cap sits at the flow reference.
        buffer_per_cop = None if cop_at(caps["buffer"]) == cop_end else heat_price.tank_refill_per_cop(
            cop_at, caps["buffer"], params.buffer_tank_thermal_mass * buffer_survival)
        if buffer_per_cop is not None and params.combi_store_piped_through:  # run as before the limit: every kelvin at the cap's COP
            cap_cop = max(cop_at(caps["buffer"]), 1e-6)
            buffer_per_cop = lambda deficit: deficit / cap_cop  # noqa: E731

        rows = tuple(
            (mass, track, caps[cap], 1.0) for mass, track, cap in stores(zone_table(params)))
        if params.buffer_is_store:
            # Only with a valve, and only a tank big enough to matter.
            # Without a valve the tank cannot be charged, so adding it
            # here would put a constant in the objective -- it would not
            # change which plan wins, but it would move every reported
            # number for no reason. A tiny tank (item 27) holds less than
            # one step of heat, and crediting it has the solver planning
            # around noise.
            rows = rows + (
                (
                    params.buffer_tank_thermal_mass,
                    "buffer",
                    caps["buffer"],
                    buffer_survival,
                ),
            )

        row_cost, term_spec = _terminal_row_cost(
            refill_price, cop_end, buffer_per_cop, rows,
            _refill_law(params, len(prices), self.config.dt_hours),
        )
        if source_price is not None:
            row_cost = partial(
                _source_capped, row_cost, source_price * self.config.price_weight)

        def cost(
            room_temps: np.ndarray,
            slab_temps: np.ndarray,
            upper_temps: np.ndarray,
            lower_temps: np.ndarray,
            buffer_temps: np.ndarray | None = None,
        ) -> float:
            ends = {
                "room": float(room_temps[-1]),
                "slab": float(slab_temps[-1]),
                "upper": float(upper_temps[-1]),
                "lower": float(lower_temps[-1]),
                # A tank left cold is heat that has to be bought back, exactly
                # like a cold slab. Leaving it out is what made charging look
                # like pure cost with no benefit, so no starting point could
                # ever descend towards storing anything.
                "buffer": (
                    float(buffer_temps[-1]) if buffer_temps is not None else 0.0
                ),
            }
            # The store terms in store order: the same two multiplies and
            # one subtraction per store the batch twin computes
            # elementwise, so both twins feed the shared accumulation the
            # same floats to the bit (see _terminal_row_cost).
            return row_cost([
                coef * max(0.0, cap - ends[name])
                for coef, name, cap in term_spec
            ])

        return cost, self._terminal_cost_batch(row_cost, term_spec)

    @staticmethod
    def _terminal_cost_batch(
        row_cost: Callable[[Iterable[float]], float],
        term_spec: tuple[tuple[float, str, float], ...],
    ) -> Callable[[Mapping[str, np.ndarray]], np.ndarray]:
        """The terminal-cost closure's batch twin, per row of a batch (#948).

        ``row_cost`` IS the scalar closure's accumulation, so the twin cannot
        diverge from it by configuration or by arithmetic. The per-row loop
        that remains is the contract, not a leftover: parity forbids
        vectorising a reduction whose scalar form is a Python builtin
        (``_terminal_row_cost``). The store terms are computed elementwise
        over the whole batch and converted with one ``tolist`` (R9 F2.5).
        ``np.where(d > 0.0, d, 0.0)`` is Python's ``max(0.0, d)`` exactly,
        NaN included (the comparison is False, so 0.0 wins, as in ``max``).
        ``simulate_trajectory_batch`` always fills ``buffer``, so the
        scalar closure's ``buffer_temps=None`` arm has no counterpart
        here.
        """

        def cost_batch(traj: Mapping[str, np.ndarray]) -> np.ndarray:
            n_rows = traj["room"].shape[0]
            terms = np.stack([
                coef * np.where(
                    (d := cap - traj[name][:, -1]) > 0.0, d, 0.0
                )
                for coef, name, cap in term_spec
            ], axis=1)
            rows = terms.tolist()
            out = np.empty(n_rows)
            for b in range(n_rows):
                out[b] = row_cost(rows[b])
            return out
        return cost_batch

    def _zone_setpoints(
        self, power: np.ndarray, times: Sequence[datetime | None]
    ) -> tuple[list[float], list[float]]:
        """Per-zone setpoints implied by a power schedule.

        Empty in single-zone mode, where there is only one setpoint series,
        and with zone groups, whose pump still takes one.
        Both zones map the one power schedule onto the band in force.
        """
        if self.model.params.nzone_active or not self.model.params.two_zone_enabled:
            return [], []
        upper = self._power_to_setpoints(power, times)
        return upper, list(upper)

    def _build_result(
        self,
        h: _Horizon,
        *,
        space_power: np.ndarray,
        trajectories: tuple[Any, ...],
        status: str,
        predicted_cost: float,
        baseline_cost: float,
        savings: float,
        deferred_cost: float,
        fuel_cost: dict[str, float],
        dhw_power: np.ndarray | None = None,
        dhw_temps: np.ndarray | None = None,
        dhw_cost: float = 0.0,
        combi_dhw_fraction: float | None = None,
        baseline_power: np.ndarray | None = None,
        buffer_temps: np.ndarray | None = None,
        wood_temps: np.ndarray | None = None,
        predictive_info: dict[str, Any] | None = None,
        objective_value: float = float("nan"),
        dhw_in_window: np.ndarray | None = None,
        dhw_ready: np.ndarray | None = None,
        dhw_legionella_step: int | None = None,
        dhw_floors: np.ndarray | None = None,
        source_kw: np.ndarray | None = None,
        zone_walk: tuple[np.ndarray, np.ndarray] | None = None,
    ) -> OptimizationResult:
        """Assemble the result both solve paths return, once, so the two cannot
        diverge; what is specific to hot water arrives through the optional
        arguments, and the zone groups' air and slab through ``zone_walk``.
        A step is judged on the group with the least margin over its own floor.
        """

        room_temps, slab_temps, upper_temps, lower_temps = trajectories
        total_power = _plus_term(space_power, dhw_power)
        # The published grid figures are folded at ``h.start_time``
        # (``_grid_report``); only the baseline load array is wanted here.
        baseline_load = self.config.baseline_load_array(h.n_steps)
        grid = self._grid_report(total_power, baseline_load, h.dt, h.start_time, h.compressor_running)
        upper_setpoints, lower_setpoints = self._zone_setpoints(space_power, h.timestamps)
        params, judged = self.model.params, h
        room = upper_temps if params.two_zone_enabled else room_temps
        if zone_walk is not None:
            room, judged = binding_room(zone_walk[0], h.temp_min_bounds)[0], binding_view(h, zone_walk[0])
        idle_caps = _idle_caps(h.power_caps_extra, _duty_floor(self))
        source_report = fuel_report(h.source_cost, source_kw, h.dt)

        return restate_dhw_cost(OptimizationResult(
            power_schedule=space_power.tolist(),
            room_temp_trajectory=room_temps.tolist(),
            slab_temp_trajectory=slab_temps.tolist(),
            buffer_temp_trajectory=_float_list(
                buffer_temps, mixing_valve.buffer_modelled(params.several_zones, params.mixing_valve_mode)),
            valve_target_schedule=_float_list(h.valve_targets),
            wood_temp_trajectory=_float_list(wood_temps, self.model.params.two_tank_modelled),
            objective_value=objective_value,
            timestamps=h.timestamps,
            prices=h.money_prices.tolist(),
            outdoor_temps=h.outdoor_temps.tolist(),
            predicted_cost=predicted_cost,
            baseline_cost=baseline_cost,
            predicted_savings=savings,
            savings_percentage=savings_pct(baseline_cost, savings),
            deferred_energy_cost=deferred_cost,
            fuel_cost=fuel_cost,
            optimal_setpoints=self._power_to_setpoints(space_power, h.timestamps),
            status=status,
            solve_time_ms=(_time_mod.monotonic() - h.t_start) * 1000,
            displace_schedule=self._power_to_displace_schedule(
                space_power, h.outdoor_temps, h.forecast
            ),
            heat_pump_on_schedule=self._power_to_heat_pump_schedule(
                space_power, dhw_power
            ),
            upper_temp_trajectory=upper_temps.tolist(),
            lower_temp_trajectory=lower_temps.tolist(),
            zone_temps={} if zone_walk is None else {
                group.group_id: air for group, air in zip(params.zone_groups, zone_walk[0].tolist())},
            source_kw_schedule=source_report[0], source_fuel_cost=source_report[1],
            solar_gain_trajectory=[
                self.model.compute_solar_gain(sr) for sr in h.solar_radiation
            ],
            upper_setpoints=upper_setpoints,
            lower_setpoints=lower_setpoints,
            dhw_power_schedule=_float_list(dhw_power),
            baseline_power_schedule=_baseline_power_list(baseline_power),
            settlement_schedule=_settlement_schedule(self, h, trajectories, buffer_temps, baseline_power, zone_walk),
            dhw_temp_trajectory=_float_list(dhw_temps),
            dhw_heating_cost=dhw_cost,
            combi_dhw_fraction=combi_dhw_fraction,
            space_cop=heat_price.space_cops(
                self.model, h.outdoor_temps, [step_humidity(h.humidity, i) for i in range(h.n_steps)], buffer_temps),
            space_reasons=_mark_blocked_reasons(
                _mark_manual_reasons(
                    mark_room_floor(mark_cap_reasons(classify_space_steps(
                        space_power,
                        h.prices,
                        room,
                        judged.temp_min_bounds,
                        h.heat_loss_factors,
                        self._pv_surplus,
                        h.n_steps,
                        idle=IdleContext(other=dhw_power, caps=idle_caps),
                        outlook=slot_drivers.WeatherOutlook(h.outdoor_temps, judged.comfort_targets, h.dt),
                    ), h.power_caps_reasons), room, judged.temp_min_bounds, judged.room_lifts),
                    h.space_pins,
                ),
                h.space_blocked,
            ),
            space_drivers=slot_drivers.space_drivers(judged, room, params.max_electrical_power),
            dhw_reasons=_cycle_reasons(self, _dhw_reason_list(
                h, space_power, dhw_power, dhw_temps, dhw_in_window, dhw_ready,
                None if _cycle_need(self) is not None else dhw_legionella_step, dhw_floors, self._pv_surplus, idle_caps,
            ), dhw_power),
            price_known=self._price_known_list(h.n_steps),
            projected_peak_kw=grid["peak_kw"],
            peak_cost=grid["peak_cost"],
            compressor_starts=grid["starts"],
            pv_surplus=self._pv_surplus_list(h.n_steps),
            pv_export_price=self.config.pv_export_price,
            pv_self_consumed_kwh=self._pv_self_consumed(total_power, h.dt),
            predictive_info=predictive_info or {},
            duty_floor_kw=_duty_floor(self),
        ), h.dt)

    def _co_optimize(
        self,
        h: _Horizon,
        *,
        space_power: np.ndarray,
        dhw_power: np.ndarray,
        status: str,
        best_score: float,
        solve_space: Callable[..., Any],
        p_max: float,
        planner: DhwPlanner,
        draw_rates: np.ndarray | None = None,
    ) -> tuple[np.ndarray, np.ndarray, str]:
        """Re-plan hot water against the space heating it competes with.

        The first DHW plan is made in ignorance of space heating, so it fills
        the cheapest hours to the compressor ceiling and pushes space heating
        into dearer ones. Now that the space profile is known, that contention
        can be priced and the tank re-planned around it.

        The second plan is adopted **only if it ranks better** (``_hot_water_better``), so this pass
        can never make the plan worse, which makes a single extra iteration safe rather than something
        to run to convergence. The wood-tank coil (#400) re-plans here against the solved space heating's
        wood trajectory; no compressor pin required. A combi store re-plans against the solved space
        side's net flux into it (``combi_space_net_kw``, R10-COMBI-TANK), the flux exchange.
        """
        try:
            headroom = duty_legs.space_headroom(
                p_max, dhw_power, self._space_avail, _duty_floor(self))
            # Where space heating sits hard against the ceiling hot water left
            # it, it wanted more power than it could have; its unconstrained
            # demand there is at least the full compressor.
            pinned = (dhw_power > 1e-6) & (space_power >= headroom - 1e-3)
            wood_temps = planner._dhw_coil_wood_forecast(h, space_power, dhw_power)
            coil_replan = False
            if wood_temps is not None:
                hours = np.asarray(h.step_hours, dtype=float) % 24.0
                raw = self.model.dhw_draw_rates(hours)
                credited = planner._dhw_planner_draws(raw, wood_temps, h.dt)
                coil_replan = not np.allclose(credited, raw, atol=1e-9)
            if draw_rates is not None and self.model.params.dhw_store.combi:
                dhw_power = _combi_flux_exchange(self, h, planner, space_power, dhw_power, draw_rates, p_max)
                if not self.model.params.dhw_store.limited:
                    return space_power, dhw_power, status
                space_power = _left_beside(h, space_power, dhw_power, p_max)
                return space_power, _held_at_limit(self, h, draw_rates, space_power, dhw_power), status
            # At a part-load derate a charge beside space heat is resized too.
            shared = self.model.params.cop_partload_derate and np.any((dhw_power > 1e-6) & (space_power > 1e-6))
            if not bool(np.any(pinned)) and not coil_replan and not shared:
                return space_power, dhw_power, status

            kept_avail, kept_requirement = self._space_avail, self._dhw_requirement
            replanned_plan, self._dhw_requirement = _dhw_build(
                planner, h, p_max,
                space_demand=np.where(pinned, p_max, space_power),
                wood_temps=wood_temps,
            )
            replanned = replanned_plan.schedule
            if np.allclose(replanned, dhw_power, atol=1e-4):
                return space_power, dhw_power, status

            candidate_space, candidate_status, score = solve_space(replanned, space_power)
            if not _failed(candidate_status) and _hot_water_better(
                    self, h, draw_rates, (best_score, space_power, dhw_power, kept_requirement),
                    (score, candidate_space, replanned, self._dhw_requirement)):
                return candidate_space, replanned, candidate_status
            self._space_avail, self._dhw_requirement = kept_avail, kept_requirement
        except Exception as err:  # pragma: no cover - defensive
            _LOGGER.debug("DHW/space co-optimization pass skipped: %s", err)
            # The plan returned is the pre-exchange one, so no exchange round's
            # fraction describes its flux.
            self._combi_dhw_fraction = None

        return space_power, dhw_power, status

    def _energy_cost_fn(
        self, prices: np.ndarray, dt: float
    ) -> Callable[[np.ndarray], Any]:
        """Closure pricing a total electrical draw against the grid, exactly.

        Piecewise in each step's PV surplus: energy up to it displaces an
        export and costs the export compensation, everything beyond it is
        imported at the market price. An earlier formulation substituted the
        export price for the *whole* step whenever any surplus existed, so
        0.05 kW of winter sun made 6 kW of grid import look nearly free and
        the plan piled into steps with trivial surplus.

        Written inline (not as a `pv` helper) because this runs inside the
        objective, thousands of times per solve. One closure prices a 1-D
        schedule (returning a float) and a whole [B, n] batch at once
        (returning one price per row, #948). The elementwise half runs over
        the whole batch; each row's SUM is ``row_sums`` (batchmath), which
        reproduces numpy's own scalar summation order as explicit column
        arithmetic, so a row is bit-for-bit the scalar price of that row on
        every backend -- the same upgrade the comfort terms took in
        D9-s1-01 and cycling in RC-sw1, applied to the last closure that
        still walked its rows in a Python loop (that loop was ~40 % of the
        batched objective's cost half, measured while speeding the #1935
        replay). An ``axis=`` reduce would NOT do: it reassociates each
        row's sum on some backends, which is exactly what ``row_sums``
        exists to avoid.
        """
        surplus = self._pv_surplus
        if surplus is None or not np.any(surplus[: len(prices)] > 1e-6):
            def grid_only_cost(total_power: np.ndarray) -> Any:
                if np.ndim(total_power) == 1:
                    return float(np.sum(prices * total_power) * dt)
                return row_sums(prices * total_power) * dt

            return grid_only_cost

        surplus = surplus[: len(prices)]
        margin = pv.import_margin(prices, self.config.pv_export_price)

        def energy_cost(total_power: np.ndarray) -> Any:
            if np.ndim(total_power) == 1:
                covered = margin * np.minimum(total_power, surplus)
                return float(
                    (np.sum(prices * total_power) - np.sum(covered)) * dt
                )
            return (
                row_sums(prices * total_power)
                - row_sums(margin * np.minimum(total_power, surplus))
            ) * dt

        return energy_cost

    def _window_offset_steps(self, start_time: datetime | None, dt: float) -> int:
        """Steps until the DSO's next metering-window boundary.

        The plan rarely starts on one, and folding windows from step 0 splits
        a burst across two billed windows; see ``metering_windows``.
        """
        if start_time is None:
            return 0
        window = max(1, int(self.config.peak_window_minutes))
        phase = (start_time.hour * 60 + start_time.minute) % window
        if phase == 0:
            return 0
        return max(0, int(round((window - phase) / max(dt * 60.0, 1e-6))))

    def _grid_terms(
        self, n_steps: int, dt: float, start_time: datetime | None = None
    ) -> tuple[Callable[..., float], Callable[..., np.ndarray]]:
        """The capacity-tariff penalty and its batch twin.

        Shared between the space-only and DHW paths. Keeping it in one place
        is not just tidiness: the previous divergence between the two
        objectives meant that simply enabling hot water changed the space
        heating objective, which is a class of bug worth designing out.

        The batch twin (#948) is the same penalty over a [B, n] matrix of
        plans with one entry per row. It closes over exactly the arguments
        the scalar closure closes over -- one tariff, one offset, one factor
        walk -- so it cannot diverge from its scalar by configuration.
        """
        baseline = self.config.baseline_load_array(n_steps)
        bill = self._peak_billing(n_steps, dt, start_time)

        # One billing record for the scalar closure and its batch twin. The
        # solver minimizes peak_cost_smooth (its docstring says why), its
        # threshold softened on a descent; every billed or published figure
        # is the exact peak_cost (_grid_report, OptimizationResult.peak_cost).
        def capacity(total_power: np.ndarray, descent: str | None = None) -> float:
            return peak_cost_smooth(total_power, baseline, bill, DESCENT_HINGE_KW if descent else None)

        def capacity_batch(matrix: np.ndarray, descent: str | None = None) -> np.ndarray:
            return peak_cost_batch(matrix, baseline, bill, DESCENT_HINGE_KW if descent else None)

        return capacity, capacity_batch

    def _peak_billing(
        self, n_steps: int, dt: float, start_time: datetime | None
    ) -> PeakBilling:
        """The capacity tariff a plan of ``n_steps`` from ``start_time`` is billed under.

        Built once per use from the config, the window offset, the #13
        billing factors and the #1512 day rule, so every charge priced off it
        reads one tariff.
        """
        cfg = self.config
        offset = self._window_offset_steps(start_time, dt)
        return PeakBilling(
            threshold_kw=cfg.peak_threshold_kw,
            price_per_kw=cfg.peak_price_per_kw,
            window_minutes=cfg.peak_window_minutes,
            dt_hours=dt,
            peaks_averaged=cfg.peak_count,
            offset_steps=offset,
            window_factors=self._peak_window_factors(n_steps, dt, start_time, offset),
            **self._peak_day_kwargs(n_steps, dt, start_time, offset),
            today_peak=cfg.peak_today,
        )

    def _peak_window_factors(
        self,
        n_steps: int,
        dt: float,
        start_time: datetime | None,
        offset_steps: int,
    ) -> np.ndarray | None:
        """Per-window billing factors for the #13 masks, or None unmasked.

        Composed from the same ``CapacityTariff.sample_factor`` the realised
        tracker uses. That alone never settled which *instant* each window is
        sampled at, which is where they actually diverged (#777); the agreement
        rests on ``window_factors`` walking the windows in UTC, the same rule
        ``drift.utc_step_starts`` applies to the step grid this power array is
        indexed on.
        """
        cfg = self.config
        mask = CapacityTariff(
            enabled=True,
            window_minutes=cfg.peak_window_minutes,
            months=frozenset(cfg.peak_months or ()),
            peak_hours=tuple(cfg.peak_hours or ()),
            weekdays_only=bool(cfg.peak_weekdays_only),
            offpeak_factor=float(cfg.peak_offpeak_factor),
        )
        n_windows = self._n_peak_windows(n_steps, dt, offset_steps)
        return window_factors(mask, start_time, n_windows)

    def _n_peak_windows(self, n_steps: int, dt: float, offset_steps: int) -> int:
        """How many metering windows a plan of ``n_steps`` spans.

        The one count both the window factors and the window days are sized
        by, so the two arrays ``peak_cost`` zips cannot differ in length.
        """
        return metering_windows(
            np.zeros(n_steps), self.config.peak_window_minutes, dt, offset_steps
        ).size

    def _peak_day_kwargs(
        self,
        n_steps: int,
        dt: float,
        start_time: datetime | None,
        offset_steps: int,
    ) -> dict[str, Any]:
        """The distinct-days rule and each plan window's day, for peak_cost.

        Dated by ``plan_window_days``, which walks the windows exactly as
        ``window_factors`` does, so a window's day and its billing factor
        are read at the same real instant (#1512).
        """
        cfg = self.config
        n_windows = self._n_peak_windows(n_steps, dt, offset_steps)
        days = (
            None if start_time is None
            else plan_window_days(n_windows, cfg.peak_window_minutes, start_time)
        )
        return {
            "window_days": days,
            "distinct_days": bool(cfg.peak_distinct_days),
        }

    # ------------------------------------------------------------------
    # Predictive weather analysis
    # ------------------------------------------------------------------

    def _analyze_forecast_trajectory(
        self,
        solar_radiation: np.ndarray,
        wind_speeds: np.ndarray,
        precipitation: np.ndarray,
        outdoor_temps: np.ndarray,
        dt_hours: float,
    ) -> dict[str, Any]:
        """Summarise the forecast into a few scalar anticipation signals.

        The real anticipation lives in the trajectory simulation, which
        applies forecast solar gain and wind/rain loss factors step by step;
        these scalars only shape the solver's *initial guess* and give the
        log a one-line summary of what the horizon looks like.
        """
        n = len(solar_radiation)
        if n == 0:
            return {
                "future_solar_energy_kwh": 0.0,
                "solar_peak_indices": [],
                "pre_heat_urgency": 0.5,
                "solar_reduction_factor": 1.0,
                "wind_anticipation_factor": 1.0,
                "rain_anticipation_factor": 1.0,
            }

        solar_gains_kw = np.array([
            self.model.compute_solar_gain(sr) for sr in solar_radiation
        ])
        total_solar_energy = float(np.sum(solar_gains_kw) * dt_hours)

        solar_peak_mask = solar_radiation > 200.0
        solar_peak_indices = np.where(solar_peak_mask)[0].tolist()

        n_6h = min(int(6 / dt_hours), n)
        n_12h = min(int(12 / dt_hours), n)
        future_solar_6_12h = float(np.sum(solar_gains_kw[n_6h:n_12h]) * dt_hours)

        # If lots of solar is coming in 6-12h, reduce current heating
        # The slab has enough thermal mass to coast through to solar period
        # The learned scale and split too (#2239 / D2-s2-01): this prices the
        # whole house, so it reads the model's effective UA, not the configured
        # single-zone `heat_loss_coefficient` on its own.
        typical_heat_loss = steady_loss_kw(self.model.params, self.target, np.mean(outdoor_temps))
        if typical_heat_loss > 0:
            solar_fraction = min(future_solar_6_12h / max(typical_heat_loss * 6, 0.1), 1.0)
        else:
            solar_fraction = 0.0

        # Solar reduction factor: 1.0 = no reduction, 0.5 = reduce heating by 50%
        # Only reduce slab pre-heating, not immediate comfort heating
        solar_reduction = 1.0 - 0.4 * solar_fraction  # max 40% reduction

        future_weights = np.exp(-np.arange(n) * dt_hours / 12.0)
        future_weights /= future_weights.sum()
        avg_future_wind = float(np.sum(wind_speeds * future_weights))
        wind_anticipation = 1.0 + self.model.params.wind_sensitivity * avg_future_wind
        avg_future_precip = float(np.sum(precipitation * future_weights))
        rain_anticipation = 1.0
        if avg_future_precip > 0.1:
            rain_intensity = min(avg_future_precip / 2.0, 1.0)
            rain_anticipation = 1.0 + (
                self.model.params.rain_heat_loss_multiplier - 1.0
            ) * rain_intensity

        # --- Pre-heat urgency ---
        # High if bad weather (wind + rain) is coming AND cheap electricity now
        # Low if sunny weather is coming (solar will help)
        pre_heat_urgency = min(1.0, max(0.0,
            (wind_anticipation - 1.0) * 3.0 +
            (rain_anticipation - 1.0) * 5.0 -
            (1.0 - solar_reduction) * 2.0
        ))

        return {
            "future_solar_energy_kwh": total_solar_energy,
            "solar_peak_indices": solar_peak_indices,
            "pre_heat_urgency": pre_heat_urgency,
            "solar_reduction_factor": solar_reduction,
            "wind_anticipation_factor": wind_anticipation,
            "rain_anticipation_factor": rain_anticipation,
            "avg_future_wind_ms": avg_future_wind,
            "avg_future_precip_mmh": avg_future_precip,
            "future_solar_6_12h_kwh": future_solar_6_12h,
        }

    # ------------------------------------------------------------------
    # Main optimization
    # ------------------------------------------------------------------

    def optimize(self, *, inputs: SolveInputs) -> OptimizationResult:
        """Run the MPC optimization with predictive weather anticipation.

        This is the CORE of true MPC: the optimizer uses the FULL 24-hour
        forecast trajectory (solar, wind, rain, temperature) to make decisions
        about CURRENT actions. It doesn't just react to current conditions.

        Key anticipatory behaviors:
        - Reduces pre-heating before forecasted sunny periods
        - Increases pre-heating before forecasted windy/rainy periods
        - Coordinates DHW heating with space heating and electricity prices

        The forecast's ``prices`` are the raw import prices. Where its
        ``pv_surplus`` forecasts spare production, the objectives price
        consumption piecewise — the surplus-covered energy at
        ``config.pv_export_price``, the rest at the import price — so a step
        with trivial sun is not repriced wholesale. ``price_known`` marks which
        steps rest on published market data rather than on the learned
        diurnal prior.

        The limits' ``space_blocked`` / ``dhw_blocked`` say that the heat
        pump's *observed operating mode* cannot serve that channel at all — a
        unit in ``heat`` makes no hot water, a unit in ``DHW`` or ``cool``
        heats no rooms. They are not a preference and not a manual pin: the
        pin-safety loop below releases forced-off pins when a floor would be
        breached, and doing that here would put back power the hardware
        refuses to draw. So a blocked channel stays blocked, its floor is left
        unmet, and the reason codes say ``pump_mode`` rather than ``idle`` so
        the shortfall is visible instead of looking like the optimizer
        declining to run. Both default to False, which is byte-for-byte the
        previous behaviour.
        """

        t_start = _time_mod.monotonic()
        initial_state, start_time = inputs.state, inputs.start_time
        series, limits = inputs.forecast, inputs.limits
        prices, outdoor_temps = series.prices, series.outdoor_temps
        wind_speeds, precipitation = series.wind_speeds, series.precipitation
        solar_radiation, humidity = series.solar_radiation, series.humidity
        price_known, pv_surplus = series.price_known, series.pv_surplus
        price_sigma, external_heat_kw = series.price_sigma, series.external_heat_kw
        space_pins, dhw_pins = limits.space_pins, limits.dhw_pins
        power_caps_extra = limits.power_caps_extra
        min_temp_margins, min_temp_floors = limits.min_temp_margins, limits.min_temp_floors
        space_blocked, dhw_blocked = limits.space_blocked, limits.dhw_blocked
        off_steps = runs.off_under_floor(limits.off_steps, power_caps_extra, _duty_floor(self))
        quiet_actions = limits.quiet_actions

        n_steps = min(len(prices), len(outdoor_temps), self.config.n_steps)
        dt = self.config.dt_hours

        weather = _horizon_weather(series, n_steps)
        outdoor_temps, wind_speeds, precipitation, solar_radiation, humidity, external_heat_kw = (
            weather.outdoor_temps, weather.wind_speeds, weather.precipitation,
            weather.solar_radiation, weather.humidity, weather.external_heat_kw)
        assert wind_speeds is not None and precipitation is not None and solar_radiation is not None
        if price_known is None:
            price_known = np.ones(n_steps, dtype=bool)
        if pv_surplus is None:
            pv_surplus = np.zeros(n_steps)

        if start_time is None:
            start_time = datetime.now()

        raw_prices = np.asarray(prices[:n_steps], dtype=float)
        prices = self._stash_price_horizon(
            initial_state, n_steps, price_known, price_sigma, raw_prices, pv_surplus
        )
        planner = DhwPlanner(
            self.model, self.config, self._pv_surplus, self._price_known, _charge_runs(self, inputs.compressor_running))

        forecast_analysis = self._analyze_forecast_trajectory(
            solar_radiation, wind_speeds, precipitation, outdoor_temps, dt
        )

        _LOGGER.debug(
            "Predictive analysis: solar_reduction=%.2f, wind_factor=%.2f, "
            "rain_factor=%.2f, pre_heat_urgency=%.2f, future_solar=%.1f kWh",
            forecast_analysis["solar_reduction_factor"],
            forecast_analysis["wind_anticipation_factor"],
            forecast_analysis["rain_anticipation_factor"],
            forecast_analysis["pre_heat_urgency"],
            forecast_analysis["future_solar_energy_kwh"],
        )

        dhw_enabled = self.model.params.dhw_enabled

        # Hour of day at each step, computed once: the comfort target, both
        # temperature bounds and the DHW draw pattern all key off it.
        step_datetimes, step_hours = _step_clock(start_time, n_steps, dt)
        step_weekdays = weekdays_before_steps(
            self.model.params.dhw_weekly_windows, self.model.params.dhw_day_windows, step_datetimes, dt)
        holiday_flags = _holiday_flags_for(
            step_datetimes, self.config.holiday_dates
        )

        comfort_targets, temp_min_bounds, temp_max_bounds, floors = (
            self._build_comfort_bounds(
                step_hours, n_steps, min_temp_margins, min_temp_floors,
                step_datetimes, limits.room_lifts, limits.zone_lifts,
            )
        )
        away_drops = slot_drivers.away_floor_drops(self.config, step_hours, step_datetimes, limits.away_floor_drop_c)
        if inputs.held_start:
            initial_state = _held_reference(self.model, initial_state, weather, comfort_targets, self.target, dt)
            self._stash_buffer_seed(initial_state)

        # Per-step solar gain, and the wind/rain multiplier on heat loss. Both
        # use the *forecast* at each future step rather than current
        # conditions, which is what makes the control anticipatory.
        solar_gains_per_step = np.array([
            self.model.compute_solar_gain(sr) for sr in solar_radiation
        ])
        forecast_heat_loss_factors = _weather_loss_factors(
            self.model, wind_speeds, precipitation, n_steps
        )

        # --- Manual plan pins ------------------------------------------
        # Normalise both channels to writable float arrays of horizon length so
        # the safety-release loop below can relax individual steps in place. A
        # channel left ``None`` stays fully automatic and costs nothing.
        space_pins = self._normalise_pins(space_pins, n_steps)
        dhw_pins = self._normalise_pins(dhw_pins, n_steps)
        self._dhw_requirement, self._evaluations = None, 0
        released_space: set[int] = set()
        released_dhw: set[int] = set()

        throttling, power_caps, caps_extra_arr = self._build_space_power_caps(
            n_steps, power_caps_extra, space_blocked, off_steps
        )
        repair_caps = power_caps if throttling else None  # lowered in place by the cap repair

        # Per-step valve target schedule, set by the hold-candidate pass below
        # and read by every solve and re-simulation through the closure.
        valve_targets: np.ndarray | None = None

        # Solve, then check the solved trajectory against the hard safety lines,
        # release any forced-off pin that would breach one, and solve again.
        # The comfort and tank floors are *soft* penalties in the objective, so
        # clamping a step off does not actually protect the house or tank — only
        # re-solving with the offending pin freed does.
        def _solve(
            extra_starts: tuple[np.ndarray, ...] | None = None, branch: bool = False,
            serve_from: np.ndarray | None = None,
        ) -> OptimizationResult:
            horizon = _Horizon(
                initial_state=initial_state,
                prices=prices,
                outdoor_temps=outdoor_temps,
                wind_speeds=wind_speeds,
                precipitation=precipitation,
                solar_radiation=solar_radiation,
                start_time=start_time,
                n_steps=n_steps,
                dt=dt,
                comfort_targets=comfort_targets,
                temp_min_bounds=temp_min_bounds,
                temp_max_bounds=temp_max_bounds,
                step_hours=step_hours,
                step_weekdays=step_weekdays,
                holiday_flags=holiday_flags,
                solar_gains=solar_gains_per_step,
                heat_loss_factors=forecast_heat_loss_factors,
                forecast=forecast_analysis,
                t_start=t_start,
                space_pins=space_pins,
                dhw_pins=dhw_pins,
                power_caps=power_caps,
                power_caps_extra=caps_extra_arr,
                power_caps_reasons=limits.power_caps_reasons,
                external_heat_kw=external_heat_kw,
                room_heat_kw=weather.room_heat_kw,
                second_source=weather.second_source,
                source_cost=priced_source(series.second_source, series.source_cost, n_steps)[1],
                fuel_sek_per_kwh=series.fuel_sek_per_kwh,
                valve_targets=valve_targets,
                humidity=humidity,
                space_blocked=space_blocked,
                dhw_blocked=dhw_blocked,
                off_steps=off_steps,
                extra_starts=extra_starts,
                comfort_floors=floors[0],
                mold_floors=floors[1],
                away_floor_drops=away_drops,
                room_lifts=floors[2],
                raw_prices=raw_prices,
                compressor_running=inputs.compressor_running,
                branch_descents=branch,
                serve_from=serve_from,
            )
            if dhw_enabled:
                return self._optimize_with_dhw(horizon, planner)
            return self._optimize_space_only(horizon)

        # #1295: the plan the caller hands in -- the coordinator seeds it from
        # the last shipped plan -- is one extra candidate on the FIRST solve
        # only; ``_warm_start_starts`` says why later solves get none.
        self._approach = inputs.approach
        # Later rungs ship per stage call's lowest (``_first_solve_branches``).
        result = _solve(self._warm_start_starts(n_steps), branch=_first_solve_branches(
            self, space_pins, dhw_pins, repair_caps is not None))

        # A blocked channel is withheld from the release loop entirely. Its
        # floor IS breached — that is the whole point, and the plan reports it
        # — so the loop would dutifully free every forced-off pin on that
        # channel, re-solve to the identical (still blocked) schedule, and
        # then report those slots as "released for safety". None of that is
        # true, and the user would be told the optimizer overrode their
        # manual plan when it did nothing of the kind.
        release_space = None if space_blocked else space_pins
        release_dhw = None if dhw_blocked else dhw_pins

        if release_space is not None or release_dhw is not None:
            # Every release must be followed by a re-solve: releasing a pin and
            # then returning the plan that was built *with* it would hand back a
            # schedule already known to be unsafe, while reporting the step as
            # released. Bounded so a physically infeasible plan cannot spin.
            for _ in range(_SAFETY_REPAIR_ROUNDS):
                rel_s, rel_d = self._safety_release_steps(
                    result, temp_min_bounds, release_space, release_dhw
                )
                if not rel_s and not rel_d:
                    break
                # Per channel: a caller may pin space and leave hot water unpinned.
                if space_pins is not None:
                    for i in rel_s:
                        space_pins[i] = float("nan")
                        released_space.add(i)
                if dhw_pins is not None:
                    for i in rel_d:
                        dhw_pins[i] = float("nan")
                        released_dhw.add(i)
                result = _solve()
            else:
                # Out of repair rounds. If anything is still breaching, abandon
                # the forced-off pins wholesale rather than return a plan that
                # leaves the house or the tank below its limit: the user asked
                # for timing, not for the heating to be unsafe.
                rel_s, rel_d = self._safety_release_steps(
                    result, temp_min_bounds, release_space, release_dhw
                )
                if rel_s or rel_d:
                    # Only the breaching channel is abandoned: the other's pins were never unsafe,
                    # and releasing them would report a safety release that did not happen.
                    for name, pins, released, breaching in (
                        ("space", release_space, released_space, bool(rel_s)),
                        ("hot water", release_dhw, released_dhw, bool(rel_d)),
                    ):
                        if pins is None or not breaching:
                            continue
                        for i in range(len(pins)):
                            value = float(pins[i])
                            if not _pin_is_free(value) and value < 0.5:
                                pins[i] = float("nan")
                                released.add(i)
                        # Debug: the ``manual_plan_released`` notification tells the user, once (#2337).
                        _LOGGER.debug(
                            "Manual %s plan could not be made safe in %d "
                            "rounds; releasing every forced-off slot on that "
                            "channel and planning it freely",
                            name,
                            _SAFETY_REPAIR_ROUNDS,
                        )
                    result = _solve()

        # --- The hold candidate: can a commanded valve wait for the peak? ---
        #
        # A fixed-curve valve starts feeding the house the moment the tank is
        # warmer than the curve, so storage mostly shifts the hours right
        # after charging (measured in v3.10.0 at roughly a fifth of the
        # analytical value). A valve the optimizer can *command* does not have
        # to: lower the curve to the comfort floor between charging and the
        # price peak and the tank holds its heat for when it is worth most.
        #
        # The schedule is a derived candidate, not a rule: guessed from the solved plan's structure,
        # re-solved in full, and adopted only if it ranks below the fixed target (``_better_objective``),
        # which makes a heuristic safe here. At flat prices no candidate is proposed: the null control.
        # Gated on smart_write with a write entity (nothing else can actuate it, #4586), on the tank being a real store, and away
        # from manual pins: the pin-safety loop above has finished, and a hand-pinned day is not the day
        # to get clever with the valve.
        if (
            self.model.params.mixing_valve_mode == mixing_valve.MODE_SMART_WRITE
            and self.model.params.valve_write_configured
            and self.model.params.buffer_is_store
            and space_pins is None
            and dhw_pins is None
            and np.isfinite(result.objective_value)
        ):
            schedule = self._derive_hold_schedule(
                np.asarray(result.power_schedule), prices, temp_min_bounds
            )
            if schedule is not None:
                valve_targets = schedule
                candidate = _solve()
                if _better_objective(result, candidate) is candidate:
                    _LOGGER.debug("Valve hold schedule adopted: objective %.3f -> %.3f",
                                  result.objective_value, candidate.objective_value)
                    result = candidate
                else:
                    valve_targets = None

        if repair_caps is not None:
            result = self._repair_throttled_buffer_caps(
                weather, initial_state, result, repair_caps, dt,
                prices, step_hours, valve_targets, _solve,
            )

        result.manual_pins_active = space_pins is not None or dhw_pins is not None
        result.manual_released_space = sorted(released_space)
        result.manual_released_dhw = sorted(released_dhw)
        result.mode_blocked_space = bool(space_blocked)
        result.mode_blocked_dhw = bool(dhw_blocked)

        existing_info = result.predictive_info if result.predictive_info else {}
        result.predictive_info = {**forecast_analysis, **existing_info}

        room_gaps = self._publish_breach_reports(
            result, power_caps_extra, space_blocked, dhw_blocked, n_steps,
            temp_min_bounds, off_steps, quiet_actions,
        )
        tank_gaps = None if self._dhw_requirement is None or not result.dhw_temp_trajectory else hot_water_gaps(
            self._dhw_requirement, result.dhw_temp_trajectory)
        plan_breach.publish_causes(result, room_gaps, tank_gaps, plan_breach.Limits(
            power_caps_extra, limits.power_caps_reasons, limits.off_steps, self.model.params.max_electrical_power, _duty_floor(self)))
        return result

    def _warm_start_starts(self, n_steps: int) -> tuple[np.ndarray, ...] | None:
        """The caller's previous plan as one extra candidate (#1295).

        The optimizer keeps no memory of its own solves, so this is an input:
        ``_prev_shipped_plan`` is set by the caller that knows the previous
        plan -- in production ``coordinator._warm_seeded``, which rebuilds this
        optimizer every solve and so is the only seat that can carry the plan
        across an MPC cycle. L-BFGS-B is then restarted from that point, a lead
        no structural seed reproduces. It is the previous plan on its own
        clock: the caller hands it at offset 0, not shifted by the steps
        elapsed since it was made. It is a *candidate*, not a warm start
        that bypasses the multi-start -- ``_multi_start_minimize`` scores it
        against every structural seed and keeps the cheapest, so a stale or
        wrong-shaped plan can lose, never win.

        It rides on the FIRST solve of a call only: the pin-release loop and
        the cap-tighten repair correct a plan the caller already changed, not
        fresh re-plans, so an extra candidate there would buy solves and no
        plan.

        A different step count means the caller is planning a different
        horizon (the coordinator's own horizon is fixed, but a service call or
        a test need not match it), and a plan of the wrong width is dropped
        rather than clipped or padded into a plausible-looking guess. Its
        levels are clipped to this solve's top: a band narrowed since the
        previous plan (R10-COP-GATE part D, item D6) would otherwise score the
        candidate at levels this solve cannot book.
        """
        prev = getattr(self, "_prev_shipped_plan", None)
        if prev is None or len(prev) != n_steps:
            return None
        return (np.clip(np.asarray(prev, dtype=float), 0.0, self.model.params.max_electrical_power),)

    def _stash_buffer_seed(self, initial_state: ThermalState) -> None:
        """The buffer temperature the settlement ceiling is floored at: the solve's own start."""
        self._initial_buffer_temp = (
            float(initial_state.buffer_tank_temperature)
            if self.model.params.buffer_is_store
            and initial_state.buffer_tank_temperature is not None
            else None
        )

    def _stash_price_horizon(
        self,
        initial_state: ThermalState,
        n_steps: int,
        price_known: np.ndarray,
        price_sigma: np.ndarray | None,
        prices: np.ndarray,
        pv_surplus: np.ndarray,
    ) -> np.ndarray:
        """Pad known-mask and surplus, stash the buffer seed, risk-adjust prices."""
        price_known = np.asarray(price_known, dtype=bool)[:n_steps]
        pv_surplus = np.asarray(pv_surplus, dtype=float)[:n_steps]
        if price_known.size < n_steps:
            price_known = np.concatenate(
                [price_known, np.zeros(n_steps - price_known.size, dtype=bool)]
            )
        if pv_surplus.size < n_steps:
            pv_surplus = np.concatenate(
                [pv_surplus, np.zeros(n_steps - pv_surplus.size)]
            )

        self._price_known = price_known
        self._stash_buffer_seed(initial_state)
        self._pv_surplus = pv_surplus

        # Risk-adjusted pricing on the unpublished horizon (#34). The prior
        # fills unknown steps with its mean, so the optimizer treats a
        # guessed trough as bankable; the error is asymmetric — a trough
        # that fails to appear forces buying at a peak, while charging
        # slightly early costs only standby loss. Deferral into guessed
        # steps therefore pays λ·sigma on top of the mean; known steps carry
        # sigma 0 by construction and λ defaults to 0, which skips this
        # entirely and leaves the array untouched.
        if price_sigma is not None and self.config.price_risk_lambda > 0.0:
            risk = self.config.price_risk_lambda * _padded_nonneg(price_sigma, n_steps)
            risk = np.where(price_known, 0.0, risk)
            if np.any(risk > 0.0):
                prices = np.asarray(prices, dtype=float) + risk
        return prices

    @property
    def target(self) -> Target:
        """The comfort target the stored heat and the reference are held to: the
        house's, or with zone groups each group's own."""
        if not self.model.params.nzone_active:
            return self.config.target_temp
        return tuple(own.target_temp for own in zone_configs(self.config))

    def _build_comfort_bounds(
        self,
        step_hours: np.ndarray,
        n_steps: int,
        min_temp_margins: np.ndarray | None,
        min_temp_floors: np.ndarray | None,
        step_times: list[datetime] | None = None,
        room_lifts: np.ndarray | None = None,
        zone_lifts: np.ndarray | None = None,
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, tuple[np.ndarray, np.ndarray | None, np.ndarray | None]]:
        """The per-step comfort target and the band the solve must stay in,
        then the comfort floor before the mold guard, the padded mold floor
        and the part of the floor ``room_lifts`` raised (None without it).

        With zone groups each series is ``[K, n]``, one row per group: its own
        targets and bounds, and its own room lift from ``zone_lifts``."""
        steps = list(zip(step_hours[:n_steps], [*(step_times or ()), *([None] * n_steps)]))
        if not self.model.params.nzone_active:
            return _comfort_bounds(self.config, steps, min_temp_margins, min_temp_floors, room_lifts)
        margins = np.zeros(n_steps) if min_temp_margins is None else _padded_nonneg(min_temp_margins, n_steps)
        targets, lows, highs, floors = zip(*(
            _comfort_bounds(
                own, steps, min_temp_margins if zone_lifts is None else margins + zone_lifts[k], mold,
                None if zone_lifts is None else zone_lifts[k])
            for k, (own, mold) in enumerate(zip(zone_configs(self.config), zone_mold_floors(self.config, min_temp_floors)))))
        comfort, molds, lifts = (None if series[0] is None else np.array(series) for series in zip(*floors))
        assert comfort is not None
        return np.array(targets), np.array(lows), np.array(highs), (comfort, molds, lifts)

    def _build_space_power_caps(
        self,
        n_steps: int,
        power_caps_extra: np.ndarray | None,
        space_blocked: bool,
        off_steps: np.ndarray | None = None,
    ) -> tuple[bool, np.ndarray | None, np.ndarray | None]:
        """The per-step space-power ceiling, and whether the valve throttles."""
        # Per-step ceiling on space power, lowered by the buffer-cap loop
        # below (valve installs) and by external per-step caps (T2's fuse
        # guard and shadow solves). It exists only when a valve can charge
        # the tank OR extra caps were supplied, so every no-valve, no-cap
        # install stays byte-for-byte identical.
        throttling = mixing_valve.is_throttling(
            self.model.params.mixing_valve_mode
        )
        p_max = self.model.params.max_electrical_power
        power_caps: np.ndarray | None = None
        caps_extra_arr: np.ndarray | None = None
        off_mask = _padded_mask(off_steps, n_steps)
        if throttling or power_caps_extra is not None or space_blocked or off_mask is not None:
            power_caps = np.full(n_steps, p_max)
        if space_blocked:
            # The mode gate rides the space-heating ceiling rather than being
            # a mechanism of its own: ``power_caps`` is already the one place
            # that bounds space power on both solve paths, it composes with
            # the fuse guard and the buffer cap by minimum, and — unlike a
            # pin — nothing in this function can relax it.
            power_caps = np.zeros(n_steps, dtype=float)
        if off_mask is not None:
            # #1910 (D1): a quiet Off window's space half rides the SAME
            # array, as a deliberate zero at exactly its own steps. The zero
            # is not floored — refusing to plan is the point of the window —
            # and it survives the elementwise minimum below because the
            # extra caps are clipped to >= 0.
            assert power_caps is not None
            power_caps = np.where(off_mask, 0.0, power_caps)
        if power_caps_extra is not None:
            # The ceiling exists (built above for this same condition); a
            # short series is padded at nameplate.
            assert power_caps is not None
            extra = np.clip(np.asarray(power_caps_extra, dtype=float)[:n_steps], 0.0, None)
            caps_extra_arr = np.pad(extra, (0, n_steps - extra.size), constant_values=p_max)
            power_caps = np.minimum(power_caps, caps_extra_arr)
        return throttling, power_caps, caps_extra_arr

    def _publish_breach_reports(
        self,
        result: OptimizationResult,
        power_caps_extra: np.ndarray | None,
        space_blocked: bool,
        dhw_blocked: bool,
        n_steps: int,
        temp_min_bounds: np.ndarray,
        off_steps: np.ndarray | None = None,
        quiet_actions: np.ndarray | None = None,
    ) -> np.ndarray | None:
        """Publish the cap and mode-block breach figures onto ``result``; the room's per-step gaps, K, when judged.

        Runs once, after the solve. Each key is added only when its cap or block is in force,
        so an ordinary install's ``predictive_info`` stays byte-identical. A quiet Off window
        (#1910) reports through the same space figure and carries its per-step actions beside it.
        """
        gaps = None
        if power_caps_extra is not None or space_blocked or _padded_mask(off_steps, n_steps) is not None:
            trajectory, floors = _judged(result, self.model.params.two_zone_enabled, temp_min_bounds)
            # Trajectories carry n+1 entries with index 0 the *initial*
            # state — the same convention the objectives use (`room_t[1:]`
            # vs bounds). Judging the starting temperature against the cap
            # would blame the fuse for the weather; dropping the last step
            # would miss a breach at the horizon's edge.
            planned = trajectory[1:] if trajectory.size > n_steps else trajectory
            steps = min(planned.size, floors.size)
            gaps = floors[:steps] - planned[:steps]
            result.predictive_info["power_cap_breach_c"] = round(float(np.max(gaps, initial=0.0)), 3)

        if space_blocked:
            result.predictive_info["mode_blocked_space"] = True
        if dhw_blocked:
            result.predictive_info["mode_blocked_dhw"] = True
            # The DHW analogue of ``power_cap_breach_c``, which is space-only;
            # a cap or an Off window adds it in ``plan_breach.publish_causes``.
            shortfall = _dhw_shortfall_k(self._dhw_requirement, result.dhw_temp_trajectory)
            result.predictive_info["dhw_floor_breach_c"] = round(shortfall, 3)

        _publish_quiet_actions(result, quiet_actions, n_steps)
        return gaps

    def _solve_space(
        self,
        dhw_plan: np.ndarray,
        warm_start: np.ndarray | None,
        h: _Horizon,
        p_max: float,
        init_base: np.ndarray,
        reference_power: np.ndarray,
        objective: Callable[..., float],
        objective_batch: Callable[..., np.ndarray],
        arm: str = _BOTH,
        memo: _DescentMemo | None = None,
    ) -> tuple[np.ndarray, str, float]:
        """Optimize space heating around a fixed DHW schedule, descending on ``arm``."""
        dt, prices = h.dt, h.prices
        guess = init_base if warm_start is None or arm == _OFF else warm_start
        rescope = partial(
            _space_scope, self, h, dhw_plan=dhw_plan, p_max=p_max,
            objective=objective, objective_batch=objective_batch)
        headroom, scope = rescope(guess)
        bounds, objective, objective_batch, _ = scope
        if arm == _OFF:  # the all-off arm stands undescended at its scope's own objective (D0-s3-02)
            return (off := _lower_bound_start(bounds)), "optimal", float(objective(off, dhw_plan))
        guess = np.minimum(np.clip(guess, 0.0, p_max), headroom)
        guess = self._seed_pinned_guess(guess, bounds)
        starts = [*(h.extra_starts or ()), *([guess] if warm_start is not None else _dhw_space_starts(
            guess, init_base, reference_power, headroom, prices, p_max, dt, self.model.params.several_zones))]
        descent = _descent_pair(self, objective, objective_batch)[0]
        try:
            res, relaxed = _relaxed_plans(self, rescope, scope, headroom, starts, dhw_plan, arm, memo, h.serve_from is not None)
            power, shipped = _commit_runs(
                self, h, scope, relaxed, dhw_plan, 300,
                (lambda start: rescope(start)[1]) if _priced_stops(self) else None,
            )
            power, shipped = _served_space(self, power, shipped, dhw_plan, 300)
            # The adopted plan publishes with the vector it was scored with.
            self._space_avail = shipped[3]
            return (
                power,
                _solver_status(
                    res, lambda x: descent(x, dhw_plan), guess
                ),
                float(shipped[1](power, dhw_plan)),
            )
        except Exception as e:
            # The coordinator reports the first pass's ``failed (...)`` status
            # once; a failed candidate pass keeps that status (#2337).
            _LOGGER.debug("Space heating optimization (with DHW) failed: %s", e)
            self._space_avail = scope[3]
            return guess, f"failed ({e})", float(objective(guess, dhw_plan))

    @staticmethod
    def _normalise_pins(
        pins: np.ndarray | None, n_steps: int
    ) -> np.ndarray | None:
        """Copy pins to a float array of horizon length, or pass ``None`` on.

        A copy because the safety-release loop frees individual steps in place
        and must not mutate the caller's array; padded or truncated to the
        horizon so a stale-length override cannot misalign the schedule.
        """
        return None if pins is None else _padded(pins, n_steps)

    def _derive_hold_schedule(
        self,
        power: np.ndarray,
        prices: np.ndarray,
        temp_min_bounds: np.ndarray,
    ) -> np.ndarray | None:
        """A candidate valve-target schedule: hold between charging and peak.

        Fully resolved -- every entry a real temperature. Default steps carry
        the working target (the configured static target, else the comfort
        ceiling); hold steps carry the per-step comfort floor, which is the
        lowest target the solve is allowed to plan for anyway, so a hold can
        never ask for a house the objective would not accept.

        Hold steps are the ones after charging has begun and before the last
        expensive block ends, that are neither charging nor expensive
        themselves: the stretch where a fixed-curve valve bleeds the tank into
        the house at mid prices. ``None`` -- no candidate at all -- when there
        is nothing to arbitrage: no charging, no expensive block, or a price
        spread too flat to name one. That refusal is the null control; the
        caller adopts a candidate only if it beats the fixed target on the
        same objective, so this function only has to be plausible, not right.
        """
        n = len(power)
        if n == 0 or len(prices) != n:
            return None
        # p85 rather than p75 for the peak. A real day is often a long flat
        # plateau with a short tall spike -- sixteen expensive steps in
        # ninety-six -- and at p75 the threshold lands *on* the plateau: the
        # whole day reads as expensive, the spread test then sees p75 == p25
        # and refuses a schedule on exactly the profile that most wants one.
        p25, p40, p85 = np.percentile(prices, [25, 40, 85])
        # Flat prices: nothing to arbitrage, so no candidate. The margin is
        # deliberately generous -- a 5 % spread cannot pay for a hold.
        if p85 <= p25 * 1.05:
            return None
        p_max = self.model.params.max_electrical_power
        expensive = prices >= p85
        charging = (power > 0.5 * p_max) & (prices <= p40)
        if not bool(expensive.any()) or not bool(charging.any()):
            return None

        after_charge = np.zeros(n, dtype=bool)
        seen = False
        for i in range(n):
            seen = seen or bool(charging[i])
            after_charge[i] = seen
        before_peak = np.zeros(n, dtype=bool)
        seen = False
        for i in reversed(range(n)):
            seen = seen or bool(expensive[i])
            before_peak[i] = seen

        hold = after_charge & before_peak & ~charging & ~expensive
        if not bool(hold.any()):
            return None

        params = self.model.params
        default_target = params.mixing_valve_target or params.comfort_ceiling
        targets = np.full(n, float(default_target))
        floors = np.asarray(temp_min_bounds, dtype=float)
        if floors.ndim > 1:
            floors = floors.max(axis=0)
        targets[hold] = floors[hold]
        return targets

    def _tighten_buffer_caps(
        self,
        weather: WeatherSeries,
        initial_state: ThermalState,
        result: OptimizationResult,
        power_caps: np.ndarray,
        dt: float,
        *,
        valve_targets: np.ndarray | None = None,
        step_hours: np.ndarray | None = None,
    ) -> bool:
        """Lower per-step power ceilings where the plan charged a full tank.

        Re-simulates the returned space schedule and reads the heat the
        buffer cap refused at each step. A refusing step gets its ceiling cut
        to the power whose heat the tank could actually take, converted at
        that step's own COP (the flow temperature is the cap itself, since
        that is where the tank sits when it refuses). Mutates ``power_caps``
        in place and returns whether anything changed.
        """
        schedule, full = np.asarray(result.power_schedule, dtype=float), getattr(result, "full_steps", None)
        # Replayed and cut beside the hot-water leg, whose draw sets the level too (#4656).
        dhw = np.asarray(getattr(result, "dhw_power_schedule", None) or np.zeros_like(schedule), dtype=float)
        _, _, _, _, _, refused, _, _ = self.model.simulate_trajectory(
            initial_state=initial_state, power_schedule=schedule, dt_hours=dt, valve_targets=valve_targets,
            weather=_with_buffer_exo(self, weather, None, dhw if dhw.any() else None),
            # The internal gains the objective was scored under (#53).
            step_hours=step_hours,
        ) if full is None else (None,) * 5 + (0.0 * schedule, None, None)
        if refused is None:
            return False
        changed, floor = False, _duty_floor(self)
        for i in np.flatnonzero(refused > 1e-9 if full is None else full):
            allowed = _taken_kw(self.model, weather, int(i), float(schedule[i]), float(refused[i]), float(dhw[i]))
            # Slightly under, or float noise re-trips the same step and burns
            # a repair round confirming it.
            new_cap = max(0.0, allowed) * 0.999
            if runs.off_under_floor(None, [new_cap], floor) is not None:
                new_cap = 0.0  # under a clamped pump's floor: the step is off
            if new_cap < float(power_caps[i]) - 1e-9:
                power_caps[i] = new_cap
                changed = True
        if changed:
            _LOGGER.debug(
                "Buffer cap tightened %d step(s); re-solving",
                int(np.count_nonzero(refused > 1e-9 if full is None else full)),
            )
        return changed

    def _repair_throttled_buffer_caps(
        self,
        weather: WeatherSeries,
        initial_state: ThermalState,
        result: OptimizationResult,
        power_caps: np.ndarray,
        dt: float,
        prices: np.ndarray,
        step_hours: np.ndarray,
        valve_targets: np.ndarray | None,
        solve: Callable[..., OptimizationResult],
    ) -> OptimizationResult:
        """Re-solve after lowering ceilings where the tank clamp refused heat (``dhw_charges.repair_caps``). The plan that
        ships need not be the last one solved, so it brings back the state its own solve left (``_arm_state``)."""
        left = {id(result): (result, _arm_state(self))}  # the plan beside its state, so that no other takes its id

        def solved(*args: Any, **more: Any) -> OptimizationResult:
            plan = solve(*args, **more)
            left[id(plan)] = plan, _arm_state(self)
            return plan
        shipped = repair_caps(
            result, _SAFETY_REPAIR_ROUNDS, partial(
                self._tighten_buffer_caps, weather, initial_state, power_caps=power_caps, dt=dt, valve_targets=valve_targets, step_hours=step_hours),
            lambda plan: _cap_tighten_starts(
                np.asarray(plan.power_schedule, dtype=float), power_caps, prices, dt, self.model.params.max_electrical_power),
            solved, _better_objective, lambda: self._evaluations)
        _arm_state(self, left.get(id(shipped), (None, None))[1])
        return shipped

    def _safety_release_steps(
        self,
        result: OptimizationResult,
        temp_min_bounds: np.ndarray,
        space_pins: np.ndarray | None,
        dhw_pins: np.ndarray | None,
    ) -> tuple[list[int], list[int]]:
        """Which forced-off steps must be released so safety is not breached.

        Reads the solved trajectories against the same hard lines the plan
        classifiers use — the comfort floor for space heating, and the DHW
        requirement (which already folds in the usable minimum, the idle floor
        and any due legionella cycle) for hot water.

        Every step is checked, not just the forced-off ones: an off-block's
        deficit surfaces *later*, at free steps — typically in the demand
        window just after the override expires — and checking only the pinned
        steps let exactly those breaches through with nothing releasing
        anything. A breach is attributed to the nearest preceding forced-off
        step, and the whole contiguous off-block it belongs to is released,
        because a tank or slab that is already cold needs the run-up freed,
        not just the final step. A breach with no forced-off step before it
        has nothing to release and is left to the ordinary penalties — that is
        genuine infeasibility, not the pins' doing.
        """

        def _preceding_off(pins: np.ndarray, i: int) -> int | None:
            j = i
            while j >= 0:
                pin = float(pins[j]) if j < len(pins) else float("nan")
                if not _pin_is_free(pin) and pin < 0.5:
                    return j
                j -= 1
            return None

        release_space: list[int] = []
        if space_pins is not None:
            room, floors = _judged(result, self.model.params.two_zone_enabled, temp_min_bounds)
            for i in range(len(result.power_schedule)):
                temp = room[i + 1] if i + 1 < len(room) else room[-1]
                floor = (
                    floors[i]
                    if i < len(floors)
                    else floors[-1]
                )
                pin = float(space_pins[i]) if i < len(space_pins) else float("nan")
                pinned_off = not _pin_is_free(pin) and pin < 0.5
                # At a forced-off step, sitting *at* the floor already means
                # the pin is what is holding the house there. At a free step
                # the solver legitimately rides the floor, so only a clear
                # violation beyond its tolerance counts.
                if pinned_off:
                    breach = temp <= floor + 0.15
                else:
                    breach = temp < floor - 0.25
                if not breach:
                    continue
                j = _preceding_off(space_pins, i)
                if j is not None:
                    release_space.append(j)

        release_dhw: list[int] = []
        if dhw_pins is not None and (cycle := _cycle_releases(self, dhw_pins)):
            return self._expand_off_blocks(space_pins, release_space), cycle
        if dhw_pins is not None and self._dhw_requirement is not None:
            traj = result.dhw_temp_trajectory
            req = self._dhw_requirement
            for i in range(min(len(result.dhw_power_schedule), len(req))):
                temp = traj[i + 1] if traj and i + 1 < len(traj) else 0.0
                if temp >= float(req[i]) - 0.5:
                    continue
                j = _preceding_off(dhw_pins, i)
                if j is not None:
                    release_dhw.append(j)

        return (
            self._expand_off_blocks(space_pins, release_space),
            self._expand_off_blocks(dhw_pins, release_dhw),
        )

    @staticmethod
    def _expand_off_blocks(
        pins: np.ndarray | None, breaches: list[int]
    ) -> list[int]:
        """Grow each breach back over its contiguous forced-off run."""
        if pins is None or not breaches:
            return []
        out: set[int] = set()
        for i in breaches:
            j = i
            while j >= 0 and not _pin_is_free(float(pins[j])) and float(pins[j]) < 0.5:
                out.add(j)
                j -= 1
        return sorted(out)

    def _pin_on_power(self, upper: float) -> float:
        """Lower bound for a forced-on step: the pump's minimum running power.

        Kept a touch above the classifier's idle threshold so a pinned-on step
        is unambiguously "running", but never above the capacity actually
        available, which the bounds helper clamps to.
        """
        floor = max(float(self.model.params.min_electrical_power), 0.1)
        return min(floor, upper)

    @staticmethod
    def _seed_pinned_guess(
        guess: np.ndarray, bounds: list[tuple[float, float]]
    ) -> np.ndarray:
        """Clamp a starting guess inside the (possibly pinned) bounds."""
        out = np.array(guess, dtype=float)
        for i in range(min(len(out), len(bounds))):
            low, high = bounds[i]
            out[i] = min(max(out[i], low), high)
        return out

    def _solve_objectives(self, h: _Horizon) -> tuple[
        Callable[..., Any],
        Callable[..., float],
        Callable[..., np.ndarray],
        Callable[..., Any],
    ]:
        """Both solve paths' trajectory, objective, batch twin and price (#1743).

        The price is the bill's, on ``h.money_prices`` (D2-s3-01).
        The DHW path passes its fixed plan as ``dhw_plan_power``; with
        ``None`` the arithmetic is the space-only path's, operand for operand.
        """
        initial_state, prices, dt, comfort_targets = (
            h.initial_state, h.prices, h.dt, h.comfort_targets
        )
        outdoor_temps = h.outdoor_temps
        weather = WeatherSeries.from_horizon(h)
        temp_min_bounds = h.temp_min_bounds

        # How far the user is willing to let the house drift below target. The
        # pull-to-target term is normalised by this, so widening the allowed
        # band actually buys cheaper operation instead of being overwhelmed by
        # a fixed quadratic penalty.
        comfort = (comfort_targets, temp_min_bounds, h.temp_max_bounds,
                   np.maximum(comfort_targets - temp_min_bounds, 1.0))
        terminal_cost, terminal_cost_batch = self._terminal_cost(
            prices, outdoor_temps, h.solar_gains, h.humidity, end_price(h.second_source, h.source_cost), h.room_heat_kw)
        fuel_cost_of = None if h.source_cost is None else partial(fuel_cost, h.source_cost, dt=dt)
        capacity, capacity_batch = self._grid_terms(h.n_steps, dt, h.start_time)
        energy_cost_of = self._energy_cost_fn(prices, dt)
        start_cost, switch_cost = _start_cost_fn(self, h.compressor_running), _switch_cost_fn(self)

        def _space_traj(power_schedule: np.ndarray, buffer_exo_kw: Any = None, dhw_kw: Any = None) -> Any:
            return self.model.simulate_trajectory(
                initial_state=initial_state,
                power_schedule=power_schedule,
                weather=_with_buffer_exo(self, weather, buffer_exo_kw, dhw_kw),
                dt_hours=dt,
                valve_targets=h.valve_targets,
                step_hours=h.step_hours,
            )

        def objective(
            space_power: np.ndarray,
            dhw_plan_power: np.ndarray | None = None,
            buffer_exo_kw: np.ndarray | None = None,
            avail: np.ndarray | None = None,
            descent: str | None = None,
            store_requirement: np.ndarray | None = None,
        ) -> float:
            """Compute the total cost with predictive weather anticipation."""
            if self.model.params.nzone_active:
                return float(objective_batch(space_power[None], dhw_plan_power, buffer_exo_kw, avail, descent)[0])
            space_power, dhw_plan_power, heat_power, combined, drawn = _shipped_and_received(
                self, space_power, dhw_plan_power, avail, descent)
            room_temps, slab_temps, upper_temps, lower_temps, buffer_temps, _, _, source_kw = (
                _space_traj(heat_power, buffer_exo_kw, dhw_plan_power)
            )

            energy_cost = float(energy_cost_of(drawn)) * self.config.price_weight
            if fuel_cost_of is not None:  # inside the objective both arms score (#4001)
                energy_cost = energy_cost + fuel_cost_of(source_kw) * self.config.price_weight

            penalty, comfort_cost = self._comfort_terms(
                room_temps, upper_temps, lower_temps, *comfort)

            # Weather anticipation is the simulation's (module docstring): two
            # terms re-stating it in invented currency double-counted, and
            # removing them made the shoulder season 4-6% cheaper.

            return (
                energy_cost + penalty + comfort_cost
                # Currency terms scale with price_weight as the energy cost
                # does, or a non-default weight silently re-prices starts and
                # peaks relative to the electricity they trade against.
                + float(_plus_term(_plus_term(
                    _plus_term(capacity(combined, descent), start_cost(combined, descent)),
                    switch_cost(space_power, dhw_plan_power, descent)), _store_short(store_requirement, buffer_temps, prices)))
                * self.config.price_weight
                + terminal_cost(
                    room_temps,
                    slab_temps,
                    upper_temps,
                    lower_temps,
                    buffer_temps,
                )
            )

        def objective_batch(
            space_matrix: np.ndarray,
            dhw_plan_power: np.ndarray | None = None,
            buffer_exo_kw: np.ndarray | None = None,
            avail: np.ndarray | None = None,
            descent: str | None = None,
            held: bool = True,
            store_requirement: np.ndarray | None = None,
        ) -> np.ndarray:
            """The same objective, for B schedules at once (issue #97).

            One batched simulation replaces B scalar ones, and the cost
            terms run as one reduction per term over the whole batch
            through ``_cost_terms_batch`` (#948) -- they used to run as B
            scalar calls each, which cost a third of the solve's wall
            (round 4, D9-05). Row for row bit-identical to ``objective``,
            asserted by test, because a divergence here would move plans
            silently.
            """
            space_matrix, dhw_plan_power, heat_matrix, grid_power, drawn = _shipped_and_received(
                self, space_matrix, dhw_plan_power, avail, descent)
            traj = self.model.simulate_trajectory_batch(
                initial_state=initial_state,
                power_matrix=heat_matrix,
                weather=_with_buffer_exo(self, weather, buffer_exo_kw, dhw_plan_power),
                dt_hours=dt,
                valve_targets=h.valve_targets,
                step_hours=h.step_hours,
                held=held,
            )
            return self._cost_terms_batch(
                traj,
                drawn,
                level_cost=_plus_term(_plus_term(
                    _plus_term(capacity_batch(grid_power, descent), start_cost(grid_power, descent)),
                    switch_cost(space_matrix, dhw_plan_power, descent)),
                    _store_short(store_requirement, traj["buffer"], prices)),
                energy_cost_of=energy_cost_of,
                terminal_cost_batch=terminal_cost_batch,
                comfort=comfort,
                fuel_cost_of=fuel_cost_of,
            )

        return (
            _space_traj, objective, objective_batch,
            self._energy_cost_fn(h.money_prices, dt),
        )

    def _zone_walk(
        self, h: _Horizon, heat_power: np.ndarray, buffer_exo_kw: np.ndarray | None = None,
        dhw_power: np.ndarray | None = None,
    ) -> tuple[np.ndarray, np.ndarray] | None:
        """The groups' air and slab under a shipped plan, ``[K, n + 1]`` each,
        from the one-row batch its objective scores; None without groups."""
        if not self.model.params.nzone_active:
            return None
        rows = self.model.simulate_trajectory_batch(
            h.initial_state, heat_power[None], _with_buffer_exo(self, WeatherSeries.from_horizon(h), buffer_exo_kw, dhw_power),
            dt_hours=h.dt, valve_targets=h.valve_targets, step_hours=h.step_hours)
        return rows["zone_air"][0], rows["zone_slab"][0]

    def _optimize_space_only(self, h: _Horizon) -> OptimizationResult:
        """Optimize space heating only (no DHW)."""

        # Unpacked rather than accessed through ``h`` throughout: the body is
        # dense numpy, and ``h.prices * h.dt`` forty times over reads far worse
        # than the equations it is meant to express.
        initial_state, prices, dt, n_steps = (
            h.initial_state, h.prices, h.dt, h.n_steps
        )
        weather = WeatherSeries.from_horizon(h)
        comfort_targets = h.comfort_targets
        forecast_analysis, t_start = h.forecast, h.t_start

        p_min = self.model.params.min_electrical_power
        p_max = self.model.params.max_electrical_power

        anticipatory_weights = self._anticipatory_weights(n_steps, dt, h.solar_gains, h.heat_loss_factors)
        _space_traj, objective, objective_batch, paid_cost_of = (
            self._solve_objectives(h)
        )

        initial_power = p_max * _price_guess_weights(prices) * anticipatory_weights

        initial_power = np.clip(initial_power, p_min, p_max)
        # A heat pump can be off. min_electrical_power is the lowest it can
        # modulate to while running, not a floor it must burn every step, so
        # allow 0 and read sub-minimum values as duty cycling within the step.
        if h.power_caps is not None:
            bounds = [
                (0.0, float(min(p_max, h.power_caps[i]))) for i in range(n_steps)
            ]
        else:
            bounds = [(0.0, p_max)] * n_steps
        # A manual plan pins individual steps on or off. Forcing on raises the
        # lower bound to the pump's minimum running power so the step must run
        # without fixing how hard; the initial guess is nudged into the pinned
        # band so the solver starts feasible.
        bounds = _apply_pins_to_bounds(bounds, h.space_pins, self._pin_on_power(p_max))
        initial_power = self._seed_pinned_guess(initial_power, bounds)

        baseline_power, baseline_end = self._compute_baseline_power(
            weather, initial_state, dt, comfort_targets,
        )
        starts = _space_only_starts(
            self.model, initial_state, ua_mean(self.model.params, self.target), initial_power,
            self._start_anchor(baseline_power, weather, initial_state, dt, comfort_targets), prices, bounds, p_max, dt,
        )
        descent, descent_batch = _descent_pair(self, objective, objective_batch)
        free_batch = partial(descent_batch, held=False)
        move_starts = (
            partial(_with_group_continuation, self, len(h.extra_starts or ()), (descent, descent_batch), bounds)
            if self.model.params.nzone_active else partial(_with_continuation, self, (descent, free_batch), bounds))
        starts = [*(h.extra_starts or ()), *starts]
        try:
            result = _multi_start_minimize(
                descent, starts, bounds, maxiter=200,
                batch_objective=descent_batch, move_starts=move_starts, free_batch=free_batch,
            )
            optimal_power = _commit_runs(
                self, h, (bounds, objective, objective_batch, None),
                [_committed_ends(self, result), _lower_bound_start(bounds)], None, 200,
            )[0]
            status = _solver_status(result, descent, initial_power)
        except Exception as e:
            # The ``failed (...)`` status reaches the coordinator, which
            # reports the failure once through its own latched
            # ``_note_solve_failure``; the per-solve ERROR here was the
            # duplicate (R10-N-log-flood, #2337).
            _LOGGER.debug("Optimization failed: %s", e)
            optimal_power = initial_power
            status = f"failed ({e})"

        heat_space = _shipped_and_received(self, optimal_power, None, None)[2]
        (
            room_temps,
            slab_temps,
            upper_temps,
            lower_temps,
            buffer_temps,
            _,
            wood_temps,
            source_kw,
        ) = _space_traj(heat_space)
        # The achieved objective, for candidate comparison across valve
        # schedules. One extra evaluation, robust on the failure path too.
        achieved_objective = float(objective(optimal_power))

        # The savings reference is the plain thermostat at the comfort schedule
        # (#2255): a counterfactual that runs all along must not depend on where
        # the optimiser left the house, so the booked baseline is not the plan's
        # own recovery transient.
        baseline_cost = float(paid_cost_of(baseline_power))
        predicted_cost = float(paid_cost_of(heat_space))

        optimized_end = self._replay_end_state(
            initial_state, optimal_power, weather, dt, valve_targets=h.valve_targets)
        deferred_cost = self._settle_horizon(
            h, weather, comfort_targets, _sharing_wood_side(baseline_end, optimized_end), optimized_end, baseline_cost,
        )
        fuel_cost = _planned_fuel_sek(h, source_kw)
        savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())

        t_elapsed = (_time_mod.monotonic() - t_start) * 1000
        _LOGGER.info(
            "Optimization completed in %.0fms: cost=%.2f, baseline=%.2f, "
            "savings=%s%%, solar_reduction=%.2f, wind_factor=%.2f",
            t_elapsed, predicted_cost, baseline_cost,
            savings_pct(baseline_cost, savings),
            forecast_analysis["solar_reduction_factor"],
            forecast_analysis["wind_anticipation_factor"],
        )

        return self._build_result(
            h,
            space_power=optimal_power,
            trajectories=(room_temps, slab_temps, upper_temps, lower_temps),
            buffer_temps=buffer_temps,
            wood_temps=wood_temps,
            objective_value=achieved_objective,
            status=status,
            predicted_cost=predicted_cost,
            baseline_cost=baseline_cost,
            savings=savings,
            deferred_cost=deferred_cost,
            fuel_cost=fuel_cost,
            baseline_power=baseline_power,
            source_kw=source_kw,
            zone_walk=self._zone_walk(h, heat_space),
        )

    # ------------------------------------------------------------------
    # Reporting helpers shared by both solve paths
    # ------------------------------------------------------------------

    def _grid_report(
        self,
        total_power: np.ndarray,
        baseline_load: np.ndarray,
        dt: float,
        start_time: datetime | None = None,
        running: bool = False,
    ) -> dict[str, Any]:
        """Peak and cycling figures for the solved plan."""
        bill = self._peak_billing(len(np.asarray(total_power)), dt, start_time)
        offset_steps, factors = bill.offset_steps, bill.window_factors
        if factors is None:
            peak_kw = realised_peak(total_power, baseline_load, bill.window_minutes, dt, offset_steps)
        else:
            # Billed-equivalent projection when the #13 masks are active:
            # this figure is published beside the billed-equivalent threshold
            # and the peak cost, and a physical 8 kW above a half-rate 4 kW
            # threshold with zero cost read as three mutually contradictory
            # numbers. Unmasked, this is the physical window max, as always.
            house = np.asarray(total_power, dtype=float) + np.asarray(baseline_load, dtype=float)
            windows = metering_windows(house, bill.window_minutes, dt, offset_steps)
            peak_kw = float(np.max(billed_windows(windows, factors))) if windows.size else 0.0
        return {
            "peak_kw": round(peak_kw, 3),
            "peak_cost": round(peak_cost(total_power, baseline_load, bill), 3),
            "starts": runs.edge_count(total_power, running),
        }

    def _price_known_list(self, n_steps: int) -> list[bool]:
        if self._price_known is None:
            return [True] * n_steps
        return [bool(v) for v in self._price_known[:n_steps]]

    def _pv_surplus_list(self, n_steps: int) -> list[float]:
        if self._pv_surplus is None or not np.any(self._pv_surplus > 1e-6):
            return []
        return [round(float(v), 3) for v in self._pv_surplus[:n_steps]]

    def _pv_self_consumed(self, power: np.ndarray, dt: float) -> float:
        """Heat pump energy that lands inside forecast surplus, kWh."""
        if self._pv_surplus is None or not np.any(self._pv_surplus > 1e-6):
            return 0.0
        n = min(len(power), len(self._pv_surplus))
        served = np.minimum(np.asarray(power[:n], dtype=float), self._pv_surplus[:n])
        return round(float(np.sum(served) * dt), 3)

    def _optimize_with_dhw(
        self, h: _Horizon, planner: DhwPlanner
    ) -> OptimizationResult:
        """Optimize coordinated space heating + DHW heating.

        Decision variables: [P_space[0..n-1], P_dhw[0..n-1]]
        The heat pump can allocate power to space OR DHW, with total
        constrained by max capacity.
        """
        initial_state, prices, dt, n_steps = (
            h.initial_state, h.prices, h.dt, h.n_steps
        )
        outdoor_temps = h.outdoor_temps
        weather = WeatherSeries.from_horizon(h)
        comfort_targets = h.comfort_targets
        step_hours, t_start = h.step_hours, h.t_start

        p_min = self.model.params.min_electrical_power
        p_max = self.model.params.max_electrical_power
        dhw_setpoint = self.model.params.dhw_setpoint

        anticipatory_weights = self._anticipatory_weights(n_steps, dt, h.solar_gains, h.heat_loss_factors)

        # ----------------------------------------------------------------
        # DHW demand model
        # ----------------------------------------------------------------
        # The DHW requirement is expressed as a per-step temperature floor
        # rather than a target trajectory. Inside a configured demand window
        # hot water must be available; outside it there is no requirement, so
        # the only reason to run the pump is to be ready for the *next* window
        # — and the energy-cost term then decides *when* that happens.
        self._combi_dhw_fraction = None  # until this solve's flux exchange settles one
        self._cycle_off = _no_hot_water(h, pinned=False) if self.model.params.dhw_store.limited else None
        entry_wood = planner._dhw_coil_wood_forecast(h)
        dhw_plan, self._dhw_requirement = known_build(_dhw_build, planner, h, p_max, wood_temps=entry_wood)

        dhw_floor_temps = dhw_plan.floor_temps
        dhw_draw_rates = dhw_plan.draw_rates
        optimal_dhw = dhw_plan.schedule

        # DHW is a deferrable, effectively on/off load, so it is scheduled by
        # the min-cost planner above rather than by the gradient solver (which
        # would smear it into an unrealizable trickle). Space heating is then
        # optimized *around* the fixed DHW blocks: the pump's remaining
        # capacity during a DHW block is what bounds space heating power.
        #
        # That decomposition is only exact when the two loads do not compete
        # for the compressor. They do: both want the cheapest hours. So the
        # split is iterated below, re-planning DHW against the space-heating
        # profile it actually has to share the pump with.

        _, objective, objective_batch, paid_cost_of = (
            self._solve_objectives(h)
        )

        # The reference holds the comfort schedule, not the plan's (#2255): the
        # solve's seeds and the baseline cost below both read it.
        baseline_power, baseline_end = self._compute_baseline_power(
            weather, initial_state, dt, comfort_targets)
        anchor_power = self._start_anchor(baseline_power, weather, initial_state, dt, comfort_targets)

        init_base = np.clip(p_max * 0.6 * _price_guess_weights(prices) * anticipatory_weights, p_min * 0.5, p_max * 0.8)

        memos: dict[tuple[bytes | None, ...], _DescentMemo] = {}  # per ``_beside_key``, which the objective carries

        def solve_space(
            dhw_plan: np.ndarray, warm_start: np.ndarray | None,
            tank_exo_kw: np.ndarray | None = None, arm: str = _BOTH, serve: bool = False,
        ) -> tuple[np.ndarray, str, float]:
            exo = _combi_dhw_exo(self.model, h, dhw_plan, dhw_draw_rates, tank_exo_kw)
            return self._solve_space(
                dhw_plan,
                warm_start,
                h,
                p_max,
                init_base, anchor_power,
                *_at_exo(exo, serve, self._dhw_requirement, objective, objective_batch),
                *((arm, memos.setdefault(_beside_key(exo, serve or _cycle_need(self) is not None, self._dhw_requirement), {})) if h.branch_descents
                  else () if arm == _BOTH else (arm,)),
            )

        # The seam between the DHW LP stage above and the gradient space
        # stage below. Timing only: yield the GIL for a moment so the event
        # loop schedules pending work before the heaviest part of the solve
        # begins (see _multi_start_minimize). No effect on any result.
        _time_mod.sleep(0.002)

        def arm_through(
            arm: str, serve: np.ndarray | None = None, again: bool = False, given: tuple[np.ndarray, np.ndarray] | None = None,
        ) -> SimpleNamespace | None:
            """One descent arm through every stage call, the hot-water re-plans and the published walk; ``given`` plans go
            straight to the walk, or ``again`` through one descent of the space plan beside the hot water given."""
            if given is not None:
                space, status = (*given[:1], "optimal") if not again else solve_space(given[1], given[0], serve=True)[:2]
                return publish((*_walk_inputs(self, space, given[1], p_max), status))
            space_of = partial(solve_space, arm=arm, serve=serve is not None)
            space, status, best_score = space_of(optimal_dhw, serve)
            dhw = optimal_dhw
            if _coopt_due(arm, entry_wood):
                space, dhw, status = self._co_optimize(
                    h, space_power=space, dhw_power=optimal_dhw, status=status, best_score=best_score,
                    solve_space=space_of, p_max=p_max, planner=planner, draw_rates=dhw_draw_rates,
                )
            if again:
                space, status, _ = space_of(dhw, space)
            if (published := _published_walk(
                    self, h, planner, space_of, objective, p_max, (space, dhw, status), arm, entry_wood)) is None:
                return None
            return publish(published)

        def publish(published: tuple[np.ndarray, np.ndarray, np.ndarray, str]) -> SimpleNamespace:
            """The published walk of an arm's plans, and its price."""
            space, dhw, heat, status = published
            combi, limited = self.model.params.dhw_store.combi, self.model.params.dhw_store.limited
            end, full = list[ThermalState](), None
            if combi:
                space, dhw = _within_the_plant(h, space, dhw, p_max)
                if not limited:
                    space, dhw, heat = _walk_inputs(self, space, dhw, p_max)
            if limited:
                space, dhw = _cycle_as_hot_water(self, space, dhw)
                dhw = _cycle_served(self, h, dhw_draw_rates, space, dhw, p_max)
                space, dhw, heat = _walk_inputs(self, space, dhw, p_max)
                held = _held_at_limit(self, h, dhw_draw_rates, heat, dhw)
                if not np.array_equal(held, dhw):
                    space, dhw, heat = _walk_inputs(self, space, held, p_max)

            sky = _with_buffer_exo(self, weather, None)

            def walk_of(**more: Any) -> Any:
                return self.model.simulate_trajectory_with_dhw(**{**dict(
                    initial_state=initial_state, space_power_schedule=heat, dhw_power_schedule=dhw, weather=sky, step_hours=step_hours,
                    dt_hours=dt, dhw_draw_rates=dhw_draw_rates, valve_targets=h.valve_targets), **more})

            def flux_of(walk: Any) -> np.ndarray:
                return combi_dhw_net_series(
                    self.model, walk[5], dhw, dhw_draw_rates, outdoor_temps, h.humidity, dt_hours=dt, level_kw=heat + dhw)
            walk = walk_of(end_state=end)
            if limited:
                taken, full = _unrefused(self, h, space, heat, dhw, flux_of(walk))
                if np.any(full):
                    space, dhw, heat = _walk_inputs(self, taken, dhw, p_max)
                    end.clear()
                    walk = walk_of(end_state=end)
            # The achieved objective, ranking valve schedules and descent arms (combi: at the published walk's flux). The priced
            # shortfall beside it reads the hot water as planned, at its own draw: a shared step's loss would outbid comfort.
            tank = walk_of(weather=replace(sky, dhw_alone=True))[4] if self.model.params.cop_partload_derate else walk[4]
            flux = flux_of(walk) if combi else None
            return SimpleNamespace(
                flux=flux, full=full, space=space, dhw=dhw, status=status, heat=heat, walk=walk, end=end,
                kept=_arm_state(self), unpriced=None,
                objective_value=float(objective(
                    space, dhw, flux, self._space_avail,
                )), dhw_breach_cost=hot_water_breach_cost(self._dhw_requirement, tank, prices) * self.config.price_weight)

        shipped = _shipped_arm(self, arm_through, h.branch_descents, h.serve_from)
        shipped = _late_arm(self, h, planner, dhw_draw_rates, arm_through, shipped, p_max)
        optimal_space, optimal_dhw, status, heat_space = shipped.space, shipped.dhw, shipped.status, shipped.heat
        published_end, achieved_objective = shipped.end, shipped.objective_value
        room_temps, slab_temps, upper_temps, lower_temps, dhw_temps, buffer_temps, wood_temps, source_kw = shipped.walk

        baseline_dhw, baseline_cost, predicted_cost, dhw_cost = (
            planner._baseline_dhw_economics(
                outdoor_temps, n_steps, dhw_setpoint,
                paid_cost_of, baseline_power, heat_space, optimal_dhw, h.humidity,
                self._combi_dhw_fraction,
            )
        )

        # Settle up the heat the optimized plan left unstored at the horizon end.
        # The baseline reference ends with a tank at setpoint, so compare against
        # that rather than against the optimized tank's own starting point.
        # The plan's end is its published trajectory's last state; a space-only
        # replay skipped the coil's wood debit (R9 D2-s2-03).
        baseline_end.dhw_temperature = dhw_setpoint
        optimized_end = published_end[0]
        # The tank only has to satisfy the requirement in force at the end of
        # the horizon. Outside a demand window that is the idle minimum, so a
        # cold tank at midnight is not treated as borrowed heat.
        deferred_cost = self._settle_horizon(
            h, weather, comfort_targets, _sharing_wood_side(baseline_end, optimized_end), optimized_end,
            float(paid_cost_of(baseline_power)),
            dhw_caps=self._settlement_caps(
                outdoor_temps, dhw_cap=float(dhw_floor_temps[-1]), humidity=h.humidity, room_heat_kw=h.room_heat_kw,
            ),
        )
        fuel_cost = _planned_fuel_sek(h, source_kw)
        savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())

        t_elapsed = (_time_mod.monotonic() - t_start) * 1000

        dhw_plan = _shipped_cycle(self, dhw_plan, step_hours)
        dhw_active_steps = int(np.sum(optimal_dhw > 0.1))
        _LOGGER.info(
            "DHW+Space optimization completed in %.0fms: cost=%.2f (DHW=%.2f in "
            "%d steps), baseline=%.2f, savings=%s%%, windows=%s",
            t_elapsed, predicted_cost, dhw_cost, dhw_active_steps, baseline_cost,
            savings_pct(baseline_cost, savings),
            dhw_plan.windows_text or "always",
        )

        result = self._build_result(
            h,
            space_power=optimal_space,
            trajectories=(room_temps, slab_temps, upper_temps, lower_temps),
            buffer_temps=buffer_temps,
            wood_temps=wood_temps,
            objective_value=achieved_objective,
            status=status,
            predicted_cost=predicted_cost,
            baseline_cost=baseline_cost,
            savings=savings,
            deferred_cost=deferred_cost,
            fuel_cost=fuel_cost,
            baseline_power=baseline_power + baseline_dhw,
            dhw_power=optimal_dhw,
            dhw_temps=dhw_temps,
            dhw_cost=dhw_cost,
            combi_dhw_fraction=self._combi_dhw_fraction,
            dhw_in_window=dhw_plan.in_window,
            dhw_ready=dhw_plan.ready_temps,
            dhw_legionella_step=dhw_plan.legionella_step,
            dhw_floors=dhw_floor_temps,
            source_kw=source_kw,
            zone_walk=self._zone_walk(h, heat_space, shipped.flux, optimal_dhw),
            predictive_info=dhw_plan_info(self.model, dhw_plan, optimal_dhw, step_hours, dt),
        )
        result.dhw_cop = heat_price.dhw_cops(planner, h.outdoor_temps, h.humidity, dhw_temps, self._combi_dhw_fraction)
        result.dhw_breach_cost, result.unpriced_space, result.full_steps = shipped.dhw_breach_cost, shipped.unpriced, shipped.full
        return result

    def _settlement_caps(
        self, outdoor_temps: np.ndarray, dhw_cap: float | None = None,
        humidity: np.ndarray | None = None, room_heat_kw: np.ndarray | None = None,
    ) -> dict[str, float]:
        """Temperatures above which stored heat is worth nothing.

        Heat carried past the horizon is only an asset up to the point where it
        is actually needed. A house sitting at 25 °C in July because the sun
        heated it is not holding 4 °C of useful charge, and settling that up
        would charge the optimizer for failing to be as overheated as the
        reference. Cap every store at what the comfort target and the hot water
        requirement genuinely call for.
        """
        p = self.model.params
        out_mean = float(np.mean(outdoor_temps))
        room_means = (
            tuple(float(np.mean(column)) for column in np.asarray(room_heat_kw, dtype=float).T)
            if room_heat_kw is not None and len(room_heat_kw) else None
        )
        caps = zone_caps(p, self.target, out_mean, room_means)
        slab_cap = max(caps.values()) if p.nzone_active else caps["slab"]
        # The buffer tank needs its own ceiling, and it is much higher than the
        # slab's.
        #
        # The cap exists to stop *passive* overheating being counted as charge:
        # a house at 25 C in July is not holding useful heat. That reasoning does
        # not transfer to a tank. A tank only gets hot because the pump
        # deliberately heated it, and the valve stops it overheating anything, so
        # every degree in it is heat that will genuinely be used.
        #
        # Sharing the slab's cap made the tank invisible as a store: with a slab
        # ceiling near 28 C, charging a tank from 45 C to 70 C was credited with
        # 0.0 kWh of the 21.8 kWh actually stored. Charging was pure cost with no
        # modelled benefit, which is why every starting point descended to the
        # same no-storage plan.
        if p.buffer_is_store:
            # Valued up to the ceiling the plan can actually charge to, not
            # the raw safety rating. The rating is where the simulation's
            # clamp and the cap-refusal loop stop the tank — but reaching it
            # requires the pump to out-run the house's standing draw and the
            # tank's own loss at an ever-worsening flow-derated COP, and in
            # cold weather a real pump cannot. Settling the full distance to
            # 70 °C charged every plan for failing to hold a temperature no
            # plan could reach, an asymmetry the room cap (the target, not
            # the comfort ceiling) never had.
            ceiling = self._buffer_charge_ceiling(out_mean, mean_humidity(humidity), room_means)
            # Heat ALREADY in the tank above the charging ceiling is real:
            # it was paid for, and draining it displaces bought electricity
            # at the derated COP. Capping the value at the ceiling alone let
            # a plan drain a pre-charged tank (a mild evening's 60 °C before
            # a cold snap) to the ceiling with zero settlement — re-creating
            # the tail-dumping this term exists to prevent, in exactly the
            # regime storage matters most (v4.0.5 review). The floor at the
            # solve's initial temperature keeps the deficit direction
            # honest too: no plan can charge past the ceiling, so the
            # unavoidable decay from a hot start prices every candidate
            # identically and only the drained difference separates them.
            initial = self._initial_buffer_temp
            if initial is not None:
                ceiling = min(
                    float(p.buffer_max_temp), max(ceiling, float(initial))
                )
            caps["buffer"] = ceiling
        else:
            # Without a valve the tank cannot be charged at all, and below the
            # store threshold (item 27) it holds too little to matter, so its
            # cap cannot change any decision. Left alone so these paths stay
            # byte-for-byte identical.
            caps["buffer"] = slab_cap
        if p.two_tank_modelled:
            # The wood tank is a genuine store too (issue #40): a burn's heat
            # still in it at the horizon end displaces bought heat exactly as
            # the buffer's does. Report-only and symmetric, like every
            # settlement figure -- the objective's terminal cost deliberately
            # excludes it (nobody refills it with electricity, so crediting
            # it there would create a hoarding incentive with no refill cost).
            caps["wood"] = WOOD_TANK_MAX_TEMP
        if dhw_cap is not None:
            caps["dhw"] = dhw_cap
        return caps

    def _buffer_charge_ceiling(
        self, out_mean: float, humidity: float | None = None,
        room_heat_kw: Sequence[float] | None = None,
    ) -> float:
        """The tank temperature the pump can still charge past, °C.

        The bound the solve actually operates under. The simulation's clamp
        sits at ``buffer_charge_max_c``, but the tank only rises while the pump's
        thermal output at the tank's own flow temperature exceeds the house's
        standing draw plus the tank's standby loss — and the flow-derated COP
        falls as the tank warms, so in cold weather that balance closes below
        the rating and no schedule can push further. Bisection on the net
        charge rate, which is monotone decreasing in tank temperature; the
        answer is the rating whenever the pump still out-runs the drains
        there (every mild-weather case, where this changes nothing).
        """
        p = self.model.params
        hi = float(p.buffer_charge_max_c)
        # Below the flow reference no derate applies and the tank is just the
        # hydronic loop; heat down there is always chargeable.
        lo = max(20.0, float(p.cop_flow_reference_temp))
        if hi <= lo:
            return hi
        # The learned leakage scale rides along: the dynamics and the battery
        # view both apply it, and a learned-leaky house that omitted it here
        # got an optimistic ceiling — the one direction this bound must not
        # err (v4.0.5 review).
        # What the valve keeps feeding the house while the tank charges: the
        # standing demand at the comfort target, the same steady-state frame
        # as the settlement caps themselves.
        q_house = _deduct_room_heat(steady_loss_kw(p, self.target, out_mean) - p.internal_gains, room_heat_kw)

        def net(temp: float) -> float:
            cop = self.model.marginal_cop(
                out_mean, "buffer", store_temp=temp, humidity=humidity
            )
            heat: float = delivered_heat_kw(p, cop, p.max_electrical_power)
            return heat - q_house - max(0.0, float(buffer_loss_kw(p, temp)))

        if net(hi) > 0.0:
            return hi
        if net(lo) <= 0.0:
            return lo
        for _ in range(32):
            mid = 0.5 * (lo + hi)
            if net(mid) > 0.0:
                lo = mid
            else:
                hi = mid
        return lo

    def _deferred_energy_cost(
        self,
        baseline_end: ThermalState,
        optimized_end: ThermalState,
        prices: np.ndarray,
        outdoor_temps: np.ndarray,
        include_dhw: bool = False, caps: dict[str, float] | None = None,
        humidity: np.ndarray | None = None, source_price: float | None = None,
    ) -> float:
        """Cost of restoring the heat the optimized plan left unstored.

        Nothing beyond the horizon is penalised, so the optimizer will happily
        coast the house (and tank) down as the window closes. That heat is
        borrowed, not saved, and counting it as a saving is what makes the
        savings figure drift upwards. Value the difference at the price the
        heat would actually be bought back at, which is the cheapest part of the
        upcoming window rather than the average.

        Symmetric: a surplus is credited exactly as a deficit is charged, since
        the argument that forbids a credit against a thermostat forbids a charge
        just as much; one-sided, the figure understated itself whenever the
        building's own mass ended warmer than a thermostat would have left it.

        What makes the credit safe is ``caps``: every store is already limited
        to the temperature above which its heat is of no further use, so this
        cannot pay out for a house that merely overheated in the sun.

        Note this figure is reported, not optimised -- it reaches
        ``predicted_savings`` and the sensors, and never the objective, which
        prices its own end state through ``_terminal_cost``. Changing it makes
        the number honest; it does not change a single plan.
        """
        stored_gap = self._stored_thermal_energy(
            baseline_end, include_dhw, caps
        ) - self._stored_thermal_energy(optimized_end, include_dhw, caps)

        out_mean = float(np.mean(outdoor_temps))
        hum_mean = mean_humidity(humidity)
        cop = max(self.model.compute_cop(out_mean, humidity=hum_mean), 1e-3)
        # Heat is topped up when it is cheap, so settle at a low percentile
        # rather than the mean; using the mean would over-charge the optimizer
        # for heat it would obviously buy back in a cheap hour. The same
        # percentile prices a credit, where it errs the other way and is the
        # conservative choice: heat already in store displaces whatever the next
        # window would have paid, which is the average and not the cheap tail.
        refill_price = _refill_price(prices)
        electrical = stored_gap / cop

        # The tank shares of the gap re-price at the COP of the temperatures
        # the gap spans (``heat_price.tank_span_per_cop``, ADR-R12-052), as the
        # simulation would charge to put the heat back. Written as corrections
        # on the plain-COP total so every store still priced at the plain
        # curve keeps the historical arithmetic bit for bit.
        p = self.model.params
        caps = caps or {}

        # (store, mass, reference end, plan end); a combi store already
        # counted as the buffer is not counted again as DHW.
        tanks: list[tuple[str, float, float, float]] = []
        if mixing_valve.buffer_modelled(p.several_zones, p.mixing_valve_mode):
            tanks.append(("buffer", p.buffer_tank_thermal_mass,
                          baseline_end.buffer_tank_temperature,
                          optimized_end.buffer_tank_temperature))
        if include_dhw and not (p.dhw_store.combi and mixing_valve.buffer_modelled(p.several_zones, p.mixing_valve_mode)):
            tanks.append(("dhw", p.dhw_store.capacity_kwh_per_c,
                          baseline_end.dhw_temperature, optimized_end.dhw_temperature))
        for store, mass, ref_end, plan_end in tanks:
            ends = _capped_value(ref_end, caps, store), _capped_value(plan_end, caps, store)
            gap = mass * (ends[0] - ends[1])
            cop_at = _tank_cop(self.model, store, out_mean, hum_mean)
            if store == "buffer" and not p.buffer_is_store:
                # Too small to plan around: the COP of its cap, as it always was.
                if (cop_store := cop_at(caps.get(store))) != cop:
                    electrical += gap / cop_store - gap / cop
            elif cop_at(max(ends)) != cop:
                electrical += mass * heat_price.tank_span_per_cop(cop_at, ends[1], ends[0]) - gap / cop
        cost = float(_bought_back(p, electrical, stored_gap, len(prices), self.config.dt_hours) * refill_price)
        if include_dhw and source_price is not None:
            # ``source_price`` heats space, never the tank: it caps the house's share alone (#4001).
            house = [self._deferred_energy_cost(baseline_end, optimized_end, prices, outdoor_temps, caps=caps,
                                                humidity=humidity, source_price=sp) for sp in (None, source_price)]
            return cost - house[0] + house[1]
        return cap_deferred_cost(cost, stored_gap, source_price)

    def reference_day(self, inputs: SolveInputs) -> tuple[list[Any], float]:
        """The thermostat's setpoints over the week ``inputs``' horizon opens and
        the electricity it draws holding them on that week's average day, kWh;
        no solve (#2257).

        The what-if's figure for a schedule change is this energy differenced
        between two schedules, so it carries nothing but the schedule
        (``whatif``'s THE REFERENCE DAY): each distinct day of the seven is
        looped twice and the second pass, started where the first ended, is the
        one counted; every weather series is its mean over the horizon's first
        day. Weather and setpoints are ``optimize``'s own (``_horizon_weather``,
        ``_step_clock``, ``_build_comfort_bounds``).

        With zone groups a setpoint is one figure per group.

        A horizon under a day prices no day: the energy is nan.
        """
        series, dt = inputs.forecast, self.config.dt_hours
        n_steps = min(len(series.prices), len(series.outdoor_temps), self.config.n_steps)
        day = min(n_steps, int(round(24.0 / dt)))
        weather = _day_mean_weather(_horizon_weather(series, n_steps), day)
        week: list[Any] = []
        day_kwh: dict[tuple[Any, ...], float] = {}
        for offset in range(7):
            when, hours = _step_clock((inputs.start_time or datetime.now()) + timedelta(days=offset), day, dt)
            comfort = self._build_comfort_bounds(hours, day, None, None, when)[0]
            targets = tuple(_baseline_targets(comfort, day, self.target))
            week.extend(targets)
            if day * dt >= 24.0 and targets not in day_kwh:
                _, settled = self._compute_baseline_power(weather, inputs.state, dt, comfort)
                power, _ = self._compute_baseline_power(weather, inputs.state, dt, comfort, start=settled)
                day_kwh[targets] = float(np.sum(power)) * dt
        return week, sum(day_kwh.get(tuple(week[k:k + day]), math.nan) for k in range(0, 7 * day, day)) / 7.0

    def _compute_baseline_power(
        self,
        weather: WeatherSeries,
        initial_state: ThermalState,
        dt: float,
        comfort_targets: np.ndarray | None = None,
        start: ThermalState | None = None,
    ) -> tuple[np.ndarray, ThermalState]:
        """Simulate a conventional thermostat following the comfort schedule.

        This is the reference the reported savings are measured against, so it
        has to behave like a real thermostat in the same physics as the
        optimized schedule. Anything it wastes is reported to the user as a
        saving, so the controller is built from the model's own steady state
        rather than from a heuristic.

        The thermostat tracks the plan's own per-step comfort targets — the
        schedule the user set, not the comfort the plan delivered (#2492). A
        flat ``target_temp`` around the clock booked a configured night
        setback as optimizer savings — value any thermostat delivers.

        Heat is delivered to the slab and only reaches the room on the
        following step, so power is set by a cascade: the slab is driven to the
        temperature that sustains the setpoint, with a proportional term that
        pulls the room back if it has drifted.

        The thermostat starts from the state it would have kept, not from
        ``initial_state`` (``_thermostat_held_state``, #2255): a thermostat
        running all along never inherits the optimiser's coasted or
        pre-heated house, whose recovery transient the settlement booked.

        The reference has no wood: no wood tank, no fire, no refill coil, on
        every house (owner ruling, 2026-11-04). The actual stays metered, so
        wood's heat counts in the saving and firewood's estimated cost is
        subtracted from it (``_planned_fuel_sek``; owner ruling, 2026-12-02).

        ``start`` replaces that held state: ``reference_day``'s second pass
        starts where its first ended. No solve passes it.

        Returns the power schedule and the final state, whose stored heat the
        caller settles at the horizon's end.
        """
        outdoor_temps = weather.outdoor_temps
        wind_speeds = weather.wind_speeds
        precipitation = weather.precipitation
        solar_radiation = weather.solar_radiation
        humidity = weather.humidity
        assert wind_speeds is not None and precipitation is not None
        assert solar_radiation is not None
        n_steps = len(outdoor_temps)
        p = self.model.params

        baseline_power = np.zeros(n_steps)
        targets = _baseline_targets(comfort_targets, n_steps, self.target)
        hums = [None] * n_steps if humidity is None else np.asarray(humidity, float).tolist()
        k_slab = p.slab_heat_transfer_floored
        state = start if start is not None else _thermostat_held_state(
            self.model, initial_state, weather, targets[0], dt)

        for i in range(n_steps):
            target = targets[i]
            required_thermal = max(0.0, _thermostat_demand(
                self.model, state, target, outdoor_temps[i], wind_speeds[i],
                precipitation[i], solar_radiation[i], dt, k_slab,
            ))

            hum_i = hums[i]
            cop = _reference_cop(self.model, state, outdoor_temps[i], hum_i)
            # No clamp to the pump's minimum (below it a pump cycles; a step's energy
            # is its average power): a clamp burnt min_electrical_power * 24 h per day
            # on a house needing no heat. No clip at 0: demand floors at 0 above.
            power = min(power_for_heat_kw(p, cop, required_thermal), p.max_electrical_power)
            baseline_power[i] = power

            state = self.model.simulate_step(
                state, power, outdoor_temps[i],
                wind_speeds[i], precipitation[i], solar_radiation[i], dt,
                humidity=hum_i,
            )

        return baseline_power, state

    def _start_anchor(
        self, baseline_power: np.ndarray, weather: WeatherSeries, initial_state: ThermalState,
        dt: float, comfort_targets: np.ndarray | None,
    ) -> np.ndarray:
        """The reference schedule the solver's starts anchor on. On a two-zone
        house it opens with the floors level (``_level_held_state``), so where
        the booked reference opens moves the saving and no plan (ADR-R12-052)."""
        if not self.model.params.several_zones:
            return baseline_power
        return self._compute_baseline_power(weather, initial_state, dt, comfort_targets, start=_level_held_state(
            self.model, initial_state, weather, _baseline_target(comfort_targets, 0, self.target)))[0]

    def _settle_horizon(
        self,
        h: _Horizon,
        weather: WeatherSeries,
        reference_targets: np.ndarray,
        baseline_end: ThermalState,
        optimized_end: ThermalState,
        space_baseline_cost: float,
        dhw_caps: dict[str, float] | None = None,
    ) -> float:
        """The stored-heat settlement both solve paths book: the end's, less the start's.

        ``dhw_caps`` settles the tank at the end too; the start, holding the
        tanks as measured, is bounded by the house's end alone.
        """
        caps = self._settlement_caps(h.outdoor_temps, humidity=h.humidity, room_heat_kw=h.room_heat_kw)
        source_price = end_price(h.second_source, h.source_cost)
        house_end = self._deferred_energy_cost(
            baseline_end, optimized_end, h.money_prices, h.outdoor_temps,
            caps=caps, humidity=h.humidity, source_price=source_price)
        end = house_end if dhw_caps is None else self._deferred_energy_cost(
            baseline_end, optimized_end, h.money_prices, h.outdoor_temps,
            include_dhw=True, caps=dhw_caps, humidity=h.humidity, source_price=source_price)
        held_over = self._deferred_energy_cost(
            baseline_end, optimized_end, h.money_prices, h.outdoor_temps,
            caps=None, humidity=h.humidity, source_price=source_price)
        return end - self._start_gap_cost(
            h.initial_state, weather, reference_targets, h.money_prices, h.outdoor_temps,
            caps, h.humidity, space_baseline_cost, EndGap(house_end, held_over), source_price,
        )

    def _start_gap_cost(
        self,
        initial_state: ThermalState,
        weather: WeatherSeries,
        comfort_targets: np.ndarray | None,
        prices: np.ndarray,
        outdoor_temps: np.ndarray,
        caps: dict[str, float],
        humidity: np.ndarray | None,
        space_baseline_cost: float,
        end: EndGap,
        source_price: float | None = None,
    ) -> float:
        """The start's side of the stored-heat settlement (#2255), netted off the end's.

        The thermostat starts held and the plan measured, so their start gap is
        valued as the end's. A colder start is credited at the end's ``caps``; a
        warmer one is debited what its heat could displace (#2492): the space
        heat the thermostat buys plus the end's credit (``end.cost`` below 0),
        never more -- a summer house's passive warmth displaced nothing.
        ``source_price`` values it at the space source's price, as the end's.
        ``end.held_over`` is the end's gap uncapped: heat the plan still holds at
        the end displaced nothing, so a warmer start is debited only the excess given up.
        """
        held = _held_reference(self.model, initial_state, weather, comfort_targets, self.target, self.config.dt_hours)
        capped, uncapped = (self._deferred_energy_cost(
            held, initial_state, prices, outdoor_temps, caps=c, humidity=humidity, source_price=source_price) for c in (caps, None))
        displaced = max(0.0, space_baseline_cost) + max(0.0, -end.cost)
        start = min(capped, uncapped)
        given_up = max(0.0, min(0.0, end.held_over) - start) + max(0.0, -end.cost)
        return max(start, -min(displaced, given_up))

    def _stored_thermal_energy(
        self,
        state: ThermalState,
        include_dhw: bool = False,
        caps: dict[str, float] | None = None,
    ) -> float:
        """Thermal energy stored in the building mass (and optionally the tank).

        Used to settle up at the end of the horizon. The optimizer is free to
        run the house and tank down towards the end of the window because
        nothing past the horizon is penalised, and without this correction that
        borrowed heat is reported as a saving even though it has to be paid back
        in the next window.

        ``caps`` limits each store to the temperature above which the heat is of
        no further use, so that passive overheating is not mistaken for charge.
        """
        p = self.model.params
        caps = caps or {}

        stored = stored_heat_kwh(p, state, caps)
        if p.several_zones and p.two_tank_modelled and state.wood_tank_temperature is not None:
            # Symmetric with the buffer: heat still in the wood tank at
            # the horizon end is heat the next window does not buy.
            stored += p.wood_tank_thermal_mass * _capped_value(state.wood_tank_temperature, caps, "wood")
        if mixing_valve.buffer_modelled(p.several_zones, p.mixing_valve_mode):
            stored += p.buffer_tank_thermal_mass * _capped_value(state.buffer_tank_temperature, caps, "buffer")
        if include_dhw and not (p.dhw_store.combi and mixing_valve.buffer_modelled(p.several_zones, p.mixing_valve_mode)):
            stored += p.dhw_store.capacity_kwh_per_c * _capped_value(state.dhw_temperature, caps, "dhw")
        return float(stored)

    def _replay_end_state(
        self,
        initial_state: ThermalState,
        power_schedule: np.ndarray,
        weather: WeatherSeries,
        dt: float,
        valve_targets: np.ndarray | None = None,
    ) -> ThermalState:
        """Final state after running a power schedule through the model.

        The optimizer's own trajectories only carry the room and slab, so a
        state rebuilt from them silently falls back to defaults for the zone and
        buffer temperatures. Replaying the schedule keeps every part of the
        state consistent with the model in both single and two-zone mode.
        ``weather`` is the plan's, its free heat and priced source included.
        """
        outdoor_temps, external_heat_kw, humidity, second_source, room_heat_kw = (
            weather.outdoor_temps, weather.external_heat_kw, weather.humidity,
            weather.second_source, getattr(weather, "room_heat_kw", None))
        wind_speeds, precipitation, solar_radiation = weather_or_calm(
            len(power_schedule), weather.wind_speeds, weather.precipitation, weather.solar_radiation)
        state = initial_state
        room_rows: Any = [None] * len(power_schedule) if room_heat_kw is None else [
            tuple(row) for row in np.asarray(room_heat_kw, dtype=float).tolist()]
        for i in range(len(power_schedule)):
            state = self.model.simulate_step(
                state, float(power_schedule[i]), outdoor_temps[i],
                wind_speeds[i], precipitation[i], solar_radiation[i], dt,
                external_heat_kw=float(external_heat_kw[i]) if external_heat_kw is not None else 0.0,
                valve_target=float(valve_targets[i]) if valve_targets is not None else None,
                humidity=step_humidity(humidity, i),
                source=None if second_source is None else second_source.at(i),
                room_heat_kw=room_rows[i],
            )
        return state

    def _power_to_setpoints(
        self, power_schedule: np.ndarray, times: Sequence[datetime | None]
    ) -> list[float]:
        """Each step's power as a temperature between the floor in force at its time and ``max_temp``."""
        setpoints: list[float] = []
        for power, when in zip(power_schedule, times):
            low = self.config.in_force_at(when).min_temp
            p_norm = _power_fraction(power, self.model.params)
            setpoints.append(round(float(low + p_norm * (self.config.max_temp - low)), 1))
        return setpoints

    def _power_to_displace_schedule(
        self,
        power_schedule: np.ndarray,
        outdoor_temps: np.ndarray,
        forecast_analysis: dict[str, Any] | None = None,
    ) -> list[float]:
        """Map optimized power to ECL110 displace values with PID-aware smoothing."""
        p = self.model.params
        d_min = p.ecl110_displace_min
        d_max = p.ecl110_displace_max

        solar_reduction = (forecast_analysis or {}).get("solar_reduction_factor", 1.0)
        wind_factor = (forecast_analysis or {}).get("wind_anticipation_factor", 1.0)
        rain_factor = (forecast_analysis or {}).get("rain_anticipation_factor", 1.0)

        displacement_bias = (
            (wind_factor - 1.0) * 3.0
            + (rain_factor - 1.0) * 4.0
            - (1.0 - solar_reduction) * 5.0
        )

        raw_displace: list[float] = []
        for i, power in enumerate(power_schedule):
            p_norm = _power_fraction(power, p)
            displace = d_min + p_norm * (d_max - d_min)

            if i < int(max(1, 8 / self.config.dt_hours)):
                displace += displacement_bias

            out_t = outdoor_temps[i] if i < len(outdoor_temps) else outdoor_temps[-1]
            if out_t < 0:
                displace += min(2.0, abs(out_t) * 0.08)

            raw_displace.append(float(np.clip(displace, d_min, d_max)))

        tau = p.ecl110_pid_tau_hours
        alpha = float(np.clip(self.config.dt_hours / tau, 0.0, 1.0))
        effective = 0.0
        filtered: list[float] = []
        for cmd in raw_displace:
            effective = effective + alpha * (cmd - effective)
            filtered.append(round(float(np.clip(effective, d_min, d_max)), 1))

        return filtered

    def _power_to_heat_pump_schedule(
        self,
        space_power_schedule: np.ndarray,
        dhw_power_schedule: np.ndarray | None = None,
    ) -> list[bool]:
        """ON/OFF supply-enable decisions: ON when the step books heat.

        The plan's own running rule, owned by ``planned_draws_run``. This used
        to decide at half the pump's minimum electrical power -- the threshold
        a METER reading needs, which ``on_threshold_kw`` still owns -- and on a
        fixed-speed pump that is half the rating, so the switch path switched
        off steps whose heat the same plan's trajectory, cost and published
        savings booked as delivered (R9 D12-s2-01, #1644 P2). A step below the
        modulation floor is duty cycling within the step, which is what the
        solve's own bounds say: the pump is commanded on for it and its own
        thermostat cycles it, while the objective prices the chatter.
        """
        return planned_draws_run(space_power_schedule, dhw_power_schedule)

    def _idle_action(self, when: datetime | None = None) -> CurrentAction:
        """The do-nothing action at ``when``: shared by the empty-plan branch and
        the pre-horizon clamp so the two fallbacks cannot drift apart."""
        return {
            "power": self.model.params.min_electrical_power,
            "setpoint": self.config.in_force_at(when).target_temp,
            "mode": "idle",
            "price": 0.0,
            "heat_pump_on": False,
            "displace_value": 0.0,
            "space_reason": None,
            "dhw_reason": None,
        }

    def get_current_action(
        self, result: OptimizationResult, current_time: datetime
    ) -> CurrentAction:
        """Get the current recommended action from the optimization result."""
        if not result.timestamps:
            return self._idle_action(current_time)

        # Instants, not wall clocks (R9 D14-s4-01): Home Assistant hands every
        # datetime in one ZoneInfo, and CPython subtracts and compares two that
        # share a tzinfo as naive wall time, so across a DST transition a
        # 15-minute step read as 75 and the autumn fold matched the wrong step.
        now_s = current_time.timestamp()
        starts = [ts.timestamp() for ts in result.timestamps]
        if now_s < starts[0]:
            # A pre-horizon clock (NTP step back, restored stale plan) would
            # fall through the loop below to the LAST step — the 24h-ahead
            # slot where terminal-value charging lives. Clamp to step 0 only
            # while the gap is within one step length; beyond that the plan
            # says nothing about now, so idle like the empty-plan branch.
            step_s = starts[1] - starts[0] if len(starts) > 1 else 900.0
            if starts[0] - now_s > step_s:
                return self._idle_action(current_time)
            i = 0
        else:
            for i, start_s in enumerate(starts):
                if i + 1 < len(starts):
                    if start_s <= now_s < starts[i + 1]:
                        break
                else:
                    i = len(result.timestamps) - 1
                    break

        power = result.power_schedule[i]
        setpoint = result.optimal_setpoints[i]
        price = result.prices[i]
        displace_value = (
            result.displace_schedule[i]
            if result.displace_schedule and i < len(result.displace_schedule)
            else 0.0
        )
        # The plan's own running rule, never the meter's threshold, so a step
        # this action declares off is a step the plan booked no heat for
        # (R9 D12-s2-01); one owner for every reader of the plan's switch.
        heat_pump_on = plan_step_runs(result, i)

        p_norm = _power_fraction(power, self.model.params)

        # The band is the SPACE circuit's, but "off" means the pump is off
        # (#1499): a space step below the band's first rung still runs, and
        # a step where only DHW books a draw is hot_water.
        space_on = planned_draw_runs(power)
        if not heat_pump_on:
            mode = "off"
        elif not space_on:
            mode = "hot_water"
        elif p_norm < 0.4:
            mode = "eco"
        elif p_norm < 0.7:
            mode = "normal"
        elif p_norm < 0.9:
            mode = "pre_heat"
        else:
            mode = "boost"

        action: CurrentAction = {
            "power": round(power, 2),
            "setpoint": setpoint,
            "mode": mode,
            "price": round(price, 4),
            "power_normalized": round(p_norm, 2),
            "heat_pump_on": bool(heat_pump_on),
            "displace_value": float(displace_value),
        }
        # T6: the reason codes for THIS step ride with the action, so
        # the settlement can tag every booked SEK with why the plan
        # wanted that draw, and the why-now drivers with them. This method
        # already owns the one search for the step covering now; re-deriving
        # the index at settle time would be a second chance to disagree.
        action.update(slot_drivers.step_reasons(result, i))

        # The valve target for this step, under a hold schedule; it rides with
        # the action for the same reason, never re-derived by the actuator.
        if result.valve_target_schedule and i < len(result.valve_target_schedule):
            action["valve_target"] = round(
                float(result.valve_target_schedule[i]), 1
            )
        if result.upper_setpoints and i < len(result.upper_setpoints):
            action["upper_setpoint"] = result.upper_setpoints[i]
        if result.lower_setpoints and i < len(result.lower_setpoints):
            action["lower_setpoint"] = result.lower_setpoints[i]
        if result.solar_gain_trajectory and i < len(result.solar_gain_trajectory):
            action["solar_gain_kw"] = round(result.solar_gain_trajectory[i], 3)
        if result.dhw_power_schedule and i < len(result.dhw_power_schedule):
            dhw_power = result.dhw_power_schedule[i]
            action["dhw_power"] = round(dhw_power, 2)
            action["dhw_heating_active"] = dhw_power > 0.1
        if result.combi_dhw_fraction is not None:
            action["combi_dhw_fraction"] = result.combi_dhw_fraction
        action.update(_settlement_at(result, i))
        if result.dhw_temp_trajectory and i < len(result.dhw_temp_trajectory):
            action["dhw_temperature"] = round(result.dhw_temp_trajectory[i], 1)
        if (dhw_target := result.predictive_info.get("dhw_target_temperature")) is not None:
            action["dhw_target_temperature"] = dhw_target

        if result.predictive_info:
            info = result.predictive_info
            action["solar_reduction_factor"] = round(info.get("solar_reduction_factor", 1.0), 2)
            action["wind_anticipation_factor"] = round(info.get("wind_anticipation_factor", 1.0), 2)
            action["pre_heat_urgency"] = round(info.get("pre_heat_urgency", 0.0), 2)

        return action


def optimize_in_process(
    optimizer: "HeatPumpOptimizer", inputs: SolveInputs
) -> OptimizationResult:
    """Picklable ``optimize`` entry for the worker process; lambdas are not.

    ``subprocess.Popen`` (via ``process_worker.py``) has to pickle the
    callable. The coordinator's three executor lambdas could not cross
    that boundary (#199 #290).
    """
    return optimizer.optimize(inputs=inputs)
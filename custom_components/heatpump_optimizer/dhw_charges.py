"""Hot-water charges the pump would start and run, for the planner's plan.

The stage ``DhwPlanner._build_dhw_requirements`` calls after the floor
repair under the pump's start condition (``dhw_start.place_startable``).
The commit (:func:`commit_charges`), on a solve that plans runs
(:class:`ChargeRuns`): the plan as charges that run at the pump's floor or
above, chosen between the store program's plan (:class:`_StoreProgram`)
and the lifted one. Each is kept only where the pump would start its
charges under the same start condition.

Also what no plan of a horizon may break.

Pure computation over arrays and the planner's own tank walk; the planner
is passed in, never imported at run time.
"""
from __future__ import annotations

import pickle
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace
from functools import partial
from typing import TYPE_CHECKING, Any, Callable, NamedTuple
from weakref import WeakKeyDictionary

import numpy as np

from . import runs, work
from .const import CREDIT_HOLD_MARGIN_K
from .dhw_start import STARTABLE_ROUNDS, drop_unstartable, startable_steps
from .thermal_model import dhw_charge_kw, dhw_heat_kw, dhw_heat_per_cop_kw, dhw_power_kw, step_humidity

if TYPE_CHECKING:
    from .dhw_planner import DhwPlanner, _DhwPlanContext
    from .thermal_model import ThermalModel, WeatherSeries


#: How far under a floor a tank may read and still hold it, K: the planners'
#: shortfall tolerance (``DhwPlanner._dhw_shortfall``) and the commit's.
SHORTFALL_K = 0.05
#: The store program's temperature cell, K, and the spacing of its COP table.
#: Constants from the contributor's spike on one install, not measured
#: thresholds: the grid decides how cheap a committed plan is, never whether
#: it ships, which is :func:`charge_refusal`'s on the planner's own walk.
_STORE_GRID_K = 0.25
_COP_KNOT_K = 1.0
#: How far inside its bounds the program keeps its store, K, so the rating
#: clamp trims no committed step on the walk. The linear store and the walk
#: differ by about a thousandth of a kelvin along the fixtures' plans
#: (``dev/audit/harnesses/r11_honest_dhw_runs.py``, ``stores``).
_STORE_MARGIN_K = 0.02


def shortfall_price(prices: np.ndarray) -> float:
    """One kelvin of hot water short for one step, in ``prices``' currency: the cost LP's slack price."""
    return 1000.0 * (float(np.max(np.abs(prices))) + 1.0)


def hot_water_gaps(requirement: Any, temps: Any, *, dead_band: float = SHORTFALL_K) -> np.ndarray:
    """How far the tank sits under each step's requirement, K: ``temps`` one longer leads with the
    initial tank temperature, which is not a planned one and is dropped; gaps within ``dead_band`` read 0.0."""
    req, planned = np.asarray(requirement, dtype=float), np.asarray(temps, dtype=float)
    planned = planned[1:] if planned.size > req.size else planned
    steps = min(planned.size, req.size)
    return np.asarray(np.where((g := req[:steps] - planned[:steps]) <= dead_band, np.minimum(g, 0.0), g))


class Requirement(np.ndarray):
    """What a build asks the tank to hold at the end of each step, degC. ``owed`` is that less a disinfection cycle's run-up:
    the way to the cycle, which each build places by itself, so no plan pays for the way, only for the cycle it misses and its hold."""

    owed: np.ndarray


def owed_gaps(requirement: Any, temps: Any, *, dead_band: float = SHORTFALL_K) -> np.ndarray:
    """``hot_water_gaps`` under what a plan pays for missing (``Requirement.owed``), a plain requirement as it stands."""
    return hot_water_gaps(getattr(requirement, "owed", requirement), temps, dead_band=dead_band)


def hot_water_breach_cost(requirement: Any, temps: Any, prices: np.ndarray) -> float:
    """A walk's hot-water shortfall at ``shortfall_price``: each step short by more than
    ``SHORTFALL_K`` pays its gap, K, as the cost LP's slack does; zero where every step holds."""
    gaps = owed_gaps(requirement, temps)
    return shortfall_price(prices) * float(np.sum(np.maximum(0.0, gaps))) if gaps.size else 0.0


def charge_refusal(
    candidate: np.ndarray,
    start_below: np.ndarray | None,
    temps_of: Callable[[np.ndarray], np.ndarray],
    held: np.ndarray,
    charge_running: bool = True,
) -> tuple[str, int] | None:
    """Why the commit may not ship ``candidate``, or ``None`` where it may.

    ``("start", step)``: on the candidate's own walk the pump would not start
    the charge that opens there (:func:`drop_unstartable` removes it).
    ``("floor", step)``: the walk falls under ``held``, the floors the
    uncommitted plan held, by more than the planners' tolerance. With no
    start condition known every charge is taken to start; a charge at the
    first step starts only while ``charge_running`` says one is under way
    or the tank is below its start temperature there.
    """
    if start_below is not None:
        lost = np.flatnonzero(drop_unstartable(candidate, start_below, temps_of, charge_running) != candidate)
        if lost.size:
            return "start", int(lost[0])
    short = np.flatnonzero(temps_of(candidate)[1 : candidate.size + 1] < held - SHORTFALL_K)
    return ("floor", int(short[0])) if short.size else None


def charges_run(plan: np.ndarray, floor: float, tails: bool) -> bool:
    """Every charging step of ``plan`` runs at ``floor`` or above; with
    ``tails``, a charge's last step may end inside it, at any level."""
    on, low = plan > 0.0, (plan > 0.0) & (plan < floor - 1e-9)
    ends = np.r_[False, on[:-1] & ~low[:-1]] & ~np.r_[on[1:], False]
    return not bool(np.any(low & ~(ends & tails)))


def whole_charges(charge_runs: ChargeRuns | None, plan: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """``mask``, the steps a suppression would zero, without the steps of any
    charge it does not cover whole, on a solve that plans runs. A committed
    charge is suppressed whole or kept whole, so no fragment is left shorter
    than a run or under the floor. ``mask`` itself on a solve that does not."""
    if charge_runs is None:
        return mask
    on, kept = np.r_[False, plan > 0.0, False], mask.copy()
    for a, b in zip(np.flatnonzero(on[1:] & ~on[:-1]), np.flatnonzero(~on[1:] & on[:-1])):
        kept[a:b] &= bool(np.all(mask[a:b]))
    return kept


def beside_series(derate: float, space_demand: np.ndarray | None, n_steps: int) -> np.ndarray | None:
    """The space draw planned in each step's hot water, kW: ``space_demand``
    clipped at 0, cut or padded to ``n_steps``, at a part-load derate; else
    ``None``, and every charge is sized at its own draw."""
    if not derate or space_demand is None:
        return None
    drawn = np.clip(np.asarray(space_demand, dtype=float)[:n_steps], 0.0, None)
    return np.pad(drawn, (0, n_steps - drawn.size))


def walk_beside(beside_kw: np.ndarray | None) -> dict[str, np.ndarray]:
    """The tank walk's space draw beside the charge, passed only where there is one."""
    return {} if beside_kw is None else {"beside_kw": beside_kw}


#: How far either side of a contended step space heating may look for spare
#: compressor capacity when hot water displaces it, hours. Beyond a few hours
#: the building has lost the heat, so a cheap slot that far off is no substitute.
_DHW_REFILL_WINDOW_HOURS = 6.0


def refill_premium(
    prices: np.ndarray, demand: np.ndarray, p_total_max: float, dt: float
) -> tuple[np.ndarray | None, np.ndarray | None]:
    """The compressor's headroom beside ``demand``, kW per step, and what a kWh
    of displaced space heating costs on top of the step's own price; both
    ``None`` where no step would pay a premium.

    Displaced heat is re-bought in the cheapest nearby step with spare capacity.
    The search is local, so the building can still carry the heat to where it
    was needed.
    """
    n_steps = len(prices)
    headroom = np.clip(p_total_max - demand, 0.0, None)
    spare = demand < p_total_max - 1e-6
    window = max(1, int(round(_DHW_REFILL_WINDOW_HOURS / max(dt, 1e-6))))
    premium = np.zeros(n_steps)
    for j in range(n_steps):
        lo = max(0, j - window)
        hi = min(n_steps, j + window + 1)
        local = spare[lo:hi]
        if local.any():
            refill = float(np.min(prices[lo:hi][local]))
        else:
            refill = float(np.max(prices[lo:hi]))
        premium[j] = max(0.0, refill - float(prices[j]))
    return (headroom, premium) if np.any(premium > 1e-9) else (None, None)


def padded(values: Any, n: int) -> np.ndarray:
    """``values`` as ``n`` floats, NaN past its end, so no comparison holds there."""
    out = np.full(n, np.nan)
    if values is not None:
        m = min(n, len(values))
        out[:m] = np.asarray(values[:m], dtype=float)
    return out


def forced_off_with(
    forced_off: np.ndarray | None, off_steps: Any, n_steps: int
) -> np.ndarray:
    """``forced_off`` with the quiet Off window's steps OR'd in (#1910).

    The one place the off mask is fitted to the horizon: cut to
    ``n_steps``, padded False, and merged with whatever pins and blocks
    already forced off. All-zero on no off steps is fine — the callers
    gate on ``off_steps is not None`` for the semantics, not the mask.
    """
    mask = np.asarray(off_steps, dtype=bool)[:n_steps]
    if mask.size < n_steps:
        mask = np.concatenate(
            [mask, np.zeros(n_steps - mask.size, dtype=bool)]
        )
    if forced_off is None:
        return mask
    return forced_off | mask


def with_placement_ban(
    forced_off: np.ndarray | None, ban: np.ndarray | None, n_steps: int
) -> np.ndarray | None:
    """``forced_off`` with a caller's placement ban OR'd in; unchanged with none.

    The optimizer's duty-switch candidate enters here and nowhere else: unlike
    ``off_steps`` a ban moves no disinfection step, and a manual force-on pin
    inside it still wins, because the pins are overlaid after the placement.
    """
    return forced_off if ban is None else forced_off_with(forced_off, ban, n_steps)


def legionella_off_mask(off_steps: Any, n_steps: int) -> np.ndarray | None:
    """The Off window as a horizon mask, or None when there is no window."""
    if off_steps is None:
        return None
    return forced_off_with(None, off_steps, n_steps)


def legionella_charge(
    n_steps: int, p_dhw_run: float, off: np.ndarray | None
) -> np.ndarray:
    """Flat-out DHW power for the reach simulation, zero on Off steps.

    The tank cannot heat during an Off window. A reach computed as if
    those steps ran would call a step reachable that the window then
    deletes, and the cycle would never be bought.
    """
    power = np.full(n_steps, p_dhw_run)
    if off is None:
        return power
    # ``np.where(None, ...)`` is the full array, so this guard would be
    # equivalent to its absence. Indexing None is not, and that is the
    # difference the reach is refusing: no window is not an Off mask.
    off = off.astype(bool)
    return np.where(off, 0.0, power)


def place_legionella_step(
    prices: np.ndarray, first: int, limit: int, off: np.ndarray | None
) -> int | None:
    """Cheapest step in ``[first, limit)`` the Off window leaves runnable.

    When that slice is entirely off, the earliest later free step: the
    cycle is bought in the steps that remain. None when none remain.
    With no window this is ``first + argmin(prices[first:limit])``.
    """
    if off is None:
        return first + int(np.argmin(prices[first:limit]))
    window = off[first:limit]
    if bool(np.all(window)):
        later = np.flatnonzero(~off[first:])
        if later.size == 0:
            return None
        return first + int(later[0])
    scored = np.array(prices[first:limit], dtype=float, copy=True)
    scored[window] = np.inf
    return first + int(np.argmin(scored))


def run_levels(
    p_max: float, p_min: float, clamped: bool, caps: Any, off_steps: Any
) -> tuple[float, float, Any]:
    """A hot-water block's run power and lowest planned level, and the Off mask
    ``off_steps`` widened by every step whose cap ``caps`` (kW per step) leaves
    a block no room.

    The block runs at 0.8 of nameplate, or at the pump's minimum where that is
    higher; a minimum over nameplate raises nothing. It is planned down to 0.6
    of the floor (at least ``runs.LEAST_HOT_WATER_KW``), and the commit stage lifts a clamped
    install's charges onto its floor (:func:`commit_charges`). A step capped under the floor (clamped)
    or under that lowest level is off for hot water, its energy bought
    elsewhere. The rest bound the run by their minimum (never over the line),
    and the 0.1 kW planning floor still wins below it.
    """
    lowest = max(runs.LEAST_HOT_WATER_KW, p_min * 0.6)
    off = runs.off_under_floor(off_steps, caps, p_min if clamped else lowest)
    run = max(0.1, p_max * 0.8, p_min if p_min <= p_max else 0.0)
    usable = np.asarray([] if caps is None else caps, dtype=float)
    if off is not None:
        fitted = np.asarray(off, dtype=bool)[: usable.size]
        usable = usable[~np.pad(fitted, (0, usable.size - fitted.size))]
    if usable.size:
        run = max(0.1, min(run, float(np.min(usable))))
    return run, min(run, lowest), off


def forced_off_steps(pins: Any, blocked: bool, off_steps: Any, n_steps: int) -> np.ndarray | None:
    """The steps hot water may not run in, by a person's pin, the pump's mode or a limit; ``None`` with none.

    The planners must know these up front: overlaid on a finished schedule they deleted the energy in those steps
    without moving it anywhere, and the tank missed its requirement. A force-on pin is an overlay on the schedule, as
    it adds energy. ``blocked``, the pump's mode making no hot water, enters through the same door as a pin, so the
    requirement stays visibly unmet; unlike a pin it is never released (``optimize``'s docstring). So does a quiet Off
    window or a cap with no room, ``off_steps`` (#1910): its energy is bought in the steps that remain.
    """
    forced_off: np.ndarray | None = None
    if pins is not None:
        off = padded(pins, n_steps) < 0.5
        forced_off = off if off.any() else None
    if blocked:
        forced_off = np.ones(n_steps, dtype=bool)
    return forced_off if off_steps is None else forced_off_with(forced_off, off_steps, n_steps)


def room_kw(pins: Any, blocked: bool, off_steps: Any, caps: Any, n_steps: int, params: Any, clamped: bool) -> list[float]:
    """The most hot water may draw in each step under the bounds of a solve, kW; 0 where one of them forbids it.

    By the rules the plan itself is made by, :func:`run_levels` and :func:`forced_off_steps`. A charge the pump control
    carries into a step the plan left idle is held to it (``duty_switch.carried``). ``pins`` are the person's own: an off
    order the solve was freed from, to keep the tank safe, still stands in a step the plan then books nothing in.
    """
    top = params.max_electrical_power
    _run, _lowest, off_steps = run_levels(top, params.min_electrical_power, clamped, caps, off_steps)
    room = np.full(n_steps, top) if caps is None else np.fmin(padded(caps, n_steps), top)
    off = forced_off_steps(pins, blocked or not params.dhw_enabled, off_steps, n_steps)
    shut: list[float] = (room if off is None else np.where(off, 0.0, room)).tolist()
    return shut


class ChargeRuns(NamedTuple):
    """What a solve that plans runs hands the planner (``optimizer._engaged``):
    a start's price, whether the compressor runs at solve time, and whether
    the install can only run at its floor or above. ``None`` on a solve that
    plans duty-cycle averages, whose hot-water plan is left as planned."""

    start_cost: float
    running: bool
    clamped: bool


#: Each planner's COP columns. A planner serves one solve at most, and a column dies with it.
_COP_COLUMNS: WeakKeyDictionary[Any, dict[bytes, np.ndarray]] = WeakKeyDictionary()


def _cop_column(planner: DhwPlanner, ctx: _DhwPlanContext, temp: float) -> np.ndarray:
    """Every step's COP with the tank held at ``temp``, computed once per planner."""
    columns = _COP_COLUMNS.setdefault(planner, {})
    key = pickle.dumps((temp, ctx.n_steps, ctx.outdoor_temps, ctx.humidity))
    if key not in columns:
        columns[key] = planner._dhw_cop_profile(ctx.outdoor_temps, np.full(ctx.n_steps, temp), ctx.humidity)
    return columns[key]


class _StoreProgram:
    """The cheapest charges that keep the planner's linear store in bounds:
    ``runs``' program with the tank temperature as its scalar.

    The state is the run or pause length and the tank on a
    :data:`_STORE_GRID_K` grid. A step pauses (``_DhwPlanContext.coast``) or
    charges at the pump's floor or at the run power, at the planning price
    and the COP of the cell's temperature. A charge that would pass the
    ceiling fills the tank to it instead, at the level that takes, where
    that is the floor or above. Under the floor it does so only as a run's
    last step, which ends inside it (the contributor's tail), and only on an
    install that can end a run at any moment. The bounds are the caller's floors
    and, on a charging step, ceilings; a forced-off step stays off, and a
    start is made only where the caller says the pump would make one.

    What a start pays inside the program is ``start_cost`` less the share of
    it the space plan's step before already carries (``runs.running_share``):
    an estimate that steers the search. The committed plan is priced by the
    start count of the combined draw, in :func:`commit_charges`.
    """

    def __init__(
        self,
        planner: DhwPlanner,
        ctx: _DhwPlanContext,
        asked: np.ndarray,
        tank: tuple[float, np.ndarray],
        bounds: tuple[np.ndarray, np.ndarray],
        forced_off: np.ndarray | None,
        space: np.ndarray,
    ) -> None:
        charge, self.params = planner.charge_runs, planner.model.params
        assert charge is not None
        self.ctx, self.asked, (self.initial, self.draws), (self.floors, self.ceilings) = ctx, asked, tank, bounds
        n, floor = ctx.n_steps, runs.floor_kw(self.params.min_electrical_power)
        self.floor, self.levels = floor, sorted({floor, ctx.p_dhw_max})
        self.tails, self.running = not charge.clamped, charge.running
        self.lo = float(np.floor(min(self.initial, float(np.min(self.floors))))) - _COP_KNOT_K
        self.knots = np.arange(
            self.lo, float(np.ceil(max(self.initial, float(np.max(self.ceilings))))) + 2.0 * _COP_KNOT_K, _COP_KNOT_K)
        self.cop = np.array([_cop_column(planner, ctx, t) for t in self.knots])
        self.forced = np.where(np.zeros(n, dtype=bool) if forced_off is None else forced_off[:n], 0.0, np.nan)
        before = np.r_[1.0 if charge.running else 0.0, runs.running_share(space, floor)[:-1]]
        self.start_price = charge.start_cost * (1.0 - before)

    def _held(self, k: int, level: Any) -> Any:
        """``level``, no higher than step ``k`` may be planned at."""
        return level if self.ctx.top_kw is None else np.minimum(level, self.ctx.top_kw[k])

    def _rise(self, k: int, temp: Any, level: float) -> Any:
        """K a whole step ``k`` at ``level`` kW adds to a tank at ``temp``."""
        beside = 0.0 if self.ctx.beside_kw is None else self.ctx.beside_kw[k]
        heat = dhw_heat_kw(self.params, np.interp(temp, self.knots, self.cop[:, k]), temp, level, level + beside)
        return heat * self.ctx.dt / self.ctx.c_dhw

    def _to_ceiling(self, k: int, temp: Any) -> tuple[Any, Any]:
        """The level that takes a tank at ``temp`` to step ``k``'s ceiling
        by the step's end, kW, and where there is one: a whole step at the
        run power would pass the ceiling and a part of one reaches it."""
        room = self.ceilings[k] - _STORE_MARGIN_K - self.ctx.coast(self.draws, k, temp)
        share = room / self._rise(k, temp, self.levels[-1])
        fills = (share > 0.0) & (share < 1.0)
        cop = np.interp(temp, self.knots, self.cop[:, k])
        beside = 0.0 if self.ctx.beside_kw is None else self.ctx.beside_kw[k]
        full = dhw_heat_per_cop_kw(self.params, temp, self.levels[-1], cop, beside)
        return dhw_power_kw(self.params, temp, np.where(fills, share, 0.0) * full, cop, beside), fills

    def _actions(self, k: int) -> tuple[list[runs.Action], list[runs.Action]]:
        """What step ``k`` may do in a run and in a pause. In a run: each
        level, and the fill to the ceiling where its level is the floor or
        above. In a pause: idle, and the tail, a fill under the floor that
        ends the run before it."""
        ctx, price, floor = self.ctx, float(self.ctx.prices[k]) * self.ctx.dt, self.floor
        ran, paused = runs.tie_break(bool(self.asked[k] > 0.0))

        def at(level: float) -> runs.Action:
            level = self._held(k, level)
            return lambda temp, _ran: (ctx.coast(self.draws, k, temp) + self._rise(k, temp, level), price * level + ran)

        def idle(temp: np.ndarray, _ran: bool) -> tuple[np.ndarray, Any]:
            return ctx.coast(self.draws, k, temp), paused

        def fill(temp: np.ndarray, ran_before: bool, tail: bool = False) -> tuple[np.ndarray, Any]:
            level, fills = self._to_ceiling(k, temp)
            fills = fills & (level <= self._held(k, level))
            under = level < floor - 1e-9
            fills = fills & (under & (level >= ctx.min_run_power) & ran_before if tail else ~under)
            return (
                np.where(fills, self.ceilings[k] - _STORE_MARGIN_K, ctx.coast(self.draws, k, temp)),
                np.where(fills, price * level + ran, np.inf),
            )

        pauses: list[runs.Action] = [idle, partial(fill, tail=True)] if self.tails else [idle]
        return [*(at(level) for level in self.levels), fill], pauses

    def plan(self, may_start: np.ndarray) -> np.ndarray | None:
        """The program's plan, kW per step, or ``None`` where no mask keeps
        the store in bounds."""
        n, dt = self.ctx.n_steps, self.ctx.dt
        lengths = (runs.steps_at_least(runs.MIN_RUN, dt), runs.steps_at_least(runs.MIN_PAUSE, dt))
        width = int(round((self.knots[-1] - self.lo) / _STORE_GRID_K)) + 1
        cost = np.full((sum(lengths), width), np.inf)
        temp = np.zeros_like(cost)
        row = lengths[0] - 1 if self.running else sum(lengths) - 1
        cell = int(round((self.initial - self.lo) / _STORE_GRID_K))
        cost[row, cell], temp[row, cell] = 0.0, self.initial
        trail = []
        for k in range(n):
            work.current().charge(work.PROGRAM_STEP_UNITS)

            def place(t: np.ndarray, charged: bool, k: int = k) -> tuple[np.ndarray, np.ndarray]:
                j = np.rint((t - self.lo) / _STORE_GRID_K).astype(np.int64)
                inside = (t >= self.floors[k] - SHORTFALL_K + _STORE_MARGIN_K) & (j >= 0) & (j < width)
                if charged:
                    inside &= t <= self.ceilings[k] - _STORE_MARGIN_K + 1e-9
                return np.clip(j, 0, width - 1), np.where(inside, 0.0, np.inf)

            cost, temp, back = runs.advance(
                cost, temp, runs.state_moves(*lengths, self.forced[k], bool(may_start[k])),
                self._actions(k), float(self.start_price[k]), place, lengths[0])
            trail.append(back)
        if not np.isfinite(cost).any():
            return None
        mask, action = runs.read_back(trail, cost, lengths[0])
        out, at = np.zeros(n), np.array([self.initial])
        for k in range(n):
            if mask[k] or action[k]:
                out[k] = self._held(k, self.levels[action[k]] if mask[k] and action[k] < len(self.levels) else float(
                    self._to_ceiling(k, at)[0][0]))
            at = self._actions(k)[0 if mask[k] else 1][action[k]](at, True)[0]
        return out


    def accepted(
        self, may_start: np.ndarray, fits: Callable[[np.ndarray | None], Any]
    ) -> np.ndarray | None:
        """The program's plan as ``fits`` passes it, where the pump would
        start it: a charge ``fits`` refuses for its start clears that step
        and the program runs again, at most :data:`STARTABLE_ROUNDS` times."""
        for _ in range(STARTABLE_ROUNDS):
            fitted = fits(self.plan(may_start))
            if fitted is None or isinstance(fitted, np.ndarray):
                return fitted
            if fitted[0] != "start":
                break
            may_start[fitted[1]] = False
        return None


def run_cost(ctx: _DhwPlanContext, charge: ChargeRuns | None, floor: float, space: np.ndarray, plan: np.ndarray) -> float:
    """What ``plan`` costs to run: its energy at the planning prices and, where runs are planned, the starts of the draw
    it makes together with ``space``, so a charge beside a space run is no start."""
    energy = float(np.sum(ctx.prices * plan) * ctx.dt)
    return energy if charge is None else energy + charge.start_cost * runs.start_count(space + plan, floor, charge.running)


def commit_charges(
    planner: DhwPlanner,
    plan: np.ndarray,
    store: tuple[_DhwPlanContext, float, np.ndarray],
    limits: tuple[np.ndarray, np.ndarray],
    forced_off: np.ndarray | None,
    start_below: np.ndarray | None,
    space_demand: np.ndarray | None,
    charge_running: bool = True,
) -> np.ndarray:
    """The planner's finished, uncommitted ``plan`` as charges the pump can
    run, on a solve that plans runs (``planner.charge_runs``). ``plan``
    itself on one that does not, where its cap is under the floor, and where
    it already runs and no start has a price. The finding and the program
    are Bankaifan's (pull request 3529).

    The candidates are the store program's plan and the lifted plan (each
    step under the floor raised to it), each clamped to the rating and kept
    only if every charge runs (:func:`charges_run`) and
    :func:`charge_refusal` passes it on its own walk. The cheapest ships
    (:func:`run_cost`). With no candidate, ``plan``,
    which ``place_startable`` already left startable. ``start_below`` and
    ``charge_running`` are the floor repair's: the start condition
    (``dhw_start.dhw_start_temps``) and whether a charge is under way at
    solve time (``ThermalState.dhw_charge_under_way``).
    """
    charge, floor = planner.charge_runs, runs.floor_kw(planner.model.params.min_electrical_power)
    ctx, tank = store[0], store[1:]
    if charge is None or ctx.p_dhw_max < floor or ctx.c_dhw <= 0.0 or not np.any(plan > 0.0):
        return plan
    if not charge.start_cost > 0 and charges_run(plan, floor, not charge.clamped):
        return plan
    temps_of = partial(planner._ctx_temps, ctx, *tank)
    walk = temps_of(plan)
    held = np.minimum(limits[0], walk[1:])
    space = np.zeros(ctx.n_steps) if space_demand is None else np.clip(space_demand, 0.0, None)

    def fits(candidate: np.ndarray | None) -> np.ndarray | tuple[str, int] | None:
        """``candidate`` as the rating leaves it, or why it may not ship."""
        if candidate is None:
            return None
        candidate = planner._ctx_clamp(ctx, tank[0], tank[1], limits[1], candidate)
        if not charges_run(candidate, floor, not charge.clamped):
            return "level", 0
        return charge_refusal(candidate, start_below, temps_of, held, charge_running) or candidate

    program = _StoreProgram(planner, ctx, plan, tank, (held, np.maximum(limits[1], walk[1:])), forced_off, space)
    proposed = (
        program.accepted(startable_steps(plan, walk, start_below, charge_running), fits),
        fits(np.where((plan > 0.0) & (plan < floor), floor, plan)),
    )
    return min((c for c in proposed if isinstance(c, np.ndarray)), key=partial(run_cost, ctx, charge, floor, space), default=plan)


def dhw_charges_kw(
    model: ThermalModel, tank: tuple[float, np.ndarray], dhw_kw: np.ndarray, weather: WeatherSeries,
    space_kw: np.ndarray | None, dt_hours: float,
) -> np.ndarray:
    """Each step's hot-water charge (``thermal_model.dhw_charge_kw``) under the plan ``dhw_kw``, kW, on the tank that plan walks.

    ``tank`` is its start and its draws. ``space_kw`` holds the space schedule, or one row per schedule; it is read only
    where a part-load derate prices a charge at both legs' level. Each row then charges a tank of its own, so no row
    reads another (``lockstep``)."""
    (start_c, draws), dhw = tank, np.asarray(dhw_kw, dtype=float)
    both = model.params.cop_partload_derate and not weather.dhw_alone and space_kw is not None
    beside = np.asarray(space_kw, dtype=float).T if both else None
    heat, on = np.zeros((dhw.size, *(() if beside is None else beside.shape[1:]))), np.flatnonzero(dhw)
    # Nothing past the last charge's start is read.
    temps = model.simulate_dhw_only(
        start_c, dhw[:on[-1]] if on.size else dhw[:0], weather.outdoor_temps, draws, dt_hours, weather.humidity, beside)
    for i in on.tolist():
        heat[i] = dhw_charge_kw(
            model, temps[i], dhw[i], float(weather.outdoor_temps[i]), step_humidity(weather.humidity, i),
            None if beside is None else dhw[i] + beside[i], dt_hours)
    return heat.T


def tank_shared(model: ThermalModel) -> bool:
    """Whether the house's own heat moves the hot-water tank: a coil in the wood tank."""
    return bool(model.params.dhw_coil_active)


def planned_tank(
    model: ThermalModel, walk: Any, walk_of: Callable[..., Any], dhw: np.ndarray, weather: WeatherSeries,
    start_c: float, draws: np.ndarray, dt_hours: float,
) -> Any:
    """The tank under the hot-water plan ``dhw`` at its own draw's level.

    The plan's ``walk`` already holds it where no part-load derate prices the
    level of both circuits. Otherwise a tank of its own is walked alone, and
    a shared one with the house (``walk_of``).
    """
    alone = model.params.cop_partload_derate
    if walk is not None and not alone:
        return walk[4]
    if tank_shared(model):
        return walk_of(weather=replace(weather, dhw_alone=True))[4]
    return model.simulate_dhw_only(start_c, dhw, weather.outdoor_temps, draws, dt_hours, weather.humidity)


def shows_a_cycle(tank_c: Sequence[float], target_c: float) -> bool:
    """Whether a plan's own tank reaches the disinfection temperature, within the credit's margin."""
    return any(temp >= target_c - CREDIT_HOLD_MARGIN_K for temp in tank_c[1:])


def ship_charges(
    planner: DhwPlanner, plan: np.ndarray, store: tuple[_DhwPlanContext, float, np.ndarray],
    limits: tuple[np.ndarray, np.ndarray], forced_off: np.ndarray | None, start_below: np.ndarray | None,
    space_demand: np.ndarray | None, charge_running: bool = True,
) -> np.ndarray:
    """The planner's finished ``plan`` committed (:func:`commit_charges`), held to the hour (:func:`hold_to_the_hour`) and
    settled (:func:`settle`).

    Held in every solve and for every store: the stages before only add heat or cut it, so none of them can make room
    before a missed step. Settled last, because every stage before buys for the plan as it found it."""
    plan = commit_charges(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running)
    ctx, ceiling = store[0], np.asarray(limits[1], dtype=float)
    plan, forced_off = plan if ctx.top_kw is None else np.minimum(plan, ctx.top_kw), ctx.off_or_held(forced_off)
    # The least block the stages before place. Where runs are planned a charge holds the pump's floor, as :func:`commit_charges` leaves it.
    block_kw = max(ctx.min_run_power, 0.0 if planner.charge_runs is None else min(
        ctx.p_dhw_max, runs.floor_kw(planner.model.params.min_electrical_power)))

    def walk(trial: np.ndarray, known: Sequence[float] = (store[1],), step: int = 0) -> np.ndarray:
        """The tank under ``trial``, ``known`` up to ``step``."""
        temps = np.empty(trial.size + 1)
        temps[:step + 1] = known[:step + 1]
        planner._dhw_extend_temps(temps, step, trial, ctx.outdoor_temps, store[2], ctx.dt, ctx.humidity)
        return temps

    def may_charge(trial: np.ndarray, temps: np.ndarray, hour: int) -> bool:
        """Not on a tank too warm for the pump to start on."""
        return bool(startable_steps(trial, temps, start_below, charge_running)[hour])

    plan = hold_to_the_hour(
        plan, walk, np.minimum(np.asarray(limits[0], dtype=float), ceiling), ceiling,
        block_kw, block_kw, may_charge,
        lambda trial: planner._clamp_dhw_to_capacity(
            trial, store[1], ctx.outdoor_temps, store[2], ctx.dt, ceiling, ctx.humidity), ctx.p_dhw_max, forced_off)
    space = np.zeros(ctx.n_steps) if space_demand is None else np.clip(space_demand, 0.0, None)
    return settle(
        _Yardstick(planner, store, limits, space, start_below, charge_running),
        plan, np.ones(ctx.n_steps, dtype=bool) if forced_off is None else ~forced_off)


#: What bounds the work of :func:`settle`, never what it decides by: changes kept in one plan, charges tried elsewhere and
#: the steps each is tried in, and how far ahead of a missed step heat for it is tried, steps.
_SETTLE_ROUNDS, _MOVED, _MOVED_TO, _ADDED_AHEAD = 24, 4, 8, 16
#: Steps one trial is walked before it is asked whether it already misses more (:meth:`_Yardstick.tried`).
_TRIED_AT_ONCE = 8
#: The least a change must save, in the prices' currency: under it two plans are one plan.
_SAVING = 1e-4


class _Judged(NamedTuple):
    """A plan on its own tank walk."""

    plan: np.ndarray
    temps: np.ndarray
    #: How far the tank ends under what it is asked, summed over the steps, K; a step within ``SHORTFALL_K`` holds its need,
    #: as it does for every stage before (:func:`hot_water_gaps`).
    missed: float
    #: :func:`run_cost` and the priced shortfall (:func:`hot_water_breach_cost`).
    cost: float


class _Yardstick:
    """What :func:`settle` judges every plan of one solve by: the commit's own cost, and the limits no plan may break."""

    def __init__(
        self, planner: DhwPlanner, store: tuple[_DhwPlanContext, float, np.ndarray], limits: tuple[np.ndarray, np.ndarray],
        space: np.ndarray, start_below: np.ndarray | None, charge_running: bool,
    ) -> None:
        self.ctx, self.tank, self.asked = store[0], store[1:], limits[0]
        self.planner, self.start_below, self.running = planner, start_below, charge_running
        self.ceiling = np.asarray(limits[1], dtype=float)
        self.need = np.minimum(np.asarray(limits[0], dtype=float), self.ceiling)
        charge = planner.charge_runs
        floor = runs.floor_kw(planner.model.params.min_electrical_power)
        self.lowest_kw, self.price_of = max(floor, self.ctx.min_run_power), partial(run_cost, self.ctx, charge, floor, space)

    def judge(self, plan: np.ndarray) -> _Judged:
        """``plan`` on a walk of the whole horizon."""
        return self._judged(plan, self.planner._ctx_temps(self.ctx, *self.tank, plan))

    def tried(self, plan: np.ndarray, kept: _Judged, top: np.ndarray) -> _Judged | None:
        """``plan`` walked from the first step where it leaves ``kept``; ``None`` from the stretch in which it misses more
        or passes ``top``."""
        temps = kept.temps.copy()
        for pos in range(int(np.argmax(plan != kept.plan)), plan.size, _TRIED_AT_ONCE):
            end = pos + _TRIED_AT_ONCE
            self.planner._dhw_extend_temps(
                temps, pos, plan[:end], self.ctx.outdoor_temps, self.tank[1], self.ctx.dt, self.ctx.humidity)
            if np.any(temps[pos + 1: end + 1] > top[pos:end]):
                return None
            if self._missed(temps[: end + 1]) > kept.missed + 1e-6:
                return None
        return self._judged(plan, temps)

    def _missed(self, temps: np.ndarray) -> float:
        return float(np.sum(np.maximum(hot_water_gaps(self.need[: temps.size - 1], temps), 0.0)))

    def _judged(self, plan: np.ndarray, temps: np.ndarray) -> _Judged:
        return _Judged(plan, temps, self._missed(temps), self.price_of(plan) + hot_water_breach_cost(self.asked, temps, self.ctx.prices))

    def runs_whole(self, plan: np.ndarray) -> bool:
        """Whether every charge is one the pump can run (:func:`charges_run`), on a solve that plans runs."""
        charge = self.planner.charge_runs
        return charge is None or charges_run(plan, self.lowest_kw, not charge.clamped)

    def idle_steps(self, judged: _Judged) -> np.ndarray:
        """The charging steps of a plan that the pump would stand idle in: on its tank it starts no charge there."""
        idle: np.ndarray = (judged.plan > 0.0) & ~startable_steps(judged.plan, judged.temps, self.start_below, self.running)
        return idle

    def may_replace(self, trial: _Judged, kept: _Judged) -> bool:
        """Whether ``trial`` (:meth:`tried`) is no worse for the pump than ``kept``: no charge left a fragment, and no step
        the pump stands idle in that it did not already leave idle. Every charge is asked, not the changed steps alone: a
        charge split, or a tank warmer by a little, takes a later one its start."""
        return bool(
            (self.runs_whole(trial.plan) or not self.runs_whole(kept.plan))
            and not np.any(self.idle_steps(trial) & ~(self.idle_steps(kept) & (trial.plan == kept.plan))))


def _changes(rule: _Yardstick, kept: _Judged, free: np.ndarray, served: np.ndarray) -> Iterator[np.ndarray]:
    """The plans one whole step away from ``kept``: a charge dropped, one of the dearest moved to a cheaper free step, and
    heat added ahead of a step that misses a need ``served`` says some plan meets."""
    plan, prices, highest = kept.plan, rule.ctx.prices, rule.ctx.p_dhw_max

    def put(step: int, level: float, emptied: int | None = None) -> np.ndarray:
        out = plan.copy()
        if emptied is not None:
            out[emptied] = 0.0
        out[step] = level
        return out

    charges = sorted(np.flatnonzero((plan > 0.0) & free).tolist(), key=lambda i: -prices[i] * plan[i])
    for i in charges:
        yield put(i, 0.0)
    idle = [k for k in np.argsort(prices, kind="stable").tolist() if free[k] and not plan[k] > 0.0]
    for i in charges[:_MOVED]:
        for k in [k for k in idle[:_MOVED_TO] if prices[k] < prices[i]]:
            yield put(k, max(float(plan[i]), rule.lowest_kw), emptied=i)
    short = np.flatnonzero((hot_water_gaps(rule.need, kept.temps) > 0.0) & served)
    if short.size:
        for k in range(max(0, int(short[0]) - _ADDED_AHEAD), int(short[-1]) + 1):
            for level in (rule.lowest_kw, highest):
                if free[k] and level > plan[k]:
                    yield put(k, level)


def settle(rule: _Yardstick, plan: np.ndarray, free: np.ndarray) -> np.ndarray:
    """``plan`` after whole steps of it are dropped, moved or added while that is cheaper and the tap misses no more.

    The stages before each add heat for a miss they found, at the pump's lowest level, and none of them takes back a step
    that a later one made needless or that a cheaper hour could hold (#5327, #5330, #5333). Here each round tries every
    such change (:func:`_changes`) on the plan as it ships and keeps the cheapest by ``rule``'s cost, in which missed hot
    water outranks money. Heat is added only for a need that full power in every ``free`` step would meet: the shortfall's
    price is so far above the power's that a need no plan can meet would buy power without end.
    """
    ctx = rule.ctx
    if rule.lowest_kw > ctx.p_dhw_max:
        return plan
    kept = rule.judge(np.array(plan, dtype=float))
    top = np.maximum(rule.ceiling, kept.temps[1:]) + 1e-6
    served = np.zeros(ctx.n_steps, dtype=bool)
    if kept.missed > 0.0:
        most = rule.planner._ctx_temps(ctx, *rule.tank, np.where(free, ctx.p_dhw_max, kept.plan))
        served = ~(hot_water_gaps(rule.need, most) > 0.0)
    for _ in range(_SETTLE_ROUNDS):
        best, under = None, kept.cost - _SAVING
        for change in sorted(_changes(rule, kept, free, served), key=rule.price_of):
            if rule.price_of(change) >= under:  # its walk, and every later one's, can only add to that
                break
            trial = rule.tried(change, kept, top)
            if trial is not None and trial.cost < under and rule.may_replace(trial, kept):
                best, under = trial, trial.cost
        if best is None:
            break
        kept = best
    return kept.plan


#: Missed steps one plan makes room for (:func:`hold_to_the_hour`); a plan short of more has another cause.
_HELD_HOURS = 8
#: Halvings that size the charge before a missed step, of at most the run power: under 1 W.
_ROOM_HALVINGS = 13


def _fill_level(fits: Callable[[float], bool], low: float, high: float) -> float:
    """The largest level in ``low`` to ``high``, kW, that ``fits``, where ``low`` does and more never fits better."""
    if fits(high):
        return high
    for _ in range(_ROOM_HALVINGS):
        middle = (low + high) / 2.0
        low, high = (middle, high) if fits(middle) else (low, middle)
    return low


def _hold_hour(
    plan: np.ndarray, walk: Callable[..., np.ndarray], temps: np.ndarray, hour: int, ceiling_c: float,
    lowest_kw: float, highest_kw: float,
) -> np.ndarray:
    """``plan``, whose own walk is ``temps``, with a charge at ``hour`` that leaves the tank at most at ``ceiling_c``.

    A whole step at ``lowest_kw``, and the last charge before it cut to what still leaves that step its room. Where
    none of it may stay, as in a tank that one lowest step nearly fills, the hour takes the whole charge, up to
    ``highest_kw``. The step is never more than the part that fills the tank: the pump's own thermostat ends it there."""
    charges = np.flatnonzero(plan[:hour] > 0.0)
    before = int(charges[-1]) if charges.size else None
    trial, most = plan.copy(), lowest_kw

    def fits(step: int, level: float) -> bool:
        trial[step] = level
        return bool(walk(trial[:hour + 1], temps, step)[hour + 1] <= ceiling_c)

    trial[hour] = lowest_kw
    if before is not None:
        full = float(plan[before])
        least = min(lowest_kw, full)
        if fits(before, least):
            trial[before] = _fill_level(partial(fits, before), least, full)
        else:
            trial[before], most = 0.0, highest_kw
        temps = walk(trial[:hour], temps, before)
    trial[hour] = _fill_level(partial(fits, hour), 0.0, most)
    return trial


def hold_to_the_hour(
    plan: np.ndarray, walk: Callable[..., np.ndarray], need: np.ndarray, ceiling: np.ndarray,
    lowest_kw: float, least_kw: float, may_charge: Callable[[np.ndarray, np.ndarray, int], bool],
    clamp: Callable[[np.ndarray], np.ndarray], highest_kw: float, forced_off: np.ndarray | None = None,
) -> np.ndarray:
    """``plan`` with room made for a step at ``lowest_kw``, never under ``least_kw``, where the tank misses ``need``.

    A tank filled to its ceiling ahead of the hour cools under it, and the top-up that would hold it is
    less than the pump's lowest level, which no stage may place in a full tank. So the charge before gives
    up what one lowest step at the missed hour puts back (:func:`_hold_hour`), and ``clamp`` takes from the later ones
    what the warmer tank has no room for. Kept only where the gaps together shrink, in a step not ``forced_off`` that
    ``may_charge`` allows on the new plan's own walk. No step may end more than ``SHORTFALL_K`` further under its
    need than in the best plan so far: the losses of several charges never add up.
    ``walk`` takes a plan and, where its tank is known up to a step, that tank and the step.
    """
    held = walk(plan)
    short = np.maximum(need - held[1:], 0.0)
    least_short = short
    for hour in np.flatnonzero(short > SHORTFALL_K)[:_HELD_HOURS]:
        if plan[hour] > 0.0 or short[hour] <= SHORTFALL_K or (forced_off is not None and forced_off[hour]):
            continue
        trial = _hold_hour(plan, walk, held, int(hour), float(ceiling[hour]), lowest_kw, highest_kw)
        room = clamp(trial)[hour + 1:]  # the warmer tank leaves the later charges less
        trial[hour + 1:] = np.where((room < trial[hour + 1:]) & (room < least_kw - 1e-9), 0.0, room)
        temps = walk(trial, held, int(np.argmax(trial != plan)))
        left = np.maximum(need - temps[1:], 0.0)
        if trial[hour] >= least_kw and may_charge(trial, temps, int(hour)) and np.all(left <= least_short + SHORTFALL_K) and float(np.sum(left)) < float(np.sum(short)) - 1e-3:
            plan, held, short, least_short = trial, temps, left, np.minimum(least_short, left)
    return plan

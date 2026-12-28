"""Hot-water charges the pump would start and run, for the planner's plan.

The stage ``DhwPlanner._build_dhw_requirements`` calls after the floor
repair under the pump's start condition (``dhw_start.place_startable``).
The commit (:func:`commit_charges`), on a solve that plans runs
(:class:`ChargeRuns`): the plan as charges that run at the pump's floor or
above, chosen between the store program's plan (:class:`_StoreProgram`)
and the lifted one. Each is kept only where the pump would start its
charges under the same start condition.

Also the greedy planner's walk to the first shortfall (:func:`walk_to_shortfall`), and what no plan
of a horizon may break (:class:`PlanLimits`).

Pure computation over arrays and the planner's own tank walk; the planner
is passed in, never imported at run time.
"""
from __future__ import annotations

import math
import pickle
import time
from collections.abc import Sequence
from dataclasses import dataclass, replace
from functools import partial
from typing import TYPE_CHECKING, Any, Callable, NamedTuple
from weakref import WeakKeyDictionary

import numpy as np

from . import runs, work
from .const import CREDIT_HOLD_MARGIN_K, DHW_LEGIONELLA_HOLD_MINUTES
from .dhw_start import STARTABLE_ROUNDS, drop_unstartable, startable_steps
from .thermal_model import dhw_heat_kw, dhw_heat_per_cop_kw, dhw_power_kw

if TYPE_CHECKING:
    from .dhw_planner import DhwPlanner, _DhwPlanContext
    from .thermal_model import DhwStore, ThermalModel, ThermalParameters, WeatherSeries


#: How far under a floor a tank may read and still hold it, K: the planners'
#: shortfall tolerance (``DhwPlanner._dhw_shortfall``) and the commit's.
SHORTFALL_K = 0.05
#: Steps the greedy planner's tank walk takes at a time on its way to the
#: first shortfall. Work only: any length buys the same charges.
WALK_STEPS = 8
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


@dataclass(frozen=True)
class PlanLimits:
    """What no plan of a horizon may break, per step, read off it once (``of``). The planner places a disinfection cycle by it, the
    walks heat a store by it, and the published plan of a combi store is held to it. What a store must reach is no limit of the
    horizon: each build asks it (``asked``)."""

    #: No hot water, whatever the user holds: the pump's mode makes none, an Off window, or a cap under the least the pump draws.
    hot_shut: np.ndarray
    #: A manual plan holds hot water off; heating on. A disinfection cycle alone goes over the first, with no other stretch in time.
    hot_held: np.ndarray
    heat_on: np.ndarray
    #: The most the pump draws, kW.
    top_kw: np.ndarray
    #: A combi store's net flux from heating with the pump at its most: how fast a disinfection cycle comes up.
    #: One for the whole solve, so no plan places the cycle where the store cannot be hot yet.
    cycle_exo_kw: np.ndarray | None = None

    @classmethod
    def of(cls, h: Any, p: ThermalParameters, clamped: bool) -> PlanLimits:
        """The limits of the horizon ``h`` for the plant ``p``, whose pump runs at its least draw or not at all where ``clamped``."""
        n, p_max = h.n_steps, p.max_electrical_power
        hot, heat = padded(h.dhw_pins, n), padded(h.space_pins, n)
        off = run_levels(p_max, p.min_electrical_power, clamped, h.power_caps_extra, h.off_steps)[2]
        return cls(np.full(n, bool(h.dhw_blocked)) | (padded(off, n) > 0.0), hot < 0.5, heat >= 0.5,
                   np.fmin(np.full(n, p_max), padded(h.power_caps_extra, n)))

    def beside(self, space: np.ndarray, dhw: np.ndarray) -> np.ndarray:
        """The space plan ``dhw`` leaves the pump the power for: on a combi store the heat is the same store's either way."""
        kept: np.ndarray = np.minimum(space, np.maximum(0.0, self.top_kw[:space.size] - dhw[:space.size]))
        return kept

    def asked(self, requirement: np.ndarray | None, store: DhwStore) -> np.ndarray | None:
        """What a disinfection cycle asks of a combi store, degC per step, where ``requirement`` takes one over the user's limit, else
        ``None``. A step hot water may not run at asks for nothing."""
        if not store.limited or requirement is None or float(np.max(requirement)) <= store.charge_max_temp:
            return None
        need: np.ndarray = np.where(self.hot_shut, 0.0, requirement[:self.hot_shut.size])
        return need


def hold_steps(store: DhwStore, dt: float) -> int:
    """The steps after a disinfection cycle's own that its charge stays on for the hold it is credited on: a combi store's,
    which the heating draws down within the hour."""
    return math.ceil(DHW_LEGIONELLA_HOLD_MINUTES / 60.0 / dt) if store.limited else 0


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


def off_for_a_cycle(off: np.ndarray | None, hold: int, hot: bool) -> np.ndarray | None:
    """The Off steps, and those a cycle cannot start at because one of its ``hold`` steps after it is Off. ``hot``: the
    tank already stands at the cycle's temperature, so the first step may still finish a hold begun before it."""
    if off is None or not hold:
        return off
    taken = off.astype(bool)
    for k in range(1, min(hold, off.size - 1) + 1):
        taken[:-k] |= off[k:].astype(bool)
    taken[0] = bool(off[0]) if hot else taken[0]
    return taken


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

    def _rise(self, k: int, temp: Any, level: float) -> Any:
        """K a whole step ``k`` at ``level`` kW adds to a tank at ``temp``."""
        beside, reads = 0.0 if self.ctx.beside_kw is None else self.ctx.beside_kw[k], self.ctx.charge_reads(self.draws, k, temp)
        heat = dhw_heat_kw(self.params, np.interp(temp, self.knots, self.cop[:, k]), reads, level, level + beside)
        return heat * self.ctx.dt / self.ctx.c_dhw

    def _to_ceiling(self, k: int, temp: Any) -> tuple[Any, Any]:
        """The level that takes a tank at ``temp`` to step ``k``'s ceiling
        by the step's end, kW, and where there is one: a whole step at the
        run power would pass the ceiling and a part of one reaches it."""
        room = self.ceilings[k] - _STORE_MARGIN_K - self.ctx.coast(self.draws, k, temp)
        share = room / self._rise(k, temp, self.levels[-1])
        fills = (share > 0.0) & (share < 1.0)
        cop = np.interp(temp, self.knots, self.cop[:, k])
        beside, reads = 0.0 if self.ctx.beside_kw is None else self.ctx.beside_kw[k], self.ctx.charge_reads(self.draws, k, temp)
        full = dhw_heat_per_cop_kw(self.params, reads, self.levels[-1], cop, beside)
        return dhw_power_kw(self.params, reads, np.where(fills, share, 0.0) * full, cop, beside), fills

    def _actions(self, k: int) -> tuple[list[runs.Action], list[runs.Action]]:
        """What step ``k`` may do in a run and in a pause. In a run: each
        level, and the fill to the ceiling where its level is the floor or
        above. In a pause: idle, and the tail, a fill under the floor that
        ends the run before it."""
        ctx, price, floor = self.ctx, float(self.ctx.prices[k]) * self.ctx.dt, self.floor
        ran, paused = runs.tie_break(bool(self.asked[k] > 0.0))

        def at(level: float) -> runs.Action:
            return lambda temp, _ran: (ctx.coast(self.draws, k, temp) + self._rise(k, temp, level), price * level + ran)

        def idle(temp: np.ndarray, _ran: bool) -> tuple[np.ndarray, Any]:
            return ctx.coast(self.draws, k, temp), paused

        def fill(temp: np.ndarray, ran_before: bool, tail: bool = False) -> tuple[np.ndarray, Any]:
            level, fills = self._to_ceiling(k, temp)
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
            if not k % 8:
                time.sleep(0)  # lets other threads in, as ``optimizer._gil_yield`` does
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
                out[k] = self.levels[action[k]] if mask[k] and action[k] < len(self.levels) else float(
                    self._to_ceiling(k, at)[0][0])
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


def walk_to_shortfall(
    planner: DhwPlanner, ctx: _DhwPlanContext, temps: np.ndarray, start: int, plan: np.ndarray, draw_rates: np.ndarray,
    requirement: np.ndarray, unreachable: set[int],
) -> int | None:
    """Refresh ``temps`` after ``start`` as far as the first step short of ``requirement`` and not ``unreachable``, all a
    round of the greedy planner reads; that step, or ``None`` with the whole horizon walked. ``temps`` up to ``start``
    holds, with no such step before it."""
    while start < plan.size:
        end = min(start + WALK_STEPS, plan.size)
        planner._dhw_extend_temps(
            temps, start, plan[:end], ctx.outdoor_temps, draw_rates, ctx.dt, ctx.humidity, ctx.tank_exo_kw)
        for i in np.flatnonzero(requirement[start:end] - temps[start + 1 : end + 1] > SHORTFALL_K):
            if start + int(i) not in unreachable:
                return start + int(i)
        start = end
    return None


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
    :func:`charge_refusal` passes it on its own walk. The cheapest ships:
    its energy at the planning prices plus the starts of the combined draw,
    so a charge beside a space run is no start. With no candidate, ``plan``,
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

    def cost(candidate: np.ndarray) -> float:
        starts = runs.start_count(space + candidate, floor, charge.running)
        return float(np.sum(ctx.prices * candidate) * ctx.dt) + charge.start_cost * starts

    program = _StoreProgram(planner, ctx, plan, tank, (held, np.maximum(limits[1], walk[1:])), forced_off, space)
    proposed = (
        program.accepted(startable_steps(plan, walk, start_below, charge_running), fits),
        fits(np.where((plan > 0.0) & (plan < floor), floor, plan)),
    )
    return min((c for c in proposed if isinstance(c, np.ndarray)), key=cost, default=plan)


def tank_shared(model: ThermalModel) -> bool:
    """Whether the house's own heat moves the hot-water tank: one store for both, or a coil in the wood tank."""
    return bool(model.params.dhw_store.combi or model.params.dhw_coil_active)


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


def combi_initial_state(params: ThermalParameters, state: Any) -> Any:
    """Unify a combi store's two initial temperature fields onto the buffer node."""
    if params.combi_tank_active and state.dhw_temperature != state.buffer_tank_temperature:
        return replace(state, dhw_temperature=state.buffer_tank_temperature)
    return state


def cut_combi_dhw(
    opt: Any, h: Any, limits: PlanLimits, draw_rates: Any, plans: tuple[np.ndarray, np.ndarray, np.ndarray],
    p_max: float, after: np.ndarray, trail: Any, ops: tuple[Callable[..., Any], Callable[..., float], Callable[..., Any]],
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Cut combi DHW steps above charge_max_temp and hand freed pump power to space unless space is pinned off, blocked, or capped."""
    p, store = opt.model.params, opt.model.params.dhw_store
    space, dhw, heat = plans
    joint_walk, power_for, walk_inputs = ops
    caps = None if h.power_caps is None else padded(h.power_caps, dhw.size)
    space_off = (padded(h.space_pins, dhw.size) < 0.5) | bool(h.space_blocked) | (False if caps is None else caps <= 0.0)
    for _ in range(dhw.size):
        walk = joint_walk(opt, h, draw_rates, heat, dhw, trail)
        high = walk[4][1:] - store.charge_max_temp
        steps = np.flatnonzero((high > 0.02) & (dhw > 1e-6) & after)
        if not steps.size:
            break
        k = int(steps[0])
        kept = float(dhw[k]) + power_for(opt, h, k, -float(high[k]), float(walk[4][k]), float(dhw[k]), float(heat[k]))
        new_d = kept if kept >= p.min_electrical_power else 0.0
        freed = 0.0 if space_off[k] else float(dhw[k]) - new_d
        dhw = np.where(np.arange(dhw.size) == k, new_d, dhw)
        cand = np.where(np.arange(space.size) == k, space + freed, space)
        space = limits.beside(cand if caps is None else np.fmin(cand, np.maximum(0.0, caps[:space.size])), dhw)
        space, dhw, heat = walk_inputs(opt, space, dhw, p_max)
    return space, dhw, heat


def combi_shortfall_steps(
    solve_space: Any, space_of: Any, arm: str, plan: tuple[np.ndarray, np.ndarray, str],
    ladder: tuple[float | None, float, int], checks: tuple[Callable[[np.ndarray, np.ndarray], bool], Callable[..., Any]],
) -> tuple[np.ndarray, np.ndarray, str, Any]:
    """Step a combi store's shortfall price from ``heat`` to ``full``, re-centering ``exo`` if still short or trimmed short."""
    space, dhw, status = plan
    heat, full, rounds = ladder
    short, trim = checks
    if heat is None:
        return space, dhw, status, space_of
    low = heat or full * 1e-3
    for price in full * (low / full) ** np.linspace(1.0, 0.0, rounds):
        space_of = partial(solve_space, arm=arm, short_price=float(price))
        space, status, _ = space_of(dhw, space)
        if np.any(dhw > 1e-6):
            sp_t, dw_t, ht_t = trim(space, dhw)
            if not np.allclose(dw_t, dhw) and short(ht_t, dw_t):
                space, dhw = sp_t, dw_t
    for _ in range(2):
        if not short(space, dhw):
            break
        space, status, _ = space_of(dhw, space)
    return space, dhw, status, space_of


def hold_steps(store: DhwStore, dt: float) -> int:
    """The steps after a disinfection cycle's own that its charge stays on for the hold it is credited on: a combi store's,
    which the heating draws down within the hour."""
    return math.ceil(DHW_LEGIONELLA_HOLD_MINUTES / 60.0 / dt) if store.combi else 0


def shows_a_cycle(tank_c: Sequence[float], target_c: float, store: DhwStore, dt: float) -> bool:
    """Whether a plan's own tank reaches the disinfection temperature and holds it as the credit asks. A tank of its own
    is held by the pump once there; a combi store has the heating's draw in the plan, so the plan must show the hold."""
    run, wanted = 0, 1 + hold_steps(store, dt)
    for temp in tank_c[1:]:
        run = run + 1 if temp >= target_c - CREDIT_HOLD_MARGIN_K else 0
        if run >= wanted:
            return True
    return False


def ship_charges(
    planner: DhwPlanner, plan: np.ndarray, store: tuple[_DhwPlanContext, float, np.ndarray],
    limits: tuple[np.ndarray, np.ndarray], forced_off: np.ndarray | None, start_below: np.ndarray | None,
    space_demand: np.ndarray | None, charge_running: bool = True,
) -> np.ndarray:
    """The planner's finished ``plan`` committed (:func:`commit_charges`) and held to the hour (:func:`hold_to_the_hour`).

    Held only in a solve under a budget (``work``), which has too little left to place the hour's charge itself. A full
    solve ships the plan it chose. Not held on a combi store either: it is refused by ``work.refusal``."""
    plan = commit_charges(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running)
    if work.current().budget is None or planner.model.params.one_store:
        return plan
    ctx, ceiling = store[0], np.asarray(limits[1], dtype=float)
    # Where runs are planned a charge holds the pump's floor, as :func:`commit_charges` leaves it.
    held_kw = 0.0 if planner.charge_runs is None else min(ctx.p_dhw_max, runs.floor_kw(planner.model.params.min_electrical_power))

    def may_charge(trial: np.ndarray, temps: np.ndarray, hour: int) -> bool:
        """Neither forced off nor on a tank too warm for the pump to start on."""
        return (forced_off is None or not forced_off[hour]) and bool(startable_steps(trial, temps, start_below, charge_running)[hour])

    return hold_to_the_hour(
        plan, partial(planner._ctx_temps, *store), np.minimum(np.asarray(limits[0], dtype=float), ceiling), ceiling,
        max(ctx.min_run_power, held_kw), held_kw or runs.LEAST_HOT_WATER_KW, may_charge,
        lambda trial: planner._clamp_dhw_to_capacity(
            trial, store[1], ctx.outdoor_temps, store[2], ctx.dt, ceiling, ctx.humidity), ctx.p_dhw_max)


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
    plan: np.ndarray, walk: Callable[[np.ndarray], np.ndarray], hour: int, ceiling_c: float, lowest_kw: float, highest_kw: float,
) -> np.ndarray:
    """``plan`` with a charge at ``hour`` that leaves the tank at most at ``ceiling_c``.

    A whole step at ``lowest_kw``, and the last charge before it cut to what still leaves that step its room. Where
    none of it may stay, as in a tank that one lowest step nearly fills, the hour takes the whole charge, up to
    ``highest_kw``. The step is never more than the part that fills the tank: the pump's own thermostat ends it there."""
    charges = np.flatnonzero(plan[:hour] > 0.0)
    before = int(charges[-1]) if charges.size else None
    trial, most = plan.copy(), lowest_kw

    def fits(step: int, level: float) -> bool:
        trial[step] = level
        return bool(walk(trial)[hour + 1] <= ceiling_c)

    trial[hour] = lowest_kw
    if before is not None:
        full = float(plan[before])
        least = min(lowest_kw, full)
        if fits(before, least):
            trial[before] = _fill_level(partial(fits, before), least, full)
        else:
            trial[before], most = 0.0, highest_kw
    trial[hour] = _fill_level(partial(fits, hour), 0.0, most)
    return trial


def hold_to_the_hour(
    plan: np.ndarray, walk: Callable[[np.ndarray], np.ndarray], need: np.ndarray, ceiling: np.ndarray,
    lowest_kw: float, least_kw: float, may_charge: Callable[[np.ndarray, np.ndarray, int], bool],
    clamp: Callable[[np.ndarray], np.ndarray], highest_kw: float,
) -> np.ndarray:
    """``plan`` with room made for a step at ``lowest_kw``, never under ``least_kw``, where the tank misses ``need``.

    A tank filled to its ceiling ahead of the hour cools under it, and the top-up that would hold it is
    less than the pump's lowest level, which no stage may place in a full tank. So the charge before gives
    up what one lowest step at the missed hour puts back (:func:`_hold_hour`), and ``clamp`` takes from the later ones
    what the warmer tank has no room for. Kept only where no step ends further under its
    need and the gaps together shrink, in a step ``may_charge`` allows on the new plan's own walk.
    """
    short = np.maximum(need - np.asarray(walk(plan))[1:], 0.0)
    for hour in np.flatnonzero(short > SHORTFALL_K)[:_HELD_HOURS]:
        if plan[hour] > 0.0 or short[hour] <= SHORTFALL_K:
            continue
        trial = _hold_hour(plan, walk, int(hour), float(ceiling[hour]), lowest_kw, highest_kw)
        room = clamp(trial)[hour + 1:]  # the warmer tank leaves the later charges less
        trial[hour + 1:] = np.where((room < trial[hour + 1:]) & (room < least_kw - 1e-9), 0.0, room)
        temps = np.asarray(walk(trial))
        left = np.maximum(need - temps[1:], 0.0)
        if trial[hour] >= least_kw and may_charge(trial, temps, int(hour)) and np.all(left <= short + 1e-3) and float(np.sum(left)) < float(np.sum(short)) - 1e-3:
            plan, short = trial, left
    return plan

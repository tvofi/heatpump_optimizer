"""Hot-water charges the pump would start and run, for the planner's plan.

The stage ``DhwPlanner._build_dhw_requirements`` calls after the floor
repair under the pump's start condition (``dhw_start.place_startable``).
The commit (:func:`commit_charges`), on a solve that plans runs
(:class:`ChargeRuns`): the plan as charges that run at the pump's floor or
above, chosen between the store program's plan (:class:`_StoreProgram`)
and the lifted one. Each is kept only where the pump would start its
charges under the same start condition.

Also the greedy planner's walk to the first shortfall (:func:`walk_to_shortfall`), what no plan
of a horizon may break (:class:`PlanLimits`) and a combi store's latest charges (:class:`LatestCharges`).

Pure computation over arrays and the planner's own tank walk; the planner
is passed in, never imported at run time.
"""
from __future__ import annotations

import math
import pickle
import time
from dataclasses import dataclass, replace
from functools import partial
from typing import TYPE_CHECKING, Any, Callable, NamedTuple, Sequence
from weakref import WeakKeyDictionary

import numpy as np

from . import runs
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
    #: A manual plan holds hot water off, on; heating off, on. A disinfection cycle alone goes over the first, with no other stretch in time.
    hot_held: np.ndarray
    hot_on: np.ndarray
    heat_held: np.ndarray
    heat_on: np.ndarray
    #: The most the pump draws, kW: for both sides together, and for heating, 0 where the mode, a window or a cap shuts it.
    top_kw: np.ndarray
    heat_kw: np.ndarray
    #: The coldest each room may be, degC, ``[rooms, n]``.
    rooms_min_c: np.ndarray
    #: A combi store's net flux from heating while hot water runs at its full power: how fast a disinfection cycle comes up.
    #: ``None`` reads the flux of the plan in hand.
    cycle_exo_kw: np.ndarray | None = None

    @classmethod
    def of(cls, h: Any, p: ThermalParameters, clamped: bool) -> PlanLimits:
        """The limits of the horizon ``h`` for the plant ``p``, whose pump runs at its least draw or not at all where ``clamped``."""
        n, p_max = h.n_steps, p.max_electrical_power
        hot, heat = padded(h.dhw_pins, n), padded(h.space_pins, n)
        top = np.fmin(np.full(n, p_max), padded(h.power_caps_extra, n))
        off = run_levels(p_max, p.min_electrical_power, clamped, h.power_caps_extra, h.off_steps)[2]
        return cls(np.full(n, bool(h.dhw_blocked)) | (padded(off, n) > 0.0), hot < 0.5, hot >= 0.5, heat < 0.5, heat >= 0.5,
                   top, np.fmin(top, padded(h.power_caps, n)), np.atleast_2d(h.temp_min_bounds))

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


def shows_a_cycle(tank_c: Sequence[float], target_c: float, store: DhwStore, dt: float) -> bool:
    """Whether a plan's own tank reaches the disinfection temperature and holds it as the credit asks. A tank of its own
    is held by the pump once there; a combi store has the heating's draw in the plan, so the plan must show the hold."""
    run, wanted = 0, 1 + hold_steps(store, dt)
    for temp in tank_c[1:]:
        run = run + 1 if temp >= target_c - CREDIT_HOLD_MARGIN_K else 0
        if run >= wanted:
            return True
    return False


def _forced_off_with(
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


def _with_placement_ban(
    forced_off: np.ndarray | None, ban: np.ndarray | None, n_steps: int
) -> np.ndarray | None:
    """``forced_off`` with a caller's placement ban OR'd in; unchanged with none.

    The optimizer's duty-switch candidate enters here and nowhere else: unlike
    ``off_steps`` a ban moves no disinfection step, and a manual force-on pin
    inside it still wins, because the pins are overlaid after the placement.
    """
    return forced_off if ban is None else _forced_off_with(forced_off, ban, n_steps)


def _legionella_off_mask(off_steps: Any, n_steps: int) -> np.ndarray | None:
    """The Off window as a horizon mask, or None when there is no window."""
    if off_steps is None:
        return None
    return _forced_off_with(None, off_steps, n_steps)


def _legionella_charge(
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


def _place_legionella_step(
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


#: How far under what is asked of it a room or the store may end a step and still be served by :class:`LatestCharges`, K.
_SERVED_K = 0.005


class LatestCharges:
    """Space and hot-water plans that charge a combi store as late as what is asked of it and the rooms' minimum allow, and heat for nothing else.

    The store feeds the rooms, more the hotter it stands, so heat charged for the tap in a cheap hour is gone into them by the
    time the tap asks. Placed by price alone it is bought twice, and on a mild day it takes the rooms over their maximum. Each round
    walks the plan and serves the first step still short from the latest steps with power left, none over the store's limit or under
    the pump's lowest draw. A store that is short asks for the heat it lacks, a room for the heat its own mass lacks. Where the store
    takes less than a start brings, the step after it brings that much less. A step no other can
    serve stays short, and the price says what that costs. Behind the pump's outlet limit the heating side carries the charge: the
    hot-water side's stops at what lifts the store to the limit with no heat drawn meanwhile."""

    def __init__(
        self, limits: PlanLimits, p: ThermalParameters, need: np.ndarray, pinned_kw: float, power_for: Callable[..., float],
    ) -> None:
        """``need``: the hot-water requirement. ``pinned_kw``: what heating held on draws. ``power_for``: the draw at a step that warms
        the store by so many kelvin, from its temperature, beside the hot water's draw and the heating's."""
        self._limits, self._store, self._least, self._need, self._power_for = limits, p.dhw_store, p.min_electrical_power, need, power_for
        self._outlet = p.pump_max_outlet_c is not None
        #: Heating and hot water, kW: the plan, and the most either may still be charged to.
        self._legs = np.stack([np.where(limits.heat_on, np.minimum(limits.heat_kw, pinned_kw), 0.0),
                               np.where(limits.hot_on & ~limits.hot_shut, np.minimum(limits.top_kw, self._least), 0.0)])
        self._left = np.stack([np.where(limits.heat_held, 0.0, limits.heat_kw), np.where(limits.hot_shut | limits.hot_held, 0.0, limits.top_kw)])

    def plan(self, walked: Callable[..., tuple[np.ndarray, np.ndarray]], masses: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The two plans. ``walked``: the store's temperature under both and how far each room is under its minimum, ``[rooms, n]``.
        ``masses``: the rooms', kWh/K."""
        store, need, n = self._store, self._need, self._legs.shape[1]
        lost = np.zeros(n, dtype=bool)
        for _ in range(3 * n):  # a bound on the work: a day that is served takes a tenth to a third of it
            tank, colder = walked(*self._legs)
            cold = np.any(colder > _SERVED_K, axis=0)
            short = np.flatnonzero(((need[:n] - tank[1:] > _SERVED_K) | cold) & ~lost)
            if not short.size:
                break
            k = int(short[0])
            head = np.minimum.accumulate((np.maximum(store.charge_max_temp, need[:k + 1]) - tank[1:k + 2])[::-1])[::-1]  # each step's, under every later limit
            lacks = max(float(need[k] - tank[k + 1]), float(masses @ colder[:, k]) / store.capacity_kwh_per_c)
            lost[k] = not self._charged_before(k, tank, head, lacks, bool(cold[k]))
        return self._legs[0], self._legs[1]

    def _charged_before(self, k: int, tank: np.ndarray, head: np.ndarray, lacks: float, cold: bool) -> bool:
        """Put the ``lacks`` kelvin step ``k`` is short of into the plan, at the latest step that has power left and room
        ``head`` in the store; False where none has. ``cold``: a room asks, so heating brings it."""
        legs, left, need, limit, least = self._legs, self._left, self._need, self._store.charge_max_temp, self._least
        heating = cold or self._outlet and bool(need[k] <= limit)
        for j in np.flatnonzero(head[:k + 1] > _SERVED_K)[::-1]:
            side = 0 if heating and (cold or left[0, j] > 0.0) else 1
            here = float(tank[j]), float(legs[1, j]), float(legs[0, j])
            free = min(float(left[side, j] - legs[side, j]), float(self._limits.top_kw[j]) - sum(here[1:]))
            if free <= 1e-3:
                continue
            fits, start = min(free, self._power_for(j, float(head[j]), *here)), max(least - sum(here[1:]), 0.0)
            if fits >= start:
                legs[side, j] += min(max(self._power_for(j, lacks, *here), start), fits)
                return True
            if j < k and start <= free and left[side, j + 1] > 0.0:  # a start brings more than fits: the step after it brings that much less
                rise, then = float(head[j]) * start / fits, legs[:, j + 1]
                less = self._power_for(j + 1, rise - lacks, float(tank[j + 1]), float(then[1]), float(then[0]))
                if rise <= max(limit, float(need[j])) - tank[j + 1] and less <= then[side] and float(then.sum()) - less >= least:
                    legs[side, j] += start
                    then[side] -= less
                    return True
        return False


def run_levels(
    p_max: float, p_min: float, clamped: bool, caps: Any, off_steps: Any
) -> tuple[float, float, Any]:
    """A hot-water block's run power and lowest planned level, and the Off mask
    ``off_steps`` widened by every step whose cap ``caps`` (kW per step) leaves
    a block no room.

    The block runs at 0.8 of nameplate, or at the pump's minimum where that is
    higher; a minimum over nameplate raises nothing. It is planned down to 0.6
    of the floor (at least 0.15 kW), and the commit stage lifts a clamped
    install's charges onto its floor (:func:`commit_charges`). A step capped under the floor (clamped)
    or under that lowest level is off for hot water, its energy bought
    elsewhere. The rest bound the run by their minimum (never over the line),
    and the 0.1 kW planning floor still wins below it.
    """
    lowest = max(0.15, p_min * 0.6)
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

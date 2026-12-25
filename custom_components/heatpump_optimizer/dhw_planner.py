"""The hot-water planner: when the DHW tank is charged over the horizon.

Hot water is a deferrable on/off load, so the optimizer plans it before space
heating rather than handing it to the gradient solver, which would smear it
into an unrealizable trickle. ``DhwPlanner._build_dhw_requirements`` turns the
demand windows, the learned draw profile, the anti-legionella cycle and any
manual pins into a per-step temperature floor, then plans the cheapest charge
that holds it: a linear program (``_plan_dhw_min_cost``) with a greedy
fallback (``_plan_dhw_cheapest_first``), repaired against the real tank
simulation (``_repair_dhw_floor``, ``_clamp_dhw_to_capacity``,
``_apply_dhw_min_run``).

``HeatPumpOptimizer.optimize`` builds one planner per solve from explicit
inputs -- the thermal model, the PV export price, and that solve's PV surplus
and price-known mask -- and passes it down to the two DHW builds a solve
makes. At a part-load derate a build beside a space draw runs on a second
planner holding that draw (:meth:`DhwPlanner.beside`). A planner writes no
attribute after construction: everything it decides is in what it returns
(#1743).
"""
from __future__ import annotations

import logging
import math
from dataclasses import dataclass
from datetime import datetime
from functools import partial
from typing import Any, Callable, Iterator, NamedTuple, Protocol

import numpy as np
from scipy.optimize import linprog

from . import pv
from .const import DHW_LEGIONELLA_HOLD_MINUTES, DHW_QUANTILE_MIN_EVENTS
from .dhw_charges import (
    SHORTFALL_K, ChargeRuns, PlanLimits, walk_beside, beside_series, commit_charges, refill_premium, run_levels, walk_to_shortfall,
    whole_charges)
from .dhw_draws import window_label as draw_window_label
from .dhw_schedule import (
    FULL_DAY,
    Window,
    binding_windows,
    cyclic_span,
    format_windows,
    hour_in_windows,
    hours_until_next_window,
    parse_windows,
    windows_for_day,
)
from .dhw_start import dhw_start_temps, place_startable, startable_steps
from .heat_energy import recount_dhw
from .manual_plan import _pin_is_free
from .thermal_model import (
    DhwStore,
    ThermalModel,
    ThermalParameters,
    ThermalState,
    WeatherSeries,
    mean_humidity,
    step_humidity,
    dhw_coil_draw_reduction,
    dhw_draw_scale,
    dhw_added_power_kw,
    dhw_heat_kw,
    dhw_power_kw,
    heat_per_cop_kw,
)
from .valve_store import dhw_coil_debit

_LOGGER = logging.getLogger(__name__)


def _dhw_windows_at(
    params: ThermalParameters,
    step_weekdays: np.ndarray | list[int] | None,
    index: int,
    windows: list[Window],
    holiday_flags: np.ndarray | None,
) -> list[Window]:
    """The windows in force at entry ``index`` of the step arrays: ``params``' day tiers."""
    weekday = None if step_weekdays is None else int(step_weekdays[index])
    holiday = False
    if holiday_flags is not None and index < len(holiday_flags):
        holiday = bool(holiday_flags[index])
    return windows_for_day(
        params.dhw_weekly_windows,
        weekday,
        windows,
        holiday_windows=getattr(params, "dhw_holiday_windows", None),
        holiday=holiday,
        day_overrides=getattr(params, "dhw_day_windows", None),
    )


def _dhw_next_window_hours(
    start: datetime, hours_mod: np.ndarray, weekdays: np.ndarray | None, windows: list[Window],
    params: ThermalParameters, holiday_flags: np.ndarray | None, dt: float,
) -> float | None:
    """Hours until the plan binds the next window of the day's (D17-s3-51; #4242), never the flat union.

    Today's are the ones ``in_window[0]`` tests (entry 1); tomorrow's the first step past
    midnight's, else, on a horizon ending first, the next weekday's with no holiday tier.
    ``start`` is step 0's instant, which the countdown is measured from in its zone.
    """
    if not len(hours_mod):
        return None  # no step to read a day from
    today = _dhw_windows_at(params, weekdays, 1, windows, holiday_flags)
    wraps = np.nonzero(np.diff(hours_mod) < 0.0)[0]
    if len(wraps):
        tomorrow = _dhw_windows_at(params, weekdays, int(wraps[0]) + 2, windows, holiday_flags)
    else:
        nxt = None if weekdays is None else [cyclic_span(int(d), int(d) + 1, 7)[-1] for d in weekdays[1:2]]
        tomorrow = _dhw_windows_at(params, nxt, 0, windows, None)
    return hours_until_next_window(start, binding_windows(today, dt), binding_windows(tomorrow, dt))


#: Steps the DHW min-run repair extends a raised slot by before it checks the
#: tank against its ceiling again (``_dhw_raise_fits``): two hours at the
#: 15-minute step, so a refusal stops within that of its first breach.
_DHW_MIN_RUN_CHUNK = 8


def _tank_decay(store: DhwStore, dt: float) -> tuple[float, float]:
    """The store's per-step recursion ``T' = decay * T + gain - draw``: the share of stored heat
    kept, guarded so an absurdly leaky tank or a long step cannot make it negative (unstable), and
    the standby gain from the room around the store. The one copy the LP, the run-up walk and the
    floor repair share; the caller guarantees a positive capacity."""
    ua, c_dhw, room = store.ua_kw_per_c, store.capacity_kwh_per_c, store.ambient_c
    return float(np.clip(1.0 - ua * dt / c_dhw, 0.0, 1.0)), ua * room * dt / c_dhw


def _exo_at(exo_kw: np.ndarray | None, i: int) -> float:
    """Step ``i`` of a combi store's space-side flux (``_DhwPlanContext.tank_exo_kw``), 0 off combi."""
    return 0.0 if exo_kw is None else float(exo_kw[i])


def _within_ceiling(requirement: Any, max_temp: Any) -> tuple[np.ndarray, np.ndarray]:
    """The requirement held to each step's own ceiling, and the ceiling, as float arrays.

    A requirement above the ceiling can never be met, and asking for it would only make a planner
    give up; elementwise, so the disinfection requirement survives at the one step whose ceiling
    was raised for it."""
    ceiling = np.asarray(max_temp, dtype=float)
    return np.minimum(np.asarray(requirement, dtype=float), ceiling), ceiling


def shortfall_price(prices: np.ndarray) -> float:
    """One kelvin of hot water short for one step, in ``prices``' currency: the cost LP's slack price."""
    return 1000.0 * (float(np.max(np.abs(prices))) + 1.0)


def hot_water_gaps(requirement: Any, temps: Any) -> np.ndarray:
    """How far the tank sits under each step's requirement, K: ``temps`` one longer leads with the
    initial tank temperature, which is not a planned one and is dropped."""
    req, planned = np.asarray(requirement, dtype=float), np.asarray(temps, dtype=float)
    planned = planned[1:] if planned.size > req.size else planned
    steps = min(planned.size, req.size)
    return req[:steps] - planned[:steps]


class Requirement(np.ndarray):
    """What a build asks the tank to hold at the end of each step, degC. ``owed`` is that less a disinfection cycle's run-up:
    the way to the cycle, which each build places by itself, so no plan pays for the way, only for the cycle it misses and its hold."""

    owed: np.ndarray


def owed_gaps(requirement: Any, temps: Any) -> np.ndarray:
    """``hot_water_gaps`` under what a plan pays for missing (``Requirement.owed``), a plain requirement as it stands."""
    return hot_water_gaps(getattr(requirement, "owed", requirement), temps)


def hot_water_breach_cost(requirement: Any, temps: Any, prices: np.ndarray) -> float:
    """A walk's hot-water shortfall at ``shortfall_price``: each step short by more than
    ``SHORTFALL_K`` pays its gap, K, as the cost LP's slack does; zero where every step holds."""
    gaps = owed_gaps(requirement, temps)
    short = gaps[gaps > SHORTFALL_K]
    return shortfall_price(prices) * float(np.sum(short)) if short.size else 0.0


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


def _hold_steps(store: DhwStore, dt: float) -> int:
    """The steps after a disinfection cycle's own that its charge stays on for the hold it is credited on: a combi store's,
    which the heating draws down within the hour."""
    return math.ceil(DHW_LEGIONELLA_HOLD_MINUTES / 60.0 / dt) if store.limited else 0


def _off_for_a_cycle(off: np.ndarray | None, hold: int, hot: bool) -> np.ndarray | None:
    """The Off steps, and those a cycle cannot start at because one of its ``hold`` steps after it is Off. ``hot``: the
    tank already stands at the cycle's temperature, so the first step may still finish a hold begun before it."""
    if off is None or not hold:
        return off
    taken = off.astype(bool)
    for k in range(1, min(hold, off.size - 1) + 1):
        taken[:-k] |= off[k:].astype(bool)
    taken[0] = bool(off[0]) if hot else taken[0]
    return taken


class _DhwLegionellaPlan(NamedTuple):
    """What the anti-legionella stage decides, and the ceilings it sets."""

    due: bool
    hour: float | None
    step: int | None
    max_temp: "np.ndarray"
    lp_max_temp: "np.ndarray"
    runup_temps: "np.ndarray"


@dataclass(frozen=True)
class DhwPlan:
    """The 14 keys ``_build_dhw_requirements`` already returns.

    Assembled at that method's ``return`` — not a state object threaded
    through the planner. Fields are exactly the published dict's keys.
    """

    floor_temps: np.ndarray
    ready_temps: np.ndarray
    draw_rates: np.ndarray
    in_window: np.ndarray
    max_temp: float
    schedule: np.ndarray
    windows_text: str
    windows_learned: bool
    next_window_in_hours: float | None
    legionella_due: bool
    legionella_hour: float | None
    legionella_step: int | None
    max_lead_hours: float


@dataclass(frozen=True)
class _DhwPlanContext:
    """What the three DHW planners share, built once per plan (#1776).

    The derived price series the plan is bought at (the surplus-covered
    fraction priced at the export rate), the horizon geometry and the tank
    envelope -- run power, energy cost, standby floor and lead time -- used
    to travel as positional lists through three near-identical signatures.
    The floor repair ranks its top-ups at the RAW import price instead -- a
    top-up buys real energy, not the plan's smoothed view of it -- so the
    raw series travels beside the derived one.
    """

    prices: np.ndarray
    import_prices: np.ndarray
    outdoor_temps: np.ndarray
    humidity: np.ndarray | None
    n_steps: int
    dt: float
    store: DhwStore
    p_dhw_max: float
    min_run_power: float
    max_lead_steps: int
    #: Combi: the space side's net flux into the shared store, kW per step,
    #: which every recursion adds where it subtracts the draw; None off combi.
    tank_exo_kw: np.ndarray | None = None
    #: The space draw planned in the same step, kW, set only at a part-load
    #: derate: a charge is sized at both legs' level (``_exo_at`` reads it).
    beside_kw: np.ndarray | None = None

    @property
    def c_dhw(self) -> float:
        """The store's capacity, kWh/K: the one value the planners divide by."""
        return self.store.capacity_kwh_per_c

    @property
    def tank_decay(self) -> tuple[float, float]:
        """The store's per-step ``_tank_decay`` (share kept, standby gain), for a positive capacity."""
        return _tank_decay(self.store, self.dt)

    def coast(self, draw_rates: np.ndarray, i: int, temp: Any) -> Any:
        """The linear store one step on from ``temp`` with no charge: what it
        keeps, less step ``i``'s draw, plus the combi flux and the standby
        gain. The one copy the linear program and the store program read."""
        decay, gain = self.tank_decay
        return decay * temp - (float(draw_rates[i]) - _exo_at(self.tank_exo_kw, i)) * self.dt / self.c_dhw + gain


class _Horizon(Protocol):
    """The planner's read-only view of the optimizer's per-solve horizon.

    ``optimizer._Horizon`` satisfies it structurally; declaring the fields
    here keeps this module free of an import of ``optimizer``, which imports
    it.
    """

    @property
    def initial_state(self) -> ThermalState: ...
    @property
    def prices(self) -> np.ndarray: ...
    @property
    def n_steps(self) -> int: ...
    @property
    def dt(self) -> float: ...
    @property
    def step_hours(self) -> np.ndarray: ...
    @property
    def start_time(self) -> datetime: ...
    @property
    def outdoor_temps(self) -> np.ndarray: ...
    @property
    def wind_speeds(self) -> np.ndarray: ...
    @property
    def precipitation(self) -> np.ndarray: ...
    @property
    def solar_radiation(self) -> np.ndarray: ...
    @property
    def external_heat_kw(self) -> np.ndarray | None: ...
    @property
    def valve_targets(self) -> np.ndarray | None: ...
    @property
    def humidity(self) -> np.ndarray | None: ...
    @property
    def dhw_pins(self) -> np.ndarray | None: ...
    @property
    def step_weekdays(self) -> np.ndarray | None: ...
    @property
    def holiday_flags(self) -> np.ndarray | None: ...


class _PlannerConfig(Protocol):
    """The optimizer settings the planner prices and sizes blocks with."""

    pv_export_price: float
    clamp_planned_levels: bool


class DhwPlanner:
    """Plans the hot-water charge for one solve; built once per ``optimize``.

    Every input is explicit and fixed at construction. ``pv_surplus`` and
    ``price_known`` default to None, which is what a fresh optimizer held
    before its first solve. ``charge_runs``: :class:`ChargeRuns`, or None.
    ``beside_kw``: the space draw planned beside every step's hot water, set
    only at a part-load derate.
    """

    def __init__(
        self,
        model: ThermalModel,
        config: _PlannerConfig,
        pv_surplus: np.ndarray | None = None,
        price_known: np.ndarray | None = None,
        charge_runs: ChargeRuns | None = None,
        *,
        beside_kw: np.ndarray | None = None,
        limits: PlanLimits | None = None,
    ) -> None:
        self.model = model
        self.config = config
        self._pv_surplus = pv_surplus
        self._price_known = price_known
        self.charge_runs = charge_runs
        self._beside_kw = beside_kw
        self.limits = limits

    def beside(self, beside_kw: np.ndarray | None) -> DhwPlanner:
        """A planner like this one that sizes beside ``beside_kw``; itself when that is None."""
        return self if beside_kw is None else type(self)(
            self.model, self.config, self._pv_surplus, self._price_known, self.charge_runs, beside_kw=beside_kw, limits=self.limits)

    def _dhw_planning_prices(
        self,
        prices: np.ndarray,
        p_dhw_run: float,
        space_demand: np.ndarray | None = None,
    ) -> np.ndarray:
        """The per-step prices the hot-water planners rank steps by.

        A DHW block draws a fixed power, so its piecewise PV cost folds into
        one blended per-kWh rate per step (`pv.blended_block_prices`). On the
        co-optimization replan the space profile is already known and takes
        its share of the surplus first.
        """
        surplus = self._pv_surplus
        if surplus is None or not np.any(surplus[: len(prices)] > 1e-6):
            return prices
        surplus = surplus[: len(prices)]
        if space_demand is not None:
            surplus = np.clip(surplus - space_demand[: len(prices)], 0.0, None)
        return pv.blended_block_prices(
            prices, surplus, self.config.pv_export_price, p_dhw_run
        )

    def _baseline_dhw_economics(
        self,
        outdoor_temps: np.ndarray,
        n_steps: int,
        dhw_setpoint: float,
        energy_cost_of: Callable[[np.ndarray], Any],
        baseline_power: np.ndarray,
        optimal_space: np.ndarray,
        optimal_dhw: np.ndarray,
        humidity: np.ndarray | None = None,
        combi_fraction: float | None = None,
    ) -> tuple[np.ndarray, float, float, float]:
        """Always-hot DHW baseline, then the space/DHW cost split.

        ``combi_fraction`` (``heat_energy.combi_dhw_fraction``) counts hot
        water by use on a combi store; the totals never read it.
        """
        # Baseline DHW: a tank held at setpoint around the clock, draw plus
        # standby, the behaviour the demand time frames exist to avoid.
        p = self.model.params
        cop_dhw = max(
            self.model.marginal_cop(
                float(np.mean(outdoor_temps)), "dhw", dhw_setpoint, mean_humidity(humidity)),
            1e-3,
        )
        store = p.dhw_store
        standby_loss = store.ua_kw_per_c * max(dhw_setpoint - store.ambient_c, 0.0)
        # The reference house has no wood side, so no refill coil: whatever the
        # coil saves counts in the saving (owner ruling, 2026-11-04).
        baseline_dhw = np.full(
            n_steps, dhw_power_kw(p, dhw_setpoint, (p.dhw_draw_power + standby_loss) / cop_dhw, cop_dhw))
        # All three figures are piecewise in the PV surplus, like the objective.
        # The baseline house would self-consume the same sun, so pricing only
        # the optimized plan that way would manufacture fictitious savings.
        baseline_cost = float(energy_cost_of(baseline_power + baseline_dhw))
        total_optimal_power = optimal_space + optimal_dhw
        predicted_cost = float(energy_cost_of(total_optimal_power))
        # Hot water's share is its marginal cost on top of space heating, so
        # the two attributions sum exactly to the total.
        space_side = optimal_space if combi_fraction is None else (
            total_optimal_power - recount_dhw(optimal_dhw, combi_fraction))
        dhw_cost = predicted_cost - float(energy_cost_of(space_side))
        return baseline_dhw, baseline_cost, predicted_cost, dhw_cost

    # ------------------------------------------------------------------
    # DHW demand-window planning
    # ------------------------------------------------------------------

    def _effective_dhw_windows(self) -> tuple[list[Window], bool]:
        """Return the demand windows to plan against and whether they're learned.

        When the user configured explicit windows those are authoritative. When
        the schedule is switched off, hot water is required around the clock —
        the pre-2.3 behaviour. In between (schedule on but no windows entered)
        the windows are derived from the learned hourly usage profile, so the
        optimizer still avoids keeping the tank hot when nobody draws water.
        """
        params = self.model.params
        if params.dhw_windows_active:
            return list(params.dhw_windows), False
        if not params.dhw_schedule_enabled:
            return [FULL_DAY], False

        pattern = params.effective_dhw_draw_pattern()
        threshold = max(1.0, float(np.percentile(pattern, 60)))
        busy_hours = [h for h in range(24) if pattern[h] >= threshold]
        if not busy_hours:
            return [FULL_DAY], True

        learned: list[Window] = []
        run_start = busy_hours[0]
        prev = busy_hours[0]
        for hour in busy_hours[1:]:
            if hour == prev + 1:
                prev = hour
                continue
            learned.append((float(run_start), float(prev + 1)))
            run_start = hour
            prev = hour
        learned.append((float(run_start), float(prev + 1)))
        return parse_windows(format_windows(learned)) or [FULL_DAY], True

    def _dhw_legionella_due(
        self,
        h: _Horizon,
        *,
        params: ThermalParameters,
        hours_mod: np.ndarray,
        draw_rates: np.ndarray,
        ready_temps: np.ndarray,
        p_dhw_run: float,
        dhw_prices: np.ndarray,
        off_steps: np.ndarray | None = None,
        exo_kw: np.ndarray | None = None,
    ) -> tuple[bool, float | None, int | None]:
        """Whether the anti-legionella cycle is due, and which step it lands on.

        The decision half of the cycle (#224 stage 1), verbatim. Returns
        ``(due, hour, step)``; the ceilings the cycle then needs are
        ``_dhw_legionella_ceilings``.
        """
        initial_state = h.initial_state
        n_steps = h.n_steps
        dt = h.dt
        outdoor_temps = h.outdoor_temps
        humidity = h.humidity
        legionella_due = False
        legionella_hour: float | None = None
        legionella_step: int | None = None
        interval_hours = float(params.dhw_legionella_interval_days) * 24.0
        hours_since = initial_state.dhw_hours_since_legionella
        if (
            params.legionella_cycle_active
            and interval_hours > 0
            and hours_since is not None
            and n_steps > 0
        ):
            hours_remaining = interval_hours - float(hours_since)
            deadline_step = int(np.floor(hours_remaining / dt))
            place_idx: int | None = None
            # The earliest step the tank can physically be AT the disinfection
            # temperature by, charging flat out from where it is now. Both
            # branches below need it: a cycle target the tank cannot reach by
            # its step is not a plan, it is a constraint the solver quietly
            # relaxes. (The elastic branch has always applied this; the hard
            # deadline used not to, which is what let an overdue cycle pin
            # step 0 — see below.)
            # Simulated rather than estimated. A closed-form lift ÷ rate
            # ignores the draws and the standby losses the charge has to pay
            # for on the way, and one fixed COP ignores how the same pump
            # slows down as the tank warms. On a big tank with a small pump
            # that was wrong by hours: it called step 91 of 96 reachable on a
            # 3000 L tank that actually tops out at 52 °C, so the cycle was
            # pinned near the end of every plan, never became the current
            # action, and the shortfall was never observed, never reported
            # and never retried. This is the same simulation every later
            # stage runs, so the two cannot disagree about what is reachable.
            off = _legionella_off_mask(off_steps, n_steps)
            ramp = self._dhw_plan_temps(
                _legionella_charge(n_steps, p_dhw_run, off),
                float(initial_state.dhw_temperature), outdoor_temps, draw_rates, dt, humidity, exo_kw)
            hot = np.where(ramp[1:] >= params.dhw_legionella_temp - 1e-6)[0]
            reach_step = int(hot[0]) if hot.size else n_steps
            off = _off_for_a_cycle(
                off, _hold_steps(params.dhw_store, dt), float(initial_state.dhw_temperature) >= params.dhw_legionella_temp - 0.5)
            if deadline_step < n_steps:
                # The hard deadline is inside this horizon: place the cycle
                # at the cheapest hour before it, elastic or not. Hygiene
                # never waits for a better price.
                #
                # An OVERDUE cycle (a negative deadline, from a timer that
                # never got its reset) used to collapse this to
                # ``limit = 1`` and pin the requirement on step 0 of every
                # single solve. Step 0 is the one step the tank provably
                # cannot reach 60 °C in, so the requirement was missed, the
                # timer stayed overdue, and the next solve pinned step 0
                # again — a latch that never disinfected anything. Overdue
                # therefore means "at the cheapest step from the moment the
                # tank can actually be there", not "now".
                if reach_step >= n_steps:
                    # The tank cannot be AT the disinfection temperature
                    # anywhere in this horizon — a big tank, a small pump, or
                    # simply a cold start. Clamping the placement to the
                    # last step is the worst of the three options: the
                    # cycle is then never the current action, so the boost
                    # is never commanded, the tracker never runs, and the
                    # "cannot reach temperature" notice can never be
                    # raised — a permanent latch nobody is told about.
                    # Starting at the first step the pump may run is what
                    # makes progress: the tank charges, the next solve starts
                    # warmer, `reach_step` shrinks, and if it never does, the
                    # shortfall is observed and reported. An Off window on
                    # step 0 moves that start to the next free step.
                    place_idx = _place_legionella_step(dhw_prices, 0, 1, off)
                else:
                    first = min(max(reach_step, 0), n_steps - 1)
                    limit = max(first + 1, min(deadline_step + 1, n_steps))
                    place_idx = _place_legionella_step(
                        dhw_prices, first, limit, off
                    )
            elif (
                params.dhw_elastic_legionella_enabled
                and params.dhw_legionella_price_ceiling is not None
                and float(hours_since)
                >= float(params.dhw_legionella_min_interval_days) * 24.0
            ):
                # #47: inside the elastic window the cycle shops. Run it
                # early only when a *known* price beats what a typical
                # remaining day is expected to bottom out at (the ceiling,
                # from the learned prior). Prior-guessed steps never
                # qualify — a cycle is real money spent on a guess. The
                # ceiling exists only once the prior is fully trained
                # (None otherwise ⇒ this branch is inert); both sides of
                # the comparison are built from the same fee-inclusive
                # published prices, and any surplus discount inside
                # dhw_prices only makes a genuinely sunny hour qualify.
                known = getattr(self, "_price_known", None)
                if known is not None:
                    known_mask = np.zeros(n_steps, dtype=bool)
                    arr = np.asarray(known, dtype=bool)[:n_steps]
                    known_mask[: arr.size] = arr
                else:
                    known_mask = np.ones(n_steps, dtype=bool)
                # A cycle target the tank cannot physically reach by its
                # step is not a plan, it is a constraint the solver will
                # quietly relax. Only steps the pump can actually heat to
                # the disinfection temperature by are candidates —
                # `reach_step`, shared with the hard-deadline branch above
                # so the two can never disagree about what is reachable.
                known_mask[: min(reach_step, n_steps)] = False
                if off is not None:
                    known_mask[off] = False
                candidates = np.where(known_mask)[0]
                if candidates.size:
                    idx = int(candidates[np.argmin(dhw_prices[candidates])])
                    if float(dhw_prices[idx]) <= float(
                        params.dhw_legionella_price_ceiling
                    ):
                        place_idx = idx
            if place_idx is not None:
                ready_temps[place_idx] = max(
                    ready_temps[place_idx], params.dhw_legionella_temp
                )
                legionella_due = True
                legionella_hour = float(hours_mod[place_idx])
                legionella_step = place_idx
        return legionella_due, legionella_hour, legionella_step

    def _dhw_legionella_ceilings(
        self,
        h: _Horizon,
        *,
        params: ThermalParameters,
        draw_rates: np.ndarray,
        floor_temps: np.ndarray,
        p_dhw_run: float,
        legionella_due: bool,
        legionella_hour: float | None,
        legionella_step: int | None,
        off_steps: np.ndarray | None = None,
        exo_kw: np.ndarray | None = None,
    ) -> _DhwLegionellaPlan:
        """The tank ceilings and run-up floor the cycle needs, verbatim.

        ``max_temp`` is the everyday ceiling, ``lp_max_temp`` the one the LP
        may exceed during a boost, ``runup_temps`` the per-step floor the
        cycle needs beforehand.
        """
        n_steps = h.n_steps
        dt = h.dt
        outdoor_temps = h.outdoor_temps
        humidity = h.humidity
        store = params.dhw_store
        max_temp = np.full(max(n_steps, 0), float(store.charge_max_temp))
        lp_max_temp = max_temp
        # The run-up the cycle needs, as a per-step FLOOR. Folded into
        # ``requirement`` below rather than into ``ready_temps``, so the step
        # reason codes and the published "required now" keep meaning what
        # they meant.
        runup_temps = np.zeros(max(n_steps, 0))
        boost_top = min(70.0, float(store.rating_max_temp))
        c_dhw = store.capacity_kwh_per_c
        if c_dhw > 0.0 and legionella_step is not None and n_steps > 0 and (
            boost_top > float(store.charge_max_temp)
        ):
            decay, gain = _tank_decay(store, dt)
            everyday = float(store.charge_max_temp)
            max_temp[legionella_step] = boost_top
            if store.limited:
                # The heating draws a combi store down within the hour: the
                # charge stays on for the hold a cycle is credited on.
                held = np.arange(n_steps)[legionella_step + 1:legionella_step + 1 + _hold_steps(store, dt)]
                off = _legionella_off_mask(off_steps, n_steps)
                held = held if off is None else held[~off[held].astype(bool)]
                max_temp[held] = runup_temps[held] = boost_top

            # Run-up: walk backwards along the fastest charge the pump can
            # actually deliver, inverting the same tank recursion the LP
            # uses. `need` is the coolest the tank may be at the end of a
            # step and still reach `boost_top` on time, so a ceiling of
            # `need` grants the cycle exactly the headroom it needs and not
            # a degree more. Draws are carried, because water taken during
            # the run-up is heat the charge has to make up as well.
            #
            # The ramp is an OBLIGATION, not merely a permission, so each
            # step of the walk records `need` as a floor too and the walk
            # runs all the way down to the floor the plan already has to
            # honour rather than stopping at the charge limit. Raising the
            # ceiling alone would say the tank MAY climb without anything
            # making it, which is only safe while something else happens to
            # leave it at the charge limit when the ramp starts — and with
            # the limit honoured a summer plan legitimately parks the tank at
            # ~37 °C. The repair stage does find the ramp from the cycle's
            # own requirement; this is belt and braces, and the shape the
            # linear program needs as its seed.
            for m, need in self._cycle_run_up(h, params, legionella_step, boost_top, p_dhw_run, draw_rates, exo_kw):
                if need > everyday:
                    max_temp[m] = min(boost_top, need)
                runup_temps[m] = need
                if need <= floor_temps[m]:
                    # From here the ordinary availability floor is already at
                    # least as high as the ramp needs, so the plan is obliged
                    # to be there anyway.
                    break

            if store.limited:
                # The backward walk prices each step at the temperature it asks for, the forward one at the water it meets, and a
                # combi store's ramp starts at once: no step is asked for more than a charge flat out from now has reached by then.
                ramp = self._dhw_plan_temps(
                    _legionella_charge(n_steps, p_dhw_run, _legionella_off_mask(off_steps, n_steps)),
                    float(h.initial_state.dhw_temperature), outdoor_temps, draw_rates, dt, humidity, exo_kw)
                runup_temps[:legionella_step] = np.minimum(runup_temps[:legionella_step], ramp[1:legionella_step + 1])

            # Coast-down, LP only: a tank left alone from `boost_top`.
            # Standby-only, so it is the upper envelope of what the cycle can
            # leave behind — the linear program needs room for heat that is
            # genuinely in the tank, and nothing more.
            lp_max_temp = max_temp.copy()
            temp = boost_top
            for m in range(legionella_step + 1, n_steps):
                temp = decay * temp + gain
                if temp <= everyday:
                    break
                lp_max_temp[m] = max(lp_max_temp[m], temp)
        return _DhwLegionellaPlan(
            due=legionella_due,
            hour=legionella_hour,
            step=legionella_step,
            max_temp=max_temp,
            lp_max_temp=lp_max_temp,
            runup_temps=runup_temps,
        )

    def _cycle_run_up(
        self, h: _Horizon, params: ThermalParameters, step: int, top_c: float, p_dhw_run: float, draw_rates: np.ndarray,
        exo_kw: np.ndarray | None, idle: np.ndarray | None = None,
    ) -> Iterator[tuple[int, float]]:
        """The coolest the tank may be at the end of each step before a cycle at ``step`` and still be at ``top_c`` by it, the last
        step first: the tank recursion inverted along a charge flat out, less the ``idle`` steps, where one is given. It ends where
        even a tank at ``top_c`` could not carry the ramp: nothing earlier can help, and demanding it would only buy heat the cycle
        cannot use."""
        store, dt = params.dhw_store, h.dt
        c_dhw, (decay, gain), need = store.capacity_kwh_per_c, _tank_decay(store, dt), top_c
        for m in range(step - 1, -1, -1):
            # The transition from the END of step m to the END of step
            # m+1 is step m+1's own weather and draw, not step m's.
            nxt = m + 1
            rise = 0.0
            if idle is None or not idle[nxt]:
                cop = max(self.model.marginal_cop(float(h.outdoor_temps[nxt]), "dhw", need, step_humidity(h.humidity, nxt)), 0.5)
                rise = dhw_heat_kw(params, cop, need, p_dhw_run, p_dhw_run + _exo_at(self._beside_kw, nxt)) * dt / c_dhw
            drawn = (float(draw_rates[nxt]) - _exo_at(exo_kw, nxt)) * dt / c_dhw
            need = (need + drawn - gain - rise) / max(decay, 1e-6)
            if need > top_c:
                return
            yield m, need

    def _pinned_by_a_cycle(
        self, h: _Horizon, params: ThermalParameters, p_dhw_run: float, draw_rates: np.ndarray, exo_kw: np.ndarray | None,
        shut: np.ndarray, pinned: np.ndarray,
    ) -> np.ndarray:
        """How many ``pinned`` steps a cycle at each step takes: those of the climb it needs from a tank left alone until then, with the
        ``shut`` steps idle, its own and its hold's."""
        hold, top = _hold_steps(params.dhw_store, h.dt), float(params.dhw_legionella_temp)
        alone = self._dhw_plan_temps(
            np.zeros(h.n_steps), float(h.initial_state.dhw_temperature), h.outdoor_temps, draw_rates, h.dt, h.humidity, exo_kw)[1:]
        taken = np.zeros(h.n_steps)
        for k in range(h.n_steps):
            first = k
            for m, need in self._cycle_run_up(h, params, k, top, p_dhw_run, draw_rates, exo_kw, shut):
                if need <= alone[m]:
                    break
                first = m
            taken[k] = np.count_nonzero(pinned[first:k + hold + 1])
        return taken

    def _dhw_legionella_plan(
        self,
        h: _Horizon,
        *,
        params: ThermalParameters,
        hours_mod: np.ndarray,
        draw_rates: np.ndarray,
        ready_temps: np.ndarray,
        floor_temps: np.ndarray,
        p_dhw_run: float,
        dhw_prices: np.ndarray,
        off_steps: np.ndarray | None = None,
        exo_kw: np.ndarray | None = None,
    ) -> "_DhwLegionellaPlan":
        """The anti-legionella stage: when the cycle runs, and its ceilings.

        Two halves, split because the ratchet is right that a 268-line
        helper is not a decomposition (#224 stage 1). ``off_steps`` keeps
        the cycle off an Off window: the reach and the placement both
        treat those steps as unusable (#1910). So do the steps a manual
        plan holds a combi store's hot water off or its heating on at
        (``limits``), wherever a stretch beside them is in time: the plan
        moves the cycle, never skips it. Where none is, the cycle takes
        the stretch with the fewest of them (``_pinned_by_a_cycle``).
        """
        def due(ready: np.ndarray, off: np.ndarray | None, prices: np.ndarray) -> tuple[bool, float | None, int | None]:
            return self._dhw_legionella_due(
                h,
                params=params,
                hours_mod=hours_mod,
                draw_rates=draw_rates,
                ready_temps=ready,
                p_dhw_run=p_dhw_run,
                dhw_prices=prices,
                off_steps=off,
                exo_kw=exo_kw,
            )
        limits, store, kept = self.limits, params.dhw_store, None
        if limits is not None and store.limited:
            pinned = limits.hot_held | limits.heat_on
            off_steps = limits.hot_shut
            if np.any(pinned):
                beside = off_steps | pinned
                step, free = due(ready_temps.copy(), beside, dhw_prices)[2], due(ready_temps.copy(), off_steps, dhw_prices)[2]
                last = (float(params.dhw_legionella_interval_days) * 24.0 - float(h.initial_state.dhw_hours_since_legionella or 0.0)) / h.dt
                if free is None or step is not None and (step <= last or free > last):
                    off_steps, kept = beside, pinned
                else:
                    dhw_prices = dhw_prices + (1.0 + float(np.ptp(dhw_prices))) * self._pinned_by_a_cycle(
                        h, params, p_dhw_run, draw_rates, exo_kw, off_steps, pinned)
        legionella_due, legionella_hour, legionella_step = due(ready_temps, off_steps, dhw_prices)
        plan = self._dhw_legionella_ceilings(
            h,
            params=params,
            draw_rates=draw_rates,
            floor_temps=floor_temps,
            p_dhw_run=p_dhw_run,
            legionella_due=legionella_due,
            legionella_hour=legionella_hour,
            legionella_step=legionella_step,
            off_steps=off_steps,
            exo_kw=exo_kw,
        )
        if kept is not None:  # a run-up reaches back over the pins it was placed beside: over the limit it asks nothing there
            plan.runup_temps[kept] = np.minimum(plan.runup_temps[kept], params.dhw_store.charge_max_temp)
        return plan

    def _dhw_coil_wood_forecast(
        self,
        h: _Horizon,
        space_power: np.ndarray | None = None,
        dhw_power: np.ndarray | None = None,
    ) -> np.ndarray | None:
        """Per-step wood temps the DHW coil credit is priced against (#400).

        Read from ``simulate_trajectory_with_dhw`` with the DHW plan in hand
        (none before the first), the physics the published plan runs -- the
        coil drains the wood tank on the DHW tank's own draw scale, so the
        tank's plan moves the read (R9 D2-s1-02): standby loss, ``wood_share``, the
        external-heat forecast and the coil's own drain, coupled step by step.
        A re-derived drain beside it drifted both ways (RCA coil-drain, R8-P3).
        Step i is the temperature the coil reads mid-step, not the trajectory's
        ``wood[i]``: pricing at the step's start over-credited the coil, and the
        plan breached the window floor by 0.115 K at a low ``cop_scale``.
        """
        p = self.model.params
        if not p.dhw_coil_active or h.initial_state.wood_tank_temperature is None:
            return None
        n = h.n_steps
        power = (
            np.zeros(n)
            if space_power is None
            else np.asarray(space_power, dtype=float)[:n]
        )
        hours = np.asarray(h.step_hours, dtype=float) % 24.0
        raw = np.asarray(self.model.dhw_draw_rates(hours), dtype=float)
        read = np.empty(n)
        *_, wood, _ = self.model.simulate_trajectory_with_dhw(
            h.initial_state,
            power,
            (
                np.zeros(n)
                if dhw_power is None
                else np.asarray(dhw_power, dtype=float)[:n]
            ),
            WeatherSeries.from_horizon(h),
            step_hours=h.step_hours,
            dt_hours=h.dt,
            dhw_draw_rates=raw,
            valve_targets=h.valve_targets,
            coil_wood_read=read,
        )
        return None if wood is None else read

    def _dhw_planner_draws(
        self,
        raw_draw_rates: np.ndarray,
        wood_temps: np.ndarray | None,
        dt: float,
    ) -> np.ndarray:
        """Coil-reduced draws for planning. Caller keeps the raw array for physics.
        The relief is held to what the wood tank has, as ``apply_dhw_coil`` holds
        it, at the most a tap asks (a draw scale of 1)."""
        if wood_temps is None:
            return raw_draw_rates
        p = self.model.params
        wt = np.asarray(wood_temps, dtype=float)
        out = np.empty_like(raw_draw_rates, dtype=float)
        last = len(wt) - 1
        setpoint = p.dhw_setpoint
        inlet = p.dhw_inlet_reference
        for i, rate in enumerate(raw_draw_rates):
            idx = i if i <= last else last
            left, coil = dhw_coil_draw_reduction(float(rate), float(wt[idx]), setpoint, inlet_temp=inlet)
            out[i] = left + dhw_coil_debit(float(wt[idx]), inlet, p.wood_tank_thermal_mass, coil, 1.0, dt)[1]
        return out

    def _ready_when_full(self, store: DhwStore, ready: np.ndarray, floors: np.ndarray, h: _Horizon, least_kw: float) -> np.ndarray:
        """``ready``, but on a combi store no hotter than a full one stays. A charge ends at the store's limit, the store cools from
        there, and the next charge has no room until it is cooler than the limit by what the smallest one, ``least_kw`` over a step,
        adds. A readiness asked for above that is short at every charge but one in the last step. A window's own floor stands."""
        if not store.limited:
            return ready
        cop = self.model.marginal_cop(float(np.mean(h.outdoor_temps)), "dhw", store.charge_max_temp)
        full = store.charge_max_temp - least_kw * cop * h.dt / store.capacity_kwh_per_c
        capped: np.ndarray = np.minimum(ready, max(full, float(np.max(floors))))
        return capped

    def _dhw_window_floors(
        self,
        params: ThermalParameters,
        windows: list[Window],
        step_hours: np.ndarray,
        step_weekdays: np.ndarray | None,
        dt: float,
        n_steps: int,
        wood_temps: np.ndarray | None,
        holiday_flags: np.ndarray | None = None,
    ) -> tuple[
        DhwStore, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray
    ]:
        """The store, mask, store-frame floors and ready temps, and the draw series."""
        # The store's own capacity, unfloored: the three planners this is
        # threaded into and the legionella run-up all read this one value
        # (D2-03, the class D2-01 closed in thermal_model.py).
        store = params.dhw_store
        c_dhw = store.capacity_kwh_per_c
        dhw_min_temp = store.store_temp_for_tap(params.dhw_min_temp)
        dhw_setpoint = params.dhw_setpoint
        idle_min_temp = min(store.store_temp_for_tap(params.dhw_idle_min_temp), dhw_min_temp)

        hours_mod = np.asarray(step_hours, dtype=float) % 24.0
        # Each step's windows are its own weekday's (#3), through the whole
        # precedence chain (override #1260 > holiday > default) of
        # `windows_for_day`; `step_weekdays` is None on a flat spec without
        # overrides, which then reads the fallback, every day. A window binds
        # from the step it opens in (#4242, ``binding_windows``).
        def day(index: int) -> list[Window]:
            return binding_windows(_dhw_windows_at(params, step_weekdays, index, windows, holiday_flags), dt)

        in_window = np.array(
            [hour_in_windows(float(h), day(i + 1)) for i, h in enumerate(hours_mod)], dtype=bool
        )
        prev_in_window = np.array(
            [hour_in_windows(float(h) - dt, day(i)) for i, h in enumerate(hours_mod)], dtype=bool
        )
        window_starts = np.where(in_window & ~prev_in_window)[0].tolist()

        raw_draw_rates = self.model.dhw_draw_rates(hours_mod)
        # Planners may see the coil; physics must not — simulate_trajectory_with_dhw
        # applies dhw_coil_draw_reduction itself (#400).
        draw_rates = self._dhw_planner_draws(raw_draw_rates, wood_temps, dt)

        floor_temps = np.where(in_window, dhw_min_temp, idle_min_temp).astype(float)
        ready_temps = np.zeros(n_steps)

        # "Ready" temperature per window: only as hot as the window's expected
        # draw actually requires, capped at the configured setpoint.
        for start_idx in window_starts:
            end_idx = start_idx
            while end_idx < n_steps and in_window[end_idx]:
                end_idx += 1
            window_hours = max((end_idx - start_idx) * dt, dt)
            draw_energy = float(np.sum(draw_rates[start_idx:end_idx])) * dt
            # #20: the learned per-window quantile replaces the profile mean,
            # ramped by evidence — w = n/8 keeps a fresh install answering
            # exactly as before and stops one early outlier yanking the
            # target. The blend lives HERE, where the mean it blends against
            # is computed, so the two can never diverge.
            stats = params.dhw_window_ready_energy
            if stats:
                label = draw_window_label(float(hours_mod[start_idx]), windows, dt)
                entry = stats.get(label)
                if entry is not None:
                    try:
                        p90, count = float(entry[0]), int(entry[1])
                    except (TypeError, ValueError, IndexError):
                        p90, count = None, 0
                    if p90 is not None and np.isfinite(p90) and count > 0:
                        w = min(1.0, count / float(DHW_QUANTILE_MIN_EVENTS))
                        draw_energy = (1.0 - w) * draw_energy + w * max(
                            0.0, p90
                        )
            standby_energy = (
                store.ua_kw_per_c
                * max(0.5 * (dhw_setpoint + dhw_min_temp) - store.ambient_c, 0.0)
                * window_hours
            )
            needed_delta = (draw_energy + standby_energy) / c_dhw if c_dhw else 0.0
            # T4a #11 (gated): when the immersion element keeps rescuing
            # late tanks, the coordinator asks for a little extra
            # readiness. 0.0 — the default — is byte-inert.
            required_ready = float(
                np.clip(
                    dhw_min_temp + needed_delta + params.dhw_ready_margin_c,
                    dhw_min_temp,
                    max(dhw_setpoint, params.dhw_everyday_max_c),
                )
            )
            # The tank must be ready by the END of the step before the window.
            ready_idx = max(0, start_idx - 1)
            ready_temps[ready_idx] = max(ready_temps[ready_idx], required_ready)
        return (
            store,
            hours_mod,
            in_window,
            raw_draw_rates,
            draw_rates,
            floor_temps,
            ready_temps,
        )

    def _build_dhw_requirements(
        self,
        h: _Horizon,
        *,
        p_max: float,
        space_demand: np.ndarray | None = None,
        run_caps: np.ndarray | None = None,
        blocked: bool = False,
        off_steps: np.ndarray | None = None,
        wood_temps: np.ndarray | None = None,
        tank_exo_kw: np.ndarray | None = None,
        cycle_exo_kw: np.ndarray | None = None,
        placement_ban: np.ndarray | None = None,
    ) -> tuple[DhwPlan, np.ndarray]:
        """Build the DHW availability requirements and a cheapest-first plan.

        The requirement is a per-step temperature *floor*, not a target to
        track:

        * inside a demand window the tank must stay at or above the usable
          minimum temperature, and it must be "ready" (hot enough to cover the
          window's expected draw) when the window opens;
        * outside the windows only the idle floor applies, which defaults to
          the tank's ambient temperature, i.e. no requirement at all.

        Because nothing rewards a hot tank per se, the electricity cost term is
        the only thing left to decide *when* the pump runs — so it runs at the
        cheapest hours that still satisfy the windows.

        ``cycle_exo_kw`` is a combi store's net flux from heating while hot water runs at its full power, which is how fast a
        disinfection cycle can come up; ``None`` reads ``tank_exo_kw``.
        """
        derate = self.model.params.cop_partload_derate
        if self._beside_kw is None and (beside_kw := beside_series(derate, space_demand, h.n_steps)) is not None:
            return self.beside(beside_kw)._build_dhw_requirements(
                h, p_max=p_max, space_demand=space_demand, run_caps=run_caps, blocked=blocked,
                off_steps=off_steps, wood_temps=wood_temps, tank_exo_kw=tank_exo_kw, cycle_exo_kw=cycle_exo_kw,
                placement_ban=placement_ban)
        initial_state = h.initial_state
        prices = h.prices
        outdoor_temps = h.outdoor_temps
        step_hours = h.step_hours
        n_steps = h.n_steps
        dt = h.dt
        dhw_pins = h.dhw_pins
        step_weekdays = h.step_weekdays
        holiday_flags = h.holiday_flags
        humidity = h.humidity
        params = self.model.params
        windows, learned_windows = self._effective_dhw_windows()
        (
            store,
            hours_mod,
            in_window,
            raw_draw_rates,
            draw_rates,
            floor_temps,
            ready_temps,
        ) = self._dhw_window_floors(
            params,
            windows,
            step_hours,
            step_weekdays,
            dt,
            n_steps,
            wood_temps,
            holiday_flags,
        )
        tank_exo_kw = store.space_flux(tank_exo_kw)

        # An external per-step cap (fuse guard, envelope, silent window) bounds
        # the block too, or a DHW slot alone could blow through the very limit
        # the cap encodes; a step it leaves no running level is off for hot water.
        p_dhw_run, min_run_power, off_steps = run_levels(
            p_max, params.min_electrical_power,
            self.config.clamp_planned_levels, run_caps, off_steps,
        )
        ready_temps = self._ready_when_full(store, ready_temps, floor_temps, h, min_run_power)

        # What a DHW block actually costs per kWh at each step, with the
        # surplus-covered fraction at the export price. Everything below that
        # ranks or optimizes against these, so a sunny midday can win a slot
        # over a merely cheap night without repricing the whole step.
        dhw_prices = self._dhw_planning_prices(prices, p_dhw_run, space_demand)

        # --- Anti-legionella cycle (see _dhw_legionella_plan) ---
        (
            legionella_due,
            legionella_hour,
            legionella_step,
            max_temp,
            lp_max_temp,
            runup_temps,
        ) = self._dhw_legionella_plan(
            h,
            params=params,
            hours_mod=hours_mod,
            draw_rates=draw_rates,
            ready_temps=ready_temps,
            floor_temps=floor_temps,
            p_dhw_run=p_dhw_run,
            dhw_prices=dhw_prices,
            off_steps=off_steps,
            exo_kw=tank_exo_kw if cycle_exo_kw is None else store.space_flux(cycle_exo_kw),
        )

        # How long stored heat actually survives in this tank. The learned
        # cooling rate drives it, so a well-insulated tank is allowed to
        # pre-heat much further ahead than a leaky one.
        max_lead_hours = self.model.dhw_hold_hours()
        owed = np.maximum(floor_temps, ready_temps)
        requirement = np.maximum(owed, runup_temps).view(Requirement)
        owed[legionella_step:] = requirement[legionella_step:]  # the hold a cycle is credited on is the cycle
        requirement.owed = owed

        # Steps a manual plan forces off. The planners must know these up
        # front: overlaying the pins on a finished schedule deleted the energy
        # in those steps without moving it anywhere, so the tank simply missed
        # its requirement — by several degrees in a demand window — and nothing
        # re-bought the shortfall in the steps that remained free. Force-on
        # stays an overlay below, because it adds energy rather than removing
        # planned energy the tank was counting on.
        forced_off: np.ndarray | None = None
        if dhw_pins is not None:
            pins_arr = np.asarray(dhw_pins, dtype=float)[:n_steps]
            mask = np.zeros(n_steps, dtype=bool)
            mask[: pins_arr.size] = ~np.isnan(pins_arr) & (pins_arr < 0.5)
            if mask.any():
                forced_off = mask
        if blocked:
            # v5.3.0: the pump's mode makes no hot water at all. Entering
            # through the same door as a forced-off pin is what keeps the
            # planners coherent: the LP, the greedy pass and the floor repair
            # all already know how to plan *around* unusable steps, so the
            # requirement stays visibly unmet rather than being deleted, and
            # nothing tries to buy the shortfall in a step that is equally
            # unusable. The difference from a pin is that this one is never
            # released — see ``optimize``'s docstring.
            forced_off = np.ones(n_steps, dtype=bool)
        if off_steps is not None:
            # #1910 (D1): a quiet Off window plans no hot-water slots in
            # exactly its steps, through that same door — the anti-legionella
            # run and every window's pre-heat are planned around it like any
            # other unusable step, buying their energy in the steps that
            # remain. Not a pin: the window is a scheduled decision, so the
            # pin-safety release loop in ``optimize`` never frees these.
            forced_off = _forced_off_with(forced_off, off_steps, n_steps)
        forced_off = _with_placement_ban(forced_off, placement_ban, n_steps)

        # Pre-heating is allowed anywhere in the horizon: the planners price the
        # standby losses of storing heat, so an early cheap hour wins only when
        # it is still cheaper after those losses. Capping the lead time instead
        # of pricing it is what used to pin heating to the demand windows.
        max_lead_steps = max(1, min(n_steps, int(np.ceil(max_lead_hours / dt))))

        # What the three planners share, built once: the derived price
        # series, the horizon geometry and the tank envelope (#1776).
        ctx = _DhwPlanContext(
            prices=dhw_prices,
            import_prices=prices,
            outdoor_temps=outdoor_temps,
            humidity=humidity,
            n_steps=n_steps,
            dt=dt,
            store=store,
            p_dhw_max=p_dhw_run,
            min_run_power=min_run_power,
            max_lead_steps=max_lead_steps,
            tank_exo_kw=tank_exo_kw, beside_kw=self._beside_kw,
        )

        # Stage 1: a linear program over the whole horizon finds the truly
        # cheapest feasible allocation. Stage 2 repairs whatever the linear
        # approximation got wrong against the real tank simulation.
        seed = self._plan_dhw_min_cost(
            ctx,
            initial_temp=initial_state.dhw_temperature,
            requirement=requirement,
            draw_rates=draw_rates,
            # The LP alone gets the coast-down band — see the ceiling block.
            max_temp=lp_max_temp,
            space_demand=space_demand,
            p_total_max=p_max,
            forced_off=forced_off,
        )

        schedule = self._plan_dhw_cheapest_first(
            ctx,
            initial_temp=initial_state.dhw_temperature,
            requirement=requirement,
            draw_rates=draw_rates,
            max_temp=max_temp,
            initial_plan=seed,
            forced_off=forced_off,
        )

        schedule = self._apply_dhw_min_run(
            plan=schedule,
            initial_temp=initial_state.dhw_temperature,
            outdoor_temps=outdoor_temps,
            draw_rates=draw_rates,
            dt=dt,
            p_dhw_max=p_dhw_run,
            min_run_power=min_run_power,
            max_temp=max_temp,
            humidity=humidity,
            exo_kw=tank_exo_kw,
        )

        # Rounding weak slots down leaves energy the tank was counting on
        # unbought, so the greedy planner runs once more to re-buy any
        # shortfall in steps that can still take a real block.
        schedule = self._plan_dhw_cheapest_first(
            ctx,
            initial_temp=initial_state.dhw_temperature,
            requirement=requirement,
            draw_rates=draw_rates,
            max_temp=max_temp,
            initial_plan=schedule,
            forced_off=forced_off,
        )

        # The tank's rating is physics, not preference, so it is enforced after
        # the economics rather than inside them. A step the clamp truncates
        # below the pump's practical minimum is then zeroed, never re-raised:
        # the rating always wins, and a published trickle is a power level the
        # on/off hardware cannot deliver.
        schedule = self._ctx_clamp(
            ctx, initial_state.dhw_temperature, draw_rates, max_temp, schedule)

        # The floor gets the same physics check the rating just got: the planners work on an affine tank,
        # and a plan that satisfied every linear floor drained the real one 1-2 °C under the minimum inside
        # an evening window (stress: winter_mild). Top up before each breach, then re-apply the rating.
        start_below = dhw_start_temps(params, initial_state, n_steps, legionella_step)
        tank, running = (ctx, initial_state.dhw_temperature, draw_rates), initial_state.dhw_charge_under_way
        schedule = place_startable(schedule, start_below, partial(self._ctx_temps, *tank), partial(
            self._repair_dhw_floor,
            ctx,
            initial_temp=initial_state.dhw_temperature,
            draw_rates=draw_rates,
            requirement=requirement,
            max_temp=max_temp,
            forced_off=forced_off,
        ), running)
        schedule = commit_charges(self, schedule, tank, (requirement, max_temp), forced_off, start_below, space_demand, running)
        # Not re-clamped here: the repair clamps inside its own loop, sizing its room on the END of a
        # step as the clamp does, so a block placed to close a breach is never deleted by the clamp.

        # --- External heat source (item 5) ---------------------------------
        # While something else is charging the tank for free, buying electric
        # hot water is the most expensive mistake available. Suppress the
        # planned slots that are *discretionary* — pre-heating ahead of a
        # window, and the topping-up inside one — for as long as the tank is
        # actually above the floor it has to meet.
        #
        # The legionella cycle is deliberately not suppressed by removing it:
        # instead, if the external source gets the tank to the disinfection
        # temperature on its own, the coordinator's existing observer resets
        # the timer and the requirement disappears by itself. That is a real
        # saving and an easy one to miss.
        if getattr(initial_state, "external_heat_active", False) or getattr(
            initial_state, "peak_guard_active", False
        ):
            free_temps = self._dhw_plan_temps(
                np.zeros(n_steps), initial_state.dhw_temperature, outdoor_temps, draw_rates, dt, humidity, tank_exo_kw)
            # Only suppress while coasting still meets the requirement. Running
            # out of hot water because a fire was assumed to keep burning is
            # exactly the asymmetric failure the detector is biased against.
            covered = free_temps[1:] >= requirement - 0.5
            horizon = min(n_steps, max(1, int(round(2.0 / max(dt, 1e-6)))))
            mask = np.zeros(n_steps, dtype=bool)
            mask[:horizon] = covered[:horizon]
            if legionella_step is not None:
                mask[legionella_step] = False
            mask = whole_charges(self.charge_runs, schedule, mask)
            schedule = np.where(mask, 0.0, schedule)

        next_window = _dhw_next_window_hours(h.start_time, hours_mod, step_weekdays, windows, params, holiday_flags, dt)

        # A manual plan overrides *timing* last, after the economics and the
        # external-heat suppression, because it expresses the user's explicit
        # intent: force-off zeroes the step, force-on gives it at least a run's
        # worth of power. The rating clamp is re-applied so a pinned-on step can
        # never be asked to boil an already-hot tank; the safety-release loop in
        # ``optimize`` handles the opposite risk, a force-off that would empty
        # it. The requirement is stashed for that loop to check against.
        if dhw_pins is not None:
            schedule = self._apply_dhw_pins(schedule, dhw_pins, min_run_power)
            # Same hygiene as the automatic path: a step the rating truncated
            # below the pump's minimum cannot actually run, even a pinned one.
            schedule = self._ctx_clamp(
                ctx, initial_state.dhw_temperature, draw_rates, max_temp, schedule)
        if blocked:
            # The invariant, restated after every path that can add energy —
            # including the manual force-on overlay directly above, which a
            # user may well have set before switching the pump to a mode that
            # cannot honour it. A pin expresses a preference; the mode is the
            # hardware. Cheap, and it means no future addition to this method
            # can quietly reopen a channel the pump refuses to serve.
            schedule = np.zeros_like(schedule)
        if off_steps is not None:
            # #1910: the same invariant for the Off window's steps, restated
            # for the same reason — a manual force-on pin inside a window
            # must not reopen what the schedule refuses to plan (D1: the
            # window means no slots there, nothing else).
            schedule = np.where(
                _forced_off_with(None, off_steps, n_steps), 0.0, schedule
            )
        return DhwPlan(
            floor_temps=floor_temps,
            ready_temps=ready_temps,
            draw_rates=raw_draw_rates,
            in_window=in_window,
            # The everyday charge limit, as one number: this is the plan's
            # published ceiling, and a disinfection cycle is an exception to
            # it rather than a redefinition of it. The per-step array stays
            # internal to the planning stages above.
            max_temp=float(params.dhw_max_temp),
            schedule=schedule,
            windows_text=format_windows(windows),
            windows_learned=learned_windows,
            next_window_in_hours=(
                round(next_window, 2) if next_window is not None else None
            ),
            legionella_due=legionella_due,
            legionella_hour=(
                round(legionella_hour, 2) if legionella_hour is not None else None
            ),
            legionella_step=legionella_step,
            max_lead_hours=max_lead_hours,
        ), requirement

    def _dhw_cop_profile(
        self,
        outdoor_temps: np.ndarray,
        tank_temps: np.ndarray,
        humidity: np.ndarray | None = None,
    ) -> np.ndarray:
        """Per-step DHW COP for a given assumed tank temperature trajectory."""
        return np.array(
            [
                max(
                    1.0,
                    self.model.marginal_cop(
                        float(outdoor_temps[i]), "dhw", float(tank_temps[i]), step_humidity(humidity, i)),
                )
                for i in range(len(outdoor_temps))
            ]
        )

    def _plan_dhw_min_cost(
        self,
        ctx: _DhwPlanContext,
        initial_temp: float,
        requirement: np.ndarray,
        draw_rates: np.ndarray,
        max_temp: np.ndarray,
        space_demand: np.ndarray | None = None,
        p_total_max: float | None = None,
        forced_off: np.ndarray | None = None,
    ) -> np.ndarray | None:
        """Minimum-cost DHW schedule over the whole horizon, as a linear program.

        ``forced_off`` marks steps a manual plan has pinned off. They enter as
        bounds rather than as a post-overlay, so the program buys the energy
        those steps would have carried in the free steps that remain instead of
        silently under-delivering against the availability floors.

        The tank is a linear store. Writing its dynamics out,

            T[m+1] = a·T[m] + (E[m] - D[m])/C + b
            a = 1 - UA·dt/C,  b = UA·T_ambient·dt/C

        makes the temperature at any step an affine function of the heat put
        in earlier: a kWh delivered at step ``j`` still contributes
        ``a^(m-1-j)/C`` degrees at step ``m``. The ``a^(m-1-j)`` factor *is*
        the standby loss, so buying heat early is automatically priced higher
        than buying it late — no artificial "don't pre-heat more than N hours
        ahead" cap is needed, and none is applied.

        Minimising ``Σ price[j]·E[j]/COP[j]`` subject to the availability
        floors and the tank's maximum temperature therefore yields the
        genuinely cheapest way to have hot water when the demand windows need
        it, whether that means heating inside the window or twelve hours
        earlier at the night tariff.

        ``space_demand`` closes the loop with the space-heating side. The pump
        serves one circuit at a time, so hot water bought in an hour where
        space heating already wants the whole compressor is not free: it
        displaces space heating into a more expensive hour. That displacement
        is piecewise linear in the DHW power, so it is modelled exactly, with
        an auxiliary variable per step priced at the premium space heating
        would have to pay to buy the same kWh in the cheapest hour that still
        has spare capacity. DHW therefore fills the cheap hours only up to the
        point where it starts competing, and pays the real price beyond it.

        ``max_temp`` is a per-step ceiling. The program wants the whole array:
        its tank-maximum block is one row per step, so a ceiling that rises
        for a disinfection cycle and decays afterwards is expressed exactly,
        with no scalar compromise between "hot enough to disinfect" and "no
        hotter than the user asked for on an ordinary evening".

        Returns ``None`` when the solve fails, so the caller can fall back to
        the greedy planner.
        """
        prices = ctx.prices
        outdoor_temps = ctx.outdoor_temps
        humidity = ctx.humidity
        n_steps = ctx.n_steps
        dt = ctx.dt
        p_dhw_max = ctx.p_dhw_max
        c_dhw = ctx.c_dhw
        if n_steps == 0 or c_dhw <= 0.0:
            return None

        requirement, max_temp = _within_ceiling(requirement, max_temp)
        params = self.model.params
        decay, _gain = ctx.tank_decay

        # Free trajectory: the tank with no heating (in combi, under the space side's flux).
        free = np.zeros(n_steps + 1)
        free[0] = initial_temp
        for i in range(n_steps):
            free[i + 1] = ctx.coast(draw_rates, i, free[i])

        # Influence matrix: A[m, j] = degrees at step m+1 per thermal kWh at j.
        idx = np.arange(n_steps)
        lag = idx[:, None] - idx[None, :]
        influence = np.where(lag >= 0, np.power(decay, np.maximum(lag, 0)) / c_dhw, 0.0)

        # COP is temperature dependent; solve once against the requirement
        # level, then re-solve against the trajectory the first pass produced.
        cop_temps = np.maximum(requirement, ctx.store.store_temp_for_tap(params.dhw_min_temp))
        cop = self._dhw_cop_profile(outdoor_temps, cop_temps, humidity)

        # Capacity contention with space heating, priced rather than ignored (the docstring's displacement).
        demand = np.zeros(n_steps) if space_demand is None else np.clip(np.asarray(space_demand, dtype=float), 0.0, None)
        headroom, premium = None, None
        if space_demand is not None and p_total_max is not None:
            headroom, premium = refill_premium(prices, demand, p_total_max, dt)

        n_extra = n_steps if headroom is not None else 0

        best: np.ndarray | None = None
        beside = 0.0 if self._beside_kw is None else self._beside_kw
        for _ in range(2):
            energy_max = np.maximum(dhw_heat_kw(params, cop, cop_temps, p_dhw_max, p_dhw_max + beside) * dt, 1e-9)
            # Shortfall slack keeps the program feasible when the requirement
            # simply cannot be met (cold start, undersized pump). The variable
            # is derated heat per COP, so ``g`` maps a draw to it, beside space.
            g = partial(heat_per_cop_kw, params, cop=cop, beside_kw=demand)
            objective = np.concatenate(
                [prices * (p_dhw_max / g(p_dhw_max)) / cop, np.full(n_steps, shortfall_price(prices))]
                + ([premium * dt] if premium is not None else [])
            )

            zeros = np.zeros((n_steps, n_steps))
            eye = np.eye(n_steps)
            rows = [
                np.hstack([-influence, -eye]),  # availability floor
                np.hstack([influence, zeros]),  # tank maximum temperature
            ]
            b_parts = [
                -(requirement - free[1:]),
                np.maximum(0.0, max_temp - free[1:]),
            ]
            if headroom is not None:
                # E[j]/(cop[j]*dt) - slope[j]*disp[j] <= g(headroom[j]): disp
                # is kW of draw, exact at the headroom and at the run power.
                over = p_dhw_max - headroom
                slope = np.divide(g(p_dhw_max) - g(np.minimum(headroom, p_dhw_max)), over,
                                  out=np.ones(n_steps), where=over > 0)
                rows.append(np.hstack([np.diag(1.0 / (cop * dt)), zeros]))
                b_parts.append(g(headroom))
            a_ub = np.vstack(rows)
            if n_extra:
                extra = np.zeros((a_ub.shape[0], n_extra))
                extra[2 * n_steps:, :] = -eye * slope
                a_ub = np.hstack([a_ub, extra])
            b_ub = np.concatenate(b_parts)

            bounds = (
                [
                    (
                        0.0,
                        0.0
                        if forced_off is not None and forced_off[j]
                        else float(energy_max[j]),
                    )
                    for j in range(n_steps)
                ]
                + [(0.0, None)] * n_steps
                + [(0.0, None)] * n_extra
            )

            try:
                result = linprog(
                    objective, A_ub=a_ub, b_ub=b_ub, bounds=bounds, method="highs"
                )
            except Exception as err:  # pragma: no cover - solver availability
                _LOGGER.debug("DHW cost LP raised %s; using greedy planner", err)
                return best

            if not result.success:
                _LOGGER.debug(
                    "DHW cost LP did not solve (%s); using greedy planner",
                    result.message,
                )
                return best

            solution = result.x
            if solution is None:  # pragma: no cover - success implies a vector
                return best
            energy = np.asarray(solution[:n_steps], dtype=float)
            best = np.clip(
                dhw_power_kw(params, cop_temps, energy / (cop * dt), cop, beside), 0.0, p_dhw_max
            )

            # Refine the COP estimate against the tank temperatures this plan
            # actually produces, so the cost ranking reflects reality.
            temps = self._ctx_temps(ctx, initial_temp, draw_rates, best)
            refined = self._dhw_cop_profile(outdoor_temps, temps[:-1], humidity)
            if np.allclose(refined, cop, rtol=0.02):
                break
            cop, cop_temps = refined, temps[:-1]

        return best

    @staticmethod
    def _apply_dhw_pins(
        plan: np.ndarray, dhw_pins: np.ndarray, min_run_power: float
    ) -> np.ndarray:
        """Overlay manual hot-water pins on a planned schedule.

        Force-off zeroes the step. Force-on guarantees at least a run's worth of
        power without capping how much more the planner already allocated, so
        the tank rating — re-applied by the caller — remains the only ceiling.
        Free steps (NaN) keep whatever the economics chose.
        """
        out = np.array(plan, dtype=float)
        for i in range(min(len(out), len(dhw_pins))):
            pin = float(dhw_pins[i])
            if _pin_is_free(pin):
                continue
            if pin >= 0.5:
                out[i] = max(out[i], min_run_power)
            else:
                out[i] = 0.0
        return out

    def _dhw_shortfall(
        self,
        temps: np.ndarray | None,
        plan: np.ndarray,
        initial_temp: float,
        outdoor_temps: np.ndarray,
        draw_rates: np.ndarray,
        dt: float,
        humidity: np.ndarray | None,
        requirement: np.ndarray,
        unreachable: set[int],
        exo_kw: np.ndarray | None = None,
    ) -> tuple[np.ndarray, np.ndarray, int | None]:
        """One round of a planner that fills breaches in time order: the tank
        trajectory under ``plan`` (re-simulated when ``temps`` is ``None``), the
        shortfall below ``requirement`` at each step, and the first step short
        by more than 0.05 K that is not already known ``unreachable`` (``None``
        when there is none). The greedy planner and the floor repair share it."""
        if temps is None:
            temps = self._dhw_plan_temps(plan, initial_temp, outdoor_temps, draw_rates, dt, humidity, exo_kw)
        gaps = requirement - temps[1 : plan.size + 1]
        for i in np.where(gaps > SHORTFALL_K)[0]:
            if int(i) not in unreachable:
                return temps, gaps, int(i)
        return temps, gaps, None

    def _dhw_plan_temps(
        self,
        plan: np.ndarray,
        initial_temp: float,
        outdoor_temps: np.ndarray,
        draw_rates: np.ndarray,
        dt: float,
        humidity: np.ndarray | None = None,
        exo_kw: np.ndarray | None = None,
    ) -> np.ndarray:
        return np.asarray(
            self.model.simulate_dhw_only(
                initial_temp=initial_temp,
                dhw_power_schedule=plan,
                outdoor_temps=outdoor_temps,
                draw_rates=draw_rates,
                dt_hours=dt,
                humidity=humidity,
                exo_kw=exo_kw, **walk_beside(self._beside_kw),
            )
        )

    def _dhw_extend_temps(
        self, temps: np.ndarray, from_step: int, plan: np.ndarray, outdoor_temps: np.ndarray,
        draw_rates: np.ndarray, dt: float, humidity: np.ndarray | None, exo_kw: np.ndarray | None,
    ) -> None:
        """Refresh ``temps`` past ``from_step`` after ``plan`` changed there."""
        self.model.extend_dhw_temps(
            temps, from_step, plan, outdoor_temps, draw_rates, dt_hours=dt,
            humidity=humidity, exo_kw=exo_kw, **walk_beside(self._beside_kw),
        )

    def _ctx_temps(
        self, ctx: _DhwPlanContext, initial_temp: float, draw_rates: np.ndarray, plan: np.ndarray
    ) -> np.ndarray:
        """The tank trajectory under ``plan`` on the context's own weather, step and inflow."""
        return self._dhw_plan_temps(plan, initial_temp, ctx.outdoor_temps, draw_rates, ctx.dt, ctx.humidity, ctx.tank_exo_kw)

    def _ctx_clamp(
        self, ctx: _DhwPlanContext, initial_temp: float, draw_rates: np.ndarray,
        max_temp: np.ndarray, plan: np.ndarray,
    ) -> np.ndarray:
        """``plan`` held to the tank's capacity on the context's own weather, step
        and inflow, a step the clamp leaves below a runnable block zeroed: the
        rating always wins, and a trickle is a power the hardware cannot deliver."""
        plan = self._clamp_dhw_to_capacity(
            plan, initial_temp, ctx.outdoor_temps, draw_rates, ctx.dt, max_temp, ctx.humidity, ctx.tank_exo_kw)
        return np.where(plan < ctx.min_run_power - 1e-9, 0.0, plan)

    def _repair_dhw_floor(
        self,
        ctx: _DhwPlanContext,
        *,
        plan: np.ndarray,
        initial_temp: float,
        draw_rates: np.ndarray,
        requirement: np.ndarray,
        max_temp: np.ndarray,
        forced_off: np.ndarray | None = None,
        start_below: np.ndarray | None = None,
    ) -> np.ndarray:
        """Top up the plan until the SIMULATED trajectory meets the floor.

        Bounded best-effort: each round finds the first step whose simulated
        temperature breaches the requirement, sizes the missing electrical
        energy at the tank's own marginal COP, and adds it at the cheapest
        step with headroom that can still reach the breach — after the last
        rating-pinned step before it, since heat added ahead of a full tank
        is refused, not stored. A demand no ceiling-legal plan can meet exits
        after the round limit with the closest achievable trajectory.

        ``max_temp`` is the per-step ceiling and is read per step: "full" is
        a local property once the ceiling moves. In the hours after a
        disinfection cycle the tank really is full against the everyday
        charge limit, and a top-up placed before one of those steps would be
        refused by the capacity clamp rather than stored — which is exactly
        what this search is trying to avoid.

        This stage runs AFTER the capacity clamp and is deliberately not
        re-clamped (see the caller), so it has to carry its own ceiling: it
        is the last word on the plan, and until v5.1.10 it relied on the
        model's tank-rating clamp to bound it, which only worked while the
        charge limit and the rating were the same number.
        """
        outdoor_temps = ctx.outdoor_temps
        humidity = ctx.humidity
        dt = ctx.dt
        p_dhw_max = ctx.p_dhw_max
        min_run_power = ctx.min_run_power
        prices = ctx.import_prices
        c_dhw = ctx.c_dhw
        plan = np.asarray(plan, dtype=float).copy()
        n = plan.size
        if n == 0 or requirement is None or c_dhw <= 0.0:
            return plan
        # Clipped to the ceiling, exactly as both planners clip it: a floor
        # the tank is not allowed to reach is not a target, it is a loop that
        # keeps buying blocks the tank cannot hold.
        req, ceiling = _within_ceiling(
            np.asarray(requirement, dtype=float)[:n], np.asarray(max_temp, dtype=float)[:n]
        )
        # The tank's own per-step decay, the same factor the linear program
        # uses: heat added now is worth less later, so the ceiling bound
        # below can price how much of a top-up still survives at each step.
        params = self.model.params
        decay, _ = ctx.tank_decay
        # Breaches no ceiling-legal top-up can close. Skipped rather than
        # returned on: a demand window later in the day is not helped by
        # giving up at the first step the tank cannot quite reach, and a
        # "ready" target that sits exactly ON the ceiling is exactly such a
        # step. Same shape as the greedy planner's `unreachable`.
        unreachable: set[int] = set()
        # Convergence is a min-run trickle per round in the worst case (a
        # cheap-step landscape already near the run cap), so the bound is
        # sized for a multi-degree breach at trickle pace, not for elegance.
        temps: np.ndarray | None = None
        for _ in range(48):
            temps, deficit, b = self._dhw_shortfall(
                temps, plan, initial_temp, outdoor_temps, draw_rates, dt,
                humidity, req, unreachable, ctx.tank_exo_kw,
            )
            if b is None:
                return plan
            # Heat added before a rating-pinned step is refused, so only
            # steps after the last full-tank moment can feed the breach.
            pinned = np.where(temps[: b + 1] >= ceiling[: b + 1] - 0.1)[0]
            lo = int(pinned[-1]) if pinned.size else 0
            headroom = p_dhw_max - plan[lo : b + 1]
            usable = headroom > 1e-6
            if forced_off is not None:
                usable &= ~np.asarray(forced_off[lo : b + 1], dtype=bool)
            usable &= startable_steps(plan, temps, start_below)[lo : b + 1]
            # Degrees of room under the ceiling for heat added at each
            # candidate. The heat is stored from the candidate to the breach,
            # decaying as it leaks away, so the bound is the tightest of
            # (room at m) / decay^(m-j) across that stretch — a step already
            # at its limit refuses the heat rather than passing it on.
            #
            # Beyond the breach the ceiling is not *bounded* here, it is
            # ENFORCED: heat the tank cannot hold later is refused, not
            # stored, so a top-up displaces the plan's own later charging
            # instead of stacking on top of it, and the capacity clamp below
            # performs exactly that displacement. Bounded over the whole
            # tail, every later step ON the charge limit reads as zero room
            # and the suffix-minimum carries that zero back over every
            # earlier candidate, refusing every top-up there is.
            gap = ceiling[lo : b + 1] - temps[lo + 1 : b + 2]
            if decay > 1e-6:
                weight = np.power(decay, np.arange(b + 1 - lo))
                scaled = gap / weight
                room_c = np.minimum.accumulate(scaled[::-1])[::-1] * weight
            else:
                room_c = gap
            usable &= room_c > 0.01
            # Cheapest first, and the whole ranking is walked here rather than
            # one candidate per re-simulation: a step that cannot take a
            # runnable block is not a reason to re-solve, only a reason to try
            # the next one.
            costs = np.where(usable, prices[lo : b + 1], np.inf)
            before = plan.copy()
            placed = False
            for j_local in np.argsort(costs, kind="stable"):
                j_local = int(j_local)
                if not usable[j_local]:
                    break
                j = lo + j_local
                cop_j = max(
                    self.model.marginal_cop(
                        float(outdoor_temps[j]), "dhw", store_temp=float(temps[j]),
                        humidity=step_humidity(humidity, j),
                    ),
                    0.5,
                )
                needed = dhw_added_power_kw(
                    params, float(temps[j]), plan[j], float(deficit[b]) * c_dhw / (dt * cop_j), cop_j,
                    _exo_at(self._beside_kw, j))
                # The room bound is sized against the HIGHEST COP that could
                # apply at this step, not the marginal one used to size the
                # need: the simulation delivers `compute_cop_dhw` thermal kWh
                # per electrical kWh, so a bound computed at a lower COP lets
                # the top-up quietly overshoot the ceiling it exists to
                # respect.
                cop_room = max(
                    cop_j,
                    self.model.marginal_cop(
                        float(outdoor_temps[j]), "dhw", float(temps[j]), step_humidity(humidity, j)),
                )
                room_kw = dhw_added_power_kw(
                    params, float(temps[j]), plan[j], float(room_c[j_local]) * c_dhw / (dt * cop_room), cop_room,
                    _exo_at(self._beside_kw, j))
                add = min(
                    float(np.clip(needed, min_run_power, headroom[j_local])),
                    room_kw,
                )
                new_level = plan[j] + add
                if new_level < min_run_power - 1e-9:
                    runnable = min(min_run_power, p_dhw_max)
                    if runnable > plan[j] + room_kw + 1e-9:
                        # A block the pump could actually run would push the
                        # tank past the charge limit. Overshooting the user's
                        # own ceiling to close a fraction of a degree is the
                        # wrong trade, so this step drops out.
                        continue
                    new_level = runnable
                plan[j] = min(p_dhw_max, new_level)
                placed = True
                break
            if placed:
                # The top-up is legal up to the breach by construction; past
                # it, the tank simply has less room left for what the plan
                # was going to buy anyway. The clamp takes that back — it is
                # exact against the same simulation this loop runs, so it
                # removes only heat the tank would genuinely have refused,
                # and it cannot touch the step just topped up. A step it
                # truncates below a runnable block is zeroed, the same rule
                # the caller applies to its own clamp: a published trickle is
                # a power the on/off hardware cannot deliver.
                plan = self._ctx_clamp(ctx, initial_temp, draw_rates, ceiling, plan)
                if np.array_equal(plan, before):
                    # The block went in and came straight back out. Repeating
                    # it is a loop, not a repair, so this breach is recorded
                    # as one nothing ceiling-legal closes and the search moves
                    # on to the next.
                    unreachable.add(b)
                else:
                    temps = self._ctx_temps(ctx, initial_temp, draw_rates, plan)
            else:
                # Nothing ceiling-legal can fix this step; move on rather than
                # abandoning every later breach with it.
                unreachable.add(b)
        return plan

    def _clamp_dhw_to_capacity(
        self,
        plan: np.ndarray,
        initial_temp: float,
        outdoor_temps: np.ndarray,
        draw_rates: np.ndarray,
        dt: float,
        max_temp: np.ndarray,
        humidity: np.ndarray | None = None,
        exo_kw: np.ndarray | None = None,
    ) -> np.ndarray:
        """Never deliver more heat than the tank has room for.

        The planners work against a linearised tank and a fixed run power, and
        both approximations can overshoot the tank's rating:

        * the minimum-run rounding raises a sub-minimum slot to a power the
          hardware can actually deliver, which on a small tank is an enormous
          step — a 20 L tank gains nearly 20 °C from one 15-minute block;
        * with negative prices the cost term *rewards* consumption, so the LP
          pushes against its temperature ceiling and the linearisation's error
          lands on the wrong side of it.

        This walks the plan through the real tank simulation and truncates any
        step that would exceed the rating. It is a physical bound rather than a
        preference, so it belongs after the economics rather than inside them:
        no plan may boil the tank, however cheap the electricity.

        Takes the per-step value of ``max_temp``: this walks the trajectory
        one step at a time, so each step is truncated against its own
        ceiling. That is what lets a disinfection cycle charge past the
        everyday limit at the step it was placed at, and what stops the plan
        re-heating the tank in the hours after it while the boost heat is
        still coasting out.
        """
        plan = np.array(plan, dtype=float)
        if plan.size == 0:
            return plan

        ceiling = np.asarray(max_temp, dtype=float)
        params = self.model.params
        store = params.dhw_store
        capacity, ua, inlet = store.capacity_kwh_per_c, store.ua_kw_per_c, store.inlet_c
        temp = float(initial_temp)

        for i in range(len(plan)):
            cop = max(
                self.model.marginal_cop(float(outdoor_temps[i]), "dhw", temp, step_humidity(humidity, i)),
                0.1,
            )
            # Headroom in kW electrical: how much may be delivered this step
            # before the tank passes its rating. Negative when the tank is
            # already over, which happens when it *starts* over — heating is
            # then simply forbidden rather than reversed, because the plan
            # cannot un-heat water.
            #
            # The step the tank actually runs is
            #
            #     T' = T + (cop·P − q_draw − q_loss)·dt / C
            #
            # so the power that lands exactly ON the ceiling has to pay for
            # the draw and the standby loss as well as the rise. Sizing the
            # allowance from the rise alone (as this did until v5.1.10) made
            # the clamp systematically tight: every truncated step landed
            # BELOW the ceiling it was aimed at, which is why a disinfection
            # ramp pinned to its own per-step band topped out at 59.90
            # instead of 60.00, and why the floor repair's in-window top-ups
            # read as rating breaches and were truncated back out. Both
            # terms are taken at the same tank temperature and the same COP
            # the simulation below uses, so the two cannot disagree.
            # Bounding on the step's END rather than its start is what makes
            # this agree with the floor repair, which measures its room the
            # same way: a tank that begins a step ON the limit and is drawn
            # 2 °C down during it does have room, and a clamp that answered
            # "none" there deleted the very top-up the repair had just placed,
            # round after round. A tank genuinely over the limit still cannot
            # be heated — `allowed` comes out negative and floors at zero,
            # so the hours after a disinfection cycle stay closed to
            # re-heating exactly as before.
            q_draw = float(draw_rates[i]) * dhw_draw_scale(store.tap_temp_for_store(temp), inlet)
            q_loss = ua * (temp - store.ambient_c)
            headroom_c = float(ceiling[i]) - temp
            exo_i = _exo_at(exo_kw, i)
            beside = _exo_at(self._beside_kw, i)
            allowed = dhw_power_kw(params, temp, (headroom_c * capacity / dt + q_draw + q_loss - exo_i) / cop, cop, beside)
            plan[i] = float(np.clip(plan[i], 0.0, max(0.0, allowed)))

            # Stepped through the same simulation the planners use, so the
            # clamp cannot disagree with the trajectory it is protecting.
            temp = float(
                self.model.simulate_dhw_step(
                    dhw_temp=temp,
                    dhw_power_thermal=dhw_heat_kw(params, cop, temp, plan[i], plan[i] + beside),
                    hour_of_day=0.0,
                    dt_hours=dt,
                    draw_power=float(draw_rates[i]),
                    exo_kw=exo_i,
                    store=store,
                )
            )

        return plan

    def _apply_dhw_min_run(
        self,
        plan: np.ndarray,
        initial_temp: float,
        outdoor_temps: np.ndarray,
        draw_rates: np.ndarray,
        dt: float,
        p_dhw_max: float,
        min_run_power: float,
        max_temp: np.ndarray,
        humidity: np.ndarray | None = None,
        exo_kw: np.ndarray | None = None,
    ) -> np.ndarray:
        """Round sub-minimum runs up to a power the pump can actually deliver.

        A DHW valve is on or off; a planned 0.05 kW trickle is not something
        the hardware can do. Each slot below the practical minimum is raised to
        it while the tank stays within its rating, and zeroed when raising it
        would boil the plan over. Deciding per slot matters: the all-or-nothing
        version of this repair gave up on *every* weak slot whenever raising
        them all at once would overshoot, and published a plan full of powers
        the hardware cannot run. The energy a zeroed slot was carrying is
        re-bought by the greedy pass the caller runs after this.

        ``max_temp`` is the per-step ceiling, and this test needs it aligned
        with the trajectory rather than reduced to one number: after a
        disinfection cycle the tank sits legitimately above the everyday
        charge limit while the boost heat coasts out of it, and a
        ``max(trajectory) <= one scalar`` test would read that as a breach
        and refuse every weak slot for the rest of the day. The reference is
        therefore the ceiling *or* the trajectory the plan already produces,
        whichever is higher — raising a slot has to make nothing worse, which
        is the question this repair is actually asking.

        Each weak slot's check extends the current trajectory from the
        slot's own start state rather than replaying the horizon from t=0
        (#1230): the candidate's prefix is the current plan's prefix, so the
        same step function in the same order yields bit-identical decisions
        and plans.
        """
        plan = np.array(plan, dtype=float)
        weak = np.where((plan > 1e-6) & (plan < min_run_power))[0]
        if weak.size == 0:
            unchanged: np.ndarray = np.clip(plan, 0.0, p_dhw_max)
            return unchanged

        # temps[0] is the tank as found, which no plan can change, so it is
        # held to the first step's ceiling exactly as the flat test did.
        ceiling = np.asarray(max_temp, dtype=float)
        ceiling = np.concatenate([ceiling[:1], ceiling]) + 0.5

        run_power = min(min_run_power, p_dhw_max)
        base = self._dhw_plan_temps(plan, initial_temp, outdoor_temps, draw_rates, dt, humidity, exo_kw)
        joint = plan.copy()
        joint[weak] = run_power
        joint_temps = self._dhw_plan_temps(joint, initial_temp, outdoor_temps, draw_rates, dt, humidity, exo_kw)
        joint_limit = np.maximum(
            ceiling[: joint_temps.size], base[: joint_temps.size]
        )
        if bool(np.all(joint_temps <= joint_limit + 1e-9)):
            jointly_raised: np.ndarray = np.clip(joint, 0.0, p_dhw_max)
            return jointly_raised

        for i in weak:
            slot = int(i)
            # The candidate is the current plan with this one slot raised, and
            # a raise at `slot` cannot change any state before it, so its
            # trajectory shares the current one's prefix exactly. Extending
            # from the state at the slot's own start — instead of replaying
            # the horizon from t=0 per weak slot (#1230) — runs the same step
            # function in the same order on the same values, so every
            # decision and the plan it produces are bit-identical to the full
            # replay's; only the skipped prefix work differs.
            plan[slot] = run_power
            candidate = base.copy()
            if self._dhw_raise_fits(
                    candidate, base, ceiling, slot, plan, outdoor_temps, draw_rates, dt, humidity, exo_kw):
                base = candidate
            else:
                plan[slot] = 0.0
                # Zeroing a slot only lowers the trajectory, so the reference
                # is refreshed rather than left describing a plan that no
                # longer exists — from the slot, for the same prefix-reuse
                # reason as the check itself.
                self._dhw_extend_temps(base, slot, plan, outdoor_temps, draw_rates, dt, humidity, exo_kw=exo_kw)
        repaired: np.ndarray = np.clip(plan, 0.0, p_dhw_max)
        return repaired

    def _dhw_raise_fits(
        self,
        candidate: np.ndarray,
        base: np.ndarray,
        ceiling: np.ndarray,
        slot: int,
        plan: np.ndarray,
        outdoor_temps: np.ndarray,
        draw_rates: np.ndarray,
        dt: float,
        humidity: np.ndarray | None,
        exo_kw: np.ndarray | None = None,
    ) -> bool:
        """Extend ``candidate`` from ``slot`` and say whether it stays in bounds.

        The extension runs ``_DHW_MIN_RUN_CHUNK`` steps at a time and stops at
        the first chunk with a step above ``max(ceiling, base)``: a raise that
        breaches at once used to be simulated to the horizon anyway, 12-23 %
        of a single-zone DHW solve (R9 D9-s1-04). The same step function runs
        on the same values in the same order, so every decision is the whole
        suffix's; a refused candidate is discarded, never read past its stop.
        """
        size = plan.size
        pos = slot
        while pos < size:
            end = pos + _DHW_MIN_RUN_CHUNK
            self._dhw_extend_temps(candidate, pos, plan[:end], outdoor_temps, draw_rates, dt, humidity, exo_kw=exo_kw)
            limit = np.maximum(ceiling[pos + 1: end + 1], base[pos + 1: end + 1])
            if not bool(np.all(candidate[pos + 1: end + 1] <= limit + 1e-9)):
                return False
            pos = end
        return True

    def _plan_dhw_cheapest_first(
        self,
        ctx: _DhwPlanContext,
        initial_temp: float,
        requirement: np.ndarray,
        draw_rates: np.ndarray,
        max_temp: np.ndarray,
        initial_plan: np.ndarray | None = None,
        forced_off: np.ndarray | None = None,
    ) -> np.ndarray:
        """Greedily top up a DHW plan in the cheapest feasible hours.

        Steps in ``forced_off`` are never candidates: a manual pin removed them
        from play, and the shortfall they leave has to be bought elsewhere.

        Used to repair whatever the linear cost program left short — the linear
        tank model ignores the COP's dependence on tank temperature and the
        10 °C cold-water floor — and as a complete fallback when that solve is
        unavailable.

        Repeatedly simulates the tank, finds the first step where the
        availability requirement would be missed, and buys the missing energy
        from the cheapest steps that precede it.

        Slots are ranked by *effective* price, i.e. the raw price inflated by
        the standby energy that would be lost while the heat waits in the tank.
        Storing early is therefore only chosen when it is genuinely cheaper than
        heating closer to the moment the water is needed.

        Because DHW production is a deferrable, essentially on/off load, this
        cheapest-first allocation is the cost-optimal strategy for it — and,
        unlike a gradient solve, it produces blocks the heat pump can actually
        run.
        """
        prices = ctx.prices
        outdoor_temps = ctx.outdoor_temps
        humidity = ctx.humidity
        n_steps = ctx.n_steps
        dt = ctx.dt
        p_dhw_max = ctx.p_dhw_max
        min_run_power = ctx.min_run_power
        max_lead_steps = ctx.max_lead_steps
        c_dhw = ctx.c_dhw
        if initial_plan is None:
            plan = np.zeros(n_steps)
        else:
            plan = np.clip(
                np.array(initial_plan, dtype=float), 0.0, p_dhw_max
            )
        if n_steps == 0 or c_dhw <= 0.0:
            return plan

        requirement, max_temp = _within_ceiling(requirement, max_temp)

        # Fraction of stored heat lost per hour of storage: raising the tank by
        # ΔT stores C·ΔT kWh but adds U·ΔT kW of standby loss.
        params = self.model.params
        loss_rate_per_hour = ctx.store.ua_kw_per_c / c_dhw

        unreachable: set[int] = set()
        temps, walk_from = np.full(n_steps + 1, float(initial_temp)), 0
        for _ in range(400):
            k = walk_to_shortfall(self, ctx, temps, walk_from, plan, draw_rates, requirement, unreachable)
            if k is None:
                break

            needed_kwh = float(requirement[k] - temps[k + 1]) * c_dhw

            # The tank may not be planned above its ceiling, except that a
            # requirement (an anti-legionella cycle, typically) always has to
            # remain reachable. Per step, because the ceiling itself is: the
            # 1 °C working margin comes off each step's own limit, and the
            # step carrying the disinfection requirement keeps it.
            ceiling = np.maximum(max_temp - 1.0, float(requirement[k]))

            def usable(j: int) -> bool:
                if forced_off is not None and forced_off[j]:
                    return False
                return bool(
                    plan[j] < p_dhw_max - 1e-6
                    and temps[j + 1] < ceiling[j] - 0.1
                )

            candidates = [
                j for j in range(max(0, k - max_lead_steps), k + 1) if usable(j)
            ]
            if not candidates:
                candidates = [j for j in range(0, k + 1) if usable(j)]
            if not candidates:
                # Nothing can fix this step; move on rather than abandoning the
                # rest of the horizon.
                unreachable.add(k)
                walk_from = k + 1
                continue

            def retained_fraction(j: int) -> float:
                return max(0.15, 1.0 - loss_rate_per_hour * (k - j) * dt)

            # Cheapest first, where "cheap" accounts for the heat lost while
            # stored; on a tie prefer the latest slot so the heat is stored for
            # as short a time as possible and blocks stay contiguous.
            candidates.sort(
                key=lambda j: (float(prices[j]) / retained_fraction(j), -j)
            )

            added = 0.0
            for j in candidates:
                cop = max(
                    1.0,
                    self.model.marginal_cop(
                        float(outdoor_temps[j]), "dhw", float(requirement[k]), step_humidity(humidity, j)),
                )
                beside = _exo_at(self._beside_kw, j)
                full, now = (dhw_heat_kw(params, cop, float(temps[j]), q, q + beside)
                             for q in (p_dhw_max, plan[j]))
                spare_thermal_kwh = (full - now) * dt
                # Heat added at step j raises every later tank temperature, so
                # the ceiling has to be respected across the whole stretch the
                # heat is stored for — not just at step j. With a per-step
                # ceiling the binding step is whichever has the least room
                # left, which is the same "peak against a flat ceiling" test
                # when the ceiling does not move.
                headroom_kwh = max(
                    0.0,
                    float(np.min(ceiling[j : k + 1] - temps[j + 1 : k + 2]))
                    * c_dhw,
                )
                take = min(
                    needed_kwh / retained_fraction(j),
                    spare_thermal_kwh,
                    headroom_kwh,
                )
                if take <= 1e-6:
                    continue
                plan[j] += dhw_added_power_kw(params, float(temps[j]), plan[j], take / (cop * dt), cop, beside)
                # Never plan a run below the pump's practical minimum: a
                # fraction of a kW cannot be delivered by an on/off DHW valve.
                if 0.0 < plan[j] < min_run_power:
                    plan[j] = min_run_power
                added = take
                # Charging one slot changes every later tank temperature, so
                # the next round walks on from it. This is what keeps the plan
                # from overshooting the tank's maximum temperature.
                walk_from = j
                break

            if added <= 1e-9:
                # No candidate could absorb energy for this step either.
                unreachable.add(k)
                walk_from = k + 1

        return np.clip(plan, 0.0, p_dhw_max)

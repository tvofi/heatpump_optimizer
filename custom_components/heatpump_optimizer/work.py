"""What one solve may spend, in counted work, and how the next one's budget follows from the last.

A solve that outruns the worker's deadline is killed, and a machine that is always too slow then never gets a
new plan. So after a kill the next solve gets a budget. It is counted, never timed: the solver reads no clock,
and the same inputs with the same budget give the same plan. A unit is one horizon step of one objective batch.

THE METER (:class:`Work`). ``optimize`` opens one per solve (:func:`begin`) and every stage charges it
(:func:`current`). Without a budget it only counts, and the plan is what it would be without it. With one, an
optional stage starts only if what is left covers a like stage's cost, and a descent takes its share of half of
what is left. Dropped in this order: cap-repair rounds, the arms of a branched solve, starts, evaluations. Never
dropped: the hot-water build, the serving arm's passes, the pins' safety re-solves, the final walk.

THE NEXT BUDGET (:class:`Pace`, :func:`budget`). It counts one entry's solves, not hours, and is judged by what the
machine did per second in the last solve of its kind it finished: a unit costs a shortened solve up to twice as much.

THE RESERVE (:func:`reserve_k`). A shortened plan keeps above every comfort floor what a day 2 K colder than its forecast
takes before a later plan can help. A full solve gets no reserve and is as it was.

THE REFUSALS (:func:`refusal`). A shortened plan was played against the pump running alone in a plant that is not
the model. A house where it lost, for a cause that could be named, is refused: it gets a full solve every cycle, as
if this module were not there. The plan already in force stands until ``plan_stale_limit_minutes`` lets it go; a
house that is refused while a shortened plan is in force keeps that plan until then too, or until a full one lands.
"""
from __future__ import annotations

import contextvars
import math
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import replace
from typing import Any, NamedTuple, TypeVar

import numpy as np

from . import emitters
from .const import WATER_SPECIFIC_HEAT, finite_float
from .zone_groups import legacy_zone_groups

_T = TypeVar("_T")

#: Starts share a budget until each has this many evaluations; under it fewer starts run.
EVALUATIONS_PER_START = 40
#: One hot-water tank step costs about a quarter of a horizon step of an objective batch.
TANK_STEP_UNITS = 0.25
#: One step of the priced hot-water charge program (``dhw_charges._StoreProgram``), by its time beside a unit's: 465 to 623 µs, 36 to 41 µs.
PROGRAM_STEP_UNITS = 14.0
#: What a quick solve gets of a whole one's budget: it does less per second, as fewer starts share a batch, and runs about half the descents.
QUICK_SHARE = 0.4
#: The evaluations a run may take however little is left.
_LEAST_EVALUATIONS = 2

#: The worker's deadline, seconds, which ``coordinator.PROCESS_REPLY_TIMEOUT_S`` derives.
DEADLINE_S = 1800.0
#: The first budget of a machine whose speed and need are unknown, and the least one, units.
FIRST_UNITS, LEAST_UNITS = 75000.0, 18750.0
#: The most a full solve, whose starts share their batches, does in a second over a shortened one, which runs them in turn.
_BESIDE_GAIN = 2.1
#: A budget by speed is what the machine does in this share of the deadline.
_PACED_SHARE = 2.0 / 3.0
#: Hours of shortened plans between two tries of a full solve that is not expected to finish, by kills so far.
_RETRY_HOURS = (2.0, 4.0, 8.0, 24.0)
#: Kills after which the expectation that the full solve fits is no longer trusted.
_TRUSTED_KILLS = 4


class Work:
    """One solve's meter: its budget (``None``: none), what it spent, and what it dropped, by stage."""

    def __init__(self, budget: float | None = None) -> None:
        self.budget, self.spent = budget, 0.0
        self.dropped: dict[str, int] = {}
        #: Parts an error took: a start, a descent, a commit of runs.
        self.lost = 0
        #: What one whole arm of this solve cost: the estimate for the next.
        self.arm = 0.0
        #: Each multi-start's ends: a descent's score and the sum of its plan.
        self.searches: list[list[tuple[float, float]]] = []

    def charge(self, units: float) -> None:
        """Count ``units`` spent."""
        self.spent += units

    def walked(self, steps: int) -> None:
        """Count ``steps`` of a hot-water tank's walk."""
        self.charge(steps * TANK_STEP_UNITS)

    def ran(self, evaluations: int, variables: int, cap: int | None) -> None:
        """Count one descent, and that it ended on its ``cap`` where it did."""
        self.charge(evaluations * variables)
        if cap is not None and evaluations >= cap:
            self._drop("evaluations")

    @property
    def unspent(self) -> float:
        """What may still be spent."""
        return math.inf if self.budget is None else max(0.0, self.budget - self.spent)

    def _drop(self, stage: str, count: int = 1) -> None:
        self.dropped[stage] = self.dropped.get(stage, 0) + count

    def affords(self, stage: str, estimate: float) -> bool:
        """Whether an optional ``stage`` may start: what is left covers ``estimate``."""
        if self.unspent >= estimate:
            return True
        self._drop(stage)
        return False

    def affords_repair(self, first: bool) -> bool:
        """Whether a due cap-repair round may start: the first against a fifth of the budget, a later one against an arm."""
        return self.budget is None or self.affords("repair", 0.2 * self.budget if first else self.arm)

    def cap(self, variables: int) -> int | None:
        """The evaluations a run outside a multi-start may take: a quarter of what is left."""
        return None if self.budget is None else max(_LEAST_EVALUATIONS, int(self.unspent / 4.0 / variables))

    def descents(self, wanted: int, variables: int) -> tuple[int, int | None]:
        """How many of ``wanted`` ranked descents run, and the evaluations each may take: half of what is left, shared."""
        if self.budget is None:
            return wanted, None
        evaluations = self.unspent / 2.0 / variables
        kept = min(wanted, max(1, int(evaluations // EVALUATIONS_PER_START)))
        if kept < wanted:
            self._drop("starts", wanted - kept)
        return kept, max(_LEAST_EVALUATIONS, int(evaluations // kept))

    def options(self, base: dict[str, Any], variables: int, cap: int | None) -> dict[str, Any]:
        """scipy's options for one run: ``base``, and the evaluations it may take, ``cap`` or this meter's own."""
        most = self.cap(variables) if cap is None else cap
        return base if most is None else {**base, "maxfun": most}

    def affordable(self, stage: str, wanted: Iterable[_T]) -> Iterator[_T]:
        """The ``wanted`` runs in order, until what is left no longer covers a whole arm."""
        for run in wanted:
            if not self.affords(stage, self.arm):
                return
            yield run

    def as_arm(self, run: Callable[[], _T]) -> _T:
        """``run()``, its cost kept as what a whole arm takes."""
        before = self.spent
        result = run()
        self.arm = self.spent - before
        return result


#: The solve this context runs under. A lane of ``lockstep`` copies the context and so charges the same meter;
#: outside a solve the default counts for nobody.
_CURRENT: contextvars.ContextVar[Work] = contextvars.ContextVar("hpo_solve_work", default=Work())


def current() -> Work:
    """The running solve's meter."""
    return _CURRENT.get()


def begin(budget: float | None, quick: bool = False) -> Work:
    """Open a solve's meter; a ``quick`` one gets its share of ``budget``."""
    meter = Work(budget if budget is None or not quick else budget * QUICK_SHARE)
    _CURRENT.set(meter)
    return meter


#: The schema of the store that keeps a :class:`Pace` (``boost.keep_pace``).
PACE_STORE_VERSION = 1


class Pace(NamedTuple):
    """One entry's memory of its solves."""

    #: Units the last finished full solve took; 0 where none has finished.
    need: float = 0.0
    #: Units per second of the last finished full solve; 0 where none has finished.
    speed: float = 0.0
    #: Full solves killed since a full one last finished.
    kills: int = 0
    #: Solves killed in a row; a shortened one counts twice, as only the minimum is surely smaller.
    row: int = 0
    #: Shortened plans since the last kill of a full solve.
    waited: int = 0
    #: Units per second of the last finished shortened solve; 0 where none has finished.
    short_speed: float = 0.0


def stored_pace(stored: Any) -> Pace:
    """The :class:`Pace` an entry's store holds (``Pace._asdict``); a field it lacks, or holds as no number of its kind, starts anew."""
    held = stored if isinstance(stored, Mapping) else {}
    old = "short_speed" not in held  # written by a release whose every solve ran its starts in turn, and took longer for it
    if old:
        held = {**held, "short_speed": held.get("speed")}
    pace = Pace(**{name: type(blank)(max(blank, finite_float(held.get(name), blank))) for name, blank in Pace()._asdict().items()})
    return pace._replace(kills=min(pace.kills, 1)) if old else pace  # a full solve is tried after two hours, not after a day


def _fits(pace: Pace) -> bool:
    """Whether the full solve is expected inside the deadline; an unknown one is not. Judged by what the last one did in a
    second, or by less where a shortened one since then shows that the machine has slowed down. How much the starts gain
    beside each other differs by house, so the most they may gain is trusted after one kill and no gain after the next."""
    gain = _BESIDE_GAIN if pace.kills < 2 else 1.0
    speed = min(pace.speed, gain * pace.short_speed) if pace.short_speed else pace.speed
    return pace.need > 0.0 and speed > 0.0 and pace.need / speed <= DEADLINE_S


def _paced(pace: Pace) -> float:
    """What this machine does in two thirds of the deadline in a shortened solve, down to a power of two; :data:`FIRST_UNITS`
    without a speed. Before the first shortened one its speed is the least that a full one's leaves."""
    speed = pace.short_speed or pace.speed / _BESIDE_GAIN
    if speed <= 0.0:
        return FIRST_UNITS
    return max(LEAST_UNITS, 2.0 ** math.floor(math.log2(max(1.0, speed * DEADLINE_S * _PACED_SHARE))))


def _retry_after(pace: Pace, minutes: float) -> int:
    """The wait before the full solve is tried again, as shortened plans at one every ``minutes``."""
    return max(1, round(_RETRY_HOURS[min(pace.kills, len(_RETRY_HOURS)) - 1] * 60.0 / minutes))


def budget(pace: Pace, minutes: float, refused: str) -> float | None:
    """The next solve's budget, units; ``None`` for a full solve, which a ``refused`` house always gets."""
    if refused:
        return None
    if pace.row > 1:
        return LEAST_UNITS
    if pace.row:
        return max(LEAST_UNITS, min(pace.need / 2.0 if pace.need else FIRST_UNITS, _paced(pace)))
    if not pace.kills or (pace.kills <= _TRUSTED_KILLS and _fits(pace)):
        return None
    return None if pace.waited >= _retry_after(pace, minutes) else _paced(pace)


def after_solve(pace: Pace, was: float | None, spent: float, seconds: float) -> Pace:
    """``pace`` once a solve under the budget ``was`` finished, having ``spent`` its units in ``seconds``."""
    speed = spent / max(seconds, 1e-3)
    if was is None:
        return Pace(need=spent, speed=speed)
    return pace._replace(short_speed=speed, row=0, waited=pace.waited + 1)


def after_timeout(pace: Pace, was: float | None) -> Pace:
    """``pace`` once the worker was killed at its deadline in a solve under the budget ``was``."""
    if was is None:
        return pace._replace(kills=pace.kills + 1, row=pace.row + 1, waited=0)
    return pace._replace(row=pace.row + 2)


#: Heat a day must need, and need beyond what house and tank already hold, for a plan to have work to do, kWh.
_LEAST_NEED_KWH, _LEAST_ASK_KWH = 8.0, 5.0
#: Gains that heat an occupied house by themselves, kW, and the kW a W/m² of sun brings through a m² of window.
_IDLE_GAIN_KW, _SUN_KW_PER_W = 0.3, 2.5e-4
#: How far a day's draw is heated, K.
_DRAW_RISE_K = 35.0
#: The heat a pump is expected to make of a kWh when it is asked whether it can carry the day.
_LOW_COP = 2.0
#: How much colder than its forecast a day may be, K, and a shortened plan still keep its floor.
_FORECAST_MISS_K = 2.0


def refusal(params: Any, config: Any, inputs: Any, minutes: float) -> str:
    """Why no shortened plan may enter this house, or ``""``. Reads what the solve is given, a cycle every ``minutes``.

    The first reason that holds is the one published, in this order: what the house is, then what the user set (an
    Off window before a power cap, where both close a step), then what the day is.
    """
    limits, prices = inputs.limits, np.asarray(inputs.forecast.prices, dtype=float)
    if params.one_store or params.dhw_wood_coil_enabled:
        return "store_makes_hot_water"
    if params.topology_layout == "two_tank_4way":
        return "four_way_valve"
    if params.several_zones and not params.buffer_is_store:
        return "zones_without_store"
    if limits.off_steps is not None and bool(np.any(limits.off_steps)):
        return "quiet_hours"
    from . import runs
    # The level itself, not ``_duty_floor``: where levels are not held to the floor the solver's mask misses such a step.
    level = max(float(params.min_electrical_power), runs.LEAST_HOT_WATER_KW)
    if runs.off_under_floor(None, limits.power_caps_extra, level) is not None:
        return "power_cap_under_lowest_level"
    if float(np.ptp(prices)) < 0.5 * max(float(np.mean(prices)), 0.01):
        return "flat_prices"
    if float(np.min(prices)) < 0.0:
        return "negative_prices"
    return _held_refusal(params, config, minutes) or _day_refusal(params, config, inputs)


def reserve_k(params: Any, minutes: float) -> float:
    """How far a day colder than its forecast takes the house down before new heat reaches the room, K.

    The next solve sees the miss after a cycle, and what it then buys passes the slab first. Left alone that long, the
    house sinks towards an equilibrium lower by the miss itself, at its own time constant.
    """
    zones = params.zone_groups or legacy_zone_groups(params)
    slabs = [zone for zone in zones if zone.slab_mass_kwh_per_k > 0.0 and zone.slab_transfer_kw_per_k > 0.0]
    transfer = sum(zone.slab_transfer_kw_per_k for zone in slabs)
    late_h = minutes / 60.0 + (sum(zone.slab_mass_kwh_per_k for zone in slabs) / transfer if slabs else 0.0)
    loss = params.house_heat_loss_base * params.house_heat_loss_scale
    return _FORECAST_MISS_K * -math.expm1(-late_h * loss / params.envelope_thermal_mass)


def shortened(params: Any, inputs: Any, units: float, minutes: float) -> Any:
    """``inputs`` for a solve under a budget of ``units``: every floor is raised by :func:`reserve_k`."""
    limits, steps = inputs.limits, len(inputs.forecast.prices)
    margins = np.full(steps, reserve_k(params, minutes))
    if limits.min_temp_margins is not None:
        margins = margins + np.resize(np.asarray(limits.min_temp_margins, dtype=float), steps)
    return replace(inputs, limits=replace(limits, work_budget=units, min_temp_margins=margins))


def _held_refusal(params: Any, config: Any, minutes: float) -> str:
    """The reasons read from what house and tank hold: a plan needs more than what the reserve and one step's draw take."""
    if reserve_k(params, minutes) >= config.target_temp - config.min_temp:
        return "house_cools_too_fast"
    if params.dhw_enabled:
        drawn = params.dhw_draw_power * max(params.effective_dhw_draw_pattern()) * config.dt_hours
        store = params.dhw_store
        if drawn > store.capacity_kwh_per_c * (store.charge_max_temp - store.store_temp_for_tap(params.dhw_min_temp)):
            return "tank_empties_in_a_step"
    return ""


def _day_refusal(params: Any, config: Any, inputs: Any) -> str:
    """The reasons read from how much heat the first day needs, at the house's own target."""
    dt, two = config.dt_hours, params.two_zone_enabled
    outdoor = np.asarray(inputs.forecast.outdoor_temps, dtype=float)[:round(24.0 / dt)]
    hours = outdoor.size * dt
    loss, mass = (
        (params.upper_floor_heat_loss + params.lower_floor_heat_loss,
         params.upper_floor_thermal_mass + params.lower_floor_thermal_mass) if two
        else (params.heat_loss_coefficient, params.room_thermal_mass))
    lost_kw = loss * (config.target_temp - outdoor) - _IDLE_GAIN_KW
    need = float(np.sum(np.maximum(lost_kw, 0.0))) * dt
    sun = inputs.forecast.solar_radiation
    if sun is not None:
        lost_kw = lost_kw - np.resize(np.asarray(sun, dtype=float), outdoor.size) * params.window_area * _SUN_KW_PER_W
    held = (sum(s.mass for s in emitters.slabs(params)) + mass) * (config.target_temp - config.min_temp)
    ask = max(0.0, float(np.sum(np.maximum(lost_kw, 0.0))) * dt - held)
    if params.dhw_enabled:
        drawn = params.dhw_daily_consumption * WATER_SPECIFIC_HEAT * _DRAW_RISE_K * hours / 24.0
        warm = inputs.state.dhw_temperature - params.dhw_min_temp
        ask += max(0.0, drawn - params.dhw_store.capacity_kwh_per_c * warm)
    if need < _LEAST_NEED_KWH * hours / 24.0 or ask < _LEAST_ASK_KWH * hours / 24.0:
        return "little_to_heat"
    # Under a cap near its lowest level a pump runs all day to keep up, and a plan has no hour left to choose.
    allowed_kw = np.full(outdoor.size, float(params.max_electrical_power))
    if (caps := inputs.limits.power_caps_extra) is not None:
        capped = np.asarray(caps, dtype=float)[:outdoor.size]
        allowed_kw[:capped.size] = np.minimum(allowed_kw[:capped.size], capped)
    if need > float(np.sum(allowed_kw)) * dt * _LOW_COP:
        return "pump_too_small"
    return ""

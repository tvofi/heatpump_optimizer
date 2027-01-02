"""Another automation's limit on the pump: what its source said lately, and when a change of it asks for a new plan."""
from __future__ import annotations

from collections.abc import Callable, Coroutine
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, NamedTuple
from weakref import WeakKeyDictionary, ref

from homeassistant.core import callback
from homeassistant.helpers.event import async_call_later, async_track_state_change_event
from homeassistant.util import dt as dt_util

from . import ceilings
from .const import CONF_POWER_LIMIT_ENTITY
from .drift import utc_elapsed_seconds, utc_shift
from .entry_config import EntryConfig
from .plan_step import PLAN_STEP

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry
    from .optimizer import OptimizationResult
    from .payload import BoostOverLimit, PowerLimitPayload, PowerLimitView
    from .thermal_model import ThermalParameters

#: A limit broken by less than this waits for the next plan, kW: a limit that falls slowly asks once per step of it.
SLACK_KW = 0.1
#: The longest a limit its source has left is remembered, s: at an interval of two hours a second
#: one-minute dip would else hold the pump for those two hours after it.
REMEMBERED_S = 1800.0
_NONE_KW = float("inf")


class Facts(NamedTuple):
    """What the limit is judged against, read when it is judged."""

    reader: Any
    params: ThermalParameters
    plan: OptimizationResult | None  #: The plan in force; None where no plan speaks, as in Comfort or Off.
    solving: bool


def now_kw(reader: Any, config: EntryConfig) -> float | None:
    """The limit its source gives now, kW; None without a source, or with one that gives none."""
    entity_id = config.power_limit_entity
    return reader.read_state_power_kw(CONF_POWER_LIMIT_ENTITY, entity_id=entity_id, sign="clamp") if entity_id else None


def _overlaps_h(plan: OptimizationResult, now: datetime, end: datetime) -> list[float]:
    """How much of each step of ``plan`` lies between ``now`` and ``end``, h."""
    return [max(0.0, utc_elapsed_seconds(min(stop, end), max(start, now))) / 3600.0
            for start, stop in zip(plan.timestamps, [*plan.timestamps[1:], *(utc_shift(t, PLAN_STEP) for t in plan.timestamps[-1:])])]


def _draws(plan: OptimizationResult, now: datetime, span_s: float) -> list[tuple[float, float]]:
    """What ``plan`` draws in each step within ``span_s`` from now, kW, and for how long, h."""
    dhw = plan.dhw_power_schedule or [0.0] * len(plan.power_schedule)
    return [(space + hot, h) for h, space, hot in zip(_overlaps_h(plan, now, utc_shift(now, timedelta(seconds=span_s))), plan.power_schedule, dhw) if h > 0.0]


def _boost_over(
    boost: tuple[float, datetime | None], limit_kw: float, plan: OptimizationResult | None, price: float | None, now: datetime,
) -> BoostOverLimit | None:
    """What a boost of ``boost``'s kW draws over ``limit_kw`` from now to its end, at the plan's prices for those steps and ``price``
    past them; an hour of it where no end is known, as in the Boost mode. ``None`` where it does not pass the limit."""
    drawn_kw, until = boost
    over_kw, end = drawn_kw - limit_kw, until or utc_shift(now, timedelta(hours=1))
    if over_kw <= SLACK_KW:
        return None
    hours = utc_elapsed_seconds(end, now) / 3600.0
    steps = [] if plan is None else list(zip(_overlaps_h(plan, now, end), plan.prices))
    cost = None if price is None else over_kw * (sum(h * p for h, p in steps) + price * (hours - sum(h for h, _ in steps)))
    return {"power_kw": round(drawn_kw, 2), "until": None if until is None else dt_util.as_local(until).isoformat(),
            "energy_kwh": round(over_kw * hours, 2), "cost": None if cost is None else round(cost, 2)}


def _view(
    config: EntryConfig, reader: Any, held_kw: float | None, params: ThermalParameters, plan: OptimizationResult | None,
    life_min: float, boost: tuple[float, datetime | None], price: float | None,
) -> PowerLimitView:
    """The limit a plan asked now is held to, ``held_kw``, or why there is none, and what ``plan`` and ``boost`` draw over it."""
    now, lowest = dt_util.now(), ceilings.lowest_kw(params)
    out: PowerLimitView = {
        "entity_id": str(config.power_limit_entity), "limit_kw": held_kw, "problem": None, "lowest_kw": lowest,
        "stops_pump": False, "over_hours": 0.0, "span_hours": round(life_min / 60.0, 2), "boost": None}
    if held_kw is None:
        out["problem"] = reader.read(CONF_POWER_LIMIT_ENTITY, entity_id=config.power_limit_entity).problem or "unknown_unit"
        return out
    out["boost"] = _boost_over(boost, held_kw, plan, price, now)
    if plan is not None:
        out["stops_pump"] = held_kw < lowest - ceilings.LEVEL_SLACK_KW
        out["over_hours"] = round(sum(h for kw, h in _draws(plan, now, 60.0 * life_min) if kw > held_kw + SLACK_KW), 2)
    return out


def published(
    config: EntryConfig, reader: Any, source: PowerLimit, params: ThermalParameters, plan: OptimizationResult | None,
    life_min: float, boost: tuple[float, datetime | None], price: float | None,
) -> PowerLimitPayload:
    """What the plan sensors, the card and the notices say of the limit; nothing without a source.

    ``plan`` is the plan in force, ``None`` where no plan speaks; ``boost`` what a person's boost draws now, kW, 0 for none, and its end.
    """
    if not config.power_limit_entity:
        return {}
    gives = None if plan is None else plan.gives_way_at
    return {"power_limit": _view(config, reader, source.held_kw(reader, config), params, plan, life_min, boost, price),
            "power_limit_gives_way_at": None if gives is None else gives.isoformat()}


class PowerLimit:
    """The limit's source of late: plans hold the lowest it said, and only a limit broken or lifted asks for a new one."""

    def __init__(self) -> None:
        self._lows: list[tuple[float, float]] = []  # epoch seconds and kW, each lower than all after it
        self._lifted_at: float | None = None
        self._asked: tuple[Any, float, float] | None = None  # the plan asked against, the level, when
        self._waiting_s: float | None = None  # a lift that may ask only this much later, s
        #: What :meth:`follow` listens with, weak: the listener holds it until the entry unloads, and it reaches the coordinator.
        self._judge: ref[Callable[[bool], bool]] | None = None

    @staticmethod
    def _memory_s(config: EntryConfig) -> float:
        return min(60.0 * config.optimization_interval, REMEMBERED_S)

    def held_kw(self, reader: Any, config: EntryConfig) -> float | None:
        """The limit a plan asked now is held to, kW; None where the source says none."""
        said, at = now_kw(reader, config), dt_util.utcnow().timestamp()
        return None if said is None else min([said, *(kw for t, kw in self._lows if at - t < self._memory_s(config))])

    def asks(self, config: EntryConfig, facts: Facts) -> bool:
        """Take in the limit as it stands; whether the plan in force cannot wait with it. While one is solved, its landing judges.

        One plan is asked against once per level and memory: where no new plan comes, asking again brings none.
        """
        reader, params, plan, solving = facts
        now, memory_s = dt_util.now(), self._memory_s(config)
        at, said = now.timestamp(), now_kw(reader, config)
        kw = _NONE_KW if said is None else said
        self._waiting_s = None
        self._lows = [(t, low) for t, low in self._lows if at - t < memory_s and low < kw] + ([] if said is None else [(at, said)])
        if plan is None or solving:
            return False
        lowest, top = ceilings.lowest_kw(params), params.max_electrical_power

        def level(limit: float) -> float:  # every limit under the lowest level stops the pump alike
            return 0.0 if limit < lowest - ceilings.LEVEL_SLACK_KW else limit

        was, low = level(_NONE_KW if plan.outside_kw is None else plan.outside_kw), level(self._lows[0][1] if self._lows else _NONE_KW)
        if low < was and any(drawn > low + SLACK_KW for drawn, _h in _draws(plan, now, 60.0 * config.optimization_interval)):
            return self._once(plan, low, at, memory_s)
        return was < top <= kw and self._lift(at, memory_s)

    def _once(self, plan: OptimizationResult, low: float, at: float, memory_s: float) -> bool:
        """Whether ``plan`` was not asked against at this level within the memory; takes the asking in."""
        if self._asked is not None:
            before, asked, asked_at = self._asked
            if before is plan and low >= asked - SLACK_KW and at - asked_at < memory_s:
                return False
        self._asked = (plan, low, at)
        return True

    def _lift(self, at: float, memory_s: float) -> bool:
        """Whether a limit lifted now asks: at once, and once per memory; else it waits out the rest of that."""
        if self._lifted_at is not None and at - self._lifted_at < memory_s:
            self._waiting_s = memory_s - (at - self._lifted_at)
            return False
        self._lifted_at, self._lows = at, []  # what it said before the lift holds no plan
        return True

    async def landed(self, refresh: Callable[[], Coroutine[Any, Any, None]]) -> None:
        """Ask for a new plan where the one that just landed is broken by what the source said while it was solved."""
        judge = self._judge and self._judge()
        if judge and judge(True):
            await refresh()

    def follow(self, hass: Any, entry: HeatPumpOptimizerConfigEntry, config: EntryConfig, facts: Callable[[], Facts],
               refresh: Callable[[], Coroutine[Any, Any, None]]) -> None:
        """Hear every write of the limit's source, and refresh where the plan in force cannot wait with it."""
        on_unload = getattr(entry, "async_on_unload", None)
        if not config.power_limit_entity or on_unload is None:
            return
        later: list[Callable[[], None]] = []

        def _drop() -> None:
            while later:
                later.pop()()

        def _judged(landed: bool) -> bool:
            _drop()
            asks = self.asks(config, facts()._replace(solving=False) if landed else facts())
            if self._waiting_s is not None:
                later.append(async_call_later(hass, self._waiting_s, _due))
            return asks

        @callback
        def _changed(_event: Any) -> None:
            if _judged(False):
                entry.async_create_background_task(hass, refresh(), name="heatpump_optimizer_power_limit_refresh")

        @callback
        def _due(now: datetime) -> None:
            later.clear()  # the timer that calls is spent
            _changed(now)

        on_unload(async_track_state_change_event(hass, [config.power_limit_entity], _changed))
        on_unload(_drop)
        self._judge = ref(_judged)


_SOURCES: WeakKeyDictionary[Any, PowerLimit] = WeakKeyDictionary()


def source_for(coord: Any) -> PowerLimit:
    """This coordinator's limit source, created on first use."""
    return _SOURCES.setdefault(coord, PowerLimit())

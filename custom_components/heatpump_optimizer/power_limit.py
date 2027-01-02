"""Another automation's limit on the pump: what its source said lately, and when a change of it asks for a new plan."""
from __future__ import annotations

from collections.abc import Callable, Coroutine
from datetime import datetime
from typing import TYPE_CHECKING, Any, NamedTuple

from homeassistant.core import callback
from homeassistant.helpers.event import async_call_later, async_track_state_change_event
from homeassistant.util import dt as dt_util

from . import ceilings
from .const import CONF_POWER_LIMIT_ENTITY
from .entry_config import EntryConfig

if TYPE_CHECKING:
    from .optimizer import OptimizationResult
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


def _drawn_until_next(plan: OptimizationResult, now: datetime, span_s: float) -> float:
    """The most ``plan`` draws from now until the next one is due, kW: the step in force, and those that start before it."""
    first = max((i for i, t in enumerate(plan.timestamps) if t <= now), default=0)
    dhw = plan.dhw_power_schedule or [0.0] * len(plan.power_schedule)
    return max((space + hot for t, space, hot in list(zip(plan.timestamps, plan.power_schedule, dhw))[first:]
                if (t - now).total_seconds() < span_s), default=0.0)


class PowerLimit:
    """The limit's source of late: plans hold the lowest it said, and only a limit broken or lifted asks for a new one."""

    def __init__(self) -> None:
        self._lows: list[tuple[float, float]] = []  # epoch seconds and kW, each lower than all after it
        self._lifted_at = -_NONE_KW
        self._asked: tuple[Any, float, float] = (None, 0.0, -_NONE_KW)  # the plan asked against, the level, when
        self._waiting_s: float | None = None  # a lift that may ask only this much later, s
        self._judge: Callable[[], bool] = lambda: False  # armed by :meth:`follow`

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
        self._lows = [(t, low) for t, low in self._lows if at - t < memory_s and low < kw] + [(at, kw)]
        if plan is None or solving:
            return False
        lowest, top = ceilings.lowest_kw(params), params.max_electrical_power

        def level(limit: float) -> float:  # every limit under the lowest level stops the pump alike
            return 0.0 if limit < lowest - ceilings.LEVEL_SLACK_KW else min(limit, top)

        was, low = level(_NONE_KW if plan.outside_kw is None else plan.outside_kw), level(self._lows[0][1])
        if low < was and _drawn_until_next(plan, now, 60.0 * config.optimization_interval) > low + SLACK_KW:
            before, asked, asked_at = self._asked
            if before is plan and low >= asked - SLACK_KW and at - asked_at < memory_s:
                return False
            self._asked = (plan, low, at)
            return True
        if was < top <= kw:  # lifted: at once, and once per memory
            if at - self._lifted_at < memory_s:
                self._waiting_s = memory_s - (at - self._lifted_at)
                return False
            self._lifted_at, self._lows = at, self._lows[-1:]
            return True
        return False

    def landed(self) -> bool:
        """Whether the plan that just landed is broken by what the source said while it was solved."""
        return self._judge()

    def follow(self, hass: Any, entry: Any, config: EntryConfig, facts: Callable[[], Facts],
               refresh: Callable[[], Coroutine[Any, Any, None]]) -> None:
        """Hear every write of the limit's source, and refresh where the plan in force cannot wait with it."""
        if not config.power_limit_entity or getattr(entry, "async_on_unload", None) is None:
            return
        later: list[Callable[[], None]] = []

        def _drop() -> None:
            while later:
                later.pop()()

        def _judged(now_facts: Facts) -> bool:
            _drop()
            asks = self.asks(config, now_facts)
            if self._waiting_s is not None:
                later.append(async_call_later(hass, self._waiting_s, _due))
            return asks

        @callback
        def _changed(_event: Any) -> None:
            if _judged(facts()):
                entry.async_create_background_task(hass, refresh(), name="heatpump_optimizer_power_limit_refresh")

        @callback
        def _due(now: datetime) -> None:
            later.clear()  # the timer that calls is spent
            _changed(now)

        entry.async_on_unload(async_track_state_change_event(hass, [config.power_limit_entity], _changed))
        entry.async_on_unload(_drop)
        self._judge = lambda: _judged(facts()._replace(solving=False))

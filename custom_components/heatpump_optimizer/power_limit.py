"""Another automation's limit on the pump: what its source said lately, and when a change of it asks for a new plan."""
from __future__ import annotations

from collections.abc import Callable, Coroutine
from datetime import datetime
from typing import TYPE_CHECKING, Any, NamedTuple

from homeassistant.core import callback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.util import dt as dt_util

from .const import CONF_POWER_LIMIT_ENTITY, DEFAULT_HEAT_PUMP_MIN_POWER
from .entry_config import EntryConfig

if TYPE_CHECKING:
    from .optimizer import OptimizationResult
    from .thermal_model import ThermalParameters

#: A limit broken by less than this waits for the next plan, kW: a limit that falls slowly asks once per step of it.
SLACK_KW = 0.1
_NONE_KW = float("inf")


class Facts(NamedTuple):
    """What the limit is judged against, read when it is judged."""

    reader: Any
    params: ThermalParameters
    plan: OptimizationResult | None
    solving: bool


def _drawn_until_next(plan: OptimizationResult, now: datetime, span_s: float) -> float:
    """The most ``plan`` draws from now until the next one is due, kW: the step in force, and those that start before it."""
    first = max((i for i, t in enumerate(plan.timestamps) if t <= now), default=0)
    dhw = plan.dhw_power_schedule or [0.0] * len(plan.power_schedule)
    return max((space + hot for t, space, hot in list(zip(plan.timestamps, plan.power_schedule, dhw))[first:]
                if (t - now).total_seconds() < span_s), default=0.0)


class PowerLimit:
    """The limit's source over the last interval: plans hold the lowest it said, and only a limit broken or lifted asks for a new one."""

    def __init__(self) -> None:
        self._lows: list[tuple[float, float]] = []  # epoch seconds and kW, each lower than all after it
        self._lifted_at = -_NONE_KW
        self._judge: Callable[[], bool] = lambda: False  # armed by :meth:`follow`

    @staticmethod
    def _now_kw(reader: Any, config: EntryConfig) -> float | None:
        entity_id = config.power_limit_entity
        return reader.read_state_power_kw(CONF_POWER_LIMIT_ENTITY, entity_id=entity_id, sign="clamp") if entity_id else None

    def held_kw(self, reader: Any, config: EntryConfig) -> float | None:
        """The limit a plan asked now is held to, kW; None where the source says none."""
        now_kw, at = self._now_kw(reader, config), dt_util.utcnow().timestamp()
        return None if now_kw is None else min([now_kw, *(kw for t, kw in self._lows if at - t < 60.0 * config.optimization_interval)])

    def asks(self, config: EntryConfig, facts: Facts) -> bool:
        """Take in the limit as it stands; whether the plan in force cannot wait with it. While one is solved, its landing judges."""
        reader, params, plan, solving = facts
        now, span_s = dt_util.now(), 60.0 * config.optimization_interval
        at, said = now.timestamp(), self._now_kw(reader, config)
        kw = _NONE_KW if said is None else said
        self._lows = [(t, low) for t, low in self._lows if at - t < span_s and low < kw] + [(at, kw)]
        if plan is None or solving:
            return False
        lowest, top = params.min_electrical_power or DEFAULT_HEAT_PUMP_MIN_POWER, params.max_electrical_power

        def level(limit: float) -> float:  # every limit under the lowest level stops the pump alike
            return 0.0 if limit < lowest - 1e-9 else min(limit, top)

        was, low = level(_NONE_KW if plan.outside_kw is None else plan.outside_kw), level(self._lows[0][1])
        if low < was and _drawn_until_next(plan, now, span_s) > low + SLACK_KW:
            return True
        if was < top <= kw and at - self._lifted_at >= span_s:  # lifted: at once, and once an interval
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

        @callback
        def _changed(_event: Any) -> None:
            if self.asks(config, facts()):
                entry.async_create_background_task(hass, refresh(), name="heatpump_optimizer_power_limit_refresh")

        entry.async_on_unload(async_track_state_change_event(hass, [config.power_limit_entity], _changed))
        self._judge = lambda: self.asks(config, facts()._replace(solving=False))

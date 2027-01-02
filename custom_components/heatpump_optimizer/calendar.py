"""The published plan as a calendar: one event for each slot the pump is planned to heat in.

A reader of the two plans the plan sensors publish; it writes nothing and solves
nothing. It is off from the start, for the households that want the plan beside
their own calendars.
"""
from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from typing import Any

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.translation import async_get_translations
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .coordinator import HeatPumpOptimizerConfigEntry, HeatPumpOptimizerCoordinator
from .drift import stored_instant, utc_instant
from .entity import KeyedHeatPumpOptimizerEntity, PLAN_IN_FORCE, has_plan

#: Coordinator-fed and read-only: nothing here waits on another entity (parallel-updates, Silver).
PARALLEL_UPDATES = 0

#: Each plan's payload key, and its event's name where no translation is loaded.
_PLANS = {"space": ("space_plan", "Space heating"), "dhw": ("dhw_plan", "Hot water")}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HeatPumpOptimizerConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the plan calendar from a config entry."""
    async_add_entities([HeatingPlanCalendar(entry.runtime_data, entry)])


def _event(start: datetime, end: datetime, name: str) -> CalendarEvent:
    """The event of one slot, in the server's zone.

    Home Assistant refuses an end whose wall clock lies before the start's. A slot
    over the autumn night's repeated hour can have one. That event runs on to the
    start's own clock time the second time round, never short of the slot.
    """
    begins, ends = dt_util.as_local(start), dt_util.as_local(end)
    if ends.timetuple()[:6] < begins.timetuple()[:6]:  # the wall clocks, which is what HA compares; not the instants
        ends = begins.replace(fold=1)
    return CalendarEvent(start=begins, end=ends, summary=name)


class HeatingPlanCalendar(KeyedHeatPumpOptimizerEntity, CalendarEntity):
    """The planned heating and hot-water slots."""

    _platform_domain = "calendar"
    _attr_entity_registry_enabled_default = False
    _gates = (PLAN_IN_FORCE,)

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "heating_plan", "heating_plan")
        self._names = {kind: name for kind, (_, name) in _PLANS.items()}

    async def async_added_to_hass(self) -> None:
        """Name the events in the server's language."""
        await super().async_added_to_hass()
        words = await async_get_translations(self.hass, self.hass.config.language, "entity", {DOMAIN})
        prefix = f"component.{DOMAIN}.entity.calendar.heating_plan.state_attributes.message.state."
        self._names = {kind: words.get(prefix + kind, name) for kind, name in self._names.items()}

    def _slots(self) -> list[tuple[datetime, datetime, str]]:
        """Each planned slot's start and end as instants, and its event's name, in start order."""
        data: Mapping[str, Any] = self._data()
        if not has_plan(data):
            return []
        return sorted(
            (utc_instant(start), utc_instant(end), self._names[kind])
            # A house without hot water has only the defaults in that plan.
            for kind, (key, _) in _PLANS.items() if kind != "dhw" or data.get("dhw_enabled")
            for slot in (data.get(key) or {}).get("slots", ())
            if (start := stored_instant(slot["start"])) and (end := stored_instant(slot["end"]))
        )

    def _events(self, after: datetime, before: datetime | None = None) -> list[CalendarEvent]:
        """The slots that end after ``after`` and start before ``before``, as events in the server's zone."""
        first, last = utc_instant(after), None if before is None else utc_instant(before)
        return [
            _event(start, end, name)
            for start, end, name in self._slots() if end > first and (last is None or start < last)
        ]

    @property
    def event(self) -> CalendarEvent | None:
        """The slot running now, else the next one."""
        return next(iter(self._events(dt_util.now())), None)

    async def async_get_events(self, hass: HomeAssistant, start_date: datetime, end_date: datetime) -> list[CalendarEvent]:
        """The slots that overlap the window."""
        return self._events(start_date, end_date)

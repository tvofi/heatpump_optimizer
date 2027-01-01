"""The published plan as a calendar: one event for each slot the pump is planned to heat in.

A reader of the two plans the plan sensors publish; it writes nothing and solves
nothing. It is off from the start, for the households that want the plan beside
their own calendars.
"""
from __future__ import annotations

from datetime import datetime

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.translation import async_get_translations
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .coordinator import HeatPumpOptimizerConfigEntry, HeatPumpOptimizerCoordinator
from .entity import KeyedHeatPumpOptimizerEntity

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


class HeatingPlanCalendar(KeyedHeatPumpOptimizerEntity, CalendarEntity):
    """The planned heating and hot-water slots."""

    _platform_domain = "calendar"
    _attr_entity_registry_enabled_default = False

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "heating_plan", "heating_plan")
        self._names = {kind: name for kind, (_, name) in _PLANS.items()}

    async def async_added_to_hass(self) -> None:
        """Name the events in the server's language."""
        await super().async_added_to_hass()
        words = await async_get_translations(self.hass, self.hass.config.language, "entity", {DOMAIN})
        prefix = f"component.{DOMAIN}.entity.calendar.heating_plan.state_attributes.message.state."
        self._names = {kind: words.get(prefix + kind, name) for kind, name in self._names.items()}

    def _events(self) -> list[CalendarEvent]:
        data = self.coordinator.data or {}
        return sorted(
            (
                CalendarEvent(
                    start=datetime.fromisoformat(slot["start"]),
                    end=datetime.fromisoformat(slot["end"]),
                    summary=self._names[kind],
                )
                # A house without hot water has only the defaults in that plan.
                for kind, (key, _) in _PLANS.items() if kind != "dhw" or data.get("dhw_enabled")
                for slot in (data.get(key) or {}).get("slots", ())
            ),
            key=lambda event: event.start,
        )

    @property
    def event(self) -> CalendarEvent | None:
        """The slot running now, else the next one."""
        now = dt_util.now()
        return next((event for event in self._events() if event.end > now), None)

    async def async_get_events(self, hass: HomeAssistant, start_date: datetime, end_date: datetime) -> list[CalendarEvent]:
        """The slots that overlap the window."""
        return [event for event in self._events() if event.start < end_date and event.end > start_date]

"""Minimal stand-in for the calendar platform's entity API."""

from dataclasses import dataclass
from datetime import datetime

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import Entity


@dataclass
class CalendarEvent:
    start: datetime
    end: datetime
    summary: str

    def __post_init__(self) -> None:
        # Upstream compares the two stamps in local time by their wall clocks.
        if self.end.replace(tzinfo=None) < self.start.replace(tzinfo=None):
            raise HomeAssistantError(f"Expected minimum event duration of 0:00:00 ({self.start}, {self.end})")


class CalendarEntity(Entity):
    _attr_has_entity_name = False
    _attr_name = None
    _attr_unique_id = None

    @property
    def event(self) -> CalendarEvent | None:
        raise NotImplementedError

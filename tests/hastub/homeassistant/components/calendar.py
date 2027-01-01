"""Minimal stand-in for the calendar platform's entity API."""

from dataclasses import dataclass
from datetime import datetime

from homeassistant.helpers.entity import Entity


@dataclass
class CalendarEvent:
    start: datetime
    end: datetime
    summary: str


class CalendarEntity(Entity):
    _attr_has_entity_name = False
    _attr_name = None
    _attr_unique_id = None

    @property
    def event(self) -> CalendarEvent | None:
        raise NotImplementedError

"""Date/time entities: the away override's return, and the pause's end."""
from __future__ import annotations

from datetime import datetime

from homeassistant.components.datetime import DateTimeEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import pause
from .away import parse_return_time, wish_of
from .coordinator import HeatPumpOptimizerConfigEntry, HeatPumpOptimizerCoordinator
from .entity import HeatPumpOptimizerEntity, publish_then_refresh

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HeatPumpOptimizerConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities([AwayReturnDateTime(coordinator, entry), PauseUntilDateTime(coordinator, entry)])


class AwayReturnDateTime(HeatPumpOptimizerEntity, DateTimeEntity):
    """Published return instant for the Plan-page away override."""

    _attr_translation_key = "away_return"
    _platform_domain = "datetime"

    def __init__(
        self,
        coordinator: HeatPumpOptimizerCoordinator,
        entry: HeatPumpOptimizerConfigEntry,
    ) -> None:
        super().__init__(coordinator)
        self._pin_identity(entry, "away_return")

    @property
    def native_value(self) -> datetime | None:
        # The live override, not the payload's copy, which changes only after
        # the refresh the set call asks for has run its solve (v6.6.12).
        return parse_return_time(self.coordinator.away_state.return_iso(wish_of(self.coordinator)))

    async def async_set_value(self, value: datetime) -> None:
        await self.coordinator.async_set_away(return_time=value, refresh=False)
        publish_then_refresh(self)


class PauseUntilDateTime(HeatPumpOptimizerEntity, DateTimeEntity):
    """When the pause ends. A time set here starts a pause, or moves the running one's end."""

    _attr_translation_key = "pause_until"
    _platform_domain = "datetime"

    def __init__(
        self,
        coordinator: HeatPumpOptimizerCoordinator,
        entry: HeatPumpOptimizerConfigEntry,
    ) -> None:
        super().__init__(coordinator)
        self._pin_identity(entry, "pause_until")

    @property
    def native_value(self) -> datetime | None:
        wish = pause.wish_of(self.coordinator)
        return None if wish is None else wish.until

    async def async_set_value(self, value: datetime) -> None:
        await self.coordinator.async_set_mode(None, refresh=False, after=pause.until(value))
        publish_then_refresh(self)
